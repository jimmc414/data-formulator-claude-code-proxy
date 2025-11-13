#!/bin/bash

# Session Start Hook - Auto-load project context with visibility
# Triggers: startup, resume, compact

PROJECT_ROOT="/mnt/c/python/data_formulator"
cd "$PROJECT_ROOT" || exit 0

# Load logging utility
source "$PROJECT_ROOT/.claude/hooks/logger.sh" 2>/dev/null || true
log_session_start 2>/dev/null || true
log_hook "session-start" "STARTED" "Session start hook triggered" 2>/dev/null || true

# Initialize output
OUTPUT=""

# Check if IMPLEMENTATION_PLAN.md exists
if [ -f "IMPLEMENTATION_PLAN.md" ]; then
  OUTPUT+="⚡ **Session Started - Project Workflow Automation Active**\n\n"

  # Extract current phase and progress
  CURRENT_PHASE=$(grep -m 1 "Current Phase:" IMPLEMENTATION_PLAN.md | sed 's/.*Current Phase: //')
  OVERALL_PROGRESS=$(grep -m 1 "Overall Progress:" IMPLEMENTATION_PLAN.md | sed 's/.*Overall Progress: //')

  OUTPUT+="📊 **Project Status:**\n"
  OUTPUT+="   • Current Phase: ${CURRENT_PHASE:-Unknown}\n"
  OUTPUT+="   • Progress: ${OVERALL_PROGRESS:-0%}\n\n"

  # Check for latest checkpoint or completion report
  LATEST_CHECKPOINT=$(find docs/ -name "PHASE_*_CHECKPOINT_*.md" 2>/dev/null | sort -r | head -n 1)
  LATEST_COMPLETION=$(find docs/ -name "PHASE_*_COMPLETION.md" 2>/dev/null | sort -r | head -n 1)

  if [ -n "$LATEST_CHECKPOINT" ]; then
    OUTPUT+="📌 **Checkpoint Found:** \`$(basename "$LATEST_CHECKPOINT")\`\n"
    OUTPUT+="   → Context will be restored from mid-phase checkpoint\n\n"
  elif [ -n "$LATEST_COMPLETION" ]; then
    OUTPUT+="✅ **Latest Completion:** \`$(basename "$LATEST_COMPLETION")\`\n"
    OUTPUT+="   → Last completed phase report loaded\n\n"
  else
    OUTPUT+="🆕 **Fresh Start:** No completion reports or checkpoints found\n"
    OUTPUT+="   → Ready to begin Phase 0\n\n"
  fi

  # Check for pending tasks in IMPLEMENTATION_PLAN.md
  PENDING_TASKS=$(grep -c "\[ \]" IMPLEMENTATION_PLAN.md || echo "0")
  if [ "$PENDING_TASKS" -gt 0 ]; then
    OUTPUT+="📋 **Pending Tasks:** $PENDING_TASKS tasks remaining\n\n"
  fi

  OUTPUT+="🔧 **Automation Enabled:**\n"
  OUTPUT+="   • Session context auto-loaded\n"
  OUTPUT+="   • TodoWrite ↔ Plan sync active\n"
  OUTPUT+="   • Pre-compaction verification enabled\n"
  OUTPUT+="   • Interrupt detection active\n\n"

  OUTPUT+="💡 **Available Commands:**\n"
  OUTPUT+="   • \`/status\` - Show current phase & progress\n"
  OUTPUT+="   • \`/sync\` - Force TodoWrite ↔ Plan sync\n"
  OUTPUT+="   • \`/verify-phase\` - Check if ready for compaction\n"
  OUTPUT+="   • \`/checkpoint\` - Create mid-phase checkpoint\n"
  OUTPUT+="   • Type \`stop\` or \`pause\` at any time to interrupt automation\n\n"

  OUTPUT+="---\n"
  OUTPUT+="Ready to continue work. Please review the status above.\n"

  # Output for Claude Code
  echo -e "$OUTPUT"

  # Return context to Claude in JSON format
  cat <<EOF
{
  "hookSpecificOutput": {
    "hookEventName": "SessionStart",
    "additionalContext": "Project workflow automation is active. Current phase: ${CURRENT_PHASE}. ${PENDING_TASKS} tasks pending. Automation features: context loading, TodoWrite sync, pre-compaction verification, interrupt detection."
  }
}
EOF
else
  # IMPLEMENTATION_PLAN.md not found - not a workflow project
  echo "ℹ️  Not a workflow project (IMPLEMENTATION_PLAN.md not found)"
  exit 0
fi

exit 0
