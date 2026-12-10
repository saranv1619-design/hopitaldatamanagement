import argparse
from collections.abc import Sequence
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.backends.backend_pdf import PdfPages

from backend.business_metrics import compute_business_metrics
from backend.data_cleaning import clean_bookings, profile_data_quality
from backend.data_loading import load_bookings
from backend.data_transformation import add_analysis_fields
from backend.exploratory_analysis import explore_bookings
from backend.feature_engineering import add_booking_features
from backend.visualization_data import build_visualization_data, write_visualization_data


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_INPUT = ROOT / "dataset" / "hotel_bookings_filtered.csv"


def build_analysis(
    frame: pd.DataFrame,
    schema: dict[str, list[str]] | None = None,
) -> tuple[pd.DataFrame, dict[str, object]]:
    """Clean, validate, transform, and analyze an in-memory bookings table."""
    schema_report = schema or {
        "missing_derived": [],
        "unexpected": [],
    }
    cleaned = clean_bookings(frame)
    quality = profile_data_quality(frame, cleaned, schema_report)
    featured = add_booking_features(cleaned)
    transformed = add_analysis_fields(featured)
    metrics = compute_business_metrics(transformed)
    exploration = explore_bookings(transformed)
    payload = build_visualization_data(metrics, quality, exploration)
    return transformed, payload


def _format_number(value: object, digits: int = 0) -> str:
    if value is None:
        return "Not available"
    return f"{float(value):,.{digits}f}"


def _format_percent(value: float | None) -> str:
    return "Not available" if value is None else f"{value:.2%}"


