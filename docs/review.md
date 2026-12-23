# Protocol, review and promotion-gate disposition

## Question and first slice

“How many bundle valuations must a market ask for?” This local pilot compares
uniform, uncertainty-directed and regret-directed truthful bundle queries on
small 3-good, 2-bidder instances against an exact welfare oracle. It starts at
the smallest exchange the GNN research program entry names and evaluates additive
(in-model) plus complements/substitutes (out-of-model) families.

## Fixed choices

- **Goods/bidders/bundles:** 3 indivisible goods, 2 bidders, 7 nonempty
  bundles per bidder, 14 query cells. Full allocation of all goods via 8 splits;
  unallocated goods are allowed only in the independent cross-check.
- **Generator:** 64 instances per family with pinned seeds (additive 1000–1063,
  complements 2000–2063, substitutes 3000–3063). Item bases 10..40; complements
  add pair bonuses 0..20 and triple 0..15; substitutes subtract pair penalty
  0..2, preserving monotonicity. Values are integers and nonnegative.
- **Oracle:** maximize v1(S)+v2(G\S) over 8 splits, tie-break smaller numeric
  bitmask. Independent 27-assignment enumeration of every good (bidder 1,
  bidder 2, unallocated) must match optimal welfare.
- **Truthful query:** reveal one unrevealed (bidder, bundle) value; policies
  see only `PartialView`, never full tables.
- **Surrogate:** additive Bayesian linear regression with prior item SD 60 and
  observation SD 12. Uncertainty selects maximum posterior predictive standard
  deviation. Regret perturbs each unrevealed bundle to posterior mean ±1.96
  predictive SD, computes exact optimal welfare and current-allocation welfare
  in each perturbed table, and picks the cell with the larger worst-case regret.
- **Scoring:** `welfare_gap = oracle_welfare - true welfare of posterior-mean
  chosen split` (always non-negative). Tolerance `max(1, 0.02*oracle_welfare)`.
  Queries-to-tolerance, queries-to-exact and gaps at fixed budgets 0,2,4,6,8,10,
  12,14 are recorded. Unit is the synthetic instance (64 per family, paired
  across policies); 95% t intervals use df=63.

## Findings

1. **Gate satisfied locally.** All 192 exact-oracle values match the independent
   27-assignment check; all policies recover the exact split after 14 queries;
   query paths are unique; the policy interface exposes only revealed cells.
2. **Gains against random** in mean welfare gap at q=4:
   additive uncertainty −5.77 [−8.42, −3.11], regret −5.41 [−8.02, −2.80];
   complements uncertainty −14.48 [−20.93, −8.04], regret −7.44 [−14.43, −0.44];
   substitutes uncertainty −3.75 [−6.67, −0.83], regret −4.36 [−7.44, −1.28].
   Mean queries-to-exact versus random are lower, but most of those CIs span
   zero; this is a small-instance pilot, not a powered ranking claim.
3. **Regret vs uncertainty trade-off:** under complements, uncertainty yields a
   much lower mean welfare gap at q=4 than regret (+7.05 regret-minus-uncertainty,
   CI [2.17, 11.93]), though regret slightly edges tolerance/exact queries.
   Under additive and substitutes, regret has slightly lower q=4 gap means with
   intervals spanning zero. One-step regret can protect an incumbent
   high-synergy split at the cost of early welfare gap.
4. **Complements reach tolerance early** because oracle welfare is larger and
   the 2% tolerance scales with it; tolerance queries are therefore not
   directly comparable across families with different welfare scales. Fixed-
   budget gaps and exact-split recovery are the cleaner cross-family measures.

## Promotion gate disposition

**Locally satisfied:** small allocations are enumerated exactly; independent
oracle cross-check passes on all 192 instances and known hand-computed cases;
matched-query policies share the same admissible cells and truthful response
interface.

**Remains out of scope:** strategic bidding and incentive compatibility (requires
a separate response model and test); larger goods/bidders and exchange
networks with substitutes/complements; empirical auction instances; external
validation. The current values are synthetic and regenerable from seeds, so the
sealed boundary is an interface control, not a blind holdout.

## Limitations

- Three goods, two bidders, 64 instances per family; not a population study.
- Truthful bidders only; no bid shading, collusion or incentive analysis.
- Additive surrogate is misspecified for complements and substitutes, which is
  intentional for an unseen-family stress test.
- Local regenerable valuations mean a determined analyst can reconstruct full
  tables; release would need a separate custodian for genuine blinding.
- No remote, public, merged or archival action; `outputs/Program/Research.json`
  and earlier receipts are unchanged.
