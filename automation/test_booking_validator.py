"""Automated functional and boundary unit tests mapped to the QA Test Plan."""

from datetime import date, datetime, timedelta
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))

from booking_validator import (  # noqa: E402
    calculate_total_fare,
    evaluate_cancellation,
    validate_cancellation_status,
    validate_customer_email,
    validate_customer_full_name,
    validate_customer_phone,
    validate_date_window,
    validate_evaluation_rating,
    validate_no_booking_conflict,
    validate_seat_request,
)


class TestBookingValidator(unittest.TestCase):
    def test_valid_full_name_and_blank_rejected(self) -> None:
        self.assertEqual(validate_customer_full_name("  Lina   Haddad "), "Lina Haddad")
        for bad_name in ("", "   "):
            with self.assertRaises(ValueError):
                validate_customer_full_name(bad_name)

    def test_valid_email_including_plus_subaddressing(self) -> None:
        self.assertEqual(validate_customer_email("  QA.Tester+booking@example.com  "), "qa.tester+booking@example.com")

    def test_invalid_emails_rejected(self) -> None:
        for bad in ("invalid-email", "user name@example.com", "", "   ", "missing@tld", "a..b@example.com", "user@-example.com"):
            with self.assertRaises(ValueError):
                validate_customer_email(bad)

    def test_valid_and_invalid_phone_numbers(self) -> None:
        self.assertEqual(validate_customer_phone("+855 12-345-678"), "+85512345678")
        self.assertEqual(validate_customer_phone(" (096) 555-0199 "), "0965550199")
        for bad_phone in ("", "   ", "12345", "abc-123-4567", "+1234567890123456"):
            with self.assertRaises(ValueError):
                validate_customer_phone(bad_phone)

    def test_valid_date_window(self) -> None:
        validate_date_window(date(2026, 12, 15), date(2026, 12, 20))
        validate_date_window(date(2026, 12, 15), date(2026, 12, 15))

    def test_inverted_date_window_raises(self) -> None:
        with self.assertRaises(ValueError):
            validate_date_window(date(2026, 12, 20), date(2026, 12, 15))

    def test_reserve_within_capacity_and_boundaries(self) -> None:
        self.assertEqual(validate_seat_request(1, 10), 9)
        self.assertEqual(validate_seat_request(10, 15), 5)
        self.assertEqual(validate_seat_request(2, 2), 0)

    def test_zero_or_over_limit_seats_rejected(self) -> None:
        with self.assertRaises(ValueError):
            validate_seat_request(0, 10)
        with self.assertRaises(ValueError):
            validate_seat_request(11, 20)
        with self.assertRaises(ValueError):
            validate_seat_request(True, 10)  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            validate_seat_request(1, -2)

    def test_overbooking_rejected(self) -> None:
        with self.assertRaises(ValueError):
            validate_seat_request(4, 3)

    def test_duplicate_booking_same_trip_rejected(self) -> None:
        existing = [{"trip_id": 5, "departure_at": datetime(2026, 12, 20, 8, 0), "status": "confirmed"}]
        with self.assertRaises(ValueError):
            validate_no_booking_conflict(5, datetime(2026, 12, 20, 8, 0), existing)

    def test_schedule_conflict_different_trip_same_departure_rejected(self) -> None:
        existing = [{"trip_id": 5, "departure_at": datetime(2026, 12, 20, 8, 0), "status": "confirmed"}]
        with self.assertRaises(ValueError):
            validate_no_booking_conflict(9, datetime(2026, 12, 20, 8, 0), existing)

    def test_different_trip_different_departure_or_cancelled_allowed(self) -> None:
        existing = [
            {"trip_id": 5, "departure_at": datetime(2026, 12, 20, 8, 0), "status": "confirmed"},
            {"trip_id": 6, "departure_at": datetime(2026, 12, 20, 14, 0), "status": "cancelled"},
        ]
        validate_no_booking_conflict(9, datetime(2026, 12, 20, 14, 0), existing)

    def test_fare_calculation_no_promo(self) -> None:
        self.assertEqual(calculate_total_fare(3, 14.50), 43.50)

    def test_fare_with_promo(self) -> None:
        self.assertEqual(calculate_total_fare(3, 20.00, "save10"), 54.00)

    def test_invalid_promo_and_bool_seats_rejected(self) -> None:
        with self.assertRaises(ValueError):
            calculate_total_fare(2, 20.00, "BADCODE99")
        with self.assertRaises(ValueError):
            calculate_total_fare(2, 20.00, 123)  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            calculate_total_fare(2, float("nan"))
        with self.assertRaises(ValueError):
            calculate_total_fare(True, 20.00)  # type: ignore[arg-type]

    def test_cancellation_eligible_before_24h_and_boundary(self) -> None:
        dep = datetime(2026, 12, 20, 10, 0, 0)
        # TC-019: strictly > 24h before departure (36h)
        early_36h = dep - timedelta(hours=36)
        res_early = evaluate_cancellation(dep, early_36h, 60.00)
        self.assertTrue(res_early["full_refund"])
        self.assertEqual(res_early["fee_usd"], 0.0)
        self.assertEqual(res_early["refund_usd"], 60.00)

        # TC-020: exact 24h boundary
        exact_24h = dep - timedelta(hours=24)
        res_boundary = evaluate_cancellation(dep, exact_24h, 60.00)
        self.assertTrue(res_boundary["full_refund"])
        self.assertEqual(res_boundary["fee_usd"], 0.0)
        self.assertEqual(res_boundary["refund_usd"], 60.00)

    def test_late_cancellation_penalty_applied(self) -> None:
        dep = datetime(2026, 12, 20, 10, 0, 0)
        late = dep - timedelta(hours=6)
        res = evaluate_cancellation(dep, late, 100.00)
        self.assertFalse(res["full_refund"])
        self.assertEqual(res["fee_usd"], 25.00)
        self.assertEqual(res["refund_usd"], 75.00)

    def test_cancellation_after_departure_and_negative_amount_rejected(self) -> None:
        dep = datetime(2026, 12, 20, 10, 0, 0)
        after = dep + timedelta(minutes=15)
        with self.assertRaises(ValueError):
            evaluate_cancellation(dep, after, 50.00)
        with self.assertRaises(ValueError):
            evaluate_cancellation(dep, dep - timedelta(hours=30), -10.00)

    def test_duplicate_cancellation_rejected(self) -> None:
        self.assertEqual(validate_cancellation_status("confirmed"), "cancelled")
        with self.assertRaises(ValueError):
            validate_cancellation_status("cancelled")

    def test_valid_evaluation_rating(self) -> None:
        self.assertEqual(validate_evaluation_rating(5, attended_present=True), 5)
        self.assertEqual(validate_evaluation_rating(1, attended_present=True), 1)

    def test_unverified_attendance_blocked(self) -> None:
        with self.assertRaises(PermissionError):
            validate_evaluation_rating(4, attended_present=False)
        with self.assertRaises(ValueError):
            validate_evaluation_rating(4, attended_present="absent")  # type: ignore[arg-type]

    def test_invalid_rating_bounds_rejected(self) -> None:
        for bad_rating in (0, 6, -1, True):
            with self.assertRaises(ValueError):
                validate_evaluation_rating(bad_rating, attended_present=True)  # type: ignore[arg-type]


if __name__ == "__main__":
    unittest.main()
