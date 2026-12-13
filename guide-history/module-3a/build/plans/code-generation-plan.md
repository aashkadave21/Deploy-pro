# Code Generation Plan - Module 3a

## File: `finnacle_mcp_server/server.py`

### Step 1: Add the empty Pydantic input model
- [x] Create `GetMyExpenseClaimsInput` class that inherits from `BaseModel`
- [x] Leave the class body empty (use `pass`) since the tool takes no inputs
- [x] Place it after the existing `SearchHandbookInput` model

### Step 2: Add the tool function skeleton
- [x] Add `@mcp.tool()` decorator
- [x] Define function `get_my_expense_claims(ctx: Context) -> str`
- [x] Add docstring describing what the tool returns, field formats, and that it takes no input
- [x] Place it after the `search_handbook` tool, below the comment "Module 3a: add the get_my_expense_claims tool below this line"

### Step 3: Read and validate the asker
- [x] Use `asker_id = getattr(ctx.request_context.meta, "asker_id", None)` to read from metadata
- [x] Check if `asker_id` is None
- [x] If None, raise `ValueError("Asker ID is required to retrieve expense claims")`
- [x] Add `logger.info("get_my_expense_claims called by %s", asker_id)` to log the call

### Step 4: Read the CSV file
- [x] Import `csv` module at the top of the file
- [x] Import `Path` from `pathlib` at the top (already imported)
- [x] Open `data/expense_claims.csv` with UTF-8 encoding
- [x] Use `csv.DictReader` to parse it
- [x] Read all rows into a list

### Step 5: Filter claims by employee
- [x] Filter the list to include only claims where `row["employee_id"] == asker_id`
- [x] Store filtered results

### Step 6: Sort the claims
- [x] Sort by `submitted_on` descending (newest first)
- [x] Then by `expense_date` descending as tie-breaker
- [x] Use a lambda with tuple: `key=lambda c: (c["submitted_on"], c["expense_date"]), reverse=True`

### Step 7: Convert amount to number
- [x] For each claim, convert the `amount` field from string to int or float
- [x] Keep all other fields as strings (dates remain YYYY-MM-DD format)

### Step 8: Return as JSON
- [x] Use `json.dumps()` with `ensure_ascii=False` to convert the list to JSON
- [x] Return the JSON string

## Verification After Implementation

After completing all steps, verify:
- No `print()` statements (only `logger.info()` to stderr)
- The input model has no fields
- `getattr()` is used for reading metadata (not dictionary access)
- CSV is opened with UTF-8 encoding
- Sorting uses both `submitted_on` and `expense_date`
- `mcp` version remains 1.30.0 in `pyproject.toml`
