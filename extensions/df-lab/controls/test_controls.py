"""Bounded finite examples. All bad controls are generated here."""
import unittest
from itertools import combinations, permutations, product

from .evidence import (coverage, graph_scope, independence_number, movement, scope_check,
                       sequence_check, solver_check)
from .predicates import (PATTERNS, collisions, contains, contains_shape, grid_census,
                         pattern_oracle)


class Permutations(unittest.TestCase):
    def test_minimal_witnesses(self):
        for p in PATTERNS:
            for sequence in permutations((1, 2, 3)):
                self.assertEqual(contains(sequence, p), sequence == tuple(map(int, p)))

    def test_equal_counts_wrong_rows(self):
        report = collisions()
        self.assertEqual((report["contains_132"], report["contains_231"]), (10, 10))
        self.assertEqual(report["different_rows"], 12)
        self.assertEqual(report["first_witness"], (1, 2, 4, 3))

    def test_independent_rank_oracle(self):
        for n in range(3, 7):
            for sequence in permutations(range(1, n + 1)):
                for p in PATTERNS:
                    self.assertEqual(contains(sequence, p), pattern_oracle(sequence, p))

    def test_require_permutation(self):
        for sequence in [(1, 3, 3), (1, 4, 3), (True, 3, 2)]:
            self.assertRaises(ValueError, contains, sequence, "132")


class Grid(unittest.TestCase):
    def test_missing_fourth_corner(self):
        points = frozenset({(0, 0), (0, 2), (2, 0)})
        self.assertTrue(contains_shape(points, "corner"))
        self.assertFalse(contains_shape(points, "square"))
        for shape in ("corner", "square"):
            self.assertTrue(contains_shape(points | {(2, 2)}, shape))

    def test_orientation_and_step(self):
        for points in ({(0, 0), (1, 0), (0, 2)}, {(0, 1), (1, 0), (1, 1)}):
            self.assertFalse(contains_shape(frozenset(points), "corner"))

    def test_all_subsets_against_box_oracle(self):
        self.assertEqual(grid_census(), {"subsets": 512, "corner": 216, "square": 118, "corner_only": 98})


class Solver(unittest.TestCase):
    def test_null_alone_never_infeasible(self):
        for status in ("error", "timeout", "not_run", "unknown"):
            self.assertEqual(solver_check(2, status), "unresolved")
            self.assertEqual(solver_check(3, status, 1, (3,)), "unresolved")
        self.assertEqual(solver_check(3, "optimal"), "missing_certificate")
        self.assertRaises(ValueError, solver_check, 2, None)

    def test_impossible_requires_explicit_status(self):
        self.assertEqual(solver_check(2, "infeasible"), "checked_infeasible")
        self.assertEqual(solver_check(3, "infeasible"), "conflict")
        self.assertEqual(solver_check(2, "infeasible", 0, ()), "conflict")

    def test_zero_objective_is_measured(self):
        self.assertEqual(solver_check(0, "optimal", 0, ()), "checked_optimum")
        self.assertEqual(solver_check(0, "optimal", None, ()), "missing_certificate")

    def test_feasible_does_not_imply_optimal(self):
        self.assertEqual(solver_check(4, "feasible", 2, (1, 3)), "checked_feasible")
        self.assertEqual(solver_check(4, "optimal", 2, (1, 3)), "conflict")
        self.assertEqual(solver_check(4, "optimal", 1, (4,)), "checked_optimum")
        self.assertEqual(solver_check(2, "feasible", 2, (1, 1)), "conflict")


