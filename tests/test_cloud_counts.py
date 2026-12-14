"""Offline protocol checks. All remote operations are simulated in memory."""

import base64
import hashlib
import json
import sys
import textwrap
import unittest
from datetime import date, timedelta
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import cloud_counts as pub

WORKFLOW = ".github/workflows/verified-cloud-counts.yml"
YAML = (ROOT / WORKFLOW).read_text(encoding="utf-8")
ENV = {"GITHUB_ACTIONS": "true", "GITHUB_EVENT_NAME": "schedule",
       "GITHUB_REPOSITORY": pub.REPOSITORY, "GITHUB_REF": "refs/heads/main",
       "GITHUB_REF_TYPE": "branch", "GITHUB_TOKEN": "fixture",
       "GITHUB_WORKFLOW_REF": pub.REPOSITORY + "/" + WORKFLOW + "@refs/heads/main"}
DAY = date(2026, 12, 15)
END = date(2026, 12, 24)
NAME = "reports/cloud/2026-12-14.json"
MIRROR = "ledger/cloud-open-runs/2026-12-14.json"


def feed(days=1):
    return {"schema": "daily-loops/1", "rows": [
        {"date": (pub.FIRST + timedelta(days=i)).isoformat(), "provider": p,
         "completed": 3, "passed": 2, "held": 1, "refusals": 0, "spend": 0}
        for i in range(days) for p in ["Workers AI", "NVIDIA", "Requesty"]]}


class Service:
    def __init__(self, days=1):
        self.data = pub.encode(feed(days))
        self.files = {}
        self.writes = []
        self.branch_status = self.source_status = 200
        self.create_status = 201
        self.alter = False
        self.block = None

    def __call__(self, host, path, method, payload, headers):
        if host == "flywheel-overview.message-0ad.workers.dev":
            assert (path, method, payload, headers) == ("/api/daily", "GET", None,
                                                        {"Accept": "application/json"})
            return self.source_status, self.data
        assert host == "api.github.com" and headers["Authorization"] == "Bearer fixture"
        assert path.startswith("/repos/pjrny/dynamic-discovery-flywheel/")
        path = path[len(pub.BASE):]
        if path.startswith("/git/ref/heads/"):
            branch = path[len("/git/ref/heads/"):]
            assert branch in ("reports/cloud-evaluation-43", "main")
            assert method == "GET"
            return self.branch_status, pub.encode({"ref": "refs/heads/" + branch,
                                                   "object": {"type": "commit"}})
        assert path.startswith("/contents/")
        name = path[len("/contents/"):].split("?")[0]
        roots = {"reports/cloud/": "reports/cloud-evaluation-43", "ledger/cloud-open-runs/": "main"}
        expected = {root + (pub.FIRST + timedelta(days=n)).isoformat() + ".json": branch
                    for root, branch in roots.items() for n in range(8)}
        assert name in expected
        branch = expected[name]
        if method == "GET":
            assert path.endswith("?ref=" + branch.replace("/", "%2F"))
            if name not in self.files:
                return 404, b""
            raw = self.files[name]
            digest = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
            return 200, pub.encode({"path": name, "encoding": "base64", "size": len(raw),
                                    "type": "file", "sha": digest,
                                    "content": base64.encodebytes(raw).decode()})
        assert method == "PUT" and "?" not in path
        obj = json.loads(payload)
        assert set(obj) == {"content", "branch", "message"}
        assert obj["branch"] == branch
        assert name[-15:-5] in obj["message"]
        assert name not in self.files
        self.writes.append(name)
        if self.block == branch:
            return 403, b""
        self.files[name] = b"other" if self.alter else base64.b64decode(obj["content"])
        return self.create_status, b"{}"


