# Compaction Quick Reference

**Purpose**: One-page guide for both end-of-phase and mid-phase compaction

---

## 🎯 Which Process Do I Use?

```
Is the phase complete?
├─ YES → Use End-of-Phase Process
└─ NO → Use Mid-Phase Process
```

---

## ✅ End-of-Phase Compaction (Phase Complete)

### Before Compacting:
```
You: "Check PRE_COMPACTION_CHECKLIST.md"
Model: [Runs verification, confirms all ✅]
You: /compact
```

### After Compacting:
```
You: [Open READY_TO_PASTE_PROMPTS.md]
You: [Copy entire Phase N+1 prompt]
You: [Paste to Claude]
Model: [Recovers context, starts next phase]
```

**Documents**:
- Checklist: `PRE_COMPACTION_CHECKLIST.md`
- Prompts: `READY_TO_PASTE_PROMPTS.md`
- Created: `docs/PHASE_[N]_COMPLETION.md`

---

## 🔄 Mid-Phase Compaction (Phase Incomplete)

### Before Compacting:
```
You: "We need to compact mid-phase. Create checkpoint using
     MID_PHASE_COMPACTION_GUIDE.md as template.
     Save as docs/PHASE_[N]_CHECKPOINT_[YYYY-MM-DD].md"

Model: [Creates detailed checkpoint]

You: "Update IMPLEMENTATION_PLAN.md:
     - Mark completed tasks [x]
     - Note in-progress tasks
     - Add checkpoint reference"

Model: [Updates plan]

You: /compact
```

### After Compacting:
```
You: "Resume Phase [N] from checkpoint.

     Read:
     1. @QUICKSTART_AFTER_COMPACTION.md
     2. @docs/PHASE_[N]_CHECKPOINT_[YYYY-MM-DD].md
     3. @IMPLEMENTATION_PLAN.md Phase [N]

     Continue from 'Next Immediate Steps' in checkpoint."

Model: [Recovers context, resumes work]
```

**Documents**:
- Template: `MID_PHASE_COMPACTION_GUIDE.md`
- Process: `MID_PHASE_COMPACTION_PROCESS.md`
- Created: `docs/PHASE_[N]_CHECKPOINT_[DATE].md`
