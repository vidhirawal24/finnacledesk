# Execution Plan: Module 3a

## Files to Change

### 1. `finnacle_mcp_server/server.py`
**What changes:** Add the `get_my_expense_claims` tool after the `search_handbook` tool (at the comment "Module 3a: add the get_my_expense_claims tool below this line").

**What it does:**
- Declares an empty Pydantic input model (`GetMyExpenseClaimsInput`) with no fields
- Defines the tool function decorated with `@mcp.tool()`
- Reads `asker_id` from context metadata using `getattr()`
- Raises an error if `asker_id` is missing
- Reads `data/expense_claims.csv` using Python's `csv` module
- Filters claims where `employee_id` matches `asker_id`
- Sorts by `submitted_on` descending (newest first)
- Returns the filtered claims as JSON
- Logs the call to stderr using `logger.info()`

## Tests to Run

1. **Unit tests**: `uv run pytest tests/test_module3a.py` - verifies tool behavior
2. **Tool check E017**: `uv run tools_check.py --as E017` - confirms EXP-0033 returned
3. **Tool check E012**: `uv run tools_check.py --as E012` - confirms EXP-0027 and EXP-0031 returned
4. **Integration check**: `uv run check.py` - ensures the desk still works

## What We Will Not Do

- Not changing `mcp_runtime.py`, `handler.py`, `tests/test_module3a.py`, or any other given files
- Not adding a database or caching layer (reading CSV directly each time)
- Not building the agent that calls this tool (that's Module 3b)
- Not adding a web UI to display claims (chat page can't use this tool yet)
- Not changing the library versions (mcp stays at 1.30.0)
- Not adding extra tests to the locked test file (can add separate test file if needed)
