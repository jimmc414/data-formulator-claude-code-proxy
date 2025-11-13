---
description: Show the next pending task to work on
argument-hint: (none)
---

# Next Task Command

Identify and display the next task to work on in the current phase.

## Your Task

1. **Read IMPLEMENTATION_PLAN.md** for current phase
2. **Find first uncompleted task** (marked [ ])
3. **Display task details:**
   - Task number and description
   - Task objectives
   - Dependencies (if any)
   - Estimated time
   - Deliverables expected

4. **Present format:**

```
➡️  NEXT TASK
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Task 2.8: Implement graceful shutdown

Objectives:
- Add signal handlers for SIGTERM/SIGINT
- Implement process cleanup on shutdown
- Test shutdown behavior

Dependencies: Tasks 2.1-2.7 (complete)
Estimated Time: 2-3 hours
Deliverables:
- src/cli_pool/shutdown.py
- Tests for shutdown behavior

Ready to start? Type 'yes' to create TodoWrite entry.
```

5. **If user confirms:**
   - Add this task to TodoWrite as "in_progress"
   - Show any relevant context files to read first
   - Provide implementation guidance if requested

## Edge Cases

- If all tasks complete: "Phase X complete! Create completion report."
- If task has unmet dependencies: "Complete Task X.Y first"
- If multiple tasks can be done in parallel: Suggest both
