# Module 2 - Requirements Verification Questions

## Question 1: Rule text boundaries
When splitting the handbook into rules, should the rule's text include the heading line itself, or only the content that follows the heading?

**Options:**
A. Include the heading line "### **FIN-001 Meals**" in the rule's text field
B. Only include content after the heading line (the paragraph that follows)
C. Include the heading in a simplified form like "FIN-001 Meals" (without markdown markers)
D. Other (please describe)

Answer : Extract text from immediately after the heading matched by RULE_ID_PATTERN until the next rule heading or end of handbook. Never include the next rule's heading or content.

---

## Question 2: Score clamping for negative distances
Chroma can return negative cosine distances when vectors point in very different directions. Should we clamp negative distances to produce a minimum score of 0.0?

**Options:**
A. Yes, clamp: score = max(0.0, 1 - distance)
B. No clamping needed; Chroma distances are always 0 to 2
C. Clamp both sides: score = max(0.0, min(1.0, 1 - distance))
D. Other (please describe)

**Recommended:** C  
**Why:** Cosine distance is typically 0 to 2, but clamping ensures the score stays strictly in [0, 1] as the spec requires.

[C]:

---

## Question 3: Order of rule IDs when reply mentions the same rule multiple times
If a reply mentions "FIN-001" three times, should it appear once or three times in the returned list?

**Options:**
A. Return each ID once, in the order it first appears in the reply
B. Return each mention, so FIN-001 appears three times
C. Return each ID once, sorted alphabetically
D. Other (please describe)

**Recommended:** A  
**Why:** The docstring says "in the order the reply first names them", and showing the same source three times adds no value to the finance team.

[A]:

---

## Question 4: Extracting rule IDs from reply text
The reply might have rule IDs in different contexts: "FIN-001 says...", "per FIN-001", "FIN-001." Should we extract IDs from all these forms?

**Options:**
A. Use the given RULE_ID pattern `\b[A-Z]+-\d{3}\b` to find all IDs in the text
B. Only extract IDs that appear with specific keywords like "per", "see", "rule"
C. Parse the reply as structured data with explicit citation markers
D. Other (please describe)

**Recommended:** A  
**Why:** The pattern with word boundaries captures rule IDs in any natural sentence context, and the given `RULE_ID` regex is already defined for this purpose.

[Answer - A]:

---

## Question 5: Handling empty or whitespace-only rule text
If the handbook has a rule heading followed immediately by another heading (no content between), should we include that rule with empty text or skip it?

**Options:**
A. Include it with an empty string for the text field
B. Skip rules that have no content
C. Raise an error; this indicates a malformed handbook
D. Other (please describe)

**Recommended:** A  
**Why:** The handbook might be edited this way temporarily. Including it with empty text lets the index build, though it won't match well in searches.

[A]:

---

## Question 6: TOP_K behavior when fewer rules exist
If the handbook has only 12 rules but TOP_K is 5, should search() always return exactly 5 results, or return all available results when there are fewer than TOP_K?

**Options:**
A. Return exactly TOP_K results, padding with None if needed
B. Return min(TOP_K, actual_results) - up to 5, but fewer if that's all there is
C. Return all results regardless of TOP_K
D. Other (please describe)

**Recommended:** B  
**Why:** Chroma's query with n_results=TOP_K returns up to TOP_K results. When the collection is small, it returns what exists (no padding).

[B]:

---

## Assumptions

1. **Handbook format is stable:** The handbook follows the pattern shown in the saved copy, with each rule starting with `### **RULE-ID Title**` and content following until the next heading or end of file.

2. **One passage per rule:** Each rule becomes exactly one vector in the index. We don't split long rules into smaller chunks.

3. **No multimodal content:** The handbook contains only text. Images, tables, or attachments are not expected.

4. **Case-sensitive rule IDs:** Rule IDs like "FIN-001" are uppercase letters, hyphen, three digits. We preserve the exact case.

5. **Search is synchronous:** Each search waits for Gemini to embed the question and Chroma to return results. No batching or caching.

6. **Score interpretation:** A score closer to 1.0 means the passage is more relevant. The finance team uses this to judge confidence in the answer.
