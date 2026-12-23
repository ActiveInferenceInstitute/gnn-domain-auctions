"""Truthful query policies over a partial valuation view."""

from __future__ import annotations

import random
from dataclasses import dataclass, field

from .bayes import BayesianLinear
from .config import (
    ALL_MASK,
    BIDDERS,
    BUNDLE_MASKS,
    REGRET_SD_MULTIPLIER,
)
from .generator import exact_oracle, split_welfare


@dataclass
class PartialView:
    """Only revealed bundle values are visible to a policy."""

    revealed: dict[tuple[int, int], int] = field(default_factory=dict)

    def unrevealed_cells(self) -> list[tuple[int, int]]:
        return [
            (bidder, mask)
            for bidder in BIDDERS
            for mask in BUNDLE_MASKS
            if (bidder, mask) not in self.revealed
        ]

    def reveal(self, bidder: int, mask: int, value: int) -> None:
        if (bidder, mask) in self.revealed:
            raise ValueError("Cell already revealed")
        if bidder not in BIDDERS or mask not in BUNDLE_MASKS:
            raise ValueError("Unknown cell")
        self.revealed[(bidder, mask)] = int(value)

    def public_revealed(self) -> list[dict[str, int]]:
        return [
            {"bidder": bidder, "mask": mask, "value": value}
            for (bidder, mask), value in sorted(self.revealed.items())
        ]


def _models(view: PartialView) -> dict[int, BayesianLinear]:
    models = {}
    for bidder in BIDDERS:
        model = BayesianLinear()
        for (b, mask), value in sorted(view.revealed.items()):
            if b == bidder:
                model.add(mask, value)
        models[bidder] = model
    return models


def estimated_values(view: PartialView) -> dict[int, dict[int, float]]:
    """Use exact revealed values and posterior means for unrevealed bundles."""
    models = _models(view)
    tables: dict[int, dict[int, float]] = {}
    for bidder in BIDDERS:
        table = {0: 0.0}
        for mask in BUNDLE_MASKS:
            if (bidder, mask) in view.revealed:
                table[mask] = float(view.revealed[(bidder, mask)])
            else:
                table[mask] = models[bidder].predict(mask)[0]
        tables[bidder] = table
    return tables


def predicted_sd(view: PartialView, bidder: int, mask: int) -> float:
    models = _models(view)
    return models[bidder].predict(mask)[1]


def choose_random(view: PartialView, rng: random.Random) -> tuple[int, int]:
    cells = view.unrevealed_cells()
    if not cells:
        raise ValueError("No unrevealed cell remains")
    return rng.choice(cells)


def choose_uncertainty(view: PartialView) -> tuple[int, int]:
    cells = view.unrevealed_cells()
    if not cells:
        raise ValueError("No unrevealed cell remains")
    models = _models(view)
    best_cell = None
    best_key = None
    for bidder, mask in cells:
        _mean, sd = models[bidder].predict(mask)
        key = (round(sd, 9), -bidder, -mask)
        if best_key is None or key > best_key:
            best_key = key
            best_cell = (bidder, mask)
    assert best_cell is not None
    return best_cell


def choose_regret(view: PartialView) -> tuple[int, int]:
    """One-step worst-case welfare regret under +/- 1.96 posterior sd.

    For each unrevealed cell, perturb only that bundle to its posterior mean
    plus/minus 1.96 posterior predictive sd, evaluate the exact optimal split
    in each perturbed table and the true welfare of the split currently chosen
    from posterior means. The score is the maximum regret of acting now.
    """
    cells = view.unrevealed_cells()
    if not cells:
        raise ValueError("No unrevealed cell remains")
    models = _models(view)
    estimates = estimated_values(view)
    current_split, _current_welfare = exact_oracle(estimates)
    best_cell = None
    best_key = None
    for bidder, mask in cells:
        mean, sd = models[bidder].predict(mask)
        regrets = []
        for signed in (-1.0, 1.0):
            perturbed = {b: dict(table) for b, table in estimates.items()}
            perturbed[bidder][mask] = max(0.0, mean + signed * REGRET_SD_MULTIPLIER * sd)
            _opt_split, opt_welfare = exact_oracle(perturbed)
            incumbent_welfare = split_welfare(perturbed, current_split)
            regrets.append(max(0.0, opt_welfare - incumbent_welfare))
        score = max(regrets)
        key = (round(score, 9), round(sd, 9), -bidder, -mask)
        if best_key is None or key > best_key:
            best_key = key
            best_cell = (bidder, mask)
    assert best_cell is not None
    return best_cell


def choose_cell(policy: str, view: PartialView, rng: random.Random) -> tuple[int, int]:
    if policy == "random":
        return choose_random(view, rng)
    if policy == "uncertainty":
        return choose_uncertainty(view)
    if policy == "regret":
        return choose_regret(view)
    raise ValueError(f"Unknown policy {policy}")
