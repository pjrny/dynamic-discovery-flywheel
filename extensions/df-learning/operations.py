"""Read-only calibration and operations checks for one frozen public edition."""
from collections import Counter, defaultdict
import csv
from decimal import Decimal as D
import hashlib
import json
import re

PINS = {
    "pool/pool.jsonl":"51f51a88a1cd0ee707d80843b4cc8467e28c0c0170aabb24a5b21b93a12debf0",
    "pool/results.jsonl":"60c737517ebd35c8292c373e046efa58ed188cfdbc0c93377ec49e974cfa0fd5",
    "pool/clusters.jsonl":"bc3667c6f70e57c1363843f7fa5019c7d2e59e57d573a59996d0447a7d0a0106",
    "state/gate-ledger.csv":"98f9f3307c2206ad74c0a24690911055b3981e5697c2597a4c96929ba225a194",
    "state/cost-ledger.csv":"e40f16404b14835a51cd71207b8a2a2c4c8d560d0a32af085cd118099022c5f9",
    "state/signals.jsonl":"3ed69ab368d052c6ab4d0ba65a9fc39b30228509a9c83c0d048db07fb38d1e33",
    "docs/risk-reward-layer.md":"370a7a9ea19991ae03629ae653ee2ef7bec7fb4cad3335a840c3418ea8061f3d",
    "docs/meta-metric-spec.md":"74fe8d92d033bb824aba4a19dcc2ae4f4cca5cc02bd1f827d64007c76c61fadc",
    "docs/governance-v2-enacted.md":"66a9b87e96540764f25c4d5e3bd238c6be50a6431691c7f2604061f40a91f052",
    "artifacts/signal-map-expanded-cycle1.md":"a53bb54c5a0a9dd6e0ca3fc5132e73dd6536d98c07148c182e2f4a22511b31b6",
    "artifacts/cd-sdp1-first-clarabel-pass.md":"716d1f42e5b1842334e83033ec6399615f024a8f2818dd6f86532556009b51cd",
    "artifacts/quick-sweep-600-report.md":"1cb631d210b2e9fa32c5ad5f7fd8e6866c259d9ab8fbff6eb74f7b2856b5265b",
    "state/nb-fragments/nb1-results.jsonl":"7355476c9918d4f87522ac1de96e58b5580e28aa483a778896451347984b4233",
    "state/nb-fragments/nb2-results.jsonl":"eeac6db16b7a53ba21eee321eb0796798d7312d44348d9497a71ecdd33525797",
    "state/nb-fragments/nb3-results.jsonl":"c083a7f924b211c0e42f73e5b096d777dab4b46453b25483b732a0fffe376e62",
    "state/nb-fragments/nb4-results.jsonl":"c9dd9835f689fa6d4f8a6e801945685ae8996643722d9a05ae2cecefe13f3f91",
    "state/nb-fragments/nb5-results.jsonl":"edb5551b78abeb47d48f5c711cba61be4b9aedbac10acde06fd20b62d7bec10a",
}
FILES = tuple(PINS)
POSTURES = {
    "conservative":(D("-.10"),D(".35")),
    "logical":(D("0"),D(".25")),
    "machiavellian":(D(".15"),D(".20")),
    "overexcited":(D(".30"),D(".15")),
}


def need(test, label):
    if not test:
        raise ValueError(label)


def cohort(batch):
    if batch.startswith(("EA-","EB-","EC-")):
        return "EC1"
    if batch.startswith("QS-"):
        return "QS"
    if batch.startswith("NB-"):
        return "NB"
    if batch == "CD-SDP1":
        return batch
    need(re.fullmatch(r"(W[234]-)?B[1-6]",batch), "unknown batch")
    return "W1-4"