class Direction(unittest.TestCase):
    def test_reversed_and_tied(self):
        self.assertTrue(sequence_check((3, 2, 1), "decreasing")["holds"])
        self.assertFalse(sequence_check((3, 2, 1), "increasing")["holds"])
        self.assertFalse(sequence_check((3, 3), "decreasing")["holds"])

    def test_endpoints_miss_local_reversal(self):
        result = sequence_check((1, 4, 3, 8), "increasing")
        self.assertEqual(result, {"holds": False, "first_bad_pair": [1, 2]})

    def test_all_pairs_oracle(self):
        for values in product(range(4), repeat=4):
            for direction, sign in (("increasing", 1), ("decreasing", -1)):
                wanted = all((b - a) * sign > 0 for a, b in combinations(values, 2))
                self.assertEqual(sequence_check(values, direction)["holds"], wanted)


class Ranges(unittest.TestCase):
    def test_exact_cover_in_any_order(self):
        self.assertTrue(coverage(1, 4, ((3, 4, (9, 16)), (1, 2, (1, 4))))["complete"])
        self.assertTrue(coverage(0, 0, ((0, 0, (0,)),))["complete"])

    def test_header_is_not_a_certificate(self):
        for parts in [((1, 3, (1, 4)),), ((1, 3, (1, 2, 9)),),
                      ((1, 2, (1, 4)), (2, 2, (4,))), ((0, 2, (0, 1, 4)),)]:
            self.assertRaises(ValueError, coverage, 1, 3, parts)

    def test_missing_endpoints_and_internal_gaps(self):
        for selected in product((False, True), repeat=8):
            rows = tuple((i, i, (i**2,)) for i, take in enumerate(selected) if take)
            result = coverage(0, 7, rows)
            self.assertEqual(result["complete"], all(selected))
            self.assertEqual(result["missing"], [i for i, flag in enumerate(selected) if not flag])


class Movement(unittest.TestCase):
    def test_literal_is_not_a_measurement(self):
        for claim in ("flat", "better", "worse", None):
            self.assertIsNone(movement(claim)["observed"])
            self.assertIsNone(movement(claim, (1, 2))["claim_agrees"])

    def test_recompute_in_both_directions(self):
        self.assertEqual(movement("flat", (3, 4), (0, 4))["observed"], "better")
        self.assertFalse(movement("flat", (3, 4), (0, 4))["claim_agrees"])
        self.assertTrue(movement("worse", (0, 4), (3, 4))["claim_agrees"])

    def test_flat_objective_can_mask_changed_values(self):
        result = movement("flat", (3, 4), (4, 3))
        self.assertTrue(result["claim_agrees"])
        self.assertFalse(result["identical_vectors"])
        self.assertRaises(ValueError, movement, "flat", (), ())
        self.assertRaises(ValueError, movement, "flat", (1, 2), (1,))


class Scope(unittest.TestCase):
    def test_proxy_can_change_optimum(self):
        report = scope_check((3, ((0, 1), (1, 2), (0, 2))), (3, ((0, 1), (1, 2))))
        self.assertEqual(report, {"exact_scope": False, "required_optimum": 1, "evaluated_optimum": 2})

    def test_matching_optimum_can_hide_missing_constraint(self):
        report = scope_check((3, ((0, 1), (1, 2))), (3, ((0, 1),)))
        self.assertEqual(report, {"exact_scope": False, "required_optimum": 2, "evaluated_optimum": 2})

    def test_reordered_edges_and_isolated_vertices(self):
        self.assertTrue(scope_check((3, ((0, 1), (1, 2))), (3, ((2, 1), (1, 0))))["exact_scope"])
        self.assertFalse(scope_check((3, ((0, 1),)), (4, ((0, 1),)))["exact_scope"])
        self.assertRaises(ValueError, graph_scope, 3, ((0, 1), (1, 0)))

    def test_independent_vertex_cover_oracle(self):
        possible = tuple(combinations(range(4), 2))
        for mask in range(64):
            edges = tuple(edge for j, edge in enumerate(possible) if mask & (1 << j))
            min_cover = min(bits.bit_count() for bits in range(16)
                            if all(bits & ((1 << u) | (1 << v)) for u, v in edges))
            self.assertEqual(independence_number(4, edges), 4 - min_cover)
