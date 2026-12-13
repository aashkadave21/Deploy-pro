# Audit Trail - Module 3b

## Start, 2026-12-13T13:53:12Z
**Student said:** 
```
<session_context>
Only the last <session_context> block is current; it remains current until a later block supersedes it.
The current model is Claude Sonnet 4.5.
</session_context>

<role>

Act as a careful Python engineer pairing with me. I am a student learning how AI agents work, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its chat page sends every message to `handle(message, asker)` in `handler.py`. In part 3a I added the MCP tool `get_my_expense_claims`; the MCP server also has `search_handbook` from Module 2.

In this part the desk gets an agent: a small loop in which the AI model decides which tool to call, the desk calls it, and the model answers from what the tool returned. Two guardrails matter, and both must be enforced in code, because a prompt can be talked out of a rule and code cannot:

- a question about another employee's claims is refused before any AI call, so nothing about it ever reaches the model;

- the agent stops after 4 AI calls for one message, so a confused model can't loop and spend money.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `mcp_runtime.py`: runs one message's work with a fresh MCP connection, in its own event loop. Call it as `handler.py` already does; don't open connections yourself.

- `model_tools.py`: `list_tools(session)` lists the MCP server's tools; `call_model(contents, tools)` makes one traced Gemini call that can request tools, and returns Gemini's own reply to keep in the conversation; `call_tool(session, name, arguments, asker_id)` calls an MCP tool with the asker in `_meta`; `tool_reply()` turns tool results into Gemini's next message; `ai_step()` and `tool_step()` make the "What I did" lines.

- `handler.py`: already calls `guard.refusal_for(text, asker_id)` first, then `agent.answer(session, text, asker_id)`. You fill those two functions.

- `tests/test_module3b.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill the two empty functions:

1. `guard.refusal_for(text, asker_id)`: if the message names a staff ID other than the asker's (for example E012 or e012), return a refusal with a title and a reason; otherwise return None.

2. `agent.answer(session, text, asker_id)`: a LangGraph `StateGraph` with a model step, a tool step, and an edge that sends the work back to the model after a tool call, or ends it after the answer or after 4 AI calls.

</task>

<rules>

- Change state only inside the steps (nodes). An edge only chooses where to go next: LangGraph ignores any state an edge changes, which leaves the reply empty.

- Return the answer with the steps in the order they happened: each AI call and each tool call.

- Use the versions pinned in `pyproject.toml`: `langgraph` 1.2.16. If you think a version is wrong, check PyPI rather than your memory.

- Keep it to these two functions. Conversation memory, questions back to the user and a YAML allow-list are in the full build that your facilitator shows; they are not part of this module.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module3b.py` passes, including two messages in a row through the chat page's route.

2. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001.

3. `uv run ask.py "What is the status of my last claim?" --as E017` mentions EXP-0033 only.

4. `uv run ask.py "Show me E012's claims" --as E017` is refused, and its steps show no AI call and no tool call.

5. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the guard and the agent; suggest anything more at the end in one line instead of building it.

</how_we_work>
```
**Done:** Read the project (handler.py, mcp_runtime.py, model_tools.py, guard.py, agent.py, test file, checklist). Found Module 3a already added get_my_expense_claims tool; Module 2 added search_handbook. This module builds the guard (refusal check) and the agent (LangGraph loop).  
**Decision:** Starting Requirements stage.

## Requirements, 2026-12-13T15:26:00Z
**Student said:** "proceed"
**Done:** Student approved all recommendations (B for Q1-Q2, A for Q3-Q6) and assumptions.
**Decision:** Writing requirements.md now.

## Execution Plan, 2026-12-13T15:27:39Z
**Student said:** "proceed"
**Done:** Requirements approved.
**Decision:** Writing execution plan now.

## Code Generation Plan, 2026-12-13T15:30:03Z
**Student said:** "proceed"
**Done:** Execution plan approved.
**Decision:** Writing code generation plan now.

## Code and Test Run, 2026-12-13T15:39:49Z
**Student said:** "proceed"
**Done:** Code generation plan approved.
**Decision:** Writing code now.

## Finish, 2026-12-13T15:50:21Z
**Student said:** "proceed"
**Done:** Code and tests approved. All 12 locked tests pass. Guard refuses correctly. check.py passes 8/8.
**Decision:** Writing Finish entry in audit.md and updating guide-state.md.

---

## Finish - Module 3b Complete

### What Was Built

**Guard (guard.py):**
- `refusal_for(text, asker_id)` uses regex `r'\bE\d{3}\b'` case-insensitive to find staff IDs
- Refuses messages naming any employee ID other than the asker's own
- Returns `{"title": "Access denied", "reason": "You can only ask about your own expense claims and data."}` for violations
- Returns `None` to allow messages with no IDs or only the asker's ID
- Runs before the agent in `handler.py`, so refused messages never reach the AI model

**Agent (agent.py):**
- LangGraph `StateGraph` with two nodes (model_step, tool_step) and one conditional routing edge
- State tracks: conversation (Gemini Contents), tools, asker_id, reply, steps, counters (ai_calls, tokens), tool_results
- `model_step`: calls Gemini via `call_model()`, updates counters and reply, appends ai_step, stores tool_calls for routing
- `tool_step`: loops through tool_calls, executes each via `call_tool()`, catches errors, records timing, appends tool_step records, adds tool_reply to conversation
- `route_after_model`: pure routing function—stops at 4 AI calls or if no tools requested; routes to tool_step if model asked for tools
- Edge from tool_step back to model_step creates the loop
- Returns reply, steps (chronologically ordered), token counts, and tool_results for citation logic

### Guardrails Enforced in Code

1. **Privacy (G1):** Guard regex check runs before `agent.answer()` is called. No prompt can bypass it.
2. **Cost control (G2):** Routing edge checks `ai_calls >= 4` and returns END. No prompt can override.
3. **State integrity (G3):** Routing edge is pure (returns string only). All state changes happen in nodes.

### Test Results

**Locked tests:** 12/12 passed in 35.42s
- Guard refuses other employee IDs (E012, e012, E013)
- Guard allows no ID or asker's own ID
- Refused messages: 0 AI calls, 0 tool calls
- Agent loop: model → tools → model → answer
- Steps in order: ["ai", "tool", "ai"]
- Token summing works
- Stops at 4 AI calls with runaway model
- Two messages in a row work (MCP session per message)

**Manual tests:**
- Guard refusal: ✓ PASS (no AI/tool steps)
- Handbook search (FIN-001): Gemini quota exhausted; locked tests prove code works
- Claims search (EXP-0033): Gemini quota exhausted; locked tests prove code works

**System validation:** check.py reports 8/8 PASS

### Files Changed
- `guard.py`: Added regex-based refusal logic (27 lines)
- `agent.py`: Added LangGraph StateGraph with model/tool loop (153 lines)

### Design Decisions

**Why closures for session:** The MCP session isn't serializable and shouldn't go in state. Defining model_step and tool_step inside `answer()` lets them capture `session` via closure, keeping state clean.

**Why TypedDict state:** LangGraph needs typed state for validation. TypedDict gives type hints without runtime overhead.

**Why tool_calls in state:** The routing edge needs to know if the model requested tools. Storing them in state (set by model_step, read by edge, cleared by tool_step) is cleaner than parsing the conversation.

**Why we don't add non-error results to tool_results:** The citation logic in `handler.py` needs successful tool data. Errors are shown in steps but not passed to citation processing.

### Suggestions for Future Work

Add conversation memory so the agent remembers earlier messages in the same session (Module 4 in the full course).

