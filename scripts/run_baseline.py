"""Cross-cohort baseline (one cohort per window, as in Fig. 1) on the development slice only."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))

import disruption as m  # noqa: E402
from prt.integrity import open_new  # noqa: E402

COHORTS = {1: 2001, 3: 1999, 5: 1997, 9: 1993}


def main(out=os.path.join(PKG, "results", "baseline-dev.json")):
    data = m.load()
    dev = m.split_ids(data[0].keys(), "dev")
    fits = {}
    for w, year in COHORTS.items():
        df = m.apply_filter(m.cohort_table(year, m.DATA_END_YEAR, data, dev))
        fits[str(w)] = {"cohort": year, **m.fit_eq1(df)}
    diff = fits["1"]["b_k"] - fits["9"]["b_k"]
    se = (fits["1"]["se"] ** 2 + fits["9"]["se"] ** 2) ** 0.5
    rec = {"label": "actual local execution", "slice": "development (even ids)", "fits": fits,
           "diff_1_minus_9": {"value": diff, "se": se, "ci95": [diff - 1.96 * se, diff + 1.96 * se]}}
    with open_new(out) as f:
        json.dump(rec, f, indent=1)
    print(json.dumps(rec, indent=1))


if __name__ == "__main__":
    main()
