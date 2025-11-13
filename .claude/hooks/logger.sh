#!/bin/bash

# Centralized logging utility for workflow automation
# Usage: source this file, then call log functions

PROJECT_ROOT="/mnt/c/python/data_formulator"
LOG_DIR="$PROJECT_ROOT/.claude/logs"
LOG_FILE="$LOG_DIR/automation.log"
SESSION_LOG="$LOG_DIR/session_$(date +%Y%m%d_%H%M%S).log"

# Ensure log directory exists
mkdir -p "$LOG_DIR"

# Log levels
LOG_LEVEL_DEBUG=0
LOG_LEVEL_INFO=1
LOG_LEVEL_WARN=2
LOG_LEVEL_ERROR=3

# Current log level (set in config or default to INFO)
CURRENT_LOG_LEVEL=${WORKFLOW_LOG_LEVEL:-$LOG_LEVEL_INFO}

# Logging function
log() {
    local level=$1
    shift
    local message="$@"
    local timestamp=$(date '+%Y-%m-%d %H:%M:%S')
    local level_name=""

    case $level in
        $LOG_LEVEL_DEBUG) level_name="DEBUG" ;;
        $LOG_LEVEL_INFO)  level_name="INFO " ;;
        $LOG_LEVEL_WARN)  level_name="WARN " ;;
        $LOG_LEVEL_ERROR) level_name="ERROR" ;;
    esac

    # Only log if level is high enough
    if [ $level -ge $CURRENT_LOG_LEVEL ]; then
        local log_entry="[$timestamp] [$level_name] $message"
        echo "$log_entry" >> "$LOG_FILE"
        echo "$log_entry" >> "$SESSION_LOG"
    fi
}

# Convenience functions
log_debug() { log $LOG_LEVEL_DEBUG "$@"; }
log_info()  { log $LOG_LEVEL_INFO "$@"; }
log_warn()  { log $LOG_LEVEL_WARN "$@"; }
log_error() { log $LOG_LEVEL_ERROR "$@"; }

# Log with context (hook name, event, etc.)
log_hook() {
    local hook_name=$1
    local event=$2
    shift 2
    local message="$@"
    log_info "[$hook_name] [$event] $message"
}

# Log structured data (for parsing later)
log_structured() {
    local event_type=$1
    local data=$2
    local timestamp=$(date '+%Y-%m-%d %H:%M:%S')
    echo "{\"timestamp\":\"$timestamp\",\"type\":\"$event_type\",\"data\":$data}" >> "$LOG_FILE.json"
}

# Log session start
log_session_start() {
    log_info "========== SESSION STARTED =========="
    log_info "Session log: $SESSION_LOG"
    log_structured "session_start" "{\"session_log\":\"$SESSION_LOG\"}"
}

# Log session end
log_session_end() {
    log_info "========== SESSION ENDED =========="
}

# Export functions
export -f log log_debug log_info log_warn log_error log_hook log_structured log_session_start log_session_end
export LOG_FILE SESSION_LOG LOG_DIR
