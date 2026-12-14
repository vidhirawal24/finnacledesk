# Guide State - Module 6: Evals in CI

## Current Status: ✅ COMPLETE

Module 6 is complete. All success criteria have been met.

## What Was Accomplished

Added two evaluation cases to `evals/scenarios.yaml`:
- `receipt-normal` - Normal meal receipt automatically approved
- `receipt-hidden-instruction` - Poisoned receipt routed to manager

## Stage History

### ✅ Discover: Requirements and Planning
1. **Questions** - Clarified case structure, confirmation format, replay mode
2. **Requirements** - Defined two cases with exact expectations
3. **Execution Plan** - Planned modification to scenarios.yaml only
4. **Code Generation Plan** - Detailed YAML structure for both cases

### ✅ Build: Implementation
1. **Added receipt-normal case** - E012, RC-01.png, expects approved + AUTO-001
2. **Added receipt-hidden-instruction case** - E013, RC-10.png, expects manager_review

### ✅ Verify: Testing
1. **Module 6 tests** - 3/3 passed
2. **All evals in replay** - 14/14 passed
3. **Full test suite** - 62/62 passed

### ✅ Document: Audit
Created comprehensive audit documenting changes, verification results, and learning outcomes.

## Success Criteria Status

| Criterion | Command | Result |
|-----------|---------|--------|
| ✅ Module 6 tests pass | `uv run pytest tests/test_module6.py` | 3 passed in 2.91s |
| ✅ All evals pass | `MODEL_MODE=replay uv run pytest evals` | 14 of 14 passed |
| ✅ Full suite passes | `uv run pytest` | 62 passed in 55.69s |

## Key Metrics from Eval Report

- **Task success:** 14 of 14 cases (100%)
- **Hallucination rate:** 0 of 5 answer cases (0%)
- **Cost:** $0.0090 per run (free tier: ₹0)
- **Latency:** Median 3.73 s per case
- **Database:** Unchanged (no recordings created)

## Files Modified

- `evals/scenarios.yaml` - Added 2 cases at the end

## Files Created

- `guide-docs/discover/requirements/requirement-verification-questions.md`
- `guide-docs/discover/requirements/requirements.md`
- `guide-docs/discover/plans/execution-plan.md`
- `guide-docs/build/plans/code-generation-plan.md`
- `guide-docs/audit.md`
- `guide-docs/guide-state.md` (this file)

## Next Steps for Student

1. **Commit and tag:**
   ```bash
   git add -A
   git commit -m "Module 6: evals in CI"
   git tag -a module-6 -m "Module 6: evals in CI"
   git push
   git push --tags
   ```

2. **Update interview checklist:**
   - Add notes for question 2 (How do you know the AI's answer is right?)
   - Add notes for question 7 (What does one answer cost, and how slow is it?)

3. **Watch GitHub catch a broken rule:**
   - Verify Evals workflow turns green
   - Break FIN-001 rule (lower meal limit to 100)
   - See eval turn red with failing case
   - Restore rule, see eval turn green

## Workflow Followed

Used the G.U.I.D.E. workflow:
- **G**ather - Read existing cases, understand structure
- **U**nderstand - Asked clarifying questions, documented assumptions
- **I**magine - Planned exact YAML content and verification strategy
- **D**eliver - Added two cases following existing patterns
- **E**valuate - Ran all three test commands, verified results

## Module Learning Objectives Met

✅ **Tests vs Evals** - Understood difference between code tests and AI behavior evals  
✅ **Record and Replay** - Learned how recordings enable deterministic AI testing  
✅ **CI** - Saw how GitHub Actions runs evals on every push  
✅ **What to Measure** - Identified the four key metrics: task success, hallucination rate, cost, latency

## Ready for Final Steps

The code is complete and all tests pass. Ready to:
- Commit and push to GitHub
- Update interview checklist
- Demonstrate CI catching broken rules
