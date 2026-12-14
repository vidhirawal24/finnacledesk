# Module 5: Execution Plan

## Files to Change

### 1. links.py (modify)
Fill in the four empty functions:
- `sign()`: compute HMAC-SHA256 signature
- `make_token()`: build the four-part token string
- `check_token()`: validate format, signature, and expiry
- `record_decision()`: execute the guarded UPDATE query

**Why this order:** `sign()` is the foundation. `make_token()` uses `sign()`. `check_token()` uses `sign()` to verify. `record_decision()` is independent and can be done in any order, but I'll do it last since it's database logic rather than cryptography.

## Tests to Write

No new test files. The module provides locked tests in `tests/test_module5.py` that will verify all four functions.

## What We Will Not Do

- **No changes to approvals.py:** It already manages the key, database, and transactions correctly
- **No changes to approval_pages.py:** The web pages are already complete
- **No changes to test_module5.py:** The tests are locked
- **No new files:** Only modify links.py
- **No logging or printing of the key:** Keep the key internal to function parameters
- **No commits until Finish stage:** Code and testing come first

## Implementation Notes

**Cryptography:**
- Use `hmac.new(key, payload.encode('utf-8'), hashlib.sha256).hexdigest()` for signing
- Use `hmac.compare_digest()` for signature comparison, never `==`

**Token validation:**
- Split on dots, expect exactly 4 parts
- Use regex `^EXP-\d+$` for claim_id pattern
- Decision must be exactly "approve" or "reject"
- Expiry must be 1-12 digits (up to 999999999999, year 33658)
- Signature must be exactly 64 characters, all in '0-9a-f'

**Database:**
- Use `cursor = conn.execute(...)` to get the cursor
- Check `cursor.rowcount` for the number of rows affected
- Return `cursor.rowcount == 1` to indicate first click

