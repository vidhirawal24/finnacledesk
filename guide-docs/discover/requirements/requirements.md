# Requirements: Module 3a - Expense Claims Tool

## Goal

Add a secure `get_my_expense_claims` tool to the MCP server that returns an employee's own expense claims. The tool enforces data privacy: employees see only their own claims, never another employee's data, because the tool learns who is asking from the system (the request metadata), not from the AI model.

## Functional Requirements

**FR1: Tool declaration**  
The tool `get_my_expense_claims` is declared in `finnacle_mcp_server/server.py` using the `@mcp.tool()` decorator, following the same pattern as `search_handbook`.

**FR2: No inputs**  
The tool accepts zero inputs. A Pydantic model with no fields validates this empty input, ensuring the AI model has no way to specify an employee ID in the tool's arguments.

**FR3: Identity from metadata**  
The tool reads `asker_id` from `ctx.request_context.meta` using `getattr(ctx.request_context.meta, "asker_id", None)`. The meta object is set by `mcp_runtime.py`, which passes the employee ID when calling the tool.

**FR4: Claims filtered by asker**  
The tool reads `data/expense_claims.csv`, filters rows where `employee_id` equals the `asker_id`, and returns only those claims as a JSON list.

**FR5: Sorted newest first**  
Claims are sorted by `submitted_on` date in descending order (most recent submission first).

**FR6: Complete field set**  
Each claim in the returned JSON includes all CSV fields: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by` (empty string when blank), and `submitted_on`. Dates remain in YYYY-MM-DD format; amounts are numbers representing rupees.

**FR7: Clear tool description**  
The tool's docstring describes what it returns for the AI model: a JSON list of the employee's expense claims, newest first, with each field and its format documented. It states that the tool takes no input.

**FR8: Logging to stderr**  
The tool logs to standard error only, using Python's `logging` module, never printing to stdout (which would break the MCP protocol).

## Guardrails

**G1: No cross-employee access**  
The tool's design makes it impossible for one employee to see another's claims. The `asker_id` comes from request metadata controlled by the system, never from tool arguments written by the AI model. Test: E017 calling the tool sees only claim EXP-0033; E012 sees only EXP-0027 and EXP-0031.

**G2: Missing asker rejected**  
If `asker_id` is not in the request metadata, the tool raises an error containing the word "asker". This prevents the tool from running without knowing who is asking. Test: a call with no metadata fails with an error message mentioning "asker".

**G3: Missing data file fails loudly**  
If `data/expense_claims.csv` does not exist, the tool raises a clear error stating the file is missing, rather than returning an empty list. This surfaces configuration problems immediately.

**G4: Invalid data fails loudly**  
If the CSV has malformed rows (missing fields, invalid dates), the tool raises an error immediately rather than silently skipping them. Data quality issues are surfaced, not hidden.

**G5: Unknown employee returns empty**  
If the `asker_id` is not found in the claims CSV (no claims for that employee), the tool returns an empty list `[]`, not an error. Test: calling with "E999" returns `[]`.

## How Requirements Will Be Tested

- **Unit tests**: `uv run pytest tests/test_module3a.py` verifies that the tool exists, accepts no inputs, returns only the asker's claims newest first, includes all required fields, and rejects calls with no asker.

- **Manual tool checks**: `uv run tools_check.py --as E017` and `--as E012` confirm the tool returns the correct claims for each employee through the MCP protocol.

- **Integration check**: `uv run check.py` confirms the whole desk still works after adding the tool.

- **Code review**: The checklist in `checklists/module-3a.md` confirms the implementation follows all rules (asker from meta, no inputs, stderr logging only, correct library versions).
