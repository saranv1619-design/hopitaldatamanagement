# Hotel booking analysis - sample data

Generated from `87,377` source rows. Replace the sample input and rerun the pipeline for updated findings.

## Dataset profile

- Observed size: **87,377 rows × 39 columns**.
- Source dtypes inferred from the supplied CSV:

| Column | dtype |
|---|---|
| `hotel` | `str` |
| `is_canceled` | `int64` |
| `lead_time` | `int64` |
| `arrival_date_year` | `int64` |
| `arrival_date_month` | `str` |
| `arrival_date_week_number` | `int64` |
| `arrival_date_day_of_month` | `int64` |
| `stays_in_weekend_nights` | `int64` |
| `stays_in_week_nights` | `int64` |
| `adults` | `int64` |
| `children` | `int64` |
| `babies` | `int64` |
| `meal` | `str` |
| `country` | `str` |
| `market_segment` | `str` |
| `distribution_channel` | `str` |
| `is_repeated_guest` | `int64` |
| `previous_cancellations` | `int64` |
| `previous_bookings_not_canceled` | `int64` |
| `reserved_room_type` | `str` |
| `assigned_room_type` | `str` |
| `booking_changes` | `int64` |
| `deposit_type` | `str` |
| `agent` | `float64` |
| `company` | `float64` |
| `days_in_waiting_list` | `int64` |
| `customer_type` | `str` |
| `adr` | `float64` |
| `required_car_parking_spaces` | `int64` |
| `total_of_special_requests` | `int64` |
| `reservation_status` | `str` |
| `reservation_status_date` | `str` |
| `arrival_date` | `str` |
| `arrival_year` | `int64` |
| `arrival_month` | `int64` |
| `arrival_month_name` | `str` |
| `arrival_quarter` | `int64` |
| `total_stay_nights` | `int64` |
| `total_guests` | `int64` |

## KPI snapshot

- Total bookings: **87,377**
- Completed bookings (reservation status `Check-Out`): **63,353**
- Canceled bookings (`is_canceled = 1`): **24,024**
- Cancellation rate: **27.49%**
- Average ADR (all rows with a recorded ADR): **106.35**
- Estimated room revenue from completed stays: **22,975,051.47**
- Repeat-guest booking share: **3.91%**

## Observed patterns

- **Booking volume:** City Hotel has the most bookings (53,428).
- **Hotel cancellation rate:** City Hotel has the highest rate among hotel groups (30.0%; 16,049/53,428).
- **Segment cancellations by count:** Online TA has 18,245 canceled bookings.
- **Channel cancellation rate:** Unknown has the highest rate among channel groups (80.0%; 4/5).
- **Deposit cancellation rate:** Non Refund has the highest rate among deposit groups (94.7%; 983/1,038).
- **Booking segment:** Online TA contributes the largest segment volume (51,616 bookings).
- **Distribution channel:** TA/TO has the highest booking volume (69,136).
- **Country:** PRT is the largest country group (27,886 bookings with a recorded country).
- **Arrival seasonality:** Aug has the largest monthly booking total (11,257) across the included years.

## Data quality and interpretation

- Exact duplicate rows detected: **0**. No rows are automatically removed.
- Missing values are retained; columns with missing data: **agent: 12,180, company: 82,122**.
- Consistency checks: `{'invalid_cancellation_flag': 0, 'invalid_repeat_guest_flag': 0, 'negative_lead_time': 0, 'negative_stays_in_weekend_nights': 0, 'negative_stays_in_week_nights': 0, 'negative_adults': 0, 'negative_children': 0, 'negative_babies': 0, 'negative_previous_cancellations': 0, 'negative_previous_bookings_not_canceled': 0, 'negative_booking_changes': 0, 'negative_days_in_waiting_list': 0, 'negative_required_car_parking_spaces': 0, 'negative_total_of_special_requests': 0, 'total_stay_nights_mismatch': 0, 'total_guests_mismatch': 0, 'cancellation_status_mismatch': 0, 'arrival_date_mismatch': 0, 'invalid_arrival_date': 0, 'negative_adr': 0}`.
- Cancellation totals follow `is_canceled`; no-shows contribute when the source flag is 1.
- Revenue is an estimate: `ADR × stay nights` for `Check-Out` rows with non-negative ADR. It is not a ledger measure and excludes taxes, fees, and other revenue.
- Repeat-guest share is booking-level (`is_repeated_guest`); no customer identifier is present to calculate unique-customer retention.
- Special requests are available only as a count per booking; the data does not identify request categories.
- Arrival-date charts use valid derived arrival dates. They exclude rows where the source year/month/day cannot form a valid calendar date.

## Management actions to evaluate

1. Review cancellation exposure by lead-time band, deposit type, hotel, and channel before changing confirmation or deposit policies.
2. Use the observed arrival-month and quarter demand profile to plan staffing, inventory, and room availability; validate against current operating data.
3. Compare room-type requests with assignments and investigate recurring mismatches alongside accessibility and upgrade policies.
4. Review completed-stay ADR and estimated room revenue by hotel and customer segment before setting pricing or marketing priorities.
5. Improve customer-level retention measurement by joining a governed customer key in future data, if available.
