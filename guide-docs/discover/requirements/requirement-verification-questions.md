# Requirements Verification Questions - Module 3b

## Q1: Staff ID pattern matching
When the guard checks for another employee's staff ID in a message, should it:

A. Match only exact uppercase format (E012) but not lowercase (e012)  
B. Match both uppercase and lowercase (E012, e012) ✓ **Recommended**  
C. Match partial patterns like "E12" or "employee 012"  
D. Other (please describe)

**Why B:** The task says "for example E012 or e012" and the test covers both cases. Users naturally type in lowercase sometimes.

[Answer]:B

---

## Q2: Multiple staff IDs in one message
If a message contains multiple staff IDs (e.g., "Compare E012's and E013's claims"), should the guard:

A. Refuse if ANY mentioned ID is not the asker's ✓ **Recommended**  
B. Refuse only if ALL mentioned IDs are not the asker's  
C. Allow it if the asker's ID is mentioned anywhere  
D. Other (please describe)

**Why A:** The guardrail's purpose is to prevent any access to another employee's data. If even one other ID is mentioned, refuse the whole message.

[Answer]: A

---

## Q3: Agent loop control - stopping at 4 AI calls
When the agent reaches 4 AI calls, should it:

A. Stop immediately and return whatever reply exists so far, even if empty ✓ **Recommended**  
B. Make one more tool call if the 4th AI call requested tools  
C. Wait for a final answer after the 4th AI call's tools run  
D. Other (please describe)

**Why A:** The requirement says "after 4 AI calls" and the test checks `model.calls <= 4`. The guardrail is about limiting AI calls (cost), so we stop right at 4.

[Answer]: A

---

## Q4: State management in LangGraph
The rule says "Change state only inside the steps (nodes)". Should the routing edge:

A. Only return the next node name as a string; all state updates happen in nodes ✓ **Recommended**  
B. Update counters like ai_calls in the edge, then route  
C. Create new state keys in the edge for routing decisions  
D. Other (please describe)

**Why A:** The task explicitly says "An edge only chooses where to go next: LangGraph ignores any state an edge changes, which leaves the reply empty." Edges must be pure routing logic.

[Answer]: A

---

## Q5: Steps ordering and content
The "steps" list should contain:

A. Only AI calls and tool calls, in the order they happened ✓ **Recommended**  
B. AI calls, tool calls, plus a "start" and "end" step  
C. Each step with full details like token counts and seconds  
D. Other (please describe)

**Why A:** The requirement says "the steps in the order they happened: each AI call and each tool call". The given `ai_step()` and `tool_step()` helpers format them. No extra steps needed.

[Answer]:A

---

## Q6: Tool call errors
If a tool call fails (raises an exception), should the agent:

A. Catch the error, tell the model about the failure, and let it continue or answer ✓ **Recommended**  
B. Stop immediately and return an error response  
C. Retry the tool call once before reporting failure  
D. Other (please describe)

**Why A:** The agent loop should be resilient. The model might ask for a different tool or answer based on what it already knows. `tool_step()` already formats errors.

[Answer]: A Tell the model. The given tool_reply() and tool_step() already handle a failed tool.

---

## Assumptions

1. **Staff ID format:** Always the letter E followed by exactly 3 digits (E012). The regex will be `\bE\d{3}\b` case-insensitive.

2. **Refusal wording:** The title and reason should be clear and professional, explaining that employees can only ask about their own data.

3. **LangGraph state keys:** The state TypedDict will track: `conversation` (list of Gemini Contents), `tools` (tool schemas), `asker_id`, `reply` (final text), `steps` (list), `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, and `tool_results` (for handler.py's citation logic).

4. **Model step:** Calls `model_tools.call_model()`, increments counters, appends its reply to conversation, adds an ai_step.

5. **Tool step:** Loops through the tool_calls from the previous AI response, calls each one via `model_tools.call_tool()`, collects results, appends tool_reply() to conversation, adds a tool_step for each call.

6. **Routing edge:** Checks if latest content has tool_calls and ai_calls < 4. If yes, go to tool step. Otherwise END.

7. **Starting the graph:** The first message in the conversation is the user's text as a Gemini Content. Tools list is fetched once at the start via `list_tools(session)`.

