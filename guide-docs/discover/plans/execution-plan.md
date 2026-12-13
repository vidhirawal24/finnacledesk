# Execution Plan - Module 3b: Guard and Agent

## Files to change

### 1. guard.py
**What:** Fill in `refusal_for(text, asker_id)`

**Why:** This function enforces guardrail G1 - refusing questions about other employees before any AI call.

**How:** 
- Use a regex to find all staff IDs in the text: E followed by 3-4 digits, case-insensitive, as whole words
- Check if any found ID is different from asker_id (case-insensitive comparison)
- If yes, return `{"title": "...", "reason": "..."}` in plain words
- If no IDs found, or only the asker's own, return `None`

**Dependencies:** None - this is pure Python with no external calls

---

### 2. agent.py
**What:** Fill in `answer(session, text, asker_id)` as a LangGraph StateGraph

**Why:** This function implements the agent loop (FR3) with the 4-call limit (FR4, guardrail G2).

**How:**
- Import langgraph components: `StateGraph`, `END`
- Import TypedDict to define the state schema
- Define state with: conversation (list), ai_calls (int), steps (list), tool_results (list), usage (dict with input/output/total tokens), reply (str)
- Create StateGraph with that schema
- Add two nodes:
  - `model_step`: calls `list_tools()`, then `call_model()`, appends the model's content to conversation, increments ai_calls, adds ai_step, updates usage, saves reply text
  - `tool_step`: for each tool_call, calls `call_tool()`, adds tool_step, saves tool result; then appends `tool_reply()` to conversation
- Add conditional edge from model_step: if tool_calls and ai_calls < MAX_AI_CALLS, go to tool_step; else END
- Add edge from tool_step back to model_step
- Set model_step as entry point
- Compile the graph
- Invoke with initial state and return the final state's reply, steps, ai_calls, usage and tool_results

**Dependencies:** guard.py must work first (but handler calls guard before agent, so they can be filled in any order)

---

## Tests to write

No new test file needed. The locked test file `tests/test_module3b.py` already has all 8 tests.

---

## What we will NOT do

As stated in the module prompt:
- **No conversation memory** - each message starts fresh (that's in the full build)
- **No questions back to the user** - if the model can't answer, we just return empty reply
- **No YAML allow-list** - all MCP tools are available (allow-lists are in the full build)
- **No changes to given files** - mcp_runtime.py, model_tools.py, handler.py, tests/test_module3b.py stay as they are
- **No extra abstractions** - just fill the two functions as simply as possible

---

## Order of work

1. **guard.py** - simpler function, no async, good warmup
2. **agent.py** - the main piece, needs LangGraph setup
3. **Run tests** - `uv run pytest tests/test_module3b.py`
4. **Run ask.py examples** - verify the three success scenarios
5. **Run check.py** - verify all existing checks still pass

---

## Estimated complexity

- **guard.py**: ~10-15 lines - regex pattern, loop through matches, comparison
- **agent.py**: ~80-100 lines - state definition, two node functions, edge logic, graph setup
- **Total**: About 90-115 lines of new code

This is a small, focused module. The heavy lifting (MCP connection, model calls, tool calls) is already done in the given files.
