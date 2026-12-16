"""Exploratory-only analysis of data/analysis_confirmed (v1.2).
Source is a confirmed analysis INPUT, not an approved inference or paper result.
No zero filling, no implicit time aggregation, no causal interpretation.
Recorded: 2026-12-16 JST; runtime timestamps are also JST.
"""
from __future__ import annotations
from datetime import datetime, timedelta, timezone
from pathlib import Path
import json
import re
import sys

import numpy as np
import pandas as pd
from statsmodels.stats.multitest import multipletests
from methodology_v12_primitives import correlation, regression, twfe

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data/analysis_confirmed"
OUTPUT = ROOT / "data/analysis_results/methodology_v12_confirmed"
REQUIRED = ["candidate_id", "x_id", "y_id", "period", "region_code",
            "x_value", "y_value", "model", "quality", "source_path"]
JST = timezone(timedelta(hours=9))


def fail(message: str):
    raise ValueError(message)


def period_type(series: pd.Series):
    values = series.astype(str)
    if values.str.fullmatch(r"\d{4}-\d{2}").all():
        return "monthly", pd.PeriodIndex(values, freq="M")
    if values.str.fullmatch(r"\d{4}-\d{2}-\d{2}").all():
        days = pd.to_datetime(values, format="%Y-%m-%d", errors="raise")
        if not (days.dt.weekday == 0).all():
            fail("Weekly dates are not Monday anchors")
        return "weekly", pd.PeriodIndex(days, freq="W-SUN")
    fail("Mixed or unsupported period labels")


