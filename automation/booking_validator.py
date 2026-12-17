"""
Functional validation helpers for the QA Functional Testing Suite.
Implements deterministic input, capacity, conflict, pricing, cancellation, and rating rules.
"""

from __future__ import annotations

from datetime import date, datetime
import math
import re
from typing import Dict, Iterable, Optional


EMAIL_PATTERN = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
PHONE_PATTERN = re.compile(r"^\+?[0-9]{7,15}$")

PROMO_RATES: Dict[str, float] = {
    "SAVE10": 0.10,
    "WELCOME15": 0.15,
}


def _require_strict_int(value: object, field_name: str) -> int:
    if not isinstance(value, int) or isinstance(value, bool):
        raise ValueError(f"{field_name} must be an integer (not bool).")
    return value


def validate_customer_full_name(full_name: str) -> str:
    """Reject empty or whitespace-only customer full names and normalize internal spaces."""
    if not isinstance(full_name, str):
        raise ValueError("Full name must be a non-empty string.")
    cleaned = " ".join(full_name.split())
    if not cleaned:
        raise ValueError("Full name must not be blank.")
    return cleaned


def validate_customer_email(email: str) -> str:
    """Validate email format, trimming outer whitespace, allowing '+' sub-addressing, and rejecting internal whitespace."""
    if not isinstance(email, str):
        raise ValueError("Email must be a non-empty string.")
    cleaned = email.strip()
    if not cleaned or any(ch.isspace() for ch in cleaned):
        raise ValueError("Email must not be blank or contain whitespace.")
    if ".." in cleaned or not EMAIL_PATTERN.match(cleaned):
        raise ValueError(f"Invalid email format: {email!r}")
    domain = cleaned.split("@", 1)[1]
    if any(label.startswith("-") or label.endswith("-") for label in domain.split(".")):
        raise ValueError(f"Invalid email format: {email!r}")
    return cleaned.lower()


def validate_customer_phone(phone: str) -> str:
    """Validate and normalize customer contact phone numbers (optional leading '+', 7..15 digits)."""
    if not isinstance(phone, str):
        raise ValueError("Phone number must be a non-empty string.")
    normalized = re.sub(r"[\s\-()]+", "", phone.strip())
    if not PHONE_PATTERN.match(normalized):
        raise ValueError(f"Invalid phone format: {phone!r}")
    return normalized


def validate_date_window(start_date: date, end_date: date) -> None:
    """Ensure search end_date is not earlier than start_date."""
    if end_date < start_date:
        raise ValueError("End date must not be earlier than start date.")


def validate_seat_request(requested_seats: int, remaining_seats: int, max_per_booking: int = 10) -> int:
    """Validate strict integer seat counts [1..max_per_booking] and non-negative remaining capacity."""
    req = _require_strict_int(requested_seats, "requested_seats")
    rem = _require_strict_int(remaining_seats, "remaining_seats")
    cap = _require_strict_int(max_per_booking, "max_per_booking")

    if rem < 0:
        raise ValueError("Remaining seats must not be negative.")
    if cap < 1:
        raise ValueError("max_per_booking must be at least 1.")
    if req < 1:
        raise ValueError("Requested seats must be at least 1.")
    if req > cap:
        raise ValueError(f"Cannot reserve more than {cap} seats per booking.")
    if req > rem:
        raise ValueError(f"Insufficient seats: requested {req}, available {rem}.")
    return rem - req


def calculate_total_fare(seats: int, unit_fare_usd: float, promo_code: Optional[str] = None) -> float:
    """Calculate total fare with optional verified promo discount rounded to 2 decimals."""
    seat_count = _require_strict_int(seats, "seats")
    if isinstance(unit_fare_usd, bool) or not isinstance(unit_fare_usd, (int, float)) or not math.isfinite(unit_fare_usd):
        raise ValueError("unit_fare_usd must be a finite numeric value.")
    if seat_count < 1 or unit_fare_usd < 0:
        raise ValueError("Seats must be >= 1 and unit fare must be non-negative.")

    subtotal = seat_count * unit_fare_usd
    if promo_code is not None and not isinstance(promo_code, str):
        raise ValueError("promo_code must be a string.")
    if promo_code:
        normalized = promo_code.strip().upper()
        if normalized not in PROMO_RATES:
            raise ValueError(f"Unknown promo code: {promo_code!r}")
        discount = subtotal * PROMO_RATES[normalized]
        return round(subtotal - discount, 2)

    return round(subtotal, 2)


def validate_cancellation_status(current_status: str) -> str:
    """Prevent re-cancelling an already-cancelled reservation (idempotency guard)."""
    normalized = current_status.strip().lower() if isinstance(current_status, str) else ""
    if normalized == "cancelled":
        raise ValueError("Reservation is already cancelled.")
    if normalized != "confirmed":
        raise ValueError(f"Unsupported reservation status for cancellation: {current_status!r}")
    return "cancelled"


def evaluate_cancellation(departure_at: datetime, cancelled_at: datetime, amount_paid: float) -> Dict[str, float | bool]:
    """
    Evaluate refund eligibility based on a 24-hour lead time rule:
    - >= 24h before departure: 100% refund, fee = 0.0
    - < 24h before departure: 25% cancellation fee, 75% refund
    """
    if (
        isinstance(amount_paid, bool)
        or not isinstance(amount_paid, (int, float))
        or not math.isfinite(amount_paid)
        or amount_paid < 0
    ):
        raise ValueError("amount_paid must be a finite non-negative numeric value.")
    hours_before = (departure_at - cancelled_at).total_seconds() / 3600.0
    if hours_before < 0:
        raise ValueError("Cannot cancel a trip after departure.")
    if hours_before >= 24.0:
        return {"full_refund": True, "fee_usd": 0.0, "refund_usd": round(float(amount_paid), 2)}

    fee = round(float(amount_paid) * 0.25, 2)
    refund = round(float(amount_paid) - fee, 2)
    return {"full_refund": False, "fee_usd": fee, "refund_usd": refund}


def validate_no_booking_conflict(
    target_trip_id: int,
    target_departure_at: datetime,
    existing_bookings: Iterable[Dict[str, object]],
) -> None:
    """
    Prevent a customer from:
    1) Holding two confirmed seats on the same trip, or
    2) Holding confirmed seats on two different trips departing at the exact same date & time.
    """
    for booking in existing_bookings:
        if booking.get("status", "confirmed") != "confirmed":
            continue
        if booking.get("trip_id") == target_trip_id:
            raise ValueError(f"Duplicate booking: customer already holds a confirmed seat on trip #{target_trip_id}.")
        if booking.get("departure_at") == target_departure_at:
            raise ValueError(
                f"Schedule conflict: customer already holds a confirmed seat on trip #{booking.get('trip_id')} "
                f"departing at {target_departure_at.isoformat(sep=' ')}."
            )


def validate_evaluation_rating(rating: int, attended_present: bool) -> int:
    """Verify passenger attended as 'present' and rating falls inside [1..5]."""
    if not isinstance(attended_present, bool):
        raise ValueError("attended_present must be a boolean.")
    if not attended_present:
        raise PermissionError("Only passengers verified as present may evaluate this trip.")
    score = _require_strict_int(rating, "rating")
    if score < 1 or score > 5:
        raise ValueError("Rating must be an integer between 1 and 5.")
    return score
