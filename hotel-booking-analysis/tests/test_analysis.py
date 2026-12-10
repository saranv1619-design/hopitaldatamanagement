import unittest

import pandas as pd

from backend.business_metrics import compute_business_metrics
from backend.data_cleaning import clean_bookings
from backend.data_loading import SOURCE_COLUMNS, validate_columns
from backend.data_transformation import add_analysis_fields
from backend.feature_engineering import add_booking_features
from backend.main import build_analysis


def sample_rows() -> pd.DataFrame:
    base = {
        "hotel": "City Hotel",
        "is_canceled": 0,
        "lead_time": 14,
        "arrival_date_year": 2024,
        "arrival_date_month": "January",
        "arrival_date_week_number": 1,
        "arrival_date_day_of_month": 3,
        "stays_in_weekend_nights": 1,
        "stays_in_week_nights": 1,
        "adults": 2,
        "children": 0,
        "babies": 0,
        "meal": "BB",
        "country": "GBR",
        "market_segment": "Direct",
        "distribution_channel": "Direct",
        "is_repeated_guest": 0,
        "previous_cancellations": 0,
        "previous_bookings_not_canceled": 0,
        "reserved_room_type": "A",
        "assigned_room_type": "A",
        "booking_changes": 0,
        "deposit_type": "No Deposit",
        "agent": None,
        "company": None,
        "days_in_waiting_list": 0,
        "customer_type": "Transient",
        "adr": 100.0,
        "required_car_parking_spaces": 0,
        "total_of_special_requests": 1,
        "reservation_status": "Check-Out",
        "reservation_status_date": "2024-01-05",
    }
    canceled = {
        **base,
        "is_canceled": 1,
        "reservation_status": "Canceled",
        "adr": 200.0,
        "arrival_date_day_of_month": 4,
    }
    no_show = {
        **base,
        "is_canceled": 1,
        "reservation_status": "No-Show",
        "adr": 150.0,
        "arrival_date_day_of_month": 5,
    }
    return pd.DataFrame([base, canceled, no_show], columns=SOURCE_COLUMNS)


class AnalysisTests(unittest.TestCase):
    def test_schema_requires_source_and_allows_derived_columns_to_be_built(self) -> None:
        schema = validate_columns(list(SOURCE_COLUMNS))
        self.assertEqual(len(schema["missing_derived"]), 7)
        with self.assertRaisesRegex(ValueError, "is_canceled"):
            validate_columns([column for column in SOURCE_COLUMNS if column != "is_canceled"])

    def test_features_and_metrics_use_completed_status_and_actual_rates(self) -> None:
        raw = sample_rows()
        cleaned = clean_bookings(raw)
        featured = add_booking_features(cleaned)
        transformed = add_analysis_fields(featured)
        metrics = compute_business_metrics(transformed)

        self.assertEqual(featured.loc[0, "arrival_date"].strftime("%Y-%m-%d"), "2024-01-03")
        self.assertEqual(featured.loc[0, "total_stay_nights"], 2)
        self.assertEqual(featured.loc[0, "total_guests"], 2)
        self.assertEqual(metrics["summary"]["total_bookings"], 3)
        self.assertEqual(metrics["summary"]["completed_bookings"], 1)
        self.assertEqual(metrics["summary"]["canceled_bookings"], 2)
        self.assertAlmostEqual(metrics["summary"]["cancellation_rate"], 2 / 3)
        self.assertAlmostEqual(metrics["summary"]["average_adr"], 150.0)
        self.assertAlmostEqual(metrics["summary"]["estimated_room_revenue"], 200.0)

    def test_missing_cancellation_flags_are_excluded_from_rate_denominator(self) -> None:
        raw = sample_rows()
        raw.loc[0, "is_canceled"] = pd.NA
        _, payload = build_analysis(raw)

        self.assertEqual(payload["metrics"]["summary"]["cancellation_flag_records"], 2)
        self.assertEqual(payload["metrics"]["summary"]["cancellation_rate"], 1.0)
        self.assertEqual(
            payload["metadata"]["quality"]["consistency_checks"][
                "cancellation_status_mismatch"
            ],
            0,
        )

    def test_invalid_repeat_guest_flags_are_excluded_from_share_denominator(self) -> None:
        raw = sample_rows()
        raw["is_repeated_guest"] = [1, 0, 2]
        _, payload = build_analysis(raw)

        summary = payload["metrics"]["summary"]
        self.assertEqual(summary["repeat_guest_bookings"], 1)
        self.assertEqual(summary["repeat_guest_observations"], 2)
        self.assertEqual(summary["repeat_guest_booking_share"], 0.5)
        self.assertEqual(
            payload["metadata"]["quality"]["consistency_checks"][
                "invalid_repeat_guest_flag"
            ],
            1,
        )

    def test_analysis_preserves_rows_and_reports_missing_values(self) -> None:
        raw = sample_rows()
        raw.loc[0, "country"] = None
        transformed, payload = build_analysis(raw)

        self.assertEqual(len(transformed), len(raw))
        self.assertEqual(payload["metadata"]["source_rows"], 3)
        self.assertEqual(payload["metadata"]["quality"]["missing_values"]["country"], 1)
        self.assertEqual(payload["metadata"]["quality"]["duplicate_rows"], 0)
        self.assertEqual(
            payload["metadata"]["quality"]["consistency_checks"][
                "cancellation_status_mismatch"
            ],
            0,
        )


if __name__ == "__main__":
    unittest.main()
