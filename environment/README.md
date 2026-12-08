# Environment

Python 3.12 with numpy, pandas, statsmodels and pytest, pinned in `uv.lock`.

On a fresh machine with uv installed:

```
cd environment
UV_PROJECT_ENVIRONMENT=.venv uv sync --frozen
cd ..
environment/.venv/bin/python -m pytest -q tests
```

Data: download the three SNAP cit-HepTh files listed in SOURCES.md into `cache/datasets/snap-cit-hepth/` next to the toolkit (the default `CACHE` in `src/disruption.py`, or set `HEPTH_CACHE` to another folder) and check each sha256 against SOURCES.md before running anything.
