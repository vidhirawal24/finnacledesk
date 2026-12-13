# Requirements - Module 4: Claim Decision in Code

## Goal
Implement `decide_claim()` in `claim_rules.py`: a pure Python function that decides whether a confirmed expense claim should be approved, refused, or sent to a manager, using three finance rules. The decision must be made in code, not by an AI model, because code cannot be talked into changing its mind.

## Functional Requirements

### FR1: FIN-001 Meal limit by grade
The function checks if the claim amount is at or under the meal limit for the employee's grade. Each grade (1, 2, 3) has a limit in the rules dict. A claim at or under the limit passes; one rupee over fails. If the grade is empty or has no limit defined, the check fails.

**How it works:** Look up `rules["meal_limit"][claim["grade"]]`. If found, compare `claim["amount"] <= limit`. If the grade is `""` or not in the dict, the limit is unknown and the check fails.

**Test:** `test_exactly_at_the_meal_limit_passes` checks ₹2500 for grade 3 passes. `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval` checks ₹2501 fails and goes to manager_review. `test_the_limit_depends_on_the_grade` checks grade 1 and 2 have different limits. `test_no_known_limit_for_the_grade_goes_to_the_manager` checks grade `""` fails.

### FR2: FIN-003 Deadline (30 days)
The function checks if the expense date is at most `max_age_days` old (30 days). An expense exactly 30 days old passes; 31 days old is refused.

**How it works:** Parse `claim["expense_date"]` as a date, compute `(today - expense_date).days`, and check `<= rules["max_age_days"]`.

**Test:** `test_thirty_days_old_passes` checks 2026-11-09 to 2026-12-09 (30 days) passes. `test_thirty_one_days_old_is_refused_by_fin_003` checks 2026-11-08 to 2026-12-09 (31 days) is refused with decided_by "FIN-003".

### FR3: FIN-008 Duplicate detection
The function checks if an earlier claim from this employee has the same vendor and expense date. Vendors match ignoring capitals and extra spaces: `"Cafe  Aroma "` and `"CAFE AROMA"` are the same vendor.

**How it works:** Build a set of `(normalized_vendor, date)` pairs from `earlier_claims` once at the start. Normalize a vendor by converting to uppercase and collapsing whitespace to single spaces: `" ".join(vendor.split()).upper()`. Then check if `(normalized_vendor, expense_date)` is in the set.

**Test:** `test_a_duplicate_is_refused_by_fin_008` checks the same vendor and date is refused with decided_by "FIN-008". `test_same_vendor_on_another_day_is_not_a_duplicate` checks the same vendor on a different date passes.

### FR4: Decision priority
The function runs all three checks and records each in the checks list. The decision is made in this order:
1. If FIN-008 fails (duplicate), refuse with decided_by "FIN-008", even if FIN-003 also failed.
2. Else if FIN-003 fails (past deadline), refuse with decided_by "FIN-003".
3. Else if all three checks pass, approve with decided_by "AUTO-001".
4. Otherwise (FIN-001 failed or unknown limit), manager_review with decided_by `""`.

**How it works:** Check for duplicate first. If found, return refused/FIN-008. Then check deadline. If failed, return refused/FIN-003. Then check if all three passed. If yes, return approved/AUTO-001. Otherwise return manager_review/"".

**Test:** `test_a_duplicate_wins_over_the_deadline` checks a claim that is both duplicate and old is refused with FIN-008, not FIN-003. `test_a_claim_that_passes_all_three_rules_is_approved` checks all pass returns approved/AUTO-001.

### FR5: Check structure
Each check is a dict with four fields: `rule_id`, `name`, `checked` (a human-readable description of what was compared), and `passed` (True/False). The checks list always has three entries, in order: FIN-001, FIN-003, FIN-008.

**How it works:** Build each check dict with the rule_id (e.g. "FIN-001"), a short name (e.g. "Meal limit"), a description of what was compared (e.g. "₹2501 against limit ₹2500 for grade 3"), and the passed boolean.

**Test:** `test_each_check_says_what_was_compared` verifies every check has a non-empty `checked` string and a boolean `passed` value.

## Guardrails (what must never happen)

### G1: Anything not clearly fine never goes to approval
A claim over the meal limit, or from a grade with no known limit, must go to manager_review, never to approved. This prevents the function from approving a claim when the rule doesn't clearly allow it.

**How code enforces it:** The function only returns approved/AUTO-001 when all three checks pass. If the grade has no limit in the dict, FIN-001 fails, so the function returns manager_review/"" (step 4 of FR4).

**Test:** `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval` and `test_no_known_limit_for_the_grade_goes_to_the_manager` verify this.

### G2: The function is pure and testable
The function makes no AI calls, reads no files, opens no database, and reads no system clock. Everything it needs arrives as arguments. This makes it fast, testable with no setup, and impossible for an attacker to manipulate by changing data on disk or fooling a model.

**How code enforces it:** The function signature takes `claim`, `rules`, `earlier_claims`, and `today` as arguments. It calls no external functions except standard library date parsing and string methods. No imports of `google.generativeai`, `sqlite3`, `datetime.datetime.now()`, or file I/O.

**Test:** All tests in `test_module4.py` run with no `.env`, no database, and no Gemini key.

### G3: Duplicates are found efficiently
Checking for duplicates must be fast even if the employee has filed hundreds of claims. Building a set of (vendor, date) pairs once makes each check O(1), not O(n).

**How code enforces it:** The function builds a set (or dict with dummy values) from `earlier_claims` before the checks start. Each duplicate check is `(vendor, date) in earlier_set`, which is O(1) average case.

**Test:** No explicit performance test, but the design ensures scalability.

## How Requirements Will Be Tested

1. **Unit tests:** `uv run pytest tests/test_module4.py` runs 12 tests covering all three rules, boundary cases (exactly 30 days, exactly at limit), unknown grades, duplicates, and check structure.

2. **Integration test:** `uv run ask.py --receipt receipts/RC-14.png --as E012` reads a receipt, then `uv run ask.py "Yes, file it" --as E012` files it and checks the decision is approved with AUTO-001.

3. **All earlier tests:** `uv run pytest` verifies the change doesn't break modules 1-3.

4. **Linting:** `uv run check.py` verifies code style and type hints.

Each test will be run and the real output quoted before marking the module done.

