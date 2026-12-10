from collections.abc import Sequence

import pandas as pd


def _safe_ratio(numerator: float, denominator: float) -> float | None:
    if denominator == 0:
        return None
    return float(numerator / denominator)


def _records_by(
    frame: pd.DataFrame,
    dimensions: Sequence[str],
) -> list[dict[str, object]]:
    """Aggregate performance at the requested dimensions."""
    if frame.empty:
        return []

    group_fields = list(dimensions)
    data = frame.copy()
    data["_completed"] = data["reservation_status"].eq("Check-Out").astype(int)
    cancellation_flags = pd.to_numeric(data["is_canceled"], errors="coerce")
    data["_canceled"] = cancellation_flags.eq(1).astype(int)
    data["_cancellation_observed"] = cancellation_flags.isin([0, 1]).astype(int)
    repeat_flags = pd.to_numeric(data["is_repeated_guest"], errors="coerce")
    data["_repeat_guest"] = repeat_flags.eq(1).astype(int)
    data["_repeat_observed"] = repeat_flags.isin([0, 1]).astype(int)
    data["_adr"] = pd.to_numeric(data["adr"], errors="coerce")
    data["_adr_sum"] = data["_adr"].fillna(0)
    data["_adr_count"] = data["_adr"].notna().astype(int)
    data["_revenue"] = pd.to_numeric(
        data["estimated_room_revenue"], errors="coerce"
    ).fillna(0)
    data["_weekend_nights"] = pd.to_numeric(
        data["stays_in_weekend_nights"], errors="coerce"
    ).fillna(0)
    data["_weekday_nights"] = pd.to_numeric(
        data["stays_in_week_nights"], errors="coerce"
    ).fillna(0)

    grouped = (
        data.groupby(group_fields, dropna=False, observed=True, sort=True)
        .agg(
            bookings=("is_canceled", "size"),
            cancellations=("_canceled", "sum"),
            cancellation_observations=("_cancellation_observed", "sum"),
            repeat_guest_bookings=("_repeat_guest", "sum"),
            repeat_guest_observations=("_repeat_observed", "sum"),
            completed=("_completed", "sum"),
            adr_sum=("_adr_sum", "sum"),
            adr_count=("_adr_count", "sum"),
            estimated_room_revenue=("_revenue", "sum"),
            weekend_nights=("_weekend_nights", "sum"),
            weekday_nights=("_weekday_nights", "sum"),
        )
        .reset_index()
    )
    records: list[dict[str, object]] = []
    for row in grouped.to_dict(orient="records"):
        record: dict[str, object] = {}
        for field in group_fields:
            value = row[field]
            record[field] = None if pd.isna(value) else value.item() if hasattr(value, "item") else value
        bookings = int(row["bookings"])
        cancellations = int(row["cancellations"])
        cancellation_observations = int(row["cancellation_observations"])
        repeat_guest_bookings = int(row["repeat_guest_bookings"])
        repeat_guest_observations = int(row["repeat_guest_observations"])
        adr_sum = float(row["adr_sum"])
        adr_count = int(row["adr_count"])
        record.update(
            {
                "bookings": bookings,
                "cancellations": cancellations,
                "cancellation_observations": cancellation_observations,
                "repeat_guest_bookings": repeat_guest_bookings,
                "repeat_guest_observations": repeat_guest_observations,
                "repeat_guest_booking_share": _safe_ratio(
                    repeat_guest_bookings, repeat_guest_observations
                ),
                "completed": int(row["completed"]),
                "cancellation_rate": _safe_ratio(
                    cancellations, cancellation_observations
                ),
                "adr_sum": adr_sum,
                "adr_count": adr_count,
                "average_adr": _safe_ratio(adr_sum, adr_count),
                "estimated_room_revenue": float(row["estimated_room_revenue"]),
                "weekend_nights": int(row["weekend_nights"]),
                "weekday_nights": int(row["weekday_nights"]),
            }
        )
        records.append(record)
    return records


def _count_records(
    frame: pd.DataFrame,
    dimensions: Sequence[str],
    value_name: str,
) -> list[dict[str, object]]:
    if frame.empty:
        return []
    counts = (
        frame.groupby(list(dimensions), dropna=False, observed=True)
        .size()
        .rename(value_name)
        .reset_index()
    )
    return [
        {
            **{
                field: None if pd.isna(row[field]) else row[field].item() if hasattr(row[field], "item") else row[field]
                for field in dimensions
            },
            value_name: int(row[value_name]),
        }
        for row in counts.to_dict(orient="records")
    ]


