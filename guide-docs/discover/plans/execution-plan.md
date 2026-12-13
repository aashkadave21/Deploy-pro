# Module 4 Execution Plan

## What will change

**One file changes:**
- `claim_rules.py`: Fill in `decide_claim()` with the three rules.

## Work order

### 1. Implement decide_claim() in claim_rules.py
Add the logic for the three rules:
- Build a set of (normalised vendor, date) pairs from `earlier_claims` for fast duplicate lookup.
- Run FIN-001: check the meal limit for the employee's grade.
- Run FIN-003: check the expense date is at most 30 days old.
- Run FIN-008: check for duplicates.
- Decide: refuse if duplicate, refuse if late, approve if all pass, otherwise manager review.
- Return the result dict with `decision`, `decided_by`, and `checks`.

### 2. Run the tests
- `uv run pytest tests/test_module4.py`: verify all module 4 tests pass.
- `uv run pytest`: verify all earlier tests still pass.
- `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012`: verify end-to-end approval.
- `uv run check.py`: verify code quality.

## What will not change

- The locked test file `tests/test_module4.py` stays as is.
- The given files `claim_decision.py`, `claims_store.py`, `receipt_reader.py`, `receipt_flow.py`, `handler.py` stay as is.
- No new dependencies, no new files (except an optional extra test file if needed).

## Tests to write

No new tests needed. The module's tests are in the locked file `tests/test_module4.py` and cover all three rules, edge cases (at the limit, one rupee over, unknown grade, duplicate wins over deadline), and the decision logic.

If I want to add an extra test (for example, checking the `checked` field format), I will put it in a new file `tests/test_module4_extra.py`.
