# Gap

## Demonstrated

Lin, Li and Wu (arXiv 2502.00219v2) refit Eq. 1 of Petersen et al. (2024b), D on ln k, ln r and ln c with year effects, on six Microsoft Academic Graph cohorts (1.9 million papers, citations through 2020). The team-size slope is 0.0037 at a 1-year window, 0.0005 at 3, 0.0003 at 5, -0.0003 at 10 and -0.0018 at 20 and 25 years (Fig. 1). Fig. 2 repeats this with team-size dummies (Eq. 2) for 5 and 20 year windows. Assumptions: each window uses a different publication cohort, and the D definition is inherited from Wu, Wang and Evans (2019).

## Reproducible here

D and Eq. 1 can be recomputed in pandas on the SNAP cit-HepTh network (27,770 papers, 1992 to 2003) for windows of 1 to 9 years. Fig. 1 magnitudes cannot be matched: the network is closed and one subfield, and the cohorts are 118 to 1,014 papers per half-sample. The development-slice baseline (BASELINE_FIDELITY.md) got slopes of -0.0064 (1 year), -0.0032 (3), -0.0046 (5) and -0.0092 (9), with standard errors of 0.0049 to 0.0156.

## Weakness

In Fig. 1, window length and publication cohort change together: the 1-year slope comes from 2019 papers and the 10-year slope from 2010 papers. A falling slope could come from papers aging (the sleeping-beauty account the paper gives) or from differences between cohorts. The 2005 check in the paper (5-year vs 20-year D on the same cohort) is reported only as "nearly identical" to Fig. 2, with no numbers, and does not cover Eq. 1.

## Prior work

The paper itself contains the 2005 same-cohort check described above. Petersen, Arroyave and Pammolli (2024a, 2024b) use 5-year windows. At quick depth I did not search later work for a same-paper, multi-window refit of Eq. 1; that search is unrun.

## Outcomes

- Useful: on a fixed set of papers, the ln k slope falls from the 1-year to the 7-year window with a 95% interval below 0, and small-team papers gain more of their D from n_i citations than larger teams do. That would support the aging account inside one field.
- Tie: the 90% interval for the change sits inside plus or minus 0.0135 (the minimum detectable effect here). This rules out large aging effects but not the paper's 0.0040.
- Failure for the hypothesis: the interval sits above 0, so the slope rises as the same papers age; in this field the Fig. 1 pattern would then need a cohort explanation.
- Inconclusive: anything else, which is likely given the power check, and is reported as such.
