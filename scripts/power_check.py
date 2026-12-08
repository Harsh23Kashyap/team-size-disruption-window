"""Discriminating-power check on the development slice: paper-bootstrap SE of the within-cohort slope change."""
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
from prt.integrity import open_new  # noqa: E402

YEARS, SHORT, LONG, B, SEED = (1993, 1994, 1995), 1, 7, 500, 20261205


def main(out=os.path.join(PKG, "results", "power-check-dev.json")):
    data = m.load()
    dev = m.split_ids(data[0].keys(), "dev")
    res = {}
    for rlo in (1, 5):
        flt = {"k": (1, 10), "r": (rlo, 50), "c": (1, 1000)}
        short = pd.concat([m.cohort_table(y, y + SHORT, data, dev) for y in YEARS]).set_index("pid")
        long_ = pd.concat([m.cohort_table(y, y + LONG, data, dev) for y in YEARS]).set_index("pid")
        keep = m.apply_filter(long_.reset_index(), flt)["pid"]
        keep = [p for p in keep if not np.isnan(short.loc[p, "D"]) and short.loc[p, "c"] >= 1]
        a, b = short.loc[keep].reset_index(), long_.loc[keep].reset_index()
        point = m.fit_eq1(b)["b_k"] - m.fit_eq1(a)["b_k"]
        rng = np.random.default_rng(SEED)
        boots = []
        for _ in range(B):
            idx = rng.integers(0, len(keep), len(keep))
            boots.append(m.fit_eq1(b.iloc[idx])["b_k"] - m.fit_eq1(a.iloc[idx])["b_k"])
        se = float(np.std(boots, ddof=1))
        res[f"r>={rlo}"] = {"n_dev": len(keep), "delta_long_minus_short": point, "boot_se": se,
                            "half_width_95": 1.96 * se,
                            "projected_half_width_95_eval": 1.96 * se}  # evaluation slice is the same size (odd ids)
    with open_new(out) as f:
        json.dump({"label": "authored diagnostic", "slice": "development (even ids)", "years": YEARS,
                   "windows": [SHORT, LONG], "bootstrap": B, "seed": SEED, "results": res}, f, indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
