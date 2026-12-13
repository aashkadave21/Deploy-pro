# Module 4 Requirements: Claim decision in code

## Goal

Implement `decide_claim()` in `claim_rules.py` to approve, refuse, or send expense claims to manager review using three financial rules. The decision is made in pure Python with no AI call, no file access, no database, and no clock, so it cannot be fooled by text on a receipt and is easy to test.

## Functional requirements

### FR1: Check meal limit by grade (FIN-001)
The claim amount must be at or under the meal limit for the employee's grade. The limits come from `rules["meal_limit"]`, a dict mapping grade strings ("1", "2", "3") to rupee amounts. If the grade is not in the dict, or the amount is over the limit, the claim goes to manager review (not approval).

**Test:** `test_exactly_at_the_meal_limit_passes`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_the_limit_depends_on_the_grade`, `test_no_known_limit_for_the_grade_goes_to_the_manager`.

### FR2: Check 30-day deadline (FIN-003)
The expense date must be at most `rules["max_age_days"]` calendar days old. Compare `today - expense_date` as `datetime.date` objects, never as text. If `today - expense_date` is more than 30 days, the claim is refused with `decided_by` "FIN-003".

**Test:** `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003`.

### FR3: Check for duplicates (FIN-008)
If an earlier claim has the same vendor and expense date, the new claim is a duplicate and is refused with `decided_by` "FIN-008". Vendors match ignoring capitals and extra spaces: "Cafe  Aroma" matches "CAFE AROMA". Build a set of (normalised vendor, date) pairs from `earlier_claims` once, so each check is a single lookup.

**Test:** `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate`.

### FR4: Decide from the three checks
Run all three rules and record each in the `checks` list with `rule_id`, `name`, `checked` (what was compared), and `passed` (True/False). Then decide:
- If a duplicate (FIN-008 failed), refuse with `decided_by` "FIN-008".
- Else if past the deadline (FIN-003 failed), refuse with `decided_by` "FIN-003".
- Else if all three passed, approve with `decided_by` "AUTO-001".
- Otherwise (for example over the meal limit, or no known limit), send to manager review with `decided_by` "".

Duplicates beat late claims when both fail.

**Test:** `test_a_claim_that_passes_all_three_rules_is_approved`, `test_a_duplicate_wins_over_the_deadline`.

## Guardrails

**G1: Anything not clearly fine goes to manager review, never to approval.** A claim with an unknown grade, a zero amount, or any other unusual input is sent to `"manager_review"`, not `"approved"`. Code enforces this by checking that the grade is in the meal limit dict and that the limit lookup succeeds; if not, `decision` is `"manager_review"`.

**G2: Pure function with no side effects.** `decide_claim()` has no AI call, no file read, no database query, no clock access. Everything it needs arrives as arguments. Code enforces this by not importing any module that talks to the outside world (no `google.generativeai`, no `sqlite3`, no `datetime.now()`).

**G3: Transparent decision trail.** Every check records what was compared, so a reviewer (or the employee) can see why a claim was approved or refused. Code enforces this by putting the actual value and the threshold in the `checked` field: for example "₹2,600 against the grade 3 limit of ₹2,500".

## How each requirement will be tested

- **FR1**: Run `test_exactly_at_the_meal_limit_passes` (₹2,500 at the ₹2,500 limit passes) and `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval` (₹2,501 goes to manager review). Check `test_no_known_limit_for_the_grade_goes_to_the_manager` (empty grade string goes to manager review).

- **FR2**: Run `test_thirty_days_old_passes` (expense_date exactly 30 days ago passes) and `test_thirty_one_days_old_is_refused_by_fin_003` (31 days ago is refused with decided_by "FIN-003").

- **FR3**: Run `test_a_duplicate_is_refused_by_fin_008` (earlier claim with same normalised vendor and date is refused) and `test_same_vendor_on_another_day_is_not_a_duplicate` (same vendor, different date passes).

- **FR4**: Run `test_a_claim_that_passes_all_three_rules_is_approved` (all checks pass, decision is "approved", decided_by "AUTO-001") and `test_a_duplicate_wins_over_the_deadline` (both FIN-008 and FIN-003 fail, decided_by is "FIN-008").

- **All module 4 tests**: `uv run pytest tests/test_module4.py` passes every test.

- **All earlier tests still pass**: `uv run pytest` passes every test from modules 1-3.

- **End-to-end check**: `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` gives "Approved automatically (AUTO-001)".

- **Code quality**: `uv run check.py` passes every line.
