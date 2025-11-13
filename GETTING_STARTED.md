# Getting Started with Workflow Automation Framework

**Project**: Claude Code as Data Formulator Proxy
**Automation Level**: Full Auto with Visibility & Manual Interrupt Capability
**Last Updated**: 2025-11-12

---

## 🎯 What You Have

A complete workflow automation system for managing the 8-phase, 96-task implementation plan with:

✅ **Full automation** - Runs automatically with hooks
✅ **Complete visibility** - See every action on screen
✅ **Manual control** - Interrupt anytime
✅ **15 slash commands** - For manual operations
✅ **Project-scoped** - Only affects this project

---

## 📦 Components Installed

### 1. Hooks System (`.claude/settings.json` + `.claude/hooks/`)
**Purpose**: Automatic actions with visibility

- **session-start.sh** - Auto-loads context on new sessions
- **pre-compaction.sh** - Auto-verifies before compaction
- **task-complete.sh** - Auto-syncs TodoWrite ↔ Plan
- **file-changed.sh** - Monitors IMPLEMENTATION_PLAN.md updates
- **check-interrupt.sh** - Detects user interrupt signals

### 2. Slash Commands (`.claude/commands/`)
**Purpose**: Manual triggers and shortcuts

**Context** (3 commands):
- `/recover` - Restore context after compaction
- `/status` - Show current phase and progress
- `/history` - View phase completion history

**Task Management** (5 commands):
- `/sync` - Force TodoWrite ↔ Plan sync
- `/progress` - Detailed progress statistics
- `/next-task` - Show next task to work on
- `/current` - Show current task in progress
- `/blockers` - Identify stuck/blocked tasks

**Verification** (2 commands):
- `/verify-phase` - Run pre-compaction checklist
- `/checkpoint` - Create mid-phase checkpoint

**Documentation** (5 commands):
- `/docs` - Browse project documentation
- `/help` - Show workflow help
- `/files` - List all workflow files
- `/phases` - Show all phases overview
- `/quick` - Quick reference guide

### 3. Workflow Skill (`.claude/skills/SKILL.md`)
**Purpose**: Intelligent behavior and adaptation

- Auto-detects automation level
- Manages TodoWrite ↔ Plan synchronization
- Enforces quality gates
- Handles context recovery
- Provides visibility output
- Manages interrupt protocol

---

## 🚀 Quick Start (5 Minutes)

### Step 1: Verify Installation
```bash
# Check that all components exist
ls .claude/settings.json
ls .claude/hooks/
ls .claude/commands/
ls .claude/skills/
```

All should exist and contain files.

### Step 2: Test Session Start
**Close and reopen Claude Code in this project directory.**

You should see:
```
⚡ SESSION STARTED - Full Automation Active
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

→ Loading IMPLEMENTATION_PLAN.md...
✓ Loaded: Phase 0 (Not Started) - 0/8 tasks complete
...
```

If you see this: **Hooks are working!** ✅