def write_insights_summary(payload: dict[str, Any], output_path: Path) -> Path:
    """Write a data-driven report using only calculated dataset values."""
    metrics = payload["metrics"]
    summary = metrics["summary"]
    hotel_rows = metrics["by_hotel"]
    month_rows = metrics["monthly_trend"]
    segment_rows = metrics["by_market_segment"]
    channel_rows = metrics["by_distribution_channel"]
    country_rows = metrics["by_country"]
    deposit_rows = metrics["by_deposit_type"]
    quality = payload["metadata"]["quality"]

    def aggregate(
        rows: list[dict[str, Any]], field: str
    ) -> list[dict[str, Any]]:
        totals: dict[str, dict[str, Any]] = {}
        for row in rows:
            label = row.get(field)
            if label is None:
                continue
            item = totals.setdefault(
                str(label),
                {
                    "label": str(label),
                    "bookings": 0,
                    "cancellations": 0,
                    "cancellation_observations": 0,
                },
            )
            item["bookings"] += int(row["bookings"])
            item["cancellations"] += int(row["cancellations"])
            item["cancellation_observations"] += int(
                row["cancellation_observations"]
            )
        for item in totals.values():
            item["cancellation_rate"] = (
                item["cancellations"] / item["cancellation_observations"]
                if item["cancellation_observations"]
                else None
            )
        return list(totals.values())

    def highest(
        rows: list[dict[str, Any]], measure: str
    ) -> dict[str, Any] | None:
        return max(rows, key=lambda row: row[measure]) if rows else None

    hotel_totals = aggregate(hotel_rows, "hotel")
    segment_totals = aggregate(segment_rows, "market_segment")
    channel_totals = aggregate(channel_rows, "distribution_channel")
    country_totals = aggregate(country_rows, "country")
    deposit_totals = aggregate(deposit_rows, "deposit_type")
    top_hotel = highest(hotel_totals, "bookings")
    top_segment = highest(segment_totals, "bookings")
    top_channel = highest(channel_totals, "bookings")
    top_country = highest(country_totals, "bookings")
    highest_cancellation_hotel = highest(
        [row for row in hotel_totals if row["bookings"] > 0],
        "cancellation_rate",
    )
    highest_cancel_segment = highest(
        [row for row in segment_totals if row["bookings"] > 0],
        "cancellations",
    )
    highest_cancel_channel = highest(
        [row for row in channel_totals if row["bookings"] > 0],
        "cancellation_rate",
    )
    highest_cancel_deposit = highest(
        [row for row in deposit_totals if row["bookings"] > 0],
        "cancellation_rate",
    )

    month_totals: dict[str, int] = {}
    for row in month_rows:
        label = str(row.get("month_label") or "Unknown")
        month_totals[label] = month_totals.get(label, 0) + int(row["bookings"])
    peak_month = (
        max(month_totals.items(), key=lambda item: item[1]) if month_totals else None
    )

    missing_values = quality["missing_values"]
    lines = [
        "# Hotel booking analysis - sample data",
        "",
        f"Generated from `{payload['metadata']['source_rows']:,}` source rows. "
        "Replace the sample input and rerun the pipeline for updated findings.",
        "",
        "## Dataset profile",
        "",
        f"- Observed size: **{payload['metadata']['source_rows']:,} rows × "
        f"{len(payload['metadata']['source_columns'])} columns**.",
        "- Source dtypes inferred from the supplied CSV:",
        "",
        "| Column | dtype |",
        "|---|---|",
        *[
            f"| `{column}` | `{dtype}` |"
            for column, dtype in payload["metadata"]["dtypes"].items()
        ],
        "",
        "## KPI snapshot",
        "",
        f"- Total bookings: **{summary['total_bookings']:,}**",
        f"- Completed bookings (reservation status `Check-Out`): **{summary['completed_bookings']:,}**",
        f"- Canceled bookings (`is_canceled = 1`): **{summary['canceled_bookings']:,}**",
        f"- Cancellation rate: **{_format_percent(summary['cancellation_rate'])}**",
        f"- Average ADR (all rows with a recorded ADR): **{_format_number(summary['average_adr'], 2)}**",
        f"- Estimated room revenue from completed stays: **{_format_number(summary['estimated_room_revenue'], 2)}**",
        f"- Repeat-guest booking share: **{_format_percent(summary['repeat_guest_booking_share'])}**",
        "",
        "## Observed patterns",
        "",
    ]
    if top_hotel:
        lines.append(
            f"- **Booking volume:** {top_hotel['label']} has the most bookings "
            f"({top_hotel['bookings']:,})."
        )
    if highest_cancellation_hotel:
        lines.append(
            f"- **Hotel cancellation rate:** {highest_cancellation_hotel['label']} "
            f"has the highest rate among hotel groups "
            f"({highest_cancellation_hotel['cancellation_rate']:.1%}; "
            f"{highest_cancellation_hotel['cancellations']:,}/"
            f"{highest_cancellation_hotel['bookings']:,})."
        )
    if highest_cancel_segment:
        lines.append(
            f"- **Segment cancellations by count:** {highest_cancel_segment['label']} "
            f"has {highest_cancel_segment['cancellations']:,} canceled bookings."
        )
    if highest_cancel_channel:
        lines.append(
            f"- **Channel cancellation rate:** {highest_cancel_channel['label']} "
            f"has the highest rate among channel groups "
            f"({highest_cancel_channel['cancellation_rate']:.1%}; "
            f"{highest_cancel_channel['cancellations']:,}/"
            f"{highest_cancel_channel['cancellation_observations']:,})."
        )
    if highest_cancel_deposit:
        lines.append(
            f"- **Deposit cancellation rate:** {highest_cancel_deposit['label']} "
            f"has the highest rate among deposit groups "
            f"({highest_cancel_deposit['cancellation_rate']:.1%}; "
            f"{highest_cancel_deposit['cancellations']:,}/"
            f"{highest_cancel_deposit['cancellation_observations']:,})."
        )
    if top_segment:
        lines.append(
            f"- **Booking segment:** {top_segment['label']} contributes the "
            f"largest segment volume ({top_segment['bookings']:,} bookings)."
        )
    if top_channel:
        lines.append(
            f"- **Distribution channel:** {top_channel['label']} "
            f"has the highest booking volume ({top_channel['bookings']:,})."
        )
    if top_country:
        lines.append(
            f"- **Country:** {top_country['label']} is the largest country group "
            f"({top_country['bookings']:,} bookings with a recorded country)."
        )
    if peak_month:
        lines.append(
            f"- **Arrival seasonality:** {peak_month[0]} has the largest monthly "
            f"booking total ({peak_month[1]:,}) across the included years."
        )
    lines.extend(
        [
            "",
            "## Data quality and interpretation",
            "",
            f"- Exact duplicate rows detected: **{quality['duplicate_rows']:,}**. "
            "No rows are automatically removed.",
            f"- Missing values are retained; columns with missing data: "
            f"**{', '.join(f'{column}: {count:,}' for column, count in missing_values.items()) if missing_values else 'none'}**.",
            f"- Consistency checks: `{quality['consistency_checks']}`.",
            "- Cancellation totals follow `is_canceled`; no-shows contribute when the source flag is 1.",
            "- Revenue is an estimate: `ADR × stay nights` for `Check-Out` rows with non-negative ADR. "
            "It is not a ledger measure and excludes taxes, fees, and other revenue.",
            "- Repeat-guest share is booking-level (`is_repeated_guest`); no customer identifier "
            "is present to calculate unique-customer retention.",
            "- Special requests are available only as a count per booking; the data does not "
            "identify request categories.",
            "- Arrival-date charts use valid derived arrival dates. They exclude rows where "
            "the source year/month/day cannot form a valid calendar date.",
            "",
            "## Management actions to evaluate",
            "",
            "1. Review cancellation exposure by lead-time band, deposit type, hotel, and channel "
            "before changing confirmation or deposit policies.",
            "2. Use the observed arrival-month and quarter demand profile to plan staffing, "
            "inventory, and room availability; validate against current operating data.",
            "3. Compare room-type requests with assignments and investigate recurring mismatches "
            "alongside accessibility and upgrade policies.",
            "4. Review completed-stay ADR and estimated room revenue by hotel and customer segment "
            "before setting pricing or marketing priorities.",
            "5. Improve customer-level retention measurement by joining a governed customer key "
            "in future data, if available.",
            "",
        ]
    )
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text("\n".join(lines), encoding="utf-8")
    return output_path


