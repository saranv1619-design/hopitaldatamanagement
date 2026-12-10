# Data Connectivity

## Current mode

The project uses a local CSV input and generated static JSON. No database or live hotel system connection is configured. This avoids implying that the supplied historical sample is a live feed.

## Source

- Default: `dataset/hotel_bookings_filtered.csv`
- Override: `python -m backend.main --input "path\to\hotel_bookings.csv"`
- Encoding: UTF-8 CSV; `pandas.read_csv` handles standard CSV quoting.
- Required fields: the 32 source columns listed in `backend/data_loading.py`.
- Derived convenience fields are optional; the pipeline recalculates seven of them.
- Unknown columns are retained in the cleaned CSV and listed as unexpected schema fields.

## Generated outputs

- `dataset/processed/bookings_cleaned.csv`: all rows preserved with normalized text/date fields and derived columns.
- `dataset/processed/analysis_summary.json`: detailed metadata and grouped analysis.
- `frontend/assets/dashboard_data.json`: aggregate-only dashboard input.
- `reports/insights_summary.md` and `reports/hotel_analysis_report.pdf`: current-run reports.

Keep raw inputs read-only and use a separate output directory when comparing dataset versions. Do not place credentials or personally identifying data in frontend assets. The current schema has no customer ID, and the dashboard receives grouped summaries rather than individual records.

## Future data source integration

For a database or API connection, add a separate connector that yields a pandas DataFrame matching the documented source schema. Keep credentials in environment-managed secret storage, document refresh cadence and permissions, and preserve the existing validation layer before publishing new dashboard aggregates.
