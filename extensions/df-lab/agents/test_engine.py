"""Run with python -B -m agents test. Inputs are synthetic only."""
from dataclasses import replace
from unittest.mock import patch
import unittest

from .engine import AXES, GRAPH, Session, binding, brief, demonstrate, isolated, operator_choice, proposals
from .worker import ROLES, Hold, deny_io, encode, parse, pin, role_spec, operation

TASK = {"n": 10}
CHECK = {"n": 10, "total": 55, "low": 1, "high": 10}


QUOTA = {"remaining": 1, "overlap": False}
METHOD = {"request": True, "lead": True, "known": True}


def planned(axes=AXES, *, prediction=True, quota=True, **options):
    """Build real controller receipts, substituting only the worker transport in setup."""
    s = Session(**options)
    with patch("agents.engine.isolated", side_effect=lambda f, _: operation(f["role"], f["input"])):
        if quota:
            s.run("coordinator", QUOTA)
        source = s.run("paper_forensics", {"revision": 1, "anchor": 1})
        lead = s.run("discovery", {**source, "witness": False})
        known = s.run("taxonomy", {"axes": axes})
        graph = s.run("projector", {"graph": GRAPH})
        audit = s.run("blind_audit", graph)
        match = s.run("blind_match", graph)
        broker = s.run("blind_broker", {**audit, "transfer": s.mode["transfer"] and match["transfer"]})
        plan = s.run("methods", {**lead, **known, **broker})
        if prediction:
            s.run("predictor", plan)
    return s


