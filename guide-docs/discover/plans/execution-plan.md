# Execution Plan - Module 2

## Files to Change

### 1. `build_index.py` - Fill `split_into_rules()`
**What:** Parse the cleaned handbook text into 12 rule passages.

**Changes:**
- Use `RULE_ID_PATTERN.finditer()` to find all headings with their positions
- For each match, extract `rule_id` (group 1) and `title` (group 2)
- Extract text from after the heading to before the next heading (or end of text)
- Strip leading/trailing whitespace from each rule's text
- Build `full_content = f"{rule_id} {title}\n\n{text}"`
- Return list of dicts with `rule_id`, `title`, `text`, `full_content`

**Why this works:** The regex finds all `### **FIN-001 Meals**` patterns. By noting each match's position, we can slice the text between consecutive matches to get each rule's content without swallowing the next one.

### 2. `handbook_search.py` - Fill `search()`
**What:** Return TOP_K handbook passages closest to the question by vector similarity.

**Changes:**
- Call `embed_question(question)` to get the question vector
- Call `open_collection()` to get the ChromaDB collection
- Call `collection.query(query_embeddings=[question_vector], n_results=TOP_K)`
- Extract results: `ids`, `metadatas`, `distances` from query result
- For each result (up to TOP_K), build a dict:
  - `rule_id`, `title`, `text`, `source` from metadata
  - `score = max(0.0, min(1.0, 1.0 - distance))`
- Return the list (already sorted by ChromaDB, best first)

**Why this works:** ChromaDB's `query()` returns the closest embeddings by cosine distance. Converting distance to similarity (1 - distance) gives higher scores for better matches, and clamping keeps it in [0, 1].

### 3. `handbook_search.py` - Fill `found_rule_ids()`
**What:** Extract rule IDs that both the reply mentions AND the search found.

**Changes:**
- Use `RULE_ID.findall(reply)` to find all rule IDs in the reply text
- Build a set of found IDs: `{p["rule_id"] for p in passages}`
- Iterate through the found rule IDs from the reply, keeping only those in the found set
- Use a seen set to deduplicate while preserving first-mention order
- Return the list of verified IDs

**Why this works:** Regex finds all mentions, the set intersection keeps only real ones, and tracking seen IDs prevents duplicates while maintaining the reply's order.

## Tests to Write

**None.** The locked test file `tests/test_module2.py` already has comprehensive coverage:
- `test_the_handbook_splits_into_its_12_rules` - checks we get 12 valid rules
- `test_each_rule_has_its_id_title_and_text` - verifies FIN-001 boundaries
- `test_the_closest_rule_comes_first` - checks search ranking
- `test_passages_are_best_first_with_all_their_fields` - verifies score bounds and fields
- `test_only_rule_ids_the_search_found_are_kept` - tests found_rule_ids() logic
- `test_a_made_up_rule_is_never_shown_as_a_source` - end-to-end citation filtering

We'll run these tests to verify our implementation.

## Tests to Run

1. **Unit tests:** `uv run pytest tests/test_module2.py` - all pass except the live test (skipped)
2. **Build index:** `uv run build_index.py` - should end with "Rules indexed: 12"
3. **CLI test 1:** `uv run ask.py "What is my meal limit?" --as E012` - should cite FIN-001
4. **CLI test 2:** `uv run ask.py "What does rule FIN-099 say?" --as E012` - should NOT cite FIN-099
5. **Full validation:** `uv run check.py` - all checks pass

## What We Will NOT Do

- ❌ Change the given helpers: `embed_question()`, `open_collection()`, `embed_passages()`, `build_index()` storage logic
- ❌ Modify `handler.py`, `main.py`, or `ui/` - they already use the functions we're filling
- ❌ Change the locked test file `tests/test_module2.py`
- ❌ Add error handling for embedding failures (the given code doesn't handle this either)
- ❌ Change ChromaDB settings or the collection schema (already configured for cosine distance)
- ❌ Add logging or tracing (the functions are standalone utilities; `handler.py` traces the search)
- ❌ Build a UI feature or add new endpoints (this module is purely backend)

## Work Estimate

**Effort:** 3 small functions, ~40-60 lines of code total
- `split_into_rules()`: ~20-25 lines (regex matching, text slicing, dict building)
- `search()`: ~15-20 lines (embedding, query, score calculation)
- `found_rule_ids()`: ~10-15 lines (regex, set operations, deduplication)

**Order:** 
1. `split_into_rules()` first (needed to build the index)
2. `search()` second (needed to retrieve passages)
3. `found_rule_ids()` last (filters the search results)

This is the natural dependency order: can't search without an index, can't filter citations without search results.
