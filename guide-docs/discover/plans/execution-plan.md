# Execution Plan - Module 4: Claim Decision in Code

## Files to Change

### 1. `claim_rules.py` (modify)
Replace the `raise NotImplementedError` in `decide_claim()` with the implementation of the three rules. This is the only application code file that changes in this module.

**What will be added:**
- A helper function `_normalize_vendor(vendor: str) -> str` to collapse whitespace and convert to uppercase
- A set comprehension to build `earlier_set` from `earlier_claims` with normalized vendors
- Three check dicts for FIN-001, FIN-003, FIN-008, each with rule_id, name, checked, and passed
- Decision logic in priority order: duplicate → deadline → all pass → manager review
- Return dict with decision, decided_by, and checks list

**What will NOT be added:**
- No imports beyond what's already there (`from datetime import date`)
- No AI calls, file I/O, database queries, or system clock calls
- No logging or print statements (pure function)
- No validation of input data (the function assumes valid inputs per its contract)

## Tests to Write

No new test files needed. The module's locked tests in `tests/test_module4.py` cover all requirements:
- Boundary cases (exactly 30 days, exactly at limit)
- Over limit and no known limit → manager review
- Different grades have different limits
- Duplicate detection with space and case normalization
- Same vendor on different day is not a duplicate
- Duplicate wins over deadline when both fail
- Each check has non-empty "checked" string and boolean "passed"

## Tests to Run

1. **`uv run pytest tests/test_module4.py`** - all 12 tests must pass
2. **`uv run pytest`** - all earlier tests (modules 1-3) must still pass
3. **`uv run ask.py --receipt receipts/RC-14.png --as E012`** then **`uv run ask.py "Yes, file it" --as E012`** - must show "Approved automatically (AUTO-001)"
4. **`uv run check.py`** - all linting checks must pass

## What This Module Will NOT Do

- Not changing `claim_decision.py`, `claims_store.py`, `receipt_reader.py`, or any other given files
- Not changing the test file `tests/test_module4.py` (it's locked)
- Not adding new MCP tools or database tables
- Not adding logging or audit trails inside `decide_claim()` (that's the caller's job)
- Not handling edge cases like negative amounts or future dates (validation happens before this function)
- Not adding configuration files or environment variables

## Work Breakdown

This module has one unit of work: implementing `decide_claim()` with ~50 lines of Python. The function is self-contained and has no dependencies on other new code, so it can be written and tested in one pass.

