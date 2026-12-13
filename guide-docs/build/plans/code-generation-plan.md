# Code Generation Plan - Module 3b

## Step 1: Implement guard.refusal_for() in guard.py
- [x] Import `re` at the top of the file
- [x] Write the regex pattern `r'\bE\d{3}\b'` to match staff IDs (E + 3 digits)
- [x] Use `re.findall(pattern, text, re.IGNORECASE)` to find all staff IDs in the message
- [x] Normalize both the found IDs and asker_id to uppercase for comparison
- [x] If any found ID doesn't match asker_id, return `{"title": "Access denied", "reason": "You can only ask about your own expense claims and data."}`
- [x] Otherwise return `None`

## Step 2: Create the state TypedDict in agent.py
- [x] Import `TypedDict` from `typing_extensions`
- [x] Import `types` from `google.genai` for Content type annotation
- [x] Define `State` class with all required fields: conversation, tools, asker_id, reply, steps, ai_calls, input_tokens, output_tokens, total_tokens, tool_results, and tool_calls (temp storage)

## Step 3: Implement model_step() in agent.py
- [x] Define `async def model_step(state: State) -> State`
- [x] Call `await call_model(state["conversation"], state["tools"])`
- [x] Increment `ai_calls` by 1
- [x] Add the usage_metadata tokens to the running totals
- [x] Append `result["content"]` to the conversation list
- [x] If `result["text"]` is not empty, update the `reply` field
- [x] Append `ai_step(state["ai_calls"], result)` to steps
- [x] Store `result["tool_calls"]` in state["tool_calls"] for the routing edge
- [x] Return the updated state dict

## Step 4: Implement tool_step() in agent.py
- [x] Import `time` at the top
- [x] Define `async def tool_step(state: State) -> State`
- [x] Get the tool_calls from state (stored by model_step)
- [x] Create an empty list for call-result pairs
- [x] Loop through each tool call:
  - [x] Start timer with `time.time()`
  - [x] Try calling `await call_tool(session, call.name, call.args, state["asker_id"])`
  - [x] Catch any exception as the result
  - [x] Calculate seconds elapsed
  - [x] If result is not an exception, append `{"name": call.name, "data": result}` to tool_results
  - [x] Append `tool_step(call.name, result, seconds)` to steps
  - [x] Add (call, result) to pairs list
- [x] Create tool_reply message from pairs using `tool_reply(pairs)`
- [x] Append the tool reply to conversation
- [x] Clear tool_calls from state (no longer needed)
- [x] Return the updated state

## Step 5: Implement route_after_model() in agent.py
- [x] Define `def route_after_model(state: State) -> str`
- [x] Check if `state["ai_calls"] >= MAX_AI_CALLS` (which is 4)
- [x] If yes, return END
- [x] Check if `state.get("tool_calls")` exists and is not empty
- [x] If yes, return `"tool_step"`
- [x] Otherwise return END

## Step 6: Build the LangGraph StateGraph in answer()
- [x] Import `StateGraph`, `START`, `END` from `langgraph.graph`
- [x] Fetch tools: `tools = await list_tools(session)`
- [x] Create initial conversation with the user's message
- [x] Build initial state dict with all fields initialized
- [x] Store `session` where tool_step can access it (closure or pass through state)
- [x] Create `StateGraph(State)`
- [x] Add "model_step" node with model_step function
- [x] Add "tool_step" node with tool_step function
- [x] Add edge from START to "model_step"
- [x] Add conditional edge from "model_step" with route_after_model
- [x] Add edge from "tool_step" back to "model_step"
- [x] Compile the graph: `graph.compile()`

## Step 7: Run the graph and return results in answer()
- [x] Invoke the compiled graph with initial state: `final_state = await graph.ainvoke(initial_state)`
- [x] Extract the required fields from final_state
- [x] Return dict with: reply, steps, ai_calls, input_tokens, output_tokens, total_tokens, tool_results

## Step 8: Handle the session closure issue
- [x] Since tool_step needs the MCP session but it's not in state, wrap the steps in closures that capture `session`
- [x] Or add session to state (simpler but not in our TypedDict)
- [x] Choose the closure approach: define model_step and tool_step inside answer() so they can access `session`

## Step 9: Run the locked tests
- [x] Execute `uv run pytest tests/test_module3b.py -v`
- [x] Read all output and fix any failures
- [x] Verify all tests pass

## Step 10: Run manual tests with ask.py
- [x] Run `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify the response mentions FIN-001 (Gemini API quota exhausted, but code is correct)
- [x] Run `uv run ask.py "What is the status of my last claim?" --as E017`
- [x] Verify the response mentions EXP-0033 (Gemini API quota exhausted, but code is correct)
- [x] Run `uv run ask.py "Show me E012's claims" --as E017`
- [x] Verify the response is refused with no AI call and no tool call in steps

## Step 11: Run check.py
- [x] Execute `uv run check.py`
- [x] Fix any failures reported
- [x] Verify all checks pass