def costs(lines):
    # Preserve physical line numbers. Interior unquoted commas make individual
    # descriptions unsafe to split. Extract only unambiguous bookkeeping fields.
    header = "date,batch,path,function,class,actual_usd,notes"
    alt = "batch,entry_or_scope,cost_class,usd"
    need(lines[0] == header, "cost header")
    headers, extra, short, shifted, entries = [], [], [], [], []
    compact = False
    for i, text in enumerate(lines[1:], 2):
        if text == alt:
            headers.append(i)
            compact = True
            continue
        row = next(csv.reader([text], strict=True))
        if len(row) == 4:
            need(compact and row[0] in ("QS-SDP","QS-SMALL"), "compact cost")
            batch, _, size, usd = row
            short.append(i)
        else:
            compact = False
            need(len(row) >= 7 and re.fullmatch(r"2026-12-0[89]",row[0]), "cost row")
            batch = row[1]
            positions = [j for j in range(4,len(row)-2) if row[j] in ("S","M","L","XL")
                         and re.fullmatch(r"\d+(\.\d+)?",row[j+1])]
            need(len(positions)==1, "ambiguous cost fields")
            pos = positions[0]
            size, usd = row[pos:pos+2]
            if len(row)>7:
                extra.append(i)
            if pos!=4:
                shifted.append(i)
        need(size=="S" and D(usd)==0, "unexpected cost class or amount")
        entries.append((i,batch,cohort(batch)))
    counts = Counter(k for _,_,k in entries)
    need(headers==[64,74] and len(short)==7 and len(extra)==34 and len(shifted)==11 and
         counts == {"W1-4":35,"EC1":15,"QS":27,"NB":29,"CD-SDP1":3}, "cost reconstruction")
    return dict(physical_lines=len(lines), data_rows=len(entries), class_S=len(entries), external_usd=0,
                extra_headers=headers, undated_compact_lines=short, extra_field_lines=extra,
                class_shift_lines=shifted, by_cohort=dict(counts), by_batch=dict(Counter(x[1] for x in entries)),
                burn_down_markers=sum("burn-down" in s.lower() for s in lines),
                qs_reported_rows=29, qs_data_rows=counts["QS"], qs_header_lines_excluded=headers,
                basis="Quick Sweep report lines 84–88 counts 29 lines. Cost ledger lines 52–80 include two four-field headers. Seven compact rows lack dates.",
                limits="Class S is a planning unit. No reliable per-case or aggregate CPU, elapsed time or solver hours. No USD-normalized yield.")


def value_bands(lines):
    # CD-SDP1 table lines 100–111 has twelve component predictions but only six gate rows.
    need("VALUE band" in lines[95], "CD convention")
    out = defaultdict(list)
    for i in range(100,112):
        label, band, measured, verdict, _ = [x.strip() for x in lines[i-1].strip("|").split("|")]
        lo,hi = map(D,band.strip("[]").split(","))
        hit = lo <= D(measured) <= hi
        need(verdict.strip("*")==("yes" if hit else "no"), "CD component")
        key = label.split()[0].replace("599-1AB","599")
        out[key].append((i,hit))
    need(sum(map(len,out.values()))==12 and sum(hit for values in out.values() for _,hit in values)==10,
         "component accounting")
    return out


def direction(error):
    if error is None:
        return None
    return "down" if error>D(".10") else "up" if error<D("-.10") else "unchanged"


def within(declared, realised, band):
    return abs(declared-realised) <= band


def implied(prior, posture):
    return min(D(1),max(D(0), prior+POSTURES[posture][0]))


def calibration(rows):
    summary = {}
    for posture in POSTURES:
        sub = [v for v in rows if v["posture"]==posture]
        def mean(field):
            return sum(D(v[field]) for v in sub)/len(sub) if sub else None
        declared, realised = mean("declared_q"), mean("realised_q")
        err = declared-realised if sub else None
        summary[posture] = dict(gates=len(sub), on_target=sum(v["on_target"] for v in sub),
            mean_declared=float(declared) if sub else None, mean_realised=float(realised) if sub else None,
            signed_error=float(err) if sub else None, rule_offset_direction=direction(err))
    return summary


