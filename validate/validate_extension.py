"""Independent check of results/extension.json, built from PROTOCOL.md and the raw SNAP files.

Does not import src/ or scripts/. Recomputes the evaluation cohort, D and its parts, both Eq. 1 slopes
(OLS by numpy least squares), the primary delta, the mechanism means, the bootstrap and permutation
summaries, and the verdict by the protocol's decision rule. A dry run that kept the 39 self-loop
edges matched the cohort (807) and the mechanism counts but not the slopes; self-loops are dropped
because a paper is not a later citer of itself. Then plants corruptions in a copy of the
record and confirms each one is rejected.

Usage: python validate/validate_extension.py [output.json]
"""
import copy
import gzip
import hashlib
import json
import os
import re
import sys
import tarfile

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(PKG, "..", "..", "cache", "datasets", "snap-cit-hepth")
RECORD = os.path.join(PKG, "results", "extension.json")
YEARS, SHORT, LONG = (1993, 1994, 1995), 1, 7
K_RANGE, R_RANGE, C_RANGE = (1, 10), (5, 50), (1, 1000)
B, PERM, SEED, MARGIN = 2000, 200, 20261205, 0.0135
EXACT, CI_TOL = 1e-9, 2e-3
# Row order differs from the producer's, so resampling draws differ: 3 sd of a difference of two
# 200-draw shares at p = 0.3. Set after a dry run gave 0.28 against 0.335 (see "notes" in the record).
SHARE_TOL = 3 * (2 * 0.3 * 0.7 / PERM) ** 0.5


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def month_of(pid):
    # SNAP drops leading zeros of the arXiv id YYMMNNN, so 1001 is hep-th/0001001 (January 2000)
    s = f"{pid:07d}"
    yy, mm = int(s[:2]), int(s[2:4])
    return (1900 + yy if yy >= 90 else 2000 + yy), mm


def count_authors(line):
    line = re.sub(r"\([^)]*\)", " ", line)
    pieces = re.split(r",|&|;|\band\b", line)
    return sum(bool(re.search(r"[A-Za-z]{2,}", p)) for p in pieces)


def load_raw():
    refs, citers = {}, {}
    with gzip.open(os.path.join(RAW, "cit-HepTh.txt.gz"), "rt") as f:
        for line in f:
            if line.startswith("#"):
                continue
            src, dst = (int(x) for x in line.split())
            if src == dst:
                # 39 self-loop edges; D counts later papers, and a paper is not a later citer of itself
                continue
            refs.setdefault(src, set()).add(dst)
            citers.setdefault(dst, set()).add(src)
    nodes = set(refs) | set(citers)
    k = {}
    with tarfile.open(os.path.join(RAW, "cit-HepTh-abstracts.tar.gz")) as t:
        for member in t:
            if not member.isfile() or not member.name.endswith(".abs"):
                continue
            text = t.extractfile(member).read().decode("latin1")
            header = text.split("\\\\")[1] if text.count("\\\\") >= 2 else text
            hit = re.search(r"^Authors?:(.*(?:\n[ \t].*)*)", header, re.M)
            if hit:
                k[int(os.path.basename(member.name)[:-4])] = count_authors(hit.group(1).replace("\n", " "))
    return nodes, refs, citers, k


def parts(p, end_year, refs, citers):
    start = month_of(p)

    def in_window(q):
        return start <= month_of(q) and month_of(q)[0] <= end_year

    own_refs = refs.get(p, set())
    cite_focal = {q for q in citers.get(p, set()) if in_window(q)}
    cite_refs = {q for r in own_refs for q in citers.get(r, set()) if q != p and in_window(q)}
    n_j = len(cite_focal & cite_refs)
    n_i = len(cite_focal) - n_j
    n_k = len(cite_refs - cite_focal)
    total = n_i + n_j + n_k
    return {"n_i": n_i, "n_j": n_j, "n_k": n_k, "c": len(cite_focal), "r": len(own_refs),
            "D": (n_i - n_j) / total if total else np.nan}


