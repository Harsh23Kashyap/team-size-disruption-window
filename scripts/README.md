# scripts

- `run_baseline.py`: cross-cohort baseline on the development slice (even ids); writes results/baseline-dev.json.
- `power_check.py`: minimum detectable effect for the paired design on the development slice; writes results/power-check-dev.json.
- `run_extension.py`: the sealed paired test on the evaluation cohort (odd ids); checks the seal and refuses to overwrite results/extension.json.
- `receipt.py`: wraps a command and writes a gzip receipt to results/receipts/.
