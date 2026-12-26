# Reproducing the OULAD CCC/2014J analysis

[Public preprint](https://arxiv.org/abs/2611.27005) · [Archived result fields and checksums](docs/evidence-2026-12-18.md) · [Verification history](docs/2026_manuscript_evidence_reconciliation.md)

## Check stored values

Run this read-only check from the repository root using standard Python 3 with assertions enabled. It reads the archived results without downloading learner records or training models.

```sh
python scripts/verify_2026_manuscript_evidence.py
```

## Recompute from source data

Use a separate working copy because the analysis writes generated files. The following commands assume Python 3.11, access to the public data sources and a POSIX shell. Direct package versions are listed in [requirements-repro.txt](requirements-repro.txt). Platform libraries and transitive dependencies can vary.

```sh
python3.11 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-repro.txt
python scripts/run_oulad_study.py --module CCC --presentation 2014J --bootstrap 1000
python scripts/verify_2026_manuscript_evidence.py
```

Compare the source fingerprints, cohort sizes, definitions and reported precision with the [pinned evidence](docs/evidence-2026-12-18.md). A byte-level difference in generated JSON can reflect execution metadata. Investigate numerical differences before changing the reference files. Keep learner-level data outside version control.

## Development environment

    python -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
    python -m unittest discover -s tests -v
    python scripts/run_oulad_study.py --module CCC --presentation 2014J --bootstrap 1000

## Pinned environment

Use Python 3.11 and the checked-in top-level pins:

    python -m venv .venv
    source .venv/bin/activate
    pip install -r requirements-repro.txt
    python -m unittest discover -s tests -v
    python scripts/run_oulad_study.py --module CCC --presentation 2014J --bootstrap 1000

The empirical GitHub Actions workflow runs the test suite before the real-data study.

## Frozen data path

The runner retrieves UCI OULAD dataset 349, stores the archive in gitignored data/cache/, records the archive SHA-256, and extracts only:

- studentInfo.csv;
- studentRegistration.csv;
- assessments.csv;
- studentAssessment.csv.

Raw learner data are not committed.

## Frozen design path

The runner:
1. validates unique learner-registration keys;
2. excludes banked assessment results from exposure construction;
3. excludes submissions predating registration;
4. establishes day-30 landmark eligibility;
5. selects exactly one module-presentation;
6. records complete-case exclusions;
7. fits the frozen propensity specification;
8. generates diagnostics, effect estimates, full-refit bootstrap uncertainty and sensitivity analyses.

## Repeated computation

The primary bootstrap seed is stored in generated metrics. Propensity-model fitting uses a fixed random state. The archive bytes, environment versions and generated results are recorded.

## Generated evidence

- results/oulad_metrics.json;
- results/summary.md;
- paper/results.md;
- results/figures/.

## Reproduction boundary

Exact floating-point output can vary with Python, numerical libraries, operating system and low-level linear algebra. requirements-repro.txt pins the top-level empirical packages used by the research workflow, while generated metrics record the actual runtime versions.

Reproduction of the numbers does not independently validate the causal identification assumptions.

## Environment replay audit (26 December 2026)

[Successful GitHub Actions run](https://github.com/devissaputra/causal_learning_analytics/actions/runs/51915175120) at revision `c227c0fe44695c9a3579e0b80ad4e7570d5c744e` resolved dependencies in a fresh Python 3.11 environment, replayed the resolved package list in a second environment, checked package consistency, ran tests and checked archived numerical evidence. [Audit artifact](https://github.com/devissaputra/causal_learning_analytics/actions/runs/51915175120/artifacts/17899740360) contains the resolved package list and runtime metadata; GitHub reports expiry on 26 March 2027. Download and retain it for longer-term reuse. This is a platform-specific package-version snapshot, not a hash-locked cross-platform environment or a fresh raw-data experiment.

## Fresh raw-data reproduction (26 December 2026)

[Read-only reproduction run 51918558426](https://github.com/devissaputra/causal_learning_analytics/actions/runs/51918558426) completed successfully at revision `4022087484abd2314fb28d5537f59f62de9dc9df`. The workflow reran CCC/2014J with 1,000 bootstrap iterations and passed the archived-evidence verifier before and after recomputation. Generated aggregate outputs were uploaded separately; canonical results were not overwritten. This is automated reproduction, not independent third-party validation or exhaustive manuscript reconciliation.
