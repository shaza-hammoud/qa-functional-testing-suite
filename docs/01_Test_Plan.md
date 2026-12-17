# QA Test Plan — Online Trip Booking & Customer Portal

## 1. Objectives
Verify functional accuracy, business-rule enforcement, input validation, and error handling across the Trip Booking Portal prior to production release. Focus areas include seat inventory consistency, duplicate reservation protection, cancellation refunds/seat release, and post-trip review gating.

## 2. Test Scope

### In Scope
- Customer registration & profile email/phone validation
- Trip search, origin/destination filters, and date validation
- Seat reservation workflows (single, multi-seat, capacity boundary, overbooking prevention)
- Reservation cancellation and seat inventory restoration
- Promo discount & fare calculation rules
- Post-trip evaluation submission rules

### Out of Scope
- Online payment gateway integration and settlement (not part of this functional suite)
- Performance, load, and stress testing (outside functional QA scope)

## 3. Testing Types & Strategy
1. **Functional & Smoke Testing:** Verify critical user journeys work end to end on every sprint candidate build.
2. **Boundary Value & Equivalence Partitioning:** Test minimum/maximum seat counts (`0`, `1`, `max_per_booking`, `available + 1`), fare totals, and cancellation lead-time thresholds.
3. **Negative Testing:** Verify malformed emails, inverted travel dates, cancelled-trip bookings, and unauthorized evaluations are cleanly rejected.
4. **Regression Automation (`unittest`):** Run Python unit checks against core validation rules before merging code changes.

## 4. Entry & Exit Criteria

| Gate | Criteria |
|---|---|
| **Entry Criteria** | Requirements baseline signed off; feature code deployed to QA environment; unit checks green; seed test data loaded. |
| **Exit Criteria** | 100% of Priority-1/Critical test cases executed and passing; zero open `Critical` or `High` defects; Requirements Traceability Matrix 100% populated. |

## 5. Defect Severity & Priority Matrix

- **Critical / P1:** Data corruption, overbooking exceeding vehicle capacity, unauthenticated access to customer records. *(Blocks release)*
- **High / P2:** Broken seat release on cancellation, incorrect fare rounding, missing error feedback on rejected forms. *(Fixed before release)*
- **Medium / P3:** Non-blocking filter reset quirk, secondary sorting inconsistency.
- **Low / P4:** Minor copy typos or alignment polish.

## 6. Risks & Mitigation

| Risk | Mitigation |
|---|---|
| Race condition when two users reserve last remaining seats concurrently | Include concurrency/idempotency test scenarios and server-side capacity verification. |
| Requirements drift mid-sprint | Maintain strict Requirements Traceability Matrix links (`REQ -> TC -> Automated Test`). |
