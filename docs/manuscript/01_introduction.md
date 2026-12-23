# Introduction

A combinatorial auction must choose an allocation without knowing every bidder's value for every
bundle. Asking for another bundle valuation can reduce welfare risk, but each query consumes
attention and time. The design question is therefore sequential: which bundle should be queried
next, and when has the market asked enough? Answering it requires a scoring rule that separates
the quality of an allocation under partial information from the computational difficulty of
optimizing it.

This paper studies **how many bundle valuations a market must ask for** in small instances where
an exact oracle can score every policy. It belongs to the Active Inference Institute GNN program's
GNN Research Study series, which turns program proposals into verified local studies with explicit
gates, receipts and scope boundaries. Standard combinatorial-auction test suites provide a
natural reference point for instance structure and benchmark discipline [@auctiontestsuite].
Here we keep the instance space deliberately small — three goods, two bidders and seven nonempty
bundles per bidder — so that optimal welfare can be enumerated and the cost of partial revelation
measured directly.

**Research questions.** (1) Can an exact eight-split oracle be independently cross-checked against
all 27 assignments of each good to bidder 1, bidder 2 or unallocated on every generated instance?
(2) At a fixed small query budget, do uncertainty-directed and regret-directed bundle queries
reduce welfare gap relative to random queries across additive, complements and substitutes
families? (3) Where do the two value-directed policies disagree, and what does that imply for
misspecified surrogate models?

**Contributions.** First, we provide a deterministic generator and exact oracle for 64 seeded
instances in each of three valuation families, with all 192 instances cross-checked by an
independent enumeration. Second, we define a sealed truthful-query interface in which policies see
only a partial valuation view and reveal one cell per query; full valuation tables stay with the
generator and evaluator. Third, we compare random, uncertainty-directed and regret-directed
policies at matched budgets and report full paired intervals, including the complements trade-off.
Fourth, we document the release boundary: truthful queries only, no strategic incentives and no
empirical auction claim.

## Relation to prior work

Combinatorial-auction research studies winner determination, bidding languages, valuation
representations and test suites [@auctiontestsuite]. Our study does not propose a new clearing
algorithm or bidding language; it isolates the value of query selection in a tiny exact-oracle
setting where welfare loss can be attributed to missing bundle information rather than solver
approximation. The additive Bayesian surrogate used for uncertainty and regret is intentionally
simple; in complements and substitutes families it is misspecified, which makes the comparison a
test of policy robustness as well as value of information.

The design follows simulation-study and preregistration practice: fixed instance seeds, explicit
estimands, paired comparisons on the same instances and complete reporting of negative trade-offs
[@morris2019simulation; @nosek2018preregistration]. Data and software provenance are recorded
through the repository, manifest and citation metadata [@wilkinson2016fair; @smith2016software].
The study also participates in the program's GNN and active-inference ontology vocabulary
[@gnnsoftware; @ontologyvfive; @fepsoftware], while its evidence remains executable Python.

## Design at a glance

The design is summarized in [@fig:design].

| Element | Choice |
|---|---|
| Instance space | 3 indivisible goods, 2 bidders, 7 nonempty bundles per bidder, 14 query cells |
| Families | additive, complements, substitutes; 64 seeded instances each (192 total) |
| Oracle | enumerate 8 splits; cross-check 27 assignments; tie-break smaller split bitmask |
| Query semantics | truthful sealed valuation of one unrevealed (bidder, bundle) cell |
| Policies | random, uncertainty-directed additive surrogate, one-step worst-case regret |
| Scoring | welfare gap at budgets 0, 2, 4, 6, 8, 10, 12, 14; tolerance max(1, 2% oracle) |

The remainder describes the generator, oracle and policies (Section 2), reports family and
budget results (Section 3), discusses validity boundaries and next tests (Section 4), and records
the reproduction protocol and claim register (Section 5).
