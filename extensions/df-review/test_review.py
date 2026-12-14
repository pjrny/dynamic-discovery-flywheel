"""Generated controls. No network, papers, evaluator or scientific admissions."""
from pathlib import Path
from tempfile import TemporaryDirectory
import sqlite3
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import review as r


def plan(names, custom=()):
    reviewers = r.actors()
    for role in custom:
        reviewers[role] = r.pin("operator")
    return dict(snapshot=r.pin("example"), reviewers=reviewers, items=[
        dict(ticket=r.pin([i]), prior=None, notes=[
            dict(source=r.pin(["s", i]), anchor=r.pin(["p", i]), group=None, topic=topic)
        ]) for i, topic in enumerate(names)
    ])


def reply(card, value):
    return r.encode(dict(request=r.decode(card)["request"], answer=value))


def tests(folder):
    passed = []

    def test(label, condition):
        r.need(condition and label not in passed, label)
        passed.append(label)

    def reject(label, fn):
        try:
            fn()
        except (r.Hold, FileExistsError):
            test(label, True)
            return
        raise AssertionError(label)

    def db(name):
        return Path(folder) / (name + ".db")

    a, b, c = [r.pin([i]) for i in range(3)]
    doc = plan(["units", "scope", "analysis"])
    for item in doc["items"][:2]:
        item["notes"][0]["group"] = r.pin("shared")
    doc["items"][2]["notes"][0]["anchor"] = None
    with r.Session(db("one"), doc) as s:
        first = s.issue(a)
        first_data = r.decode(first)
        test("blind frame", set(first_data) == {"request", "role", "data"}
             and set(first_data["data"]) == {"left", "arcs"} and first_data["role"] == "cover")
        test("minimal", all(x not in first.decode() for x in (a, b, doc["snapshot"], r.pin("shared"),
             "units", "prior", "analysis", "topic", "answer", "reviewers")))
        reject("parallel issue", lambda: s.issue(a))
        reject("cross request", lambda: s.receive(r.encode(dict(request="f"*32, answer="complete"))))
        reject("type", lambda: s.receive(reply(first, True)))
        reject("wrong role", lambda: s.receive(reply(first, "shared")))
        reject("escape", lambda: s.receive(reply(first, "publish")))
        reject("extra", lambda: s.receive(reply(first, "complete")[:-1] + b',"score":1}'))
        reject("duplicate key", lambda: s.receive(reply(first, "complete")[:-1] + b',"answer":"hold"}'))
        reject("length", lambda: s.receive(b" " * 513))
        test("no mutation", s.n == 2)
        head = s.head
    reject("overwrite", lambda: r.Session(db("one"), doc))
    reject("stale head", lambda: r.Session(db("one"), expected=r.pin("stale")))
    with r.Session(db("one"), expected=head) as s:
        status = s.work()
        test("unrelated work", status["counts"] == {"in_flight": 1, "proposed": 1, "missing_link": 1})
        test("dependency", s.report(b)["linked"] and len(s.log[b]) == 4)
        test("missing stop", len(s.log[c]) == 1 and not s.report(c)["proposed"])
        test("lost delivery", len(s.log[a]) == 0 and s.pending[a] == first_data["request"])
        test("resume", s.receive(reply(first, "complete")) == "recorded")
        test("manual provenance", s.log[a][0]["reviewer"] is None and s.log[a][0]["op"] == "manual")
        old = s.head
        test("retry", s.receive(reply(first, "complete")) == "duplicate" and s.head == old)
        reject("contradiction", lambda: s.receive(reply(first, "incomplete")))
        second = s.issue(a)
        test("fresh handles", set(r.decode(second)["data"]["left"]).isdisjoint(first_data["data"]["left"]))
        s.withdraw(a)
        reject("withdrawal", lambda: s.receive(reply(second, "shared")))
        test("withdrawn", s.report(a)["status"] == "withdrawn" and not s.report(a)["proposed"])
        test("no rerun", s.work() == s.summary() and not s.pending)
        s.withdraw(b)
        test("late withdrawal", len(s.log[b]) == 4 and not s.report(b)["proposed"])
        saved = s.head
    with r.Session(db("one"), expected=saved) as s:
        test("restart", s.work()["head"] == saved)

    custom = plan(["scope", "method", "verify"], ("triage", "check"))
    traces = []

    def different(card):
        d = r.decode(card)
        traces.append(d)
        if d["data"]["topic"] == "verify":
            return reply(card, "abstain")
        return reply(card, "verifier" if d["role"] == "triage" or d["data"]["topic"] == "scope" else "methods")

    with r.Session(db("two"), custom) as s:
        reject("actor pin", s.work)
        s.work(overrides={"triage": different, "check": different}, pins=custom["reviewers"])
        test("new destination", s.report(a)["proposed"] == ["verifier"] and len(s.log[a]) == 4)
        test("difference", s.report(b)["status"] == "disagreement" and not s.report(b)["proposed"])
        test("dissent retained", [e["answer"] for e in s.log[b][-2:]] == ["verifier", "methods"])
        test("abstain", s.report(c)["status"] == "held" and len(s.log[c]) == 3)
        test("separate", len(traces) == 5 and all(set(x["data"]) == {"topic"} for x in traces))
        test("no score", all(not s.report(k)["admitted"] and s.report(k)["scientific_q"] is None
             and not s.report(k)["independent"] and not s.report(k)["dispatch"] for k in s.items))

    doc = plan(["analysis", "policy", "unknown"], ("cover",))
    problems = iter(("timeout", "stale", "success"))

    def broken(card):
        how = next(problems)
        if how == "timeout":
            raise TimeoutError
        if how == "stale":
            return reply(first, "complete")
        return reply(card, "complete")

    with r.Session(db("three"), doc) as s:
        s.work(overrides={"cover": broken}, pins=doc["reviewers"])
        test("partial failure", [s.log[k][-1]["answer"] for k in s.items] == ["timeout", "invalid", "hold"])
        test("reply accounting", s.summary()["responses"] == 3 and s.summary()["errors"] == 2)
        test("unknown", s.summary()["counts"] == {"held": 3})

    with r.Session(db("four"), plan(["scope"])) as s, r.Session(db("four")) as other:
        first = s.issue(a)
        reject("overlap", lambda: other.issue(a))
        s.receive(reply(first, "complete"))
        second = s.issue(a)
        s.receive(reply(second, "shared"))
        test("false dependency", s.report(a)["status"] == "disagreement" and not s.report(a)["proposed"])

    with sqlite3.connect(db("four")) as con:
        con.execute("UPDATE events SET body=? WHERE n=2", (b"{}",))
    con.close()
    reject("altered journal", lambda: r.Session(db("four")))
    for field, value in (("topic", "unrecognized"), ("source", "name"), ("anchor", False),
                         ("group", []), ("label", "private")):
        bad = plan(["scope"])
        bad["items"][0]["notes"][0][field] = value
        reject("input " + field, lambda: r.validate(bad))
    common = plan(["scope", "analysis"])
    common["items"][1]["notes"][0]["anchor"] = common["items"][0]["notes"][0]["anchor"]
    with r.Session(db("reused"), common) as s:
        test("same artifact", s.report(a)["linked"] and s.report(b)["linked"])
    bad = plan(["scope", "verify"])
    bad["items"][1]["notes"] = bad["items"][0]["notes"]
    reject("repeat source", lambda: r.validate(bad))
    bad = plan(["scope", "verify"])
    bad["items"][1]["ticket"] = a
    reject("repeat ticket", lambda: r.validate(bad))

    # Check an entire generated cohort without launching hundreds of processes.
    many = plan(["scope"] * 600, r.ROLES)
    answers = {"cover": "complete", "reuse": "unlinked", "triage": "paper_forensics"}

    def deterministic(card):
        return reply(card, answers[r.decode(card)["role"]])

    with r.Session(db("large"), many) as s:
        summary = s.work(deterministic, pins=many["reviewers"])
        test("600 generated", summary["responses"] == 1800 and summary["counts"] == {"proposed": 600})
    with r.Session(db("large"), expected=summary["head"]) as s:
        test("closed 600", s.work(deterministic, pins=many["reviewers"]) == summary)
    return dict(kind="generated", passed=len(passed), checks=passed, admissions=0, scientific_q=None)


if __name__ == "__main__":
    if sys.argv[1:] == ["example"]:
        print(r.encode(plan(["scope", "policy"])).decode())
    else:
        with TemporaryDirectory() as folder:
            print(r.encode(tests(folder)).decode())
