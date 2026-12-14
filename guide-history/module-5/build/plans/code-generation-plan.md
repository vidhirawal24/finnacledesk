# Module 5: Code Generation Plan

## Step 1: Implement sign() function
- [x] Import `hmac` and `hashlib` at the top of links.py
- [x] Convert payload string to bytes using UTF-8 encoding
- [x] Create HMAC-SHA256 using `hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Return the digest as lowercase hex using `.hexdigest()`
- [x] Verify: should return exactly 64 lowercase hex characters

**Why this step:** `sign()` is the foundation. Both `make_token()` and `check_token()` depend on it. The cryptographic signature is what prevents link forgery.

---

## Step 2: Implement make_token() function
- [x] Build the payload by joining claim_id, decision, and expires_at with dots
- [x] Call `sign(payload, key)` to get the signature
- [x] Return the payload with signature appended: `f"{payload}.{signature}"`
- [x] Verify: token should have exactly 4 dot-separated parts

**Why this step:** `make_token()` uses `sign()` to create complete tokens. We build it right after `sign()` so we can test the token format.

---

## Step 3: Implement check_token() function - Part A (Format validation)
- [x] Import `re` at the top of links.py for regex matching
- [x] Strip the token and split on dots
- [x] Check for exactly 4 parts; if not, return `("invalid", "", "")`
- [x] Extract claim_id, decision, expiry_str, and signature from parts
- [x] Validate claim_id matches `^EXP-\d+$` pattern
- [x] Validate decision is exactly "approve" or "reject"
- [x] Validate expiry_str is 1-12 digits
- [x] Validate signature is exactly 64 characters of `[0-9a-f]`
- [x] If any validation fails, return `("invalid", "", "")`

**Why this step:** Format validation comes first. We reject malformed tokens before doing any cryptographic work. This protects against crashes from unexpected input.

---

## Step 4: Implement check_token() function - Part B (Signature and expiry)
- [x] Convert expiry_str to int
- [x] Build the payload: `f"{claim_id}.{decision}.{expiry_str}"`
- [x] Call `sign(payload, key)` to compute the expected signature
- [x] Compare using `hmac.compare_digest(signature, expected_signature)`
- [x] If signatures don't match, return `("invalid", "", "")`
- [x] Check if `now >= expiry` (at-or-after means expired)
- [x] If expired, return `("expired", claim_id, decision)`
- [x] If all checks pass, return `("ok", claim_id, decision)`

**Why this step:** Signature verification uses constant-time comparison to prevent timing attacks. Expiry check comes last because an expired link might still be valid structurally, and we want to tell the user it expired rather than just saying "invalid."

---

## Step 5: Implement record_decision() function
- [x] Build the UPDATE query: `"UPDATE claims SET status = ?, decided_by = ? WHERE claim_id = ? AND status = 'manager_review'"`
- [x] Execute with parameters: `(new_status, 'manager', claim_id)`
- [x] Get the cursor from the execute call
- [x] Check `cursor.rowcount` to see if any row was updated
- [x] Return `True` if rowcount is 1 (first click), `False` if 0 (already decided)
- [x] Do not commit (approvals.py handles the transaction)

**Why this step:** The guarded UPDATE with the WHERE clause ensures atomicity. Only one concurrent click can find `status = 'manager_review'`. The row count tells us immediately whether we won the race, without needing a separate read query.

---

## Verification After All Steps
- [x] Run `uv run pytest tests/test_module5.py` - all tests should pass
- [x] Run `uv run pytest` - all earlier module tests should still pass
- [x] Run `uv run check.py` - should pass all checks

