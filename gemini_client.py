"""The Gemini call (Module 1). The tracing and the error type are given; call_gemini() is yours to fill.

handler.py calls call_gemini(message_text, system_instruction) for every message, and shows the
reply and the token counts under the answer in the chat page.
"""

import logging
import os
import time

from dotenv import load_dotenv
from google import genai
from google.genai import types
from langsmith import traceable
from tenacity import retry, stop_after_attempt, wait_exponential

load_dotenv()  # the keys come from .env; never print them

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("httpcore").setLevel(logging.WARNING)

MODEL_NAME = "gemini-3.5-flash-lite"


class GeminiAPIError(Exception):
    """Raised when Gemini still fails after the retries. handler.py turns it into a friendly reply."""


# Given: LangSmith records each call as an AI step, with its model, tokens and cost.
# It reads the token counts from the "usage_metadata" in the dict you return.
@traceable(run_type="llm", name="gemini_call",
           metadata={"ls_provider": "google_genai", "ls_model_name": MODEL_NAME})
def call_gemini(message_text: str, system_instruction: str) -> dict:
    """Ask Gemini one question and return its answer with the real token counts.

    Use genai.Client(api_key=os.getenv("GEMINI_API_KEY")) and client.models.generate_content(), with
    model=MODEL_NAME, contents=message_text and
    config=types.GenerateContentConfig(system_instruction=system_instruction).

    If a call fails, try again: at most 3 attempts in all, waiting a little longer each time
    (for example with tenacity: stop_after_attempt(3), wait_exponential(multiplier=1, min=1, max=4)).
    If all 3 attempts fail, raise GeminiAPIError with a short message.

    Return a dict with:
    - reply: the answer's text ("" if there is none);
    - usage_metadata: {"input_tokens", "output_tokens", "total_tokens"}, read from the response's
      usage_metadata (prompt_token_count, candidates_token_count, total_token_count);
    - duration: the seconds the call took, including any retries.
    """
    # Step 1: record start time — covers the whole run, including any retry waits
    start = time.time()

    # Step 2: inner function that makes one attempt
    # Defined here so message_text and system_instruction are in scope without passing them around
    def _attempt():
        client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
        return client.models.generate_content(
            model=MODEL_NAME,
            contents=message_text,
            config=types.GenerateContentConfig(system_instruction=system_instruction),
        )

    # Step 3: decorate the attempt with tenacity retry
    # stop_after_attempt(3)  → at most 3 attempts in total (not 3 extra retries)
    # wait_exponential(...)  → waits 1 s, then up to 4 s, growing between attempts
    # reraise=True           → after all attempts fail, the last exception propagates out
    retrying_attempt = retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=4),
        reraise=True,
    )(_attempt)

    # Step 4: call the retried function; convert any final failure to GeminiAPIError
    # handler.py catches GeminiAPIError and shows the employee a friendly message instead
    try:
        response = retrying_attempt()
    except Exception as exc:
        raise GeminiAPIError(f"Gemini failed after 3 attempts: {exc}") from exc

    # Step 5: build and return the result dict
    # reply      — response.text is None if Gemini returned no candidates; "" is the safe fallback
    # usage      — three counts read directly from usage_metadata; never estimated
    # duration   — wall time from first attempt to here, including any retry waits
    usage = response.usage_metadata
    return {
        "reply": response.text or "",
        "usage_metadata": {
            "input_tokens": usage.prompt_token_count,
            "output_tokens": usage.candidates_token_count,
            "total_tokens": usage.total_token_count,
        },
        "duration": time.time() - start,
    }
