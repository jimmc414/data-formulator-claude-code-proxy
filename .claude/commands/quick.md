---
description: Quick reference guide for common workflows
argument-hint: (none)
---

# Quick Reference Command

One-page quick reference for the workflow system.

## Your Task

Display a condensed, scannable quick reference:

```
⚡ QUICK REFERENCE GUIDE
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🎯 STARTING A SESSION
/recover or /status → Orient yourself
Check IMPLEMENTATION_PLAN.md current phase
Load latest completion report or checkpoint

📋 WORKING ON TASKS
/next-task → See what's next
Create TodoWrite entry for task
Work on implementation
Mark task [x] in IMPLEMENTATION_PLAN.md
/sync → Keep TodoWrite and plan in sync

✅ COMPLETING A PHASE
/verify-phase → Run pre-compaction checklist
- All tasks [x] in plan
- Completion report created
- TodoWrite cleared
- Tests passing

Create: docs/PHASE_X_COMPLETION.md
Update: IMPLEMENTATION_PLAN.md progress
Ready to compact

🔄 MID-PHASE SAVE
Context getting full? → /checkpoint
Creates: docs/PHASE_X_CHECKPOINT_[DATE].md
Safe to compact mid-phase

🔍 CHECKING STATUS
/status → Current phase & progress
/progress → Detailed statistics
/current → Task in progress
/blockers → Identify stuck tasks
/history → Past completions

🛠️ TROUBLESHOOTING
"Where am I?" → /status or /recover
"What's next?" → /next-task
"Am I blocked?" → /blockers
"Ready to compact?" → /verify-phase
"Lost context?" → /recover + read latest doc
"TodoWrite out of sync?" → /sync

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📁 KEY FILES (must read)

IMPLEMENTATION_PLAN.md
→ Master plan, update as you go

QUICKSTART_AFTER_COMPACTION.md
→ Read first when resuming

PRE_COMPACTION_CHECKLIST.md
→ Before compacting

PHASE_COMPLETION_TEMPLATE.md
→ Template for completion reports

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

⚙️ AUTOMATION ACTIVE

✓ Context auto-loads on session start
✓ TodoWrite sync after task completion
✓ Pre-compaction verification before /compact
✓ Type 'stop' or 'pause' to interrupt

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📊 8 PHASES | 96 TASKS | ~47 DAYS

0. Planning → 1. Setup → 2. CLI Pool →
3. LiteLLM → 4. Client → 5. Conversation →
6. Integration → 7. Resilience

Current: [phase from IMPLEMENTATION_PLAN.md]
Progress: [X/96 tasks, Y%]

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

💡 GOLDEN RULES

1. IMPLEMENTATION_PLAN.md is source of truth
2. Keep TodoWrite synced with plan
3. Create completion report before compacting
4. Use checkpoints for large phases
5. Run /verify-phase before /compact
6. Type 'stop' anytime to pause automation

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Need more detail? Use /help for full guide
```

Keep it to one screen-full if possible.
Update dynamic values (current phase, progress) from actual files.
Use clear visual hierarchy (headers, bullets, spacing).
