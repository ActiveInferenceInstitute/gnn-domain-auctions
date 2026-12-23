# Auctions and preference discovery pilot

Local exploratory truthful-query study for GNN Research Study 23. No remote write or public release occurred.

## Gate checks

- Instances: **192** (64 each in additive, complements, substitutes).
- Exact oracle cross-check (8 splits vs 27 assignments): **True**.
- Full revelation recovers exact split for every policy/instance: **True**.
- Query paths have no duplicate cells: **True**.

## Family means (64 instances each; max 14 truthful bundle queries)

| Family | Policy | Queries to 2%/1-unit tolerance | Queries to exact split | Mean gap at q=4 | Gap at q=8 | Gap at q=10 | Exact at q=4 |
|---|---|---:|---:|---:|---:|---:|---:|
| additive | random | 3.266 | 4.516 | 7.781 | 0.828 | 0.125 | 0.312 |
| additive | uncertainty | 2.953 | 3.891 | 2.016 | 0.000 | 0.000 | 0.516 |
| additive | regret | 2.797 | 3.750 | 2.375 | 0.047 | 0.000 | 0.531 |
| complements | random | 2.781 | 2.906 | 21.750 | 14.219 | 7.609 | 0.297 |
| complements | uncertainty | 0.531 | 0.641 | 7.266 | 0.688 | 0.562 | 0.719 |
| complements | regret | 0.516 | 0.609 | 14.312 | 3.109 | 0.969 | 0.516 |
| substitutes | random | 4.172 | 4.672 | 8.328 | 0.406 | 0.109 | 0.344 |
| substitutes | uncertainty | 3.828 | 4.484 | 4.578 | 0.016 | 0.062 | 0.375 |
| substitutes | regret | 3.797 | 4.188 | 3.969 | 0.016 | 0.000 | 0.484 |

## Paired differences (left minus right across 64 instances)

| Family | Pair | Metric | Left mean | Right mean | Difference | 95% t CI |
|---|---|---|---:|---:|---:|---|
| additive | uncertainty_minus_random | queries_to_tolerance | 2.953 | 3.266 | -0.312 | [-1.058, +0.433] |
| additive | uncertainty_minus_random | queries_to_exact | 3.891 | 4.516 | -0.625 | [-1.578, +0.328] |
| additive | uncertainty_minus_random | welfare_gap_at_budget_4 | 2.016 | 7.781 | -5.766 | [-8.420, -3.112] |
| additive | regret_minus_random | queries_to_tolerance | 2.797 | 3.266 | -0.469 | [-1.200, +0.263] |
| additive | regret_minus_random | queries_to_exact | 3.750 | 4.516 | -0.766 | [-1.654, +0.123] |
| additive | regret_minus_random | welfare_gap_at_budget_4 | 2.375 | 7.781 | -5.406 | [-8.016, -2.796] |
| additive | regret_minus_uncertainty | queries_to_tolerance | 2.797 | 2.953 | -0.156 | [-0.351, +0.039] |
| additive | regret_minus_uncertainty | queries_to_exact | 3.750 | 3.891 | -0.141 | [-0.576, +0.295] |
| additive | regret_minus_uncertainty | welfare_gap_at_budget_4 | 2.375 | 2.016 | +0.359 | [-0.539, +1.258] |
| complements | uncertainty_minus_random | queries_to_tolerance | 0.531 | 2.781 | -2.250 | [-3.170, -1.330] |
| complements | uncertainty_minus_random | queries_to_exact | 0.641 | 2.906 | -2.266 | [-3.205, -1.327] |
| complements | uncertainty_minus_random | welfare_gap_at_budget_4 | 7.266 | 21.750 | -14.484 | [-20.926, -8.043] |
| complements | regret_minus_random | queries_to_tolerance | 0.516 | 2.781 | -2.266 | [-3.183, -1.348] |
| complements | regret_minus_random | queries_to_exact | 0.609 | 2.906 | -2.297 | [-3.228, -1.366] |
| complements | regret_minus_random | welfare_gap_at_budget_4 | 14.312 | 21.750 | -7.438 | [-14.433, -0.442] |
| complements | regret_minus_uncertainty | queries_to_tolerance | 0.516 | 0.531 | -0.016 | [-0.047, +0.016] |
| complements | regret_minus_uncertainty | queries_to_exact | 0.609 | 0.641 | -0.031 | [-0.075, +0.013] |
| complements | regret_minus_uncertainty | welfare_gap_at_budget_4 | 14.312 | 7.266 | +7.047 | [+2.167, +11.927] |
| substitutes | uncertainty_minus_random | queries_to_tolerance | 3.828 | 4.172 | -0.344 | [-1.048, +0.360] |
| substitutes | uncertainty_minus_random | queries_to_exact | 4.484 | 4.672 | -0.188 | [-0.939, +0.564] |
| substitutes | uncertainty_minus_random | welfare_gap_at_budget_4 | 4.578 | 8.328 | -3.750 | [-6.670, -0.830] |
| substitutes | regret_minus_random | queries_to_tolerance | 3.797 | 4.172 | -0.375 | [-1.082, +0.332] |
| substitutes | regret_minus_random | queries_to_exact | 4.188 | 4.672 | -0.484 | [-1.257, +0.288] |
| substitutes | regret_minus_random | welfare_gap_at_budget_4 | 3.969 | 8.328 | -4.359 | [-7.435, -1.284] |
| substitutes | regret_minus_uncertainty | queries_to_tolerance | 3.797 | 3.828 | -0.031 | [-0.330, +0.267] |
| substitutes | regret_minus_uncertainty | queries_to_exact | 4.188 | 4.484 | -0.297 | [-0.716, +0.122] |
| substitutes | regret_minus_uncertainty | welfare_gap_at_budget_4 | 3.969 | 4.578 | -0.609 | [-1.745, +0.527] |

## Interpretation boundary

Three goods and two bidders; synthetic seeded valuation generators; truthful queries only. The uncertainty and regret selectors use an additive Bayesian surrogate, so the complements and substitutes families are out-of-model tests. Full values are locally regenerable from published seeds; the sealed boundary is an interface control, not a blind custodian. No strategic-response or incentive-compatibility claim is made.
