# Requirements — Module 1: the Gemini call

## Goal

Fill the body of `call_gemini(message_text, system_instruction)` in `gemini_client.py` so that
FinnacleDesk can send a question to Gemini and get back an answer with accurate token counts.
Everything else in the project already works; this is the one missing piece.

---

## Functional requirements

### FR-1 — Send the question and return the answer

`call_gemini` must call Gemini using `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))` and
`client.models.generate_content(model=MODEL_NAME, contents=message_text,
config=types.GenerateContentConfig(system_instruction=system_instruction))`.

It must return a `dict` with three keys:

| Key | Type | Meaning |
|---|---|---|
| `reply` | `str` | The text Gemini returned, or `""` if the response has no text. |
| `usage_metadata` | `dict` | `{"input_tokens": …, "output_tokens": …, "total_tokens": …}`, read from the response's `usage_metadata` fields (`prompt_token_count`, `candidates_token_count`, `total_token_count`). Never estimated. |
| `duration` | `float` | Seconds from the first attempt to final success or failure, including any retry waits. |

**Tested by:** `test_it_returns_the_answer`, `test_it_returns_the_real_token_counts`,
`test_it_sends_the_question_and_the_instruction`, `test_it_reports_how_long_the_call_took`.

---

### FR-2 — Retry on failure, give up after three attempts

If a call raises any exception, `call_gemini` must retry. It may try at most **3 times in total**
(not 3 retries after the first — 3 attempts including the first). Between attempts it must wait a
growing amount of time using `tenacity`'s `wait_exponential(multiplier=1, min=1, max=4)`.

If all 3 attempts fail, it must raise `GeminiAPIError` with a short message. It must not raise the
original exception; `handler.py` catches `GeminiAPIError` and turns it into a friendly reply for
the employee.

**Tested by:** `test_a_failure_is_retried`, `test_it_gives_up_after_three_attempts`.

---

### FR-3 — The API key stays in `.env`

The key must be read with `os.getenv("GEMINI_API_KEY")` only. It must never be printed, logged, or
written into any file.

**Tested by:** key-check in the Finish stage (`git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"`).

---

## Guardrails (what must never happen)

| # | What must never happen | How the code prevents it |
|---|---|---|
| G-1 | Token counts are invented or estimated. | They are read directly from `response.usage_metadata`; there is no fallback number. |
| G-2 | The API key appears in source, logs, or committed files. | The key is only read from the environment with `os.getenv`; no print or log statement touches it. |
| G-3 | A failure after 3 attempts reaches the user as a raw Python exception. | `GeminiAPIError` is raised instead; `handler.py` catches it. |
| G-4 | Any given file is modified. | Only `gemini_client.py` changes. |

---

## Scope

**In scope:** the body of `call_gemini()` in `gemini_client.py`.

**Out of scope:** conversation history, image handling, streaming, caching, model selection — all
belong to later modules or are already built.