def fit_candidate(batch_row: dict, frame: pd.DataFrame):
    cid = batch_row["candidate_id"]
    x_id, y_id, model = (batch_row[k] for k in ("x_id", "y_id", "model"))
    base = {"candidate_id": cid, "x_id": x_id, "y_id": y_id, "model": model,
            "group": batch_row["group"], "n_expected": int(batch_row["n"]),
            "status": "SKIPPED", "adoption": "HOLD", "reason": "",
            "n": np.nan, "period_min": "", "period_max": "", "frequency": "",
            "regions": np.nan, "pearson": np.nan, "spearman": np.nan,
            "coefficient": np.nan, "p_raw": np.nan, "ci95_lower": np.nan,
            "ci95_upper": np.nan, "q_exploratory": np.nan, "family": "",
            "hac_lag": np.nan, "source_paths": ""}
    try:
        if frame.empty:
            fail("No observations for candidate")
        if not (frame["candidate_id"] == cid).all():
            fail("Candidate ID mismatch")
        for field, expected in (("x_id", x_id), ("y_id", y_id), ("model", model)):
            if not frame[field].eq(expected).all():
                fail("Candidate metadata conflict: " + field)
        if not frame.quality.eq("HOLD").all():
            fail("Unexpected source quality: do not change adoption automatically")
        if not batch_row["status"] == "READY_EXPLORATORY":
            fail("Not marked ready for exploratory computation")
        if len(frame) != int(batch_row["n"]):
            fail("Observation count does not match batch")
        if frame[["period", "region_code"]].isna().any().any():
            fail("Missing time or region keys")
        if frame.duplicated(["period", "region_code"]).any():
            fail("Duplicate region/period keys")
        if frame[["x_value", "y_value"]].isna().any().any():
            fail("Non-numeric or missing values require input QA")
        if not np.isfinite(frame[["x_value", "y_value"]].to_numpy(dtype=float)).all():
            fail("Nonfinite values")
        frequency, periods = period_type(frame["period"])
        frame = frame.copy()
        frame["_time"] = periods
        frame.sort_values(["_time", "region_code"], inplace=True)
        if x_id == "E00-1" or y_id == "E00-1":
            last_valid = "2022-08" if frequency == "monthly" else "2022-09-19"
            if frame.period.max() > last_valid:
                fail("Case-reporting regime break: observations beyond safe window")
        base.update(n=len(frame), frequency=frequency,
                    period_min=str(frame.period.min()), period_max=str(frame.period.max()),
                    regions=frame.region_code.nunique(),
                    source_paths=";".join(sorted(frame.source_path.unique())))
        if model == "OLS_HAC":
            if frame.region_code.nunique() != 1:
                fail("National time-series model has multiple regions")
            if len(frame) < 12:
                fail("Fewer than 12 time observations")
            ordered = frame["_time"].tolist()
            expected = list(pd.period_range(ordered[0], ordered[-1],
                                             freq="M" if frequency == "monthly" else "W-SUN"))
            if ordered != expected:
                fail("Missing time periods; no silent interpolation")
            n = len(frame)
            lag = max(1, min(n - 2, int(np.floor(4 * (n / 100) ** (2 / 9)))))
            result = regression(frame.y_value, frame[["x_value"]],
                                cov_type="HAC", maxlags=lag)
            pearson = correlation(frame.x_value, frame.y_value)["coefficient"]
            spearman = correlation(frame.x_value, frame.y_value, "spearman")["coefficient"]
            base.update(status="EXPLORATORY_HOLD", pearson=pearson,
                        spearman=spearman, coefficient=result["coefficients"][1],
                        p_raw=result["p"][1], ci95_lower=result["ci95"][1][0],
                        ci95_upper=result["ci95"][1][1], hac_lag=lag,
                        family="exploratory_" + batch_row["group"] + "_" + frequency + "_OLS_HAC",
                        reason="Unadjusted exposure/outcome association; trend and seasonality not controlled")
        elif model == "TWFE_REGION_CLUSTER":
            if frequency != "monthly":
                fail("Panel requires monthly periods")
            if frame.region_code.nunique() < 3:
                fail("Insufficient geographical units")
            if frame["_time"].nunique() < 6:
                fail("Insufficient distinct months")
            # Region and month effects; region clustering. Exposure variation and
            # matrix rank are checked within the primitive.
            result = twfe(frame, "region_code", "_time", "y_value", "x_value")
            base.update(status="EXPLORATORY_HOLD", coefficient=result["coefficients"][1],
                        p_raw=result["p"][1], ci95_lower=result["ci95"][1][0],
                        ci95_upper=result["ci95"][1][1],
                        family="exploratory_" + batch_row["group"] + "_monthly_TWFE",
                        reason="Panel outcome definition and policy endogeneity require review")
        else:
            fail("Unsupported model")
    except (ValueError, KeyError, TypeError, np.linalg.LinAlgError) as exc:
        base["status"] = "SKIPPED"
        base["reason"] = f"{type(exc).__name__}: {exc}"
    return base


