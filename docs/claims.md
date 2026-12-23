# Evidence and claim provenance

| Claim | Source or executable measurement | Scope |
|---|---|---|
| Exact 8-split oracle agrees with independent 27-assignment enumeration on all 192 instances. | `evidence/oracle-checks.json`, `evidence/analysis.json` (`gate_checks`), `tests/test_generator.py` and `tests/test_study.py`. | Small synthetic instances: 3 goods, 2 bidders, 64 instances per family. |
| At four queries, uncertainty-directed elicitation lowers welfare gap versus random in all three families. | `evidence/analysis.json` (`families.*.paired.uncertainty_minus_random.welfare_gap_at_budget_4`); `evidence/report.md`. | Truthful queries with fixed-budget paired instances; no strategic response model. |
| Under complements at four queries, regret-directed elicitation has higher welfare gap than uncertainty. | `evidence/analysis.json` (`families.complements.paired.regret_minus_uncertainty.welfare_gap_at_budget_4`); `evidence/report.md`. | Synthetic complements family; additive surrogate deliberately misspecified. |
| Full revelation recovers exact split and query paths contain no duplicate cells. | `evidence/analysis.json` (`gate_checks`); `tests/test_study.py`. | Interface and oracle controls only; no empirical auction or incentive claim. |

All reported differences retain family, query budget, paired sample size and tolerance in the
manuscript. The pilot makes no claim of strategic robustness, incentive compatibility or field use.
