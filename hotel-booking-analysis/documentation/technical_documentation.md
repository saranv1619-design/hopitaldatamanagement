# Technical Documentation

## Runtime and dependencies

- Python 3.10+
- pandas for CSV handling, data quality, and grouped analysis
- matplotlib for PDF output
- HTML, CSS, and browser-native JavaScript/SVG for the dashboard

Install with `python -m pip install -r requirements.txt`. No JavaScript package manager is required. The dashboard uses no external charting library.

## Pipeline

Run `python -m backend.main` from the project root. Use `--input` to select another CSV and `--output-dir` to change the processed data directory. Report and dashboard paths remain under the project root.

The source schema has 32 required booking fields. Seven convenience fields are optional and derived:

| Derived field | Source |
|---|---|
| `arrival_date` | Arrival year, month name, day |
| `arrival_year` | Arrival date |
| `arrival_month` | Arrival date |
| `arrival_month_name` | Arrival date |
| `arrival_quarter` | Arrival date |
| `total_stay_nights` | Weekend nights + weekday nights |
| `total_guests` | Adults + children + babies |

## KPI implementation details

- Cancellation rate: sum of valid binary `is_canceled` values / valid binary flag count in group.
- Completed stays: `reservation_status == "Check-Out"`.
- ADR: arithmetic mean of recorded `adr` values, including all booking statuses; negative values are surfaced as a quality check.
- Estimated room revenue: ADR × total nights for check-out rows with non-negative ADR.
- Repeat guest share: repeat-flagged booking rows / all booking rows.
- Room-type difference: reserved type does not equal assigned type.
- Weekend/weekday comparisons: sum of each stay-night field and divide by selected booking count.
- Rates with zero denominator are `null`; display code shows an em dash rather than a fabricated zero rate.

## Dashboard behavior

The browser fetches `frontend/assets/dashboard_data.json` over HTTP. Arrival-year and hotel selectors filter the grouped arrays; charts are drawn with inline SVG by `frontend/js/charts.js`. A data-load error is shown if the pipeline has not generated the JSON.

## Validation and tests

Run `python -m unittest discover -s tests -v`. The sample-data pipeline also serves as an integration check for input parsing, metric aggregation, JSON serialization, and PDF generation.
