# Hotel Management Data Analysis and Business Intelligence Dashboard

## 1. Executive summary

This project turns the supplied hotel bookings CSV into a repeatable analysis pipeline, a browser dashboard, and written reports. Python validates and transforms the data, calculates booking and business metrics, and creates aggregate JSON. The HTML/CSS/JavaScript dashboard reads that JSON and lets a manager filter results by arrival year and hotel.

The supplied sample contains **87,377 rows and 39 columns**. It is the filtered sample currently in the project, not the complete dataset mentioned in the brief. Every result below is calculated from that sample and should be refreshed when the full data is supplied.

## 2. Business purpose

Hotel managers need to understand how many reservations become completed stays, where cancellations are concentrated, when demand rises, which room types are requested, and how rates vary. This project provides a common, traceable way to answer those questions from booking records.

The intended users are Hotel Management, Hotel Operations, Revenue Management, Marketing, Reservations, and Business Analysis teams. The dashboard is descriptive: it shows patterns in the supplied records, not forecasts or proof of cause and effect.

## 3. What was delivered

- Python CSV loading and source-column validation.
- Non-destructive cleaning and data-quality profiling.
- Derived arrival calendar, stay length, guest count, and lead-time bands.
- Booking, cancellation, ADR, estimated room revenue, customer, room, channel, and seasonal metrics.
- Responsive dashboard with year and hotel filters and 17 data-driven charts.
- Processed CSV, dashboard/analysis JSON, Markdown findings, and PDF output.
- Business requirements, 30 analytical questions, technical notes, and focused tests.

## 4. Dataset and data quality

### Input structure

The sample has all **39 listed columns**. In the source CSV, pandas inferred:

- 22 integer columns.
- 3 floating-point columns: `agent`, `company`, and `adr`.
- 14 string columns, including the source date fields and booking categories.

The pipeline requires the 32 booking/source fields. The seven convenience fields (`arrival_date`, `arrival_year`, `arrival_month`, `arrival_month_name`, `arrival_quarter`, `total_stay_nights`, and `total_guests`) are recalculated from source fields, so they can be absent or stale in another input.

### Sample quality results

- Missing `agent`: **12,180** values.
- Missing `company`: **82,122** values.
- Exact duplicate rows: **0**.
- Invalid cancellation/repeat flags, negative count fields, invalid arrival dates, and checked derived-value mismatches: **0** in this sample.
- The source cancellation flag is consistent with the `Canceled` and `No-Show` reservation statuses in the sample.

Missing values are retained. The source CSV is not changed, rows are not silently removed, and the pipeline does not fill missing values with invented values. Unrecognized columns are reported and retained in the cleaned output.

## 5. How the project works

### Step 1: Load and validate

`backend/data_loading.py` reads the CSV, trims whitespace around column names, confirms the required source fields, and reports missing derived or unexpected fields. The command fails with a clear message if a required source column is absent.

### Step 2: Clean and profile

`backend/data_cleaning.py` trims known text categories, parses supplied dates, and reports row/column counts, observed source data types, missing values, exact duplicates, invalid flags, negative values, and consistency checks. It does not impute or drop records.

### Step 3: Derive analysis fields

`backend/feature_engineering.py` builds a valid arrival date and its year/month/quarter, total stay nights, and total guests from the source values. `backend/data_transformation.py` adds lead-time bands and the room-revenue estimate.

### Step 4: Calculate metrics

`backend/business_metrics.py` creates overall KPIs and groups for hotel, year, arrival month, market segment, distribution channel, customer type, deposit type, lead time, country, room type, special-request count, and quarter.

Important definitions:

- **Booking:** one input row.
- **Completed stay:** `reservation_status == "Check-Out"`.
- **Cancellation:** `is_canceled == 1`. The sample's 1,014 no-shows are included because the source flag is 1 for them.
- **Cancellation rate:** canceled flags divided by valid binary cancellation flags in the group.
- **Average ADR:** mean of recorded ADR values across all booking statuses. The source has no currency field.
- **Estimated room revenue:** ADR multiplied by stay nights for completed stays with non-negative ADR. This is a proxy, not a financial ledger total, and excludes taxes, fees, and other revenue.
- **Repeat-guest share:** booking-level `is_repeated_guest` share, not unique-customer retention. There is no customer identifier.
- **Room-type difference:** reserved room type differs from assigned room type. The difference alone does not establish a service issue.

### Step 5: Publish outputs

`backend/main.py` runs the stages and writes the cleaned CSV, analysis JSON, aggregate dashboard JSON, Markdown findings, and PDF report. `backend/visualization_data.py` builds the dashboard payload without exposing booking-level guest records.

### Step 6: Display the dashboard

The browser loads `frontend/assets/dashboard_data.json`. The selectors filter the grouped values by arrival year and hotel; KPI cards and charts update from the filtered data. `frontend/js/charts.js` draws the charts with browser-native SVG, so no charting package or external chart CDN is needed.

