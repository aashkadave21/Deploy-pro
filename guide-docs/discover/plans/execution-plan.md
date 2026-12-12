# Execution plan — Module 1: the Gemini call

## Files that change

| File | Action | Why |
|---|---|---|
| `gemini_client.py` | Fill the body of `call_gemini()` | The only deliverable |

## Files that do NOT change

`handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, `tests/test_module1.py`, `pyproject.toml`
— all given and locked.

---

## Unit of work

There is one unit of work: write the body of `call_gemini()`.

### What it does, in order

1. Record the start time with `time.time()`.
2. Define an inner function (e.g. `_attempt()`) that:
   a. Creates `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`.
   b. Calls `client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`.
   c. Reads `response.usage_metadata` and returns the full response.
3. Decorate `_attempt` with `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4), reraise=False)` — but because we need to convert the final exception to `GeminiAPIError`, we'll call tenacity's retry via `Retrying` or catch `tenacity.RetryError` after the decorator raises it.
4. Call the retried function inside a `try/except`: catch `tenacity.RetryError` (or the exception tenacity re-raises) and raise `GeminiAPIError("Gemini failed after 3 attempts")`.
5. On success: read `response.text or ""`, read the three token fields from `response.usage_metadata`, compute `duration = time.time() - start`, and return the dict.

---

## Tests

**Locked tests that must pass** (`tests/test_module1.py`):
- `test_it_returns_the_answer`
- `test_it_returns_the_real_token_counts`
- `test_it_sends_the_question_and_the_instruction`
- `test_it_reports_how_long_the_call_took`
- `test_a_failure_is_retried`
- `test_it_gives_up_after_three_attempts`
- `test_live_gemini_answers` — skipped unless `RUN_LIVE=1`

No new test file needed; all cases are already covered.

---

## What this plan does NOT do

- No streaming, no history, no image support — later modules.
- No change to `pyproject.toml` or any given file.
- No extra logging of the API key.
