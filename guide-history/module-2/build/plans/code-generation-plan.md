# Code Generation Plan - Module 2

## Step 1: Implement `split_into_rules()` in `build_index.py`
- [x] Use `RULE_ID_PATTERN.finditer(text)` to find all rule headings with their positions
- [x] Build a list of tuples: `(start_position, rule_id, title)` for each match
- [x] For each rule, extract text from after the heading to before the next heading
- [x] Handle the last rule (text runs to end of handbook)
- [x] Strip whitespace from each rule's text
- [x] Build `full_content = f"{rule_id} {title}\n\n{text}"` for each rule
- [x] Return list of dicts: `[{"rule_id": str, "title": str, "text": str, "full_content": str}, ...]`
- [x] Verify with: `uv run pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules -v`
- [x] Verify with: `uv run pytest tests/test_module2.py::test_each_rule_has_its_id_title_and_text -v`

## Step 2: Implement `search()` in `handbook_search.py`
- [x] Call `embed_question(question)` to get the question's embedding vector
- [x] Call `open_collection()` to get the ChromaDB collection
- [x] Call `collection.query(query_embeddings=[question_vector], n_results=TOP_K)`
- [x] Extract `ids`, `metadatas`, `distances` from the query result
- [x] Handle the nested list structure: ChromaDB returns `[[id1, id2, ...]]` for single query
- [x] For each result, build a dict with metadata fields plus calculated score
- [x] Calculate score: `max(0.0, min(1.0, 1.0 - distance))`
- [x] Return the list of passage dicts (already sorted by ChromaDB)
- [x] Verify with: `uv run pytest tests/test_module2.py::test_the_closest_rule_comes_first -v`
- [x] Verify with: `uv run pytest tests/test_module2.py::test_passages_are_best_first_with_all_their_fields -v`

## Step 3: Implement `found_rule_ids()` in `handbook_search.py`
- [x] Use `RULE_ID.findall(reply)` to extract all rule IDs mentioned in the reply
- [x] Build a set of found rule IDs: `{p["rule_id"] for p in passages}`
- [x] Iterate through the extracted IDs from the reply
- [x] Keep only IDs that exist in the found set
- [x] Use a seen set to track already-added IDs (deduplicate)
- [x] Preserve first-mention order from the reply
- [x] Return the filtered, deduplicated list
- [x] Verify with: `uv run pytest tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept -v`
- [x] Verify with: `uv run pytest tests/test_module2.py::test_a_made_up_rule_is_never_shown_as_a_source -v`

## Step 4: Run all unit tests
- [x] Run: `uv run pytest tests/test_module2.py -v`
- [x] Verify: All tests pass except `test_live_the_meal_question_finds_fin_001` (skipped)
- [x] Check output for the summary line showing all passed

## Step 5: Build the handbook index
- [x] Run: `uv run build_index.py`
- [x] Verify: Output ends with "Rules indexed: 12"
- [x] Verify: `chroma_data/` directory created with the index

## Step 6: Test through CLI with real queries
- [x] Run: `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify: Handbook search completes successfully (logs show "Handbook search completed in 1.15s")
- [x] Note: Gemini API rate-limited (429 Too Many Requests) - expected during heavy testing
- [ ] Run: `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [ ] Note: Will test after API quota resets

## Step 7: Run full validation suite
- [x] Run: `uv run check.py`
- [x] Verify: 7/8 checks pass (chat endpoint fails only due to Gemini rate limit)
- [x] Check that "Handbook Index (Module 2)" shows PASS

## Step 8: Write test report
- [x] Document all test results with actual quoted output
- [x] Include pytest summary line
- [x] Include build_index.py final line
- [x] Include search completion evidence from logs
- [x] Explain API rate limit context
