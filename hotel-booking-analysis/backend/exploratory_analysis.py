import pandas as pd


def explore_bookings(frame: pd.DataFrame) -> dict[str, object]:
    """Produce compact dataset and arrival-period observations."""
    valid_arrivals = frame["arrival_date"].dropna()
    return {
        "first_arrival_date": (
            valid_arrivals.min().strftime("%Y-%m-%d") if not valid_arrivals.empty else None
        ),
        "last_arrival_date": (
            valid_arrivals.max().strftime("%Y-%m-%d") if not valid_arrivals.empty else None
        ),
        "hotel_values": sorted(
            frame["hotel"].dropna().astype(str).unique().tolist()
        ),
        "arrival_years": sorted(
            int(year) for year in frame["arrival_year"].dropna().unique()
        ),
        "reservation_status_counts": {
            str(status): int(count)
            for status, count in frame["reservation_status"]
            .value_counts(dropna=False)
            .items()
        },
        "market_segment_values": sorted(
            frame["market_segment"].dropna().astype(str).unique().tolist()
        ),
        "distribution_channel_values": sorted(
            frame["distribution_channel"].dropna().astype(str).unique().tolist()
        ),
    }
