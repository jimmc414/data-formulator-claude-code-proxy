# Interrupt & Control Guide

**Full Automation with Manual Override**

---

## 🎯 Philosophy

The automation framework is designed to run automatically BUT allow you full control:
- Automation executes routine tasks
- You can interrupt at **any time**
- Critical decisions always require approval
- You're never locked out of manual control

---

## ⏸️ How to Interrupt

### Simple: Just Type These Words

| Command | Effect | When to Use |
|---------|--------|-------------|
| `stop` | Immediate pause before next action | When you need to review state |
| `pause` | Pause gracefully at safe point | When you want to slow down |
| `wait` | Hold indefinitely for instructions | When you need to think/research |

**Just type the word** - no special syntax needed!

---

## 🛑 What Happens When You Interrupt

### Immediate Feedback

```
You: stop

⏸️  AUTOMATION PAUSED
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Automation stopped before: Edit IMPLEMENTATION_PLAN.md

Current state:
• Task 2.9 marked complete in TodoWrite ✓
• IMPLEMENTATION_PLAN.md NOT yet updated
• Progress calculation NOT yet updated

You can now:
1. Type 'continue' to resume automation
2. Manually inspect files before continuing
3. Give new instructions
4. Type '/status' to see current state

What would you like to do?
```

### State Preservation

When you interrupt, the system:
✅ **Preserves** all completed work
✅ **Shows** exactly where it stopped
✅ **Lists** what's pending
✅ **Waits** for your instruction
❌ **Does NOT** lose any progress

---

## ▶️ How to Resume

### Option 1: Continue Automation
```
You: continue
```

Resumes exactly where it left off.

### Option 2: Give New Instructions
```
You: Actually, let me manually update the plan first
```

Automation adapts to new instructions.

### Option 3: Take Manual Control
```
You: /status
```

Use commands or direct requests - automation stands by.

---

## 🛡️ Safety Levels

### Safe to Interrupt (No Risk)
- ✅ File reads
- ✅ Status checks
- ✅ Progress calculations
- ✅ Display operations
- ✅ Verification runs

Interrupt anytime - no side effects.

### Needs Care (Minor Risk)
- ⚠️ During file write
- ⚠️ During test execution
- ⚠️ During sync operation

System will complete the current operation, then pause.

### Protected (Can't Interrupt)
- 🔒 Critical file writes are atomic
- 🔒 Git operations complete before pause
- 🔒 Verification always finishes

These operations are quick (~1 second) and complete before acknowledging interrupt.

---

## 🎯 Auto-Pause Points

