# Module 2 Requirements: RAG over the Handbook

## Goal

Enable FinnacleDesk to answer Finance policy questions using the company handbook instead of Gemini's general knowledge. The desk searches the handbook for relevant rules, gives them to Gemini as context, and shows as sources only the rules that the search actually found. This lets the finance team verify every answer against the handbook.

## Functional Requirements

### FR1: Split handbook into searchable rules
The handbook is divided into individual rules, one passage per rule. Each rule has:
- **rule_id**: The rule's identifier (e.g., FIN-001, AUTO-001)
- **title**: The rule's name (e.g., "Meals")
- **text**: The rule's content, from the end of its heading to the start of the next heading
- **full_content**: The combined text that gets embedded: `"{rule_id} {title}\n\n{text}"`

The 12-rule handbook produces exactly 12 passages. Empty rules (heading with no content) are included with empty text.

**How tested:** `test_the_handbook_splits_into_its_12_rules()` and `test_each_rule_has_its_id_title_and_text()` verify the count, structure, and boundaries.

### FR2: Search by semantic similarity
Given a question, the system:
1. Embeds the question as a vector using Gemini's embedding model (task type RETRIEVAL_QUERY)
2. Queries the Chroma index for the TOP_K (5) closest passages using cosine similarity
3. Returns passages sorted best-match first, each with a score from 0 to 1

The score is `max(0.0, min(1.0, 1 - cosine_distance))`, so 1.0 means identical direction and 0.0 means completely dissimilar.

**How tested:** `test_the_closest_rule_comes_first()` and `test_passages_are_best_first_with_all_their_fields()` verify ordering, scoring, and field completeness.

### FR3: Filter citations to actually-found rules
When Gemini replies using the handbook context, it may cite rule IDs. The system:
1. Extracts all rule IDs from the reply text using the pattern `\b[A-Z]+-\d{3}\b`
2. Keeps only IDs that appear in the search results (the passages the vector search returned)
3. Returns them in the order they first appear in the reply, with no duplicates

A rule ID that Gemini invents (like FIN-099) but the search never found is never shown as a source.

**How tested:** `test_only_rule_ids_the_search_found_are_kept()` and `test_a_made_up_rule_is_never_shown_as_a_source()` verify filtering and ordering.

## Guardrails

### G1: No rule text leakage
A rule's text must stop at the next heading. Rule FIN-001's text must not contain "FIN-003" or any content from later rules. This ensures each passage represents exactly one rule, preventing context confusion.

**Enforcement:** The splitting logic finds all rule headings, then slices text between consecutive headings. Test `test_each_rule_has_its_id_title_and_text()` verifies that "FIN-003" does not appear in FIN-001's text.

### G2: Score bounds are strict
Every passage score must be in [0.0, 1.0]. No negative scores or scores above 1.0 are allowed, even if Chroma returns unusual distance values.

**Enforcement:** `max(0.0, min(1.0, 1 - distance))` clamps the calculated score. Test `test_passages_are_best_first_with_all_their_fields()` checks that all scores satisfy `0.0 <= s <= 1.0`.

### G3: Only verified sources are shown
The finance team must be able to trust that every source listed was actually in the search results. Gemini may hallucinate rule IDs; the system must filter them out.

**Enforcement:** `found_rule_ids()` builds a set of rule IDs from the passages, then keeps only reply-mentioned IDs in that set. Test `test_a_made_up_rule_is_never_shown_as_a_source()` simulates a hallucinated ID and verifies it doesn't appear in citations.

## Non-Functional Requirements

- **Performance:** Embedding one question and querying 12 passages takes under 2 seconds on a typical laptop with network access to Gemini API.
- **Accuracy:** The semantic search finds the correct rule (like FIN-001 for "meal limit") in the top 3 results.
- **Maintainability:** The three functions are independent: splitting, searching, and filtering. Each can be tested and debugged separately.
