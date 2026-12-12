# Requirements - Module 1: Gemini API Integration

## Goal
Implement the `call_gemini()` function that sends a user's question to Google's Gemini API and returns the response with accurate token counts for cost tracking in LangSmith.

## Functional Requirements

### FR1: Make the API call correctly
The function must call Gemini using the google-genai library with these exact parameters:
- Create a client: `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- Call: `client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`

**Test:** `test_it_sends_the_question_and_the_instruction` verifies the model name, message text, and system instruction are passed correctly.

### FR2: Return the response with real token counts
The function must return a dict with three keys:
- `reply`: the text from `response.text` (empty string if None or missing)
- `usage_metadata`: a dict with keys `input_tokens`, `output_tokens`, `total_tokens`, read from the response's `usage_metadata.prompt_token_count`, `candidates_token_count`, `total_token_count`
- `duration`: float, the total seconds the call took including any retries

**Test:** `test_it_returns_the_real_token_counts` checks that token counts are present and accurate. `test_it_reports_how_long_the_call_took` checks duration is a non-negative number.

### FR3: Retry on transient failures
When `generate_content()` raises an exception containing "overload" or "503" in its message, retry up to 3 attempts total. Use tenacity's `@retry` decorator with:
- `stop_after_attempt(3)` - maximum 3 attempts
- `wait_exponential(multiplier=1, min=1, max=4)` - wait 1s, 2s, 4s between attempts

Do not retry client errors (invalid key, bad request) or other exceptions. Do not log retry attempts inside the function.

**Test:** `test_a_failure_is_retried` verifies a single transient failure is retried and succeeds. `test_it_gives_up_after_three_attempts` verifies we stop after 3 failed attempts.

### FR4: Raise GeminiAPIError after exhausting retries
If all 3 attempts fail, raise `GeminiAPIError` with a short message (10-15 words) describing the failure.

**Test:** `test_it_gives_up_after_three_attempts` expects GeminiAPIError after 3 failures.

### FR5: Handle empty responses gracefully
If Gemini returns a response with empty or None text, return it as an empty string in the `reply` field. Do not treat this as an error.

**Test:** `test_it_returns_the_answer` verifies the response text is returned correctly.

## Guardrails

### G1: Never expose the API key
The API key must only be read from `os.getenv("GEMINI_API_KEY")`. Never log it, print it, or write it to any file.

**Enforcement:** Code only uses `os.getenv()` to access the key. No logging of the client object or API key variable.

**Test:** Manual code review before commit. Run `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` on staged files - must print nothing.

### G2: Report actual token usage, never estimate
Token counts must be read directly from `response.usage_metadata`. Never calculate, estimate, or invent token counts.

**Enforcement:** Code reads `prompt_token_count`, `candidates_token_count`, and `total_token_count` from the response object only.

**Test:** `test_it_returns_the_real_token_counts` checks the exact values match what the response provided.

### G3: Preserve existing code structure
The function signature, return type, `@traceable` decorator, imports, `MODEL_NAME`, and `GeminiAPIError` class must remain unchanged. Only the function body changes.

**Enforcement:** Code changes only lines inside the `call_gemini()` function body.

**Test:** Manual review - verify no changes to imports, decorator, or other functions in the file.

## Success Criteria

The implementation is complete when:

1. **All unit tests pass:** `uv run pytest tests/test_module1.py` runs successfully (live test skipped)
2. **CLI tool works with real API:** `uv run ask.py "What is FinnacleDesk?" --as E012` returns a response with token counts > 0
3. **All system checks pass:** `uv run check.py` passes all 7 checks

## Out of Scope

- Multi-turn conversation handling (Module 3)
- Image attachment support (future module)
- Streaming responses
- Custom retry logic beyond the specified behavior
- Performance optimization
- Additional error types beyond GeminiAPIError
