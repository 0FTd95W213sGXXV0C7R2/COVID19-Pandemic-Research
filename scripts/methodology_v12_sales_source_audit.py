"""Source reconciliation and sensitivity of three nominal-restaurant-sales pairs.

Research methods v1.2: M01, M03, M04, M07 (HAC lag 3).
Never promote HOLD data or post-hoc q values to formal adoption.
JST time is recorded at execution.
"""
from __future__ import annotations
from datetime import datetime, timedelta, timezone
from pathlib import Path
import hashlib
import json
import numpy as np
import pandas as pd
import statsmodels.api as sm
from statsmodels.stats.multitest import multipletests

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data/analysis_confirmed"
CONFIRMED = SOURCE / "national_month_sales_pair_join_20261216.csv"
QA = SOURCE / "national_month_sales_pair_join_20261216_qa.json"
OBS = SOURCE / "observations.csv"
OUTPUT = ROOT / "data/analysis_results/methodology_v12_sales_audit"
JST = timezone(timedelta(hours=9))
CANDIDATES = {"49": ("P01-2", "C04-9", 36),
              "253": ("P01-12", "C04-9", 36),
              "430": ("E00-1", "C04-9", 35)}
LIMIT = "2022-09"

def fit_model(d: pd.DataFrame, adjusted: bool) -> dict:
    d = d.sort_values("month").reset_index(drop=True)
    x = d.x_value.to_numpy(float)
    y = d.y_value.to_numpy(float)
    if len(d) < 25 or not np.isfinite(x).all() or not np.isfinite(y).all():
        raise ValueError("Insufficient complete finite observations")
    if x.std() < 1e-12 or y.std() < 1e-12:
        raise ValueError("Constant indicator")
    xs = (x - x.mean()) / x.std()
    ys = (y - y.mean()) / y.std()
    X = pd.DataFrame({"x": xs})
    if adjusted:
        periods = pd.PeriodIndex(d.month, freq="M")
        X["linear_time"] = (periods.year * 12 + periods.month
                            - (periods[0].year * 12 + periods[0].month)).astype(float)
        month_no = pd.PeriodIndex(d.month, freq="M").month
        month_fe = pd.get_dummies(pd.Series(month_no), prefix="month",
                                  drop_first=True, dtype=float)
        X = pd.concat([X, month_fe], axis=1)
    X = sm.add_constant(X, has_constant="add")
    if np.linalg.matrix_rank(X) < X.shape[1] or len(d) - X.shape[1] < 10:
        raise ValueError("Collinear model or insufficient residual degrees of freedom")
    model = sm.OLS(ys, X).fit(cov_type="HAC", cov_kwds={"maxlags": 3})
    ci95 = model.conf_int(alpha=.05).loc["x"]
    ci90 = model.conf_int(alpha=.10).loc["x"]
    return {"n": len(d), "beta_std": float(model.params["x"]),
            "p_hac": float(model.pvalues["x"]),
            "ci90_lower": float(ci90.iloc[0]), "ci90_upper": float(ci90.iloc[1]),
            "ci95_lower": float(ci95.iloc[0]), "ci95_upper": float(ci95.iloc[1]),
            "pearson_r": float(np.corrcoef(x, y)[0, 1]),
            "spearman_r": float(pd.Series(x).corr(pd.Series(y), method="spearman"))}

