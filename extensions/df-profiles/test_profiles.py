"""Portable, deterministic software checks on generated truth tables only."""
from copy import deepcopy
from itertools import permutations, product
import json
from pathlib import Path
import runpy


def _need(ok, message):
    if not ok:
        raise AssertionError(message)


def _reject(fn, *args):
    try:
        fn(*args)
    except ValueError:
        return
    raise AssertionError("Malformed input was accepted")


def _hex(n, value):
    return format(value, f"0{((1 << n) + 3) // 4}x")


def _flatten(blocks, bits):
    # The last block occupies the low bits of the integer point.
    weights = list(product(*(range(b+1) for b in blocks)))
    truth = dict(zip(weights, bits, strict=True))
    value = 0
    for x in range(1 << sum(blocks)):
        point = x
        coords = []
        for b in reversed(blocks):
            coords.append((point % (1 << b)).bit_count())
            point >>= b
        value |= int(truth[tuple(reversed(coords))]) << x
    return _hex(sum(blocks), value)


def _restrict(value, axis, bit):
    """Fix one coordinate of a three-input truth table."""
    low = (1 << axis) - 1
    fixed = 0
    for x in range(4):
        index = (x & low) | (bit << axis) | ((x & ~low) << 1)
        fixed |= ((value >> index) & 1) << x
    return fixed


def _bad_results(good):
    yield None
    yield []
    yield {**good, "extra": 1}
    for key in good:
        yield {k: v for k,v in good.items() if k != key}
    for key in ("denominator", "tail_peak"):
        for value in (None, False, float(good[key]), -1, good[key]+1):
            yield {**good, key: value}
    rows = good["rows"]
    winners = good["maximizers"]
    _need(len(rows) >= 3 and len(winners) == 2, "Mutation fixtures require two winners")
    for bad in (rows[::-1], rows[1:], rows + rows[:1], tuple(rows), rows[:1]*len(rows)):
        yield {**good, "rows": bad}
    for bad in (None, [], winners[:1], winners[::-1], winners[:1]*2, tuple(winners), [False]):
        yield {**good, "maximizers": bad}
    first = rows[0]
    mass = first["mass"]
    _need(mass == [16, 0, 0], "Constant fixture")
    for bad in (None, {}, {**first, "bad": 0}, {"table": first["table"]},
                {**first, "table": False}, {**first, "table": rows[1]["table"]}):
        yield {**good, "rows": [bad]+rows[1:]}
    for bad in (None, tuple(mass), mass[:2], mass+[0], [16, False, 0], [16.0,0,0],
                [17,-1,0], [8,8,0], [0,0,16], [16,0,1]):
        yield {**good, "rows": [{**first, "mass": bad}]+rows[1:]}


