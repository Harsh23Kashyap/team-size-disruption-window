# validate

- `validate_extension.py`: separate implementation (numpy OLS, its own parsing of the raw SNAP files, no import of src/ or scripts/). Recomputes the cohort, slopes, interval ends, control and verdict, and runs 8 planted corruptions. Takes an output path; the record is results/extension-validation.json.
- `compare_rerun.py`: compares the clean rerun outputs in rerun/clean-1 with results/ under the protocol tolerances; the record is results/rerun.json.
