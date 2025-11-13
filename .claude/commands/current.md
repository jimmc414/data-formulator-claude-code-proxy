---
description: Show the current task in progress
argument-hint: (none)
---

# Current Task Command

Display the task currently being worked on.

## Your Task

1. **Check TodoWrite** for "in_progress" task
2. **Read IMPLEMENTATION_PLAN.md** to get full task details
3. **Show current task status:**

```
🔄 CURRENT TASK
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Task 2.8: Implement graceful shutdown
Status: In Progress
Phase: 2 - CLI Process Pool Implementation

Progress:
☑ Created shutdown.py
☑ Added signal handlers
☐ Implement cleanup logic
☐ Write tests
☐ Test shutdown behavior

Files Modified:
- src/cli_pool/shutdown.py (new)
- src/cli_pool/manager.py (updated)

Time Active: 1.5 hours
Est. Remaining: 1-2 hours

Next Step: Implement cleanup logic for active processes
```

4. **If no task in progress:**
   - Show: "No task currently active"
   - Suggest: "Use `/next-task` to find next task"
   - Or: "Use `/recover` if resuming from compaction"

## Additional Info

If task has been in progress for unusually long time (>4 hours for typical task):
- Flag as potentially blocked
- Suggest using `/blockers` command
- Offer to break task into smaller subtasks