def compute_business_metrics(frame: pd.DataFrame) -> dict[str, object]:
    """Calculate booking, revenue, customer, room, and channel KPIs."""
    bookings = int(len(frame))
    cancellation_flags = pd.to_numeric(frame["is_canceled"], errors="coerce")
    cancellations = int(cancellation_flags.eq(1).sum())
    cancellation_observations = int(cancellation_flags.isin([0, 1]).sum())
    completed = int(frame["reservation_status"].eq("Check-Out").sum())
    no_shows = int(frame["reservation_status"].eq("No-Show").sum())
    adr = pd.to_numeric(frame["adr"], errors="coerce")
    repeat_flags = pd.to_numeric(frame["is_repeated_guest"], errors="coerce")
    repeated = repeat_flags.eq(1)
    repeat_observations = int(repeat_flags.isin([0, 1]).sum())
    children = pd.to_numeric(frame["children"], errors="coerce").fillna(0)
    babies = pd.to_numeric(frame["babies"], errors="coerce").fillna(0)
    room_mismatch = frame["reserved_room_type"].ne(frame["assigned_room_type"])
    valid_adr = adr.dropna()
    revenue = pd.to_numeric(
        frame["estimated_room_revenue"], errors="coerce"
    ).fillna(0)
    total_adr = float(valid_adr.sum())
    adr_count = int(valid_adr.size)

    summary = {
        "total_bookings": bookings,
        "completed_bookings": completed,
        "canceled_bookings": cancellations,
        "cancellation_flag_records": cancellation_observations,
        "no_show_bookings": no_shows,
        "cancellation_rate": _safe_ratio(cancellations, cancellation_observations),
        "average_adr": _safe_ratio(total_adr, adr_count),
        "adr_records": adr_count,
        "estimated_room_revenue": float(revenue.sum()),
        "repeat_guest_bookings": int(repeated.sum()),
        "repeat_guest_observations": repeat_observations,
        "repeat_guest_booking_share": _safe_ratio(
            int(repeated.sum()), repeat_observations
        ),
        "total_booked_guests": int(
            pd.to_numeric(frame["total_guests"], errors="coerce").fillna(0).sum()
        ),
        "bookings_with_children_or_babies": int((children.add(babies).gt(0)).sum()),
        "children": int(children.sum()),
        "babies": int(babies.sum()),
        "room_type_changes": int(room_mismatch.sum()),
        "room_type_change_share": _safe_ratio(int(room_mismatch.sum()), bookings),
        "weekend_nights": int(
            pd.to_numeric(frame["stays_in_weekend_nights"], errors="coerce").fillna(0).sum()
        ),
        "weekday_nights": int(
            pd.to_numeric(frame["stays_in_week_nights"], errors="coerce").fillna(0).sum()
        ),
    }
    summary["weekend_nights_per_booking"] = _safe_ratio(
        summary["weekend_nights"], bookings
    )
    summary["weekday_nights_per_booking"] = _safe_ratio(
        summary["weekday_nights"], bookings
    )

    all_bookings = frame.assign(year=frame["arrival_year"])
    dated = all_bookings.loc[all_bookings["arrival_date"].notna()].copy()
    dated["month_label"] = dated["arrival_date"].dt.strftime("%b")

    def breakdown(data: pd.DataFrame, dimensions: Sequence[str]) -> list[dict[str, object]]:
        return _records_by(data, dimensions)

    def counts(data: pd.DataFrame, dimensions: Sequence[str], label: str) -> list[dict[str, object]]:
        return _count_records(data, dimensions, label)

    performance_dimensions = ["year", "hotel"]
    segment_dimensions = ["year", "hotel", "market_segment"]
    channel_dimensions = ["year", "hotel", "distribution_channel"]
    return {
        "summary": summary,
        "performance_by_year_hotel": breakdown(dated, performance_dimensions),
        "performance_by_year": breakdown(dated, ["year"]),
        "performance_by_hotel": breakdown(all_bookings, ["hotel"]),
        "performance_all": breakdown(frame.assign(scope="All"), ["scope"]),
        "monthly_trend": breakdown(dated, ["year", "month_label", "arrival_month", "hotel"]),
        "by_hotel": breakdown(all_bookings, ["year", "hotel"]),
        "by_market_segment": breakdown(all_bookings, segment_dimensions),
        "by_distribution_channel": breakdown(all_bookings, channel_dimensions),
        "by_customer_type": breakdown(all_bookings, ["year", "hotel", "customer_type"]),
        "by_deposit_type": breakdown(all_bookings, ["year", "hotel", "deposit_type"]),
        "by_lead_time": breakdown(all_bookings, ["year", "hotel", "lead_time_bucket"]),
        "by_country": breakdown(all_bookings, ["year", "hotel", "country"]),
        "by_reserved_room": breakdown(all_bookings, ["year", "hotel", "reserved_room_type"]),
        "by_assigned_room": breakdown(all_bookings, ["year", "hotel", "assigned_room_type"]),
        "by_room_allocation": counts(
            all_bookings, ["year", "hotel", "reserved_room_type", "assigned_room_type"], "bookings"
        ),
        "by_special_requests": counts(
            all_bookings, ["year", "hotel", "total_of_special_requests"], "bookings"
        ),
        "by_quarter": breakdown(all_bookings, ["year", "hotel", "arrival_quarter"]),
        "by_market_segment_cancellations": breakdown(all_bookings, segment_dimensions),
        "by_channel_cancellations": breakdown(all_bookings, channel_dimensions),
    }