def build_cohort(nodes, refs, citers, k):
    rows = []
    for p in sorted(nodes):
        y = month_of(p)[0]
        if p % 2 == 0 or y not in YEARS or p not in k:
            continue
        a, b = parts(p, y + SHORT, refs, citers), parts(p, y + LONG, refs, citers)
        if not (K_RANGE[0] <= k[p] <= K_RANGE[1] and R_RANGE[0] <= b["r"] <= R_RANGE[1]
                and C_RANGE[0] <= b["c"] <= C_RANGE[1] and not np.isnan(b["D"])):
            continue
        if np.isnan(a["D"]) or a["c"] < 1:
            continue
        rows.append((p, y, k[p], a, b))
    rows.sort(key=lambda row: (row[1], row[0]))
    return rows


def design(year, k, r, c):
    cols = [np.ones(len(k)), np.log(k), np.log(r), np.log(c)]
    cols += [(year == y).astype(float) for y in YEARS[1:]]
    return np.column_stack(cols)


def slope(X, D):
    with np.errstate(all="ignore"):  # Accelerate BLAS raises spurious matmul warnings on finite input
        beta, *_ = np.linalg.lstsq(X, D, rcond=None)
        resid = D - X @ beta
    dof = len(D) - X.shape[1]
    cov = (resid @ resid / dof) * np.linalg.pinv(X.T @ X)
    return float(beta[1]), float(np.sqrt(cov[1, 1]))


def recompute(rows):
    pid = np.array([r[0] for r in rows])
    year = np.array([r[1] for r in rows])
    k = np.array([r[2] for r in rows], dtype=float)
    a = {f: np.array([r[3][f] for r in rows], dtype=float) for f in ("n_i", "n_j", "n_k", "c", "r", "D")}
    b = {f: np.array([r[4][f] for r in rows], dtype=float) for f in ("n_i", "n_j", "n_k", "c", "r", "D")}

    def delta_for(idx, kk):
        s = slope(design(year[idx], kk[idx], a["r"][idx], a["c"][idx]), a["D"][idx])[0]
        lg = slope(design(year[idx], kk[idx], b["r"][idx], b["c"][idx]), b["D"][idx])[0]
        return lg - s

    allidx = np.arange(len(rows))
    short_fit = slope(design(year, k, a["r"], a["c"]), a["D"])
    long_fit = slope(design(year, k, b["r"], b["c"]), b["D"])
    point = long_fit[0] - short_fit[0]
    rng = np.random.default_rng(SEED)
    boots = [delta_for(rng.integers(0, len(rows), len(rows)), k) for _ in range(B)]
    perms = []
    for _ in range(PERM):
        kk = k.copy()
        for y in YEARS:
            sel = year == y
            kk[sel] = rng.permutation(kk[sel])
        perms.append(delta_for(allidx, kk))
    with np.errstate(invalid="ignore", divide="ignore"):
        share_a = a["n_i"] / (a["n_i"] + a["n_j"])
        share_b = b["n_i"] / (b["n_i"] + b["n_j"])
    gain = share_b - share_a
    g1, g3 = gain[(k == 1) & ~np.isnan(gain)], gain[(k >= 3) & ~np.isnan(gain)]
    return {
        "ids": pid.tolist(),
        "n_papers": len(rows),
        "short_fit": {"b_k": short_fit[0], "se": short_fit[1]},
        "long_fit": {"b_k": long_fit[0], "se": long_fit[1]},
        "delta_b_k": point,
        "ci95": [float(np.percentile(boots, 2.5)), float(np.percentile(boots, 97.5))],
        "ci90": [float(np.percentile(boots, 5)), float(np.percentile(boots, 95))],
        "mechanism": {"ni_share_gain_k1": float(g1.mean()), "n_k1": int(len(g1)),
                      "ni_share_gain_k3plus": float(g3.mean()), "n_k3plus": int(len(g3)),
                      "difference": float(g1.mean() - g3.mean())},
        "control": {"mean": float(np.mean(perms)), "sd": float(np.std(perms, ddof=1)),
                    "share_at_or_below_observed": float(np.mean(np.array(perms) <= point))},
    }


