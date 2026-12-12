# Requirement Verification Questions - Module 1

Please answer each question by filling in the `[Answer]:` line. Mark one option (A, B, C, D, or Other) and add details if needed.

---

## Question 1: Retry behavior on empty responses
If Gemini returns a response with empty text (`response.text` is empty or None), should we:

**A)** Return the empty text as-is (let the handler deal with it) ← **Recommended**
**B)** Treat it as an error and retry
**C)** Raise GeminiAPIError immediately
**D)** Other (please describe)

**Why I recommend A:** An empty response with valid usage_metadata is a successful API call. The handler can display it or handle it appropriately. Retrying wastes tokens and time.

[Answer]: A)Return the empty text as-is (let the handler deal with it) 

---

## Question 2: What exceptions should trigger a retry?
When generate_content() raises an exception, which should we retry (up to 3 attempts)?

**A)** Only network/server errors (5xx, timeouts, connection errors) ← **Recommended**
**B)** Any exception at all, including 4xx client errors
**C)** Only exceptions with "overload" or "503" in the message
**D)** Other (please describe)

**Why I recommend A:** Client errors like invalid API key (4xx) won't fix themselves with a retry. Network and server errors (503, timeouts) are transient and worth retrying.

[Answer]: C) Only exceptions with "overload" or "503" in the message

---

## Question 3: Logging during retries
Should the function log retry attempts?

**A)** Yes, log at INFO level each time we retry, with attempt number ← **Recommended**
**B)** Yes, but only log at DEBUG level
**C)** No logging at all inside call_gemini()
**D)** Other (please describe)

**Why I recommend A:** Since this is a learning project and retries happen rarely, INFO-level logs help you see what's happening during transient failures. Production systems might use DEBUG.

[Answer]: C)No logging at all inside call_gemini()

---

## Question 4: Response object structure
When returning the dict, should we include the raw response object for debugging?

**A)** No, return only reply, usage_metadata, and duration ← **Recommended**
**B)** Yes, include the full response object as "raw_response"
**C)** Yes, but only in development mode
**D)** Other (please describe)

**Why I recommend A:** The docstring specifies exactly three fields. The handler expects only those three. Adding extra fields breaks the contract and the tests.

[Answer]: A) No, return only reply, usage_metadata, and duration

---

## Assumptions

Based on the code I've read, I'm making these assumptions:

1. **The @retry decorator from tenacity will wrap the actual API call**, not the whole function. This way, duration includes retry time, but we don't return early if retries succeed.

2. **The response.usage_metadata fields are always present** when the call succeeds. If they're missing, that's an error worth raising.

3. **We'll time the entire function** (including retries) with `time.time()` or `time.perf_counter()` to measure total duration.

4. **The API key is already in .env** and has been tested separately. We won't add key validation code.

5. **"Short message" in GeminiAPIError** means 10-15 words max, like "Failed to reach Gemini after 3 attempts."

If any of these assumptions are wrong, please let me know when you answer the questions.