class TestDaily(unittest.TestCase):
    def test_first_closed_only(self):
        service = Service()
        self.assertEqual(pub.publish(DAY, ENV, service), (1, 2))
        self.assertEqual(service.writes, [NAME, MIRROR])
        self.assertEqual(service.files[NAME], service.files[MIRROR])
        self.assertEqual(service.files[NAME], (json.dumps(feed(), sort_keys=True, indent=2) + "\n").encode())

    def test_readback_and_no_duplicate(self):
        service = Service()
        pub.publish(DAY, ENV, service)
        self.assertEqual(pub.publish(DAY, ENV, service), (1, 0))
        self.assertEqual(service.writes, [NAME, MIRROR])

    def test_backfill_only_missing(self):
        service = Service()
        pub.publish(DAY, ENV, service)
        service.data = pub.encode(feed(8))
        self.assertEqual(pub.publish(END, dict(ENV, GITHUB_EVENT_NAME="workflow_dispatch"), service), (8, 14))
        self.assertEqual(len(set(service.writes)), 16)
        for i, path in enumerate([p for p in service.writes if p.startswith("reports/")]):
            day = (pub.FIRST + timedelta(days=i)).isoformat()
            self.assertEqual(path, "reports/cloud/" + day + ".json")
            mirror = "ledger/cloud-open-runs/" + day + ".json"
            self.assertEqual(service.files[path], service.files[mirror])
            self.assertEqual(service.writes[1 if i == 0 else i+8], mirror)
            rows = json.loads(service.files[path])["rows"]
            self.assertEqual(rows, feed(8)["rows"][3*i:3*i+3])

    def test_outside_window_no_io(self):
        for day in [pub.FIRST, END + timedelta(days=1), DAY.replace(year=2027)]:
            self.assertEqual(pub.publish(day, {}, self.fail), (0, 0))

    def test_wrong_scope_no_io(self):
        for key in ENV:
            with self.subTest(key=key), self.assertRaises(pub.Hold):
                pub.publish(DAY, dict(ENV, **{key: ""}), self.fail)

    def test_invalid_fields(self):
        for key, value in [
            ("provider", "Other"), ("date", "2026-12-15"), ("date", "../../main"),
            ("completed", 4), ("passed", 2.0), ("held", True), ("refusals", -1),
            ("refusals", 100001), ("spend", 1), ("spend", "0"), ("text", "extra")]:
            obj = feed()
            obj["rows"][0][key] = value
            with self.subTest(key=key, value=value), self.assertRaises(pub.Hold):
                pub.reports(pub.encode(obj), DAY)

    def test_bad_feed(self):
        valid = pub.encode(feed())
        for data in (b"", b"x"*32769, b"\xff", b"null", pub.encode(feed(0)), pub.encode(feed(2)),
                     pub.encode(dict(feed(), extra=1)), pub.encode(dict(feed(), schema="other")),
                     valid.replace(b'"held": 1', b'"held": 1,"held": 1'),
                     valid.replace(b'"spend": 0', b'"spend": NaN'),
                     valid.replace(b'"spend": 0', b'"spend": 1e-999')):
            with self.assertRaises(pub.Hold):
                pub.reports(data, DAY)

    def test_incomplete_or_out_of_order(self):
        obj = feed(2)
        for rows in (obj["rows"][::-1], obj["rows"][1:], obj["rows"][:3]*2):
            with self.assertRaises(pub.Hold):
                pub.reports(pub.encode(dict(obj, rows=rows)), DAY+timedelta(days=1))

    def test_no_redirect_no_branch_creation(self):
        for field, status in [("branch_status", 404), ("source_status", 302),
                              ("source_status", 429), ("branch_status", 401)]:
            service = Service()
            setattr(service, field, status)
            with self.assertRaises(pub.Hold):
                pub.publish(DAY, ENV, service)
            self.assertEqual(service.writes, [])

    def test_mismatch_aborts_before_writes(self):
        service = Service(8)
        service.files["reports/cloud/2026-12-21.json"] = b"existing"
        with self.assertRaises(pub.Hold):
            pub.publish(END, ENV, service)
        self.assertEqual(service.writes, [])

    def test_readback_corruption(self):
        for status in (201, 409, 422, 500):
            service = Service()
            service.alter = True
            service.create_status = status
            with self.assertRaises(pub.Hold):
                pub.publish(DAY, ENV, service)
            self.assertEqual(service.writes, [NAME])

    def test_racing_equal_writer(self):
        for status in (409, 422):
            service = Service()
            service.create_status = status
            self.assertEqual(pub.publish(DAY, ENV, service), (1, 0))
            self.assertEqual(service.writes, [NAME, MIRROR])

    def test_main_conflict_aborts_before_any_writes(self):
        service = Service(8)
        service.files["ledger/cloud-open-runs/2026-12-21.json"] = b"conflicting"
        with self.assertRaises(pub.Hold):
            pub.publish(END, ENV, service)
        self.assertEqual(service.writes, [])

    def test_mirror_recovery_only_missing_side(self):
        for existing, missing in [(NAME, MIRROR), (MIRROR, NAME)]:
            service = Service()
            service.files[existing] = pub.encode(feed())
            self.assertEqual(pub.publish(DAY, ENV, service), (1, 1))
            self.assertEqual(service.writes, [missing])
            self.assertEqual(service.files[NAME], service.files[MIRROR])

    def test_protected_main_stops_then_recovers_without_report_rewrite(self):
        service = Service()
        service.block = "main"
        with self.assertRaises(pub.Hold):
            pub.publish(DAY, ENV, service)
        self.assertEqual(service.files, {NAME: pub.encode(feed())})
        service.block = None
        service.writes.clear()
        self.assertEqual(pub.publish(DAY, ENV, service), (1, 1))
        self.assertEqual(service.writes, [MIRROR])
        self.assertEqual(service.files[NAME], service.files[MIRROR])

    def test_reports_branch_rejected_no_main_writes(self):
        service = Service()
        service.block = "reports/cloud-evaluation-43"
        with self.assertRaises(pub.Hold):
            pub.publish(DAY, ENV, service)
        self.assertEqual(service.writes, [NAME])
        self.assertFalse(service.files)

    def test_workflow_identity(self):
        h = hashlib.sha256((ROOT / "tools/cloud_counts.py").read_bytes()).hexdigest()
        self.assertIn('expected = "' + h + '"', YAML)
        self.assertIn("cron: '23 1 15-24 12 *'", YAML)
        self.assertIn("github.event.repository.visibility == 'public'", YAML)
        self.assertIn("runs-on: ubuntu-latest", YAML)
        self.assertNotIn("uses:", YAML)
        self.assertNotIn("secrets.", YAML)
        self.assertEqual(YAML.count("contents: write"), 1)
        self.assertIn("contents: write", YAML)

    def test_bootstrap_create_and_repeat(self):
        bootstrap = textwrap.dedent(YAML.split(" <<'PY'\n", 1)[1].rsplit("\n          PY", 1)[0])
        source = (ROOT / "tools/cloud_counts.py").read_bytes()
        service = Service()

        class Connection:
            def __init__(self, host, **kwargs):
                self.host = host

            def request(self, method, path, body=None, headers=None):
                if path.endswith("tools/cloud_counts.py?ref=" + "d"*40):
                    assert self.host == "api.github.com" and headers["Authorization"] == "Bearer fixture"
                    self.status, self.content = 200, source
                else:
                    self.status, self.content = service(self.host, path, method, body, headers)

            def read(self, size):
                return self.content[:size]

            def getresponse(self):
                return self

            def close(self):
                pass

        with mock.patch("datetime.datetime") as clock, mock.patch("ssl.create_default_context"), \
                mock.patch("http.client.HTTPSConnection", Connection), \
                mock.patch.dict("os.environ", dict(ENV, GITHUB_SHA="d"*40), clear=True):
            clock.now.return_value.date.return_value = DAY
            for _ in range(2):
                with self.assertRaises(SystemExit) as stop:
                    exec(compile(bootstrap, "bootstrap", "exec"), {})
                self.assertEqual(stop.exception.code, 0)
        self.assertEqual(service.writes, [NAME, MIRROR])
        self.assertEqual(service.files[NAME], service.files[MIRROR])

    def test_bootstrap_stale_year_no_io(self):
        bootstrap = textwrap.dedent(YAML.split(" <<'PY'\n", 1)[1].rsplit("\n          PY", 1)[0])
        with mock.patch("datetime.datetime") as clock, mock.patch("http.client.HTTPSConnection") as conn:
            clock.now.return_value.date.return_value = date(2027, 12, 15)
            with self.assertRaises(SystemExit) as stop:
                exec(compile(bootstrap, "bootstrap", "exec"), {})
            self.assertEqual(stop.exception.code, 0)
            conn.assert_not_called()


if __name__ == "__main__":
    unittest.main()
