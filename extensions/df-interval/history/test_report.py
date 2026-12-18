"""Public archive accounting and malformed-input controls. No source mutation."""
import argparse
from collections import Counter
from copy import deepcopy
from pathlib import Path
import unittest

import report


class ArchiveTests(unittest.TestCase):
    lab = report.DEFAULT_LAB

    @classmethod
    def setUpClass(cls):
        cls.a, cls.n = report.load(cls.lab)
        cls.output = report.render(cls.a,cls.n)

    def reject(self, change):
        a,n=deepcopy(self.a),deepcopy(self.n)
        change(a,n)
        with self.assertRaises(ValueError):
            report.render(a,n)

    def test_same_bytes(self):
        self.assertEqual(self.output,report.OUTPUT.read_bytes())
        self.assertEqual(self.output,report.render(*report.load(self.lab)))

    def test_portable_text(self):
        text=self.output.decode("utf-8")
        self.assertTrue(text.endswith("\n"))
        self.assertNotIn("\r",text)
        self.assertFalse(text.startswith("\ufeff"))
        self.assertFalse(any(line.rstrip()!=line for line in text.splitlines()))
        self.assertNotIn("://",text)
        self.assertNotIn("\\",text)

    def test_source_drift(self):
        for name in report.PINS:
            with self.assertRaises(ValueError):
                report.pinned(name,(self.lab/name).read_bytes()+b" ")

    def test_duplicate_key(self):
        with self.assertRaises(ValueError):
            report.unique([("k",1),("k",2)])

    def test_totals(self):
        rows=self.a["records"]
        self.assertEqual(len({r["pool_id"] for r in rows}),600)
        self.assertEqual(Counter(len(r["readings"]) for r in rows),{0:184,1:410,2:6})
        events=[e for r in rows for e in r["readings"]]
        self.assertEqual(Counter(e["gate"] for e in events),{"G0":416,"G1":6})
        self.assertEqual(Counter(e["raw_reading"] for e in events),
                         {"FLAT":415,"NOT-RUN":6,"STATEMENT-MISMATCH":1})
        self.assertEqual(Counter(repr(e["raw_q"]) for e in events),{"0":53,"0.0":1,"0.25":181,"0.5":187})
        self.assertTrue(all(e["completeness"] is None for e in events))

    def test_original_verdict_and_family(self):
        text=self.output.decode()
        self.assertIn("| KILL | 33 | 33 | 0 | 33 | 0 | 33 |",text)
        self.assertIn("| DESK-REASSIGN? | 2 | 0 | 2 | 0 | 0 | 0 |",text)
        self.assertIn("| INCUMBENT-SKIP | 10 | 2 | 8 | 2 | 0 | 2 |",text)
        self.assertIn("| SDP | 16 | 16 | 0 | 10 | 6 | 22 |",text)
        self.assertEqual(text.count("| Total | 600 | 416 | 184 | 410 | 6 | 422 |"),2)

    def test_provenance(self):
        text=self.output.decode()
        for path,pin in {**report.PINS,**self.n["pins"]}.items():
            self.assertIn(path,text)
            self.assertIn(pin,text)
        for k in ("edition","commit","tree","repository"):
            self.assertIn(self.n[k],text)

    def test_missing_row(self):
        self.reject(lambda a,n:a["records"].pop())

    def test_duplicate_id(self):
        self.reject(lambda a,n:a["records"][1].update(pool_id=a["records"][0]["pool_id"]))

    def test_verdict_alias(self):
        self.reject(lambda a,n:a["records"][1].update(source_verdict=a["records"][0]["source_verdict"]))

    def test_reused_reading(self):
        def mutate(a,n):
            readings=[e for r in a["records"] for e in r["readings"]]
            readings[1]["line"]=readings[0]["line"]
        self.reject(mutate)

    def test_repeated_gate(self):
        def mutate(a,n):
            pair=next(r["readings"] for r in a["records"] if len(r["readings"])==2)
            pair[1]["gate"]="G0"
        self.reject(mutate)

    def test_missing_grade(self):
        self.reject(lambda a,n:next(e for r in a["records"] for e in r["readings"]).update(raw_q=None))

    def test_unrecorded_context(self):
        self.reject(lambda a,n:n.update(historicalAssumptionSet="unverified"))
        self.reject(lambda a,n:n.update(taxonomy="unverified"))

    def test_wrong_revision(self):
        self.reject(lambda a,n:a.update(source="other"))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lab",type=Path,default=report.DEFAULT_LAB)
    ArchiveTests.lab=parser.parse_args().lab
    unittest.main(argv=["test_report.py"],verbosity=2)
