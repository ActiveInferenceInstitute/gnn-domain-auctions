# Reproducibility

## Environment and commands

Use Python 3.14 or 3.15 from the repository root and run the checks under both interpreters:

```sh
PYTHON=python3.15 sh run.sh check
PYTHON=python3.14 sh run.sh check
PYTHON=python3.15 sh run.sh verify
PYTHON=python3.15 sh run.sh evidence
```

`sh run.sh check` runs the 24 pilot unit tests and the publication metadata checks.
`sh run.sh verify` checks the evidence manifest and deterministically replays all six evidence
files in a temporary directory, requiring byte-for-byte equality. `sh run.sh evidence` performs
fast committed-evidence hash verification without rewriting evidence. `sh run.sh paper` builds the
manuscript with `TEMPLATE_ROOT` pointing at the pinned Template checkout whose Git tree is
`30248e8722ff73227b3c090829a57e913ef517f6`; the wrapper verifies the renderer tree, checks
evidence, rebuilds `data/measurements.json` and figures, renders PDF and HTML, validates outputs
and writes the offline edition and receipt.

## Evidence file map

| File | Role | Scope |
|---|---|---|
| `evidence/protocol.json` | Instance space, oracle, policy, scoring and sealed-boundary definitions | Fixed study protocol |
| `evidence/oracle-checks.json` | Exact eight-split oracle and independent 27-assignment cross-check per instance | 192 instances |
| `evidence/instance-results.json` | Per-instance policy query paths and scores | 192 instances × 3 policies |
| `evidence/analysis.json` | Family summaries, paired differences, intervals and gate checks | All reported results |
| `evidence/sample-trace.json` | Four-query partial sample trace | One instance; no full valuation table |
| `evidence/report.md` | Human-readable generated result tables and boundary | Supporting summary |
| `evidence/manifest.json` | SHA-256 digests of evidence and study code files | Committed evidence identity |

: Evidence map from reported claims to local records and scope. {#tbl:evidence-map}

The historical local pilot receipt is `verification.json` (schema
`gnn-research-study-verification/v1`), with its test log, study log, replay log and test index under
`verification/`. The paper receipt is `paper/receipt.json`; it records page count, figure count,
offline HTML digest, PDF digest, source revision, release status and evidence manifest digest. The
tracked manuscript artifacts are `paper/gnn-domain-auctions.pdf` and `.html`.

## Claims, provenance and boundaries

Every numerical statement in the manuscript traces to `data/measurements.json`, generated
deterministically by `scripts/register.py` from the committed evidence files; the Template
evidence registry validates strict numeric claims and figure references against these records.
`docs/claims.md` summarizes the claim-to-evidence map. Software and provenance practice follows
citation and FAIR-data guidance [@smith2016software; @wilkinson2016fair].

This is a public research preprint: the version DOI is
[10.5281/zenodo.25581516](https://doi.org/10.5281/zenodo.25581516), the concept DOI is
[10.5281/zenodo.25579822](https://doi.org/10.5281/zenodo.25579822), the source release is
[v2026.12.23.1](https://github.com/ActiveInferenceInstitute/gnn-domain-auctions/releases/tag/v2026.12.23.1),
and no peer review is implied. The historical pilot receipt in `verification.json` records the pilot
state before publication preparation; the current receipt is regenerated from the same committed
evidence and code during the manuscript build. All findings remain bounded by the synthetic
small-instance, truthful-query protocol and limitations in `docs/review.md`.
