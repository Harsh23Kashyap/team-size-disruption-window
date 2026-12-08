"""Disruption Index and Eq. 1 of arXiv 2502.00219v2, reimplemented on the SNAP cit-HepTh network."""
import gzip
import os
import re
import tarfile
from collections import defaultdict
from datetime import date

import numpy as np
import pandas as pd
import statsmodels.api as sm

CACHE = os.environ.get("HEPTH_CACHE", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "cache", "datasets", "snap-cit-hepth"))
DATA_END_YEAR = 2002  # last full calendar year in the network; plays the role of the paper's 2020
FILTER = {"k": (1, 10), "r": (5, 50), "c": (1, 1000)}  # in-network r and c; see PROTOCOL.md Data


def team_size(authors):
    """Count names in an arXiv Authors line. Parenthesised affiliations are dropped first."""
    text = re.sub(r"\([^)]*\)", " ", authors)
    parts = re.split(r",|\band\b|&|;", text)
    return sum(1 for p in parts if re.search(r"[A-Za-z]{2,}", p))


def id_date(pid):
    """Submission month from an old-style arXiv id (YYMMNNN, leading zeros lost in the SNAP files)."""
    yymm = pid // 1000
    yy, mm = divmod(yymm, 100)
    return date(1900 + yy if yy >= 91 else 2000 + yy, mm, 1)


def load(cache=CACHE):
    refs, citers = defaultdict(set), defaultdict(set)
    with gzip.open(f"{cache}/cit-HepTh.txt.gz", "rt") as f:
        for line in f:
            if line.startswith("#"):
                continue
            a, b = map(int, line.split())
            if a != b:
                refs[a].add(b)
                citers[b].add(a)
    dates = {p: id_date(p) for p in set(refs) | set(citers)}
    k = {}
    with tarfile.open(f"{cache}/cit-HepTh-abstracts.tar.gz") as tar:
        for m in tar:
            if not m.name.endswith(".abs"):
                continue
            raw = tar.extractfile(m).read().decode("latin-1")
            head = raw.split("\\\\")[1] if raw.count("\\\\") >= 2 else raw
            hit = re.search(r"^Authors?:(.*(?:\n[ \t].*)*)", head, re.M)
            if hit:
                k[int(m.name.rsplit("/", 1)[1][:-4])] = team_size(hit.group(1).replace("\n", " "))
    return dates, dict(refs), dict(citers), k


def disruption(p, end_year, dates, refs, citers):
    """D = (n_i - n_j) / (n_i + n_j + n_k), counting citing papers dated on or before 31 Dec of end_year."""
    end = date(end_year, 12, 31)
    start = dates[p]
    rp = refs.get(p, set())

    def inside(q):
        d = dates.get(q)
        return d is not None and start <= d <= end

    cp = {q for q in citers.get(p, ()) if inside(q)}
    n_j = sum(1 for q in cp if refs.get(q, set()) & rp)
    n_i = len(cp) - n_j
    others = set()
    for r in rp:
        others.update(q for q in citers.get(r, ()) if q != p and q not in cp and inside(q))
    n_k = len(others)
    total = n_i + n_j + n_k
    return {"n_i": n_i, "n_j": n_j, "n_k": n_k, "c": len(cp), "D": (n_i - n_j) / total if total else np.nan}


def cohort_table(year, end_year, data, ids=None):
    dates, refs, citers, k = data
    rows = []
    for p, d in dates.items():
        if d.year != year or p not in k or (ids is not None and p not in ids):
            continue
        row = disruption(p, end_year, dates, refs, citers)
        row.update(pid=p, year=year, k=k[p], r=len(refs.get(p, ())), window=end_year - year)
        rows.append(row)
    return pd.DataFrame(rows)


def apply_filter(df, flt=FILTER):
    m = df["D"].notna()
    for col, (lo, hi) in flt.items():
        m &= df[col].between(lo, hi)
    return df[m]


def fit_eq1(df):
    """OLS of D on ln k, ln r, ln c with year dummies when more than one year is present. Returns b_k and its SE."""
    df = df.reset_index(drop=True)
    X = pd.DataFrame({"lnk": np.log(df["k"]), "lnr": np.log(df["r"]), "lnc": np.log(df["c"])}, index=df.index)
    if df["year"].nunique() > 1:
        X = X.join(pd.get_dummies(df["year"], prefix="y", drop_first=True, dtype=float))
    res = sm.OLS(df["D"].astype(float), sm.add_constant(X)).fit()
    return {"b_k": float(res.params["lnk"]), "se": float(res.bse["lnk"]), "n": int(res.nobs)}


def split_ids(pids, part):
    """Fixed split: even paper ids form the development slice, odd ids the evaluation cohort."""
    want = 0 if part == "dev" else 1
    return {p for p in pids if p % 2 == want}
