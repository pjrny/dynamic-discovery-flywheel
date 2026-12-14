"""Sparse admission, separate from dispatch or scoring. All positions are retained."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "df-lab"))
if sha256((HERE.parent / "df-lab/taxonomy/__init__.py").read_bytes()).hexdigest() != (
        "57517fb41334d9fcf46af0e3b4ffc7effe9938ef90372330bb9997d83402210c"):
    raise ValueError("taxonomy library")
import taxonomy
from taxonomy import valid, require, pin
require(Path(taxonomy.__file__).resolve() == HERE.parent / "df-lab/taxonomy/__init__.py", "import path")

NAME = "paired-enrollment/2"
COUNT = 600
NO_WORK = {"desk_only", "buildable", "needs_validation", "out_of_scope",
           "budget_hold", "missing_control", "withdrawn", "not_selected"}
BASE = {"case", "source", "receipt"}
ELIGIBLE = BASE | {"statement", "evidence", "dependency", "group", "binding",
                   "payload", "reference_commit", "units"}
UNKNOWN = frozenset(pin(x) for x in [None, "", "unverified", "unknown", "unresolved",
                                     "scoped-out", "unavailable", "missing", "pending", "TBD"])


def known(x):
    return valid(x) and x not in UNKNOWN


def wire(x):
    return json.dumps(x, ensure_ascii=False, allow_nan=False, sort_keys=True, separators=(",", ":")).encode()


def decode(data):
    require(type(data) is bytes, "canonical bytes only")
    x = json.loads(data)
    require(wire(x) == data, "noncanonical or duplicate key")
    return x


def inventory(pool, rows):
    return dict(schema=NAME, pool=pool, rows=rows)


def inspect(book, anchored):
    """External anchor must cover the exact positional source and allocation decisions."""
    require(known(anchored) and pin(book) == anchored, "unrecognized inventory")
    require(type(book) is dict and book.keys() == {"schema", "pool", "rows"}
            and book["schema"] == NAME and known(book["pool"]), "inventory schema")
    rows = book["rows"]
    require(type(rows) is list and len(rows) == COUNT, "incomplete inventory")
    used, shape_group, reasons, indices = set(), {}, Counter(), []
    for i, row in enumerate(rows):
        require(type(row) is dict, "inventory entry")
        held = "reason" in row
        require(row.keys() == (BASE | {"reason"} if held else ELIGIBLE), "mixed case shape")
        require(all(known(row[f]) for f in row if f not in ("reason", "units")), "unresolved pin")
        for field in BASE if held else BASE | {"reference_commit", "evidence"}:
            require(row[field] not in used, "reused identity")
            used.add(row[field])
        if held:
            why = row["reason"]
            require(type(why) is str and why in NO_WORK, "hold reason")
            reasons[why] += 1
            continue
        require(type(row["units"]) is int and 1 <= row["units"] <= 2**31-1, "coverage size")
        # A shared observation can span differently worded statements. Never split a
        # declared dependency, identical payload, or identical statement across groups.
        for field in ("statement", "dependency", "payload"):
            require(shape_group.setdefault((field, row[field]), row["group"]) == row["group"],
                    "split dependence group")
        indices.append(i)
    return dict(inventory=anchored, pool=book["pool"], slots=COUNT,
                order=pin([row["case"] for row in rows]), enrolled=len(indices), active=indices,
                held=COUNT-len(indices), reasons=dict(reasons), can_dispatch=False)


def exclusion(row):
    require("reason" in row, "work cannot be silently omitted")
    return dict(case=row["case"], state="excluded", commitment=pin([NAME, "hold", row]))


def no_work(book, root, closure=None):
    """Close an empty intake without inventing an arm, treatment, budget or release."""
    report = inspect(book, root)
    require(not report["active"], "work requires full registration")
    excluded = [exclusion(r) for r in book["rows"]]
    stop = dict(schema=NAME, inventory=root, positions=excluded, disposition="no_enrollment")
    if closure is not None:
        require(wire(closure) == wire(stop), "administrative closure mismatch")
    return stop, dict(**report, closure=pin(stop), starts=0, opened=0, checked_pairs=0,
                      solver_ms=0, external_micros=0, complete=False, q=None, admit=False,
                      promote=False, inference=False)


def validate_plan(plan, trust):
    """Hold and work sets are exact complements. Trust is supplied by the coordinator."""
    book = plan["inventory"]
    report = inspect(book, trust["inventory"])
    require(report["enrolled"] > 0 and report["order"] == trust["roster"]
            and report["pool"] == plan["pool"], "needs work or roster mismatch")
    require(type(plan["cases"]) is list and len(plan["cases"]) == COUNT, "case count")
    require(known(plan["exposure_log"]), "missing exposure log")
    for side in plan["arms"].values():
        require(all(known(v) for v in side["release"].values())
                and all(known(side[k]) for k in ("arm", "run", "lineage", "verifier")), "unknown release")
    for row, task in zip(book["rows"], plan["cases"], strict=True):
        if "reason" in row:
            require(wire(task) == wire(exclusion(row)), "held position reassigned")
            continue
        require(type(task) is dict and task.keys() == {"case", "group", "reference_commit", "work"},
                "active case schema")
        require(all(task[k] == row[k] for k in ("case", "group", "reference_commit"))
                and pin(task["work"]) == row["binding"], "unregistered assignment")
        require(type(task["work"]) is dict and task["work"].keys() == {"reference", "candidate"},
                "work roles")
        for work in task["work"].values():
            require(type(work) is dict and all(known(v) for v in work.values()), "unresolved work")
            require(work.get("statement") == row["statement"] and work.get("evidence") == row["evidence"]
                    and work.get("coverage") == pin([NAME, "coverage", row["payload"], row["units"]]),
                    "statement, evidence or coverage drift")
    return report