## 6. Dashboard guide

The dashboard has these key indicators:

- Total bookings.
- Completed stays.
- Cancellation rate and canceled-flag count.
- Average ADR.
- Estimated completed-stay room revenue.
- Repeat-guest booking share.

The 17 charts cover:

1. Booking demand by arrival month.
2. Reservations and cancellations by market segment.
3. Hotel booking volume.
4. Customer-type booking volume.
5. Cancellation rates by lead-time band and deposit type.
6. Distribution-channel volume and cancellation rate.
7. Top guest countries.
8. Reserved-versus-assigned room-type match.
9. Reserved room-type demand.
10. Special-request count per booking.
11. Weekend and weekday nights per booking.
12. Quarterly demand.
13. Monthly ADR.
14. Estimated room revenue by arrival month.

The dataset profile section shows source columns/types, missing values, duplicate count, arrival coverage, and consistency checks. The hotel/year filters update the KPIs and applicable charts. Missing or invalid arrival dates cannot be assigned to a calendar period and therefore do not appear in arrival-date charts.

## 7. Findings from the supplied sample

- Total bookings: **87,377**.
- Completed stays: **63,353**.
- Canceled flags: **24,024**, for a **27.49%** cancellation rate.
- City Hotel has the largest booking volume: **53,428**.
- City Hotel's cancellation rate is **30.0%** (**16,049 / 53,428**).
- Online TA is the largest market segment (**51,616 bookings**) and has the highest cancellation count (**18,245**).
- TA/TO is the largest distribution channel (**69,136 bookings**).
- Non Refund has the largest deposit-type cancellation rate (**94.7%, 983 / 1,038**).
- Average ADR is **106.35** in the dataset's unspecified rate units.
- Estimated completed-stay room revenue is **22,975,051.47** in corresponding unspecified units.
- Repeat-guest booking share is **3.91%**.
- Portugal (`PRT`) is the largest recorded country group (**27,886 bookings**).
- August has the largest combined arrival-month booking total across the supplied years (**11,257**).
- The dataset records **12,116 children** and **946 babies**; **9,103 bookings** include at least one child or baby.
- Reserved and assigned room types differ on **13,101 bookings (15.0%)**.

These are sample descriptions, not recommendations to make automatic policy changes. In particular, the `Unknown` channel has an 80% cancellation rate based on only **4 of 5** bookings, so that rate should not be treated as a stable channel-level conclusion.

## 8. Recommendations for management review

1. Review cancellation patterns by hotel, deposit type, segment, channel, and lead-time band with both counts and rates; investigate sample size before changing policies.
2. Use the arrival-month and quarterly profiles as planning inputs for staffing and room inventory, then validate against current operating information.
3. Review reserved-versus-assigned room differences with upgrade, substitution, and operational records before interpreting them as customer dissatisfaction.
4. Compare ADR and estimated completed-stay room revenue by hotel and customer type, while keeping the proxy separate from accounting revenue.
5. If retention analysis is important, add an approved customer key to future data so repeat behavior can be measured at customer level.
6. If request categories matter operationally, collect the request type; the current data includes only a count.

## 9. Limitations

- The full dataset has not yet been supplied; the current output uses the filtered sample.
- There is no currency indicator, customer identifier, booking-created timestamp, room-capacity field, or financial ledger measure.
- Special requests contain a count but no request categories.
- The project does not forecast demand or estimate causal effects.
- Arrival trends describe arrival timing, not booking creation timing.
- ADR × stay nights is an estimate and should not be presented as recognized revenue.

## 10. Run and validate

From `D:\Project`, install the declared dependencies and run the pipeline:

```powershell
python -m pip install -r requirements.txt
python -m backend.main
```

For a separately supplied full dataset:

```powershell
python -m backend.main --input "dataset\raw\hotel_bookings.csv"
```

Serve the static dashboard over HTTP:

```powershell
python -m http.server 8765 --directory frontend
```

Open `http://127.0.0.1:8765/dashboard.html`. Run the focused tests with:

```powershell
python -m unittest discover -s tests -v
```

The completed implementation was checked against the sample pipeline, four focused tests, JavaScript syntax checks, and browser behavior for both dashboard rendering and hotel/year filtering.

## 11. Project files

- Pipeline: [backend/main.py](../backend/main.py)
- Dashboard page: [frontend/dashboard.html](../frontend/dashboard.html)
- Business requirements: [business_requirements.md](business_requirements.md)
- Analytical questions: [business_problems.md](business_problems.md)
- Generated findings: [../reports/insights_summary.md](../reports/insights_summary.md)
- Generated PDF: [../reports/hotel_analysis_report.pdf](../reports/hotel_analysis_report.pdf)
- Setup guide: [../README.md](../README.md)
