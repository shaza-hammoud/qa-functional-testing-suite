# Requirements Traceability Matrix (RTM)

Links business requirements to manual test cases (`TC-001`–`TC-025`) and exact automated Python `unittest` methods in `automation/test_booking_validator.py`.

| Req ID | Requirement Summary | Manual Test Cases | Automated Test Verification | Coverage Status |
|---|---|---|---|---|
| `REQ-01` | Validate customer full name & email (manual) and contact phone format (automated) on registration | `TC-001`, `TC-002`, `TC-003`, `TC-004` | `test_valid_full_name_and_blank_rejected`, `test_valid_email_including_plus_subaddressing`, `test_invalid_emails_rejected`, `test_valid_and_invalid_phone_numbers` | Covered |
| `REQ-02` | Search trips by route & enforce chronological date ordering | `TC-005`, `TC-006`, `TC-007`, `TC-008` | `test_valid_date_window`, `test_inverted_date_window_raises` | Covered |
| `REQ-03` | Enforce valid seat counts (1..10) & reject overbooking | `TC-009`, `TC-010`, `TC-011`, `TC-012`, `TC-013`, `TC-014` | `test_reserve_within_capacity_and_boundaries`, `test_zero_or_over_limit_seats_rejected`, `test_overbooking_rejected` | Covered |
| `REQ-04` | Prevent duplicate active seat on the same trip & departure-time schedule conflicts across trips | `TC-015` | `test_duplicate_booking_same_trip_rejected`, `test_schedule_conflict_different_trip_same_departure_rejected`, `test_different_trip_different_departure_or_cancelled_allowed` | Covered |
| `REQ-05` | Calculate fare accurately with optional verified promo code | `TC-016`, `TC-017`, `TC-018` | `test_fare_calculation_no_promo`, `test_fare_with_promo`, `test_invalid_promo_and_bool_seats_rejected` | Covered |
| `REQ-06` | Enforce 24-hour cancellation lead time, reject post-departure cancellation & prevent double cancellation | `TC-019`, `TC-020`, `TC-021`, `TC-022` | `test_cancellation_eligible_before_24h_and_boundary`, `test_late_cancellation_penalty_applied`, `test_cancellation_after_departure_and_negative_amount_rejected`, `test_duplicate_cancellation_rejected` | Covered |
| `REQ-07` | Restrict post-trip evaluations to checked-in (`present`) passengers (`1..5` rating) | `TC-023`, `TC-024`, `TC-025` | `test_valid_evaluation_rating`, `test_unverified_attendance_blocked`, `test_invalid_rating_bounds_rejected` | Covered |
