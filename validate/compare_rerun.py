"""Compare the clean rerun in rerun/clean-1/results with results/ by the PROTOCOL.md rerun tolerance.

Writes results/rerun.json once; never overwrites it.
"""
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NEW = os.path.join(PKG, "rerun", "clean-1", "results")
EXACT, CI = 1e-12, 1e-9
EXCLUDED = ["timings", "results/extension-progress.jsonl event times"]


def leaves(obj, prefix=""):
    if isinstance(obj, dict):
        for key, val in obj.items():
            yield from leaves(val, f"{prefix}.{key}" if prefix else key)
    elif isinstance(obj, list):
        for i, val in enumerate(obj):
            yield from leaves(val, f"{prefix}[{i}]")
    else:
        yield prefix, obj


def tolerance(path):
    return CI if path.startswith(("primary.ci95", "primary.ci90")) else EXACT


def compare(name):
    with open(os.path.join(PKG, "results", name)) as f:
        old = dict(leaves(json.load(f)))
    with open(os.path.join(NEW, name)) as f:
        new = dict(leaves(json.load(f)))
    diffs = []
    for path in sorted(set(old) | set(new)):
        a, b = old.get(path), new.get(path)
        if isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool):
            if abs(a - b) > tolerance(path):
                diffs.append({"field": f"{name}:{path}", "original": a, "rerun": b})
        elif a != b:
            diffs.append({"field": f"{name}:{path}", "original": a, "rerun": b})
    return sorted(f"{name}:{p}" for p in old), diffs


def main(out=os.path.join(PKG, "results", "rerun.json")):
    if os.path.exists(out):
        raise SystemExit(f"{out} exists; the first rerun record is never edited")
    compared, differences = [], []
    for name in ("extension.json", "baseline-dev.json"):
        fields, diffs = compare(name)
        compared += fields
        differences += diffs
    with open(os.path.join(NEW, "pytest-2.txt")) as f:
        tests_line = f.read().strip().splitlines()[-1]
    record = {
        "label": "clean rerun",
        "environment": ("the existing locked environment (environment/.venv from uv.lock, no rebuild), run under"
                        " env -i with PYTHONDONTWRITEBYTECODE=1, python -B -s, pytest -p no:cacheprovider,"
                        " from copies of the sealed files in rerun/clean-1"),
        "commands": sys.argv[1:] or [],
        "compared": compared,
        "excluded_fields": EXCLUDED,
        "tolerances": {"default": EXACT, "primary.ci95 and primary.ci90 ends": CI},
        "tests": tests_line,
        "notes": ["the first pytest call (rerun/clean-1/results/pytest.txt) left PYTHONPATH unset and failed at"
                  " collection with ModuleNotFoundError for prt; pytest-2.txt is the same call with the toolkit on"
                  " PYTHONPATH"],
        "matched": not differences,
        "differences": differences,
    }
    with open(out, "w") as f:
        json.dump(record, f, indent=1)
    print(json.dumps({"matched": record["matched"], "n_fields": len(compared), "differences": differences[:10]}, indent=1))


if __name__ == "__main__":
    main()
