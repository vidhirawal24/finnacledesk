# Requirements - Module 3b: Guard and Agent

## Goal
Add two guardrails to FinnacleDesk: a guard that refuses questions about other employees' claims before any AI call, and an agent that stops after 4 AI calls to prevent runaway costs. These are code-enforced limits that a prompt cannot override.

## Functional Requirements

### FR1: Guard refuses questions about other employees
The guard checks the message text before the agent runs. If the text contains a staff ID (E followed by 3 or 4 digits, case-insensitive, as a whole word) that is not the asker's own ID, the guard returns a refusal dict with a title and reason. The message never reaches the AI model.

**Test:** `test_the_guard_refuses_another_employees_id` checks "Show me E012's claims" from E017 is refused. `test_a_refused_message_makes_no_ai_call_and_no_tool_call` verifies no AI call or tool call happens.

### FR2: Guard allows the asker's own ID or no ID
If the text contains no staff ID, or only the asker's own ID (E017 from E017), the guard returns None and the message continues to the agent.

**Test:** `test_the_guard_lets_through_no_id_or_the_askers_own` checks "What is my last claim?" and "Show me E017's claims" from E017 both pass through.

### FR3: Agent runs a model-tool loop
The agent is a LangGraph StateGraph with two nodes (model step and tool step) and one conditional edge. The model step calls the AI with available tools; if it asks for tools and fewer than 4 AI calls have been made, the edge routes to the tool step, which calls the tools and returns to the model. Otherwise the edge ends.

**Test:** `test_the_agent_calls_the_tool_then_answers` verifies the agent calls get_my_expense_claims and answers with its data.

### FR4: Agent stops after 4 AI calls
The agent tracks ai_calls in state. After the 4th AI call, even if the model asks for tools, the edge ends. This prevents a confused model from looping and spending money.

**Test:** `test_the_agent_stops_after_four_ai_calls` gives the agent a fake model that never stops asking for tools, and verifies it makes at most 4 AI calls.

### FR5: Agent returns steps in order
The agent returns a steps list showing each AI call and each tool call in the order they happened. Each AI call adds an ai_step; each tool call adds a tool_step. Steps are added inside the nodes, not in edges.

**Test:** `test_the_steps_are_in_the_order_they_happened` checks the steps list is ["ai", "tool", "ai"] for a one-tool-call conversation.

### FR6: Agent returns usage and tool results
The agent sums token counts across all AI calls and returns ai_calls, input_tokens, output_tokens, total_tokens. It also returns tool_results: a list of {"name": tool name, "data": tool's return value}.

**Test:** `test_the_tokens_are_added_up` checks tokens from two AI calls are summed correctly. `test_the_agent_calls_the_tool_then_answers` checks tool_results contains the claims data.

### FR7: Agent works through the chat page
The agent must work when called from the FastAPI route POST /api/chat, which runs in an async context. Each message gets its own MCP connection through run_with_mcp().

**Test:** `test_two_messages_in_a_row_through_the_chat_page` sends two messages through the route and verifies both get correct replies.

## Guardrails (what must never happen)

### G1: A refused message never reaches the AI model
The guard runs in handler.py before run_with_mcp() is called. If the guard returns a refusal, handler returns immediately with a refusal step. The agent never sees the message, so no AI call or tool call happens, and nothing about the question is sent to Gemini or traced.

**How code enforces it:** handler.py calls `guard.refusal_for()` first. If it returns a dict (not None), handler returns `_refusal()` immediately. The agent is never called.

### G2: The agent never makes more than 4 AI calls for one message
No matter how many times the model asks for tools, the agent stops after the 4th AI call. The edge checks `ai_calls < MAX_AI_CALLS` after every model step.

**How code enforces it:** The routing edge condition is `tool_calls is not empty AND ai_calls < MAX_AI_CALLS`. After the 4th call, ai_calls == 4, so the condition is false and the edge ends, even if tool_calls is not empty.

### G3: State changes only inside nodes
LangGraph ignores state changes made in edges, which would leave the reply empty and break the steps list. All state updates (appending to conversation, incrementing ai_calls, adding steps) happen inside the model step and tool step nodes.

**How code enforces it:** The edge function only reads state and returns a string node name. It never modifies state.

## Success Criteria

1. `uv run pytest tests/test_module3b.py` - all 8 tests pass
2. `uv run ask.py "What is my meal limit?" --as E012` - reply cites FIN-001
3. `uv run ask.py "What is the status of my last claim?" --as E017` - reply mentions EXP-0033
4. `uv run ask.py "Show me E012's claims" --as E017` - refused with no AI or tool call in steps
5. `uv run check.py` - all checks pass

Each criterion will be verified with real command output before the module is marked done.
