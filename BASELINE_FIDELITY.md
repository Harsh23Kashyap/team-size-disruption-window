# Baseline fidelity

Sections Reported, Ours and Tolerance were written before `scripts/run_baseline.py` ran. See the exposure note under Ours: exploratory fits had already printed slopes on the development slice.

## Reported

arXiv 2502.00219v2, Fig. 1 (page 3), Eq. 1 fitted by OLS with year effects on Microsoft Academic Graph cohorts, one cohort per window, citations counted through 2020. Slope of D on ln k:

| Window (years) | Cohort | Papers | Slope |
|---|---|---|---|
| 1 | 2019 | 47,129 | 0.0037 |
| 3 | 2017 | 271,496 | 0.0005 |
| 5 | 2015 | 444,675 | 0.0003 |
| 10 | 2010 | 536,463 | -0.0003 |

The claim being checked is the ordering: the slope falls as the window grows and turns negative at about 10 years. No code, outputs or logs are released, so there is nothing to replay.

## Ours

- Data: SNAP cit-HepTh, 27,770 papers and 352,807 in-network citation edges, 1992 to April 2003. The network is closed, so r and c count only in-network references and citations.
- Dates come from the arXiv id (year and month of submission). In my first parse the SNAP dates file had no entry for 20,945 of 29,552 abstract ids, so it is not used.
- Team size k: names on the Authors line of each abstract, split on commas, "and", "&" and ";", after dropping parenthesised affiliations.
- Citations through 31 December 2002 play the role of "through 2020". One cohort per window, as in the paper: 2001 (1 year), 1999 (3), 1997 (5), 1993 (9). The longest window here is 9 years, not 10.
- Filter: 1 <= k <= 10 and 5 <= r <= 50 as in the paper; c between 1 and 1,000 instead of 10 to 1,000, because in-network counts are small.
- Development slice only: papers with an even SNAP id. Odd ids are held back as the evaluation cohort.
- Exposure: before this file was written, two exploratory passes over the development slice printed b_k for these cohorts while I was fixing the date source. Those values are logged in results/exposure-ledger.md. The design below was not changed after seeing them, except that the power check in PROTOCOL.md led to the within-cohort design.

## Tolerance

Magnitudes are not expected to match (one subfield, closed network, cohorts of hundreds rather than hundreds of thousands). Only the ordering is tested, on b_k(1 year) minus b_k(9 years), with a normal 95% interval from the two independent cohort fits:

- within tolerance: the difference is positive and its interval excludes 0;
- consistent but unresolved: the point estimates follow the reported ordering (1 > 3 > 5 > 9 or at least 1 > 9) but the interval includes 0;
- not reproduced: the difference is negative and its interval excludes 0, or the point ordering is reversed.

## Verdict

Run: `scripts/run_baseline.py` on the development slice, output `results/baseline-dev.json`, receipt `results/receipts/baseline-dev.json.gz`. Label: actual local execution.

| Window (years) | Cohort | Papers | b_k | SE |
|---|---|---|---|---|
| 1 | 2001 | 1,014 | -0.0064 | 0.0067 |
| 3 | 1999 | 900 | -0.0032 | 0.0049 |
| 5 | 1997 | 749 | -0.0046 | 0.0051 |
| 9 | 1993 | 118 | -0.0092 | 0.0156 |

b_k(1) minus b_k(9) is 0.0028, 95% interval -0.0304 to 0.0360.

Verdict: consistent but unresolved, by the rule fixed above. The point estimates have 1 year above 9 years, as reported, but 3 years sits above 1 year, and every slope is negative, so the positive short-window slope in Fig. 1 does not appear here. The interval is about 8 times wider than the reported 1 to 10 year change of 0.0040, so this cross-cohort design cannot resolve the paper's ordering on this network. The protocol therefore uses a paired within-cohort design (see PROTOCOL.md, Analysis plan).

After this run, `fit_eq1` gained a `reset_index` so that bootstrap resamples with repeated rows align. The baseline has no repeated rows, so its numbers do not depend on that change.
