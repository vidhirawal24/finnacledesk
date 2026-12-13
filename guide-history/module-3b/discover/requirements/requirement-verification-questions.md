# Requirement Verification Questions - Module 3b

## Question 1: Staff ID pattern matching
When checking if a message names another employee's ID, should the guard:
- **A. Match only the exact pattern E followed by 3 digits (E012, e012)** - Recommended
- B. Also catch variations like "E-012" or "E 012"
- C. Also catch full words like "Employee 012"
- D. Other (please describe)

**Why I recommend A:** The tests show "E012" and "e012" as examples. Matching only the standard pattern keeps the guard simple and predictable, with no false positives from text like "pre012" or "line12".

[Answer]:  d- Match the letter E (case-insensitive), followed by exactly 3 or 4 digits, as a whole word. Do not match partial IDs embedded in other words.

---

## Question 2: LangGraph state structure
For the agent's state, should it track:
- **A. conversation (list of Content), ai_calls (int), steps (list), tool_results (list), usage (dict), reply (str)** - Recommended
- B. Only conversation and ai_calls, computing the rest at the end
- C. Add a "stop_reason" field to show why the agent ended
- D. Other (please describe)

**Why I recommend A:** The return dict needs reply, steps, ai_calls, tokens and tool_results. Tracking them in state as we go means each step adds its own work, making the logic clear. The edge can then decide whether to continue from the current ai_calls count.

[Answer]: A. Track conversation (list of Content), ai_calls (int), steps (list), tool_results (list), usage (dict), and reply (str). Everything returned by answer() must be built up step by step in the state so nothing is lost or out of order.

---

## Question 3: Routing edge logic
After the model step, the edge should send work to the tool step when:
- **A. tool_calls list is not empty AND ai_calls < MAX_AI_CALLS** - Recommended
- B. tool_calls list is not empty (ignore the limit in the edge)
- C. text is empty (meaning model wants tools)
- D. Other (please describe)

**Why I recommend A:** The guardrail is "stop after 4 AI calls". If the 4th call asks for tools but we've hit the limit, we should stop, not make a 5th call. Checking both conditions in the edge enforces the limit correctly.

[Answer]: A. Check whether tool_calls is not empty AND ai_calls < MAX_AI_CALLS. The edge runs immediately after the model step and only reads the AI call count. If both conditions are satisfied, go to the tool step; otherwise, end. After the tool step, always return to the model. Do not modify state inside the edge.

---

## Question 4: When the agent hits the limit
If the agent stops at 4 AI calls without getting a text reply (because the 4th call asked for tools), should the response:
- **A. Return reply="" and let handler.py show its "contact Finance team" fallback** - Recommended
- B. Add a step saying "Stopped at limit"
- C. Run the tools anyway and hope the model answers in a 5th call
- D. Other (please describe)

**Why I recommend A:** The test checks `model.calls <= 4`, meaning the agent must stop, not make a 5th call. The handler already has logic for empty replies: it shows "I couldn't answer that here. Please contact the Finance team." No extra message is needed.

[Answer]: A. Stop immediately after 4 AI calls, even if the fourth call has no text reply. Return reply="" and let handler.py display its existing fallback: "I couldn't answer that here. Please contact the Finance team." Do not make a fifth AI call.

---

## Question 5: Tool error handling
When a tool call fails (returns an Exception), should the agent:
- **A. Pass the error to the model in tool_reply() as the given helpers already do** - Recommended
- B. Stop immediately and return the error as the reply
- C. Skip that tool and continue with the others
- D. Other (please describe)

**Why I recommend A:** The given `tool_step()` and `tool_reply()` already handle errors: `tool_reply()` passes them to the model in the response. The model can then say "I couldn't retrieve that" or similar. This matches how real agents work: the model sees the error and decides what to tell the user.

[Answer]:  A. Pass tool errors to the model through tool_reply() as the provided helpers already handle them. The model should decide how to communicate the failure to the user.
 
---

## Assumptions

1. **Staff ID format:** Staff IDs are always one letter E followed by exactly 3 digits. Case-insensitive (E012 or e012).

2. **LangGraph version:** Using langgraph 1.2.16 as pinned in pyproject.toml. The StateGraph API in that version uses `add_node()`, `add_edge()`, `add_conditional_edges()`, and `compile()`.

3. **Conversation format:** The conversation starts with the user's message as `types.Content(role="user", parts=[types.Part(text=text)])`. After each model call, its returned `content` is appended unchanged (as the prompt says Gemini needs its own reply back unchanged).

4. **Tool metadata:** The given `call_tool(session, name, arguments, asker_id)` already adds the asker_id to `_meta`, so the agent just passes the asker_id through without putting it in the tool's arguments.

5. **Steps order:** Steps are added to the state list as work happens: ai_step after each model call, tool_step after each tool call. The edge doesn't add steps; only the nodes do.

6. **Token counting:** Each model call's usage is summed: input_tokens, output_tokens and total_tokens. Tool calls don't count tokens.

7. **No streaming:** The agent runs all steps to completion, then returns the final result. No streaming or partial updates.

8. **The guard runs before the agent:** handler.py calls guard.refusal_for() first. If it returns a refusal dict, handler returns immediately with a refusal step and no AI call or tool call. The agent never sees refused messages.
