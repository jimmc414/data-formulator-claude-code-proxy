---
description: Show workflow help and available commands
argument-hint: (none)
---

# Workflow Help Command

Display comprehensive help for the project workflow automation system.

## Your Task

Present a formatted help guide covering:

```
🔧 WORKFLOW AUTOMATION HELP
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📌 CONTEXT COMMANDS
/recover      - Restore context after compaction
/status       - Show current phase and progress
/history      - View phase completion history

📋 TASK MANAGEMENT
/sync         - Sync TodoWrite ↔ IMPLEMENTATION_PLAN.md
/progress     - Detailed progress statistics
/next-task    - Show next task to work on
/current      - Show task currently in progress
/blockers     - Identify blocked or stuck tasks

✅ VERIFICATION
/verify-phase - Run pre-compaction checklist
/checkpoint   - Create mid-phase checkpoint

📚 DOCUMENTATION
/docs         - Browse project documentation
/help         - Show this help (you are here)
/files        - List all workflow files
/phases       - Show all phases overview
/quick        - Quick reference guide

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🎯 WORKFLOW OVERVIEW

This project uses an 8-phase implementation plan with:
- 96 total tasks across all phases
- Phase completion reports for checkpoints
- Mid-phase checkpoints for large phases
- Automatic context recovery after compaction

📖 KEY FILES

IMPLEMENTATION_PLAN.md
→ Master plan with all phases and tasks

QUICKSTART_AFTER_COMPACTION.md
→ 30-second recovery guide

PRE_COMPACTION_CHECKLIST.md
→ Verification before compacting

PHASE_COMPLETION_TEMPLATE.md
→ Template for completion reports

MID_PHASE_COMPACTION_GUIDE.md
→ Template for checkpoints

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

⚡ AUTOMATION FEATURES

✓ Session context auto-loaded on startup
✓ TodoWrite ↔ Plan sync after task completion
✓ Pre-compaction verification before /compact
✓ Interrupt detection (type 'stop' or 'pause')

📝 TYPICAL WORKFLOW

1. Session starts → Context auto-loaded
2. `/status` → Check current state
3. `/next-task` → Get next task
4. Work on task → Make progress
5. Mark complete → Auto-sync triggered
6. Repeat 3-5 for all phase tasks
7. `/verify-phase` → Check ready for compaction
8. Create completion report
9. `/compact` → Compact context
10. Next session → Auto-recovery

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🆘 COMMON SCENARIOS

"I just opened Claude Code - where do I start?"
→ Use `/recover` or `/status` to see current state

"I finished some tasks but forgot to update the plan"
→ Use `/sync` to synchronize TodoWrite and plan

"I'm stuck on a task"
→ Use `/blockers` to identify issues

"Is this phase ready to complete?"
→ Use `/verify-phase` to run checklist

"Context is getting full mid-phase"
→ Use `/checkpoint` to save progress

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

💡 TIPS

• Use `/status` frequently to stay oriented
• Run `/sync` before creating completion reports
• Create checkpoints for phases with >10 tasks
• Type 'stop' or 'pause' anytime to interrupt
• Keep IMPLEMENTATION_PLAN.md as source of truth
```

Show this full help guide, formatted and easy to scan.
