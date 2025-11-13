# Pre-Compaction Checklist

**Purpose**: Ensure all critical information is documented before compacting context

⚠️ **IMPORTANT**: Do NOT compact context until ALL items below are checked ✅

📌 **NOTE**: This checklist is reusable for all phases.

---

## ✅ Phase Completion Verification

### Documentation
- [ ] **Phase completion report exists**: `docs/PHASE_[N]_COMPLETION.md` is created
- [ ] **All sections filled**: Executive summary, deliverables, verification checklist, next steps
- [ ] **Key files documented**: All important files listed with descriptions
- [ ] **QUICKSTART unchanged**: No need to update QUICKSTART_AFTER_COMPACTION.md

### IMPLEMENTATION_PLAN.md Updates
- [ ] **All checkboxes marked**: All `[ ]` for current phase are now `[x]`
- [ ] **Phase status updated**: Current phase shows "✅ Complete"
- [ ] **Overall progress updated**: Percentage reflects completed tasks
- [ ] **Current phase indicator**: Shows next phase or "Phase N Complete"

### Code Quality
- [ ] **All tests pass**: `pytest tests/` runs without errors
- [ ] **No broken imports**: Can import main modules without errors
- [ ] **No critical TODOs**: All blocking TODOs addressed or documented

### TodoWrite
- [ ] **Todo list cleared**: No items remain in todo list (all completed)
- [ ] **Or documented**: If items remain, they're documented in completion report as known issues

---

## 🎯 Critical Files Checklist (Customized for Input Synthesis)

Verify these core files are in good state:

### Always Required
- [ ] `IMPLEMENTATION_PLAN.md` - Up to date with current progress
- [ ] `QUICKSTART_AFTER_COMPACTION.md` - Exists (no updates needed)
- [ ] `docs/PHASE_COMPLETION_TEMPLATE.md` - Template exists (no updates needed)
- [ ] `PHASE_IMPLEMENTATION_PROMPT.md` - Prompt template exists (no updates needed)
- [ ] `docs/PHASE_[N]_COMPLETION.md` - **NEW file created for current phase**

### Phase 0: Input Synthesis & Planning
- [ ] **Input documents exist**: `objective.md`, `R&D.md`, `requirements.md`, `architecture.md`, `implementation.md`
- [ ] **Initial Planning documents created**: `docs/risk_assessment.md`, `docs/domain_model.md`, `docs/final_plan.md`

### Phase 1+: Core Implementation
- [ ] Project structure and dependencies set up
- [ ] Core modules created per the `implementation.md` plan

---

## 🚨 Red Flags - DO NOT COMPACT IF:

- ❌ **Tests are failing**: Fix before compacting
- ❌ **No completion report**: Create PHASE_[N]_COMPLETION.md first
- ❌ **Code doesn't run**: Fix import errors or runtime issues
- ❌ **Checkboxes not updated**: Mark all completed tasks in IMPLEMENTATION_PLAN.md

---

## ✅ Final Checklist Before Compacting

```bash
# 1. All documentation complete
[ ] Phase completion report created and complete
[ ] IMPLEMENTATION_PLAN.md updated

# 2. Code is stable
[ ] Tests pass
[ ] No critical bugs
```
