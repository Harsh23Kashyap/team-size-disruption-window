"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from project_data import build  # noqa: E402

DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    shipped = json.load(open(DIST))
    expected = build()
    problems = []
    for key in ("schema", "package_version", "claims", "cases", "ruler"):
        if shipped.get(key) != expected[key]:
            problems.append(f"{key} differs from what claims.json and results/ give")
    body = json.dumps({k: v for k, v in shipped.items() if k != "data_sha256"}, sort_keys=True)
    if hashlib.sha256(body.encode()).hexdigest() != shipped.get("data_sha256"):
        problems.append("data_sha256 does not match the shipped body")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
