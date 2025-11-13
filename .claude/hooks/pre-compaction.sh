#!/bin/bash

# Pre-Compaction Hook - Automatic verification with visibility
# Triggers: manual (/compact), auto (context full)

PROJECT_ROOT="/mnt/c/python/data_formulator"
cd "$PROJECT_ROOT" || exit 0

OUTPUT=""
ALL_CHECKS_PASS=true

OUTPUT+="🔍 **Pre-Compaction Verification Running...**\n\n"

# Read input JSON (contains trigger type and custom_instructions if manual)
INPUT=$(cat)
TRIGGER=$(echo "$INPUT" | grep -o '"trigger":"[^"]*"' | cut -d'"' -f4)

OUTPUT+="📌 **Trigger Type:** $TRIGGER\n\n"

# Check 1: Current phase completion report exists
OUTPUT+="**Check 1: Completion Report**\n"
CURRENT_PHASE=$(grep -m 1 "Current Phase:" IMPLEMENTATION_PLAN.md | sed 's/.*Phase //' | cut -d' ' -f1)
COMPLETION_FILE="docs/PHASE_${CURRENT_PHASE}_COMPLETION.md"

if [ -f "$COMPLETION_FILE" ]; then
  OUTPUT+="   ✅ Completion report exists: \`$(basename "$COMPLETION_FILE")\`\n"
else
  # Check for checkpoint as alternative
  CHECKPOINT=$(find docs/ -name "PHASE_${CURRENT_PHASE}_CHECKPOINT_*.md" 2>/dev/null | head -n 1)
  if [ -n "$CHECKPOINT" ]; then
    OUTPUT+="   ✅ Checkpoint exists: \`$(basename "$CHECKPOINT")\` (mid-phase)\n"
  else
    OUTPUT+="   ❌ No completion report or checkpoint found for Phase $CURRENT_PHASE\n"
    ALL_CHECKS_PASS=false
  fi
fi

# Check 2: All current phase tasks marked complete
OUTPUT+="**Check 2: Task Completion**\n"
CURRENT_PHASE_START=$(grep -n "## Phase $CURRENT_PHASE:" IMPLEMENTATION_PLAN.md | cut -d: -f1)
NEXT_PHASE=$((CURRENT_PHASE + 1))
NEXT_PHASE_START=$(grep -n "## Phase $NEXT_PHASE:" IMPLEMENTATION_PLAN.md | cut -d: -f1)

if [ -n "$CURRENT_PHASE_START" ] && [ -n "$NEXT_PHASE_START" ]; then
  PHASE_CONTENT=$(sed -n "${CURRENT_PHASE_START},${NEXT_PHASE_START}p" IMPLEMENTATION_PLAN.md)
  INCOMPLETE_TASKS=$(echo "$PHASE_CONTENT" | grep -c "\[ \]" || echo "0")

  if [ "$INCOMPLETE_TASKS" -eq 0 ]; then
    OUTPUT+="   ✅ All tasks in Phase $CURRENT_PHASE marked complete\n"
  else
    OUTPUT+="   ❌ $INCOMPLETE_TASKS incomplete tasks remain in Phase $CURRENT_PHASE\n"
    ALL_CHECKS_PASS=false
  fi
else
  OUTPUT+="   ⚠️  Could not parse phase boundaries\n"
  ALL_CHECKS_PASS=false
fi

# Check 3: TodoWrite status (check if recent TodoWrite usage shows cleared tasks)
OUTPUT+="**Check 3: TodoWrite Status**\n"
OUTPUT+="   ℹ️  TodoWrite state is session-specific (cannot verify from hook)\n"
OUTPUT+="   → Claude will confirm TodoWrite is cleared before proceeding\n"

# Check 4: IMPLEMENTATION_PLAN.md updated
OUTPUT+="**Check 4: Implementation Plan Updates**\n"
PHASE_STATUS=$(grep "Phase $CURRENT_PHASE:" IMPLEMENTATION_PLAN.md | grep -o "Status: [^|]*" | head -n 1)
if echo "$PHASE_STATUS" | grep -qi "complete"; then
  OUTPUT+="   ✅ Phase $CURRENT_PHASE marked as complete in plan\n"
else
  OUTPUT+="   ❌ Phase $CURRENT_PHASE not marked complete (Status: ${PHASE_STATUS:-Unknown})\n"
  ALL_CHECKS_PASS=false
fi

# Check 5: Tests passing (if applicable based on phase)
OUTPUT+="**Check 5: Tests & Build**\n"
if [ -f "pytest.ini" ] || [ -f "requirements-dev.txt" ]; then
  OUTPUT+="   ℹ️  Test framework detected\n"
  OUTPUT+="   → Tests should be run manually before confirming compaction\n"
else
  OUTPUT+="   ⚠️  No test framework detected yet (early phase)\n"
fi

# Summary
OUTPUT+="\n---\n"
if [ "$ALL_CHECKS_PASS" = true ]; then
  OUTPUT+="✅ **Verification PASSED** - Ready for compaction\n"
  OUTPUT+="   Please confirm all items above before proceeding.\n"
else
  OUTPUT+="❌ **Verification FAILED** - Not ready for compaction\n"
  OUTPUT+="   Please address the failed checks above.\n"
fi

OUTPUT+="\n💡 **Recommendation:**\n"
if [ "$ALL_CHECKS_PASS" = true ]; then
  OUTPUT+="   You can proceed with compaction. Review the completion report\n"
  OUTPUT+="   at \`$COMPLETION_FILE\` before confirming.\n"
else
  OUTPUT+="   Complete remaining tasks and create completion report before compacting.\n"
  OUTPUT+="   Use \`/verify-phase\` command to re-check status.\n"
fi

# Output results
echo -e "$OUTPUT"

# Return JSON feedback
cat <<EOF
{
  "hookSpecificOutput": {
    "hookEventName": "PreCompact",
    "additionalContext": "Pre-compaction verification completed. All checks pass: $ALL_CHECKS_PASS. Current phase: $CURRENT_PHASE."
  }
}
EOF

# Exit code (0 = success, but compaction still requires user approval)
exit 0