def write_pdf_report(payload: dict[str, Any], output_path: Path) -> Path:
    """Render a concise PDF report with actual KPIs and monthly booking data."""
    metrics = payload["metrics"]
    summary = metrics["summary"]
    monthly = metrics["monthly_trend"]
    quality = payload["metadata"]["quality"]
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with PdfPages(output_path) as pdf:
        figure = plt.figure(figsize=(11.7, 8.3))
        figure.suptitle("Hotel Management Booking Analysis", fontsize=20, y=0.96)
        figure.text(
            0.08,
            0.88,
            f"Source rows: {payload['metadata']['source_rows']:,}  |  "
            f"Monthly trend groups: {len(monthly):,}",
            fontsize=10,
        )
        kpis = [
            ("Total bookings", f"{summary['total_bookings']:,}"),
            ("Completed", f"{summary['completed_bookings']:,}"),
            ("Canceled", f"{summary['canceled_bookings']:,}"),
            (
                "Cancellation rate",
                _format_percent(summary["cancellation_rate"]),
            ),
            (
                "Average ADR",
                "N/A" if summary["average_adr"] is None else f"{summary['average_adr']:.2f}",
            ),
            (
                "Estimated room revenue",
                f"{summary['estimated_room_revenue']:,.2f}",
            ),
        ]
        for index, (label, value) in enumerate(kpis):
            column = index % 3
            row = index // 3
            x = 0.08 + column * 0.30
            y = 0.73 - row * 0.17
            figure.text(x, y, label, fontsize=11, color="#475569")
            figure.text(x, y - 0.06, value, fontsize=16, weight="bold", color="#12263a")

        axes = figure.add_axes([0.10, 0.12, 0.82, 0.26])
        hotel_rows = metrics["by_hotel"]
        hotel_totals: dict[str, int] = {}
        for row in hotel_rows:
            hotel = str(row.get("hotel") or "Unknown")
            hotel_totals[hotel] = hotel_totals.get(hotel, 0) + int(row["bookings"])
        if hotel_totals:
            names, values = zip(*sorted(hotel_totals.items(), key=lambda item: item[1]))
            axes.barh(names, values, color="#168f86")
            axes.set_xlabel("Bookings")
            axes.set_title("Bookings by hotel")
        else:
            axes.text(0.5, 0.5, "No hotel rows available", ha="center", va="center")
            axes.set_axis_off()
        figure.text(
            0.08,
            0.06,
            f"Exact duplicate rows: {quality['duplicate_rows']:,}. "
            "Revenue estimates use ADR × nights for completed stays only.",
            fontsize=8,
            color="#475569",
        )
        pdf.savefig(figure, bbox_inches="tight")
        plt.close(figure)

        figure, axes = plt.subplots(figsize=(11.7, 8.3))
        monthly_totals: dict[tuple[int, int, str], int] = {}
        for row in monthly:
            key = (
                int(row["year"]),
                int(row["arrival_month"]),
                str(row["month_label"]),
            )
            monthly_totals[key] = monthly_totals.get(key, 0) + int(row["bookings"])
        if monthly_totals:
            ordered = sorted(monthly_totals.items())
            labels = [f"{year}-{month:02d}" for (year, month, _), _ in ordered]
            values = [value for _, value in ordered]
            axes.plot(labels, values, color="#168f86", linewidth=2)
            axes.set_title("Bookings by arrival month")
            axes.set_ylabel("Bookings")
            axes.tick_params(axis="x", rotation=60)
            axes.grid(axis="y", alpha=0.2)
        else:
            axes.text(0.5, 0.5, "No valid arrival dates to chart", ha="center", va="center")
            axes.set_axis_off()
        figure.tight_layout()
        pdf.savefig(figure, bbox_inches="tight")
        plt.close(figure)
    return output_path


