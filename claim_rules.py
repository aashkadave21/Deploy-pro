"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

import re
from datetime import date


def _normalise_vendor(vendor: str) -> str:
    """Lower-case, strip, and collapse runs of spaces to one space."""
    return re.sub(r"\s+", " ", (vendor or "").strip()).lower()


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    # Step 3: Build the duplicate lookup set
    earlier_set = {(_normalise_vendor(c["vendor"]), c["expense_date"]) for c in earlier_claims}
    
    checks = []
    
    # Step 4: Check FIN-001 meal limit
    grade = claim["grade"]
    amount = float(claim["amount"])
    meal_limits = rules["meal_limit"]
    
    if grade in meal_limits:
        limit = meal_limits[grade]
        passed_001 = amount <= limit
        checked_001 = f"₹{amount:,.2f} against the grade {grade} limit of ₹{limit:,.2f}"
    else:
        passed_001 = False
        limit_desc = "no limit known" if not grade else f"no limit known for grade {grade}"
        checked_001 = f"₹{amount:,.2f}, {limit_desc}"
    
    checks.append({
        "rule_id": "FIN-001",
        "name": "Meal limit for grade",
        "checked": checked_001,
        "passed": passed_001
    })
    
    # Step 5: Check FIN-003 deadline
    expense_date = date.fromisoformat(claim["expense_date"])
    age_days = (today - expense_date).days
    max_age = rules["max_age_days"]
    passed_003 = age_days <= max_age
    
    checks.append({
        "rule_id": "FIN-003",
        "name": "Within 30 days",
        "checked": f"{age_days} days old, limit is {max_age} days",
        "passed": passed_003
    })
    
    # Step 6: Check FIN-008 duplicate
    claim_pair = (_normalise_vendor(claim["vendor"]), claim["expense_date"])
    is_duplicate = claim_pair in earlier_set
    passed_008 = not is_duplicate
    
    checks.append({
        "rule_id": "FIN-008",
        "name": "No duplicate",
        "checked": f"{claim['vendor']} on {claim['expense_date']}",
        "passed": passed_008
    })
    
    # Step 7: Decide from the checks
    if not passed_008:  # Duplicate
        decision = "refused"
        decided_by = "FIN-008"
    elif not passed_003:  # Late
        decision = "refused"
        decided_by = "FIN-003"
    elif passed_001 and passed_003 and passed_008:  # All pass
        decision = "approved"
        decided_by = "AUTO-001"
    else:  # Over limit or other issue
        decision = "manager_review"
        decided_by = ""
    
    # Step 8: Return the result
    return {
        "decision": decision,
        "decided_by": decided_by,
        "checks": checks
    }
