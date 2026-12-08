# Feasibility

## Tools

| Tool | Version | Source |
|---|---|---|
| uv | 0.11.31 | Homebrew |
| CPython (environment) | 3.12.13 | fetched by uv |
| numpy | 2.2.6 | PyPI wheel |
| pandas | 2.3.3 | PyPI wheel |
| statsmodels | 0.14.5 | PyPI wheel |
| scipy | 1.18.1 | PyPI wheel (statsmodels dependency) |
| pytest | 8.4.2 | PyPI wheel |

Lockfile: `environment/uv.lock` (sha256 cc33df77f97129a22ae377796242730aaabaf4a5281cfc57647a27e61ec06c0c), resolved from `environment/pyproject.toml`.

## Install commands used

```
cd environment
uv lock
UV_PROJECT_ENVIRONMENT=.venv uv sync --frozen
```

## Pinned inputs

The three SNAP cit-HepTh files in the shared cache, with sha256 values listed in SOURCES.md. No other inputs. Paper dates come from the arXiv ids, not from the SNAP dates file.

## Preflight

- `environment/.venv/bin/python -m pytest -q tests`: 7 passed in 3.6 s.
- Development baseline: 7.3 s wall time (receipt `results/receipts/baseline-dev.json.gz`).
- Power check, 500 paired bootstrap resamples: 13.5 s. A first attempt failed with an index alignment error in `fit_eq1`; its receipt is kept as `results/receipts/power-check-dev-attempt1-failed.json.gz`.
- Expected extension cost: 2,000 bootstrap resamples and 200 permutations, an estimated 1 to 2 minutes on CPU, scaled from the power check (not yet run).
- Disk: under 10 MB inside the package, excluding `environment/.venv`.
