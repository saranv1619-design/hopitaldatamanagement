# Project Milestones

| Milestone | Deliverable | Completion check |
|---|---|---|
| 1. Dataset intake | CSV loader and schema validation | Required columns are checked; actual shape and column names are recorded |
| 2. Quality assessment | Missing-value, duplicate, and consistency profile | Findings are emitted without silently removing or imputing records |
| 3. Feature preparation | Arrival date/calendar, stay-night, guest-count, and revenue-proxy fields | Derived values are reproducible from source columns |
| 4. Business analysis | Booking, cancellation, revenue, customer, room, channel, and seasonal metrics | KPI definitions and denominators are documented |
| 5. Dashboard | Responsive HTML/CSS/JavaScript charts and filters | Year/hotel filters update charts and KPI cards from generated JSON |
| 6. Reporting | Markdown findings and PDF report | Both reports are regenerated from the current input dataset |
| 7. Validation | Focused tests and full sample-data pipeline run | Tests pass and outputs are generated from the supplied CSV |
| 8. Handover | README and technical documentation | Another analyst can install, run, and replace the input file |

The full source dataset is a future input. The included sample can be used to verify the workflow; results from it should not be treated as final full-dataset conclusions.
