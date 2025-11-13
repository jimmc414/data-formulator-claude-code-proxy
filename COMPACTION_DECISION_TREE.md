# Compaction Decision Tree

**Purpose**: Simple flowchart - know exactly what to do in 10 seconds

---

```
┌──────────────────────────────────┐
│      Need to compact context?      │
└─────────────────┬──────────────────┘
                  │
                  ▼
         Is current phase 100% complete?
                  │
        ┌─────────┴─────────┐
        │                   │
       YES                 NO
        │                   │
        ▼                   ▼
┌──────────────────┐  ┌────────────────────┐
│ Phase Complete   │  │ Mid-Phase Compaction │
└────────┬─────────┘  └──────────┬─────────┘
         │                       │
         ▼                       ▼
┌───────────────────┐   ┌────────────────────┐
│ YOU SAY:          │   │ YOU SAY:           │
│ "Check PRE_       │   │ "Create checkpoint │
│ COMPACTION_       │   │ using GUIDE        │
│ CHECKLIST.md"     │   │ template. Save as: │
│                   │   │ docs/PHASE_2_      │
│ Model: ✅         │   │ CHECKPOINT_        │
│ YOU: /compact     │   │ 2025-11-08.md"     │
│                   │   │ (Use actuals)      │
│ ↓ New session     │   │                    │
│ ↓                 │   │ Model: Creates     │
│ Open: READY_TO_   │   │ YOU: /compact      │
│ PASTE_PROMPTS.md  │   │ ↓ New session      │
│                   │   │ ↓                  │
│ Copy next phase   │   │ "Resume Phase 2    │
│ prompt            │   │ from checkpoint"   │
└───────────────────┘   └────────────────────┘
```

---

## 📚 Document Roles

| Document | Type | Who Uses It | When |
|----------|------|-------------|------|
| **PRE_COMPACTION_CHECKLIST.md** | Checklist | YOU read | Phase complete |
| **READY_TO_PASTE_PROMPTS.md** | Prompts | YOU copy | After phase complete compact |
| **MID_PHASE_COMPACTION_PROCESS.md** | Process guide | YOU read | Learn mid-phase process |
| **MID_PHASE_COMPACTION_GUIDE.md** | Template | MODEL uses | Create checkpoint |
