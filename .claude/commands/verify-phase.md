---
description: Run pre-compaction verification checklist
argument-hint: (none)
---

# Phase Verification Command

Run comprehensive verification checks to confirm phase is ready for completion and compaction.

## Your Task

Follow the **PRE_COMPACTION_CHECKLIST.md** exactly:

1. **Check 1: All Tasks Complete**
   - Read IMPLEMENTATION_PLAN.md for current phase
   - Verify all tasks marked [x]
   - Count: X/X complete (should be 100%)

2. **Check 2: Completion Report Exists**
   - Look for `docs/PHASE_X_COMPLETION.md`
   - Verify it follows PHASE_COMPLETION_TEMPLATE.md structure
   - Check all sections filled (no placeholders)

3. **Check 3: TodoWrite Cleared**
   - Verify TodoWrite has no "in_progress" or "pending" items
   - All current phase tasks marked "completed"

4. **Check 4: Tests Passing** (if applicable)
   - Run test suite: `pytest` or relevant command
   - Verify: All tests pass, no failures
   - Check coverage if required

5. **Check 5: Deliverables Created**
   - List all deliverables specified in phase tasks
   - Verify each file exists and is complete
   - Check file quality (no TODOs, FIXMEs)

6. **Check 6: IMPLEMENTATION_PLAN.md Updated**
   - Phase status marked "Complete"
   - Progress percentages updated
   - Next phase set as current

7. **Check 7: No Uncommitted Work** (if git initialized)
   - Run: `git status`
   - Verify: Clean working directory OR staged changes ready
   - Unstaged changes reviewed and intentional

8. **Present verification results:**

```
✅ PRE-COMPACTION VERIFICATION
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

✅ All phase tasks complete (15/15)
✅ Completion report exists: PHASE_2_COMPLETION.md
✅ TodoWrite cleared (0 items)
✅ Tests passing (45/45 tests, 92% coverage)
✅ All deliverables created (12 files)
✅ IMPLEMENTATION_PLAN.md updated
✅ Git status clean

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
RESULT: ✅ READY FOR COMPACTION

Phase 2 complete and verified.
Safe to compact context now.

Next: Type `/compact` when ready, or continue to next phase.
```

9. **If any check fails:**
   - Show ❌ for failed checks
   - List specific issues
   - Provide remediation steps
   - Result: "⚠️  NOT READY - Address issues above"

## Auto-Remediation

If user requests, can automatically:
- Create missing completion report from template
- Update IMPLEMENTATION_PLAN.md progress
- Clear completed TodoWrite items

User must manually: run tests, verify deliverables, commit code
