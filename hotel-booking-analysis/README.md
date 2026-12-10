# Hotel Management Data Analysis and Business Intelligence Dashboard

An end-to-end hotel booking analysis pipeline and responsive, browser-based dashboard. The Python pipeline validates and transforms the supplied CSV, calculates business KPIs from the actual records, and writes dashboard data, a Markdown summary, and a PDF report.

## Project layout

```text
backend/                 Data loading, quality checks, metrics, and report pipeline
dataset/
  hotel_bookings_filtered.csv   Supplied sample input
  raw/                   Place future source files here
  processed/             Generated cleaned CSV and analysis JSON
frontend/                Static HTML, CSS, and vanilla JavaScript dashboard
documentation/           Requirements, analysis questions, and technical guides
reports/                 Generated PDF and findings summary
tests/                   Focused pipeline tests
app.py                   Convenient pipeline entry point
requirements.txt         Python dependencies
```

## Run on Windows

Use Python 3.10 or later (the current project environment is Python 3.12):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m backend.main
```

To analyze a separately supplied full dataset:

```powershell
python -m backend.main --input "dataset\raw\hotel_bookings.csv"
```

To open the interactive dashboard, serve the `frontend` folder over HTTP after running the pipeline:

```powershell
python -m http.server 8000 --directory frontend
```

Then open `http://localhost:8000`. Directly opening the HTML file may block the dashboard's local JSON fetch in the browser.

The pipeline writes:

- `dataset/processed/bookings_cleaned.csv`
- `dataset/processed/analysis_summary.json`
- `frontend/assets/dashboard_data.json`
- `reports/insights_summary.md`
- `reports/hotel_analysis_report.pdf`

The input CSV is never overwritten. Exact duplicates and missing values are reported, not silently deleted or imputed. Seven listed convenience columns (arrival date/year/month/month name/quarter, total stay nights, and total guests) are derived from the source columns when the input omits them. Unrecognized columns are reported and retained.

Revenue is an estimate based on ADR multiplied by stay nights for completed (`Check-Out`) reservations with a non-negative ADR; it is not accounting revenue. Customer retention is represented only by the booking-level repeat-guest flag because there is no customer ID. The dataset records the number of special requests, not their categories.

## Tests

```powershell
python -m unittest discover -s tests -v
```

See the [project report](documentation/project_report.md), [business requirements](documentation/business_requirements.md), [business questions](documentation/business_problems.md), and [technical documentation](documentation/technical_documentation.md).
