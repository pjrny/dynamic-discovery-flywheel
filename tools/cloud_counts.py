"""Publish closed, zero-spend synthetic totals to two fixed, unscored ledgers.

Only the pinned workflow on public main supplies GITHUB_TOKEN. No local config,
CLI flags, checkout, third-party dependencies, redirection or external prompts.
"""

import base64
import hashlib
import http.client
import json
import os
import ssl
import sys
from datetime import date, datetime, timedelta, timezone
from urllib.parse import quote

REPOSITORY = "pjrny/dynamic-discovery-flywheel"
BRANCH = "reports/cloud-evaluation-43"
BASE = "/repos/" + REPOSITORY
DIRECTORY = "reports/cloud/"
LEDGER = "ledger/cloud-open-runs/"
TARGETS = ((BRANCH, DIRECTORY), ("main", LEDGER))
SOURCE = "flywheel-overview.message-0ad.workers.dev"
FIRST = date(2026, 12, 14)
LAST = date(2026, 12, 21)
CUTOFF = date(2026, 12, 24)
PROVIDERS = ("Workers AI", "NVIDIA", "Requesty")
COUNTERS = ("completed", "passed", "held", "refusals", "spend")
SCHEMA = "daily-loops/1"
LIMIT = 32768


class Hold(Exception):
    """A fixed local error description that never embeds remote content."""


def require(condition, message):
    if not condition:
        raise Hold(message)


def unique(pairs):
    obj = {}
    for key, value in pairs:
        require(key not in obj, "Duplicate field")
        obj[key] = value
    return obj


def invalid_number(_):
    raise Hold("Invalid numeric representation")


def decode(data):
    require(type(data) is bytes and 0 < len(data) <= LIMIT, "Invalid document size")
    try:
        return json.loads(data.decode("utf-8"), object_pairs_hook=unique,
                          parse_float=invalid_number, parse_constant=invalid_number)
    except (ValueError, RecursionError):
        raise Hold("Malformed JSON") from None


def encode(data):
    return (json.dumps(data, indent=2, sort_keys=True, allow_nan=False) + "\n").encode("ascii")


def reports(data, today):
    """Require every day in the exact closed prefix. Serialize only allowed fields."""
    obj = decode(data)
    require(type(obj) is dict and set(obj) == {"schema", "rows"}
            and obj["schema"] == SCHEMA, "Unexpected feed schema")
    count = max(0, min((today - FIRST).days, (LAST - FIRST).days + 1))
    rows = obj["rows"]
    require(type(rows) is list and len(rows) == count * len(PROVIDERS), "Incomplete or open day")
    result = {}
    for offset in range(count):
        day = (FIRST + timedelta(days=offset)).isoformat()
        grouped = []
        for j, provider in enumerate(PROVIDERS):
            row = rows[offset * len(PROVIDERS) + j]
            require(type(row) is dict and set(row) == {"date", "provider", *COUNTERS},
                    "Unexpected fields")
            require(row["date"] == day and row["provider"] == provider, "Date or provider mismatch")
            require(all(type(row[k]) is int and 0 <= row[k] <= 100000 for k in COUNTERS),
                    "Invalid counter")
            require(row["spend"] == 0 and row["completed"] == row["passed"] + row["held"],
                    "Count or cost mismatch")
            grouped.append(dict(date=day, provider=provider, **{k: row[k] for k in COUNTERS}))
        result[DIRECTORY + day + ".json"] = encode({"schema": SCHEMA, "rows": grouped})
    return result


def request(host, path, method, body, headers):
    # HTTPSConnection does not consult local proxy configuration or follow redirects.
    conn = http.client.HTTPSConnection(host, timeout=12, context=ssl.create_default_context())
    try:
        conn.request(method, path, body=body, headers=headers)
        response = conn.getresponse()
        data = response.read(LIMIT + 1)
        require(len(data) <= LIMIT, "Oversized response")
        return response.status, data
    finally:
        conn.close()


def publish(today, env, send=request):
    if not FIRST < today <= CUTOFF:
        return 0, 0
    require(env.get("GITHUB_ACTIONS") == "true" and env.get("GITHUB_REPOSITORY") == REPOSITORY
            and env.get("GITHUB_REF") == "refs/heads/main" and env.get("GITHUB_REF_TYPE") == "branch"
            and env.get("GITHUB_EVENT_NAME") in {"schedule", "workflow_dispatch"}
            and env.get("GITHUB_WORKFLOW_REF") == REPOSITORY + "/.github/workflows/"
            "verified-cloud-counts.yml@refs/heads/main", "Untrusted workflow scope")
    require(env.get("GITHUB_TOKEN"), "Missing repository token")
    status, data = send(SOURCE, "/api/daily", "GET", None, {"Accept": "application/json"})
    require(status == 200, "Daily feed unavailable")
    planned = reports(data, today)

    def api(path, payload=None):
        headers = {"Authorization": "Bearer " + env["GITHUB_TOKEN"],
                   "Accept": "application/vnd.github+json", "User-Agent": "verified-cloud-counts",
                   "Content-Type": "application/json"}
        method, body = ("GET", None) if payload is None else ("PUT", encode(payload))
        return send("api.github.com", BASE + path, method, body, headers)

    for branch, _ in TARGETS:
        status, branch_data = api("/git/ref/heads/" + branch)
        require(status == 200, "Report destination branch unavailable")
        ref = decode(branch_data)
        require(ref.get("ref") == "refs/heads/" + branch and ref["object"]["type"] == "commit",
                "Unexpected branch reference")

    def exists(branch, path, expected):
        status, body = api("/contents/" + path + "?ref=" + quote(branch, safe=""))
        if status == 404:
            return False
        require(status == 200, "Existing report unavailable")
        item = decode(body)
        # GitHub returns a git blob ID and base64 text wrapped at line boundaries.
        blob = b"blob " + str(len(expected)).encode("ascii") + b"\0" + expected
        require(item.get("path") == path and item.get("type") == "file"
                and item.get("encoding") == "base64" and item.get("size") == len(expected)
                and item.get("sha") == hashlib.sha1(blob).hexdigest()
                and item.get("content", "").replace("\n", "") == base64.b64encode(expected).decode(),
                "Immutable report differs, no overwrite allowed")
        return True

    # Preflight both branches before any writes. Bind day bytes to a single
    # local snapshot. The open-run ledger never touches scored research files.
    missing = []
    for branch, directory in TARGETS:
        for name, body in planned.items():
            path = directory + name.removeprefix(DIRECTORY)
            if not exists(branch, path, body):
                missing.append((branch, path, body))
    created = 0
    # Two branches cannot be updated atomically by the Contents API. Finish
    # verifying the reports branch first. On interruption fill only missing
    # mirrors next time, subject to the same preflight and UTC cutoff.
    for branch, path, body in missing:
        # Contents API requires a SHA for replacement. Never send one.
        status, _ = api("/contents/" + path, {
            "branch": branch, "message": "Record unscored cloud totals for UTC " + path[-15:-5],
            "content": base64.b64encode(body).decode("ascii")})
        # A racing writer is fine only when the committed bytes match exactly.
        require(status in (201, 409, 422) and exists(branch, path, body), "Create or readback failed")
        created += int(status == 201)
    return len(planned), created


def main():
    try:
        checked, created = publish(datetime.now(timezone.utc).date(), os.environ)
        print(f"Closed days verified: {checked}. New files: {created}.")
    except Hold as exc:
        print(f"Publication held. {exc}.", file=sys.stderr)
        return 1
    except Exception:
        print("Publication held. Check service availability and permissions.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
