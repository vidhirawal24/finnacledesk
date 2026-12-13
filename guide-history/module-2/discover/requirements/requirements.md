# Requirements - Module 2: RAG over the Finance Handbook

## Goal

Enable FinnacleDesk to answer Finance questions using the company handbook as the source of truth, not Gemini's training data. The desk must retrieve relevant handbook passages, give them to Gemini as context, and show only verified citations—never made-up rule IDs like FIN-099.

This builds Retrieval-Augmented Generation (RAG): search finds the best passages by meaning (vector embeddings), Gemini answers from those passages, and the desk shows sources the search actually found.

## Functional Requirements

### FR1: Parse handbook into 12 rule passages
**What:** `split_into_rules()` in `build_index.py` splits the cleaned handbook text into one passage per rule.

**Details:** 
- Each rule starts with a heading matching the given `RULE_ID_PATTERN`: `### **FIN-001 Meals**` (or after cleaning: `### FIN-001 Meals`)
- Extract rule_id (e.g., "FIN-001") and title (e.g., "Meals") from the heading
- Text runs from the line after the heading to the line before the next heading (or end of file)
- Build `full_content = f"{rule_id} {title}\n\n{text}"` for embedding
- Return a list of dicts: `[{"rule_id": str, "title": str, "text": str, "full_content": str}, ...]`

**Test:** `test_the_handbook_splits_into_its_12_rules` checks we get 12 rules with valid IDs; `test_each_rule_has_its_id_title_and_text` verifies FIN-001's text contains "2,500" but not "FIN-003", confirming proper boundaries.

### FR2: Search for TOP_K most relevant passages
**What:** `search()` in `handbook_search.py` finds the 5 handbook passages closest to the question by meaning.

**Details:**
- Call `embed_question(question)` to get the question's vector
- Call `open_collection()` to get the ChromaDB collection
- Use `collection.query()` with the question embedding to get TOP_K results
- For each passage, build a dict with `rule_id`, `title`, `text`, `source` (from metadata) and `score`
- Score = `max(0.0, min(1.0, 1.0 - distance))` where distance is the cosine distance ChromaDB returns
- Return passages sorted best-first (highest score first)

**Test:** `test_the_closest_rule_comes_first` checks FIN-003 ranks first with score > 0.99 when the fake embedder points there; `test_passages_are_best_first_with_all_their_fields` verifies scores descend, stay in [0, 1], and all required fields exist.

### FR3: Extract only found rule IDs from reply
**What:** `found_rule_ids()` in `handbook_search.py` returns the rule IDs the AI reply mentions that the search actually found.

**Details:**
- Use the `RULE_ID` regex pattern (`r"\b[A-Z]+-\d{3}\b"`) to find all rule IDs in the reply
- Keep only IDs that appear in `passages` (check `passage["rule_id"]`)
- Return in the order the reply first mentions them, deduplicated
- If the reply mentions FIN-001 twice, return it once
- If the reply mentions FIN-099 but the search only found FIN-001 and FIN-003, FIN-099 is excluded

**Test:** `test_only_rule_ids_the_search_found_are_kept` confirms FIN-099 is filtered out; `test_a_made_up_rule_is_never_shown_as_a_source` does an end-to-end check through `handler.handle()`.

## Guardrails

### G1: No rule swallows the next one
**Risk:** If `split_into_rules()` doesn't stop at the next heading, one rule's text will include the next rule's content, breaking the 12-rule split and embedding wrong information.

**Enforcement:** Text runs from the line after the heading to the line before the next heading. The test verifies FIN-001's text doesn't contain "FIN-003".

### G2: Scores stay in [0, 1]
**Risk:** If ChromaDB returns unexpected distances (negative or > 1), unclamped scores could confuse the confidence logic in `handler.py`.

**Enforcement:** `score = max(0.0, min(1.0, 1.0 - distance))` clamps the result. The test checks `all(0.0 <= s <= 1.0 for s in scores)`.

### G3: Made-up rule IDs never shown as sources
**Risk:** If Gemini hallucinates a rule ID like FIN-099, and we don't filter it, the desk shows a fake citation the Finance team can't verify.

**Enforcement:** `found_rule_ids()` returns only IDs that appear in both the reply AND the search's passages. The handler uses this list to build the citations response. The test explicitly checks FIN-099 doesn't appear in citations.

### G4: No changes to given code
**Risk:** Altering `embed_question()`, `open_collection()`, the download, or the locked tests could break module integration or future modules.

**Enforcement:** Only `split_into_rules()`, `search()`, and `found_rule_ids()` are filled. The checklist verifies no other files change (except optional extra test files).

## How Requirements Are Tested

| Requirement | Test Method | Pass Criteria |
|-------------|-------------|---------------|
| FR1: 12 rules parsed | `pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules` | 12 dicts returned, each with valid rule_id, title, text, full_content |
| FR1: Rule boundaries | `pytest tests/test_module2.py::test_each_rule_has_its_id_title_and_text` | FIN-001's text has "2,500", not "FIN-003"; full_content starts "FIN-001 Meals" |
| FR2: Closest first | `pytest tests/test_module2.py::test_the_closest_rule_comes_first` | FIN-003 ranks first, score > 0.99 |
| FR2: Best-first order | `pytest tests/test_module2.py::test_passages_are_best_first_with_all_their_fields` | Scores descending, all in [0, 1], all fields present, len ≤ TOP_K |
| FR3: Filter made-up IDs | `pytest tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept` | FIN-099 excluded from result |
| FR3: End-to-end filtering | `pytest tests/test_module2.py::test_a_made_up_rule_is_never_shown_as_a_source` | handler.handle() citations list omits FIN-099 |
| G1, G2, G3, G4 | Same tests as above | Enforced by test assertions and code review |
| Integration | `uv run build_index.py` | Ends with "Rules indexed: 12" |
| Integration | `uv run ask.py "What is my meal limit?" --as E012` | Cites FIN-001; citations list only rules the reply names |
| Integration | `uv run ask.py "What does rule FIN-099 say?" --as E012` | No citation for FIN-099 |
| Integration | `uv run check.py` | All checks PASS |
