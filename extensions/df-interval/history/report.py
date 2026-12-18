"""Deterministic aggregate report for one pinned public archive. Standard library only."""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
DEFAULT_LAB = HERE.parents[1] / "df-lab"
OUTPUT = HERE / "HISTORY.md"
ARCHIVE = "benchmarks/archive.json"
NATIVE = "frameworks/native.json"
PINS = {
    ARCHIVE: "bb6aeb6b8a3671620c00e94707580e494dad070de87a7ebba791efba3b3e8e35",
    NATIVE: "6448be525a72f704552f58f3e6d6ca3e7b9353fc23536b5e92e0053d9b7a60d6",
}
COUNTS = dict(triaged=600, scored_ids=416, unscored=184, readings=422)
STAGES = {():184, ("G0",):410, ("G0","G1"):6}
GRADES = ("0", "0.0", "0.25", "0.5")


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def unique(pairs):
    d = dict(pairs)
    require(len(d) == len(pairs), "duplicate key")
    return d


def pinned(name, raw):
    require(hashlib.sha256(raw).hexdigest() == PINS[name], "input pin mismatch")
    return json.loads(raw.decode("utf-8"), object_pairs_hook=unique)


def load(lab):
    return tuple(pinned(name, (lab/name).read_bytes()) for name in (ARCHIVE, NATIVE))


def validate(archive, native):
    require(archive["schema"] == "archive/1" and archive["kind"] == "historical"
            and native["schema"] == "public-native/1" and archive["source"] == native["commit"],
            "source mismatch")
    require(native["live"] is False and native["historicalAssumptionSet"] is None
            and native["taxonomy"] is None, "unexpected context")
    require(archive["counts"] == COUNTS and len(native["pins"]) == 18
            and all(re.fullmatch("[0-9a-f]{64}", h) for h in native["pins"].values()), "manifest")
    ids, events, stages, verdicts = set(), set(), Counter(), defaultdict(set)
    for i, row in enumerate(archive["records"], 1):
        require(set(row) == {"evaluator_family","pool_id","readings","source_row","source_verdict","verdict"}
                and type(row["source_row"]) is int and row["source_row"] == i, "roster order")
        require(row["pool_id"] and row["pool_id"] not in ids, "duplicate pool ID")
        ids.add(row["pool_id"])
        path, line = row["source_verdict"]
        require(type(line) is int and line > 0 and path in native["pins"] and path.endswith("-verdicts.jsonl")
                and line not in verdicts[path], "verdict reference")
        verdicts[path].add(line)
        gates = tuple(e["gate"] for e in row["readings"])
        require(gates in STAGES, "unexpected or duplicate stage")
        stages[gates] += 1
        for e in row["readings"]:
            require(set(e) == {"completeness","gate","line","raw_q","raw_reading"}
                    and type(e["line"]) is int and e["line"] not in events, "reading reference")
            require(e["completeness"] is None and repr(e["raw_q"]) in GRADES
                    and e["raw_reading"] in ("FLAT","NOT-RUN","STATEMENT-MISMATCH"), "reading shape")
            events.add(e["line"])
    require(len(ids) == COUNTS["triaged"] and stages == STAGES and
            len(ids)-stages[()] == COUNTS["scored_ids"] and stages[()] == COUNTS["unscored"],
            "population")
    require(events == set(range(1,COUNTS["readings"]+1)), "reading lines")
    require(set(verdicts) == {p for p in native["pins"] if p.endswith("-verdicts.jsonl")}
            and all(lines == set(range(1,len(lines)+1)) for lines in verdicts.values()), "verdict lines")
    return {key:len(lines) for key,lines in verdicts.items()}


def table(headers, rows):
    def line(cells):
        return "| " + " | ".join(map(str,cells)) + " |"
    return "\n".join([line(headers), line(["---"]*len(headers)), *(line(row) for row in rows)])


def coverage(records, key, label):
    groups = defaultdict(list)
    for row in records:
        groups[row[key]].append(row)

    def count(name, rows):
        lengths = Counter(len(r["readings"]) for r in rows)
        return [name,len(rows),len(rows)-lengths[0],lengths[0],lengths[1],lengths[2],
                lengths[1]+2*lengths[2]]

    data = [count(k, groups[k]) for k in sorted(groups)]
    data.append(count("Total",records))
    return table([label,"IDs","Scored IDs","No reading","One","Two","Readings"], data)


