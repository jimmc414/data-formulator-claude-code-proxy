---
description: Recover project context after compaction or session restart
argument-hint: (none)
---

# Context Recovery Command

You are recovering context for the **Claude Code as Data Formulator Proxy** project.

## Your Task

1. **Read IMPLEMENTATION_PLAN.md** to understand current phase and overall progress

2. **Check for checkpoints or completion reports:**
   - Look in `docs/` for files matching:
     - `PHASE_*_CHECKPOINT_*.md` (mid-phase saves)
     - `PHASE_*_COMPLETION.md` (completed phases)
   - Load the MOST RECENT file found

3. **Determine current state:**
   - If checkpoint exists: Resume from checkpoint (mid-phase)
   - If completion report exists: Start next phase
   - If neither: Beginning of project (Phase 0)

4. **Summarize for user:**
   - Current phase and progress percentage
   - Last completed phase (if any)
   - Number of pending tasks
   - Next immediate steps

5. **Create TodoWrite list** if tasks are in progress:
   - Load pending tasks for current phase
   - Mark appropriate task as "in_progress"
   - Show the list to user for approval

## Context Files to Read

- `IMPLEMENTATION_PLAN.md` - Master plan
- `QUICKSTART_AFTER_COMPACTION.md` - Recovery protocol
- Latest checkpoint or completion report from `docs/`

## Output Format

Present a clear status summary:
- Phase: X of 8
- Progress: X% (X/96 tasks)
- Last Milestone: [checkpoint/completion]
- Ready to: [next action]

Then wait for user approval before continuing work.