def rule(ci95, ci90):
    if ci95[1] < 0:
        return "supported: slope falls as the same papers age"
    if ci95[0] > 0:
        return "contradicted: slope rises as the same papers age"
    if -MARGIN < ci90[0] and ci90[1] < MARGIN:
        return "tie within the equivalence margin"
    return "inconclusive"


def close(x, y, tol):
    return abs(float(x) - float(y)) <= tol


def checks(rec, rc):
    p, m, cm, cc = rec["primary"], rec["mechanism"], rc["mechanism"], rc["control"]
    ctl = rec["control_permuted_k"]
    out = [
        ("split: every cohort id is odd", all(i % 2 == 1 for i in rc["ids"]), "evaluation slice only"),
        ("split: cohort years are 1993 to 1995", all(month_of(i)[0] in YEARS for i in rc["ids"]), ""),
        ("count: n_papers", rec["n_papers"] == rc["n_papers"], f"{rec['n_papers']} vs {rc['n_papers']}"),
        ("count: short_fit.n and long_fit.n equal n_papers",
         rec["short_fit"]["n"] == rec["long_fit"]["n"] == rc["n_papers"], ""),
        ("count: mechanism n_k1", m["n_k1"] == cm["n_k1"], f"{m['n_k1']} vs {cm['n_k1']}"),
        ("count: mechanism n_k3plus", m["n_k3plus"] == cm["n_k3plus"], f"{m['n_k3plus']} vs {cm['n_k3plus']}"),
        ("count: bootstrap and permutations", rec["bootstrap"] == B and ctl["permutations"] == PERM, ""),
        ("seed matches protocol", rec["seed"] == SEED, ""),
    ]
    for w in ("short_fit", "long_fit"):
        for f in ("b_k", "se"):
            out.append((f"recompute: {w}.{f}", close(rec[w][f], rc[w][f], EXACT), f"{rec[w][f]} vs {rc[w][f]}"))
    out += [
        ("recompute: primary delta_b_k", close(p["delta_b_k"], rc["delta_b_k"], EXACT),
         f"{p['delta_b_k']} vs {rc['delta_b_k']}"),
        ("identity: delta = long b_k minus short b_k",
         close(p["delta_b_k"], rec["long_fit"]["b_k"] - rec["short_fit"]["b_k"], 1e-12), ""),
        ("identity: ci90 nested in ci95 and both ordered",
         p["ci95"][0] <= p["ci90"][0] <= p["ci90"][1] <= p["ci95"][1], ""),
        ("identity: point inside ci95", p["ci95"][0] <= p["delta_b_k"] <= p["ci95"][1], ""),
        ("recompute: ci95 ends", all(close(x, y, CI_TOL) for x, y in zip(p["ci95"], rc["ci95"])),
         f"{p['ci95']} vs {rc['ci95']}"),
        ("recompute: ci90 ends", all(close(x, y, CI_TOL) for x, y in zip(p["ci90"], rc["ci90"])),
         f"{p['ci90']} vs {rc['ci90']}"),
        ("decision rule on reported intervals", p["verdict"] == rule(p["ci95"], p["ci90"]), p["verdict"]),
        ("decision rule on recomputed intervals", p["verdict"] == rule(rc["ci95"], rc["ci90"]), ""),
        ("mde equals protocol margin", p["mde"] == MARGIN, ""),
    ]
    for f in ("ni_share_gain_k1", "ni_share_gain_k3plus", "difference"):
        out.append((f"recompute: mechanism {f}", close(m[f], cm[f], EXACT), f"{m[f]} vs {cm[f]}"))
    out += [
        ("identity: mechanism difference", close(m["difference"], m["ni_share_gain_k1"] - m["ni_share_gain_k3plus"], 1e-12), ""),
        ("recompute: control mean", close(ctl["mean"], cc["mean"], CI_TOL), f"{ctl['mean']} vs {cc['mean']}"),
        ("recompute: control sd", close(ctl["sd"], cc["sd"], CI_TOL), f"{ctl['sd']} vs {cc['sd']}"),
        ("recompute: control share at or below observed",
         close(ctl["share_at_or_below_observed"], cc["share_at_or_below_observed"], SHARE_TOL),
         f"{ctl['share_at_or_below_observed']} vs {cc['share_at_or_below_observed']}"),
    ]
    return [{"name": n, "ok": bool(ok), "detail": d} for n, ok, d in out]


