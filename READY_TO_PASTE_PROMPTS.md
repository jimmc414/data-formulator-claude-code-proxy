# Ready-to-Paste Prompts for Each Phase

**Purpose**: Copy-paste these prompts exactly as written.

---

## Phase 0: Input Synthesis & Planning

```
Please execute Phase 0 from @IMPLEMENTATION_PLAN.md.

Pre-Implementation:
1. Confirm the available input files exist (requirements.md, architecture.md, implementation.md)
2. Note: objective.md and R&D.md are missing but we'll proceed with available files
3. Review @IMPLEMENTATION_PLAN.md Phase 0 section.

Planning:
4. Create comprehensive TodoWrite list for all Phase 0 tasks.
5. Present execution plan for approval showing how you will synthesize the 3 available input files into the required planning documents.

Execution:
6. Execute tasks sequentially, marking complete in BOTH TodoWrite and IMPLEMENTATION_PLAN.md.
7. Use the input documents as the sole source of truth for all synthesis and planning tasks.

Phase Completion:
8. Create docs/PHASE_0_COMPLETION.md from @PHASE_COMPLETION_TEMPLATE.md.
9. Run verification checklist to ensure all planning documents were created correctly.
10. Update IMPLEMENTATION_PLAN.md (Mark Phase 0 complete, update progress).
11. Clear TodoWrite list.
12. Summarize accomplishments and preview Phase 1.
```

---

## Phase 1: [Phase Name from Plan]

```
Please implement Phase 1 from @IMPLEMENTATION_PLAN.md.

Pre-Implementation:
1. Read @QUICKSTART_AFTER_COMPACTION.md to recover context.
2. Run verification commands from @docs/PHASE_0_COMPLETION.md to confirm previous phase complete.
3. Review @IMPLEMENTATION_PLAN.md Phase 1 section.
4. Review key synthesized documents: @docs/final_plan.md and @architecture.md.

Planning:
5. Create comprehensive TodoWrite list for all Phase 1 tasks.
6. Present execution plan for approval.

Execution:
7. Execute tasks sequentially, marking complete in BOTH TodoWrite and IMPLEMENTATION_PLAN.md.
8. Write tests as you build components.

Phase Completion:
9. Create docs/PHASE_1_COMPLETION.md from @PHASE_COMPLETION_TEMPLATE.md.
10. Run verification checklist to ensure everything works.
11. Update IMPLEMENTATION_PLAN.md (Mark Phase 1 complete, update progress).
12. Clear TodoWrite list.
```

---

## Phase [N]: [Phase Name from Plan]

(Template for subsequent phases)

```
Please implement Phase [N] from @IMPLEMENTATION_PLAN.md.

Pre-Implementation:
1. Read @QUICKSTART_AFTER_COMPACTION.md to recover context.
2. Run verification commands from the latest @docs/PHASE_[N-1]_COMPLETION.md to confirm previous phase complete.
3. Review @IMPLEMENTATION_PLAN.md Phase [N] section.
4. Reference @requirements.md and @implementation.md for technical details.

Planning:
5. Create comprehensive TodoWrite list for all Phase [N] tasks.
6. Present execution plan for approval.

Execution:
7. Execute tasks sequentially, marking complete in BOTH TodoWrite and IMPLEMENTATION_PLAN.md.
8. Write tests as you build components.

Phase Completion:
9. Create docs/PHASE_[N]_COMPLETION.md from @PHASE_COMPLETION_TEMPLATE.md.
10. Run verification checklist to ensure everything works.
11. Update IMPLEMENTATION_PLAN.md (Mark Phase [N] complete, update progress).
12. Clear TodoWrite list.
```
