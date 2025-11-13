# Mid-Phase Compaction: Quick Prompt

**Use this when you need to compact before a phase is done**

---

## 🎯 What You Say (Copy This)

### Step 1: Create Checkpoint
```
We need to compact mid-phase. Please create a checkpoint document.

Instructions:
1. Use @MID_PHASE_COMPACTION_GUIDE.md as the template structure
2. Fill in all sections with current state:
   - Current task in progress
   - What's complete vs partial vs not started
   - Files modified and their status
   - Next immediate steps
   - Open questions and issues
   - TodoWrite snapshot
3. Save as: docs/PHASE_[N]_CHECKPOINT_[YYYY-MM-DD].md

Replace [N] with current phase number (e.g., 1, 2, 3...)
Replace [YYYY-MM-DD] with today's date (e.g., 2025-11-07)

Example: docs/PHASE_1_CHECKPOINT_2025-11-07.md
```

### Step 2: Update IMPLEMENTATION_PLAN.md
```
Update IMPLEMENTATION_PLAN.md:

1. Mark completed tasks with [x]
2. Leave in-progress tasks as [ ] with a comment.
3. Update phase status line to:
   **Status**: 🔄 In Progress | **Progress**: [X]/[Y] tasks ([Z]%)
   **Checkpoint**: docs/PHASE_[N]_CHECKPOINT_[YYYY-MM-DD].md
4. Update dashboard section to reference the checkpoint.
```

### Step 3: Ready to Compact
```
Once verified, tell me: "Checkpoint complete. Ready to compact."
```

---

## 🔄 After Compacting - Resume Prompt

**What you'd say after /compact**:

```
I need to resume Phase [N] which was interrupted mid-phase.

Recovery:
1. Read @QUICKSTART_AFTER_COMPACTION.md for general context
2. Read @docs/PHASE_[N]_CHECKPOINT_[YYYY-MM-DD].md for exact state
3. Review @IMPLEMENTATION_PLAN.md Phase [N] section

Please confirm you've recovered context from the checkpoint and tell me:
- What's been completed
- What's partially done
- What the next immediate steps are

Then continue from "Next Immediate Steps" in the checkpoint.
```
