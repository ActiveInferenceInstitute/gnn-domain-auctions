# Auctions and preference discovery: how many bundle valuations must a market ask for?

**Status: unreleased research preprint; no DOI assigned.** Publication-ready manuscript for Deferred
Study 23 of the Active Inference Institute GNN program, with the verified pilot code, evidence,
tests, local receipt, six-chapter manuscript and tracked PDF, HTML and offline receipt.

## Question

How many bundle valuations must a market ask for? Three indivisible goods and two bidders define
seven nonempty bundles per bidder. An exact oracle enumerates all eight splits and is cross-checked
against all 27 assignments of each good to bidder 1, bidder 2 or unallocated. Across 64 seeded
instances in each of three valuation families (`additive`, `complements`, `substitutes`, 192 total),
three truthful-query policies — random, uncertainty-directed and regret-directed — choose one
sealed valuation per query. Welfare gap is oracle welfare minus true welfare of the posterior-mean
allocation; tolerance is `max(1 unit, 2% of oracle welfare)`.

## Findings

- Exact oracle cross-check passes on all `192` instances; full revelation recovers the exact split
  for every policy/instance; query paths contain no duplicate cells.
- At `4` queries, uncertainty-directed elicitation reduces mean welfare gap versus random in every
  family: additive `2.016` vs `7.781`, complements `7.266` vs `21.750`, substitutes `4.578` vs
  `8.328`.
- Under complements at `4` queries, uncertainty beats regret (`7.266` vs `14.312`, paired
  difference regret minus uncertainty `+7.047`, 95% CI `[+2.167, +11.927]`), while both reach
  tolerance/exact with slightly fewer mean queries than random.

## Reproduce

```sh
PYTHON=python3.15 sh run.sh check
PYTHON=python3.14 sh run.sh check
PYTHON=python3.15 sh run.sh verify
PYTHON=python3.15 sh run.sh paper   # requires TEMPLATE_ROOT pinned Template checkout
```

`sh run.sh check` runs the 24 pilot tests plus publication checks. `sh run.sh verify` replays all
six evidence files byte-for-byte. The tracked artifacts are `paper/gnn-deferred-23-auctions.pdf`,
`paper/gnn-deferred-23-auctions.html` and `paper/receipt.json`.

## Scope and boundary

Three goods, two bidders, synthetic seeded valuation generators and truthful queries only. No
strategic bidding, incentive-compatibility, equilibrium or empirical auction claim is made. Full
valuation tables are locally regenerable from published seeds; the sealed interface boundary is an
interface control, not a blind custodian. The additive Bayesian surrogate is deliberately
misspecified for complements and substitutes, making that trade-off visible. See `docs/review.md`
and `docs/claims.md`.
