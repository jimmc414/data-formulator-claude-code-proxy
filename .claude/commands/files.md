---
description: List all workflow management files
argument-hint: (none)
---

# Workflow Files List Command

Display all workflow management files and their purposes.

## Your Task

Present a comprehensive list of workflow files in the project root:

```
📁 WORKFLOW FILES
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📘 MASTER PLAN
IMPLEMENTATION_PLAN.md (36 KB)
→ 8 phases, 96 tasks, complete roadmap
→ Update this as you complete tasks
→ Source of truth for progress

📗 RECOVERY & QUICK START
QUICKSTART_AFTER_COMPACTION.md (3 KB)
→ 30-second recovery after compaction
→ Read this first when resuming

READY_TO_PASTE_PROMPTS.md (3 KB)
→ Copy-paste prompts for each phase
→ Use to start new phase sessions

📕 TEMPLATES
PHASE_COMPLETION_TEMPLATE.md (2 KB)
→ Template for completion reports
→ Copy to docs/ and fill out

MID_PHASE_COMPACTION_GUIDE.md (2 KB)
→ Template for mid-phase checkpoints
→ Use when context fills mid-phase

📙 CHECKLISTS & GUIDES
PRE_COMPACTION_CHECKLIST.md (3 KB)
→ Verify before compacting context
→ Use /verify-phase command

FILE_UPDATE_GUIDE.md (4 KB)
→ Which files update vs stay static
→ Reference for workflow questions

COMPACTION_DECISION_TREE.md (3 KB)
→ Flowchart: when to compact
→ Use when unsure about compacting

COMPACTION_QUICK_REFERENCE.md (2 KB)
→ Quick compaction guide
→ Fast lookup for compaction process

MID_PHASE_COMPACTION_PROCESS.md (2 KB)
→ Process for mid-phase saves
→ Detailed checkpoint workflow

PHASE_IMPLEMENTATION_PROMPT.md (2 KB)
→ Generic phase prompt template

MID_PHASE_QUICK_PROMPT.md (2 KB)
→ Quick checkpoint prompt template

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📂 PROJECT DOCUMENTATION (docs/)
[Lists files in docs/ directory]

Phase Completion Reports:
• PHASE_X_COMPLETION.md - Created after each phase

Mid-Phase Checkpoints:
• PHASE_X_CHECKPOINT_YYYY-MM-DD.md - Mid-phase saves

Planning Documents (Phase 0):
• input_analysis.md
• requirements_traceability.md
• risk_assessment.md
• domain_model.md
• tech_stack_validation.md
• testing_strategy.md
• deployment_plan.md

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🔧 AUTOMATION FILES (.claude/)

settings.json - Hook configurations
commands/ - 15 slash commands
hooks/ - Hook scripts
skills/ - Workflow skill

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Total: 12 workflow files + docs/ + automation

💡 Which file do you need? Use /docs [filename] to read
```

Show actual file sizes and modification dates if possible.
List docs/ contents dynamically (show what actually exists).
