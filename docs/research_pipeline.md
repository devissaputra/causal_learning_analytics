# Research pipeline and verification boundaries

This diagram summarizes the documented preprint analysis, not a new experiment or an independently verified execution.

```mermaid
flowchart TD
A[UCI OULAD archive] --> B[Registration and assessment validation]
B --> C[Day-30 landmark cohort]
C --> D[Complete cases and categorical support]
D --> E[Propensity estimation]
E --> F[Weighting and balance diagnostics]
F --> G[Full-refit bootstrap and sensitivity analyses]
G --> H[Metrics JSON]
H --> J[Archived evidence checks]
J --> K[Selected preprint claim checks]
```

## Traceability and review

| Analysis | Executable entry point | Output |
| --- | --- | --- |
| CCC/2014J landmark analysis | [Runner](../scripts/run_oulad_study.py) | [JSON](../results/oulad_metrics.json) |
| Selected numerical claims | [Verifier](../scripts/verify_2026_manuscript_evidence.py) | [Claim-to-field mapping and pinned hashes](evidence-2026-12-18.md) |

See [reproduction instructions](../REPRODUCIBILITY.md) and [manuscript reconciliation](2026_manuscript_evidence_reconciliation.md). The exact public manuscript source, all tables and figures, and a fresh clean-environment reproduction remain unverified. Direct dependency pins are not a complete environment lock. No formal GitHub release was listed at the time of this documentation review (26 December 2026); use the pinned evidence revision in the evidence guide.
