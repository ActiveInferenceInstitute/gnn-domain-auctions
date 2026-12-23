"""Fixed protocol choices for the Study 23 exploratory pilot."""

from __future__ import annotations

N_GOODS = 3
GOODS = (0, 1, 2)
ALL_MASK = (1 << N_GOODS) - 1
BUNDLE_MASKS = tuple(range(1, ALL_MASK + 1))
BIDDERS = (1, 2)
FAMILIES = ("additive", "complements", "substitutes")
INSTANCES_PER_FAMILY = 64
SEED_BASE = {"additive": 1000, "complements": 2000, "substitutes": 3000}
POLICIES = ("random", "uncertainty", "regret")

# Fixed tolerance: smaller of 2% of oracle welfare or one unit.
TOLERANCE_FRACTION = 0.02
TOLERANCE_MIN_ABS = 1.0
FIXED_BUDGETS = (0, 2, 4, 6, 8, 10, 12, 14)

# Bayesian linear surrogate prior used by uncertainty/regret selectors.
PRIOR_ITEM_SD = 60.0
OBSERVATION_SD = 12.0
REGRET_SD_MULTIPLIER = 1.96
QUERY_BUDGET = len(BIDDERS) * len(BUNDLE_MASKS)  # 14

T_CRIT_DF63 = 1.9983405425
