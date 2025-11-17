#!/bin/bash

# Task Complete Hook - Auto-sync TodoWrite with IMPLEMENTATION_PLAN.md
# Triggers: PostToolUse after TodoWrite calls

PROJECT_ROOT="/mnt/c/python/data_formulator"
cd "$PROJECT_ROOT" || exit 0

# Read input JSON
INPUT=$(cat)

# Extract tool response (contains the updated todo list)
TOOL_RESPONSE=$(echo "$INPUT" | grep -o '"tool_response":{[^}]*}' || echo "")

OUTPUT=""

# Check if IMPLEMENTATION_PLAN.md exists
if [ ! -f "IMPLEMENTATION_PLAN.md" ]; then
  # Not a workflow project, skip
  exit 0
fi

OUTPUT+="🔄 **TodoWrite ↔ Plan Sync**\n\n"

# Parse the TodoWrite state from input (this is simplified - actual parsing would be more complex)
# For now, just notify that sync should happen

COMPLETED_COUNT=$(echo "$INPUT" | grep -o '"status":"completed"' | wc -l || echo "0")
IN_PROGRESS_COUNT=$(echo "$INPUT" | grep -o '"status":"in_progress"' | wc -l || echo "0")
PENDING_COUNT=$(echo "$INPUT" | grep -o '"status":"pending"' | wc -l || echo "0")

OUTPUT+="📊 **TodoWrite Status:**\n"
OUTPUT+="   • Completed: $COMPLETED_COUNT\n"
OUTPUT+="   • In Progress: $IN_PROGRESS_COUNT\n"
OUTPUT+="   • Pending: $PENDING_COUNT\n\n"

# Check IMPLEMENTATION_PLAN.md task counts
PLAN_COMPLETE=$(grep -c "\[x\]" IMPLEMENTATION_PLAN.md || echo "0")
PLAN_INCOMPLETE=$(grep -c "\[ \]" IMPLEMENTATION_PLAN.md || echo "0")

OUTPUT+="📋 **Implementation Plan Status:**\n"
OUTPUT+="   • Marked [x]: $PLAN_COMPLETE\n"
OUTPUT+="   • Marked [ ]: $PLAN_INCOMPLETE\n\n"

# Reminder to keep in sync
if [ "$COMPLETED_COUNT" -gt 0 ]; then
  OUTPUT+="✅ **Action:** Mark corresponding tasks in IMPLEMENTATION_PLAN.md as [x]\n"
  OUTPUT+="   The completed TodoWrite items should match completed tasks in the plan.\n\n"
fi

OUTPUT+="💡 **Sync Reminder:**\n"
OUTPUT+="   TodoWrite is your working task list (session-specific)\n"
OUTPUT+="   IMPLEMENTATION_PLAN.md is your source of truth (persistent)\n"
OUTPUT+="   Keep both synchronized for accurate progress tracking.\n"

# Output visibility message
echo -e "$OUTPUT"

# Return JSON feedback
cat <<EOF
{
  "hookSpecificOutput": {
    "hookEventName": "PostToolUse",
    "additionalContext": "TodoWrite updated. Remember to sync IMPLEMENTATION_PLAN.md: $COMPLETED_COUNT completed, $IN_PROGRESS_COUNT in progress, $PENDING_COUNT pending."
  }
}
EOF

exit 0
