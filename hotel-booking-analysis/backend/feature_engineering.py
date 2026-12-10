import pandas as pd

from backend.data_cleaning import build_arrival_date


def add_booking_features(frame: pd.DataFrame) -> pd.DataFrame:
    """Derive calendar, stay, and party-size fields from source columns."""
    featured = frame.copy()
    arrival = build_arrival_date(featured)
    featured["arrival_date"] = arrival
    featured["arrival_year"] = arrival.dt.year.astype("Int64")
    featured["arrival_month"] = arrival.dt.month.astype("Int64")
    featured["arrival_month_name"] = arrival.dt.month_name()
    featured["arrival_quarter"] = arrival.dt.quarter.astype("Int64")
    featured["total_stay_nights"] = (
        pd.to_numeric(featured["stays_in_weekend_nights"], errors="coerce")
        + pd.to_numeric(featured["stays_in_week_nights"], errors="coerce")
    )
    featured["total_guests"] = (
        pd.to_numeric(featured["adults"], errors="coerce")
        + pd.to_numeric(featured["children"], errors="coerce")
        + pd.to_numeric(featured["babies"], errors="coerce")
    )
    return featured
