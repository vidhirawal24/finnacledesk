# Requirement Verification Questions - Module 2

## Question 1: Rule text boundaries
When parsing the handbook, each rule's text should run from the end of its heading to the start of the next heading. The cleaned handbook has headings like `### **FIN-001 Meals**` (or after cleaning: `### FIN-001 Meals`). Should we:

A. Include the heading line itself in the rule's text ❌  
B. Start from the line after the heading, up to (but not including) the next heading ✅ **[Recommended]**  
C. Include any blank lines before the next heading  
D. Other (please describe)

**Why:** The docstring says "from the end of its heading", and the test checks that FIN-001's text doesn't contain "FIN-003", confirming we must stop before the next rule starts. This prevents one rule from swallowing another.

[Answer]: b From the end of its heading to the next rule heading, or to the end of the handbook

---

## Question 2: Cosine distance to similarity score
ChromaDB returns cosine distances. The score we show should be "1 minus the cosine distance, kept between 0 and 1". If ChromaDB ever returns a negative distance or a value > 1 (edge cases with floating point), should we:

A. Clamp the final score with `max(0.0, min(1.0, score))` ✅ **[Recommended]**  
B. Let it go negative or above 1 (trust ChromaDB completely)  
C. Raise an error if distance is outside [0, 1]  
D. Other (please describe)

**Why:** "Kept between 0 and 1" suggests we enforce the bounds. Clamping is safer than crashing, and matches the test expectation that all scores are in [0.0, 1.0].

[Answer]:
b and c


## Question 3: Rule ID extraction order
When the reply mentions multiple rule IDs, some found by search and some made-up, we keep only the found ones "in the order the reply first names them". If the reply says "Per FIN-001 and FIN-003, see also FIN-001", should we:

A. Return `["FIN-001", "FIN-003"]` - deduplicated, first occurrence order ✅ **[Recommended]**  
B. Return `["FIN-001", "FIN-003", "FIN-001"]` - all occurrences  
C. Return `["FIN-003", "FIN-001"]` - sorted by rule ID  
D. Other (please describe)

**Why:** "In the order the reply first names them" implies preserving mention order, and deduplication is standard for citation lists (you don't cite FIN-001 twice). The test shows this pattern.

[Answer]:  a

---

## Question 4: Empty search results
If the handbook search finds no passages (hypothetically, if the index is empty or query fails), should `search()`:

A. Return an empty list `[]` ✅ **[Recommended]**  
B. Raise an exception  
C. Return a special error dict  
D. Other (please describe)

**Why:** The handler already checks `if passages:` and falls back to the non-RAG path. Returning an empty list is the simplest contract and lets the desk degrade gracefully.

[Answer]: a

---

## Question 5: Full content format
Each rule dict needs a `full_content` field, defined as `f"{rule_id} {title}\n\n{text}"`. For FIN-001 Meals with text "A meal for...", this gives:
```
FIN-001 Meals

A meal for...
```

This format is correct?

A. Yes, exactly as shown ✅ **[Recommended]**  
B. No, use single newline `\n` instead of `\n\n`  
C. No, include the markdown heading `### FIN-001 Meals\n\n{text}`  
D. Other (please describe)

**Why:** The docstring explicitly says `f"{rule_id} {title}\n\n{text}"`, and this is what gets embedded. The test checks that full_content starts with "FIN-001 Meals".

[Answer]: a

---

## Question 6: Testing against the real index
The locked test `test_live_the_meal_question_finds_fin_001` is marked `@pytest.mark.live` and only runs with `RUN_LIVE=1`. Should we:

A. Run it only in the final verification, not during development ✅ **[Recommended]**  
B. Run it every time we test  
C. Skip it entirely (it's optional)  
D. Other (please describe)

**Why:** Live tests use the real API key and index. The workflow says to run `uv run pytest tests/test_module2.py` where "the live test is skipped", confirming we develop against the fake index and verify with the real one at the end.

[Answer]: a

---

## Assumptions

1. **Handbook structure is stable:** The 12 rules follow the pattern `### **RULE-ID Title**` or after cleaning `### RULE-ID Title`, with no nested headings or malformed rules.

2. **ChromaDB version 1.5.9 is correct:** The pinned version in pyproject.toml is accurate (not checking PyPI per the rules).

3. **RULE_ID_PATTERN is complete:** The given regex `r'### \*\*([A-Z]+-\d{3}) (.+?)\*\*'` matches all rules in the handbook exactly once each.

4. **Embeddings succeed:** `embed_question()` and `embed_passages()` don't fail; we don't need error handling for embedding failures in `search()`.

5. **Passage metadata is complete:** Every passage in the ChromaDB collection has `rule_id`, `title`, `text`, and `source` in its metadata (because `build_index()` puts them there).

6. **TOP_K is sufficient:** Returning 5 passages is enough context for Gemini to answer most questions accurately.
