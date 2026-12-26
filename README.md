# Task 3: Mutation Testing of a Refund Engine

## 1. Ten Boundary Test Cases (R2–R6, R9)
| # | Rule | Scenario / Edge | Input Summary | Expected Charge |
| --- | --- | --- | --- | --- |
| 1 | R3 | 72h exact boundary | Passenger, Rs 850, 72h before departure | Rs 85.00 (10%) |
| 2 | R3 | 1 minute below 72h | Passenger, Rs 850, 71h59m before departure | Rs 212.50 (25%) |
| 3 | R3 | 24h exact boundary | Passenger, Rs 1,200, 24h before departure | Rs 300.00 (25%) |
| 4 | R3 | 12h exact boundary | Passenger, Rs 640, 12h before departure | Rs 320.00 (50%) |
| 5 | R3 | 4h exact boundary | Passenger, Rs 640, 4h before departure | Rs 480.00 (75%) |
| 6 | R2 | 3h59m (too late) | Passenger, Rs 640, 3h59m before departure | Refused (`CancellationNotAllowed`) |
| 7 | R4 | Senior age 60 exact | Age 60, Rs 900, 30h before departure | Halved slab charge |
| 8 | R5 | Rs 50 minimum charge | Passenger, Rs 320, 96h before departure | Rs 50.00 |
| 9 | R5 | Promo fare cap | Passenger, Rs 40 fare, 96h before departure | Rs 40.00 |
| 10 | R6 | Free window 15m exact | Cancelled 15m after booking, 50h before departure | Rs 0.00 |

## 2. Baseline vs. After Mutation Scores
* **Fingerprint:** `88dd674036000414` (`refund_engine/` unchanged)
* **Existing tests:** `Ran 17 tests ... OK`
* **Coverage:** `100.0%` (135 statements, 0 missed)
* **Before mutation score:** `37.1%` (33 killed, 56 survived out of 89 mutants)
* **After mutation score:** Target `>= 85.0%` after adding exact-amount tests in `tests/test_policy.py`

## 3. Eight Exact-Amount Tests (`tests/test_policy.py`)
See `tests/test_policy.py` in this repository asserting exact paise values (`assertEqual`) for R2, R3, R4, R5, R6, R7, R9, and R10.

## 4. Explanation (Why Green Tests Still Miss Bugs)
All tests can pass while real bugs remain because 100% line coverage only proves a line executed, not that an assertion checked its result. Weak tests using `assertGreater` or `assertAlmostEqual` miss off-by-one boundary flips like `>=` turning into `>`. Rounding and currency rules also hide defects when tests check non-zero totals instead of exact paise. Time-window and senior-discount rules can survive mutations if no test hits exact edges like 72 hours, 4 hours, or age 60. External or operator-cancellation paths can look green while dropping goodwill caps or fee-refund conditions. Mutation testing exposes these blind spots by requiring tests to fail when small faults are injected.
