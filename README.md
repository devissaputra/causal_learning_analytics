# Early Assessment Submission and Subsequent Course Outcome

**[Read the preprint](https://arxiv.org/abs/2611.27005)** · [Check the reported numbers](docs/evidence-2026-12-18.md) · [Reproduction instructions](REPRODUCIBILITY.md) · [Manuscript versions](docs/2026_manuscript_evidence_reconciliation.md)

Devis Wawan Saputra (2026). *[Early Assessment Submission and Subsequent Course Outcome: A Day-30 Landmark Observational Analysis of OULAD with Explicit Weighting Diagnostics](https://arxiv.org/abs/2611.27005)*. arXiv:2611.27005. Preprint. This manuscript has not been peer reviewed.

## Quick technical review

| Review task | Entry point |
| --- | --- |
| Inspect research architecture and traceability | [Research pipeline](docs/research_pipeline.md) |
| Understand the data and provenance | [DATA.md](DATA.md) |
| Inspect the reported values and checksums | [Archived evidence](docs/evidence-2026-12-18.md) |
| Recompute or check stored results | [REPRODUCIBILITY.md](REPRODUCIBILITY.md) |
| Inspect automated tests | [tests/](tests/) |
| Cite the software | [CITATION.cff](CITATION.cff) |
| Review software reuse terms | [MIT license](LICENSE) |

The reproduction requirements pin direct dependencies, not the complete transitive or system environment. Cite the exact Git revision used. The software license does not replace upstream dataset access and reuse terms.

## What does early submission tell us about later outcomes?

I compared learners still enrolled on day 30 of OULAD module CCC, presentation 2014J. Of 1,983 eligible registrations, 133 lacked a required covariate and 30 more fell outside supported categories. The analysis compared 1,624 early submitters with 196 other learners.

| Analysis | Difference in favorable outcomes | 95% bootstrap interval |
| --- | ---: | ---: |
| Hájek weighting, propensity refit in each sample (primary) | 38.61 percentage points | 32.42 to 44.47 |
| Same contrast, propensity fixed (secondary) | 38.61 percentage points | 32.67 to 44.46 |
| Overlap weighting, propensity refit (different target population) | 32.61 percentage points | 26.67 to 38.70 |

The effective sample size was about 510, the maximum weight was 38.64 and measured imbalance remained. Assessment completion can contribute directly to passing. The association cannot establish that moving a deadline or requiring submission would improve outcomes.

[Results JSON](results/oulad_metrics.json) · [Calculations](CALCULATIONS.md) · [Data](DATA.md) · [Study design](docs/research_protocol.md) · [Analysis script](scripts/run_oulad_study.py) · [Earlier manuscript overview](paper/paper.md)

## Check the results

Run this read-only check from the repository root using standard Python 3 with assertions enabled. It reads the archived results without downloading learner records or training models.

```sh
python scripts/verify_2026_manuscript_evidence.py
```

| Run | Verified scope |
| --- | --- |
| [39684326436](https://github.com/devissaputra/causal_learning_analytics/actions/runs/39684326436) | Separate primary-cohort calculation on the verification branch. |
| [39779476102](https://github.com/devissaputra/causal_learning_analytics/actions/runs/39779476102) | Supplementary cross-presentation analysis on a research branch. |
| [42346106737](https://github.com/devissaputra/causal_learning_analytics/actions/runs/42346106737) | Compilation and unit tests on main. This job did not refit the empirical models. |

All three runs succeeded. The calculation branches and the unit-test branch have different scopes. Their status does not certify exact correspondence with every manuscript table.

![Study question, data, design and interpretation](assets/review_overview.svg)

![Defined calculation and source-linked evidence](assets/review_calculations.svg)

**Earlier review scope:** 45 existing unittest checks passed. The complete data/model experiment was not rerun in this review. Stored empirical results were inspected, not independently reproduced from raw data.

## Detailed project documentation

[![CI](https://github.com/devissaputra/causal_learning_analytics/actions/workflows/ci.yml/badge.svg)](https://github.com/devissaputra/causal_learning_analytics/actions/workflows/ci.yml)
[![Empirical Study](https://github.com/devissaputra/causal_learning_analytics/actions/workflows/empirical.yml/badge.svg)](https://github.com/devissaputra/causal_learning_analytics/actions/workflows/empirical.yml)

**Research Bundle · AI in Education · observational causal inference · learning analytics**

This repository studies a deliberately narrow question in the Open University Learning Analytics Dataset (OULAD): among learners who are registered and still under observation at presentation day 30, what adjusted contrast in favorable final course outcome is associated with having submitted at least one **non-banked** assessment by that landmark?

The design uses a day-30 landmark so treatment classification, eligibility and outcome follow-up are temporally separated. It does not claim that early submission itself causes success.


## Frozen study declaration

**Eligibility at day 30**
- registered on or before presentation day 30;
- not unregistered on or before day 30;
- withdrawn learners must have an observed unregistration date after day 30.

**Exposure**
At least one non-banked assessment submitted after registration and on or before day 30.

**Outcome**
Pass or Distinction versus Fail or withdrawal after the day-30 landmark.

**Target population**
The selected OULAD module-presentation cohort satisfying the landmark eligibility rule and the frozen complete-case adjustment rule.

**Estimand**
An ATE-style observational contrast in that landmark population under explicit causal assumptions.

## Why the landmark matters

The original prototype classified exposure using activity accumulated through day 30 while allowing withdrawals during that same period to count as adverse outcomes. That mixes treatment assignment and outcome timing.

The current protocol instead establishes eligibility at the end of the exposure window. Learners who already unregistered by day 30 are not part of the landmark population. This makes the timing contract executable and inspectable.

OULAD records unregistration day in studentRegistration and marks transferred prior-assessment results using is_banked in studentAssessment. The empirical adapter uses both fields explicitly.

## Baseline adjustment set

Numeric variables:
- studied credits;
- number of previous attempts;
- registration timing.

Categorical variables:
- age band;
- highest prior education;
- deprivation band;
- disability indicator;
- gender;
- region.

Categorical variables are one-hot encoded rather than forced into arbitrary linear ordinal scores. See [docs/causal_dag.md](docs/causal_dag.md) for the adjustment rationale and causal graph.

## Empirical workflow

1. Retrieve the pinned UCI OULAD archive and record its SHA-256.
2. Validate unique learner-registration keys.
3. Exclude banked assessment records from exposure construction.
4. Apply the day-30 registration/withdrawal landmark.
5. Select one module-presentation cohort.
6. Report complete-case exclusions for every frozen adjustment covariate.
7. Restrict categorical baseline levels that have no observed exposed or unexposed comparison and record every positivity-support exclusion.
8. Fit a standardized numeric + one-hot categorical logistic propensity model.
9. Inspect overlap, IPW weights, effective sample size and covariate balance.
10. Report raw, Horvitz-Thompson and Hájek ATE-style contrasts.
11. Use a **full-refit bootstrap** that refits the propensity model inside every resample as the primary ATE uncertainty interval.
12. Retain the fixed-propensity bootstrap as a secondary diagnostic.
13. Report overlap-weighted ATO sensitivity with its own full-refit interval and balance diagnostics.
14. Run common-support, clipping and propensity-specification sensitivity analyses.
15. Generate empirical propensity, balance, weight and sensitivity figures.
16. Preserve causal non-claims and review flags.

## Reproduce the primary cohort

For normal development:

    python -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
    python -m unittest discover -s tests -v
    python scripts/run_oulad_study.py --module CCC --presentation 2014J --bootstrap 1000

For the pinned environment, use [requirements-repro.txt](requirements-repro.txt).

Supply the module and presentation together. The runner rejects a single cohort argument.

## Evidence map

| Evidence | Location |
|---|---|
| Dataset source and temporal fields | DATA.md |
| Research protocol | docs/research_protocol.md |
| Causal graph and adjustment rationale | docs/causal_dag.md |
| Dataset card | docs/dataset_card.md |
| Analysis card | reports/model_card.md |
| Executable OULAD adapter | scripts/run_oulad_study.py |
| Core IPW implementation | src/causal_learning_analytics/core.py |
| Core + adapter tests | tests/ |
| Machine-readable empirical record | results/oulad_metrics.json |
| Generated empirical summary | results/summary.md |
| Empirical figures | results/figures/ |
| Public preprint | [arXiv:2611.27005](https://arxiv.org/abs/2611.27005) |
| Earlier overview | [paper/paper.md](paper/paper.md) |
| Ethics and non-claims | ETHICS.md |
| Evidence contract | RESEARCH_BUNDLE.md |

## Interpretation boundary

Measured covariate balance does not prove exchangeability. OULAD does not fully measure motivation, prior achievement, work constraints, access, instructional context or every determinant of both early submission and final outcome. The adjusted contrast remains observational unless the causal assumptions are independently defensible.

This repository is a transparent causal-learning-analytics research bundle, not a learner-scoring or intervention-deployment system.
