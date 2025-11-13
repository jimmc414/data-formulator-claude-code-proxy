---
description: Show current phase, progress, and task status
argument-hint: (none)
---

# Project Status Command

Show a comprehensive status report for the **Claude Code as Data Formulator Proxy** project.

## Your Task

1. **Read IMPLEMENTATION_PLAN.md** and extract:
   - Current Phase number and name
   - Overall progress (X/96 tasks, Y%)
   - Current phase progress (X/Y tasks)
   - Phase status (Not Started / In Progress / Complete)

2. **Analyze TodoWrite** (if active):
   - Count: Completed, In Progress, Pending
   - Show current task (if any in_progress)

3. **Check for recent milestones:**
   - Latest completion report in `docs/`
   - Latest checkpoint in `docs/`
   - Last modified date of IMPLEMENTATION_PLAN.md

4. **Present formatted status:**

```
📊 PROJECT STATUS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Phase: X - [Phase Name]
Progress: ▓▓▓▓▓▓▓▓░░░░░░░░ X% (X/96 tasks)
Status: [In Progress/Complete]

Current Phase: X/Y tasks complete
TodoWrite: X completed, Y in progress, Z pending

Last Milestone: [Date] - PHASE_X_COMPLETION.md

Next Steps:
- [List 2-3 immediate next actions]
```

## Additional Context

- If all phase tasks complete: Remind about completion report
- If TodoWrite out of sync with plan: Flag the discrepancy
- If no recent activity: Note last update time

Be concise but comprehensive. Use visual indicators (checkmarks, progress bars, icons) to enhance readability.
