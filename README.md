# QA Functional Testing Suite — Manual & Automated Verification

A structured **Software Quality Assurance (QA)** portfolio repository demonstrating test planning, functional & boundary test-case design, structured defect reporting, requirements traceability, and automated validation checks in **Python (`unittest`)**.

## Repository Contents

- [`docs/01_Test_Plan.md`](docs/01_Test_Plan.md) — Sprint-ready QA Test Plan covering scope, objectives, entry/exit criteria, severity/priority matrix, and risk mitigation.
- [`test_cases/functional_test_cases.csv`](test_cases/functional_test_cases.csv) & [`test_cases/functional_test_cases.md`](test_cases/functional_test_cases.md) — **25 structured test cases (`TC-001`–`TC-025`)** spanning positive, negative, and boundary scenarios across Registration, Search, Reservation, Cancellation, and Evaluation workflows.
- [`bug_reports/sample_defect_reports.md`](bug_reports/sample_defect_reports.md) — **6 detailed Defect Reports (`BUG-001`–`BUG-006`)** with reproducible steps, actual vs expected results, and root-cause hints.
- [`docs/02_Requirements_Traceability_Matrix.md`](docs/02_Requirements_Traceability_Matrix.md) — Traceability matrix mapping requirements to manual test cases and automated unit tests.
- [`automation/booking_validator.py`](automation/booking_validator.py) & [`automation/test_booking_validator.py`](automation/test_booking_validator.py) — Python validation module + **22 automated `unittest` checks**.

## Running Automated QA Checks

```bash
python -m unittest discover -s automation -v
```