def render(archive, native):
    files = validate(archive,native)
    rows = archive["records"]
    frequency = Counter((e["gate"],e["raw_reading"],repr(e["raw_q"])) for r in rows for e in r["readings"])
    distribution = []
    for stage, reading in sorted({(a,b) for a,b,_ in frequency}):
        counts = [frequency[stage,reading,q] for q in GRADES]
        distribution.append([stage,reading,*counts,sum(counts)])
    totals = [sum(row[i] for row in distribution) for i in range(2,7)]
    require(totals == [53,1,181,187,422], "raw grade counts")
    distribution.append(["Total","All",*totals])
    repeats = Counter((r["evaluator_family"],r["verdict"]) for r in rows if len(r["readings"])>1)
    require(repeats == {("SDP","CONTINUE"):6}, "repeat accounting")
    desk = Counter(r["verdict"] for r in rows if r["evaluator_family"]=="DESK")
    require(desk == {"DESK":174,"DESK-REASSIGN?":2,"INCUMBENT-SKIP":1}, "desk breakdown")
    sources = [[name,"Input",digest] for name,digest in PINS.items()]
    for name,digest in sorted(native["pins"].items()):
        amount = files.get(name, {"pool/pool.jsonl":len(rows), "pool/results.jsonl":sum(frequency.values())}.get(name,"—"))
        sources.append([name,amount,digest])
    parts = [
        "# Historical evidence inventory",
        f"**{len(rows)} IDs were triaged.** {COUNTS['scored_ids']} have at least one archived reading and "
        f"{COUNTS['unscored']} have none. The {COUNTS['readings']} readings include 416 at G0 and six at G1. "
        "Every G1 row follows a G0 row for the same ID. All six such IDs are in SDP with the original verdict CONTINUE.",
        "The report counts a scored ID as the archive does, including records marked NOT-RUN. "
        "A missing reading remains missing. No reading, verdict or grade has been inferred or reassigned.",
        "## Coverage by evaluator family",
        coverage(rows,"evaluator_family","Family"),
        "One and Two count IDs by number of reading rows. Each ID appears in one family. "
        "The DESK family contains 174 DESK verdicts, two DESK-REASSIGN? verdicts and one INCUMBENT-SKIP verdict.",
        "## Coverage by original verdict",
        coverage(rows,"verdict","Verdict"),
        "These are the same 600 IDs grouped a second way. The labels retain their source spelling, including KILL.",
        "## Reading rows by gate and raw grade",
        table(["Gate","Raw reading",*(f"q = {q}" for q in GRADES),"Rows"],distribution),
        "Across both stages the original labels total 415 FLAT, six NOT-RUN and one STATEMENT-MISMATCH. "
        "The two zero columns preserve the source spellings of numeric zero. All 422 completeness fields are null. "
        "The archive has zero duplicate IDs, zero reused reading lines and zero repeated ID and gate pairs. "
        "Repeated labels across gates provide no independent corroboration.",
        "## Source and provenance",
        f"Repository `{native['repository']}` · edition `{native['edition']}`\n\n"
        f"Commit `{native['commit']}`\n\nTree `{native['tree']}`",
        "The historical assumption set and taxonomy are unrecorded in the supplied manifest. "
        "The archive retains the pool row in `source_row`, the verdict file and line in `source_verdict` "
        "and the result line in each reading’s `line` field. Row references use one-based numbering.",
        "The first two digests were checked against the input bytes. Other digests are reproduced from the manifest. "
        "The second column counts archive references where available. A dash means no row count is asserted.",
        table(["File","References","SHA-256"],sources),
        "## Reproduce",
        "From the package root, use Python 3.11 or later. Both commands run offline with the standard library.",
        "```text\npython -B extensions/df-interval/history/report.py --check\n"
        "python -B extensions/df-interval/history/test_report.py\n```",
        "Use `--write` in place of `--check` to regenerate HISTORY.md. "
        "Both scripts accept `--lab` followed by the directory containing benchmarks and frameworks."
    ]
    return ("\n\n".join(parts)+"\n").encode("utf-8")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--lab",type=Path,default=DEFAULT_LAB)
    mode = cli.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write",action="store_true")
    mode.add_argument("--check",action="store_true")
    args = cli.parse_args()
    try:
        result = render(*load(args.lab))
        require(not OUTPUT.is_symlink(), "unexpected report link")
        if args.write:
            OUTPUT.write_bytes(result)
        require(OUTPUT.read_bytes() == result, "report drift")
    except OSError:
        cli.exit(1,"Input or report file unavailable.\n")
    except ValueError as error:
        cli.exit(1,f"Check failed. {error}\n")
    print("HISTORY.md",hashlib.sha256(result).hexdigest())


if __name__ == "__main__":
    main()
