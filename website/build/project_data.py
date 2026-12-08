"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def load(rel):
    with open(os.path.join(PKG, rel)) as f:
        return json.load(f)


def f4(x):
    return f"{x:.4f}"


def f3(x):
    return f"{x:.3f}"


def cases_from(ext, base):
    """Each case is one measured setting. Values are formatted exactly as claims.json shows them."""
    p, s, l, m, c, b = ext["primary"], ext["short_fit"], ext["long_fit"], ext["mechanism"], ext["control_permuted_k"], base["fits"]
    d = base["diff_1_minus_9"]
    n = f"{ext['n_papers']:,}"
    return [
        {"id": "paired-1y", "setting": "Paired cohort, 1993 to 1995, 1-year citation window", "claim_ids": ["C1"],
         "facts": [["Papers", n], ["Slope of D on ln team size", f4(s["b_k"])]]},
        {"id": "paired-7y", "setting": "Paired cohort, 1993 to 1995, 7-year citation window", "claim_ids": ["C1"],
         "facts": [["Papers", n], ["Slope of D on ln team size", f4(l["b_k"])]]},
        {"id": "paired-change", "setting": "Paired cohort, change from 1 to 7 years", "claim_ids": ["C2", "C3", "C4"],
         "facts": [["Change in slope", f4(p["delta_b_k"])], ["95% interval, low", f4(p["ci95"][0])], ["95% interval, high", f4(p["ci95"][1])],
                   ["Bootstrap resamples", f"{ext['bootstrap']:,}"], ["Minimum detectable effect", f4(p["mde"])]]},
        {"id": "permuted-control", "setting": "Paired cohort, team size permuted within year", "claim_ids": ["C5"],
         "facts": [["Permutations", str(c["permutations"])], ["Mean change", f4(c["mean"])], ["SD of change", f4(c["sd"])],
                   ["At or below the observed change", str(round(c["share_at_or_below_observed"] * c["permutations"]))]]},
        {"id": "mechanism", "setting": "Paired cohort, n_i share gain from 1 to 7 years by team size", "claim_ids": ["C6"],
         "facts": [["Single-author papers", str(m["n_k1"])], ["Gain, single author", f3(m["ni_share_gain_k1"])],
                   ["Papers with 3 or more authors", str(m["n_k3plus"])], ["Gain, 3 or more authors", f3(m["ni_share_gain_k3plus"])],
                   ["Difference", f3(m["difference"])]]},
        {"id": "cross-cohort", "setting": "Cross-cohort design, development slice, 1 and 9 year windows", "claim_ids": ["C7"],
         "facts": [["Papers, 1-year cohort", f"{b['1']['n']:,}"], ["Slope, 1-year cohort", f4(b["1"]["b_k"])],
                   ["Papers, 9-year cohort", f"{b['9']['n']:,}"], ["Slope, 9-year cohort", f4(b["9"]["b_k"])],
                   ["1 minus 9 year difference", f4(d["value"])], ["95% interval, low", f4(d["ci95"][0])], ["95% interval, high", f4(d["ci95"][1])]]},
    ]


def ruler_from(ext):
    """The one chart: change in slope, 7 years minus 1 year, in the paired design."""
    p, c = ext["primary"], ext["control_permuted_k"]
    return {"margin": f4(p["mde"]), "observed": f4(p["delta_b_k"]), "observed_low": f4(p["ci95"][0]), "observed_high": f4(p["ci95"][1]),
            "control_mean": f4(c["mean"]), "control_sd": f4(c["sd"]), "paper_change": "-0.0040"}


def build():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = load(os.path.join("results", name))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            path = os.path.join(PKG, rel)
            if rel.startswith("..") and not os.path.exists(path):
                print(f"skip hash of {rel}: shared download not present outside the package")
                continue
            assert sha256(path) == digest, f"{rel} changed after {name}"
    rerun = load("results/rerun.json")
    assert rerun["matched"] is True and not rerun["differences"], "clean rerun did not match"
    ext, base = load("results/extension.json"), load("results/baseline-dev.json")
    claims = load("claims.json")["claims"]
    shown = {v for c in claims for v in c["display_values"]}
    data = {"schema": 1, "package_version": "1.0.0", "claims": [{k: c[k] for k in ("id", "text", "display_values", "label")} for c in claims],
            "cases": cases_from(ext, base), "ruler": ruler_from(ext)}
    for case in data["cases"]:
        for label, value in case["facts"]:
            assert value in shown, f"{case['id']} {label} {value} is not a claims.json display value"
    for key, value in data["ruler"].items():
        assert value in shown, f"ruler {key} {value} is not a claims.json display value"
    return data


def main():
    data = build()
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
