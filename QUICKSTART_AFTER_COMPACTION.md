# Quick Start After Context Compaction

**Purpose**: Rapidly recover context and resume work on Claude Data Formulator Proxy implementation

---

## 🚀 30-Second Recovery

```bash
# 1. Check current status
cat IMPLEMENTATION_PLAN.md | head -30

# 2. Determine if phase was complete or in-progress
# Look for "Complete ✅" or "In Progress 🔄" and "Checkpoint:" reference

# 3a. If phase was COMPLETE: Find latest completion report
ls -lt docs/PHASE_*_COMPLETION.md | head -1

# 3b. If phase was IN PROGRESS: Find latest checkpoint
ls -lt docs/PHASE_*_CHECKPOINT*.md | head -1

# 4. Read the report/checkpoint
cat docs/PHASE_[N]_COMPLETION.md  # or CHECKPOINT file

# 5a. If complete: Continue from next phase
# 5b. If in-progress: Resume from "Next Immediate Steps" in checkpoint
```

---

## 📋 Step-by-Step Recovery Protocol

### Step 0: Determine Compaction Type (10 sec)
```bash
# Check if phase was complete or in-progress
head -30 IMPLEMENTATION_PLAN.md | grep -E "Current Phase|Checkpoint"
```

### Step 1: Identify Current Phase (30 sec)
```bash
# Check project status dashboard
head -30 IMPLEMENTATION_PLAN.md
```

### Step 2: Read Latest Completion Report (3 min)
```bash
# Find most recent completion report
ls -lt docs/PHASE_*_COMPLETION.md | head -1

# Read it
cat docs/PHASE_[N]_COMPLETION.md
```

### Step 3: Verify Completion (2 min)
Run the verification commands from the completion report (found in the latest `PHASE_[N]_COMPLETION.md`).

### Step 4: Review Key Documents (5 min)

**Always read**:
1. Latest `PHASE_[N]_COMPLETION.md`
2. `IMPLEMENTATION_PLAN.md` - sections for current phase

**Input Context (Reference Only)**:
*   `@objective.md`
*   `@R&D.md`
*   `@requirements.md`
*   `@architecture.md`
*   `@implementation.md`

### Step 5: Continue Work

**If Phase Was Complete**:
1. Open `IMPLEMENTATION_PLAN.md`
2. Find next phase section
3. Use prompt from `READY_TO_PASTE_PROMPTS.md` for next phase
4. Begin next phase

**If Phase Was In Progress** (see checkpoint):
1. Read checkpoint document's "Next Immediate Steps"
2. Resume from checkpoint's specified location

---

## 🔄 Special: Mid-Phase Recovery

**If you compacted mid-phase** (checkpoint exists):

### Quick Recovery (3 minutes):
```bash
# 1. Find latest checkpoint
ls -lt docs/PHASE_*_CHECKPOINT*.md | head -1

# 2. Read it
cat docs/PHASE_[N]_CHECKPOINT_[DATE].md

# 3. Look for these sections:
#    - "Current Task" - what was being worked on
#    - "Next Immediate Steps" - where to resume
```

### Resume Prompt:
```
I need to resume Phase [N] which was interrupted mid-phase.

Recovery Steps:
1. Read @QUICKSTART_AFTER_COMPACTION.md for general context
2. Read @docs/PHASE_[N]_CHECKPOINT_[YYYY-MM-DD].md for exact state
3. Review @IMPLEMENTATION_PLAN.md Phase [N] section

Current Status: [copy from checkpoint]
Resume from: [copy "Next Immediate Steps"]

Please confirm you've recovered context and continue from checkpoint.
```
