# Execution Plan - Module 3a

## Files to Change

### `finnacle_mcp_server/server.py`
**What:** Add the `get_my_expense_claims` tool function.

**Changes:**
1. Add a Pydantic model `GetMyExpenseClaimsInput` with no fields (empty class body or just `pass`).
2. Add the `@mcp.tool()` decorated function `get_my_expense_claims` with `ctx: Context` as the only parameter.
3. Inside the function:
   - Read `asker_id` from `ctx.request_context.meta` using `getattr()`
   - If no asker, raise `ValueError("Asker ID is required but not provided")`
   - Read and parse `data/expense_claims.csv`
   - Filter claims where `employee_id` matches `asker_id`
   - Sort by `submitted_on` descending, then by `expense_date` descending
   - Return as JSON string
4. Log the call to stderr with `logger.info()`

**Why only this file:** The tool lives in the MCP server. The desk (`mcp_runtime.py`, `handler.py`) and tests are already set up and don't need changes.

## Files That Will NOT Change

- `mcp_runtime.py` - Already passes `asker_id` in metadata correctly
- `handler.py` - Doesn't use this tool yet (that's Module 3b)
- `tests/test_module3a.py` - Locked test file
- `data/expense_claims.csv` - Given data file
- `data/employees.csv` - Given data file  
- `pyproject.toml` - MCP version already pinned to 1.30.0

## Tests to Write

No new test files needed. The locked test `tests/test_module3a.py` already covers:
- Tool exists
- Returns only the asker's claims
- Newest first ordering
- Has all required fields
- Takes no inputs
- Fails without asker
- Returns empty list for unknown employee

## Implementation Order

1. Add the empty Pydantic input model
2. Add the tool function skeleton with decorator
3. Implement asker reading and validation
4. Implement CSV reading and parsing
5. Implement filtering by employee_id
6. Implement sorting (submitted_on desc, then expense_date desc)
7. Format as JSON and return
8. Add logging

This is one unit of work: a single tool function in one file.