def gate_view(lines, results, families, bands):
    lookup = {(r["date"],r["batch"],r["entry"]):(i,r) for i,r in enumerate(results,1)}
    need(len(lookup)==len(results)==422, "ambiguous result join")
    need(lines[0]=="date,batch,gate,posture,declared_q,band,realised_q,on_target,tries_used,reward,notes", "gate header")
    rows, matched, occurrences, extra = [], set(), Counter(), []
    for line,text in enumerate(lines[1:],2):
        fields = next(csv.reader([text], strict=True))
        need(len(fields)>=11, "gate row")
        if len(fields)>11:
            extra.append(line)
        date,batch,key,p,decl,band,real,flag,tries,reward = fields[:10]
        group = cohort(batch)
        q,d,h = D(real),D(decl),D(band)
        recorded = flag=="true"
        occurrences[group,key]+=1
        need(flag in ("true","false") and reward == ("bonus-slot-next-cycle" if recorded else "")
             and 1 <= int(tries) <= 3 and p in POSTURES and h==POSTURES[p][1], "gate fields")
        join = (date,batch,key)
        loc,r = lookup.get(join,("",None))
        is_value = group=="CD-SDP1"
        need(bool(r)==(key in families) and group in ("EC1","CD-SDP1"), "roster")
        if r:
            need(join not in matched and r["posture"]==p and D(str(r["q"]))==q, "pool discrepancy")
            matched.add(join)
        else:
            need(batch in ("EC-K1","EC-K5"), "unresolved nonpool identity")
        expected = implied(D(str(r["prior_mean"])),p) if r and not is_value else None
        test = within(d,q,h)
        if is_value:
            components = bands["FIN-12/497" if key in ("FIN-12","497") else key]
            need(recorded==all(hit for _,hit in components), "CD row vs component bands")
        else:
            components = []
            need(test == recorded and (expected is None or expected==d), "EC1 declaration or reward")
        rows.append(dict(gate_line=line,date=date,batch=batch,cohort=group,gate_identity=key,
            pool_line=loc,family=families.get(key,""),pool_stage=r["gate"] if r else "",
            posture=p,declared_q=decl,band=band,realised_q=real,on_target=recorded,
            tries_used=int(tries),reward=reward,target_basis="value_band" if is_value else "q_band",
            q_band_arithmetic=test,raw_prior=r["prior_mean"] if r else "",
            expected_declared_q=str(expected) if expected is not None else "",
            declaration_check="value_band_excluded" if is_value else "prior_offset_matches" if r else "no_pool_prior",
            component_lines=",".join(str(i) for i,_ in components),
            correction_documented=bool(r and "correction" in r)))
    missing = [r for r in results if (r["date"],r["batch"],r["entry"]) not in matched]
    ec = [r for r in rows if r["cohort"]=="EC1"]
    cd = [r for r in rows if r["cohort"]=="CD-SDP1"]
    divergence = [r["gate_identity"] for r in rows if r["q_band_arithmetic"] != r["on_target"]]
    need(len(ec)==70 and len(cd)==6 and len(matched)==73 and len(missing)==349
         and all(cohort(r["batch"])=="QS" for r in missing) and divergence==["599","LV-05"]
         and len(occurrences)==76 and all(r["tries_used"]==1 for r in rows), "gate accounting")
    coverage = {p:dict(pool_events=len(rr), gate_rows=sum((v["date"],v["batch"],v["entry"]) in matched for v in rr))
                for p in ("EC1","QS","CD-SDP1") for rr in [[r for r in results if cohort(r["batch"])==p]]}
    info = dict(rows=len(rows), extra_note_fields_on_lines=extra, matched_pool_events=len(matched),
        matched_pool_ids=len({r["gate_identity"] for r in rows if r["pool_line"]}),
        nonpool_incumbent_rows=len(rows)-len(matched), missing_pool_gate_rows=len(missing),
        missing_by_batch=dict(Counter(r["batch"] for r in missing)), coverage=coverage,
        missing_note="QS result rows state a posture but supply no gate ledger declaration, band, tries or reward. No values were reconstructed.",
        recorded_bonus_slots=sum(bool(r["reward"]) for r in rows), reward_flag_mismatches=0,
        tries_histogram={"1":len(rows)}, recorded_try_cap_violations=0,
        tries_limit="Three per identity per cycle. One recorded try per covered identity. Neither unlogged attempts, actual priority reuse nor bonus redemption can be audited.",
        ec1_postures=calibration(ec), ec1_pool_postures=calibration([v for v in ec if v["pool_line"]]),
        ec1_hits=sum(v["on_target"] for v in ec),
        ec1_note="Risk layer lines 53–93 uses declared minus realised. EC1 recap lines 112–136 prints the opposite bias sign and discusses default use. Offset directions here are arithmetic only. No chronological proof of preregistration.",
        cd_sdp1=dict(rows=len(cd), recorded_hits=sum(v["on_target"] for v in cd),
            component_hits=10, component_predictions=12, q_band_arithmetic_disagreements=divergence,
            note="CD report lines 96–113 uses predicted values. The six row flags agree with all components hit per identity. FIN-12 and 497 share one BV run. Do not pool with q calibration."))
    return rows,info


