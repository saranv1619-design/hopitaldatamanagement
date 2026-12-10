import pandas as pd


TEXT_COLUMNS = (
    "hotel",
    "arrival_date_month",
    "meal",
    "country",
    "market_segment",
    "distribution_channel",
    "reserved_room_type",
    "assigned_room_type",
    "deposit_type",
    "customer_type",
    "reservation_status",
)


def clean_bookings(frame: pd.DataFrame) -> pd.DataFrame:
    """Trim text fields and parse dates without imputing or removing rows."""
    cleaned = frame.copy()
    for column in TEXT_COLUMNS:
        if column in cleaned.columns:
            cleaned[column] = cleaned[column].astype("string").str.strip()
            cleaned[column] = cleaned[column].replace("", pd.NA)
    for column in ("arrival_date", "reservation_status_date"):
        if column in cleaned.columns:
            cleaned[column] = pd.to_datetime(cleaned[column], errors="coerce")
    return cleaned


def profile_data_quality(
    source: pd.DataFrame,
    cleaned: pd.DataFrame,
    schema: dict[str, list[str]],
) -> dict[str, object]:
    """Summarize missing data, duplicates, and core booking consistency checks."""
    missing = cleaned.isna().sum()
    numeric = lambda name: pd.to_numeric(source[name], errors="coerce")

    checks: dict[str, int] = {}
    if "is_canceled" in source:
        checks["invalid_cancellation_flag"] = int(
            (source["is_canceled"].notna() & ~numeric("is_canceled").isin([0, 1])).sum()
        )
    if "is_repeated_guest" in source:
        checks["invalid_repeat_guest_flag"] = int(
            (
                source["is_repeated_guest"].notna()
                & ~numeric("is_repeated_guest").isin([0, 1])
            ).sum()
        )
    for column in (
        "lead_time",
        "stays_in_weekend_nights",
        "stays_in_week_nights",
        "adults",
        "children",
        "babies",
        "previous_cancellations",
        "previous_bookings_not_canceled",
        "booking_changes",
        "days_in_waiting_list",
        "required_car_parking_spaces",
        "total_of_special_requests",
    ):
        if column in source:
            checks[f"negative_{column}"] = int(numeric(column).lt(0).sum())

    if {"stays_in_weekend_nights", "stays_in_week_nights", "total_stay_nights"}.issubset(source):
        checks["total_stay_nights_mismatch"] = int(
            numeric("total_stay_nights")
            .ne(
                numeric("stays_in_weekend_nights")
                + numeric("stays_in_week_nights")
            )
            .sum()
        )
    if {"adults", "children", "babies", "total_guests"}.issubset(source):
        checks["total_guests_mismatch"] = int(
            numeric("total_guests")
            .ne(numeric("adults") + numeric("children") + numeric("babies"))
            .sum()
        )
    if {"reservation_status", "is_canceled"}.issubset(source):
        status = source["reservation_status"].astype("string").str.strip()
        known_status = status.isin(["Canceled", "No-Show", "Check-Out"])
        canceled_status = status.isin(["Canceled", "No-Show"])
        cancellation_flag = numeric("is_canceled")
        canceled_flag = cancellation_flag.eq(1)
        checks["cancellation_status_mismatch"] = int(
            (
                known_status
                & cancellation_flag.isin([0, 1])
                & canceled_status.ne(canceled_flag)
            ).sum()
        )
    if {"arrival_date", "arrival_date_year", "arrival_date_month", "arrival_date_day_of_month"}.issubset(source):
        expected = build_arrival_date(source)
        provided = pd.to_datetime(source["arrival_date"], errors="coerce")
        has_provided_date = source["arrival_date"].notna()
        checks["arrival_date_mismatch"] = int(
            (has_provided_date & provided.ne(expected)).sum()
        )
        checks["invalid_arrival_date"] = int(expected.isna().sum())
    if "adr" in source:
        checks["negative_adr"] = int(numeric("adr").lt(0).sum())

    return {
        "rows": int(len(cleaned)),
        "columns": int(len(cleaned.columns)),
        "column_names": [str(column) for column in cleaned.columns],
        "source_dtypes": {
            str(column): str(dtype) for column, dtype in source.dtypes.items()
        },
        "dtypes": {str(column): str(dtype) for column, dtype in cleaned.dtypes.items()},
        "missing_values": {
            str(column): int(count) for column, count in missing.items() if count
        },
        "duplicate_rows": int(cleaned.duplicated().sum()),
        "schema": schema,
        "consistency_checks": checks,
    }


def build_arrival_date(frame: pd.DataFrame) -> pd.Series:
    """Build arrival dates from the source year, month name, and day columns."""
    month_names = {
        month.lower(): number
        for number, month in enumerate(
            (
                "January",
                "February",
                "March",
                "April",
                "May",
                "June",
                "July",
                "August",
                "September",
                "October",
                "November",
                "December",
            ),
            start=1,
        )
    }
    month = frame["arrival_date_month"].astype("string").str.strip().str.lower()
    month_number = month.map(month_names)
    return pd.to_datetime(
        {
            "year": pd.to_numeric(frame["arrival_date_year"], errors="coerce"),
            "month": month_number,
            "day": pd.to_numeric(frame["arrival_date_day_of_month"], errors="coerce"),
        },
        errors="coerce",
    )
