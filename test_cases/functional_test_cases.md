# Functional & Boundary Test Cases (`TC-001`–`TC-025`)

Full spreadsheet version available in [`functional_test_cases.csv`](functional_test_cases.csv).

| ID | Module | Scenario Summary | Type | Priority | Expected Outcome |
|---|---|---|---|---|---|
| `TC-001` | Registration | Valid customer email accepted | Positive | High | Account created |
| `TC-002` | Registration | Reject email missing `@` symbol | Negative | High | Email format error displayed |
| `TC-003` | Registration | Reject email containing spaces | Negative | Medium | Form blocked with error |
| `TC-004` | Registration | Reject blank full name | Boundary | Medium | Required field warning |
| `TC-005` | Search | Filter trips by origin/destination | Positive | High | Matching scheduled trips shown |
| `TC-006` | Search | No matching route empty state | Positive | Low | Clean empty-state prompt |
| `TC-007` | Search | Valid chronological date range | Positive | High | Query returns filtered list |
| `TC-008` | Search | End date earlier than start date | Negative | High | Date-order validation triggers |
| `TC-009` | Reservation | Reserve 1 seat (lower boundary) | Boundary | Critical | Confirmed; seats - 1 |
| `TC-010` | Reservation | Reserve 10 seats (upper boundary) | Boundary | High | Confirmed; seats - 10 |
| `TC-011` | Reservation | Request 0 seats | Boundary | High | Rejected (`min = 1`) |
| `TC-012` | Reservation | Request 11 seats (`max + 1`) | Boundary | High | Rejected (`max = 10`) |
| `TC-013` | Reservation | Request exceeding remaining inventory | Negative | Critical | Rejected before DB write |
| `TC-014` | Reservation | Reserve exact remaining seats (`0` left) | Boundary | Critical | Confirmed; remaining = `0` |
| `TC-015` | Reservation | Duplicate same-trip & schedule-conflict guard | Negative | High | Duplicate / same-time booking blocked |
| `TC-016` | Pricing | Standard multi-seat fare total | Positive | High | `seats * fare` accurate to 2 decimals |
| `TC-017` | Pricing | Valid `SAVE10` promo discount | Positive | Medium | 10% discount applied |
| `TC-018` | Pricing | Unknown promo code rejected | Negative | Medium | Invalid code error shown |
| `TC-019` | Cancellation | Cancel `>= 24h` before departure | Positive | Critical | Full refund + seats released |
| `TC-020` | Cancellation | Exact `24h` boundary cancellation | Boundary | High | Full refund eligibility |
| `TC-021` | Cancellation | Late cancellation `< 24h` | Boundary | High | 25% cancellation fee flagged |
| `TC-022` | Cancellation | Re-cancel already cancelled booking | Negative | High | Rejected; seats not double-added |
| `TC-023` | Evaluation | Checked-in passenger submits `1..5` review | Positive | High | Evaluation saved |
| `TC-024` | Evaluation | Unchecked/absent user tries to rate | Negative | High | Blocked (`present` check-in required) |
| `TC-025` | Evaluation | Rating outside `1..5` (`0` or `6`) | Boundary | Medium | Range validation rejects input |
