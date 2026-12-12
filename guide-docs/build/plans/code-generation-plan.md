# Code generation plan — Module 1: the Gemini call

One file changes: `gemini_client.py`. Only the body of `call_gemini()` is written; every other
line in the file stays exactly as given.

---

## Steps

- [x] **Step 1 — Record start time**
- [x] **Step 2 — Define the inner attempt function**
- [x] **Step 3 — Wrap the attempt with tenacity retry**
- [x] **Step 4 — Catch the final failure and raise GeminiAPIError**
- [x] **Step 5 — Build and return the result dict**

---

## Checklist cross-check (before writing code)

| Checklist item | Covered by step |
|---|---|
| Uses `genai.Client(...).models.generate_content(model=MODEL_NAME, contents=..., config=types.GenerateContentConfig(system_instruction=...))` | Step 2 |
| Retry: 3 attempts total, growing wait | Step 3 |
| `@traceable` line above `call_gemini()` stays as given | Not touched — only the body is written |
| Token counts read from response, never made up | Step 5 |
| `GeminiAPIError` raised after 3 failures | Step 4 |
| Key only from `os.getenv`, never printed | Step 2 (read-only); no print/log added anywhere |
