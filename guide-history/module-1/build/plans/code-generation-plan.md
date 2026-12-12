# Code Generation Plan - Module 1

## File: gemini_client.py

### Step 1: Set up timing and prepare for retry logic
- [x] Remove the `raise NotImplementedError()` line
- [x] Import `time` module at function start for duration measurement
- [x] Record start time using `time.time()`
- [x] Prepare to wrap the API call with tenacity retry decorator

**Why:** We need to measure the total time including any retries. Starting the timer first ensures we capture everything.

### Step 2: Define retry-wrapped API call helper function
- [x] Create inner function `_make_api_call()` that will be decorated with @retry
- [x] Apply `@retry` decorator with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`
- [x] Add custom retry condition: `retry=retry_if_exception(lambda e: "overload" in str(e).lower() or "503" in str(e))`
- [x] Inside the helper, create Gemini client: `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Call `client.models.generate_content()` with model, contents, and config parameters
- [x] Return the response object

**Why:** The @retry decorator needs to wrap the actual API call. By checking for "overload" or "503" in the exception message, we only retry transient server issues, not client errors like invalid keys.

### Step 3: Execute the API call with error handling
- [x] Wrap the helper call in try-except block
- [x] Call `_make_api_call()` to execute with retries
- [x] Catch all exceptions that exhaust retries
- [x] In except block, raise `GeminiAPIError("Failed to reach Gemini after 3 attempts")`

**Why:** After 3 failed attempts, tenacity will raise the last exception. We catch it and convert to GeminiAPIError as the requirements specify.

### Step 4: Extract response data
- [x] Get response text: `response.text if hasattr(response, 'text') and response.text else ""`
- [x] Access `response.usage_metadata` for token counts
- [x] Extract `prompt_token_count`, `candidates_token_count`, `total_token_count`
- [x] Build `usage_metadata` dict with keys: `input_tokens`, `output_tokens`, `total_tokens`

**Why:** We handle the case where text might be None or missing. Token counts come directly from Gemini's metadata - never estimated.

### Step 5: Calculate duration
- [x] Record end time using `time.time()`
- [x] Calculate duration: `end_time - start_time`

**Why:** This captures the total time including all retry delays, giving an accurate cost measure.

### Step 6: Return the result dictionary
- [x] Build return dict with three keys: `reply`, `usage_metadata`, `duration`
- [x] Ensure `reply` is a string (use empty string if text was None)
- [x] Ensure `usage_metadata` is a dict with the three token count keys
- [x] Ensure `duration` is a float

**Why:** The handler expects exactly this structure. The @traceable decorator reads usage_metadata for LangSmith cost tracking.

## Implementation Notes

**Retry decorator placement:** The @retry goes on an inner function, not the main `call_gemini()` function. This way we can time the whole operation including retries.

**Exception message checking:** We use `"overload" in str(e).lower() or "503" in str(e)` to match the student's choice of only retrying these specific errors.

**No logging:** Per the student's answer, we don't add any logging inside this function. The existing module-level logger is already configured.

**Keep @traceable:** The existing `@traceable` decorator on `call_gemini()` stays exactly as-is. It reads our returned `usage_metadata` dict automatically.

## Verification After Each Step

After completing all steps:
1. Run `uv run pytest tests/test_module1.py` - should pass all tests except live
2. If any test fails, identify which step's logic needs adjustment
3. Only proceed to full verification once all unit tests pass
