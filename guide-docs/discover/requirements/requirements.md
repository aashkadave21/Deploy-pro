# Requirements - Module 3a: Expense Claims Tool

## Goal
Add a secure tool to the MCP server that returns an employee's own expense claims. The tool enforces data privacy by reading the employee identity from the system, never from the AI model's arguments, so the model cannot request another employee's data.

## Functional Requirements

### FR1: Return only the asker's claims
The tool returns all expense claims where `employee_id` matches the asker, sorted by `submitted_on` date descending (newest first), with ties broken by `expense_date` descending. If the employee has no claims, return an empty list.

**Test:** Call the tool as E017 and verify it returns only EXP-0033. Call as E012 and verify claims are ordered EXP-0031, EXP-0027 (newest submission first, with same-day submissions ordered by expense date). Call as E999 (unknown employee) and verify it returns an empty list.

### FR2: No model-controlled inputs
The tool accepts zero input parameters. The Pydantic input model has no fields, so the AI model has no way to name an employee.

**Test:** Check the tool's `inputSchema` has no properties. Attempt to call with arguments and verify it fails validation.

### FR3: Asker identity from system metadata
The tool reads `asker_id` from `ctx.request_context.meta.asker_id` (set by `mcp_runtime.py`). If no asker is present, the tool raises an error stating the asker is missing.

**Test:** Call the tool with normal metadata (asker_id present) and verify success. Call without metadata and verify an error that mentions "asker".

### FR4: Complete claim data
Each returned claim includes all fields from `expense_claims.csv`: claim_id, employee_id, expense_date (YYYY-MM-DD), vendor, category, amount (number, rupees), status, decided_by, and submitted_on (YYYY-MM-DD).

**Test:** Inspect a returned claim and verify all eight fields are present with correct formats.

### FR5: All claim statuses included
The tool returns claims regardless of status (approved, pending, rejected), giving the employee their complete history.

**Test:** Verify E017's pending claim (EXP-0033) is included in results.

## Guardrails

### G1: Asker identity cannot be forged
The tool reads `asker_id` exclusively from `ctx.request_context.meta`, which the desk sets and the model never sees. The tool has no input parameters, so the model cannot specify an employee ID in any form.

**Enforcement:** The Pydantic input model has no fields. The tool uses `getattr(ctx.request_context.meta, "asker_id", None)` and raises an error if None.

**Test:** The locked test `test_the_tool_takes_no_inputs` confirms the tool's schema has no properties. Manual inspection confirms no input parameters exist.

### G2: MCP protocol integrity preserved
The server logs only to standard error. Standard output is reserved for MCP protocol messages; a single print to stdout breaks the connection.

**Enforcement:** Use `logger.info()` for all logging, never `print()`.

**Test:** Run `tools_check.py` and verify the tool responds correctly, confirming the MCP connection works.

### G3: Data file errors are visible
If `expense_claims.csv` is missing or corrupted, the tool raises an error explaining the problem. A data file issue is a system failure, not a "no results" case.

**Enforcement:** Let CSV parsing errors propagate with their natural error messages.

**Test:** Manual test only (temporarily rename the CSV and verify an error; not in automated tests).

## Non-Requirements
- No validation that `asker_id` exists in `employees.csv`. An unknown employee simply gets an empty list.
- No date parsing or reformatting. Dates in the CSV are already YYYY-MM-DD and are returned as strings.
- No amount formatting or currency conversion. Amounts are returned as numbers representing rupees.
