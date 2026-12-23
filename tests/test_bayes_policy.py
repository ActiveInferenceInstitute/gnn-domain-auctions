import inspect
import math
import random
import unittest

from auction_study.bayes import BayesianLinear, features, invert_3x3
from auction_study.config import OBSERVATION_SD, PRIOR_ITEM_SD, QUERY_BUDGET
from auction_study.policies import (
    PartialView,
    choose_random,
    choose_regret,
    choose_uncertainty,
    estimated_values,
    predicted_sd,
)


class BayesPolicyTests(unittest.TestCase):
    def test_features(self):
        self.assertEqual(features(1), [1.0, 0.0, 0.0])
        self.assertEqual(features(5), [1.0, 0.0, 1.0])
        self.assertEqual(features(7), [1.0, 1.0, 1.0])

    def test_invert_3x3(self):
        matrix = [[2.0, 1.0, 0.0], [1.0, 3.0, 1.0], [0.0, 1.0, 4.0]]
        inverse = invert_3x3(matrix)
        for i in range(3):
            for j in range(3):
                product = sum(matrix[i][k] * inverse[k][j] for k in range(3))
                self.assertAlmostEqual(product, 1.0 if i == j else 0.0, places=10)
        with self.assertRaises(ValueError):
            invert_3x3([[1.0, 2.0, 3.0], [2.0, 4.0, 6.0], [1.0, 1.0, 1.0]])

    def test_posterior_mean_and_uncertainty(self):
        model = BayesianLinear()
        prior_mean, prior_sd = model.predict(1)
        self.assertEqual(prior_mean, 0.0)
        self.assertAlmostEqual(prior_sd, math.sqrt(OBSERVATION_SD ** 2 + PRIOR_ITEM_SD ** 2))
        model.add(1, 100.0)
        mean, sd = model.predict(1)
        self.assertAlmostEqual(mean, PRIOR_ITEM_SD ** 2 / (PRIOR_ITEM_SD ** 2 + OBSERVATION_SD ** 2) * 100.0)
        self.assertLess(sd, prior_sd)
        # Another bundle has a different posterior mean.
        mean_other, _ = model.predict(2)
        self.assertLess(mean_other, mean)

    def test_partial_view_boundary(self):
        view = PartialView()
        self.assertEqual(len(view.unrevealed_cells()), QUERY_BUDGET)
        self.assertEqual(
            set(view.__dataclass_fields__), {"revealed"}
        )
        view.reveal(1, 3, 25)
        self.assertEqual(view.revealed, {(1, 3): 25})
        self.assertEqual(len(view.unrevealed_cells()), QUERY_BUDGET - 1)
        with self.assertRaises(ValueError):
            view.reveal(1, 3, 30)
        with self.assertRaises(ValueError):
            view.reveal(3, 1, 10)
        with self.assertRaises(ValueError):
            view.reveal(1, 8, 10)

    def test_estimated_values_use_revealed_exactly(self):
        view = PartialView()
        view.reveal(1, 3, 41)
        view.reveal(2, 7, 99)
        estimates = estimated_values(view)
        self.assertEqual(estimates[1][3], 41.0)
        self.assertEqual(estimates[2][7], 99.0)
        self.assertEqual(estimates[1][0], 0.0)
        self.assertEqual(estimates[2][0], 0.0)
        self.assertIsInstance(estimates[1][1], float)

    def test_policy_inputs_are_public_only(self):
        self.assertEqual(list(inspect.signature(choose_random).parameters), ["view", "rng"])
        self.assertEqual(list(inspect.signature(choose_uncertainty).parameters), ["view"])
        self.assertEqual(list(inspect.signature(choose_regret).parameters), ["view"])
        self.assertEqual(list(inspect.signature(choose_regret).parameters), ["view"])

    def test_random_is_reproducible_and_unrevealed(self):
        view = PartialView()
        a = choose_random(view, random.Random(7))
        b = choose_random(view, random.Random(7))
        self.assertEqual(a, b)
        self.assertIn(a, view.unrevealed_cells())

    def test_uncertainty_selects_marginal_max_sd(self):
        view = PartialView()
        cell = choose_uncertainty(view)
        all_cells = view.unrevealed_cells()
        best_sd = max(predicted_sd(view, b, m) for b, m in all_cells)
        self.assertAlmostEqual(predicted_sd(view, *cell), best_sd, places=8)
        # With no observations, the full bundle has the largest prior variance.
        self.assertEqual(cell, (1, 7))
        view.reveal(1, 7, 90)
        second = choose_uncertainty(view)
        self.assertIn(second, view.unrevealed_cells())

    def test_regret_is_deterministic_and_unrevealed(self):
        view = PartialView()
        view.reveal(1, 1, 20)
        a = choose_regret(view)
        b = choose_regret(view)
        self.assertEqual(a, b)
        self.assertIn(a, view.unrevealed_cells())

    def test_uncertainty_and_regret_return_valid_unrevealed_cells(self):
        view = PartialView()
        for bidder, mask, value in (
            (1, 1, 15), (1, 2, 25), (1, 4, 35), (2, 1, 10), (2, 2, 10), (2, 4, 10),
        ):
            view.reveal(bidder, mask, value)
        self.assertIn(choose_uncertainty(view), view.unrevealed_cells())
        self.assertIn(choose_regret(view), view.unrevealed_cells())


if __name__ == "__main__":
    unittest.main()
