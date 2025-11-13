---
description: Show recent project documentation and completion reports
argument-hint: (none)
---

# Documentation Browser Command

Display recent project documentation, completion reports, and checkpoints.

## Your Task

1. **Scan `docs/` directory** for all markdown files
2. **Categorize by type:**
   - Phase completion reports (PHASE_X_COMPLETION.md)
   - Checkpoints (PHASE_X_CHECKPOINT_*.md)
   - Planning documents (input_analysis.md, requirements_traceability.md, etc.)
   - Other documentation

3. **Sort by recency** (most recent first)

4. **Present formatted list:**

```
📚 PROJECT DOCUMENTATION
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Phase Completion Reports:
✅ PHASE_2_COMPLETION.md (2025-11-23) - CLI Process Pool
✅ PHASE_1_COMPLETION.md (2025-11-20) - Environment Setup
✅ PHASE_0_COMPLETION.md (2025-11-15) - Planning

Checkpoints:
📌 PHASE_3_CHECKPOINT_2025-11-25.md (mid-phase save)

Planning Documents (Phase 0):
📄 input_analysis.md - Source project analysis
📄 requirements_traceability.md - Req → Task mapping
📄 risk_assessment.md - Risk mitigation strategies
📄 domain_model.md - System domain model
📄 tech_stack_validation.md - Technology choices
📄 testing_strategy.md - Test approach
📄 deployment_plan.md - Deployment strategy

Total: 13 documents

Use: /docs [filename] to read a specific document
Example: /docs PHASE_2_COMPLETION
```

5. **If user provides filename argument (`$ARGUMENTS`):**
   - Find matching file in docs/
   - Read and display its contents
   - Use appropriate formatting for markdown

6. **If docs/ empty or minimal:**
   - Show: "No documentation yet - project just started"
   - Suggest: "Begin with Phase 0 to create planning documents"

## Special Handling

For completion reports: Show summary section only (not full content) unless specifically requested
For planning docs: Show creation date and purpose
For checkpoints: Show date, phase, and progress percentage
