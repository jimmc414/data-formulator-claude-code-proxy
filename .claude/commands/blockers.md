---
description: Identify and display current blockers or stuck tasks
argument-hint: (none)
---

# Blockers Analysis Command

Analyze the project for tasks that are blocked or stuck.

## Your Task

1. **Check TodoWrite** for tasks stuck "in_progress" for long time
2. **Read IMPLEMENTATION_PLAN.md** for dependency information
3. **Identify blockers:**
   - Tasks pending due to unmet dependencies
   - Tasks in progress for excessive time
   - External dependencies not yet available
   - Integration points waiting for other systems

4. **Present blocker analysis:**

```
🚧 BLOCKERS ANALYSIS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Active Blockers: 2

1. Task 3.5: LiteLLM custom provider registration
   Blocked by: Data Formulator API setup incomplete
   Dependency: Task 4.2 (pending)
   Impact: Phase 3 cannot complete
   Workaround: Use mock API for testing
   Action: Complete Phase 4 tasks first OR implement mock

2. Task 5.8: Full conversation flow test
   Stuck: In progress for 6 hours
   Issue: Integration test failing
   Last Error: Connection refused on port 5000
   Action: Debug Data Formulator backend startup

Recommendations:
→ Prioritize Task 4.2 to unblock Task 3.5
→ Check Data Formulator logs for Task 5.8
→ Consider creating checkpoint before debugging
```

5. **Suggest actions:**
   - Reorder tasks to work on unblocked items
   - Create workarounds or mocks
   - Split blocked task into smaller pieces
   - Create checkpoint before deep debugging

## Detection Rules

- Blocker: Task depends on incomplete task
- Stuck: Task "in_progress" for >3x estimated time
- External: Waiting on tool/library/API outside project

If no blockers: "✅ No blockers detected - all systems go!"