def run():
    here = Path(__file__).resolve().parent
    # Load the adjacent portable modules without requiring site packages or
    # changing sys.path. Only the two small fixture APIs are called.
    explicit = runpy.run_path(str(here/"solver.py"))["solve"]
    direct = runpy.run_path(str(here/"oracle.py"))["verify"]
    compressed = runpy.run_path(str(here/"block_solve.py"))["solve"]
    adjacent = runpy.run_path(str(here/"block_check.py"))["verify"]

    def checked(task, solve, verify):
        n = task["dimension"] if "dimension" in task else sum(task["blocks"])
        _need(n in (1, 2, 3, 5, 6), "Unexpected fixture dimension")
        snapshot = deepcopy(task)
        result = solve(task)
        saved = deepcopy(result)
        _need(verify(task, result) is True, "Verifier returned a non-true result")
        _need(task == snapshot and result == saved, "Fixture mutation")
        return result

    stats = {}
    all_rows = {}
    for n, count in ((1,3), (2,6), (3,20)):
        doc = checked({"mode":"all", "dimension":n}, explicit, direct)
        all_rows[n] = {int(row["table"],16):row["mass"] for row in doc["rows"]}
        _need(len(all_rows[n]) == count, "Monotone family cardinality")
    stats["all_mode_rows"] = sum(map(len, all_rows.values()))

    known = [
        (1,0,[4,0]), (1,2,[0,4]), (1,3,[4,0]),
        (2,8,[4,8,4]), (2,10,[0,16,0]), (2,14,[4,8,4]),
        (3,0x80,[36,12,12,4]), (3,0xe8,[0,48,0,16]), (3,0xfe,[36,12,12,4]),
    ]
    for n,t,m in known:
        _need(all_rows[n][t] == m, "Hand-computed profile")
    stats["known_profiles"] = len(known)

    # A coordinate permutation and f*(x)=1-f(1-x) preserve the level masses.
    # Check every nonidentity permutation and dual of each three-input table.
    permuted = duals = restricted = identities = 0
    for t, mass in all_rows[3].items():
        dual = 0
        for x in range(8):
            dual |= (1-((t >> (7-x)) & 1)) << x
        _need(all_rows[3][dual] == mass, "Duality")
        duals += 1
        for perm in permutations(range(3)):
            if perm == (0,1,2):
                continue
            image = 0
            for x in range(8):
                y = sum(((x >> j) & 1) << i for i,j in enumerate(perm))
                image |= ((t >> y) & 1) << x
            _need(all_rows[3][image] == mass, "Permutation invariance")
            permuted += 1
        # Each restricted coefficient is half the sum or difference of the
        # corresponding two full coefficients. Squaring and adding both signs
        # cancels the cross term. Sum over the three choices of coordinate.
        totals = [0,0,0]
        for axis, bit in product(range(3), range(2)):
            part = all_rows[2][_restrict(t, axis, bit)]
            totals = [x+y for x,y in zip(totals, part, strict=True)]
            restricted += 1
        for j in range(3):
            _need(2*totals[j] == (3-j)*mass[j] + (j+1)*mass[j+1], "Restriction identity")
            identities += 1
    _need((permuted,duals,restricted,identities) == (100,20,120,60), "Transformation counts")
    stats.update(permutations=permuted, duals=duals, restrictions=restricted,
                 restriction_identities=identities, transformations=permuted+duals+restricted)

    def pair(blocks, tables):
        n = sum(blocks)
        compact = checked({"blocks":blocks,"tables":tables}, compressed, adjacent)
        names = {bits:_flatten(blocks,bits) for bits in tables}
        _need(len(set(names.values())) == len(tables), "Lossy expansion")
        full = checked({"dimension":n,"mode":"specified","tables":list(names.values())}, explicit, direct)
        expect = {v["table"]:v["mass"] for v in full["rows"]}
        got = {names[v["table"]]:v["mass"] for v in compact["rows"]}
        _need(got == expect and full["denominator"] == compact["denominator"]
              and full["tail_peak"] == compact["tail_peak"]
              and sorted(names[x] for x in compact["maximizers"]) == full["maximizers"], "Representation mismatch")
        if n <= 3:
            _need(all(all_rows[n][int(key,16)] == value for key,value in expect.items()), "Subset mismatch")
        return full, compact

    _need(_flatten([1,2], "000111") == "f0" and _flatten([2,1], "010101") == "aa", "Block order")
    # Singletons encode arbitrary functions. Use all three-input monotone
    # tables in reversed batches so representation-specific sorting matters.
    bits = [f"{t:08b}"[::-1] for t in reversed(all_rows[3])]
    pairs = []
    for i in range(0,20,4):
        pairs.append(pair([1,1,1], bits[i:i+4]))
    for blocks in ([5],[2,3],[3,2],[1,3,1],[2,1,2],[2,3,1],[1,2,3]):
        points = list(product(*(range(b+1) for b in blocks)))
        n = sum(blocks)
        predicates = [lambda x: sum(x) > 0, lambda x: sum(x) == n,
                      lambda x: sum(x) > n//2,
                      lambda x: sum((i+1)*v for i,v in enumerate(x)) >= 2]
        if len(blocks) == 1:
            predicates[-1] = lambda x: False
        tables = ["".join("1" if predicate(p) else "0" for p in points) for predicate in predicates]
        pairs.append(pair(blocks,tables))
    for doc in pairs[5]:
        _need(doc["tail_peak"] >= 104 and sum(row["mass"] == [900,20,40,40,20,4]
              for row in doc["rows"]) == 2, "Fifth-level mass")
    # The OR and AND pair alone distinguishes a full tail of 104 from 100.
    endpoints = pair([5], ["011111","000001"])
    _need(all(d["tail_peak"]==104 and len(d["maximizers"])==2 for d in endpoints), "Tail truncation")
    pairs.append(endpoints)
    task = {"dimension":2, "mode":"specified", "tables":["e","8","0"]}
    block = {"blocks":[2], "tables":["011","001","000"]}
    full, compact = pair(block["blocks"],block["tables"])
    pairs.append((full,compact))
    stats.update(paired_batches=len(pairs), paired_tables=sum(len(d["rows"]) for d,_ in pairs))
    _need((stats["paired_batches"], stats["paired_tables"]) == (14,53), "Paired counts")

    common = [None, [], True, {}, {"extra":0}]
    invalid = common + [{**task,"dimension":n} for n in (True,0,-1,10,2.0,None)]
    invalid += [{**task,"mode":v} for v in (None,"ALL","all",False)]
    invalid += [{**task,"tables":v} for v in ([], ["0"]*17, ["e","e"], ["E"], ["1"], ["00"],
                                                ["０"], ["-"], [1], ("8",))]
    invalid += [{"dimension":1,"mode":"specified","tables":["f"]}, {**task,"x":1}]
    bad_blocks = common + [{**block,"blocks":v} for v in ([],[True],[0],[-1],[2.0],[21],[19,2],(2,),[1,1,1,2])]
    bad_blocks += [{**block,"tables":v} for v in ([], ["000"]*5, ["011","011"], ["010"], ["0011"],
                                                   ["01"], ["０01"], ["002"], [1], ("001",))]
    bad_blocks += [{"blocks":[1,2],"tables":["001000"]}, {**block,"x":1}]
    rejected = mutated = 0
    for solve,verify,t,r,bad in ((explicit,direct,task,full,invalid),(compressed,adjacent,block,compact,bad_blocks)):
        for x in bad:
            _reject(solve,x)
            _reject(verify,x,r)
            rejected += 2
        for change in _bad_results(r):
            _reject(verify,t,change)
            mutated += 1
    for verify,t,r in ((direct,{"dimension":5,"mode":"specified","tables":["80000000","fffffffe"]},endpoints[0]),
                       (adjacent,{"blocks":[5],"tables":["011111","000001"]},endpoints[1])):
        _reject(verify,t,{**r,"tail_peak":100})
        mutated += 1
    _need((rejected,mutated)==(106,92), "Rejection counts")
    stats.update(invalid_task_rejections=rejected, result_mutants_rejected=mutated)
    return stats


if __name__ == "__main__":
    print(json.dumps(run(), sort_keys=True))
