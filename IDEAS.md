# Ideas

## Candidates

1. Same papers, several windows. Fix one set of 1993 to 1995 papers, compute D at 1 and 7 years, and refit Eq. 1 on both. Separates aging from cohort differences, the confound named in GAP.md.
2. Decompose the change in D. For the same papers, track n_i, n_j and n_k separately across windows, by team size. Tests whether late n_i citations to small teams drive the slope change, the mechanism the paper proposes.
3. Selection by citation threshold. The paper keeps 10 <= c <= 1,000 measured at each window, so the sample changes with the window. Refit with the sample fixed by the long-window count. Smaller in scope; folded into candidate 1, which fixes the sample.

## Novelty check

Not searched (quick depth). The closest work met in the reading is the paper's own 2005 cohort check (5-year vs 20-year D on one cohort, Eq. 2 only, reported without numbers), and Petersen et al. (2024b), whose Eq. 3 is the model refitted here.

## Chosen hypothesis

Candidates 1 and 2 together. Hypothesis: if the Fig. 1 pattern comes from papers aging, then on a fixed set of HEP-TH papers the ln k slope is lower at 7 years than at 1 year (delta b_k below 0), and single-author papers gain a larger share of n_i among their citing papers than papers with 3 or more authors. If cohort differences drive it instead, delta b_k is near 0 or positive on the fixed set, and the n_i share gain does not differ by team size. A team-size permutation within each publication year is the control. The development slice gave delta b_k of 0.0040 (SE 0.0048), so the result may well run against the hypothesis or be inconclusive.
