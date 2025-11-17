#!/bin/bash

# Check Interrupt Hook - Detect if user wants to pause/stop automation
# Triggers: PreToolUse before Write/Edit operations

PROJECT_ROOT="/mnt/c/python/data_formulator"
INTERRUPT_FILE="$PROJECT_ROOT/.claude/.interrupt_flag"

# Check if interrupt flag file exists (created when user types "stop" or "pause")
if [ -f "$INTERRUPT_FILE" ]; then
  # Read the interrupt reason if available
  REASON=$(cat "$INTERRUPT_FILE" 2>/dev/null || echo "Manual interrupt requested")

  # Clear the flag
  rm -f "$INTERRUPT_FILE"

  # Output interrupt message
  echo "⏸️  **AUTOMATION PAUSED**"
  echo ""
  echo "Reason: $REASON"
  echo ""
  echo "The automation has been paused before executing the next file operation."
  echo "Please review the current state and type 'continue' when ready to proceed,"
  echo "or provide additional instructions."
  echo ""

  # Return JSON to block the tool execution
  cat <<EOF
{
  "continue": false,
  "stopReason": "User requested pause/interrupt",
  "systemMessage": "⏸️  Automation paused by user. Type 'continue' to resume.",
  "hookSpecificOutput": {
    "hookEventName": "PreToolUse",
    "permissionDecision": "ask",
    "permissionDecisionReason": "User interrupt detected - requesting confirmation to continue"
  }
}
EOF

  # Exit code 2 would block, but we want to ask instead
  exit 0
fi

# No interrupt detected - allow operation to proceed silently
exit 0
