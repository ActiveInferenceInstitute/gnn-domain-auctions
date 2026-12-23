"""Pinned synthetic valuation generator and independent exact oracle."""

from __future__ import annotations

import hashlib
import json
import random
from dataclasses import dataclass

from .config import (
    ALL_MASK,
    BIDDERS,
    BUNDLE_MASKS,
    FAMILIES,
    INSTANCES_PER_FAMILY,
    N_GOODS,
    SEED_BASE,
)


@dataclass(frozen=True)
class SealedInstance:
    family: str
    index: int
    seed: int
    values: dict[int, dict[int, int]]  # bidder -> mask -> integer valuation

    @property
    def label(self) -> str:
        return f"{self.family}-{self.index:02d}"

    def commitment(self) -> str:
        payload = {
            "family": self.family,
            "index": self.index,
            "seed": self.seed,
            "values": {str(b): {str(m): v for m, v in sorted(table.items())} for b, table in sorted(self.values.items())},
        }
        return hashlib.sha256(
            (json.dumps(payload, sort_keys=True, separators=(",", ":")) + "\n").encode()
        ).hexdigest()


def _make_one_bidder(rng: random.Random, family: str) -> dict[int, int]:
    base = [rng.randint(10, 40) for _ in range(N_GOODS)]
    table = {0: 0}
    if family == "additive":
        for mask in BUNDLE_MASKS:
            table[mask] = sum(base[i] for i in range(N_GOODS) if mask & (1 << i))
    elif family == "complements":
        pair_bonus = {}
        for i in range(N_GOODS):
            for j in range(i + 1, N_GOODS):
                pair_bonus[(i, j)] = rng.randint(0, 20)
        triple_bonus = rng.randint(0, 15)
        for mask in BUNDLE_MASKS:
            members = [i for i in range(N_GOODS) if mask & (1 << i)]
            value = sum(base[i] for i in members)
            for i in members:
                for j in members:
                    if i < j:
                        value += pair_bonus[(i, j)]
            if len(members) == N_GOODS:
                value += triple_bonus
            table[mask] = value
    elif family == "substitutes":
        # Small pair-overlap penalty keeps valuations monotone here:
        # base values are at least 10 and penalty at most 2.
        penalty = rng.randint(0, 2)
        for mask in BUNDLE_MASKS:
            members = [i for i in range(N_GOODS) if mask & (1 << i)]
            k = len(members)
            table[mask] = max(0, sum(base[i] for i in members) - penalty * (k * (k - 1) // 2))
    else:
        raise ValueError(f"Unknown family {family}")
    return table


def generate_instance(family: str, index: int, seed: int | None = None) -> SealedInstance:
    if family not in FAMILIES:
        raise ValueError(f"Unknown family {family}")
    if not (0 <= index < INSTANCES_PER_FAMILY):
        raise ValueError("Instance index outside pinned range")
    actual_seed = SEED_BASE[family] + index if seed is None else seed
    rng = random.Random(actual_seed)
    values = {bidder: _make_one_bidder(rng, family) for bidder in BIDDERS}
    for bidder in BIDDERS:
        table = values[bidder]
        if table[0] != 0 or any(table[m] < 0 for m in BUNDLE_MASKS):
            raise AssertionError("Invalid generated valuation")
        for mask in BUNDLE_MASKS:
            for bit in range(N_GOODS):
                if not (mask & (1 << bit)):
                    continue
                smaller = mask ^ (1 << bit)
                if table[mask] < table[smaller]:
                    raise AssertionError(f"Nonmonotone generated valuation: {family}")
    return SealedInstance(family, index, actual_seed, values)


def generate_all() -> list[SealedInstance]:
    return [
        generate_instance(family, index)
        for family in FAMILIES
        for index in range(INSTANCES_PER_FAMILY)
    ]


def split_welfare(
    values: dict[int, dict[int, int]] | dict[int, dict[int, float]],
    split_mask: int,
) -> float:
    """Welfare when bidder 1 receives split_mask and bidder 2 receives complement."""
    return values[1][split_mask] + values[2][ALL_MASK ^ split_mask]


def exact_oracle(
    values: dict[int, dict[int, int]] | dict[int, dict[int, float]],
) -> tuple[int, float]:
    """Enumerate the eight allocations of three goods; return (split_mask, welfare)."""
    best_mask = 0
    best_welfare = -float("inf")
    for split in range(ALL_MASK + 1):
        welfare = split_welfare(values, split)
        if welfare > best_welfare + 1e-12:
            best_welfare = welfare
            best_mask = split
    return best_mask, best_welfare


def independent_assignment_oracle(
    values: dict[int, dict[int, int]],
) -> tuple[int, float]:
    """Independent check: assign each good to bidder 1, bidder 2, or unallocated (3^3)."""
    best_welfare = -float("inf")
    best_mask = 0
    for code in range(3 ** N_GOODS):
        temp = code
        mask1 = 0
        mask2 = 0
        for bit in range(N_GOODS):
            choice = temp % 3
            temp //= 3
            if choice == 1:
                mask1 |= 1 << bit
            elif choice == 2:
                mask2 |= 1 << bit
        if mask1 & mask2:
            raise AssertionError("Conflicting assignment")
        welfare = values[1][mask1] + values[2][mask2]
        if welfare > best_welfare + 1e-12:
            best_welfare = welfare
            best_mask = mask1
    # Nonnegative valuations mean an unallocated good can be given away without
    # reducing welfare; tie-break by lexicographically first allocation of all goods.
    oracle_mask, oracle_welfare = exact_oracle(values)
    if abs(best_welfare - oracle_welfare) > 1e-9:
        raise AssertionError("Independent assignment oracle differs in welfare")
    # Recompute the best full-allocation split under the same tie rule.
    return oracle_mask, oracle_welfare
