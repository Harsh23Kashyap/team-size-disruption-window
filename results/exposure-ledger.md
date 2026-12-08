# Exposure ledger

Every look at outcome-bearing numbers before the seal, newest last.

| Date | Slice | What was seen | Why | Design change caused |
|---|---|---|---|---|
| 2026-12-05 | development (even ids), cohorts 2001, 1999, 1997, 1993, 1994 | b_k with the SNAP dates file: 2001 -0.0152 (n 825), 1999 0.0098 (n 150), 1997 -0.0012 (n 78); 1993 and 1994 too few rows | checking cohort sizes after load | dates file dropped, dates taken from arXiv ids |
| 2026-12-05 | development, same cohorts | b_k with id dates: 2001 -0.0064 (SE 0.0067, n 1,014), 1999 -0.0032 (0.0049, 900), 1997 -0.0046 (0.0051, 749), 1993 -0.0092 (0.0156, 118), 1994 -0.0202 (0.0124, 265) | checking cohort sizes | none; written before BASELINE_FIDELITY.md, disclosed there |
| 2026-12-05 | development, cross-cohort baseline | the same five-cohort values as the row above for 2001, 1999, 1997, 1993 (results/baseline-dev.json) | baseline run under BASELINE_FIDELITY.md | none |
| 2026-12-05 | development, cohorts 1993 to 1995, windows 1 and 7 years, same papers at both | delta b_k (7 minus 1): 0.0065 (bootstrap SE 0.0094, n 1,596) with r >= 1; 0.0040 (SE 0.0048, n 764) with r >= 5 | discriminating-power check | r >= 5 kept; paired within-cohort design adopted; MDE set from the SE |
