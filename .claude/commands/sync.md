---
description: Synchronize TodoWrite with IMPLEMENTATION_PLAN.md
argument-hint: (none)
---

# TodoWrite ↔ Plan Sync Command

Synchronize the TodoWrite task list with IMPLEMENTATION_PLAN.md to ensure consistency.

## Your Task

1. **Read IMPLEMENTATION_PLAN.md** for current phase tasks:
   - Find current phase section
   - Extract all tasks with their [ ] or [x] status
   - Note the task IDs and descriptions

2. **Compare with TodoWrite** (current session):
   - Check TodoWrite status for each task
   - Identify mismatches between statuses

3. **Report discrepancies:**
   - Tasks marked [x] in plan but "pending" in TodoWrite
   - Tasks marked "completed" in TodoWrite but [ ] in plan
   - Tasks in TodoWrite not in current phase
   - Tasks in plan not in TodoWrite

4. **Propose synchronization:**
   - Show which tasks need status updates
   - Ask user to confirm the sync direction:
     - Plan → TodoWrite (trust IMPLEMENTATION_PLAN.md)
     - TodoWrite → Plan (trust TodoWrite)
     - Manual (user specifies per task)

5. **Execute approved sync:**
   - Update TodoWrite OR
   - Update IMPLEMENTATION_PLAN.md (mark [x] for completed tasks)
   - Confirm sync completed

## Output Format

```
🔄 SYNC ANALYSIS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Discrepancies Found: X

Plan [x] but TodoWrite pending:
- Task 2.3: Implement subprocess pool
- Task 2.7: Add health checks

TodoWrite completed but Plan [ ]:
- Task 2.5: Error handling

Proposed Action: Update IMPLEMENTATION_PLAN.md to match TodoWrite
Confirm? (yes/no)
```

After user confirms, execute the sync and show results.

## Best Practice

Run this command:
- After completing multiple tasks
- Before creating phase completion report
- When recovering from compaction
