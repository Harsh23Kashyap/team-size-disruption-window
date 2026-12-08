# Data and licenses

| Item | Source | License | In this repository |
|---|---|---|---|
| Our code (src, scripts, tests, validate, website source, build tools) | this project | MIT, see LICENSE | yes |
| Paper: Lin, Li and Wu, arXiv 2502.00219v2 | https://arxiv.org/abs/2502.00219v2 | arXiv default license (not CC) | no; cited only. No text or figure is copied |
| SNAP cit-HepTh edges, dates and abstracts | https://snap.stanford.edu/data/cit-HepTh.html | no explicit license stated on the SNAP page | no; download them yourself and check the sha256 values in SOURCES.md |
| Derived results (results/*.json) | computed here from the SNAP files | released with our code under MIT; they hold counts, slopes and intervals, not the raw records | yes |
| Python packages numpy, pandas, statsmodels, pytest | PyPI, pinned in environment/uv.lock | BSD-3-Clause (numpy, pandas, statsmodels), MIT (pytest) | no; installed by uv |
| Vite and TypeScript | npm, pinned in website/package-lock.json | MIT (Vite), Apache-2.0 (TypeScript) | no; installed by npm ci |

The website shows only numbers computed here; it shows no abstract text, author names or titles from the SNAP files.
