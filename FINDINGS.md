# Findings

Paper: Lin, Li and Wu, "Team Size and Its Negative Impact on the Disruption Index", arXiv 2502.00219v2. Data: SNAP cit-HepTh (27,770 papers, 352,807 in-network citation edges). Question: on one fixed set of papers, does the slope of D on ln team size fall when the same papers get a longer citation window, as the paper's cross-cohort Fig. 1 suggests?

## Primary result

Label: actual local execution, checked by separately implemented local validation and a clean rerun.

- Cohort: 807 papers (odd SNAP ids, submitted 1993 to 1995, 1 to 10 authors, 5 to 50 in-network references).
- Slope of D on ln k: -0.0027 (SE 0.0078) at a 1-year window and -0.0053 (SE 0.0060) at a 7-year window, both fitted on the same 807 papers.
- Change, 7 years minus 1 year: -0.0026, paired bootstrap 95% interval -0.0126 to 0.0068 (2,000 resamples), 90% interval -0.0108 to 0.0054.
- The pre-set target for "supported" was a 95% interval entirely below 0. It was missed.
- By the coded decision rule the verdict is a tie: the 90% interval lies inside the equivalence margin of plus or minus 0.0135.
- That margin is the minimum detectable effect, and the paper's own 1 to 10 year change, -0.0040, is smaller than it. The change of -0.0040 also lies inside our 95% interval. So at the paper's effect size the result is inconclusive. It does not confirm the paper and does not contradict it.

## Control

Team size permuted within each publication year, 200 times, same permutation at both windows. The change in slope under permutation had mean 0.0002 and SD 0.0056. In 56 of 200 permutations (0.28) the change was at or below the observed -0.0026, so the observed change cannot be told apart from what a team size carrying no information produces.

## Mechanism check

If small-team papers drift toward lower D because late citers ignore their references, single-author papers should gain more n_i share (n_i / (n_i + n_j)) than larger teams. From 1 to 7 years the mean gain was 0.048 for single-author papers (292 papers) and 0.064 for papers with 3 or more authors (226 papers), a difference of -0.016. The sign is the opposite of what that aging account predicts.

## Cross-cohort baseline (development slice)

The paper's own design, one cohort per window, on the development slice (even ids): slopes of -0.0064 (1 year, 1,014 papers), -0.0032 (3 years, 900), -0.0046 (5 years, 749) and -0.0092 (9 years, 118). The 1 minus 9 year difference was 0.0028, 95% interval -0.0304 to 0.0360. By the rule fixed before the run this is "consistent but unresolved". The positive 1-year slope in Fig. 1 (0.0037) does not appear here; every slope is negative, though each interval is wide.

## What failed

- The cross-cohort design could not resolve the paper's ordering on this network: its interval is about 8 times wider than the reported change. That is why the protocol switched to a paired, within-cohort design before the extension ran.
- The paired design also could not reach the paper's effect size: the minimum detectable effect is 0.0135, against a reported change of 0.0040.
- Two exploratory passes printed development-slice slopes before the baseline plan was written. This is logged in results/exposure-ledger.md. The evaluation slice was not looked at before the protocol was sealed.

## Checks

- Separately implemented validator (own parsing of the raw SNAP files, no shared code): 28 of 28 checks pass and 8 of 8 planted corruptions are rejected. Before the recorded run, the validator went through two dry runs. The first kept 39 self-loop edges, which are now dropped. The second used a permutation-share tolerance of 0.05; after the gap was seen, it was set to 0.137 (3 SD of a difference of two 200-draw shares). Both are disclosed in the validation record.
- Clean rerun from copies of the sealed files in the locked environment: 60 of 60 compared fields matched within the protocol tolerances. 7 of 7 unit tests pass.

## Limits

- One subfield (high-energy theory), a closed network (r and c count only in-network references and citations), and about 11 years of data, against the paper's 1.9 million papers across fields.
- The longest window is 7 years in the paired design and 9 in the baseline, not 10. The paper's sign change sits at 10 years.
- Dates come from arXiv ids. Team size comes from parsing the abstract Authors line, which can miscount names.
- The bootstrap treats papers as independent, with no clustering by author, so the intervals may be too narrow.
- The c filter is 1 to 1,000 rather than the paper's 10 to 1,000, because in-network counts are small.

## Unrun

- Eq. 2 (team-size dummies, Fig. 2).
- Windows of 10 years or more, which this network cannot supply.
- A novelty search of later work, skipped at quick depth.
- A rerun of the power check. `scripts/power_check.py` writes to `results/power-check-dev.json`, which already exists, so a rerun needs a new output path first; from the package folder: `PYTHONPATH=../../toolkit python3 -B -m prt heavy -- environment/.venv/bin/python scripts/power_check.py`.
