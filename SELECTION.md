# Paper selection

Checked 2026-12-05. Speed-first shortlist of 2 candidates; the first one that passed the feasibility gate was taken, so the second was not assessed in depth.

## Candidate 1: Team Size and Its Negative Impact on the Disruption Index

- Venue and year: arXiv preprint 2502.00219, version 2 (first posted 2025-01-31)
- Authors: Yiling Lin (Pittsburgh SCI), Linzhuo Li (Zhejiang University, Sociology), Lingfei Wu (Pittsburgh SCI, last and co-corresponding author)
- Authorship check: the PDF prints "School of Computing and Information, The University of Pittsburgh" for Wu, and its contact address matches the one on the official faculty page. This is the Pittsburgh Lingfei Wu, not the ML researcher of the same name.
- Open access: https://arxiv.org/abs/2502.00219v2 (6 pages)
- Code: none released; the paper says the regressions ran in STATA 13.0 (xtreg). A reproduction here would reimplement the Disruption Index and the OLS model in Python with pandas, numpy and statsmodels (pip, free).
- Paper data: Microsoft Academic Graph archive (now in OpenAlex), 1.9 million papers in six cohorts. Too large for this laptop's budget.
- Data for the reduced-scale run: the arXiv HEP-TH citation network and abstracts from the 2003 KDD Cup, hosted by SNAP (https://snap.stanford.edu/data/cit-HepTh.html): 27,770 papers, 352,807 citation edges, 1992 to 2003, with an Author line per abstract that gives team size. SNAP states no explicit license; the files stay in the shared cache and are not redistributed. Downloaded and checked, sha256 in SOURCES.md.
- Feasibility gate:
  - authorship: pass
  - access: pass (arXiv PDF)
  - artifact: pass by reimplementation (no upstream code to license-check)
  - data: pass (public, 13.4 MB total)
  - compute fit: pass, estimated under 2 minutes per run on a CPU for the Disruption Index over 27,770 papers at four window lengths plus the OLS fits; the clean rerun doubles that
  - scale: partial. The HEP-TH network is closed (citations outside the set are missing) and spans only about 11 years, so windows of 1, 3, 5 and up to 9 or 10 years can be tested, not 20 or 25. The paper's sign change sits at the 10-year window, so the test is whether the slope falls toward zero or below as the window grows inside that range.
- Substance scores: scientific value 22/30, centrality 23/25 (his core team-size and disruption claim), headroom 14/20, scale invariance 8/15, application and fit 8/10. Total 75/100.

## Candidate 2: Can Recombination Displace Dominant Scientific Ideas

- Authors (arXiv listing): Linzhuo Li, Yiling Lin, Lingfei Wu (last author). Affiliations not checked in the PDF.
- Code, data and licenses: not checked. The study uses 41 million articles from 1965 to 2024 and an atypicality measure built from journal-pair z-scores against randomized citation networks, which is heavier than candidate 1.
- Feasibility gate and substance scores: not assessed, because candidate 1 passed first.

## Chosen paper

Chosen paper: Team Size and Its Negative Impact on the Disruption Index (arXiv 2502.00219v2). It is the winner because it passed the gate first, the core claim (the team-size slope on the Disruption Index moves from positive to negative as the citation window lengthens, Fig. 1) can be recomputed with pandas on a public citation network in minutes, and it is central to his Disruption Index work.
