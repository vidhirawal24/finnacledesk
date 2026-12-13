"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import Annotated, TypedDict

from google.genai import types
from langgraph.graph import END, StateGraph
from mcp import ClientSession

from model_tools import ai_step, call_model, call_tool, list_tools, tool_reply, tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """State tracked through the agent's execution."""
    conversation: list[types.Content]  # messages exchanged with the model
    ai_calls: int  # number of times we've called the model
    steps: list[dict]  # the "What I did" lines shown to the user
    tool_results: list[dict]  # each tool's name and data
    usage: dict  # input_tokens, output_tokens, total_tokens
    reply: str  # the final text answer
    last_tool_calls: list  # tool calls from last model response (for routing)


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
    
    # Define the model step node
    async def model_step(state: AgentState) -> dict:
        """Call the model with available tools and update state."""
        # Get available MCP tools
        tools = await list_tools(session)
        
        # Call the model
        result = await call_model(state["conversation"], tools)
        
        # Update conversation with model's response (unchanged, as Gemini needs it back)
        conversation = state["conversation"] + [result["content"]]
        
        # Increment AI call count
        ai_calls = state["ai_calls"] + 1
        
        # Add this AI call to steps
        steps = state["steps"] + [ai_step(ai_calls, result)]
        
        # Update token usage (sum with existing)
        usage = {
            "input_tokens": state["usage"]["input_tokens"] + result["usage_metadata"]["input_tokens"],
            "output_tokens": state["usage"]["output_tokens"] + result["usage_metadata"]["output_tokens"],
            "total_tokens": state["usage"]["total_tokens"] + result["usage_metadata"]["total_tokens"],
        }
        
        # Store the reply text (last one wins if we loop)
        reply = result["text"]
        
        # Store tool calls for the routing edge to read
        last_tool_calls = result["tool_calls"]
        
        return {
            "conversation": conversation,
            "ai_calls": ai_calls,
            "steps": steps,
            "usage": usage,
            "reply": reply,
            "last_tool_calls": last_tool_calls,
        }
    
    # Define the tool step node
    async def tools_node(state: AgentState) -> dict:
        """Call the tools the model requested and update state."""
        tool_calls = state["last_tool_calls"]
        calls_and_results = []
        steps = state["steps"].copy()
        tool_results = state["tool_results"].copy()
        
        for call in tool_calls:
            start = time.time()
            try:
                # Call the tool through MCP
                result = await call_tool(session, call.name, call.args, asker_id)
                calls_and_results.append((call, result))
                # Add successful tool result
                tool_results.append({"name": call.name, "data": result})
            except Exception as error:
                # Pass error to model through tool_reply
                calls_and_results.append((call, error))
                result = error
            
            # Add tool step (works for both success and error)
            elapsed = time.time() - start
            steps.append(tool_step(call.name, result, elapsed))
        
        # Create the tool reply message for Gemini
        tool_response = tool_reply(calls_and_results)
        conversation = state["conversation"] + [tool_response]
        
        return {
            "conversation": conversation,
            "steps": steps,
            "tool_results": tool_results,
            "last_tool_calls": [],  # Clear tool calls
        }
    
    # Define the routing edge
    def route_after_model(state: AgentState) -> str:
        """Route to tool_step if model wants tools and we haven't hit the limit, else END."""
        # Check if model asked for tools
        has_tool_calls = len(state["last_tool_calls"]) > 0
        
        # Check if we're under the limit
        under_limit = state["ai_calls"] < MAX_AI_CALLS
        
        # Only go to tools if both conditions are met
        if has_tool_calls and under_limit:
            return "tool_step"
        else:
            return END
    
    # Build the graph
    graph = StateGraph(AgentState)
    
    # Add nodes
    graph.add_node("model_step", model_step)
    graph.add_node("tool_step", tools_node)
    
    # Set entry point
    graph.set_entry_point("model_step")
    
    # Add conditional edge from model
    graph.add_conditional_edges(
        "model_step",
        route_after_model,
        {
            "tool_step": "tool_step",
            END: END,
        }
    )
    
    # Add edge from tool back to model
    graph.add_edge("tool_step", "model_step")
    
    # Compile the graph
    app = graph.compile()
    
    # Create initial state
    initial_state: AgentState = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "ai_calls": 0,
        "steps": [],
        "tool_results": [],
        "usage": {
            "input_tokens": 0,
            "output_tokens": 0,
            "total_tokens": 0,
        },
        "reply": "",
        "last_tool_calls": [],
    }
    
    # Run the graph
    final_state = await app.ainvoke(initial_state)
    
    # Return the required fields
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["usage"]["input_tokens"],
        "output_tokens": final_state["usage"]["output_tokens"],
        "total_tokens": final_state["usage"]["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
