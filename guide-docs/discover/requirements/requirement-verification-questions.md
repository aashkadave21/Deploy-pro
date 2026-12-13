# Module 4: Requirement verification questions

These questions clarify what `decide_claim()` should do at the edges. Answer each one, filling in `[Answer]:` with your chosen option.

---

## Q1: If the claim amount is exactly zero, what should happen?

A. Approve it (zero is at the limit)  
B. Send it to manager review (unusual, could be an error)  
C. Refuse it (not a valid claim)  
D. Other (please describe)

**Recommended: B** — Zero rupees is unusual and might be incomplete data or an input error.

[Answer]: B

---

## Q2: When comparing dates for FIN-003, which date counts as "day zero"?

A. The expense_date is day 0, so 30 days old means today - expense_date = 30  
B. The expense_date is day 1, so 30 days old means today - expense_date = 29  
C. The day after expense_date is day 1, so 30 days old means today - expense_date = 30  
D. Other (please describe)

**Recommended: A** — The docstring says "30 days passes, 31 fails", and the test checks expense_date 30 days ago (2026-11-09 when today is 2026-12-09) passes. That is 30 days difference, so today - expense_date <= 30 passes.

[Answer]:A

---

## Q3: If `earlier_claims` has two entries with the same vendor and date as the new claim, is that one duplicate or two?

A. It is one duplicate (we just check if the pair exists)  
B. It is two duplicates (each earlier claim is a separate match)  
C. Report an error (the data is inconsistent)  
D. Other (please describe)

**Recommended: A** — The duplicate check is "has this vendor-date pair been seen before?" We build a set, so multiple matches just mean the new claim is a duplicate; the count does not matter.

[Answer]:A

---

## Q4: In the `checks` list, what should the `checked` field say for FIN-001?

A. The claim amount only  
B. The claim amount and the limit  
C. The employee's grade and the limit  
D. Other (please describe)

**Recommended: B** — Show what was compared: the actual value and the threshold. This makes the decision transparent. For example: "₹2,600 against the grade 3 limit of ₹2,500".

[Answer]:B

---

## Q5: When a claim fails multiple rules, which `decided_by` wins?

A. The first rule that failed  
B. The most severe failure (refusal beats manager review)  
C. FIN-008 (duplicate) beats FIN-003 (deadline), as the test shows  
D. Other (please describe)

**Recommended: C** — The docstring says "refused if a duplicate, else refused if past the deadline". The test `test_a_duplicate_wins_over_the_deadline` confirms: check all three rules, but if both FIN-008 and FIN-003 fail, FIN-008 is `decided_by`.

[Answer]:B

---

## Q6: If the grade is in `rules["meal_limit"]` but maps to a non-numeric value (should never happen, but the data could be wrong), what should `decide_claim()` do?

A. Approve the claim (benefit of the doubt)  
B. Send it to manager review (can't decide with bad data)  
C. Raise an exception (fail fast)  
D. Other (please describe)

**Recommended: B** — Anything not clearly fine goes to manager review. If we can't read the limit, we can't approve.

[Answer]:B

---

## Assumptions

1. **Vendor normalisation**: "Cafe  Aroma" (two spaces) and "CAFE AROMA" and "cafe aroma" all match. We strip, lower-case and collapse runs of spaces into one.

2. **Date parsing**: `expense_date` is a string in YYYY-MM-DD format, which we convert to `datetime.date` for comparison.

3. **Empty earlier_claims**: If the employee has no earlier claims, the list is empty and the duplicate check passes.

4. **All three checks run**: Even if FIN-001 fails, we still run FIN-003 and FIN-008 and report all three in `checks`.

5. **The order of rules matters for `decided_by`**: We check FIN-001, FIN-003, FIN-008, but `decided_by` is determined by the priority: duplicate refusal (FIN-008) beats late refusal (FIN-003), and refusals beat "manager_review".