def corruptions(rec, rc):
    def swap_windows(r):
        r["short_fit"], r["long_fit"] = r["long_fit"], r["short_fit"]

    def reorder_ci(r):
        r["primary"]["ci95"] = r["primary"]["ci95"][::-1]

    def score_change(r):
        r["primary"]["delta_b_k"] += 0.001

    def slope_change(r):
        r["long_fit"]["b_k"] += 1e-6

    def membership_count(r):
        r["n_papers"] += 1

    def membership_group(r):
        r["mechanism"]["n_k1"] -= 1

    def label_flip(r):
        r["primary"]["verdict"] = "supported: slope falls as the same papers age"

    tests = [("reorder: swap the 1 and 7 year fits", swap_windows, None),
             ("reorder: reverse the ci95 ends", reorder_ci, None),
             ("score change: delta_b_k plus 0.001", score_change, None),
             ("score change: long b_k plus 1e-6", slope_change, None),
             ("membership change: n_papers plus 1", membership_count, None),
             ("membership change: one k = 1 paper moved out", membership_group, None),
             ("label flip: verdict set to supported", label_flip, None)]
    results = []
    for name, mutate, _ in tests:
        bad = copy.deepcopy(rec)
        mutate(bad)
        results.append({"name": name, "rejected": not all(c["ok"] for c in checks(bad, rc))})
    dropped = copy.deepcopy(rc)
    dropped["ids"] = dropped["ids"] + [dropped["ids"][0] + 1]
    results.append({"name": "membership change: an even id added to the cohort",
                    "rejected": not all(c["ok"] for c in checks(rec, dropped))})
    return results


def main(out_path):
    inputs = {os.path.relpath(p, PKG): sha256(p) for p in
              [RECORD] + [os.path.join(RAW, f) for f in ("cit-HepTh.txt.gz", "cit-HepTh-abstracts.tar.gz")]}
    with open(RECORD) as f:
        rec = json.load(f)
    rc = recompute(build_cohort(*load_raw()))
    result = checks(rec, rc)
    corr = corruptions(rec, rc)
    ids_hash = hashlib.sha256(",".join(map(str, rc["ids"])).encode()).hexdigest()
    record = {
        "validator": "validate/validate_extension.py",
        "label": "separately implemented local validation",
        "inputs": inputs,
        "passed": all(c["ok"] for c in result) and all(t["rejected"] for t in corr),
        "checks": result,
        "corruption_tests": corr,
        "recomputed": {"primary_endpoint": rc["delta_b_k"], "n_papers": rc["n_papers"],
                       "cohort_ids_sha256": ids_hash, "short_fit": rc["short_fit"], "long_fit": rc["long_fit"],
                       "ci95": rc["ci95"], "ci90": rc["ci90"], "mechanism": rc["mechanism"], "control": rc["control"],
                       "verdict_by_rule": rule(rc["ci95"], rc["ci90"])},
        "tolerances": {"point_estimates": EXACT, "interval_ends_and_control": CI_TOL,
                       "control_share": SHARE_TOL},
        "notes": ["dry runs before this record: one kept the 39 self-loop edges (slopes off by up to 1e-4,"
                  " cohort and mechanism exact); one used a 0.05 share tolerance, which the permutation share missed"
                  " (0.28 against 0.335)"],
    }
    if os.path.exists(out_path):
        raise SystemExit(f"{out_path} exists; a validation record is never overwritten")
    with open(out_path, "w") as f:
        json.dump(record, f, indent=1)
    print(json.dumps({"passed": record["passed"], "failed": [c for c in result if not c["ok"]],
                      "corruption_tests": corr, "primary": rc["delta_b_k"], "n": rc["n_papers"]}, indent=1))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(PKG, "results", "extension-validation.json"))
