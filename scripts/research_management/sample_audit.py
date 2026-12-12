"""Freeze a reproducible audit sample from a JSON array of unique string IDs."""
import argparse
import hashlib
import json
import math
import random
from datetime import datetime, timezone, timedelta
from fractions import Fraction
from pathlib import Path

def required_sample(n, rate="0.01", confidence="0.95"):
    r, c = Fraction(rate), Fraction(confidence)
    if n < 1 or not 0 < r <= 1 or not 0 < c < 1:
        raise ValueError("Invalid population, rate or confidence")
    d = math.ceil(n * r)
    # Exact rational arithmetic; no floating point boundary errors.
    p = Fraction(1)
    k = 0
    while p > 1-c:
        p *= Fraction(max(0, n-d-k), n-k)
        k += 1
    return k, d

def make_plan(ids, seed, rate="0.01", confidence="0.95", full=False,
              reason="", actor="", population="", source_version=""):
    if not isinstance(ids, list) or not ids or any(not isinstance(i,str) or not i for i in ids):
        raise ValueError("Expected nonempty JSON array of string IDs")
    if len(set(ids)) != len(ids):
        raise ValueError("Duplicate population IDs")
    if not all((reason, actor, population, source_version)):
        raise ValueError("Missing audit provenance")
    ids = sorted(ids)
    n = len(ids)
    k, d = required_sample(n, rate, confidence)
    selected = ids if full else sorted(random.Random(seed).sample(ids,k))
    digest = hashlib.sha256(json.dumps(ids,ensure_ascii=False,separators=(",",":")).encode()).hexdigest()
    return dict(population=population, source_version=source_version, actor=actor,
                reason=reason, population_sha256=digest, N=n, k=len(selected),
                minimum_k=k, D=d, error_rate=str(rate), confidence=str(confidence),
                sample_percent=100*len(selected)/n, seed=seed,
                method="census" if full else "Python random.Random.sample; sorted IDs",
                python_version=__import__("sys").version, selected_ids=selected,
                created_at_jst=datetime.now(timezone(timedelta(hours=9))).isoformat(),
                status="PLAN_ONLY_NOT_AUDITED")

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("input",type=Path)
    p.add_argument("output",type=Path)
    p.add_argument("--seed",type=int,required=True)
    p.add_argument("--actor",required=True)
    p.add_argument("--population",required=True)
    p.add_argument("--source-version",required=True)
    p.add_argument("--reason",required=True)
    p.add_argument("--rate",default="0.01")
    p.add_argument("--confidence",default="0.95")
    p.add_argument("--full",action="store_true")
    a=p.parse_args()
    raw=a.input.read_bytes()
    plan=make_plan(json.loads(raw),a.seed,a.rate,a.confidence,a.full,a.reason,a.actor,a.population,a.source_version)
    plan["input_sha256"]=hashlib.sha256(raw).hexdigest()
    with a.output.open("x",encoding="utf-8") as f:
        json.dump(plan,f,ensure_ascii=False,indent=2)
        f.write("\n")

if __name__ == "__main__":
    main()
