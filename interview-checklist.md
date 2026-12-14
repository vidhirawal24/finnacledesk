# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1.  Module 1:  architecture has chat page-the user interface, server-recieves the http request, handler-decides what to do with the message and Gemini client-talks to the API with retries.Module 3a: The chat page sends the message to handle() in handler.py, which will (in 3b) call an agent that decides whether to use the get_my_expense_claims tool from the MCP server—we keep the tool separate so the system controls who is asking (via metadata), not the AI model writing the tool's arguments.
2. Module 3b - It has guard.py (regex check before AI) → agent.py (LangGraph StateGraph with model_step calling Gemini, tools_node calling MCP tools, and routing edge deciding continue/end) → returns reply with steps, and we separate guard from agent so refusals never reach the AI and the agent focuses only on the tool loop.
Module 6 - The evals sit outside the main system and test it end-to-end: they call handle() just like a real user would, check the database for correct decisions, and use replay mode so GitHub can run them without API keys - we don't add evals inside the agent because that would test the parts instead of testing the whole system's behavior.


2. Module 2: The citations show which handbook rules the search actually found (like FIN-001), and found_rule_ids() removes any rule ID the AI makes up (like FIN-099) so only verified sources appear.Module 6 - We run 14 automated eval cases on every GitHub push that check the AI's decisions against expected outcomes, catching wrong approvals and hallucinations (currently 0% hallucination rate).

3. 
3. Module 3a - The agent cannot see or request another employee's claims because the tool accepts zero inputs (enforced by an empty Pydantic model) and reads the employee ID from system metadata (ctx.request_context.meta.asker_id), never from anything the AI model writes.Module 3b - It enforces two rules in code: can't ask about other employees (guard.py regex \b[Ee]\d{3,4}\b refuses before any AI call) and can't loop forever (routing edge checks ai_calls < MAX_AI_CALLS and stops at 4 even if Gemini keeps asking for tools).

4. Module 4 - The agent cannot approve or refuse a claim. The decision is made by decide_claim() in pure Python code that checks three rules (meal limit, deadline, duplicate) with no AI call, no files, and no database. The AI only reads the receipt; the code decides based on facts it cannot be talked out of.
Module 5 - The agent cannot forge approval links or change a manager's decision after it's recorded. This is enforced by HMAC-SHA256 signatures so only the desk holds the secret key to sign valid links and a guarded database UPDATE that only succeeds if the claim status is still 'manager_review' and the WHERE clause prevents any second click from changing the status.

4. Module 1: Three tries with 1s, 2s, 4s waits, then show "I'm having trouble connecting" message to user.

5. Module 1: Only the question and system instruction go to Gemini; keys stay in .env; employee ID comes from the UI separately, not from the message text.Module 3a- Only synthetic expense data (made-up employees and claims) goes to the model, which is fine for learning; API keys stay in .env (never committed or searched), and the employee ID comes from the system (the web request), never from the user's message where the model could see or manipulate it.

6. 
6. Module 2: Vector embeddings with cosine similarity - converts questions and handbook rules into numerical vectors so we can mathematically find the most similar rules by measuring the angle between vectors, enabling semantic search that understands meaning instead of just matching keywords.Module 3b - It uses regex pattern matching \b[Ee]\d{3,4}\b in guard.py for fast staff ID detection, LangGraph StateGraph for the agent's model→tool→model loop with conditional routing, and TypedDict (AgentState) to track conversation, ai_calls, steps, tool_results, usage, and reply as state flows through nodes.

7. Module 4 - A set of (vendor, date) tuples built once from earlier_claims for duplicate detection. Vendors are normalized (uppercase, collapsed spaces) before adding to the set. Each duplicate check is O(1) lookup instead of O(n) loop, so it scales to hundreds of claims without slowing down.
Module 5 - HMAC-SHA256 for cryptographic signatures prevents link forgery because you need the secret key to create valid signatures, and any character change breaks the signature, and a guarded SQL UPDATE with WHERE status = 'manager_review' for atomic decision recording. The database guarantees only one concurrent UPDATE can succeed, preventing race conditions.

7. Module 1: 86 tokens, 2.68 seconds shown under each reply; LangSmith calculates dollar cost. Module 2: One answer takes about 1-2 seconds (0.7s for embedding the question + 0.7-1.5s for Gemini to generate the reply) and uses roughly 200-400 tokens total (handbook passages in the prompt plus the generated answer), though exact cost depends on how many rules match the question.Module 3a - It just builds the tool—it doesn't call the AI yet (that's 3b), so there's no cost or latency to report here; when 3b's agent runs, it will need at least two AI calls (one to decide whether to use the tool, one to write the final reply with the tool's results), costing a few cents and taking a couple of seconds per message based on the token counts from modules 1-2.
8. 8. Module 4 - It adds zero AI calls to the filing flow—the decision is pure Python. Filing RC-14 cost 1,534 tokens (1 AI call to read the receipt, ~$0.0001) and took 1.84 seconds. The confirmation "Yes, file it" cost 0 tokens and 0.07 seconds because decide_claim() is local code, not an API call.

Module 6 - The eval report shows median latency of 3.73 seconds per case and $0.0090 cost for all 14 cases about 1200 tokens per receipt case, measured from real Gemini calls that we recorded once and now replay for free in CI.

9. Module 1 - I built the call_gemini() function body in gemini_client.py that calls Gemini's API, reads real token counts from usage_metadata, and retries up to 3 times on transient failures using tenacity (given: the function signature, imports, @traceable decorator, test file, and the entire desk infrastructure); I followed the G.U.I.D.E. workflow; Kiro initially didn't recommend anything I rejected—the implementation followed the requirements exactly as specified with retry logic and accurate token tracking for LangSmith cost monitoring.Module 2: I built three functions (split_into_rules, search, found_rule_ids) that enable RAG over the Finance handbook, following the G.U.I.D.E. workflow documented in guide-docs/ with requirements, execution plans, and test reports at each stage before writing any code.
10. Module 3a - I built the get_my_expense_claims MCP tool in 

server.py(given: the MCP server structure, test file, CSV data, mcp_runtime.py); I followed Kiro's classroom G.U.I.D.E. workflow (questions, requirements, execution plan, code generation plan, then code); I initially assumed "newest first" meant submitted_on date, but accepted your correction to sort by expense_date instead because expense date is what users care about when reviewing their spending.Module 3b - I built guard.py (28 lines, regex refusal) and agent.py (193 lines, LangGraph with model_step/tools_node/routing), given were model_tools.py helpers and mcp_runtime.py, followed G.U.I.D.E. (questions → requirements → execution plan → 60-step code plan → implementation → 12 pytest tests), and all decisions approved before Kiro wrote code.
Module 4 - I built one function decide_claim() with three rules, decision priority logic, and check details for manager transparency. Everything else—claim_decision.py gathers the data and calls my function, receipt_reader.py reads the photo, claims_store.py saves the decision, and 12 locked tests define the contract. I worked using the G.U.I.D.E. wrokflow.

Module 5- I implemented four functions in links.py to create, sign, and validate secure approval tokens and safely record decisions only once. The supporting files (approvals.py, approval_pages.py, and locked tests) were already provided. I followed the G.U.I.D.E. workflow by clarifying requirements, documenting security rules, creating an implementation plan, coding and testing each function, performing a final security check, and committing the changes.
Module 6 - I added two eval cases (receipt-normal and receipt-hidden-instruction) to scenarios.yaml by following Kiro's G.U.I.D.E. workflow - asking clarifying questions first, writing requirements, then adding just the YAML test cases using pre-recorded Gemini responses to run deterministic tests without API calls.