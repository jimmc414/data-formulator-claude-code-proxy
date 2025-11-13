# File Update Guide

**Purpose**: Clarify which files get updated/rewritten vs. which stay static across phases

---

## 📌 Quick Summary

### Files That NEVER Change (Static)
✅ **Use as-is for all phases, no updates needed**

| File | Purpose | Action Needed |
|------|---------|---------------|
| `QUICKSTART_AFTER_COMPACTION.md` | Recovery guide | ❌ None - always the same |
| `PHASE_COMPLETION_TEMPLATE.md` | Template for completion reports | ❌ None - copy to create new reports |
| `PHASE_IMPLEMENTATION_PROMPT.md` | Prompt templates | ❌ None - copy/paste with phase number |
| `PRE_COMPACTION_CHECKLIST.md` | Verification checklist | ❌ None - check relevant sections |

### Files That Get Updated Each Phase
📝 **Update these as you progress**

| File | What to Update | When |
|------|----------------|------|
| `IMPLEMENTATION_PLAN.md` | Mark checkboxes [x], update dashboard | During work, at phase completion |
| `docs/PHASE_[N]_COMPLETION.md` | **NEW FILE** each phase | Create at end of each phase |

---

## 🔄 Detailed Breakdown

### QUICKSTART_AFTER_COMPACTION.md
**Status**: ✅ **Static - Never Update**

**Why**:
- Generic recovery process that works for all phases
- Points to "latest PHASE_[N]_COMPLETION.md" dynamically
- "Quick Reference by Phase" section describes all phases upfront

**What NOT to do**:
- ❌ Don't add phase-specific information here
- ❌ Don't update for each phase

---

### PHASE_COMPLETION_TEMPLATE.md
**Status**: ✅ **Static - Template Only**

**Why**:
- Master template that defines structure
- Copy this to create new completion reports
- Template itself doesn't change

**What to do each phase**:
- ✅ Copy to `docs/PHASE_[N]_COMPLETION.md`
- ✅ Fill in the copied version
- ❌ Don't modify the template itself

---

### PHASE_IMPLEMENTATION_PROMPT.md
**Status**: ✅ **Static - Prompt Collection**

**Why**:
- Collection of reusable prompts adapted to reference input documents
- Generic enough to work for any phase

**What to do each phase**:
- ✅ Copy relevant prompt section
- ✅ Fill in phase number
- ❌ Don't need to update the file itself

---

### PRE_COMPACTION_CHECKLIST.md
**Status**: ✅ **Static - Reusable Checklist**

**Why**:
- Generic verification process, adapted here to confirm initial plan files
- Check only the sections relevant to your current phase

**What to do each phase**:
- ✅ Read through and check relevant items
- ❌ Don't create a new version for each phase

---

### IMPLEMENTATION_PLAN.md
**Status**: 📝 **Living Document - Update Frequently**

**Why**:
- Tracks overall progress
- Needs to reflect current state

**When to update**:
- ✅ Mark checkboxes as you complete tasks
- ✅ Update dashboard section

---

### docs/PHASE_[N]_COMPLETION.md
**Status**: 📝 **NEW FILE Each Phase**

**Why**:
- Documents what was accomplished in that specific phase
- Serves as permanent record of that phase's work

**How to create**:
1. Copy `PHASE_COMPLETION_TEMPLATE.md`
2. Rename to `docs/PHASE_[N]_COMPLETION.md`
3. Fill in all sections based on what you built

---

## 🎯 Decision Tree: Should I Update This File?

```
Question: Should I update [FILENAME] for this phase?

↓
Is it IMPLEMENTATION_PLAN.md?
├─ YES → ✅ Update it (mark checkboxes, update dashboard)
└─ NO → Continue

↓
Am I creating a NEW PHASE_[N]_COMPLETION.md?
├─ YES → ✅ Create new file from template
└─ NO → Continue

↓
Is it QUICKSTART, TEMPLATE, PROMPT, or CHECKLIST?
├─ YES → ❌ Don't update (use as-is)
└─ NO → ❓ Ask if unsure
```