def yield_view(cost, results, fragments):
    # Numerators and denominators share cohort boundaries. Only the first two
    # groups are cycle-level baselines. Preserve the different source units.
    def row(group,n,basis,interpretation):
        den = cost["by_cohort"][group]
        return dict(scored_rows=n, cost_rows=den, rows_per_cost_row=n/den, basis=basis, unit=interpretation)
    by = Counter(cohort(x["batch"]) for x in results)
    need(by=={"EC1":67,"QS":349,"CD-SDP1":6} and len(fragments)==27, "cohort counts")
    return {
        "W1-4": row("W1-4",26,"Meta-metric spec lines 91–96, reported numerator. Cost lines 2–36.","four-week baseline"),
        "EC1": row("EC1",by["EC1"]+3,"Gate ledger lines 2–71, including three incumbent gates. Cost lines 37–51 include setup, watch, recap and unscored RT-2.","closed cycle"),
        "QS": row("QS",by["QS"],"Pool G0 events including six NOT-RUN and one statement mismatch. Cost lines 52–80 excluding headers.","sweep accounting only"),
        "NB": row("NB",len(fragments),"Five separate fragment files and cost lines 81–109. Includes second looks and verification, never appended here to pool results.","fragment accounting only"),
        "CD-SDP1":row("CD-SDP1",by["CD-SDP1"],"Six G1 rows and cost lines 110–112. Shared runs count by recorded gate.","batch accounting only"),
        "limits":"Recorded events per class-S cost row per meta spec lines 75–100. An event may document scope alone. No efficiency, novelty or independent success claim. No combined yield or threshold changes.",
    }


def signal_view(records,results,fragments):
    weekly = [(i,r) for i,r in enumerate(records,1)
              if r["batch"] in ("B4","W2-B6","W3-B5","W4-B5") and r["problem"] in ("K1","K2","K3","K4","K5")]
    external = [i for i,v in weekly if v["signal"]=="ORTHOGONAL"]
    counts = Counter(v["signal"] for _,v in weekly)
    need(len({(v["batch"],v["problem"]) for _,v in weekly})==20
         and counts=={"FLAT":15,"NO-SIGNAL-YET":2,"ORTHOGONAL":3} and external==[14,26,36]
         and all(v["problem"]=="K2" and v["detector"].startswith("external") for i,v in weekly if i in external),
         "weekly signal map")
    need(len(records)==53 and sum("detector" in v for v in records)==40 and
         "CONFIRMED-band candidates 0/2000" in records[31]["evidence"] and
         "FLAG-band 1/2000" in records[31]["evidence"] and "14/14 PASS" in records[49]["signal"],
         "signal coverage")
    by = Counter(r["reading"] for r in results)
    nb = Counter(x["reading"] for x in fragments)
    need(by=={"FLAT":415,"NOT-RUN":6,"STATEMENT-MISMATCH":1} and nb=={"FLAT":26,"NON-FLAT":1},
         "reading counts")
    return dict(records=len(records), with_detector_evidence_and_artefacts=sum(
        all(k in v for k in ("detector","evidence","artefacts")) for v in records),
        summary_only=sum("detector" not in v for v in records),
        portfolio_rows=sum(v["problem"]=="PORTFOLIO" for v in records),
        margin_field_rows=sum(any(k in v for k in ("statistic","threshold","margin_orders")) for v in records),
        weekly=dict(problem_weeks=len(weekly), counts=dict(counts), external_lines=external, external_events=1,
                    internal_nonflat=0, including_no_signal_denominator=20, excluding_no_signal_denominator=17,
                    note="Four compilation batches only. All three external readings concern the same family 161 event per meta spec lines 91–96."),
        pool_readings=dict(by), zero_q_with_flat_label=sum(v["q"]==0 and v["reading"]=="FLAT" for v in results),
        pool_completeness_fields=sum("completeness" in v for v in results),
        pool_nonflat_count=0, verified_negative_count=None,
        separate_nb_readings=dict(nb), nb_nonflat_sources=[v["entry"] for v in fragments if v["reading"]=="NON-FLAT"],
        limits="Free text, process events, external watches and portfolio summaries cannot supply a common denominator. Zero literal NON-FLAT pool readings does not verify 415 negative results.")


def tests():
    """Boundary checks on invented values. No dispatch, scoring or writes."""
    checks = [
        within(D(".25"),D(".5"),D(".25")), not within(D(".25"),D(".5001"),D(".25")),
        direction(D(".10"))=="unchanged", direction(D("-.10"))=="unchanged",
        direction(D(".1001"))=="down", direction(D("-.1001"))=="up", direction(None) is None,
        implied(D(".05"),"conservative")==0, implied(D(".95"),"overexcited")==1,
        implied(D(".3"),"machiavellian")==D(".45")]
    need(all(checks),"rule boundary tests")
    return len(checks)


