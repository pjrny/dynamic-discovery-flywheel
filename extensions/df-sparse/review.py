"""One-use review against externally provisioned roots. No worker or release-writing API."""
from contextlib import closing, contextmanager
from pathlib import Path
import sqlite3
import json
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import closed
from enrollment import decode, known, pin, require, no_work, inspect


def read(path, maximum):
    require(path.is_file() and path.resolve(strict=True) == path and path.stat().st_nlink == 1,
            "requires a local regular file")
    with path.open("rb") as f:
        data = f.read(maximum + 1)
    require(len(data) <= maximum, "oversize")
    return decode(data)


@contextmanager
def transaction(path):
    require(path.is_file() and path.resolve(strict=True) == path and path.stat().st_nlink == 1, "storage")
    with closing(sqlite3.connect(path.as_uri()+"?mode=rw", uri=True, timeout=0, isolation_level=None)) as db:
        db.execute("PRAGMA trusted_schema=OFF")
        db.execute("PRAGMA synchronous=FULL")
        db.execute("BEGIN IMMEDIATE")
        try:
            yield db
            db.commit()
        except BaseException:
            db.rollback()
            raise


def bound(evidence):
    return dict(inventory=pin(evidence["plan"]["inventory"]), registration=pin(evidence["plan"]),
                criteria=pin(evidence["trust"]), seal=evidence["anchor"]["seal"],
                grant=pin(evidence["grant"]), snapshot=pin(evidence))


def review_once(evidence, path, lookup):
    """Use a pre-existing authority. A failure after reservation consumes the opening."""
    closed.shape(evidence, ("plan","trust","manifests","anchor","check_log","grant","meter_log"))
    roots = bound(evidence)
    require(all(known(v) for v in roots.values()), "unknown digest")
    stamp = pin(roots)
    # Trust originates outside the supplied bundle. No commands here issue approvals.
    with transaction(path) as db:
        require(db.execute("SELECT stamp,state FROM authority").fetchall() == [(stamp,"current")],
                "unregistered, stale or spent")
        require(db.execute("UPDATE authority SET state='reserved' WHERE stamp=? AND state='current'",
                           (stamp,)).rowcount == 1, "lost reservation")
    with transaction(path) as db:
        def current():
            require(db.execute("SELECT stamp,state FROM authority").fetchall() == [(stamp,"reserved")],
                    "stale approval")
            return roots["grant"]

        current()
        require(bound(evidence) == roots, "evidence changed")
        plan = evidence["plan"]
        roles = closed.ARMS
        allowed = [i for i, row in enumerate(plan["inventory"]["rows"]) if "reason" not in row
                   and all(evidence["manifests"][k]["slots"][i]["state"] == "checked" for k in roles)]
        count = 0

        def fetch(i):
            nonlocal count
            current()
            require(type(i) is int and count < len(allowed) and i == allowed[count], "out of scope")
            count += 1
            return lookup(i)

        report = closed.compare(**evidence, trusted_seal=roots["seal"], trust_hash=roots["criteria"],
                                head=roots["grant"], read_head=current, read_case=fetch)
        require(count == len(allowed) == report["opened"] and bound(evidence) == roots, "opening drift")
        current()
        require(db.execute("UPDATE authority SET state='spent',report=? WHERE stamp=? AND state='reserved'",
                           (pin(report), stamp)).rowcount == 1, "lost authority")
        return report


def cli(command, location, anchor):
    target = Path(location).absolute()
    if command in ("inventory", "empty"):
        book = read(target, 2**22)
        return inspect(book, anchor) if command == "inventory" else no_work(book, anchor)[1]
    require(command == "compare", "unknown operation")
    db = Path(anchor).absolute()
    require(target.is_dir() and target.resolve(strict=True) == target
            and not db.is_relative_to(target), "separate trusted state required")
    evidence = read(target / "snapshot.json", 2**26)
    return review_once(evidence, db, lambda i: read(target / ("slot-%04d.json" % i), 4096))


if __name__ == "__main__":
    try:
        print(json.dumps(cli(*sys.argv[1:]), sort_keys=True, allow_nan=False))
    except (ValueError, OSError, AttributeError, TypeError, KeyError, IndexError, RecursionError,
            OverflowError, sqlite3.Error):
        print('{"status":"held"}')
        sys.exit(2)
