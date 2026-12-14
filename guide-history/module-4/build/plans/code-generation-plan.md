# Code Generation Plan - Module 4: Claim Decision in Code

## Steps

### Step 1: Add vendor normalization helper function
- [x] Write `_normalize_vendor(vendor: str) -> str` above `decide_claim()`
- [x] Implementation: `return " ".join(vendor.split()).upper()`
- [x] This collapses whitespace to single spaces and converts to uppercase

### Step 2: Build the duplicate detection set
- [x] At the start of `decide_claim()`, create `earlier_set` from `earlier_claims`
- [x] Use a set comprehension: `{(_normalize_vendor(c["vendor"]), c["expense_date"]) for c in earlier_claims}`
- [x] This gives O(1) duplicate lookups

### Step 3: Parse the expense date
- [x] Convert `claim["expense_date"]` from string to date: `expense_date = date.fromisoformat(claim["expense_date"])`
- [x] This allows date arithmetic for the deadline check

### Step 4: Implement FIN-001 meal limit check
- [x] Look up the grade's limit: `limit = rules["meal_limit"].get(claim["grade"])`
- [x] If limit exists, check `claim["amount"] <= limit`
- [x] Build check dict with rule_id="FIN-001", name="Meal limit", checked=description of amount vs limit for grade, passed=boolean
- [x] The "checked" string should show the amount, limit, and grade (e.g. "₹2501 against limit ₹2500 for grade 3")

### Step 5: Implement FIN-003 deadline check
- [x] Calculate age: `age_days = (today - expense_date).days`
- [x] Check `age_days <= rules["max_age_days"]`
- [x] Build check dict with rule_id="FIN-003", name="Deadline", checked=description of age vs max_age_days, passed=boolean

### Step 6: Implement FIN-008 duplicate check
- [x] Normalize the claim's vendor: `normalized = _normalize_vendor(claim["vendor"])`
- [x] Check if `(normalized, claim["expense_date"])` is in `earlier_set`
- [x] Build check dict with rule_id="FIN-008", name="Duplicate", checked=description of what was compared, passed=boolean (True if NOT a duplicate)

### Step 7: Create the checks list
- [x] Put the three check dicts into a list: `checks = [fin001_check, fin003_check, fin008_check]`

### Step 8: Determine the decision and decided_by
- [x] If FIN-008 failed (duplicate): return `{"decision": "refused", "decided_by": "FIN-008", "checks": checks}`
- [x] Else if FIN-003 failed (deadline): return `{"decision": "refused", "decided_by": "FIN-003", "checks": checks}`
- [x] Else if all three passed: return `{"decision": "approved", "decided_by": "AUTO-001", "checks": checks}`
- [x] Else (FIN-001 failed or no limit): return `{"decision": "manager_review", "decided_by": "", "checks": checks}`

### Step 9: Remove the NotImplementedError
- [x] Delete the line `raise NotImplementedError("Module 4: fill in decide_claim()")`

## Implementation Notes

- **Formatting amounts:** Use `f"₹{amount:,.0f}"` for whole numbers, `f"₹{amount:,.2f}"` for decimals
- **Date formatting:** Use `expense_date.isoformat()` or `str(expense_date)` to show dates in YYYY-MM-DD
- **Check descriptions:** Each "checked" string should be clear enough for a manager to understand what was tested without reading code
- **Boolean clarity:** `passed=True` means the check passed (claim is good), `passed=False` means it failed (claim has an issue)