def collect(files):
    """Consume pinned raw public blobs. Return the original gate events and a private audit summary."""
    src = {}
    for key,pin in PINS.items():
        data = files.get(key)
        need(type(data) is bytes and hashlib.sha256(data).hexdigest()==pin, "missing or changed public input "+key)
        src[key] = data.decode("utf-8").splitlines()
    def lines(key):
        return [json.loads(s) for s in src[key]]
    roster = [r["id"] for r in lines("pool/pool.jsonl")]
    families = {v["id"]:v["family"] for v in lines("pool/clusters.jsonl")}
    results = lines("pool/results.jsonl")
    need(len(roster)==len(set(roster))==600 and set(roster)==set(families)
         and {r["entry"] for r in results}<=set(roster) and len({r["entry"] for r in results})==416,
         "native universe")
    frags = [v for i in range(1,6) for v in lines(f"state/nb-fragments/nb{i}-results.jsonl")]
    fragment_matches = [v for v in frags if v["entry"] in families]
    need(len(fragment_matches)==23 and len({v["entry"] for v in fragment_matches})==13 and
         all(v["agree"] is True for v in frags if v["batch"]=="NB-2"),"fragment identity")
    expense = costs(src["state/cost-ledger.csv"])
    bands = value_bands(src["artifacts/cd-sdp1-first-clarabel-pass.md"])
    gates,gate_summary = gate_view(src["state/gate-ledger.csv"], results, families, bands)
    signals = signal_view(lines("state/signals.jsonl"),results,frags)
    need(gate_summary["ec1_hits"]==60 and gate_summary["recorded_bonus_slots"]==64 and
         gate_summary["ec1_postures"]["logical"]["rule_offset_direction"]=="up" and
         gate_summary["ec1_postures"]["overexcited"]["signed_error"] is None, "historical standings")
    gaps = {
        "detector":dict(holdout_control_count=2000, FLAG_candidates=1, CONFIRMED_candidates=0,
            FLAG_rate=1/2000, CONFIRMED_rate=0, reference="state/signals.jsonl line 32 and meta spec lines 65–72",
            nb2_disagreements=0,nb2_controls=14,nb2_live_evaluations=13,nb2_positive_predictive_value=None,
            note="NB-2 line 50 is a different detector. Agreement on all observed cases supplies no flagged positives to estimate positive predictive value. No common versioned control denominator or cross-cycle precision test."),
        "coverage":dict(w1_4_documented_paths=20,w1_4_documented_total=25,
            ec1_scored_pool_entries=67,ec1_pool_size=300,
            note="Meta spec lines 91–96 reports path coverage. Cost ledger line 51 reports EC1 entry coverage on the earlier 300 roster. Later pool entry counts do not measure path coverage."),
        "reuse":dict(w1_4_reported_reused=5,w1_4_reported_built=9,w1_4_reported_reuse_events=6,
            later_distinct_evaluator_rate=None,sharing_rate=None,
            note="Meta spec lines 102–127 is a hand count. EC1 recap lines 107–110 reports an entry share, a different measure. No complete built-to-foreign-use ledger or endpoint family crosswalk. Reward also requires q at least 0.25 and detector precision veto clearance."),
        "culture":dict(qs_reported_kill=33,qs_reported_verdicts=600,qs_reported_retired_share=33/600,
            prune_value=None, reversal_rate=None, burn_down_comparison=None, calibration_trend=None,
            note="Quick Sweep report lines 15–22 and governance section 5. Historical KILL is retained. No prune amounts, revocation and reopening history or comparable calibration series. No cost marker for burn-down. Never infer a label retrospectively. Report-only under meta spec section 6."),
    }
    summary = dict(source_sha256=dict(PINS), gates=gate_summary, costs=expense, signals=signals,
        yield_by_cohort=yield_view(expense, results, frags),
        nb_fragments=dict(rows=len(frags),pool_id_rows=len(fragment_matches),
            distinct_pool_ids=len({v["entry"] for v in fragment_matches}),by_batch=dict(Counter(v["batch"] for v in frags)),
            note="No NB rows in the gate ledger. NB-1 and NB-2 overlap on ten identities. NB fragment rows stay separate from the 422 pool events."),
        instrumentation=gaps, boundary_tests=tests(), new_scores=0, ledger_changes=0)
    return {"summary":summary, "gate_rows":gates}
