# Module 5: Requirement Verification Questions

## Question 1: Token format validation strictness
When checking a token's format, how strict should the validation be for the claim_id pattern?

**Options:**
- **A. Accept any claim_id pattern that matches EXP-[digits]** (Recommended)
- B. Accept any non-empty string as claim_id
- C. Only accept claim_ids that exist in the database
- D. Other (please describe)

**Why A:** The test shows `EXP-0035` as the pattern, and this matches the existing claim ID format. We validate structure here, not existence—the database check comes later when recording the decision.

[Answer]: a

---

## Question 2: Error handling in record_decision
If the database UPDATE fails for a reason other than "claim not waiting" (e.g., database locked, connection lost), what should record_decision() do?

**Options:**
- **A. Let the exception propagate to approvals.py** (Recommended)
- B. Return False
- C. Log the error and return False
- D. Other (please describe)

**Why A:** The docstring says this runs inside approvals.py's transaction. If something goes wrong, the exception lets approvals.py roll back properly. The row count of zero clearly distinguishes "already decided" from database errors.

[Answer]: a - "record_decision() is one UPDATE with WHERE claim_id = ? AND status = 'manager_review', and the row count says whether it changed a row. No separate read first. approvals.py commits; record_decision() doesn't."

---

## Question 3: Token expiry boundary condition
When a token's expiry equals the current time (expires_at == now), should it be considered expired?

**Options:**
- **A. Yes, treat equals as expired** (Recommended)
- B. No, treat equals as still valid
- C. Add a grace period (e.g., 1 second)
- D. Other (please describe)

**Why A:** The test `test_an_expired_link_is_refused` explicitly checks that `make_token("EXP-0035", "reject", NOW, KEY)` checked at time NOW returns `("expired", ...)`. This confirms that equals means expired.

[Answer]: a -  at or after the expiry it is expired.

---

## Question 4: Signature encoding
The signature should be HMAC-SHA256 as hex. Should it be uppercase or lowercase hex?

**Options:**
- **A. Lowercase** (Recommended)
- B. Uppercase
- C. Accept both when checking, produce lowercase when making
- D. Other (please describe)

**Why A:** The test `test_the_signature_is_hmac_sha256_in_hex` checks that the output contains only characters in `"0123456789abcdef"`, which is lowercase. The expected signature in the test is also all lowercase.

[Answer]: a

---

## Assumptions

1. **The secret key is always 32 bytes:** The tests use `KEY = b"k" * 32`, and `approvals.py` generates 32-byte keys with `secrets.token_bytes(32)`.

2. **The decision string is exactly "approve" or "reject":** The tests only use these two values, and `approvals.py` defines `DECISIONS = {"approve": "approved", "reject": "rejected"}`.

3. **UTF-8 encoding for HMAC payload:** Standard practice for string-to-bytes conversion in Python cryptography.

4. **record_decision updates exactly two fields:** `status` and `decided_by`, where `decided_by` is set to `'manager'`.

5. **Only links.py changes:** No modifications to the test file, approvals.py, or approval_pages.py as specified in the rules.

