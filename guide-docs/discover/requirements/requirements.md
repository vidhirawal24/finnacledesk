# Module 5: Requirements

## Goal

Fill in four functions in `links.py` to create and verify HMAC-SHA256 signed approval links for manager decisions, and record decisions atomically with "first click wins" logic.

## Functional Requirements

### FR1: Create a signature (sign function)
Return the HMAC-SHA256 signature of a payload string as 64 lowercase hexadecimal characters.
- **Input:** payload (str), key (bytes)
- **Output:** 64-character lowercase hex string
- **Test:** `test_the_signature_is_hmac_sha256_in_hex` checks known signature value and that different inputs or keys produce different signatures

### FR2: Create a token (make_token function)
Return a token in the format `claim_id.decision.expires_at.signature`, where the signature signs the first three parts.
- **Input:** claim_id (str), decision (str), expires_at (int), key (bytes)
- **Output:** token string with four dot-separated parts
- **Test:** `test_a_good_link_works` checks the token format and that check_token accepts it

### FR3: Verify a token (check_token function)
Check a token's format, signature and expiry. Return `(outcome, claim_id, decision)`.
- **Input:** token (str), key (bytes), now (int)
- **Output:** tuple with outcome ("ok", "invalid" or "expired"), claim_id and decision
- **Validation rules:**
  - Claim ID matches pattern `EXP-[digits]`
  - Decision is "approve" or "reject"
  - Expiry is 1-12 digits
  - Signature is exactly 64 hex characters
  - Signature matches payload using constant-time comparison (`hmac.compare_digest`)
  - Current time is before expiry (at-or-after means expired)
- **Invalid tokens:** wrong format or bad signature returns `("invalid", "", "")`
- **Expired tokens:** valid format and signature but now >= expiry returns `("expired", claim_id, decision)`
- **Tests:**
  - `test_a_good_link_works` checks valid token returns "ok"
  - `test_a_changed_letter_is_refused` checks any altered character returns "invalid"
  - `test_a_link_signed_with_another_key_is_refused` checks wrong key returns "invalid"
  - `test_a_badly_formed_token_is_refused` checks malformed tokens return "invalid"
  - `test_an_expired_link_is_refused` checks expired token returns "expired"

### FR4: Record a decision atomically (record_decision function)
Update the claim's status only if it is still waiting. Return True if this click was first, False otherwise.
- **Input:** conn (sqlite3.Connection), claim_id (str), new_status (str)
- **Output:** bool (True if decision recorded, False if already decided)
- **Implementation:** One UPDATE query with `WHERE claim_id = ? AND status = 'manager_review'`. Check `cursor.rowcount`: 1 means first click, 0 means already decided.
- **Does not commit:** approvals.py manages the transaction
- **Tests:**
  - `test_the_first_click_records_the_decision` checks first click returns True and updates the database
  - `test_a_second_click_changes_nothing` checks second click returns False and leaves database unchanged
  - `test_a_claim_that_is_not_waiting_is_never_changed` checks non-waiting claims are never updated

## Guardrails

### G1: Links cannot be forged
**What must never happen:** An attacker creates a valid link without the secret key, or alters a link (changing claim ID, decision, or expiry) without detection.
**How code enforces it:** HMAC-SHA256 cryptographic signature over `claim_id.decision.expires_at` with the secret key. Any change breaks the signature. Only approvals.py holds the key; it never leaves that file.

### G2: Timing attacks cannot reveal signature information
**What must never happen:** An attacker uses response time to learn which parts of a forged signature are correct.
**How code enforces it:** `hmac.compare_digest()` compares signatures in constant time, never `==`. Even if every byte is wrong, the function takes the same time as if only one byte differs.

### G3: Race conditions cannot record multiple decisions
**What must never happen:** Two clicks at the same instant both succeed, leaving the claim in an inconsistent state.
**How code enforces it:** One guarded UPDATE with `WHERE status = 'manager_review'`. The database's atomicity guarantees only one UPDATE can find the claim waiting. The row count tells us if we won the race.

### G4: The secret key is never exposed
**What must never happen:** The key appears in logs, test output, commits, or error messages.
**How code enforces it:** `data/approval.key` is in `.gitignore`. Functions receive the key as a parameter but never print, log or return it. The key check at Finish stage scans staged files for leaked keys.

## How Requirements Will Be Tested

1. **Unit tests:** `uv run pytest tests/test_module5.py` tests all four functions directly with known inputs and outputs
2. **Integration:** `uv run pytest` runs all tests including earlier modules to ensure nothing broke
3. **Command-line:** `uv run approvals.py list` and `uv run approvals.py decide "<link>"` test the full flow
4. **Static checks:** `uv run check.py` verifies code quality and patterns
5. **Key safety:** `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` confirms no keys in staged files