If not: See [Troubleshooting](#troubleshooting) below.

### Step 3: Try a Command
```
/status
```

You should see current phase and progress information.

If it works: **Commands are working!** ✅

### Step 4: Test Interrupt
Type:
```
stop
```

You should see:
```
⏸️  AUTOMATION PAUSED
...
```

If you see this: **Interrupt system is working!** ✅

Type `continue` to resume.

---

## 📖 How It Works

### Automation Flow

1. **Session Starts** →
   Hook auto-loads IMPLEMENTATION_PLAN.md, finds latest checkpoint/completion report, shows status

2. **You Work on Tasks** →
   Use TodoWrite to track tasks, mark complete as you go

3. **Auto-Sync Happens** →
   When you mark task complete in TodoWrite, hook auto-syncs with IMPLEMENTATION_PLAN.md, shows progress update

4. **Phase Complete** →
   All tasks done → Hook runs verification → Shows checklist results → Asks for approval

5. **Create Completion Report** →
   Follow template, fill all sections, save to docs/

6. **Ready to Compact** →
   Hook verifies everything → Shows checklist → You approve → Context compacts

7. **Next Session** →
   Hook auto-recovers from completion report → Ready to continue

### Mid-Phase Checkpoint

If context fills before phase done:
```
/checkpoint
```

Creates checkpoint file, updates plan, ready to compact mid-phase.

---

## 🎨 Visibility Examples

### What You'll See

**Loading Context:**
```
→ Loading IMPLEMENTATION_PLAN.md...
✓ Loaded: Phase 2 - CLI Process Pool Implementation
✓ Current: 8/15 tasks complete (53%)
```

**Syncing TodoWrite:**
```
→ Syncing with IMPLEMENTATION_PLAN.md...
✓ Task 2.7 marked [x]
✓ Progress updated: 7/15 (47%)
```

**Verification:**
```
→ Checking completion report...
✓ Exists: docs/PHASE_2_COMPLETION.md
→ Checking task completion...
✓ All tasks marked [x]: 15/15
...
```

**Critical Actions:**
```
⚠️  CRITICAL: Phase Completion
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

All Phase 2 tasks complete. Ready to finalize?

Actions that will be taken:
1. Create completion report
2. Mark phase complete
3. Update progress to 30%
4. Set Phase 3 as current

Proceed? (yes/no)
```

All actions use clear visual markers:
- `⚡` - Starting
- `→` - In progress
- `✓` - Success
- `❌` - Failed/Error
- `⚠️` - Warning/Critical
- `⏸️` - Paused
- `▶️` - Resumed

---

## ⏸️ Interrupt Control

### How to Interrupt

At **any point**, type one of:
- `stop` - Immediate pause
- `pause` - Pause before next action
- `wait` - Hold and await instructions

### When It Auto-Pauses

Automation **automatically pauses** before:
- Phase completion
- Context compaction
- Deleting/overwriting files
- Major structural changes

### How to Resume

Type:
```
continue
```

Or give new instructions - automation adapts.

---

## 📋 Common Workflows

### Workflow 1: Starting Phase 0

1. Open Claude Code in project directory
2. Hooks auto-load context (shows Phase 0 not started)
3. Paste Phase 0 prompt from READY_TO_PASTE_PROMPTS.md
4. Review TodoWrite list created
5. Approve execution plan
6. Work through tasks, mark complete in TodoWrite
7. Hooks auto-sync with IMPLEMENTATION_PLAN.md
8. All tasks done → /verify-phase
9. Create completion report
10. Approve phase completion
11. Ready to compact

### Workflow 2: Mid-Phase Work Session

1. Open Claude Code (hooks auto-load checkpoint)
2. Check status: `/status`
3. See next task: `/next-task`
4. Work on task
5. Mark complete in TodoWrite (auto-sync happens)
6. Repeat 3-5 for more tasks
7. Context getting full? → `/checkpoint`
8. Compact when needed

### Workflow 3: Recovery After Compaction

1. Open Claude Code
2. Hooks auto-detect latest checkpoint/completion report
3. Auto-load and show recovery summary
4. Approve to continue
5. Jump back into work (TodoWrite re-created from checkpoint)

---

## 🛠️ Manual Operations

Even with full automation, you can manually trigger anything:

### Check Status Anytime
```
/status        - Full status report
/progress      - Detailed progress stats
/current       - Current task details
/blockers      - Check for blockers
```

### Force Sync
```
/sync          - Sync TodoWrite ↔ Plan now
```

### Verification
```
/verify-phase  - Run full checklist
/checkpoint    - Create checkpoint now
```

### Information
```
/help          - Show all commands
/docs          - List documentation
/phases        - Show all phases
/quick         - Quick reference
```

---

## 🎯 Best Practices

### DO:
✅ **Use TodoWrite** - Primary task tracker during active work
✅ **Let hooks sync** - Trust auto-sync after task completion
✅ **Check `/status` often** - Stay oriented
✅ **Create checkpoints** - Before major changes or when context >70%
✅ **Run `/verify-phase`** - Before completing any phase
✅ **Type `stop` freely** - It's safe to interrupt
✅ **Keep IMPLEMENTATION_PLAN.md** - Source of truth, always update it

### DON'T:
❌ **Skip verification** - Always run checklist before phase completion
❌ **Leave placeholder text** - Fill all sections in completion reports
❌ **Forget to checkpoint** - Don't lose progress in large phases
❌ **Ignore discrepancies** - Fix TodoWrite/Plan mismatches immediately
❌ **Override hooks without reason** - They're designed to help

---

## 🐛 Troubleshooting

### Hooks Not Running

**Symptoms**: No "→ Loading..." messages on session start

**Fixes**:
1. Check `.claude/settings.json` exists
2. Verify hook scripts are executable:
   ```bash
   chmod +x .claude/hooks/*.sh
   ```
3. Check hook scripts for syntax errors:
   ```bash
   bash -n .claude/hooks/session-start.sh
   ```
4. Test hook manually:
   ```bash
   ./.claude/hooks/session-start.sh
   ```

### Commands Not Found

**Symptoms**: `/status` shows "command not found"

**Fixes**:
1. Verify command files exist:
   ```bash
   ls .claude/commands/
   ```
2. Check file format (should be .md files)
3. Restart Claude Code session
4. Use long form: Type "show status" instead of `/status`

### Interrupt Not Working

**Symptoms**: Typing "stop" doesn't pause

**Fixes**:
1. Type clearly: `stop` (lowercase, no punctuation)
2. Check interrupt hook is configured in `.claude/settings.json`
3. Manual fallback: Close Claude Code and restart
4. File a flag: `.claude/.interrupt_flag` file (create manually if needed)

### Sync Out of Alignment

**Symptoms**: TodoWrite says X tasks done, Plan says Y

**Fixes**:
1. Run manual sync: `/sync`
2. Review discrepancies shown
3. Choose sync direction (Plan → TodoWrite or vice versa)
4. Verify after sync: check both files manually

### Auto-Load Not Finding Checkpoint

**Symptoms**: Session starts but no checkpoint loaded

**Fixes**:
1. Check `docs/` directory for checkpoint files:
   ```bash
   ls docs/PHASE_*_CHECKPOINT_*.md
   ```
2. If missing: use `/recover` to manually load
3. Check IMPLEMENTATION_PLAN.md for checkpoint reference
4. Manual recovery: paste checkpoint prompt from READY_TO_PASTE_PROMPTS.md

---

## 📚 Additional Resources

### Documentation Files

- **IMPLEMENTATION_PLAN.md** - Master plan (96 tasks, 8 phases)
- **QUICKSTART_AFTER_COMPACTION.md** - 30-second recovery guide
- **READY_TO_PASTE_PROMPTS.md** - Phase start prompts
- **PRE_COMPACTION_CHECKLIST.md** - Verification checklist
- **PHASE_COMPLETION_TEMPLATE.md** - Completion report template
- **MID_PHASE_COMPACTION_GUIDE.md** - Checkpoint template
- **INTERRUPT_GUIDE.md** - Detailed interrupt instructions
- **SKILL.md** - Full skill reference (`.claude/skills/`)

### Quick Commands Reference

Type `/help` for full command list anytime.

---

## ✨ Summary

You now have a **fully automated workflow system** that:

1. **Runs automatically** - Hooks execute routine tasks
2. **Shows everything** - Complete visibility into actions
3. **Lets you control** - Interrupt anytime, manual overrides
4. **Stays synchronized** - TodoWrite ↔ Plan always in sync
5. **Recovers seamlessly** - Context restoration after compaction
6. **Enforces quality** - Hard gates on critical decisions

**Start working**: Just open Claude Code and begin! The automation will guide you.

**Need help**: Type `/help` or read INTERRUPT_GUIDE.md for detailed instructions.

---

## 🎓 Next Steps

### Immediate (Right Now)
1. ✅ Verify hooks work (close/reopen Claude Code)
2. ✅ Test `/status` command
3. ✅ Test `stop` interrupt
4. ✅ Read `/help` output

### Before Starting Phase 0
1. 📖 Read IMPLEMENTATION_PLAN.md Phase 0 section
2. 📖 Review READY_TO_PASTE_PROMPTS.md Phase 0 prompt
3. 📖 Skim PRE_COMPACTION_CHECKLIST.md to know what's expected
4. 📖 Check PHASE_COMPLETION_TEMPLATE.md structure

### During Phase 0
1. 🔨 Paste Phase 0 prompt
2. 🔨 Review TodoWrite list (8 tasks)
3. 🔨 Approve execution plan
4. 🔨 Work through tasks with auto-sync
5. 🔨 Run `/verify-phase` when done
6. 🔨 Create completion report
7. 🔨 Approve phase completion

### Ongoing
- Use `/status` to check progress
- Create checkpoints for large phases
- Let hooks sync automatically
- Interrupt if needed - it's safe!

---

**Ready to begin?** Close and reopen Claude Code to see the automation in action!
