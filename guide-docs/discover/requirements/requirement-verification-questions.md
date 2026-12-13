# Requirements Verification Questions - Module 4

## Question 1: Date comparison boundary
When checking if a claim is within the 30-day deadline, should we:
- **A. Use calendar days (recommended)**: expense_date = 2026-11-09, today = 2026-12-09 is exactly 30 days old and passes
- B. Use business days only
- C. Use hours (30 days = 720 hours)
- D. Other (please describe)

**Recommended: A** - The docstring says "30 days passes, 31 fails" which suggests calendar days. This is clearest for employees filing claims.

[Answer]: a

## Question 2: Vendor matching edge cases
When comparing vendors ignoring capitals and spaces, should we:
- **A. Normalize to uppercase, collapse all whitespace to single spaces, strip ends (recommended)**:  
  `"Cafe  Aroma "` → `"CAFE AROMA"`, `"CAFE AROMA"` → `"CAFE AROMA"` (match)
- B. Remove all whitespace completely: `"CafeAroma"` matches `"Cafe Aroma"`
- C. Only strip leading/trailing spaces, preserve internal spaces as-is
- D. Other (please describe)

**Recommended: A** - The docstring example shows `"Cafe  Aroma"` matching `"CAFE AROMA"`, which means normalizing spaces between words, not removing them entirely.

[Answer]: a 

## Question 3: Order of refusal checks
If a claim is both a duplicate AND past the deadline, which decided_by should we return?
- **A. FIN-008 (duplicate) wins (recommended)**: The docstring says "a duplicate wins over the deadline" in the test name
- B. FIN-003 (deadline) wins because it comes first in the rule order
- C. Return both rules in an array
- D. Other (please describe)

**Recommended: A** - The test `test_a_duplicate_wins_over_the_deadline` explicitly checks this: a claim that is both duplicate and old should be refused with FIN-008, not FIN-003.

[Answer]: a

## Question 4: What counts as "not clearly fine"
Which of these scenarios should go to manager_review vs approval?
- A. Grade exists but no meal limit defined for it: **manager_review**
- B. Grade is an empty string "": **manager_review**
- C. Amount is exactly at the limit: **approved** (docstring says "at or under the limit")
- D. Amount is a decimal like 1234.56: **apply normal rules** (amount is a number)

**Recommended: all four as listed** - The docstring says "anything not clearly fine goes to manager review, never to approval", which means unknown grades or missing limits must go to review. The test confirms "exactly at the limit passes".

[Answer]:  A claim over the meal limit goes to manager_review, and so does a claim from a grade that has no limit on the rule card. Neither is ever approved. A claim exactly at the limit passes, and one rupee over goes to the manager.

## Question 5: Structure of the checks list
Each check should include which fields?
- **A. rule_id, name, checked, passed (recommended)**: matches the docstring return format exactly
- B. Add a "value" field showing the amount/date checked
- C. Add a "threshold" field showing the limit/deadline
- D. Other (please describe)

**Recommended: A** - The docstring specifies the exact format: `{"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}`. The "checked" field holds a human-readable description of what was compared.

[Answer]: a

## Question 6: Handling missing or invalid data
If `claim["expense_date"]` is not a valid date string, or `earlier_claims` contains a claim with a missing vendor, should we:
- **A. Let it raise an exception (recommended)**: the function should receive clean data from claim_decision.py
- B. Return manager_review for safety
- C. Skip invalid earlier claims when building the duplicate set
- D. Other (please describe)

**Recommended: A** - The docstring contract says decide_claim receives specific inputs in a specific shape. Data validation happens before this function is called (in claim_decision.py and the confirmation flow). Pure functions can assume their inputs are valid.

[Answer]: a

---

## Assumptions

1. **Date strings are YYYY-MM-DD format**: The docstring shows "2026-12-07", and we'll parse them with `datetime.date.fromisoformat()`.

2. **Amount is always a number**: The docstring says `amount` is "rupees, a number", so we can compare directly with `float()` if needed.

3. **Earlier claims list includes all claims except the current one**: The function doesn't need to filter out the claim being decided; `claim_decision.py` handles that.

4. **Vendor normalization is ASCII-safe**: Employee receipts are in English, so `.upper()` and `.split()` work correctly without Unicode edge cases.

5. **The three rules run in order but all checks are reported**: Even if FIN-001 fails (over limit → manager_review), we still run FIN-003 and FIN-008 and report all three in the checks list, so the manager sees the full picture.