def run():
    batch = pd.read_csv(SOURCE / "batch.csv", dtype=str, keep_default_na=False)
    obs = pd.read_csv(SOURCE / "observations.csv", dtype={
        "candidate_id": str, "x_id": str, "y_id": str, "period": str,
        "region_code": str, "model": str, "quality": str, "source_path": str
    })
    manifest = pd.read_csv(SOURCE / "manifest.csv", dtype=str, keep_default_na=False)
    # Follow newly added confirmed input candidates without silently accepting partial batches.
    if not len(batch) or not len(manifest) or not len(obs):
        fail("Empty batch, manifest or observations")
    if not batch["n"].str.fullmatch(r"\d+").all():
        fail("Non-integer expected observation counts")
    if int(batch["n"].astype(int).sum()) != len(obs):
        fail("Batch declared observation counts do not equal observation rows")
    if any(t.candidate_id.duplicated().any() for t in (batch, manifest)):
        fail("Duplicate candidate_id in catalog")
    if not set(batch.candidate_id).issubset(set(manifest.candidate_id)):
        fail("Batch IDs not a subset of manifest")
    if list(obs.columns) != REQUIRED:
        fail(f"Unexpected observations columns: {list(obs.columns)}")
    if set(obs.candidate_id) != set(batch.candidate_id):
        fail("Observed candidates do not match batch candidates")
    obs[["x_value", "y_value"]] = obs[["x_value", "y_value"]].apply(pd.to_numeric, errors="coerce")
    # Historical all-cause H01-1 rows for 448/498 used the wrong wide-table field.
    # Enforce the corrected 27-month mortality source before EVERY full-batch run.
    corrected = pd.read_csv(SOURCE/"national_month_epi_outcome_join_20261216.csv",
                            dtype={"candidate_id":str,"month":str})
    for cid in ("448","498"):
        got = obs[obs.candidate_id==cid].copy()
        truth = corrected[corrected.candidate_id==cid].copy()
        if (len(got)!=27 or len(truth)!=27 or
            got.period.max()>"2022-08" or got.period.min()!="2020-06" or
            not got.source_path.eq("data/analysis_confirmed/national_month_epi_outcome_join_20261216.csv").all()):
            fail(f"Corrected 27-month all-cause series not adopted for {cid}")
        check = got.merge(truth,left_on="period",right_on="month",
                          validate="one_to_one",indicator=True)
        if len(check)!=27 or not check._merge.eq("both").all():
            fail(f"Correction join integrity failed for {cid}")
        # Values from the joined observations have x_value_x/y_value_x;
        # source-corrected observations are x_value_y/y_value_y.
        if not (np.allclose(check.x_value_x,check.x_value_y,rtol=1e-11,atol=1e-7)
                and np.allclose(check.y_value_x,check.y_value_y,rtol=1e-11,atol=1e-7)):
            fail(f"Corrected source numerical mismatch for {cid}")
    groups = {cid: frame for cid, frame in obs.groupby("candidate_id", sort=False)}
    results = [fit_candidate(row, groups.get(row["candidate_id"], obs.iloc[0:0]))
               for row in batch.to_dict("records")]
    frame = pd.DataFrame(results)
    # These post-hoc exploratory families are NOT preregistered.
    for family, index in frame.loc[(frame.status == "EXPLORATORY_HOLD") &
                                   frame.p_raw.notna()].groupby("family").groups.items():
        p = frame.loc[index, "p_raw"].astype(float)
        frame.loc[index, "q_exploratory"] = multipletests(p.to_numpy(),
                                                          alpha=0.05,
                                                          method="fdr_bh")[1]
    OUTPUT.mkdir(parents=True, exist_ok=True)
    frame.to_csv(OUTPUT / "results.csv", index=False)
    failures = frame.loc[frame.status != "EXPLORATORY_HOLD",
                         ["candidate_id", "reason"]].to_dict("records")
    summary = {
        "recorded_at_jst": datetime.now(JST).isoformat(),
        "input_directory": "data/analysis_confirmed",
        "input_files": {"observations": "observations.csv", "batch": "batch.csv",
                        "manifest": "manifest.csv"},
        "observations": len(obs), "batch_candidates": len(batch),
        "candidate_results": len(frame),
        "model_counts": batch.model.value_counts().to_dict(),
        "status_counts": frame.status.value_counts().to_dict(),
        "families": frame.loc[frame.status == "EXPLORATORY_HOLD", "family"].value_counts().to_dict(),
        "skipped": failures,
        "formal_adoption": "NONE",
        "warnings": ["All inputs are HOLD and exploratory only",
                     "The BH-FDR families are post-hoc exploratory, not pre-registered",
                     "Correlation does not establish causation",
                     "No automated paper-figure selection",
                     "All results must undergo source, definition, trend and sensitivity review"]
    }
    (OUTPUT / "summary.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({k: summary[k] for k in
                      ("recorded_at_jst", "observations", "batch_candidates",
                       "status_counts", "model_counts", "formal_adoption")},
                     ensure_ascii=False))
    if not (OUTPUT / "results.csv").exists():
        fail("Output was not produced")
    # The runner is intentionally non-fatal for candidate-level holds.
    return frame


if __name__ == "__main__":
    run()
