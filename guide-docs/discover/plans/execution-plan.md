# Execution Plan - Module 1

## Summary
Implement the `call_gemini()` function body in `gemini_client.py`. This is a single-file change with one function implementation.

## Files to Change

### 1. `gemini_client.py` - Implement call_gemini() function
**Current state:** Function signature and docstring exist, body raises `NotImplementedError`

**Changes needed:**
- Replace the `raise NotImplementedError()` line with the full implementation
- Create a Gemini client using the API key from environment
- Build a retry-wrapped helper function that calls `generate_content()`
- Measure total duration including retries
- Extract token counts from response metadata
- Return dict with reply, usage_metadata, and duration
- Handle exceptions: retry on "overload"/"503", raise GeminiAPIError after 3 attempts

**Lines affected:** Approximately lines 32-34 (inside the function body)

## Files That Will NOT Change

The following files are explicitly out of scope per the requirements:
- `handler.py` - message handler (given, works as-is)
- `main.py` - FastAPI server (given, works as-is)
- `ask.py` - CLI tool (given, works as-is)
- `check.py` - validation script (given, works as-is)
- `ui/` - chat interface files (given, work as-is)
- `tests/test_module1.py` - locked test file (do not modify)
- `pyproject.toml` - dependencies and versions (given, keep as-is)
- `.env` - environment variables (never touched)

## Tests to Write

**No new test files needed.** The existing `tests/test_module1.py` provides complete coverage:
- `test_it_returns_the_answer` - verifies the response text is returned
- `test_it_returns_the_real_token_counts` - verifies token counts are accurate
- `test_it_sends_the_question_and_the_instruction` - verifies API call parameters
- `test_it_reports_how_long_the_call_took` - verifies duration is measured
- `test_a_failure_is_retried` - verifies retry behavior
- `test_it_gives_up_after_three_attempts` - verifies failure limit
- `test_live_gemini_answers` - optional live API test (skipped by default)

## Verification Steps

After implementation, verify in this order:

1. **Unit tests:** `uv run pytest tests/test_module1.py`
   - Expected: All tests pass except live test (skipped)
   - Verifies: Retry logic, token extraction, API call structure

2. **CLI tool with real API:** `uv run ask.py "What is FinnacleDesk?" --as E012`
   - Expected: JSON response with reply text and usage showing token counts > 0
   - Verifies: Real Gemini API integration works end-to-end

3. **System checks:** `uv run check.py`
   - Expected: All 7 checks pass (env, endpoints, Gemini, LangSmith, handler)
   - Verifies: Full system integration including server routes

4. **Manual chat page test:** Start server and test through web UI
   - Command: `uv run uvicorn main:app --host 127.0.0.1 --port 8000`
   - Test: Visit http://127.0.0.1:8000, send a message, verify response shows
   - Verifies: Handler integration and token display in UI

## Implementation Order

1. **Measure duration** - Start timer at function entry
2. **Create retry wrapper** - Inner function with @retry decorator that calls generate_content
3. **Call the wrapper** - Execute the retry-wrapped API call
4. **Extract response data** - Get text and token counts from response
5. **Calculate duration** - End timer
6. **Return result** - Build and return the dict with all three fields

## Edge Cases to Handle

- **Empty response text:** Return empty string, not None
- **Missing usage_metadata:** Should not happen with valid response, but code assumes it's present
- **Retry on specific errors only:** Only when exception message contains "overload" or "503"
- **Non-retryable errors:** Propagate immediately (e.g., invalid API key)

## What We Will NOT Do

- Multi-turn conversation (Module 3)
- Image support (future module)
- Custom logging beyond what's already in the file
- Response streaming
- Alternative AI models
- Caching or rate limiting
- Additional error types
- Performance optimization beyond retry logic
