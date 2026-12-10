import json
from datetime import datetime
from pathlib import Path


def build_visualization_data(
    metrics: dict[str, object],
    quality: dict[str, object],
    exploration: dict[str, object],
) -> dict[str, object]:
    """Assemble data-quality facts and grouped metrics for the dashboard."""
    return {
        "metadata": {
            "title": "Hotel Management Booking Analysis",
            "generated_at": datetime.now().astimezone().isoformat(timespec="seconds"),
            "source_rows": quality["rows"],
            "source_columns": quality["column_names"],
            "dtypes": quality["source_dtypes"],
            "cleaned_dtypes": quality["dtypes"],
            "schema": quality["schema"],
            "quality": {
                "missing_values": quality["missing_values"],
                "duplicate_rows": quality["duplicate_rows"],
                "consistency_checks": quality["consistency_checks"],
            },
            "exploration": exploration,
        },
        "metrics": metrics,
    }


def write_visualization_data(data: dict[str, object], output_path: str | Path) -> Path:
    """Write dashboard JSON in UTF-8, rejecting non-standard NaN values."""
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as output:
        json.dump(data, output, ensure_ascii=False, indent=2, allow_nan=False)
        output.write("\n")
    return path
