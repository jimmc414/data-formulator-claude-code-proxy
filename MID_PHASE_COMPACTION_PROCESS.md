# Mid-Phase Compaction Process

**Purpose**: How to safely compact context in the middle of a phase and resume exactly where you left off.

---

## 🚨 When to Use This

Use mid-phase compaction when:
- Context is running low but the phase isn't complete.
- An unexpected interruption occurs before phase completion.

**Do NOT use if**: The phase is complete (use normal PRE_COMPACTION_CHECKLIST.md instead).

---

## 📋 Step-by-Step Process

### Before Compacting

#### Step 1: Create Checkpoint Document
**You**: `"We need to compact mid-phase. Create a checkpoint using MID_PHASE_COMPACTION_GUIDE.md as a template. Save it as docs/PHASE_[N]_CHECKPOINT_[DATE].md"`

**Model**: Creates a detailed checkpoint file with the current state.

The checkpoint must include:
- Current task in progress
- What's complete vs. partial vs. not started
- Files modified and their status
- Exact next steps to resume
- A snapshot of the TodoWrite list

#### Step 2: Update IMPLEMENTATION_PLAN.md
**You**: `"Update IMPLEMENTATION_PLAN.md to reflect current progress..."`

Example update:
```markdown
## Phase 2: Core Module Implementation
**Status**: 🔄 In Progress | **Progress**: 15/32 tasks (47%)
**Checkpoint**: docs/PHASE_2_CHECKPOINT_2025-11-07.md
```

#### Step 3: Final Checkpoint Review
**You**: `"Read back the checkpoint. Can I resume exactly where we left off?"`

---

### Compacting

**You**: `/compact`

---

### After Compacting

#### Step 1: Recovery Prompt
```
I need to resume Phase [N] which was interrupted mid-phase.

Recovery Steps:
1. Read @QUICKSTART_AFTER_COMPACTION.md for general context.
2. Read @docs/PHASE_[N]_CHECKPOINT_[YYYY-MM-DD].md for the exact current state.
3. Review @IMPLEMENTATION_PLAN.md Phase [N] section.

Please confirm you have recovered the context and summarize:
- What was completed.
- What's partially done.
- What's next.

Then, continue from the "Next Immediate Steps" in the checkpoint.
```
