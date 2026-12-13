# Module 4 Code Generation Plan

## File: claim_rules.py

### Step 1: Import datetime.date for date comparison
- [x] Add `from datetime import date` at the top (already imported).

### Step 2: Create vendor normalisation helper
- [x] Write a helper function `_normalise_vendor(vendor: str) -> str` that lower-cases the vendor, strips leading/trailing spaces, and collapses runs of internal spaces to one space.
- [x] This makes "Cafe  Aroma" and "CAFE AROMA" both become "cafe aroma".

### Step 3: Build the duplicate lookup set
- [x] At the start of `decide_claim()`, create a set of (normalised_vendor, expense_date) tuples from `earlier_claims`.
- [x] Use `{(_normalise_vendor(c["vendor"]), c["expense_date"]) for c in earlier_claims}`.

### Step 4: Check FIN-001 meal limit
- [x] Look up `claim["grade"]` in `rules["meal_limit"]`.
- [x] If the grade is not in the dict, or if `claim["amount"]` is over the limit, FIN-001 fails.
- [x] Record the check with `rule_id` "FIN-001", `name` "Meal limit for grade", `checked` showing the amount and limit (or "no limit known"), and `passed` True/False.

### Step 5: Check FIN-003 deadline
- [x] Parse `claim["expense_date"]` as a date: `date.fromisoformat(claim["expense_date"])`.
- [x] Compare `(today - expense_date).days` to `rules["max_age_days"]`.
- [x] If the difference is more than `max_age_days`, FIN-003 fails.
- [x] Record the check with `rule_id` "FIN-003", `name` "Within 30 days", `checked` showing the age in days and the limit, and `passed` True/False.

### Step 6: Check FIN-008 duplicate
- [x] Normalise the claim's vendor and check if `(_normalise_vendor(claim["vendor"]), claim["expense_date"])` is in the duplicate set.
- [x] If it is, FIN-008 fails.
- [x] Record the check with `rule_id` "FIN-008", `name` "No duplicate", `checked` showing the vendor and date pair, and `passed` True/False.

### Step 7: Decide from the checks
- [x] If FIN-008 failed (duplicate), set `decision` to "refused" and `decided_by` to "FIN-008".
- [x] Else if FIN-003 failed (late), set `decision` to "refused" and `decided_by` to "FIN-003".
- [x] Else if all three checks passed, set `decision` to "approved" and `decided_by` to "AUTO-001".
- [x] Otherwise (FIN-001 failed or any other issue), set `decision` to "manager_review" and `decided_by` to "".

### Step 8: Return the result
- [x] Return `{"decision": decision, "decided_by": decided_by, "checks": checks}`.

### Step 9: Format the checked field for clarity
- [x] For FIN-001, use a rupee symbol and show both the amount and the limit: "₹2,600 against the grade 3 limit of ₹2,500".
- [x] For FIN-003, show the age and the limit: "31 days old, limit is 30 days".
- [x] For FIN-008, show the vendor and date: "Cafe Aroma on 2026-12-07".

### Step 10: Handle edge cases
- [x] If `claim["grade"]` is not in `rules["meal_limit"]`, the checked field says "no limit known for grade X" and FIN-001 fails.
- [x] If `claim["amount"]` is exactly at the limit, FIN-001 passes (the requirement says "at or under").
