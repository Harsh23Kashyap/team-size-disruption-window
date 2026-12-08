"""Check a saved setting comparison against the shipped data: checksum, claim ids and every value. Exit 1 on any mismatch."""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CANDIDATES = [os.path.join(HERE, "..", "dist", "data.json"), os.path.join(HERE, "..", "public", "data.json")]


def main(path):
    data_path = next(p for p in CANDIDATES if os.path.exists(p))
    data = json.load(open(data_path))
    body = json.dumps({k: v for k, v in data.items() if k != "data_sha256"}, sort_keys=True)
    problems = []
    if hashlib.sha256(body.encode()).hexdigest() != data["data_sha256"]:
        problems.append("shipped data does not match its own checksum")
    exp = json.load(open(path))
    if exp.get("schema") != 1 or exp.get("kind") != "setting comparison":
        problems.append("not a setting comparison export")
    if exp.get("data_sha256") != data["data_sha256"]:
        problems.append("export was made from different data")
    if exp.get("package_version") != data["package_version"]:
        problems.append("package version differs")
    cases = {c["id"]: c for c in data["cases"]}
    claim_ids = {c["id"] for c in data["claims"]}
    wanted = set()
    for role in ("selected", "compared_with"):
        c = exp.get(role) or {}
        ref = cases.get(c.get("id"))
        if ref is None:
            problems.append(f"{role}: unknown setting {c.get('id')!r}")
            continue
        if c != ref:
            problems.append(f"{role}: values differ from the shipped setting {ref['id']}")
        wanted.update(ref["claim_ids"])
    got = set(exp.get("claim_ids", []))
    if not got <= claim_ids or got != wanted:
        problems.append(f"claim ids {sorted(got)} do not match the settings ({sorted(wanted)})")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS", os.path.basename(path))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
