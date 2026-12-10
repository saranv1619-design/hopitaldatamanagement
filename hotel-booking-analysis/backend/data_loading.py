from pathlib import Path

import pandas as pd


SOURCE_COLUMNS = (
    "hotel",
    "is_canceled",
    "lead_time",
    "arrival_date_year",
    "arrival_date_month",
    "arrival_date_week_number",
    "arrival_date_day_of_month",
    "stays_in_weekend_nights",
    "stays_in_week_nights",
    "adults",
    "children",
    "babies",
    "meal",
    "country",
    "market_segment",
    "distribution_channel",
    "is_repeated_guest",
    "previous_cancellations",
    "previous_bookings_not_canceled",
    "reserved_room_type",
    "assigned_room_type",
    "booking_changes",
    "deposit_type",
    "agent",
    "company",
    "days_in_waiting_list",
    "customer_type",
    "adr",
    "required_car_parking_spaces",
    "total_of_special_requests",
    "reservation_status",
    "reservation_status_date",
)

DERIVED_COLUMNS = (
    "arrival_date",
    "arrival_year",
    "arrival_month",
    "arrival_month_name",
    "arrival_quarter",
    "total_stay_nights",
    "total_guests",
)

EXPECTED_COLUMNS = SOURCE_COLUMNS + DERIVED_COLUMNS


def validate_columns(columns: list[str] | pd.Index) -> dict[str, list[str]]:
    """Return missing required and unrecognized column names."""
    normalized = [str(column).strip() for column in columns]
    missing = [column for column in SOURCE_COLUMNS if column not in normalized]
    unexpected = [column for column in normalized if column not in EXPECTED_COLUMNS]
    if len(set(normalized)) != len(normalized):
        raise ValueError("Dataset contains duplicate column names after trimming whitespace.")
    if missing:
        raise ValueError(
            "Dataset is missing required columns: " + ", ".join(missing)
        )
    return {"missing_derived": [column for column in DERIVED_COLUMNS if column not in normalized],
            "unexpected": unexpected}


def load_bookings(file_path: str | Path) -> tuple[pd.DataFrame, dict[str, list[str]]]:
    """Load a bookings CSV and validate its source columns."""
    path = Path(file_path)
    if not path.is_file():
        raise FileNotFoundError(f"Bookings CSV not found: {path}")
    frame = pd.read_csv(path, low_memory=False)
    frame.columns = [str(column).strip() for column in frame.columns]
    schema = validate_columns(frame.columns)
    return frame, schema
