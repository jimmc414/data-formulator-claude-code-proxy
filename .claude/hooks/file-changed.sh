#!/bin/bash

# File Changed Hook - Monitor IMPLEMENTATION_PLAN.md updates
# Triggers: PostToolUse after Edit or Write to IMPLEMENTATION_PLAN.md

PROJECT_ROOT="/mnt/c/python/data_formulator"
cd "$PROJECT_ROOT" || exit 0

# Read input JSON
INPUT=$(cat)

# Extract the file that was modified
FILE_PATH=$(echo "$INPUT" | grep -o '"file_path":"[^"]*"' | cut -d'"' -f4)

# Only process if IMPLEMENTATION_PLAN.md was modified
if [[ "$FILE_PATH" != *"IMPLEMENTATION_PLAN.md"* ]]; then
  exit 0
fi

OUTPUT=""

OUTPUT+="📝 **IMPLEMENTATION_PLAN.md Updated**\n\n"

# Check for changes to task statuses
COMPLETED_TASKS=$(grep -c "\[x\]" IMPLEMENTATION_PLAN.md || echo "0")
INCOMPLETE_TASKS=$(grep -c "\[ \]" IMPLEMENTATION_PLAN.md || echo "0")
TOTAL_TASKS=$((COMPLETED_TASKS + INCOMPLETE_TASKS))
PROGRESS_PERCENT=$((COMPLETED_TASKS * 100 / TOTAL_TASKS))

OUTPUT+="📊 **Progress Update:**\n"
OUTPUT+="   • Completed: $COMPLETED_TASKS/$TOTAL_TASKS tasks ($PROGRESS_PERCENT%)\n"
OUTPUT+="   • Remaining: $INCOMPLETE_TASKS tasks\n\n"

# Extract current phase status
CURRENT_PHASE=$(grep -m 1 "Current Phase:" IMPLEMENTATION_PLAN.md | sed 's/.*Phase //' | cut -d' ' -f1)
OUTPUT+="📌 **Current Phase:** Phase $CURRENT_PHASE\n\n"

# Check if phase is complete
if [ -n "$CURRENT_PHASE" ]; then
  CURRENT_PHASE_START=$(grep -n "## Phase $CURRENT_PHASE:" IMPLEMENTATION_PLAN.md | cut -d: -f1)
  NEXT_PHASE=$((CURRENT_PHASE + 1))
  NEXT_PHASE_START=$(grep -n "## Phase $NEXT_PHASE:" IMPLEMENTATION_PLAN.md | cut -d: -f1)

  if [ -n "$CURRENT_PHASE_START" ] && [ -n "$NEXT_PHASE_START" ]; then
    PHASE_CONTENT=$(sed -n "${CURRENT_PHASE_START},${NEXT_PHASE_START}p" IMPLEMENTATION_PLAN.md)
    PHASE_INCOMPLETE=$(echo "$PHASE_CONTENT" | grep -c "\[ \]" || echo "0")

    if [ "$PHASE_INCOMPLETE" -eq 0 ]; then
      OUTPUT+="✅ **Phase $CURRENT_PHASE:** All tasks complete!\n"
      OUTPUT+="   Next steps:\n"
      OUTPUT+="   1. Create completion report: \`docs/PHASE_${CURRENT_PHASE}_COMPLETION.md\`\n"
      OUTPUT+="   2. Run \`/verify-phase\` to check readiness\n"
      OUTPUT+="   3. Review PRE_COMPACTION_CHECKLIST.md\n"
      OUTPUT+="   4. Compact when ready\n"
    else
      OUTPUT+="🔄 **Phase $CURRENT_PHASE:** $PHASE_INCOMPLETE tasks remaining\n"
    fi
  fi
fi

OUTPUT+="\n💡 **Reminder:** Keep TodoWrite synchronized with these changes.\n"

# Output visibility message
echo -e "$OUTPUT"

# Return JSON feedback
cat <<EOF
{
  "hookSpecificOutput": {
    "hookEventName": "PostToolUse",
    "additionalContext": "IMPLEMENTATION_PLAN.md updated. Progress: $COMPLETED_TASKS/$TOTAL_TASKS ($PROGRESS_PERCENT%). Current phase: $CURRENT_PHASE."
  }
}
EOF

exit 0