Automation **automatically pauses** (even if you don't type "stop") before:

### 1. Phase Completion
```
🛑 AUTO-PAUSE: Phase Completion
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

All Phase 2 tasks complete. Paused for review.

Review:
✓ 15/15 tasks complete
✓ All deliverables created
✓ Tests passing

Type 'continue' to proceed with phase completion,
or provide specific instructions.
```

**Why**: Phase completion is irreversible.

### 2. Context Compaction
```
🛑 AUTO-PAUSE: Ready for Compaction
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Verification complete. Ready to compact.

Before compacting:
✓ Completion report saved
✓ IMPLEMENTATION_PLAN.md updated
✓ All tasks verified

Type 'continue' to compact now,
or review files first.
```

**Why**: Compaction clears context - want to ensure you're ready.

### 3. File Deletion/Overwrite
```
🛑 AUTO-PAUSE: Overwrite Warning
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

About to overwrite: docs/PHASE_2_COMPLETION.md

Existing file size: 3.2 KB
New content size: 4.1 KB

This will replace the existing file.

Options:
1. 'continue' - Overwrite the file
2. 'backup' - Create backup first, then overwrite
3. 'cancel' - Cancel the operation

What would you like to do?
```

**Why**: Prevent accidental data loss.

### 4. Major Plan Changes
```
🛑 AUTO-PAUSE: Plan Structure Change
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

About to mark Phase 2 complete and advance to Phase 3.

Changes:
• Phase 2: Status → ✅ Complete
• Phase 3: Status → 🔄 In Progress
• Overall progress: 27/96 → 30/96

This updates the source of truth (IMPLEMENTATION_PLAN.md).

Proceed? (yes/no)
```

**Why**: IMPLEMENTATION_PLAN.md is source of truth - verify changes.

---

## 💡 Interrupt Scenarios

### Scenario 1: "I Want to Review Before Proceeding"

```
[Automation working through tasks]

You: pause

⏸️  PAUSED

Currently: About to sync Task 2.7 to plan

You: Show me what Task 2.7 did

Claude: [Shows task details, files changed, etc.]

You: Looks good, continue

▶️  RESUMED
```

**Use Case**: Check work quality before moving on.

### Scenario 2: "I Need to Fix Something"

```
[Automation about to mark task complete]

You: stop

⏸️  PAUSED

You: Actually, I need to add more tests first

Claude: Understood. Task remains "in_progress". Let me know when ready.

[You add tests]

You: Now mark it complete

Claude: [Marks task complete, resumes automation]
```

**Use Case**: Realize something's incomplete.

### Scenario 3: "I Want Manual Control Now"

```
[Automation running]

You: stop - I'll handle this phase manually

⏸️  PAUSED - Automation suspended

You can now:
• Work manually on tasks
• Use commands (/sync, /status, etc.)
• Update files directly

To re-enable automation:
1. Complete your manual work
2. Type "resume automation"

OR automation will resume on next session start.
```

**Use Case**: Prefer manual control for complex phase.

### Scenario 4: "Something Went Wrong"

```
[Automation updated plan incorrectly]

You: stop - rollback that last change

⏸️  PAUSED

Claude: I can help rollback. Which change?

You: The progress update - it showed 60% but should be 53%

Claude: Checking... you're right. Should I:
         1. Revert to 53% in IMPLEMENTATION_PLAN.md
         2. Show git diff to confirm change

You: Yes, revert to 53%

Claude: [Reverts] Done. Progress now 53%.
        Resume automation? (yes/no)
```

**Use Case**: Catch errors early.

---

## 🔄 Interaction Modes

### Full Auto (Default with Hooks)
- Automation runs
- Shows all actions
- Pauses at critical points
- You type `stop` to interrupt anytime

### Semi-Auto (With Commands)
- You trigger with `/command`
- Automation executes that command
- Shows results
- Waits for next command

### Manual (No Hooks/Commands)
- You request actions
- Claude prompts for approval
- You approve each step
- Full control, more steps

**You can switch between modes** anytime by interrupting.

---

## 🎓 Best Practices

### When to Interrupt

**DO interrupt when:**
✅ You want to review current state
✅ You notice an error or issue
✅ You need to manually adjust something
✅ You want to slow down and understand
✅ You're testing the system
✅ You want to take over manually

**DON'T interrupt just because:**
❌ You're curious (use `/status` instead)
❌ You want to see files (use `/docs` or Read tool)
❌ You're nervous (trust the visibility output)

### Tips for Smooth Operation

1. **Trust the visibility output** - Every action is shown with ⚡→✓ markers
2. **Use auto-pause points** - Let system pause automatically at critical moments
3. **Type 'continue' frequently** - After reviewing auto-pause information
4. **Interrupt early** - If something seems off, stop immediately
5. **Use commands for inspection** - `/status`, `/current`, `/docs` - don't interrupt just to look

---

## 🛠️ Manual Interrupt Methods

### Method 1: Keyword (Recommended)
```
stop
```
Simple, clear, works anywhere.

### Method 2: Create Interrupt Flag File
```bash
touch .claude/.interrupt_flag
echo "Manual review needed" > .claude/.interrupt_flag
```

Hooks check this file before major operations.

### Method 3: Command Override
```
/status
```

Issuing a command interrupts automation flow temporarily.

### Method 4: Session Restart (Last Resort)
Close and reopen Claude Code. Context recovery hook will restore state.

---

## 🐛 Troubleshooting Interrupts

### "stop" Not Working

**Try:**
1. Type clearly: `stop` (no punctuation)
2. Check interrupt hook is configured
3. Use flag method: `touch .claude/.interrupt_flag`
4. Manual: Close Claude Code

### Automation Resumes Too Quickly

**If pause ignored:**
1. Type: `wait` (more forceful than pause)
2. Create flag: `echo "WAIT" > .claude/.interrupt_flag`
3. Use command: `/status` (forces attention)

### Can't Resume After Interrupt

**If stuck:**
1. Type: `continue` explicitly
2. Or: Give new instruction (automation adapts)
3. Or: `/recover` to reload context
4. Last resort: Restart Claude Code session

### Lost Progress After Interrupt

**Shouldn't happen, but if it does:**
1. Check TodoWrite - your task state is there
2. Check IMPLEMENTATION_PLAN.md - last saved state
3. Check `docs/` for latest checkpoint
4. Use `/recover` to reload
5. Worst case: manually reconstruct from last checkpoint

---

## ✨ Summary

### Interrupt = Safety Net

The interrupt system ensures you're **never locked into automation**:
- One word (`stop`) pauses everything
- Clear feedback on current state
- Easy resume (`continue`)
- No progress lost
- Full manual override available

### Auto-Pause = Guard Rails

Auto-pause points protect you from:
- Accidental phase completion
- Premature compaction
- File overwrites
- Structural changes to plan

### Combined = Confident Automation

With both:
- ✅ Let automation run when all is well
- ✅ Stop anytime when something needs attention
- ✅ Trust auto-pause at critical moments
- ✅ Always have manual control option

---

**Key Takeaway**: Don't be afraid to interrupt. It's designed to be interrupted. The system is forgiving and preserves all your work.

Type `stop` freely - you can always `continue` when ready.
