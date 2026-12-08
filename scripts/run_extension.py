"""Sealed extension: within-cohort change in the team-size slope on the evaluation cohort (odd ids).

Refuses to start if the seal in results/freeze.json is broken, and never overwrites an output.
"""
import json
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))

import disruption as m  # noqa: E402
from prt.integrity import append_progress, check_seal, open_new  # noqa: E402

YEARS, SHORT, LONG = (1993, 1994, 1995), 1, 7
FLT = {"k": (1, 10), "r": (5, 50), "c": (1, 1000)}
B, PERM, SEED = 2000, 200, 20261205
MDE = 0.0135


def paired_sample(data, ids):
    short = pd.concat([m.cohort_table(y, y + SHORT, data, ids) for y in YEARS]).set_index("pid")
    long_ = pd.concat([m.cohort_table(y, y + LONG, data, ids) for y in YEARS]).set_index("pid")
    keep = [p for p in m.apply_filter(long_.reset_index(), FLT)["pid"]
            if not np.isnan(short.loc[p, "D"]) and short.loc[p, "c"] >= 1]
    return short.loc[keep].reset_index(), long_.loc[keep].reset_index()


def delta(a, b):
    return m.fit_eq1(b)["b_k"] - m.fit_eq1(a)["b_k"]


def ni_share(df):
    return df["n_i"] / (df["n_i"] + df["n_j"]).replace(0, np.nan)


def analyse(a, b, rng):
    point = delta(a, b)
    n = len(a)
    boots = []
    for _ in range(B):
        idx = rng.integers(0, n, n)
        boots.append(delta(a.iloc[idx], b.iloc[idx]))
    lo, hi = np.percentile(boots, [2.5, 97.5])
    lo90, hi90 = np.percentile(boots, [5, 95])
    if hi < 0:
        verdict = "supported: slope falls as the same papers age"
    elif lo > 0:
        verdict = "contradicted: slope rises as the same papers age"
    elif -MDE < lo90 and hi90 < MDE:
        verdict = "tie within the equivalence margin"
    else:
        verdict = "inconclusive"
    gain = ni_share(b) - ni_share(a)
    small, large = gain[a["k"] == 1].dropna(), gain[a["k"] >= 3].dropna()
    perm = []
    for _ in range(PERM):
        a2, b2 = a.copy(), b.copy()
        for y in YEARS:
            sel = a2["year"] == y
            shuffled = rng.permutation(a2.loc[sel, "k"].to_numpy())
            a2.loc[sel, "k"] = shuffled
            b2.loc[sel, "k"] = shuffled
        perm.append(delta(a2, b2))
    return {
        "n_papers": n,
        "primary": {"delta_b_k": point, "ci95": [float(lo), float(hi)], "ci90": [float(lo90), float(hi90)],
                    "mde": MDE, "verdict": verdict},
        "short_fit": m.fit_eq1(a), "long_fit": m.fit_eq1(b),
        "mechanism": {"ni_share_gain_k1": float(small.mean()), "n_k1": int(len(small)),
                      "ni_share_gain_k3plus": float(large.mean()), "n_k3plus": int(len(large)),
                      "difference": float(small.mean() - large.mean())},
        "control_permuted_k": {"mean": float(np.mean(perm)), "sd": float(np.std(perm, ddof=1)),
                               "share_at_or_below_observed": float(np.mean(np.array(perm) <= point)),
                               "permutations": PERM},
    }


def main(pkg=PKG):
    broken = check_seal(pkg)
    if broken:
        raise SystemExit(f"seal broken, refusing to run: {broken}")
    out = os.path.join(pkg, "results", "extension.json")
    progress = os.path.join(pkg, "results", "extension-progress.jsonl")
    with open_new(out) as f:
        append_progress(progress, {"event": "start"})
        data = m.load()
        a, b = paired_sample(data, m.split_ids(data[0].keys(), "eval"))
        append_progress(progress, {"event": "sample", "n": len(a)})
        rec = {"label": "actual local execution", "slice": "evaluation (odd ids)", "years": YEARS,
               "windows": [SHORT, LONG], "filter": FLT, "bootstrap": B, "seed": SEED,
               **analyse(a, b, np.random.default_rng(SEED))}
        json.dump(rec, f, indent=1)
    append_progress(progress, {"event": "done"})
    print(json.dumps(rec["primary"], indent=1))


if __name__ == "__main__":
    main()
