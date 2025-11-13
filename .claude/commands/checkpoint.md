---
description: Create a mid-phase checkpoint for context recovery
argument-hint: (none)
---

# Checkpoint Creation Command

Create a mid-phase checkpoint to save progress before compaction.

## Your Task

Use **MID_PHASE_COMPACTION_GUIDE.md** as the template:

1. **Determine checkpoint need:**
   - Current phase has many tasks (>10)
   - Some tasks complete but phase not done
   - Context window getting full
   - Good stopping point in workflow

2. **Gather checkpoint data:**
   - Current phase number and name
   - Tasks completed so far (X/Y)
   - TodoWrite snapshot (current state)
   - Files created/modified in this session
   - Current work location (which file/function)
   - Any blockers or issues encountered

3. **Create checkpoint file:**
   - Filename: `docs/PHASE_X_CHECKPOINT_YYYY-MM-DD.md`
   - Use today's date automatically
   - Follow template structure exactly

4. **Checkpoint sections to fill:**

```markdown
# Phase X Checkpoint - YYYY-MM-DD

## Current State Summary
[Brief 2-3 sentence summary of where we are]

## Progress
- Completed: X/Y tasks (Z%)
- Last completed: Task X.Y - [description]
- Currently working on: Task X.Z - [description]

## TodoWrite Snapshot
[Copy current TodoWrite state exactly]

## Files Modified
- src/module/file.py (created)
- src/other/file.py (updated - added X function)
- tests/test_file.py (created)

## Next Immediate Steps
1. Complete Task X.Z: [specific next actions]
2. Then start Task X.W: [brief description]
3. Run integration tests after X.W

## Notes / Context
- [Any important context for recovery]
- [Decisions made or deferred]
- [Issues encountered and workarounds]

## Checkpoint Verification
- [ ] TodoWrite state saved
- [ ] File list complete
- [ ] Next steps clear
- [ ] All progress documented
```

5. **Save and verify:**
   - Write file to `docs/PHASE_X_CHECKPOINT_YYYY-MM-DD.md`
   - Update IMPLEMENTATION_PLAN.md with checkpoint reference
   - Show confirmation with file path

6. **Present result:**

```
📌 CHECKPOINT CREATED
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

File: docs/PHASE_2_CHECKPOINT_2025-11-23.md
Phase: 2 - CLI Process Pool Implementation
Progress: 9/15 tasks complete (60%)

Checkpoint Contents:
✓ Current state summary
✓ Progress snapshot (9/15)
✓ TodoWrite state (6 items)
✓ Modified files (8 files)
✓ Next steps (3 steps)
✓ Context notes

Safe to compact now. Use `/recover` after compaction.
```

## When to Create Checkpoints

**Good times:**
- Midway through large phase (50-70% done)
- Before major refactor or risky change
- End of work session with partial progress
- Context window >70% full

**Don't checkpoint if:**
- Phase almost complete (>90%) - just finish it
- Nothing done yet (<10%) - no point
- Last checkpoint was <1 day ago
