# Sample Defect Reports (`BUG-001`–`BUG-006`)

---

### `BUG-001`: Simultaneous bookings can overbook final remaining seat
- **Severity:** Critical | **Priority:** P1
- **Environment:** Staging Portal v1.4 · PHP 8.2 / MySQL 8
- **Preconditions:** Trip `TRP-204` has exactly `1` remaining seat.
- **Steps to Reproduce:**
  1. Open `/trips/204` (Route `TRP-204`) in two separate customer browser sessions (Session A & Session B).
  2. In both sessions, select `1` seat and click **Confirm Reservation** concurrently.
- **Actual Result:** Both requests pass the preliminary seat check before either commits, creating two confirmed reservations and `-1` remaining seats.
- **Expected Result:** Only the first committed transaction should succeed; the second request should receive an insufficient-seats message.
- **Root Cause Hint:** Seat-availability read is not wrapped in a database transaction (`SELECT ... FOR UPDATE`).

---

### `BUG-002`: Cancelling an already-cancelled reservation increments seat inventory twice
- **Severity:** High | **Priority:** P2
- **Environment:** Staging Portal v1.4 · PHP 8.2 / MySQL 8
- **Preconditions:** Reservation `#412` (`1` seat) is currently `confirmed` on an active scheduled trip.
- **Steps to Reproduce:**
  1. Cancel Reservation `#412` (`1` seat) via `PATCH /reservations/412/cancel`.
  2. Repeat the same `PATCH /reservations/412/cancel` request (e.g., browser back/refresh or API retry).
- **Actual Result:** Remaining seats increase by `+2` instead of staying `+1`.
- **Expected Result:** Second cancellation request must be rejected with `"Reservation already cancelled"` and zero change to remaining seats.
- **Root Cause Hint:** Cancellation handler does not lock the reservation row or guard against `status === 'cancelled'` before releasing seat capacity.

---

### `BUG-003`: Promo discount calculates percentage off a single seat instead of total fare
- **Severity:** High | **Priority:** P2
- **Environment:** Staging Portal v1.4 · PHP 8.2 / MySQL 8
- **Preconditions:** Promo code `SAVE10` (`10%` off total booking) is active and trip fare is `$20.00` per seat.
- **Steps to Reproduce:**
  1. Select a `$20.00` trip and set `seats_reserved = 3` (subtotal `$60.00`).
  2. Enter valid code `SAVE10` (`10%` off).
- **Actual Result:** Discount displays as `$2.00` (total `$58.00`) instead of `10%` of `$60.00`.
- **Expected Result:** Discount should be `$6.00`, making the final total `$54.00`.
- **Root Cause Hint:** Discount calculation multiplies `promo_rate` by unit `fare_usd` instead of `(seats * fare_usd)`.

---

### `BUG-004`: Inverted travel search dates return empty table with HTTP 200 instead of validation message
- **Severity:** Medium | **Priority:** P3
- **Environment:** Staging Portal v1.4 · PHP 8.2 / MySQL 8
- **Preconditions:** User is on the Trip Search page with scheduled trips available in December 2026.
- **Steps to Reproduce:**
  1. On Trip Search page, enter `start_date = 2026-12-25` and `end_date = 2026-12-10`.
  2. Click **Search**.
- **Actual Result:** Page shows `"No trips found"` without informing the user that the date range is reversed.
- **Expected Result:** Form validation highlights `end_date` with `"End date must not be earlier than start date."`
- **Root Cause Hint:** Search controller queries `BETWEEN start_date AND end_date` directly without validating `end_date >= start_date`.

---

### `BUG-005`: Passenger marked `absent` can still access evaluation form via direct URL
- **Severity:** Medium | **Priority:** P2
- **Environment:** Staging Portal v1.4 · PHP 8.2 / MySQL 8
- **Preconditions:** Trip `TRP-108` is `completed` and Customer has a `confirmed` reservation marked `absent`.
- **Steps to Reproduce:**
  1. Customer confirms reservation on Trip `TRP-108` and is checked in as `absent`.
  2. After trip completion, navigate directly to `/trips/108/evaluations` and submit rating `1`.
- **Actual Result:** Rating saves successfully despite UI hiding the review button.
- **Expected Result:** Server-side controller/service must reject evaluations unless attendance equals `present`.
- **Root Cause Hint:** Evaluation submission checks only UI visibility or reservation existence without verifying `attendances.check_in_status = 'present'` on the server.

---

### `BUG-006`: Email validation rejects valid `+` sub-addressing tags
- **Severity:** Low | **Priority:** P4
- **Environment:** Staging Portal v1.4 · PHP 8.2 / MySQL 8
- **Preconditions:** Customer registration form is open.
- **Steps to Reproduce:** Attempt registration using `qa.tester+booking@example.com`.
- **Actual Result:** Client regex flags `+` as an invalid character.
- **Expected Result:** Standard RFC-compliant sub-addressing (`+`) must be accepted.
- **Root Cause Hint:** Client-side email regex character class omits `+` in the local-part pattern.
