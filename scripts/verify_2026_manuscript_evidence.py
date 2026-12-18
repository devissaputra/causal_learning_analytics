#!/usr/bin/env python3
"""Read-only check of OULAD manuscript metrics and distinct bootstrap procedures.
Not a rerun of the propensity model, data pipeline or independent replication.
"""
import json

if not __debug__:
    raise RuntimeError("Run this check with Python assertions enabled.")

from pathlib import Path
r = json.loads((Path(__file__).resolve().parents[1] / "results/oulad_metrics.json").read_text())
assert r["sample_size"] == 1820
assert r["treated_count"] == 1624
assert r["control_count"] == 196
assert r["landmark_day"] == 30
def close(actual, expected, tolerance=0.00006):
    assert abs(actual - expected) <= tolerance, (actual, expected)
close(r["raw_mean_difference"], 0.3743)
close(r["ipw_ate_hajek"], 0.3861)
primary = r["full_refit_bootstrap"]
assert primary["iterations_valid"] == 1000
assert "refit" in primary["method"].lower()
for actual, expected in zip(primary["interval"], [0.3242,0.4447]):
    close(actual, expected)
for actual, expected in zip(r["hajek_ate_ci"], [0.3267,0.4446]):
    close(actual, expected)
assert primary["interval"] != r["hajek_ate_ci"]
close(r["overlap_weighting_sensitivity"]["estimate"], 0.3261)
for actual, expected in zip(primary["overlap_weighting_interval"], [0.2667,0.3870]):
    close(actual, expected)

flow = r["flow"]["missing_data"]
assert (r["cohort"]["code_module"], r["cohort"]["code_presentation"]) == ("CCC", "2014J")
assert flow["landmark_cohort_before_complete_case"] == 1983
assert flow["excluded_for_any_missing_covariate"] == 133
assert flow["complete_case_before_support_n"] == 1850
assert flow["categorical_support"]["excluded_for_categorical_empirical_support"] == 30
assert flow["complete_case_n"] == r["sample_size"]
assert r["treated_count"] + r["control_count"] == r["sample_size"]
assert round(r["weight_diagnostics"]["overall_ess"], 2) == 509.52
assert round(r["weight_diagnostics"]["max_weight"], 2) == 38.64
assert round(r["ipw_ate_hajek"] * 100, 2) == 38.61
assert round(r["overlap_weighting_sensitivity"]["estimate"] * 100, 2) == 32.61
for interval, points in (
    (primary["interval"], [32.42, 44.47]),
    (r["hajek_ate_ci"], [32.67, 44.46]),
    (primary["overlap_weighting_interval"], [26.67, 38.70]),
):
    assert [round(x * 100, 2) for x in interval] == points

print("PASS: 2026 manuscript's primary full-refit and secondary fixed-propensity intervals are correctly distinguished.")
print("LIMITATION: this does not independently reproduce raw-data computations or causal identification.")
