import json
import unittest
from unittest.mock import patch

from auction_study import study

from auction_study.config import (
    FAMILIES,
    FIXED_BUDGETS,
    INSTANCES_PER_FAMILY,
    POLICIES,
    QUERY_BUDGET,
)
from auction_study.generator import generate_all, generate_instance
from auction_study.study import (
    collect_protocol,
    make_sample_trace,
    oracle_checks,
    run_experiment,
    run_policy,
    summarize,
    tolerance_for,
)


class AuctionStudyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.instances = generate_all()

    def test_protocol_constants(self):
        protocol = collect_protocol()
        self.assertEqual(protocol["instance_space"]["families"], list(FAMILIES))
        self.assertEqual(protocol["instance_space"]["instances_per_family"], INSTANCES_PER_FAMILY)
        self.assertEqual(protocol["scoring"]["fixed_budgets"], list(FIXED_BUDGETS))
        self.assertIn("truthful", protocol["limitations"][1].lower())

    def test_single_run_is_deterministic_and_recovers_oracle(self):
        instance = generate_instance("complements", 3)
        for policy in POLICIES:
            first = run_policy(instance, policy)
            second = run_policy(instance, policy)
            self.assertEqual(first["queries_to_exact"], second["queries_to_exact"])
            self.assertEqual(first["query_cells"], second["query_cells"])
            self.assertEqual(first["final_exact"], 1)
            self.assertEqual(first["welfare_gap_curve"][-1], 0.0)
            self.assertEqual(len(first["query_cells"]), QUERY_BUDGET)
            self.assertEqual(len(set(map(tuple, first["query_cells"]))), QUERY_BUDGET)
            self.assertLessEqual(first["queries_to_tolerance"], first["queries_to_exact"] + 14)
            self.assertGreaterEqual(first["queries_to_tolerance"], 0)
            self.assertLessEqual(first["queries_to_tolerance"], QUERY_BUDGET)

    def test_tolerance_rule(self):
        self.assertEqual(tolerance_for(20.0), 1.0)
        self.assertAlmostEqual(tolerance_for(100.0), 2.0)
        self.assertAlmostEqual(tolerance_for(1000.0), 20.0)

    def test_public_results_do_not_contain_valuations(self):
        instance = generate_instance("substitutes", 4)
        result = run_policy(instance, "regret", capture_values=True)
        self.assertNotIn("values", result)
        for record in result["query_records"]:
            self.assertEqual(set(record), {"query_number", "bidder", "mask", "value"})
        self.assertEqual(len(result["query_records"]), QUERY_BUDGET)

    def test_sample_trace_reveals_only_four_queries(self):
        trace = make_sample_trace(self.instances)
        self.assertEqual(trace["instance"], "complements-00")
        self.assertEqual(set(trace["policies"]), set(POLICIES))
        for record in trace["policies"].values():
            self.assertEqual(len(record["partial_bid_history"]), 4)
            self.assertNotIn("values", record)

    def test_full_experiment_and_gate(self):
        checks = oracle_checks(self.instances)
        truthful_runs = []
        rows = run_experiment(self.instances, truthful_runs=truthful_runs)
        self.assertEqual(len(checks), 3 * 64)
        self.assertEqual(len(rows), 3 * 64 * 3)
        analysis = summarize(rows, checks, truthful_runs=truthful_runs)
        self.assertTrue(analysis["gate_checks"]["pilot_gate_satisfied"])
        self.assertTrue(analysis["gate_checks"]["oracle_independent_match"])
        self.assertTrue(analysis["gate_checks"]["oracle_welfare_check"])
        self.assertTrue(analysis["gate_checks"]["all_policies_full_revelation_exact"])
        self.assertTrue(analysis["gate_checks"]["all_query_paths_unique"])
        self.assertEqual(set(analysis["families"]), set(FAMILIES))
        for family in FAMILIES:
            for policy in POLICIES:
                record = analysis["families"][family]["policies"][policy]
                self.assertEqual(record["n"], 64)
                self.assertLessEqual(record["mean_queries_to_exact"], 14.0)
                self.assertGreaterEqual(record["mean_queries_to_exact"], 0.0)
            self.assertIn("uncertainty_minus_random", analysis["families"][family]["paired"])
            self.assertIn("regret_minus_random", analysis["families"][family]["paired"])

        # Duplicate an actual queried cell while retaining the row and query counts.
        cells = rows[0]["query_cells"]
        second_cell = cells[1]
        cells[1] = cells[0]
        gate = summarize(rows, checks, truthful_runs=truthful_runs)["gate_checks"]
        self.assertFalse(gate["all_query_paths_unique"])
        self.assertFalse(gate["pilot_gate_satisfied"])
        cells[1] = second_cell

        checks[0]["independent_welfare"] += 1
        gate = summarize(rows, checks, truthful_runs=truthful_runs)["gate_checks"]
        self.assertFalse(gate["oracle_welfare_check"])
        self.assertFalse(gate["pilot_gate_satisfied"])

    def test_policy_mutation_fails_truthful_query_control(self):
        choose = study.choose_cell
        reveal = study.PartialView.reveal
        original_reveals = {}

        def update_after_selection(policy, view, rng):
            cell = choose(policy, view, rng)
            original_reveals.update(view.revealed)
            for key in view.revealed:
                view.revealed[key] += 1
            return cell

        def restore_before_reveal(view, bidder, mask, value):
            view.revealed.update(original_reveals)
            reveal(view, bidder, mask, value)

        truthful_runs = []
        with (
            patch.object(study, "choose_cell", update_after_selection),
            patch.object(study.PartialView, "reveal", restore_before_reveal),
        ):
            run_policy(self.instances[0], "random", truthful_runs=truthful_runs)
        self.assertEqual(truthful_runs, [False])


if __name__ == "__main__":
    unittest.main()
