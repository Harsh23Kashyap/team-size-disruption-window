# Team size and the Disruption Index under a longer citation window

[Study website](https://harsh23kashyap.github.io/team-size-disruption-window/)

An independent, reduced-scale study of Lin, Li and Wu, "Team Size and Its Negative Impact on the Disruption Index" (arXiv 2502.00219v2), on the SNAP cit-HepTh citation network.

## Question
On one fixed set of papers, does the slope of D on ln team size fall when the same papers get a longer citation window, as the paper's cross-cohort Fig. 1 suggests?

## Finding
- 807 papers (odd SNAP ids, 1993 to 1995). Slope of D on ln k: -0.0027 (SE 0.0078) at 1 year, -0.0053 (SE 0.0060) at 7 years.
- Change: -0.0026, paired bootstrap 95% interval -0.0126 to 0.0068. The pre-set target (95% interval below 0) was missed; by the coded rule the verdict is a tie.
- Control (team size permuted within year, 200 times): mean change 0.0002, SD 0.0056; 56 of 200 at or below the observed change.
- Limit: the minimum detectable effect is 0.0135, larger than the paper's 0.0040, so the result neither confirms nor contradicts the paper.

Details are in FINDINGS.md, CLAIMS.md and claims.json.

## What was reproduced, extended and built
- Reproduced (reduced scale): the paper's cross-cohort design on the development slice (even ids), windows 1, 3, 5 and 9 years. Result: "consistent but unresolved" (BASELINE_FIDELITY.md).
- Extended and measured: a paired within-cohort test with a permutation control and an n_i share mechanism check, sealed before it ran (PROTOCOL.md, results/freeze.json).
- Application: the site in website/ lets a reader pick one of six measured settings, compare it with a second, and save the comparison as JSON with its checksum and claim ids; website/tools/check_export.py checks a saved file.

## Run it
Data: download the three SNAP files in SOURCES.md to `../../cache/datasets/snap-cit-hepth/` (or set `HEPTH_CACHE`) and check each sha256.

```
cd environment && UV_PROJECT_ENVIRONMENT=.venv uv sync --frozen && cd ..
environment/.venv/bin/python -m pytest -q tests
PYTHONPATH=../../toolkit python3 -B -m prt check-seal .
environment/.venv/bin/python validate/validate_extension.py "$(mktemp -d)/validation.json"
cd website && npm ci && npm run build && npm run check && npm run preview
```

The runners refuse to overwrite results/; the clean rerun used copies in rerun/clean-1 (see results/rerun.json).

## Evidence labels
Primary result: actual local execution, checked by separately implemented local validation (28 of 28 checks, 8 of 8 planted corruptions rejected) and a clean rerun (60 of 60 fields matched). Site: locally QA checked. Deployment: awaiting deployment.

## Limits
One subfield and a closed network; windows capped at 7 years in the paired design (the paper's sign change is at 10); dates from arXiv ids; team size parsed from abstract author lines; bootstrap without author clustering; c filter 1 to 1,000. Eq. 2 is unrun.

## Licenses and credits
Our code: MIT (LICENSE). Data and paper terms: DATA_AND_LICENSES.md. Tools and design credits: THIRD_PARTY_NOTICES.md.

Built by Harsh Kashyap.
An independent study of "Team Size and Its Negative Impact on the Disruption Index"; not affiliated with or endorsed by its authors.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
