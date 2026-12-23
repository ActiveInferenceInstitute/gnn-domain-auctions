# Abstract

**Context.** Combinatorial auctions allocate indivisible goods when bidders value bundles
non-additively. Eliciting every bundle valuation is costly, so a market needs to choose which
bundle valuations to ask for and how many queries are enough. Small instances with an exact
oracle make it possible to measure the welfare cost of partial information without confusing
optimizer error with ill-posed scoring.

**Approach.** We construct 192 synthetic instances with three indivisible goods, two bidders and
seven nonempty bundles per bidder, 64 seeded instances in each of three valuation families:
additive, complements and substitutes. An exact oracle enumerates all eight splits of the goods
and is independently cross-checked against all 27 assignments of each good to bidder 1, bidder 2
or unallocated. Three truthful-query policies — random, uncertainty-directed under an additive
Bayesian surrogate and one-step worst-case regret — reveal one sealed valuation per query across
fixed budgets up to full revelation. The primary outcome is welfare gap: oracle welfare minus the
true welfare of the allocation chosen from posterior means.

**Findings.** The independent oracle check agrees on all 192 instances, full revelation recovers
the exact split for every policy and instance, and query paths contain no duplicate cells. At four
truthful bundle queries, uncertainty-directed elicitation lowers mean welfare gap relative to
random in every family: additive `2.016` versus `7.781`, complements `7.266` versus `21.750` and
substitutes `4.578` versus `8.328`. Under complements, however, one-step regret is worse than
uncertainty at four queries (`14.312` versus `7.266`; paired difference `+7.047`, 95% interval
`[+2.167, +11.927]`), exposing a misspecified-surrogate trade-off even though both value-directed
policies reach tolerance and exact splits with fewer queries than random.

**Scope.** Three goods, two bidders, synthetic seeded valuation generators and truthful queries
only. No strategic bidding, incentive compatibility, equilibrium or empirical auction claim is
made. Full valuation tables are locally regenerable from published seeds; the sealed interface is
an interface control, not a blind custodian. The additive Bayesian surrogate is deliberately
misspecified for complements and substitutes.

**Outlook.** Exact-oracle small instances provide a testing ground for elicitation policies before
strategic-response models or larger exchange networks are introduced.

**Keywords:** combinatorial auctions; preference elicitation; value of information; exact oracle;
paired simulation; reproducibility
