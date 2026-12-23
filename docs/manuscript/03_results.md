# Results

## Gate and oracle verification

All 192 instances were generated (64 per valuation family). The exact eight-split oracle matches
the independent 27-assignment enumeration on every instance (`oracle_independent_match` true;
oracle welfare check true). Every policy and instance recovers the exact split under full
revelation, and query paths contain no duplicate cells [@fig:checks].

## Welfare gap at four queries

At four truthful bundle queries, uncertainty-directed elicitation has lower mean welfare gap than
random in all three families [@fig:results]. In the additive family the gap is `2.016` for
uncertainty and `2.375` for regret versus `7.781` for random. In the complements family
uncertainty reaches `7.266` versus `21.750` for random, while regret reaches `14.312`. In the
substitutes family uncertainty reaches `4.578` versus `8.328` for random and `3.969` for regret.

| Family | Random gap at q=4 | Uncertainty gap at q=4 | Regret gap at q=4 |
|---|---:|---:|---:|
| Additive | 7.781 | 2.016 | 2.375 |
| Complements | 21.750 | 7.266 | 14.312 |
| Substitutes | 8.328 | 4.578 | 3.969 |

: Mean welfare gap at four truthful bundle queries across 64 paired instances per family. {#tbl:gap4}

The paired reductions versus random at four queries are `-5.766` (95% interval `[-8.420,
-3.112]`) for uncertainty in additive instances, `-14.484` (`[-20.926, -8.043]`) in complements
and `-3.750` (`[-6.670, -0.830]`) in substitutes. Regret versus random is also negative in all
three families at four queries (`-5.406`, `-7.438` and `-4.359` respectively).

## The complements trade-off

Although both value-directed policies reach tolerance and exact splits with fewer mean queries
than random under complements (`0.531` and `0.516` queries to tolerance versus `2.781`), they
differ sharply in welfare gap at four queries. Under complements, regret is worse than
uncertainty by `+7.047` (95% interval `[+2.167, +11.927]`). This is the clearest evidence of
surrogate misspecification: one-step regret can over-focus on defending a high-synergy incumbent
split while uncertainty-directed queries spread information across bundle values.

The paired differences for queries-to-tolerance and queries-to-exact versus random span zero in
additive and substitutes families, while complements shows strong reductions. Across longer
budgets, all policies converge toward exact revelation [@fig:sensitivity]; by the full 14-query
budget every policy attains exact split on every instance, so the practical question is how much
welfare gap remains at small budgets.

## Evidence boundary

These results describe seeded synthetic instances with three goods, two bidders and truthful
queries. They establish that query selection can reduce welfare gap under an exact oracle and
that surrogate misspecification can reverse the ranking between value-directed policies. They do
not establish strategic bidding outcomes, incentive compatibility, equilibrium behavior or
empirical auction performance.
