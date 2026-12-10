# Business Problems and Analytical Questions

Each question specifies a measurable output. Counts and rates are booking-level unless noted. `Completed` means `reservation_status = Check-Out`. Cancellation rates use valid binary `is_canceled` flags, including no-shows as marked by the source. Revenue is the completed-stay ADR × nights estimate defined in the BRD, not a financial ledger total. Derived arrival fields can be calculated when absent.

| # | Business objective | Required dataset columns | Analytical approach | KPI / output | Business importance |
|---|---|---|---|---|---|
| 1 | Establish total reservation volume | Any row identifier; all rows | Count input records | Total bookings | Baseline for every rate and comparison |
| 2 | Measure realized stays | `reservation_status` | Count `Check-Out` rows | Completed bookings | Separates realized stays from cancellations and no-shows |
| 3 | Quantify cancellation exposure | `is_canceled` | Sum canceled flags and divide by all bookings | Canceled count and share | Supports retention and booking-policy review |
| 4 | Compare hotel demand | `hotel` | Count bookings per hotel | Highest-volume hotel and counts | Informs capacity and property-level planning |
| 5 | Observe booking trend over time | `arrival_date_year`, `arrival_date_month`, `arrival_date_day_of_month` (or `arrival_date`) | Count bookings by arrival month in date order | Monthly booking series | Helps spot demand growth, dips, and recurring patterns |
| 6 | Calculate overall cancellation rate | `is_canceled` | Canceled bookings / all bookings | Overall cancellation rate | Provides an unambiguous risk baseline |
| 7 | Compare cancellation by hotel | `hotel`, `is_canceled` | Canceled / total bookings within each hotel | Hotel cancellation rates | Highlights property differences for investigation |
| 8 | Identify segments with most cancellations | `market_segment`, `is_canceled` | Count cancellations and calculate within-segment rate | Segment cancellation count and rate | Separates cancellation volume from cancellation propensity |
| 9 | Test lead-time association with cancellation | `lead_time`, `is_canceled` | Compare counts and rates across fixed lead-time bands | Cancellation rate by lead-time band | Helps evaluate booking horizon and confirmation policies |
| 10 | Compare cancellation by deposit policy | `deposit_type`, `is_canceled` | Canceled / total bookings within each deposit type | Deposit-type cancellation rate | Informs deposit-policy review; association is not causation |
| 11 | Measure average daily rate | `adr` | Mean recorded ADR; report observed-value count | Average ADR | Establishes a rate benchmark and data coverage |
| 12 | Compare hotel rate and revenue signal | `hotel`, `adr`, stay-night fields, `reservation_status` | Compare completed-stay average ADR and estimated room revenue | ADR and estimated revenue by hotel | Supports pricing review without calling estimates booked revenue |
| 13 | Find month with highest ADR | Arrival month, `adr` | Compare average ADR by arrival month | Highest-ADR month and monthly means | Supports seasonal rate evaluation |
| 14 | Compare customer-segment revenue | `customer_type`, `adr`, stay-night fields, `reservation_status` | Sum completed-stay ADR × nights by customer type | Estimated room revenue by customer type | Helps assess segment value; estimate excludes other revenue |
| 15 | Track revenue signal over time | Arrival date fields, `adr`, nights, `reservation_status` | Sum completed-stay ADR × nights by arrival month | Monthly estimated room-revenue trend | Supports trend review alongside realized stays |
| 16 | Identify leading guest origin countries | `country` | Count bookings per recorded country; report missing country separately | Top countries and booking counts | Helps focus market analysis while retaining unknowns |
| 17 | Measure repeat-guest signal | `is_repeated_guest` | Repeat-flagged bookings / all bookings | Repeat-guest booking share | Provides a retention proxy; not unique-customer retention |
| 18 | Compare customer booking volume | `customer_type` | Count bookings by customer type | Customer-type booking counts | Helps align services and channel strategy to observed mix |
| 19 | Quantify travel with children or babies | `adults`, `children`, `babies` | Sum child/baby guests and count bookings with either | Child/baby guests and affected bookings | Supports family-focused service and capacity planning |
| 20 | Understand special-request frequency | `total_of_special_requests` | Count bookings by recorded request count | Request-count distribution | Supports workload planning; categories are not present in this dataset |
| 21 | Find most requested room type | `reserved_room_type` | Count reservations by requested room type | Reserved room demand ranking | Informs room inventory planning |
| 22 | Measure room assignment differences | `reserved_room_type`, `assigned_room_type` | Count and share rows where the fields differ | Room-type difference count/share | Helps inspect upgrades, substitutions, and allocation processes |
| 23 | Compare room demand and assignments | `reserved_room_type`, `assigned_room_type` | Cross-tab reserved versus assigned types and compare counts | Demand and allocation matrix | Reveals patterns for operational follow-up, not service quality by itself |
| 24 | Identify highest-volume channel | `distribution_channel` | Count bookings by channel | Channel booking counts | Informs channel capacity and commercial review |
| 25 | Identify highest-volume market segment | `market_segment` | Count bookings by segment | Segment booking counts | Supports marketing and revenue segmentation |
| 26 | Compare channel cancellation rates | `distribution_channel`, `is_canceled` | Canceled / total bookings within each channel | Channel cancellation rates | Helps evaluate channel-specific booking behavior |
| 27 | Find month with highest demand | Arrival date fields | Count bookings by calendar month, retaining year | Peak month and monthly counts | Supports staffing and inventory planning |
| 28 | Compare quarterly performance | `arrival_quarter`, arrival date fields, status, ADR, nights | Compare booking, completed-stay, cancellation, and estimated-revenue totals by quarter | Quarterly volume and revenue estimates | Gives management a planning-level seasonal comparison |
| 29 | Compare weekend and weekday stay mix | `stays_in_weekend_nights`, `stays_in_week_nights` | Sum nights and divide by booking count; compare distributions | Weekend/weekday nights and per-booking averages | Helps schedule staffing and room operations |
| 30 | Surface resource-planning seasonality | Arrival date fields, hotel, status, room type, nights, requests | Compare monthly/quarterly volume, cancellations, stay lengths, and room mix | Seasonal demand profile | Supports staffing and inventory scenarios; does not forecast future demand |

## Interpretation cautions

- A higher count can reflect more bookings, while a higher rate reflects a greater within-group share. Review both where appropriate.
- The dataset has no customer identifier, booking timestamp, room capacity, or ledger revenue. Do not infer customer-level retention, booking-time trends, occupancy, or recognized revenue from absent fields.
- Segment and channel differences are descriptive associations, not causal effects.
