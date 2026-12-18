"""Offline negative controls for the public report reader. No agent or model calls."""
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
import check_public_evidence as check


class EvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.original = check.load()

    def setUp(self):
        self.data = self.original.copy()

    def edit(self, key, change):
        obj = json.loads(self.data[key])
        change(obj)
        self.data[key] = json.dumps(obj).encode()

    def context(self, change):
        self.edit('packs/finite-44/context.json', change)
        with self.assertRaisesRegex(ValueError, 'reader version'):
            check.context_check(self.data)

    def test_baseline(self):
        pair = check.verify(self.data)
        self.assertEqual(pair['native_events'], 422)
        self.assertEqual(pair['native_ids'], 416)
        self.assertIsNone(pair['scientific_grade'])

    def test_bad_hash(self):
        with self.assertRaisesRegex(ValueError, 'content mismatch'):
            check.read_pinned(check.ROOT / check.PACK, '0' * 64)

    def test_governance_only_change(self):
        self.context(lambda x: x['governance'].update(sha256='0' * 64))

    def test_missing_premise(self):
        self.context(lambda x: x['assumptions'].pop('398'))

    def test_namespace_collision(self):
        self.context(lambda x: x['registry'].update(namespace='other'))

    def test_no_provider(self):
        self.context(lambda x: x['permissions'].update(network=True, model=True))

    def test_withdrawal(self):
        self.edit('ledger/research-44-verification.json', lambda x: x.update(status='withdrawn'))
        with self.assertRaisesRegex(ValueError, 'disposition'):
            check.context_check(self.data)

    def test_null_cannot_be_zero(self):
        self.edit('ledger/research-44-verification.json', lambda x: x.update(q=0))
        with self.assertRaisesRegex(ValueError, 'disposition'):
            check.context_check(self.data)

    def test_duplicate_case(self):
        key = check.REPORT + 'cases.csv'
        self.data[key] += b'\n' + self.data[key].splitlines()[1] + b'\n'
        with self.assertRaisesRegex(ValueError, 'duplicate'):
            check.routing(self.data, check.history(self.data))

    def test_duplicated_receipt(self):
        with self.assertRaisesRegex(ValueError, 'duplicate'):
            check.index([{'id': 'same'}, {'id': 'same'}], 'id')

    def test_independence_claim(self):
        self.edit(check.REPORT + 'metrics.json', lambda x: x.update(independent_model_comparison=True))
        with self.assertRaisesRegex(ValueError, 'unsupported claim'):
            check.routing(self.data, check.history(self.data))

    def test_asymmetry_at_fixed_total(self):
        profile = json.loads(self.data[check.REPORT + 'finite.json'])
        red = profile['360']['red_coefficients']
        red[8] += 1
        red[9] -= 1
        with self.assertRaisesRegex(ValueError, '360 symmetry'):
            check.check_profiles(profile)

    def test_bad_permutation_cell(self):
        profile = json.loads(self.data[check.REPORT + 'finite.json'])
        profile['398']['top_by_negatives'][3][0] += 1
        with self.assertRaisesRegex(ValueError, '398 cell'):
            check.check_profiles(profile)

    def test_changed_weight(self):
        key = 'pool/results.jsonl'
        lines = self.data[key].splitlines()
        lines[-1] = json.dumps(dict(json.loads(lines[-1]), w=5)).encode()
        self.data[key] = b'\n'.join(lines)
        with self.assertRaisesRegex(ValueError, 'event line'):
            check.history(self.data)

    def test_duplicate_provider(self):
        self.edit('ledger/cloud-open-runs/2026-12-14.json', lambda x: x['rows'].append(x['rows'][0]))
        with self.assertRaisesRegex(ValueError, 'duplicate'):
            check.cloud(self.data)

    def test_spend(self):
        self.edit('ledger/cloud-open-runs/2026-12-14.json', lambda x: x['rows'][0].update(spend=1))
        with self.assertRaisesRegex(ValueError, 'daily counts'):
            check.cloud(self.data)


if __name__ == '__main__':
    unittest.main()
