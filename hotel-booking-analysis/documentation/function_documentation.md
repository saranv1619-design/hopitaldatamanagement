# Function Documentation

## `backend.data_loading`

- `validate_columns(columns)`: Requires the 32 source fields, reports absent derived fields and unexpected headers, and rejects duplicate headers after whitespace trimming.
- `load_bookings(file_path)`: Reads a CSV with pandas, trims header whitespace, validates its schema, and returns the frame plus schema findings. Missing source columns and unreadable files are surfaced as errors.

## `backend.data_cleaning`

- `clean_bookings(frame)`: Copies the input, trims known text categories, and parses supplied dates. It does not drop rows or fill missing values.
- `profile_data_quality(source, cleaned, schema)`: Reports row/column counts, observed dtypes, missing values, exact duplicates, and available consistency checks.
- `build_arrival_date(frame)`: Builds a date from source year, month name, and day; invalid calendar values become `NaT` and are counted in the quality profile.

## `backend.feature_engineering`

- `add_booking_features(frame)`: Derives arrival calendar dimensions, total stay nights, and total guests. Existing precomputed convenience columns are recomputed from source fields for consistent results.

## `backend.data_transformation`

- `add_analysis_fields(frame)`: Adds lead-time bands and an estimated room-revenue proxy for completed bookings with non-negative ADR.

## `backend.business_metrics`

- `compute_business_metrics(frame)`: Returns summary KPIs and grouped records for hotel/year performance, arrival-month trends, segments, channels, customer types, deposit types, lead time, country, room types/allocation, requests, and quarter.
- Grouped record rows carry bookings, cancellations, completed stays, cancellation rates, ADR totals/counts/mean, estimated room revenue, and weekend/weekday nights where applicable.

## `backend.exploratory_analysis`

- `explore_bookings(frame)`: Returns observed arrival coverage, hotel/year/segment/channel values, and reservation-status counts for reports and dashboard filter choices.

## `backend.visualization_data`

- `build_visualization_data(metrics, quality, exploration)`: Combines metadata, quality findings, and aggregate metrics without including row-level guest data.
- `write_visualization_data(data, output_path)`: Writes strict UTF-8 JSON and rejects non-standard NaN values.

## `backend.main`

- `build_analysis(frame, schema=None)`: Runs the in-memory cleaning, quality, feature, transformation, metric, and exploration steps.
- `run_pipeline(input_path, output_dir=None)`: Reads the selected CSV and writes the cleaned CSV, analysis JSON, browser JSON, Markdown summary, and PDF report.
- `write_insights_summary(payload, output_path)`: Produces observations from calculated aggregates and documents interpretation limits.
- `write_pdf_report(payload, output_path)`: Produces a concise PDF with actual KPIs, hotel volume, and monthly demand.
- `main(argv=None)`: Parses `--input` and `--output-dir` and runs the command-line pipeline.