def run_pipeline(
    input_path: str | Path = DEFAULT_INPUT,
    output_dir: str | Path | None = None,
) -> dict[str, object]:
    """Run the full pipeline and persist processed data, dashboard JSON, and reports."""
    source, schema = load_bookings(input_path)
    cleaned, payload = build_analysis(source, schema)
    processed_dir = Path(output_dir) if output_dir else ROOT / "dataset" / "processed"
    processed_dir.mkdir(parents=True, exist_ok=True)

    cleaned_path = processed_dir / "bookings_cleaned.csv"
    cleaned.to_csv(cleaned_path, index=False, date_format="%Y-%m-%d")
    analysis_path = processed_dir / "analysis_summary.json"
    dashboard_path = ROOT / "frontend" / "assets" / "dashboard_data.json"
    with analysis_path.open("w", encoding="utf-8", newline="\n") as output:
        import json

        json.dump(payload, output, ensure_ascii=False, indent=2, allow_nan=False)
        output.write("\n")
    write_visualization_data(payload, dashboard_path)
    write_insights_summary(payload, ROOT / "reports" / "insights_summary.md")
    write_pdf_report(payload, ROOT / "reports" / "hotel_analysis_report.pdf")
    payload["outputs"] = {
        "processed_csv": str(cleaned_path),
        "analysis_json": str(analysis_path),
        "dashboard_json": str(dashboard_path),
        "insights_report": str(ROOT / "reports" / "insights_summary.md"),
        "pdf_report": str(ROOT / "reports" / "hotel_analysis_report.pdf"),
    }
    return payload


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Analyze hotel booking data.")
    parser.add_argument(
        "--input",
        type=Path,
        default=DEFAULT_INPUT,
        help="Path to the source bookings CSV.",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=None,
        help="Processed data output directory (default: dataset/processed).",
    )
    arguments = parser.parse_args(argv)
    payload = run_pipeline(arguments.input, arguments.output_dir)
    summary = payload["metrics"]["summary"]
    print(f"Analyzed {payload['metadata']['source_rows']:,} bookings.")
    print(f"Cancellation rate: {_format_percent(summary['cancellation_rate'])}")
    print(f"Dashboard data: {payload['outputs']['dashboard_json']}")
    print(f"PDF report: {payload['outputs']['pdf_report']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
