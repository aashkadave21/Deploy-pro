# Requirements Verification Questions - Module 3a

## 1. When an employee has no claims, what should the tool return?
**A.** An empty list `[]`  
**B.** An error message  
**C.** A message saying "No claims found"  
**D.** Other (please describe)

**Recommended:** A  
**Reason:** The test checks an unknown employee (E999) and expects an empty list; this is the standard pattern for "no results" in data retrieval.

[Answer]: A

---

## 2. What should happen when an employee has multiple claims with the same submission date?
**A.** Sort them by claim_id alphabetically  
**B.** Sort them by expense_date (the actual expense, not submission)  
**C.** Either order is acceptable  
**D.** Other (please describe)

**Recommended:** C  
**Reason:** The requirement says "newest first" which means by submitted_on date. Within the same submission date, any consistent order is fine.

[Answer]: B

---

## 3. How should the tool handle CSV parsing errors (corrupted data file)?
**A.** Return an empty list  
**B.** Raise an error that explains what went wrong  
**C.** Log the error to stderr and return an empty list  
**D.** Other (please describe)

**Recommended:** B  
**Reason:** A corrupted data file is a system problem, not a "no results" case; the tool should fail visibly so the problem is noticed and fixed.

[Answer]: B

---

## 4. Should the tool filter claims by status (approved, pending, rejected)?
**A.** Yes, return only approved claims  
**B.** Yes, return approved and pending, but not rejected  
**C.** No, return all claims regardless of status  
**D.** Other (please describe)

**Recommended:** C  
**Reason:** The prompt says "returns the claims" with no status filter mentioned; an employee should see their entire history.

[Answer]: C

---

## 5. What character encoding should be used when reading the CSV file?
**A.** UTF-8  
**B.** ASCII  
**C.** Windows-1252  
**D.** Other (please describe)

**Recommended:** A  
**Reason:** UTF-8 is the Python default and handles international names correctly; the test data has Indian names that may use Unicode characters.

[Answer]:  A

---

## 6. Should the tool validate that the asker_id exists in employees.csv?
**A.** Yes, and return an error if the employee doesn't exist  
**B.** No, just return an empty list if no claims match  
**C.** Yes, but log a warning and return an empty list  
**D.** Other (please describe)

**Recommended:** B  
**Reason:** The test expects E999 (unknown) to get an empty list; checking employees.csv adds complexity without security benefit since the asker_id comes from the system.

[Answer]: B

---

## Assumptions

1. **Data file location:** The CSV files are in `data/expense_claims.csv` and `data/employees.csv` relative to the project root.

2. **Field naming:** The tool will return field names exactly as they appear in the CSV header (claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on).

3. **Date format in CSV:** Dates in the CSV are already in YYYY-MM-DD format and will be returned as-is (as strings, not date objects).

4. **Amount format:** The amount field in the CSV is numeric and represents rupees; it will be returned as a number (int or float), not a formatted string.

5. **Sorting key:** "Newest first" means sorting by the `submitted_on` date descending (most recent submission at the top).

6. **Empty fields:** If a field like `decided_by` is empty in the CSV (pending claims), it will be returned as an empty string.
