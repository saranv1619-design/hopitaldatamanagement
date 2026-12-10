# Business Requirements Document

## Business background

Hotel reservation data records demand, cancellations, stay patterns, customer mix, room allocation, and the rate attached to each booking. Reviewing these records consistently helps management distinguish demand from completed stays, identify cancellation exposure, compare hotel and channel performance, and plan staffing and inventory around observed arrival patterns. An auditable analysis is especially important because bookings are not equivalent to realized stays or recognized revenue.

## Business goals

- Increase completed stays and reduce avoidable cancellations.
- Improve revenue decisions using ADR and clearly labeled room-revenue estimates.
- Understand customer preferences, guest composition, and booking behavior.
- Improve room allocation and operational planning.
- Identify high-performing distribution channels and market segments.
- Improve customer retention measurement.
- Plan inventory and staffing using observed seasonal demand.

## Stakeholders

| Stakeholder | Information need |
|---|---|
| Hotel Management | Comparable performance and decision-ready findings |
| Hotel Operations Manager | Arrival patterns, stay composition, room allocation, and requests |
| Revenue Manager | ADR, estimated room revenue, seasonality, and segment/channel mix |
| Marketing Team | Booking origins, customer types, countries, and repeat-guest signal |
| Reservation Team | Lead-time, deposit, channel, and cancellation patterns |
| Business Analyst | Reproducible definitions, data quality, and traceable KPIs |

## Scope

The project analyzes the provided booking-level CSV and generates a local interactive dashboard plus Markdown/PDF reports. It does not connect to a live property-management system, identify individual guests, predict future demand, or reconcile revenue with a financial ledger.

## Definitions and assumptions

- **Booking:** One input row.
- **Canceled:** `is_canceled = 1`; cancellation rate is canceled flags divided by valid binary cancellation flags in the selected group. No-shows are counted according to the source flag.
- **Completed stay:** `reservation_status = "Check-Out"`; this is distinct from merely having `is_canceled = 0`.
- **ADR:** Average of recorded ADR values; the report also exposes the number of observed ADR values.
- **Estimated room revenue:** `ADR × total_stay_nights` on completed stays with non-negative ADR. Taxes, fees, ancillary services, and accounting adjustments are not included.
- **Repeat guest:** Booking row with `is_repeated_guest = 1`; without a customer identifier this is not a unique-customer retention rate.
- **Room-type change:** Reserved and assigned room-type fields differ. A change does not by itself imply a service failure.
- **Special requests:** Only the count is available; request categories cannot be ranked.
- **Seasonality:** Grouping by derived arrival date. Invalid dates are surfaced and excluded from date-based charts, not removed from the source.
- **Data quality:** Missing values, exact duplicate rows, invalid flags, negative counts/rates, date inconsistencies, and derived-field inconsistencies are measured. No rows are automatically deleted and no missing customer or revenue values are invented.

## Functional requirements

1. Validate source columns and preserve unexpected columns.
2. Derive absent calendar and booking-size features from source fields.
3. Report data shape, inferred data types, missing values, exact duplicates, and consistency checks.
4. Calculate booking, cancellation, ADR, estimated revenue, customer, room, channel, and seasonal metrics.
5. Provide year and hotel filters in the dashboard.
6. Generate processed data, dashboard JSON, a findings summary, and a PDF using the same pipeline.
7. Keep every headline metric traceable to a defined field and denominator.

## Non-functional requirements

- Re-runnable locally with documented Python dependencies.
- Input dataset remains unchanged.
- Missing and invalid data are surfaced instead of silently defaulted.
- Dashboard remains usable on desktop and mobile browsers.
- Analysis results must be calculated from the selected input dataset.
- Avoid exporting row-level personal data to the browser; publish aggregates only.

## Acceptance criteria

- Pipeline fails clearly when required source fields are missing.
- Pipeline reports the actual input row/column counts and data-quality checks.
- Dashboard filters recalculate charts and KPI cards from generated aggregates.
- The PDF and Markdown reports are generated from the same run and definitions.
- Focused tests cover schema validation, feature derivation, and KPI definitions.
