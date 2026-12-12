# Requirements questions — Module 1

These questions came up while reading the given files. Answer by filling in the `[Answer]:` line under each question. If none of the options fit, choose **D** and describe what you want.

---

**Q1 — What should `call_gemini` return when Gemini sends back an empty text field?**

The docstring says `reply` should be `""` (empty string) if there is no text. The tests only check the success path. This is about defensive behaviour when the response arrives but `.text` is `None` or missing.

- A. Return `""` for `reply`, but still return the real token counts (they are still in `usage_metadata`). ← **recommended** — matches the docstring and keeps LangSmith numbers accurate.
- B. Raise `GeminiAPIError` — treat a blank reply as a failure and retry.
- C. Return `"No answer available."` as a fallback string.
- D. Other (please describe).

"Return the empty string as it is."

---

**Q2 — Should the retry catch every exception, or only specific ones?**

The prompt says retry when Gemini is busy. `tenacity` can catch `Exception` broadly, or you can list specific types (e.g. `google.api_core.exceptions.ServiceUnavailable`). The fake in the test raises plain `RuntimeError`.

- A. Catch `Exception` broadly — simple, and the fake test uses `RuntimeError` which fits this. ← **recommended** — matches what the test raises and keeps the code short.
- B. Catch only `google.api_core` exceptions — more precise, but the locked test raises `RuntimeError` so this would fail the test.
- C. Catch `Exception` but log the type at WARNING level.
- D. Other (please describe).

"Any error from the call. Make at most 3 attempts in all, waiting 1 second and then 2 seconds between them."

---

**Q3 — How should the `duration` be measured when retries happen?**

The docstring says "seconds the call took, including any retries". Two natural readings:

- A. Time the whole function from first attempt to final success or failure — one `time.time()` before the loop, one after. ← **recommended** — matches the docstring wording exactly.
- B. Time only the last successful attempt.
- C. Sum the time of each individual attempt.
- D. Other (please describe).

Yes: the total time, including the retries and waits, as the docstring says."

---

## Assumptions I am making (no answer needed — just tell me if any are wrong)

1. **`MODEL_NAME = "gemini-3.5-flash-lite"`** — I'll use it exactly as given; I won't verify whether this model name is live on the API.
2. **`pyproject.toml` versions stay unchanged** — the prompt says to leave them. I won't touch `pyproject.toml`.
3. **Only `gemini_client.py` changes** — no other source file is touched.
4. **The retry wraps the `generate_content` call** — the `genai.Client(...)` construction happens inside the retried block so each attempt gets a fresh call (though creating the client outside is fine too; the test doesn't distinguish).
5. **`wait_exponential` will be called with `multiplier=1, min=1, max=4`** exactly as the prompt specifies.
