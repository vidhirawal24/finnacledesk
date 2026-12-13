# Code Generation Plan: Module 3a

## Steps

- [x] **Step 1**: Import the `csv` module and `Path` from `pathlib` at the top of `finnacle_mcp_server/server.py`

- [x] **Step 2**: Define the `GetMyExpenseClaimsInput` Pydantic model with no fields (empty class body or `pass`), placed after the `SearchHandbookInput` model

- [x] **Step 3**: Define the `get_my_expense_claims` function decorated with `@mcp.tool()`, with `ctx: Context` as the only parameter

- [x] **Step 4**: Write the tool's docstring describing what it returns (JSON list of claims, newest first), each field and format (dates YYYY-MM-DD, amounts in rupees), and that it takes no input

- [x] **Step 5**: Inside the function, read `asker_id` using `getattr(ctx.request_context.meta, "asker_id", None)`

- [x] **Step 6**: Check if `asker_id` is None; if so, raise `ValueError("Missing asker_id in request metadata")`

- [x] **Step 7**: Log the call using `logger.info("get_my_expense_claims called by %s", asker_id)`

- [x] **Step 8**: Construct the path to `data/expense_claims.csv` using `Path(__file__).parent.parent / "data" / "expense_claims.csv"`

- [x] **Step 9**: Check if the CSV file exists; if not, raise `FileNotFoundError` with a clear message

- [x] **Step 10**: Open and read the CSV file using `csv.DictReader` with UTF-8 encoding

- [x] **Step 11**: Filter rows where `row["employee_id"] == asker_id` into a list

- [x] **Step 12**: Sort the filtered claims by `submitted_on` date in descending order using `sorted()` with `reverse=True`

- [x] **Step 13**: Return the sorted claims as JSON using `json.dumps()` with `ensure_ascii=False`

- [x] **Step 14**: Run `uv run pytest tests/test_module3a.py` to verify all tests pass

- [x] **Step 15**: Run `uv run tools_check.py --as E017` to confirm it returns only EXP-0033

- [x] **Step 16**: Run `uv run tools_check.py --as E012` to confirm it returns only E012's claims (EXP-0031, EXP-0027)

- [x] **Step 17**: Run `uv run check.py` to verify the whole desk still works
