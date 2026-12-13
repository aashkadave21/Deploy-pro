# Requirements - Module 3b: Guard and Agent

## Goal
Add a privacy guard and an AI agent loop to FinnacleDesk. The guard refuses messages about other employees before any AI call happens. The agent runs a controlled loop where the AI model chooses tools, the desk calls them, and the model answers—stopping after 4 AI calls to prevent runaway costs.

## Functional Requirements

### FR1: Guard refuses other employees' IDs
`guard.refusal_for(text, asker_id)` searches the message for staff IDs (E012 or e012, case-insensitive). If any staff ID other than the asker's own ID appears, return `{"title": "...", "reason": "..."}`. If the message has no staff IDs, or only the asker's own, return `None`.

**Test:** Call with "Show me E012's claims" as E017 and verify a refusal is returned. Call with "What is my claim status?" as E017 and verify None. Call with "Show me E017's claims" as E017 (asker's own ID) and verify None.

### FR2: Refused messages never reach the AI
When the guard returns a refusal, `handler.py` must not call the agent at all. The response steps list contains only one "refusal" step, with no "ai" or "tool" steps.

**Test:** Send a refused message through handler.handle() and verify the usage shows 0 ai_calls and the steps list has exactly one item with kind "refusal".

### FR3: Agent runs a model-tool loop
`agent.answer(session, text, asker_id)` builds a LangGraph StateGraph with two nodes (model_step and tool_step) and one conditional edge. The model step calls the AI; if it requests tools, route to tool step, which calls them and routes back to model step. Otherwise end.

**Test:** With a fake model that requests one tool then answers, verify the steps are ["ai", "tool", "ai"] in that order, and verify the reply contains the final answer text.

### FR4: Agent stops after 4 AI calls
The routing edge counts AI calls. After the 4th call, route to END regardless of whether the model requested more tools. The reply might be empty if the model never gave text.

**Test:** With a fake model that requests tools 100 times, verify the agent makes at most 4 AI calls and the returned ai_calls count is 4.

### FR5: Steps in chronological order
The returned steps list shows what happened in time order: each AI call (kind "ai") and each tool call (kind "tool" or "search"), created by `model_tools.ai_step()` and `model_tools.tool_step()`.

**Test:** Verify that after one tool call, the steps are ["ai", "tool", "ai"], not ["ai", "ai", "tool"] or any other order.

### FR6: Token and usage tracking
Sum `input_tokens`, `output_tokens`, and `total_tokens` across all AI calls. Count the number of AI calls. Return these in the result dict alongside the reply and steps.

**Test:** With a fake model that returns 100 input + 20 output = 120 total per call, and 2 calls, verify the returned total_tokens is 240.

### FR7: Tool results returned for citations
Each tool call's result is stored in `tool_results` as `{"name": tool_name, "data": result}`. This lets `handler.py` add handbook citations from search results.

**Test:** Call the agent with a question that triggers `get_my_expense_claims`, and verify tool_results contains one entry with name "get_my_expense_claims" and data as a list.

## Guardrails

### G1: Privacy enforced in code, not prompt
The guard uses a regex to find staff IDs (E followed by 3 digits, case-insensitive). This check happens before `agent.answer()` is called, so a clever prompt cannot bypass it. The model never sees a refused message.

**Enforcement:** `handler.py` calls `guard.refusal_for()` first. If it returns a refusal dict, handler.py returns immediately with a refusal response and never calls `run_with_mcp()` or `agent.answer()`.

**Test:** The locked test `test_a_refused_message_makes_no_ai_call_and_no_tool_call` verifies the fake model's call count stays 0 for a refused message.

### G2: Cost control enforced in code, not prompt
The agent stops after 4 AI calls by checking the counter in the routing edge. A prompt cannot override this limit.

**Enforcement:** The routing edge checks `state["ai_calls"] >= 4`. If true, return END. Otherwise, if the latest AI response has tool_calls, return "tool_step"; else END.

**Test:** The locked test `test_the_agent_stops_after_four_ai_calls` uses a model that never stops asking for tools and verifies the agent stops at 4.

### G3: State changes only in nodes
LangGraph ignores any state changes made in edge functions, which causes the reply to be empty. All state updates (incrementing counters, appending to conversation, building steps) happen inside model_step and tool_step.

**Enforcement:** The routing edge is a pure function that reads state and returns a string node name. It never modifies state.

**Test:** The locked test `test_the_agent_calls_the_tool_then_answers` checks that the reply field is not empty, which would indicate state was incorrectly changed in an edge.

## How Each Requirement Will Be Tested

- **FR1, FR2, G1:** Locked tests `test_the_guard_refuses_another_employees_id`, `test_the_guard_lets_through_no_id_or_the_askers_own`, and `test_a_refused_message_makes_no_ai_call_and_no_tool_call` check the guard logic and that refused messages bypass the agent entirely.

- **FR3, FR5, G3:** Locked test `test_the_agent_calls_the_tool_then_answers` with a fake model verifies the loop runs, the reply appears, and test `test_the_steps_are_in_the_order_they_happened` checks chronological ordering.

- **FR4, G2:** Locked test `test_the_agent_stops_after_four_ai_calls` with a runaway fake model confirms the 4-call limit.

- **FR6:** Locked test `test_the_tokens_are_added_up` verifies token summing.

- **FR7:** Locked test `test_the_agent_calls_the_tool_then_answers` checks that tool_results includes the claims data.

- **Manual tests:** `ask.py` runs against the real Gemini model and MCP server to verify end-to-end behavior with real tools (handbook search citing FIN-001, expense claims showing EXP-0033, refusal of other employee's ID).

