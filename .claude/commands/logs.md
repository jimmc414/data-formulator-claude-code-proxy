---
description: View automation logs and workflow activity
argument-hint: [recent|full|session|errors]
---

# View Automation Logs

Show logs of workflow automation activity for review and debugging.

## Your Task

Show automation logs based on the argument provided (or default to recent).

### Arguments

- **No argument or "recent"**: Show last 50 log entries
- **"full"**: Show complete log file
- **"session"**: Show current session log only
- **"errors"**: Show only ERROR and WARN entries
- **"summary"**: Show summary statistics

### Steps

1. **Check if logs exist**
   ```bash
   ls -lh .claude/logs/
   ```

2. **Based on argument, show appropriate logs:**

**Recent (default):**
```bash
tail -n 50 .claude/logs/automation.log
```

**Full:**
```bash
cat .claude/logs/automation.log
```

**Session (latest):**
```bash
ls -t .claude/logs/session_*.log | head -n 1 | xargs cat
```

**Errors only:**
```bash
grep -E '\[ERROR\]|\[WARN \]' .claude/logs/automation.log
```

**Summary:**
```bash
echo "=== LOG SUMMARY ==="
echo "Total log entries: $(wc -l < .claude/logs/automation.log)"
echo "Sessions logged: $(ls .claude/logs/session_*.log 2>/dev/null | wc -l)"
echo "Errors: $(grep -c '\[ERROR\]' .claude/logs/automation.log 2>/dev/null || echo 0)"
echo "Warnings: $(grep -c '\[WARN \]' .claude/logs/automation.log 2>/dev/null || echo 0)"
echo ""
echo "Recent activity (last 10 entries):"
tail -n 10 .claude/logs/automation.log
```

### Output Format

Present logs in a readable format:

```
📋 AUTOMATION LOGS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

[Showing: Recent 50 entries]

[2025-11-12 16:55:23] [INFO ] [session-start] [STARTED] Session start hook triggered
[2025-11-12 16:55:24] [INFO ] [session-start] [CONTEXT] Loading IMPLEMENTATION_PLAN.md
[2025-11-12 16:55:24] [INFO ] [session-start] [STATUS] Phase 0 (not started)
[2025-11-12 16:55:25] [INFO ] [session-start] [COMPLETE] Session start hook completed

[Log entries...]

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

💡 Commands:
   /logs recent   - Last 50 entries (default)
   /logs full     - Complete log
   /logs session  - Current session only
   /logs errors   - Errors and warnings only
   /logs summary  - Statistics and recent activity
```

### If Logs Don't Exist

```
ℹ️  No logs found yet.

Logs will be created when:
• Hooks execute (session-start, task-complete, etc.)
• Automation actions occur
• Errors are detected

Log location: .claude/logs/
```

### Additional Info

Show log file locations:
```
📁 Log Files:
   • Main log: .claude/logs/automation.log
   • Session logs: .claude/logs/session_YYYYMMDD_HHMMSS.log
   • JSON log: .claude/logs/automation.log.json (structured)

Last updated: [timestamp of most recent log entry]
File size: [size of automation.log]
```

## Notes

- Logs capture all hook executions
- Includes timestamps, log levels, and context
- Useful for debugging and reviewing automation behavior
- Can help identify issues or unexpected behavior
- Safe to delete old session logs to save space
