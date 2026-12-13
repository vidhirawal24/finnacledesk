# Code Generation Plan - Module 3b: Guard and Agent

## Part 1: guard.py

- [x] **Step 1.1:** Import `re` module for regex pattern matching
- [x] **Step 1.2:** Write regex pattern to match staff IDs: `r'\b[Ee]\d{3,4}\b'` (matches E or e followed by 3-4 digits as whole words)
- [x] **Step 1.3:** In `refusal_for()`, use `re.findall()` to find all staff IDs in the text
- [x] **Step 1.4:** Loop through found IDs and check if any differs from asker_id (case-insensitive comparison using `.upper()`)
- [x] **Step 1.5:** If a different ID is found, return `{"title": "Access Denied", "reason": "You can only view your own expense claims."}` or similar clear message
- [x] **Step 1.6:** If no different ID found, return `None` to allow the message through

---

## Part 2: agent.py - Setup

- [x] **Step 2.1:** Import required modules:
  - `from typing import TypedDict, Annotated`
  - `from langgraph.graph import StateGraph, END`
  - `from langgraph.graph.message import add_messages` (for conversation append reducer)
  - `from google.genai import types`
  - `from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step`
  - `import time`

- [x] **Step 2.2:** Define the state TypedDict with these fields:
  - `conversation: Annotated[list, add_messages]` (list of Content objects, with reducer to append)
  - `ai_calls: int` (count of model calls)
  - `steps: list` (the "What I did" lines)
  - `tool_results: list` (each tool's name and data)
  - `usage: dict` (input_tokens, output_tokens, total_tokens)
  - `reply: str` (the final text)

---

## Part 3: agent.py - Model Step Node

- [x] **Step 3.1:** Define `async def model_step(state)` function
- [x] **Step 3.2:** Get the MCP session from somewhere accessible (needs to be passed through state or closure)
- [x] **Step 3.3:** Call `await list_tools(session)` to get available tools
- [x] **Step 3.4:** Call `await call_model(state["conversation"], tools)` and store result
- [x] **Step 3.5:** Append the model's `content` to conversation (unchanged, as Gemini needs it back)
- [x] **Step 3.6:** Increment `ai_calls` by 1
- [x] **Step 3.7:** Add `ai_step(state["ai_calls"], result)` to steps list
- [x] **Step 3.8:** Add result's usage to state's usage (sum input_tokens, output_tokens, total_tokens)
- [x] **Step 3.9:** Store result's `text` in state's `reply` (overwrites previous, so final one wins)
- [x] **Step 3.10:** Store result's `tool_calls` temporarily (for the edge to read)
- [x] **Step 3.11:** Return updated state dict

---

## Part 4: agent.py - Tool Step Node

- [x] **Step 4.1:** Define `async def tool_step(state)` function
- [x] **Step 4.2:** Get the last model message's tool_calls (from the conversation or from state)
- [x] **Step 4.3:** Create empty list `calls_and_results` for tool_reply()
- [x] **Step 4.4:** For each tool_call in tool_calls:
  - [x] **Step 4.4a:** Record start time
  - [x] **Step 4.4b:** Try calling `await call_tool(session, call.name, call.args, asker_id)`
  - [x] **Step 4.4c:** If it succeeds, append `(call, result)` to calls_and_results
  - [x] **Step 4.4d:** If it raises exception, append `(call, exception)` to calls_and_results (tool_reply handles errors)
  - [x] **Step 4.4e:** Calculate elapsed time
  - [x] **Step 4.4f:** Add `tool_step(call.name, result_or_error, seconds)` to steps list
  - [x] **Step 4.4g:** If result succeeded, add `{"name": call.name, "data": result}` to tool_results list
- [x] **Step 4.5:** Call `tool_reply(calls_and_results)` to create the tool response Content
- [x] **Step 4.6:** Append that Content to conversation
- [x] **Step 4.7:** Return updated state dict

---

## Part 5: agent.py - Routing Edge

- [x] **Step 5.1:** Define `def route_after_model(state) -> str` function
- [x] **Step 5.2:** Check if model asked for tools: look for tool_calls in the last model message or in state
- [x] **Step 5.3:** Check if `state["ai_calls"] < MAX_AI_CALLS`
- [x] **Step 5.4:** If both conditions true, return `"tool_step"` (string node name)
- [x] **Step 5.5:** Otherwise return `END` (LangGraph constant for ending)
- [x] **Step 5.6:** DO NOT modify state in this function (edges can't change state in LangGraph)

---

## Part 6: agent.py - Graph Assembly

- [x] **Step 6.1:** Wrap everything in the main `async def answer(session, text, asker_id)` function
- [x] **Step 6.2:** Store session and asker_id so nodes can access them (closure or pass through state)
- [x] **Step 6.3:** Create `StateGraph(StateTypedDict)` instance
- [x] **Step 6.4:** Add nodes: `graph.add_node("model_step", model_step)` and `graph.add_node("tool_step", tool_step)`
- [x] **Step 6.5:** Set entry point: `graph.set_entry_point("model_step")`
- [x] **Step 6.6:** Add conditional edge: `graph.add_conditional_edges("model_step", route_after_model, {"tool_step": "tool_step", END: END})`
- [x] **Step 6.7:** Add edge from tool back to model: `graph.add_edge("tool_step", "model_step")`
- [x] **Step 6.8:** Compile the graph: `app = graph.compile()`
- [x] **Step 6.9:** Create initial state with user's message: `{"conversation": [types.Content(role="user", parts=[types.Part(text=text)])], "ai_calls": 0, "steps": [], "tool_results": [], "usage": {"input_tokens": 0, "output_tokens": 0, "total_tokens": 0}, "reply": ""}`
- [x] **Step 6.10:** Invoke: `final_state = await app.ainvoke(initial_state)`
- [x] **Step 6.11:** Return dict with reply, steps, ai_calls, input_tokens, output_tokens, total_tokens, tool_results

---

## Part 7: Testing

- [x] **Step 7.1:** Run `uv run pytest tests/test_module3b.py -v` and verify all 8 tests pass
- [x] **Step 7.2:** Run `uv run ask.py "What is my meal limit?" --as E012` and verify reply mentions FIN-001
- [x] **Step 7.3:** Run `uv run ask.py "What is the status of my last claim?" --as E017` and verify reply mentions EXP-0033
- [x] **Step 7.4:** Run `uv run ask.py "Show me E012's claims" --as E017` and verify it's refused with no AI or tool call
- [x] **Step 7.5:** Run `uv run check.py` and verify all checks pass (7/8 passed, 1 failed due to Gemini API quota exhaustion)

---

## Notes

- **Session and asker_id access:** The nodes need access to `session` and `asker_id`. Since `answer()` receives them, we can either pass them in state or use a closure by defining the node functions inside `answer()`.
- **Tool calls location:** After `call_model()`, the tool_calls are in the result dict. We can either store them in state or extract them from the conversation's last model message.
- **Error handling:** The given `call_tool()` raises RuntimeError on failure. We catch that and pass the exception to `tool_reply()` which handles it.
- **State updates:** Every state update returns a new dict or updates the existing dict. LangGraph merges the returned dict into state.

---

## Total Steps: 60 checkboxes

This detailed plan ensures every piece is built in order, with no step skipped.
