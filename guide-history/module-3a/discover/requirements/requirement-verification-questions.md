# Requirement Verification Questions: Module 3a

## Assumptions I'm Making

1. **Data source**: The tool will read `data/expense_claims.csv` directly, not from a database, following the same pattern as the handbook search reads from files.

2. **Sort order**: "Newest first" means sorted by `submitted_on` date descending (most recent submission first), not by `expense_date`.

3. **Field inclusion**: All fields from the CSV (claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on) will be returned in the JSON.

4. **Empty result**: When an employee has no claims (or unknown employee_id), the tool returns an empty list `[]`, not an error.

5. **Date format**: The CSV already has dates in YYYY-MM-DD format, which will be preserved in the JSON output.

6. **Amount format**: The amounts are already numbers (not strings with currency symbols) representing rupees, which will be returned as-is.

## Questions

### Q1: CSV reading approach
Should the tool read and parse the CSV file each time it's called, or should we cache the data in memory when the server starts?

A. Read the CSV file on every tool call (simpler, always up-to-date)  
B. Load the CSV once when the server starts and keep it in memory (faster)  
C. Use a simple in-memory cache that refreshes periodically  
D. Other (please describe)

**Recommended: A** — Reading the CSV on each call is simpler and matches the module's teaching focus on tool security (the asker_id check), not on performance optimization.

[Answer]: A. Read the CSV file on every tool call. The file is small, and reading it each time ensures the results are always current. The tool must not accept any inputs. It should identify the employee making the request using `asker_id` from `_meta` and return only that employee's claims.

### Q2: decided_by field handling
The `decided_by` field is empty for pending claims (like EXP-0033). Should we:

A. Return it as an empty string as it appears in the CSV  
B. Return it as `null` in the JSON for empty values  
C. Omit the field entirely when it's empty  
D. Other (please describe)

**Recommended: A** — Keeping all fields consistent in structure makes the tool's output predictable for the AI model.

[Answer]: a - Keep it as an empty value. The tests check that every field is there.

### Q3: Error message wording
When a tool is called with no asker_id in the meta, what should the error message say?

A. "Missing asker_id in request metadata"  
B. "Cannot determine who is asking"  
C. "Unauthorized: asker identity required"  
D. Other (please describe)

**Recommended: A** — It's direct and helps with debugging, matching the technical tone of the test expectations.

[Answer]: a - A. "Missing asker_id in request metadata". The error message must explicitly contain the word "asker" so that the regression test passes.

### Q4: CSV file not found handling
If the expense_claims.csv file is missing, should the tool:

A. Raise a clear error that the data file is missing  
B. Return an empty list (treating it as "no claims exist")  
C. Log the error and return an empty list  
D. Other (please describe)

**Recommended: A** — A missing data file is a configuration problem that should be reported clearly, not hidden.

[Answer]: A. Raise a clear error indicating that the expense_claims.csv data file is missing. Do not silently return an empty list when the data file is unavailable.

### Q5: Invalid CSV data handling
If the CSV has a malformed row (missing fields, invalid date), should the tool:

A. Skip that row and continue processing valid rows  
B. Raise an error immediately  
C. Log a warning and skip that row  
D. Other (please describe)

**Recommended: B** — In a learning environment, it's better to surface data quality issues immediately rather than silently skipping them.

[Answer]:  B. Raise an error immediately if the CSV contains malformed rows, missing required fields, or invalid dates. Do not silently skip invalid data.


for newewst first do sorting by expense_date (expense occuring date)
