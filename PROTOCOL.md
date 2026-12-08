# Protocol: does the team-size slope on D fall as the same papers age?

## Status at registration

UNRUN; locally frozen. Sealed on 2026-12-05 by `prt seal` before the extension ran. Only the development slice (even SNAP ids) has been looked at; every look is in `results/exposure-ledger.md`.

## Question

In arXiv 2502.00219v2, Fig. 1, the slope of the Disruption Index D on ln team size falls from 0.0037 at a 1-year window to -0.0003 at 10 years, but each window uses a different publication cohort. On one fixed set of HEP-TH papers, does the slope fall when the same papers are given a longer citation window?

## Hypothesis

If the Fig. 1 pattern comes from papers aging (small-team papers collecting late citations that ignore their references), then on a fixed set of papers delta b_k = b_k(7 years) minus b_k(1 year) is below 0, and single-author papers gain more n_i share than papers with 3 or more authors. If cohort differences drive the pattern, delta b_k is near 0 or above it and the n_i share gain does not differ by team size.

## Data

SNAP cit-HepTh (27,770 papers, 352,807 in-network citation edges, sha256 values in SOURCES.md). Publication month from the arXiv id. Team size k from the abstract Authors line (`team_size` in `src/disruption.py`). r and c count only in-network references and citations. D = (n_i - n_j) / (n_i + n_j + n_k), counting citing papers dated from the focal paper's month to 31 December of the window's last year.

## Evaluation cohort

Papers with an odd SNAP id, submitted in 1993, 1994 or 1995, with 1 <= k <= 10 and 5 <= r <= 50, with 1 <= c <= 1,000 at the 7-year window, and with a defined D and c >= 1 at the 1-year window. Every paper meeting the rule is used. The development slice (even ids, same rule) gave 764 papers; any subset of the evaluation cohort would widen the interval past the floor below, so the whole cohort is the smallest that clears it.

## Methods

For each paper compute D, n_i, n_j, n_k and c at end year (publication year + 1) and at (publication year + 7). Fit Eq. 1 (OLS of D on ln k, ln r, ln c and publication-year dummies) separately at each window on the same papers, with c measured at that window. `scripts/run_extension.py` does this and writes `results/extension.json` and `results/extension-progress.jsonl`.

Mechanism check: n_i share = n_i / (n_i + n_j). Report the mean gain in n_i share from 1 to 7 years for k = 1 papers and for k >= 3 papers, and their difference. The aging account predicts a positive difference.

## Control

Team size permuted within each publication year (the same permutation applied at both windows), 200 times, giving the distribution of delta b_k when k carries no information. Reported: its mean, SD and the share of permutations at or below the observed delta b_k. Secondary comparator: the paper's own cross-cohort design, already run on the development slice (BASELINE_FIDELITY.md).

## Primary endpoint

delta b_k = b_k(7 years) minus b_k(1 year), with a paired paper-level bootstrap 95% percentile interval (2,000 resamples). Numerical target for "supported": the 95% interval lies entirely below 0. The paper's own 1 to 10 year change is -0.0040.

## Analysis plan

- Independent unit: the paper. The same papers appear at both windows, so resampling is paired. No clustering by author or journal (not available in a usable form); this may make the interval too narrow.
- Minimum detectable effect: development bootstrap SE of delta b_k was 0.0048 at 764 papers, so at alpha 0.05 two-sided and 80% power the MDE is 2.8 x 0.0048 = 0.0135. The paper's -0.0040 is below this MDE; a null result does not contradict the paper.
- Discordant-pair floor: not applicable; the endpoint is a continuous paired difference, not a paired binary outcome.
- Equivalence margin for a tie: plus or minus 0.0135; a tie needs the 90% bootstrap interval inside it.
- Decision rule (coded in `analyse`): 95% interval below 0, supported; above 0, contradicted; else 90% interval inside the margin, tie; else inconclusive.
- Seed 20261205 for the bootstrap and permutations, in that order from one generator.

## Secondary measures

b_k and its SE at each window; the mechanism-check means with counts; the permutation control summary; the number of papers in the cohort.

## Costs

Estimated 1 to 2 minutes of CPU, scaled from 13.5 s for 500 resamples in the power check. Run through `prt heavy`. No network, no credentials.

## Rerun tolerance

A clean rerun in a fresh environment from `uv.lock` must give the same cohort size and the same delta b_k to 1e-12 (deterministic data and seed), and bootstrap interval ends within 1e-9. Timings are excluded.

## Failure handling

If the runner fails, its receipt and partial progress file are kept, the cause goes in `AMENDMENT-1.md`, and the run repeats into a new results file. The sealed files are not edited. If the evaluation cohort has fewer than 500 papers, the result is reported with its wider interval and labelled underpowered.

## Validation scope

A separate validator, written without importing `src/disruption.py` or the runner, should recompute D for a sample of papers from the raw SNAP edges, refit the two slopes from `results/extension.json` inputs and check the verdict against the decision rule. Not yet written.

## Unrun

- The extension itself, from the package folder: `PYTHONPATH=../../toolkit python3 -B -m prt heavy -- environment/.venv/bin/python scripts/receipt.py results/receipts/extension.json.gz -- environment/.venv/bin/python scripts/run_extension.py`
- Eq. 2 (team-size dummies, Fig. 2), not attempted.
- Windows of 10 years or more, not possible on this network.
- Novelty search of later work, skipped at quick depth.
- The independent validator and the clean rerun.
