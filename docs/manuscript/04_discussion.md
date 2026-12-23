# Discussion

## What the evidence supports

In a three-good, two-bidder combinatorial-auction setting with an exact oracle, four truthful
bundle queries directed by uncertainty or one-step regret reduce mean welfare gap relative to
random allocation in all three valuation families. The effect is largest under complements, where
random queries leave a gap of `21.750` and uncertainty-directed queries leave `7.266`. This
supports the value of targeted bundle elicitation at small query budgets even when the surrogate
model is simple.

The study also finds a clear trade-off between the two value-directed policies. Under
complements, regret-directed querying performs worse than uncertainty at four queries
(`+7.047`, 95% interval `[+2.167, +11.927]`), even though both reach tolerance and exact splits
with fewer mean queries than random. The additive surrogate is misspecified in this family, and
one-step worst-case regret can spend queries defending a high-synergy incumbent split instead of
reducing broad value uncertainty. Reporting both metrics — queries-to-tolerance and welfare gap at
fixed budgets — is therefore essential: a policy can look efficient to reach a tolerance while
leaving larger expected welfare loss at intermediate budgets.

## Relation to prior work and program context

Combinatorial-auction test suites typically specify instance generators, valuation families and
evaluation protocols for comparing algorithms [@auctiontestsuite]. We reuse that structure at a
tiny scale where exact enumeration is possible, and focus on the information-acquisition side of
auction design rather than winner determination. The sealed truthful-query interface keeps the
oracle and full valuations with the evaluator, so policies can be compared on equal information
without claiming a secure multi-party implementation.

The study follows simulation-study practice by pre-defining families, seeds, budgets, paired
instances and intervals, and by retaining negative results [@morris2019simulation;
@nosek2018preregistration]. It is also registered in the program's GNN and ontology vocabulary
[@gnnsoftware; @ontologyvfive; @fepsoftware], with executable evidence and reproducible receipts
[@wilkinson2016fair; @smith2016software]. The value of information in this study is measured by
exact procedural regret; it is not a claim about strategic bidding behavior.

## Threats to validity and limitations

- **Scale.** Three goods and two bidders with seven bundles per bidder is a minimal exact-oracle
  setting. Larger exchange networks with many goods, bidders, complements and substitutes may
  change both surrogate specification and query policy rankings.
- **Truthful queries only.** Policies receive truthful sealed values; strategic responses,
  misreporting and incentive compatibility are not modeled. A truthful-query policy ranking does
  not establish incentive compatibility or equilibrium outcomes.
- **Surrogate misspecification.** Both uncertainty and regret policies use an additive Bayesian
  linear surrogate. Complements and substitutes are deliberately out-of-model families, and the
  regret policy's worst-case perturbation is a heuristic significance interval rather than an
  optimal robust decision rule.
- **Sealed boundary.** The sealed interface is a local software control that keeps full values
  out of policy code during evaluation; full valuation tables are regenerable from published
  seeds and this is not a blind custodian or cryptographic commitment scheme.
- **Statistical scope.** Intervals reflect paired variability across 64 synthetic instances per
  family, not a population of real auctions or bidder populations.

## Implications and next tests

For market design, the result suggests that elicitation policy and surrogate model should be
evaluated together: a policy that is effective under an additive surrogate may underperform under
complementarities even when it reaches tolerance quickly. Next tests should (1) expand to larger
instance families and multi-item exchange networks; (2) evaluate richer value models for
complementarities and substitutes; (3) introduce strategic-response models separately and test
incentive properties without conflating them with truthful value of information; and (4) compare
query policies at matched computation and welfare budgets rather than query count alone.

## Conclusion

An exact-oracle combinatorial-auction pilot shows that four truthful bundle queries selected by
uncertainty or one-step regret beat random querying on welfare gap across additive, complements
and substitutes families, while exposing a complements trade-off where regret underperforms
uncertainty under a misspecified additive surrogate. The result is a bounded, reproducible
reference point for preference-elicitation design, not an empirical or incentive-compatibility
claim.
