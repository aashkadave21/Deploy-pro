"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing_extensions import TypedDict

from google.genai import types
from langgraph.graph import StateGraph, START, END
from mcp import ClientSession

from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class State(TypedDict):
    """State for the agent graph."""
    conversation: list[types.Content]
    tools: list[dict]
    asker_id: str
    reply: str
    steps: list[dict]
    ai_calls: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    tool_results: list[dict]
    tool_calls: list  # Temporary storage for routing


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    # Fetch tools from the MCP server
    tools = await list_tools(session)
    
    # Define the model step (captures session via closure)
    async def model_step(state: State) -> State:
        result = await call_model(state["conversation"], state["tools"])
        
        # Update state
        state["ai_calls"] += 1
        state["input_tokens"] += result["usage_metadata"]["input_tokens"]
        state["output_tokens"] += result["usage_metadata"]["output_tokens"]
        state["total_tokens"] += result["usage_metadata"]["total_tokens"]
        
        # Add AI's response to conversation
        state["conversation"].append(result["content"])
        
        # Update reply if the model gave text
        if result["text"]:
            state["reply"] = result["text"]
        
        # Add step record
        state["steps"].append(ai_step(state["ai_calls"], result))
        
        # Store tool calls for routing
        state["tool_calls"] = result["tool_calls"]
        
        return state
    
    # Define the tool step (captures session via closure)
    async def tool_step_func(state: State) -> State:
        tool_calls = state["tool_calls"]
        pairs = []
        
        for call in tool_calls:
            start = time.time()
            try:
                result = await call_tool(session, call.name, call.args, state["asker_id"])
                # Only add non-error results to tool_results
                state["tool_results"].append({"name": call.name, "data": result})
            except Exception as e:
                result = e
            
            seconds = round(time.time() - start, 2)
            state["steps"].append(tool_step(call.name, result, seconds))
            pairs.append((call, result))
        
        # Add tool results to conversation
        state["conversation"].append(tool_reply(pairs))
        
        # Clear tool_calls
        state["tool_calls"] = []
        
        return state
    
    # Define the routing edge (pure function, no state changes)
    def route_after_model(state: State) -> str:
        # Stop after MAX_AI_CALLS
        if state["ai_calls"] >= MAX_AI_CALLS:
            return END
        
        # If model requested tools, go to tool step
        if state.get("tool_calls"):
            return "tool_step"
        
        # Otherwise end
        return END
    
    # Build the graph
    graph = StateGraph(State)
    graph.add_node("model_step", model_step)
    graph.add_node("tool_step", tool_step_func)
    graph.add_edge(START, "model_step")
    graph.add_conditional_edges("model_step", route_after_model)
    graph.add_edge("tool_step", "model_step")
    
    compiled = graph.compile()
    
    # Initial state
    initial_state: State = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "tools": tools,
        "asker_id": asker_id,
        "reply": "",
        "steps": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
        "tool_calls": [],
    }
    
    # Run the graph
    final_state = await compiled.ainvoke(initial_state)
    
    # Return the required fields
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
