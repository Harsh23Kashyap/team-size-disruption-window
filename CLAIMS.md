# Claims

Every sentence and number intended for the site or the email. Evidence paths are relative to the package folder.

## C1

On 807 HEP-TH papers from 1993 to 1995, the slope of D on ln team size was -0.0027 at a 1-year citation window and -0.0053 at a 7-year window.

- Label: actual local execution
- Evidence: results/extension.json#/n_papers, results/extension.json#/short_fit/b_k, results/extension.json#/long_fit/b_k
- Display values: 807, 1993, 1995, -0.0027, -0.0053, 1, 7

## C2

The change from 1 to 7 years was -0.0026, with a paired bootstrap 95% interval of -0.0126 to 0.0068 over 2,000 resamples.

- Label: actual local execution
- Evidence: results/extension.json#/primary/delta_b_k, results/extension.json#/primary/ci95, results/extension.json#/bootstrap
- Display values: -0.0026, 95, -0.0126, 0.0068, 2,000, 1, 7

## C3

The pre-set target for support, a 95% interval entirely below 0, was missed.

- Label: actual local execution
- Evidence: results/extension.json#/primary/ci95, PROTOCOL.md
- Display values: 95, 0

## C4

The minimum detectable effect was 0.0135, larger than the paper's reported change of -0.0040, so the result is inconclusive at the paper's effect size.

- Label: actual local execution
- Evidence: results/extension.json#/primary/mde, BASELINE_FIDELITY.md
- Display values: 0.0135, -0.0040

## C5

With team size permuted within year 200 times, the change averaged 0.0002 (SD 0.0056), and 56 of 200 permutations were at or below the observed change.

- Label: actual local execution
- Evidence: results/extension.json#/control_permuted_k/mean, results/extension.json#/control_permuted_k/sd, results/extension.json#/control_permuted_k/share_at_or_below_observed
- Display values: 200, 0.0002, 0.0056, 56, 0.28

## C6

Single-author papers gained 0.048 in n_i share from 1 to 7 years (292 papers) and papers with 3 or more authors gained 0.064 (226 papers), the opposite of what an aging account predicts.

- Label: actual local execution
- Evidence: results/extension.json#/mechanism
- Display values: 0.048, 292, 3, 0.064, 226, -0.016, 1, 7

## C7

In the paper's cross-cohort design on the development slice, the 1 minus 9 year difference was 0.0028, with a 95% interval of -0.0304 to 0.0360.

- Label: actual local execution
- Evidence: results/baseline-dev.json#/diff_1_minus_9, results/baseline-dev.json#/fits
- Display values: 1, 9, 0.0028, 95, -0.0304, 0.0360, -0.0064, -0.0092, 1,014, 118

## C8

A separately written validator passed 28 of 28 checks and rejected 8 of 8 planted corruptions.

- Label: separately implemented local validation
- Evidence: results/extension-validation.json#/checks, results/extension-validation.json#/corruption_tests
- Display values: 28, 8

## C9

A clean rerun from the sealed files matched 60 of 60 compared fields, and 7 of 7 unit tests passed.

- Label: clean rerun
- Evidence: results/rerun.json#/compared, results/rerun.json#/tests
- Display values: 60, 7

## C10

The data are SNAP cit-HepTh: 27,770 papers and 352,807 in-network citation edges.

- Label: actual local execution
- Evidence: SOURCES.md, PROTOCOL.md
- Display values: 27,770, 352,807
