import pandas as pd


def add_analysis_fields(frame: pd.DataFrame) -> pd.DataFrame:
    """Add transparent revenue and lead-time measures for analysis."""
    transformed = frame.copy()
    completed = transformed["reservation_status"].eq("Check-Out")
    adr = pd.to_numeric(transformed["adr"], errors="coerce")
    nights = pd.to_numeric(transformed["total_stay_nights"], errors="coerce")
    valid_rate = adr.ge(0) & adr.notna()
    transformed["estimated_room_revenue"] = (adr * nights).where(
        completed & valid_rate, 0.0
    )

    lead_time = pd.to_numeric(transformed["lead_time"], errors="coerce")
    transformed["lead_time_bucket"] = pd.cut(
        lead_time,
        bins=[-1, 7, 30, 90, 180, 365, float("inf")],
        labels=["0-7 days", "8-30 days", "31-90 days", "91-180 days", "181-365 days", "366+ days"],
    ).astype("string")
    return transformed
