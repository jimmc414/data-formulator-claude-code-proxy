# Phase Implementation Prompt Template

Use this prompt to implement each phase of the project.

---

## Standard Prompt for Phase [N]

```
Please implement Phase [N] from @IMPLEMENTATION_PLAN.md.

Pre-Implementation:
1. Read @QUICKSTART_AFTER_COMPACTION.md to recover context.
2. Run verification commands from the latest @docs/PHASE_[N-1]_COMPLETION.md to confirm previous phase is complete.
3. Review @IMPLEMENTATION_PLAN.md Phase [N] section.
4. **CRITICAL**: Reference the input documents for all details: @requirements.md, @architecture.md, and @implementation.md.

Planning:
5. Create a comprehensive todo list using TodoWrite for all Phase [N] tasks.
6. Present your execution plan for my approval, including:
   - High-level approach
   - Key deliverables
   - Potential challenges
   - Any clarifying questions

Execution:
7. Execute tasks sequentially, marking them complete in both:
   - TodoWrite (pending → in_progress → completed)
   - IMPLEMENTATION_PLAN.md ([ ] → [x])
8. Write tests as you go (don't batch at end).
9. If you encounter issues or need to deviate from the @requirements.md or @architecture.md, you MUST ask before proceeding.

Phase Completion:
10. When all tasks are complete, create phase completion report:
    - Copy @PHASE_COMPLETION_TEMPLATE.md to docs/PHASE_[N]_COMPLETION.md.
    - Fill in all sections based on work completed.
    - Include verification checklist with commands.
11. Run the verification checklist to ensure everything works.
12. Update IMPLEMENTATION_PLAN.md:
    - Mark Phase [N] status as "✅ Complete".
    - Update "Overall Progress" percentage.
    - Update "Current Phase" indicator.
13. Clear TodoWrite list.
14. Summarize what was accomplished and what's next.
```
