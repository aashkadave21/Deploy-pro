# Module 2 Execution Plan

## Overview
Fill three functions in two files to complete the RAG pipeline. No changes to the given infrastructure (download, embedding, storage, handler, UI, or locked tests).

## Files to Modify

### 1. `build_index.py` - `split_into_rules(text)`
**What:** Parse the cleaned handbook markdown into a list of rule dictionaries.

**How:**
- Use `RULE_ID_PATTERN.finditer()` to find all rule headings with their positions
- For each match, extract rule_id (group 1) and title (group 2)
- Slice the text from the end of the current heading to the start of the next heading (or end of string)
- Strip whitespace and build the full_content string
- Return a list of dicts with rule_id, title, text, and full_content

**Input:** Cleaned markdown string (~3KB)
**Output:** List of 12 dicts, one per rule

### 2. `handbook_search.py` - `search(question)`
**What:** Return the TOP_K (5) most relevant handbook passages for the question.

**How:**
- Call `embed_question(question)` to get the question vector
- Call `open_collection()` to get the Chroma collection
- Query the collection with the vector, requesting TOP_K results
- For each result, extract metadata (rule_id, title, text, source) and calculate score
- Score = `max(0.0, min(1.0, 1 - distance))` where distance comes from Chroma
- Return list of passage dicts with rule_id, title, text, source, and score

**Input:** Question string
**Output:** List of up to 5 passage dicts, best first

### 3. `handbook_search.py` - `found_rule_ids(reply, passages)`
**What:** Extract rule IDs from the reply that the search actually found.

**How:**
- Build a set of valid rule IDs from passages: `{p["rule_id"] for p in passages}`
- Use `RULE_ID.findall(reply)` to extract all rule ID mentions from the reply
- Iterate through the found IDs and keep only those in the valid set
- Track which IDs we've already added to avoid duplicates
- Return the filtered list in first-mention order

**Input:** Reply text and list of passage dicts
**Output:** List of rule ID strings (e.g., ["FIN-001", "FIN-003"])

## Tests to Write
No new tests required. The locked test file `tests/test_module2.py` covers all three functions with unit tests and one integration test through the handler.

## Tests to Run
1. `uv run pytest tests/test_module2.py` - All module 2 tests (live test skipped without RUN_LIVE=1)
2. `uv run build_index.py` - Verify 12 rules are indexed
3. `uv run ask.py "What is my meal limit?" --as E012` - Verify FIN-001 citation
4. `uv run ask.py "What does rule FIN-099 say?" --as E012` - Verify no FIN-099 citation
5. `uv run check.py` - Full system verification

## What We Will NOT Do
- Modify the handbook download or fallback logic
- Change the embedding process or Gemini API calls
- Alter the Chroma storage or collection setup
- Touch `handler.py`, `main.py`, `gemini_client.py`, or any UI files
- Modify the locked test file `tests/test_module2.py`
- Add caching, batching, or async processing (scope: simple synchronous RAG)
- Split long rules into smaller chunks (one passage per rule as specified)
- Add rule validation or handbook format checking beyond what exists