def main():
    source = pd.read_csv(CONFIRMED, dtype={"candidate_id": str, "month": str,
                                           "x_id": str, "y_id": str, "quality": str})
    prior = pd.read_csv(OBS, dtype={"candidate_id": str, "period": str,
                                    "region_code": str})
    qa = json.loads(QA.read_text(encoding="utf-8"))
    required = {"candidate_id", "month", "x_id", "y_id", "x_value", "y_value", "quality"}
    if not required.issubset(source.columns):
        raise ValueError("Confirmed data schema changed")
    if len(source) != sum(v[2] for v in CANDIDATES.values()):
        raise ValueError("Confirmed input cardinality differs")
    if set(source.candidate_id) != set(CANDIDATES):
        raise ValueError("Unexpected candidate IDs")
    if source.duplicated(["candidate_id", "month"]).any():
        raise ValueError("Duplicate candidate/month")
    if not source.quality.eq("HOLD").all():
        raise ValueError("Unexpected source QA status")
    if {str(k): int(v) for k, v in qa["counts"].items()} != {k: v[2] for k, v in CANDIDATES.items()}:
        raise ValueError("QA count manifest is inconsistent")
    if source[["x_value", "y_value"]].isna().any().any():
        raise ValueError("Missing numerical source value")
    audit = []
    models = []
    for cid, (xid, yid, expected_n) in CANDIDATES.items():
        d = source[source.candidate_id == cid].sort_values("month").copy()
        if len(d) != expected_n or not d.x_id.eq(xid).all() or not d.y_id.eq(yid).all():
            raise ValueError("Indicator IDs or expected periods changed")
        dates = pd.PeriodIndex(d.month, freq="M")
        if list(dates) != list(pd.period_range(dates.min(), dates.max(), freq="M")):
            raise ValueError("Incomplete or unordered month sequence")
        old = prior[(prior.candidate_id == cid) & (prior.region_code == "00000")].copy()
        if old.duplicated("period").any():
            raise ValueError("Repeated old observation month")
        matched = d.merge(old.rename(columns={"period": "month"})[["month", "x_value", "y_value"]],
                          on="month", how="left", validate="one_to_one",
                          suffixes=("_new", "_old"), indicator=True)
        present = matched["_merge"].eq("both")
        xok = present & np.isclose(matched.x_value_new, matched.x_value_old,
                                   rtol=1e-9, atol=1e-9)
        yok = present & np.isclose(matched.y_value_new, matched.y_value_old,
                                   rtol=1e-9, atol=1e-9)
        audit.append({"candidate_id": cid, "x_id": xid, "y_id": yid,
                      "new_n": len(d), "prior_n": len(old),
                      "common_n": int(present.sum()),
                      "missing_prior_n": int((~present).sum()),
                      "x_matched_n": int(xok.sum()),
                      "y_matched_n": int(yok.sum()),
                      "x_mismatch_n": int((present & ~xok).sum()),
                      "y_mismatch_n": int((present & ~yok).sum()),
                      "period_min": str(dates.min()), "period_max": str(dates.max()),
                      "status": "EXPLORATORY_HOLD",
                      "definition_review": "REQUIRED" if not (xok[present].all() and yok[present].all()) else "MATCHED_ON_OVERLAP"})
        windows = [("full", d)] if cid != "430" else [("pre_reporting_break", d[d.month < LIMIT]),
                                                       ("full_post_break_sensitivity", d)]
        for window, sub in windows:
            for adjusted in (False, True):
                rr = {"candidate_id": cid, "x_id": xid, "y_id": yid,
                      "window": window, "model": "OLS_HAC_trend_month_fe" if adjusted else "OLS_HAC_unadjusted",
                      "start": sub.month.min(), "end": sub.month.max(),
                      "status": "EXPLORATORY_HOLD", "adoption": "HOLD"}
                rr.update(fit_model(sub, adjusted))
                models.append(rr)
    # M02 difference sensitivity on native consecutive months. Always compute
    # differences before alignment and never interpolate or mix reporting regimes.
    for cid, (xid, yid, _) in CANDIDATES.items():
        d = source[source.candidate_id == cid].sort_values("month").copy()
        if cid == "430":
            d = d[d.month < LIMIT].copy()
        transformed = d.copy()
        transformed[["x_value", "y_value"]] = transformed[["x_value", "y_value"]].diff()
        transformed = transformed.iloc[1:].copy()
        if len(transformed) < 25:
            raise ValueError("Too few complete monthly changes")
        for adjusted in (False, True):
            window = "first_difference_pre_break" if cid == "430" else "first_difference_full"
            rr = {"candidate_id": cid, "x_id": xid, "y_id": yid,
                  "window": window, "model": "DIFFERENCE_HAC_trend_month_fe" if adjusted else "DIFFERENCE_HAC",
                  "start": transformed.month.min(), "end": transformed.month.max(),
                  "status": "EXPLORATORY_HOLD", "adoption": "HOLD"}
            rr.update(fit_model(transformed, adjusted))
            models.append(rr)
    # Post-hoc first-wave influence diagnostic: omit 2020-04 and 2020-05
    # without collapsing the calendar trend over the gap.
    omitted_months = {"2020-04", "2020-05"}
    for cid, (xid, yid, _) in CANDIDATES.items():
        sub = source[source.candidate_id == cid].copy()
        if cid == "430":
            sub = sub[sub.month < LIMIT]
        sub = sub[~sub.month.isin(omitted_months)].sort_values("month").copy()
        for adjusted in (False, True):
            rr = {"candidate_id": cid, "x_id": xid, "y_id": yid,
                  "window": "posthoc_exclude_2020_apr_may_prebreak" if cid == "430" else "posthoc_exclude_2020_apr_may",
                  "model": "OLS_HAC_exclusion_trend_month_fe" if adjusted else "OLS_HAC_exclusion_unadjusted",
                  "start": sub.month.min(), "end": sub.month.max(),
                  "status": "EXPLORATORY_HOLD", "adoption": "HOLD"}
            rr.update(fit_model(sub, adjusted))
            models.append(rr)
    out = pd.DataFrame(models)
    for (_window, _model), idx in out.groupby(["window", "model"]).groups.items():
        out.loc[idx, "q_posthoc"] = multipletests(out.loc[idx, "p_hac"].to_numpy(),
                                                  method="fdr_bh")[1]
    out["screen"] = np.select([
        (out.q_posthoc < .05) & (out.beta_std.abs() >= .5),
        out.q_posthoc < .05,
        (out.ci90_lower > -.30) & (out.ci90_upper < .30)],
        ["STRONG_EXPLORATORY", "SIGNIFICANT_SMALL_EXPLORATORY",
         "BOUNDED_NEAR_ZERO_EXPLORATORY"],
        default="INCONCLUSIVE")
    OUTPUT.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(audit).to_csv(OUTPUT / "source_reconciliation.csv", index=False)
    out.to_csv(OUTPUT / "regression_sensitivity.csv", index=False)
    summary = {"recorded_at_jst": datetime.now(JST).isoformat(),
               "candidate_ids": list(CANDIDATES),
               "joined_rows": len(source), "model_rows": len(out),
               "difference_models": int(out.model.str.startswith("DIFFERENCE_").sum()),
               "first_wave_exclusion_models": int(out.model.str.startswith("OLS_HAC_exclusion_").sum()),
               "audit": audit,
               "input_sha256": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
                                for p in (CONFIRMED, QA, OBS)},
               "quality": "EXPLORATORY_HOLD", "formal_adoption": "NONE",
               "warnings": [
                   "Sales are nominal, not inflation-adjusted or per-store normalized.",
                   "First differences compare month-to-month changes on actual contiguous months; not preregistered.",
                   "2020-Apr/May exclusion is a post-hoc influence diagnostic, not a preregistered analysis.",
                   "Candidate 430 includes months after 2022-09-26 in the full window; use pre-break as primary sensitivity.",
                   "Post-hoc BH-FDR families are exploratory and are not preregistered.",
                   "Trend and month adjustment does not address policy endogeneity, confounding, or source definition changes.",
                   "If source and prior joined values disagree, do not silently replace either source.",
                   "No causal interpretation or formal paper figure authorization."]}
    (OUTPUT / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2),
                                          encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False))
    return summary

if __name__ == "__main__":
    main()