class Tests(unittest.TestCase):
    def test_complete_pipeline(self):
        result = demonstrate({"challenge": brief()["challenge"], "transfer": True})
        self.assertEqual(set(ROLES), {r["role"] for r in result["receipts"]})
        self.assertEqual(result["state"], "review")
        self.assertEqual(result["artifact"]["total"], 55)
        self.assertEqual(result["suggested_width"], 2)
        self.assertIsNone(result["grade"])
        self.assertEqual(result["admissions"], 0)
        self.assertEqual(result["model_calls"], 0)
        self.assertEqual(len(result["receipts"]), 18)
        self.assertLess(len(result["receipts"]), result["pins"]["max_starts"])

    def test_abstain_stops_before_solver(self):
        result = demonstrate(adapter="abstain")
        self.assertEqual(result["state"], "held")
        self.assertNotIn("solver", {r["role"] for r in result["receipts"]})

    def test_operator_only_proposes(self):
        reply = {"challenge": brief()["challenge"], "transfer": False}
        self.assertFalse(operator_choice(reply))
        self.assertRaises(Hold, operator_choice, reply, True)
        for bad in [{"approved": True}, {"grade": 1}, {"challenge": "bad"}, {"transfer": 1}]:
            self.assertRaises(Hold, operator_choice, {**reply, **bad})
        self.assertRaises(Hold, demonstrate, reply, "structural")

    def test_operator_and_blind_input_leakage(self):
        self.assertEqual(set(brief()["input"]), {"graph"})
        for key in ("title", "source", "identity", "score", "verdict", "run_id", "path"):
            self.assertRaises(Hold, Session().run, "blind_audit", {"graph": {**GRAPH, key: "x"}})
        self.assertRaises(Hold, Session().run, "blind_match", {"graph": GRAPH, "reply": "hidden"})

    def test_worker_checks_frames_independently(self):
        msg = {"role": "solver", "contract": pin(role_spec("solver")), "input": TASK}
        for bad in ({"input": {"n": 1, "leak": "extra"}}, {"contract": "old"}, {"authority": True}):
            self.assertRaises(Hold, isolated, {**msg, **bad}, Session().pins["worker"])

    def test_worker_process_boundaries(self):
        import subprocess
        with patch("agents.engine.subprocess.run", wraps=subprocess.run) as spawn:
            Session().run("coordinator", QUOTA)
        args, kwargs = spawn.call_args
        self.assertEqual(args[0][1:4], ["-I", "-S", "-B"])
        self.assertEqual(kwargs["env"], {})
        self.assertFalse(kwargs["shell"])
        frame = parse(kwargs["input"])
        self.assertEqual(set(frame), {"role", "input", "contract"})
        self.assertEqual(frame["input"], QUOTA)
        for event in ("open", "socket.connect", "subprocess.Popen", "import", "os.system"):
            self.assertRaises(Hold, deny_io, event, ())

    def test_grants_are_session_bound(self):
        s = Session()
        grant = s.issue("coordinator", "coordinator", QUOTA)
        for forged in (replace(grant), replace(grant, actor="verifier"), replace(grant, data=encode({"n": 9}))):
            self.assertRaises(Hold, s.execute, forged)
        self.assertRaises(Hold, Session().execute, grant)
        self.assertRaises(Hold, s.run, "governance", {"checked": True, "ready": True})

    def test_duplicate_and_collision(self):
        s = planned()
        prior = len(s.receipts)
        first = s.run("solver", TASK)
        first["total"] = 0
        self.assertEqual(s.run("solver", TASK)["total"], 55)
        self.assertEqual(len(s.receipts), prior + 1)
        self.assertRaises(Hold, s.run, "solver", {"n": 9})
        self.assertRaises(Hold, s.issue, "renamed", "solver", TASK)
        self.assertRaises(Hold, parse, b'{"n": 1, "n": 2}')
        self.assertRaises(Hold, parse, b" " * 4097)

    def test_axes(self):
        s = Session()
        self.assertFalse(s.run("taxonomy", {"axes": [["A8", "V1"]]})["known"])
        self.assertRaises(Hold, s.issue, "dup", "taxonomy", {"axes": [["A1", "V1"], ["A1", "V2"]]})
        self.assertRaises(Hold, s.issue, "bad", "taxonomy", {"axes": [["A1", "hidden"]]})

    def test_graph_controls(self):
        collision = {"nodes": ["N1", "N1"], "edges": []}
        self.assertRaises(Hold, Session().run, "projector", {"graph": collision})
        for edges in ([["N1", "R1", "N2"]], GRAPH["edges"] + [["N2", "R1", "N1"]]):
            s = Session()
            projected = s.run("projector", {"graph": {**GRAPH, "edges": edges}})
            self.assertTrue(s.run("blind_audit", projected)["gap"])

    def test_registry_namespace_and_governance_version(self):
        for key in ("registry", "governance", "assumptions", "roles", "controls"):
            s = Session()
            grant = s.issue("coordinator", "coordinator", QUOTA)
            if key == "registry":
                s.pins[key]["namespace"] = "new/axes"
            else:
                s.pins[key] = "changed"
            self.assertRaises(Hold, s.execute, grant)
            self.assertFalse(s.receipts)

    def test_role_contract_changes(self):
        s = Session()
        pending = s.issue("coordinator", "coordinator", QUOTA)
        _, fields, out = ROLES["solver"]
        with patch.dict(ROLES, {"solver": ("replacement", fields, out)}):
            self.assertRaises(Hold, s.execute, pending)
        with patch.dict(ROLES, {"solver": ("replacement", fields, out + " leaked:flag")}):
            self.assertRaises(Hold, s.execute, pending)

    def test_withdrawal_blocks_start_and_replay(self):
        for started in (False, True):
            s = Session()
            grant = s.issue("coordinator", "coordinator", QUOTA)
            if started:
                s.execute(grant)
            s.withdraw(grant)
            self.assertRaises(Hold, s.execute, grant)
            self.assertRaises(Hold, s.issue, "paper_forensics", "paper_forensics", {"revision": 1, "anchor": 1})
            self.assertEqual(len(s.receipts), int(started))

    def test_withdrawal_during_execution(self):
        s = Session()
        grant = s.issue("coordinator", "coordinator", QUOTA)

        def withdraw(*args):
            s.withdraw(grant)
            return {"grant": True}

        with patch("agents.engine.isolated", side_effect=withdraw):
            self.assertRaises(Hold, s.execute, grant)
        self.assertEqual(len(s.attempted), 1)
        self.assertFalse(s.receipts)

    def test_reviewer_independence(self):
        s = planned()
        s.execute(s.issue("solver", "solver", TASK, "actor"))
        self.assertRaises(Hold, s.issue, "verifier", "verifier", CHECK, "actor")
        self.assertRaises(Hold, s.issue, "verifier", "verifier", CHECK, "requester")
        s = Session()
        view = s.run("projector", {"graph": GRAPH})
        s.issue("blind_audit", "blind_audit", view, "reader")
        self.assertRaises(Hold, s.issue, "blind_match", "blind_match", view, "reader")

    def test_independent_verification(self):
        for bad in ({"high": 9}, {"low": 0}, {"total": 54}, {"n": 9}):
            frame = {"role": "verifier", "contract": pin(role_spec("verifier")), "input": {**CHECK, **bad}}
            self.assertFalse(isolated(frame, binding()["worker"])["checked"])
        self.assertRaises(Hold, Session().run, "solver", {"n": True})
        self.assertRaises(Hold, Session().run, "solver", {"n": 33})

    def test_feedback_needs_actual_verification(self):
        s = planned(cooperative=True)
        event = {"checked": True, "cooperate": True, "width": 2}
        self.assertRaises(Hold, s.run, "feedback", event)
        s.run("solver", TASK)
        s.run("verifier", CHECK)
        self.assertEqual(s.run("feedback", event), {"width": 4})
        self.assertRaises(Hold, s.run, "feedback", {**event, "checked": False})

    def test_no_retry_on_unknown_delivery(self):
        s = Session()
        grant = s.issue("coordinator", "coordinator", QUOTA)
        with patch("agents.engine.isolated", side_effect=Hold("unknown delivery")):
            self.assertRaises(Hold, s.execute, grant)
        self.assertRaises(Hold, s.execute, grant)
        self.assertEqual(len(s.attempted), 1)
        self.assertFalse(s.cache)

    def test_recursive_proposals_stop_on_regression(self):
        result = proposals(Session(), 4)
        self.assertEqual([t["new_errors"] for t in result["trials"]], [1, 0, 1])
        self.assertEqual(result["proposal"], 2)
        self.assertFalse(result["policy_changed"])
        self.assertEqual(len(proposals(Session(), 1)["trials"]), 1)
        for bad in (-1, True, 0, 5):
            self.assertRaises(Hold, proposals, Session(), bad)

    def test_no_sharing_mode(self):
        s = planned()
        self.assertNotEqual(s.context, Session(cooperative=True).context)
        self.assertNotEqual(s.context, Session(adapter="abstain").context)
        s.run("solver", TASK)
        s.run("verifier", CHECK)
        self.assertRaises(Hold, s.run, "feedback", {"checked": True, "cooperate": True, "width": 2})

    def test_hard_start_budget(self):
        with patch("agents.engine.binding", return_value={**binding(), "max_starts": 1}):
            s = Session()
            s.run("coordinator", QUOTA)
            self.assertRaises(Hold, s.run, "taxonomy", {"axes": AXES})
            self.assertEqual(len(s.attempted), 1)

    def test_standalone_referral_chain_rejected(self):
        s = Session()
        for role, data in [("methods", METHOD), ("solver", {"n": 5}),
                           ("verifier", {**CHECK, "n": 1, "total": 1}),
                           ("governance", {"ready": True, "checked": True})]:
            self.assertRaises(Hold, s.run, role, data)
        self.assertFalse(s.receipts)

    def test_unrelated_correct_answer_is_not_verification(self):
        s = planned(n=5)
        self.assertRaises(Hold, s.run, "solver", TASK)
        s.run("solver", {"n": 5})
        exact = {**CHECK, "n": 5, "total": 15}
        for changes in ({"n": 1, "total": 1}, {"total": 16}, {"low": 0}, {"high": 9}):
            self.assertRaises(Hold, s.run, "verifier", {**exact, **changes})
        self.assertRaises(Hold, s.run, "governance", {"ready": True, "checked": True})
        self.assertTrue(s.run("verifier", exact)["checked"])
        self.assertTrue(s.run("governance", {"ready": True, "checked": True})["refer"])
        receipts = {r["role"]: r for r in s.receipts}
        self.assertEqual(receipts["verifier"]["parents"], [pin(receipts["solver"])])
        self.assertEqual(receipts["governance"]["parents"],
                         [pin(receipts["methods"]), pin(receipts["verifier"])])

    def test_solver_requires_eligibility_quota_and_forecast(self):
        for s in (planned(prediction=False), planned(quota=False), planned(adapter="abstain"),
                  planned(axes=[["A8", "V1"]])):
            self.assertRaises(Hold, s.run, "solver", TASK)

    def test_mixed_graph_and_forged_eligibility(self):
        s = Session()
        view = s.run("projector", {"graph": GRAPH})
        wrong = {"graph": {**GRAPH, "edges": []}}
        self.assertRaises(Hold, s.run, "blind_audit", wrong)
        s.run("blind_audit", view)
        self.assertRaises(Hold, s.run, "blind_broker", {"gap": False, "transfer": True})
        s.run("blind_match", view)
        self.assertRaises(Hold, s.run, "blind_broker", {"gap": True, "transfer": True})
        s.run("blind_broker", {"gap": False, "transfer": True})
        self.assertRaises(Hold, s.run, "methods", METHOD)
        s.run("paper_forensics", {"revision": 2, "anchor": 1})
        self.assertRaises(Hold, s.run, "discovery", {"anchored": True, "witness": False})
        s.run("discovery", {"anchored": False, "witness": False})
        s.run("taxonomy", {"axes": [["A8", "V1"]]})
        self.assertRaises(Hold, s.run, "methods", METHOD)

    def test_drift_after_issue_and_before_replay(self):
        s = planned()
        s.run("solver", TASK)
        request = s.issue("verifier", "verifier", CHECK)
        s.cache["solver"] = encode({"total": 1, "low": 1, "high": 10})
        self.assertRaises(Hold, s.execute, request)
        self.assertRaises(Hold, s.run, "solver", TASK)
        s = planned()
        s.receipts[-1]["parents"] = []
        self.assertRaises(Hold, s.run, "solver", TASK)

    def test_negative_control_cannot_be_reported_as_checked(self):
        s = planned(cooperative=True)
        forged = {"low": 0, "high": 10, "total": 55}
        with patch("agents.engine.isolated", return_value=forged):
            s.run("solver", TASK)
        self.assertRaises(Hold, s.run, "verifier", CHECK)
        verdict = s.run("verifier", {**TASK, **forged})
        self.assertFalse(verdict["checked"])
        self.assertRaises(Hold, s.run, "analytics", {"flags": [True]})
        self.assertRaises(Hold, s.run, "governance", {"checked": True, "ready": True})
        self.assertRaises(Hold, s.run, "feedback", {"cooperate": True, "checked": True, "width": 2})
        self.assertFalse(s.run("governance", {**verdict, "ready": True})["refer"])

    def test_forged_verifier_boolean(self):
        s = planned()
        with patch("agents.engine.isolated", return_value={"low": 1, "high": 10, "total": 54}):
            s.run("solver", TASK)
        with patch("agents.engine.isolated", return_value={"checked": True}):
            self.assertRaises(Hold, s.run, "verifier", {**CHECK, "total": 54})
        self.assertRaises(Hold, s.run, "governance", {"ready": True, "checked": True})
