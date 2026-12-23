# Methods

## Instance generator and valuation families

Each instance has three indivisible goods, two bidders and seven nonempty bundles per bidder,
giving 14 sealed valuation cells. Seeded generators produce 64 instances for each of three
families. For each bidder, item base values are drawn from a fixed integer range; the additive
family sums item values, the complements family adds positive pair and triple synergies, and the
substitutes family applies small overlap penalties that preserve monotonicity. Generator seeds,
parameters and family definitions are pinned in `auction_study/config.py` and
`evidence/protocol.json`.

## Exact oracle and independent cross-check

For each instance the oracle enumerates all eight splits of the three goods between the two
bidders and maximizes the sum of bidder values, with ties broken by the smaller split bitmask. As
an independent check, a second enumeration assigns each good to bidder 1, bidder 2 or leaves it
unallocated across all 27 assignments and verifies that the maximum welfare matches the eight-split
oracle. This check covers every one of the 192 instances and is retained in
`evidence/oracle-checks.json`.

## Sealed truthful-query protocol

A policy receives a partial view containing only observed bundle valuations and the fixed query
budget. Each query selects an unrevealed `(bidder, bundle)` cell and reveals its sealed true
valuation. Query paths must not repeat a cell and must stop at the declared budget or full
revelation. The evaluator chooses an allocation from posterior-mean bundle values and scores it
against the true oracle allocation. Welfare gap is oracle welfare minus the true welfare of that
chosen allocation, constrained to be non-negative; tolerance is `max(1 unit, 2% of oracle
welfare)`. At full revelation every policy can recover the exact split.

## Query policies

- **Random**: selects uniformly among unrevealed cells.
- **Uncertainty-directed**: fits an additive Bayesian linear surrogate with item prior standard
  deviation 60 and observation standard deviation 12, then queries the cell with highest posterior
  predictive standard deviation for its bundle value.
- **Regret-directed**: takes the posterior-mean allocation as the incumbent and estimates one-step
  worst-case welfare regret when one bundle value is perturbed by ±1.96 posterior predictive
  standard deviations; it queries the cell with largest possible regret.

Both value-directed policies therefore use the same additive surrogate, which is correctly
specified for additive instances and misspecified for complements and substitutes. This is a
deliberate stress test of the policy–model pair, not a claim that either policy is optimal for
non-additive valuations.

## Paired evaluation and receipts

All three policies run on the same 64 instances in each family at every fixed budget, and paired
differences are reported with two-sided 95% t intervals across the 64 paired instances. The study
records gate checks, query paths, oracle cross-checks and paired summaries. The manuscript is
built with the pinned Template rendering checkout; `sh run.sh paper` verifies committed evidence,
regenerates the measurement registry and figures, renders PDF and self-contained HTML, validates
outputs and writes a portable offline edition with a page and digest receipt.
