# Module 2 Code Generation Plan

## Step 1: Implement `split_into_rules()` in `build_index.py`
- [x] Find all rule headings using `RULE_ID_PATTERN.finditer(text)`
- [x] Store each match's rule_id, title, and position in the text
- [x] For each rule, calculate text boundaries: from end of heading to start of next heading (or end of string)
- [x] Extract and strip the text for each rule
- [x] Build full_content as `f"{rule_id} {title}\n\n{text}"`
- [x] Return list of dicts with rule_id, title, text, and full_content

**Why this order:** Splitting must work before we can build the index or test searching.

## Step 2: Implement `search()` in `handbook_search.py`
- [x] Call `embed_question(question)` to get the question's vector
- [x] Call `open_collection()` to get the Chroma collection
- [x] Query collection with `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- [x] Extract results: ids, distances, and metadatas from the query response
- [x] For each result, build a passage dict with rule_id, title, text, source from metadata
- [x] Calculate score as `max(0.0, min(1.0, 1 - distance))` for each passage
- [x] Return the list of passage dicts (already ordered best-first by Chroma)

**Why this order:** Search must work before we can test citation filtering, since it provides the passages.

## Step 3: Implement `found_rule_ids()` in `handbook_search.py`
- [x] Build a set of valid rule IDs from passages: `valid_ids = {p["rule_id"] for p in passages}`
- [x] Use `RULE_ID.findall(reply)` to extract all rule ID mentions from the reply text
- [x] Create an empty result list and a seen set to track duplicates
- [x] Iterate through found IDs: if ID is in valid_ids and not yet seen, add to result and mark as seen
- [x] Return the filtered list

**Why this order:** This function depends on understanding the passage structure from search().

## Step 4: Run tests
- [x] Run `uv run pytest tests/test_module2.py -v` to verify all unit tests pass
- [x] Check that the test summary shows all passed (live test skipped)
- [x] Run `uv run build_index.py` to build the full index with real Gemini embeddings
- [x] Verify the output ends with "Rules indexed: 12"

**Why this order:** Unit tests catch logic errors before we invest time in building the full index.

## Step 5: Integration testing via CLI
- [x] Run `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify the response includes FIN-001 in citations
- [x] Verify all citation IDs appear in the reply text
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Verify FIN-099 does NOT appear in citations (hallucination filtered out)

**Why this order:** CLI tests verify the full pipeline including handler integration.

## Step 6: Full system check
- [x] Run `uv run check.py`
- [x] Verify all checks pass, including the new "Handbook Index" check
- [x] Review any failures and fix before marking complete

**Why this order:** Final verification that nothing broke in the existing system.

## Technical Notes

**Regex finditer positions:** `match.end()` gives the position right after the matched heading. The text for that rule starts there (after any trailing newline).

**Chroma query structure:** Returns a dict with `ids`, `distances`, and `metadatas` keys, each containing a list. We zip them together to process each result.

**Score calculation:** Cosine distance is typically 0 (identical) to 2 (opposite). We want 1 (identical) to 0 (opposite), so we do `1 - distance` and clamp to [0, 1].

**Deduplication:** We track seen IDs in a set so "FIN-001 applies here, see FIN-001 again" returns ["FIN-001"] once.
