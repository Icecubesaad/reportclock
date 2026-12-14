# Verification

- `PYTHONPATH=. pytest -q` checks stable aggregates, CSV structure, dry-run behavior, and JSON/CSV file output.
- `docker build -t reportclock .` runs pytest in a test stage before copying the job into its runtime image.
- Runtime smoke: run the image once with `--dry-run --format json`, assert exit status zero and validate the emitted JSON report.

The app has no HTTP listener and uses only embedded synthetic fixtures.
