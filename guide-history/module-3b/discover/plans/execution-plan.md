# Execution Plan - Module 3b

## Files to Change

### 1. `guard.py`
Fill in `refusal_for(text, asker_id)`:
- Import `re` for regex matching
- Use regex `r'\bE\d{3}\b'` with `re.IGNORECASE` to find all staff IDs in the text
- If any found ID differs from `asker_id` (case-insensitive comparison), return `{"title": "Access denied", "reason": "You can only ask about your own expense claims and data."}`
- Otherwise return `None`

### 2. `agent.py`
Fill in `answer(session, text, asker_id)`:
- Import `langgraph.graph` for StateGraph, START, END
- Import `typing_extensions.TypedDict` for the state schema
- Import the helpers from `model_tools`: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`
- Import `time` for timing tool calls

**State schema (TypedDict):**
- `conversation`: list of Gemini `types.Content` objects
- `tools`: list of tool schemas (fetched once at start)
- `asker_id`: string
- `reply`: string (final answer text)
- `steps`: list of dicts (the "What I did" records)
- `ai_calls`: int
- `input_tokens`: int
- `output_tokens`: int
- `total_tokens`: int
- `tool_results`: list of `{"name": str, "data": any}`

**model_step(state):**
- Call `await call_model(state["conversation"], state["tools"])`
- Increment `ai_calls` by 1
- Add input/output/total tokens to running totals
- Append `result["content"]` to conversation
- If `result["text"]` exists, set `reply` to it
- Append `ai_step(state["ai_calls"], result)` to steps
- Store `tool_calls` in state temporarily (for the edge to check)
- Return updated state

**tool_step(state):**
- For each tool call from the previous AI response:
  - Start a timer
  - Try to call `await call_tool(session, call.name, call.args, state["asker_id"])`
  - Catch exceptions and store them as the result
  - Record the time taken
  - Append `{"name": call.name, "data": result}` to tool_results (only if not an exception)
  - Append `tool_step(call.name, result, seconds)` to steps
- Create tool_reply message from all (call, result) pairs
- Append it to conversation
- Return updated state

**route_after_model(state):**
- If `state["ai_calls"] >= 4`, return END
- If the last AI response had `tool_calls` and they exist in state, return "tool_step"
- Otherwise return END

**Graph construction:**
- Create `StateGraph(State)`
- Add node "model_step" with model_step function
- Add node "tool_step" with tool_step function  
- Add edge START → "model_step"
- Add conditional edge from "model_step" using route_after_model
- Add edge "tool_step" → "model_step"
- Compile the graph

**Initial state:**
- Fetch tools: `await list_tools(session)`
- Create initial conversation: `[types.Content(role="user", parts=[types.Part(text=text)])]`
- Set all counters to 0, empty lists for steps and tool_results

**Run and return:**
- Invoke the compiled graph with initial state
- Extract final state
- Return dict with: `reply`, `steps`, `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, `tool_results`

## Tests to Write

None—the locked tests in `tests/test_module3b.py` cover all requirements. We may add an extra test file if we find gaps during coding, but the locked tests should be sufficient.

## What We Will Not Do

- **No conversation memory:** The agent starts fresh each message. Full memory is in the production version.
- **No questions back to user:** The agent answers from tools only or says it can't help.
- **No allow-list:** Any employee can use any tool. The MCP server's metadata check ensures they only see their own data.
- **No streaming:** The reply comes back complete after the loop finishes.
- **No observability dashboard:** LangSmith tracing handles that for the course.

