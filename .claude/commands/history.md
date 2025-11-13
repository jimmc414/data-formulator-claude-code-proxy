---
description: Show phase history and completion reports
argument-hint: (none)
---

# Project History Command

Display the complete history of phase completions for the **Claude Code as Data Formulator Proxy** project.

## Your Task

1. **List all completion reports** in `docs/`:
   - Find files matching `PHASE_*_COMPLETION.md`
   - Sort by phase number
   - Read each to extract key summary data

2. **For each completed phase, show:**
   - Phase number and name
   - Completion date
   - Number of tasks completed
   - Key deliverables created
   - Any issues or challenges noted

3. **Include checkpoints** if any:
   - Find files matching `PHASE_*_CHECKPOINT_*.md`
   - Note mid-phase saves and their dates

4. **Present formatted history:**

```
📜 PROJECT HISTORY
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

✅ Phase 0: Input Synthesis & Planning
   Completed: 2025-11-15
   Tasks: 8/8 complete
   Deliverables: input_analysis.md, requirements_traceability.md, ...

✅ Phase 1: Environment & Infrastructure Setup
   Completed: 2025-11-20
   Tasks: 12/12 complete
   Deliverables: Project structure, dependencies, tests

📌 Phase 2: CLI Process Pool Implementation
   Checkpoint: 2025-11-23 (7/15 tasks)
   Status: In Progress

⬜ Phase 3-7: Not yet started
```

## Output Format

Show only completed phases and current phase. For future phases, just indicate "Not yet started."

If no completion reports exist yet, show: "Project just started - no phase history yet."
