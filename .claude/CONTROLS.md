# Workflow Automation - Control Reference

**Quick reference for all control keywords and triggers**

---

## 🎛️ Control Keywords

### Interrupt Keywords (Stop Automation)

| Keyword | Effect | Use When |
|---------|--------|----------|
| `stop` | Immediate pause before next action | Need to review current state |
| `pause` | Pause gracefully at safe point | Want to slow down |
| `wait` | Hold indefinitely for instructions | Need time to think/research |

### Resume Keywords (Continue Automation)

| Keyword | Effect | Use When |
|---------|--------|----------|
| `continue` | Resume from where paused | Ready to proceed |
| `yes` | Approve and proceed immediately | Skip countdown, go now |
| `go` | Same as continue | Alternative syntax |

### Modification Keywords (Change Behavior)

| Keyword | Effect | Use When |
|---------|--------|----------|
| `revise` | Modify current plan | Plan needs adjustment |
| `skip` | Skip current step/task | Want to bypass something |
| `retry` | Retry failed operation | After fixing an error |

### Negation Keywords (Cancel/Decline)

| Keyword | Effect | Use When |
|---------|--------|----------|
| `no` | Decline approval, don't proceed | Don't approve action |
| `cancel` | Cancel current operation | Abort what's happening |
| `abort` | Emergency stop | Critical issue |

---

## ⚡ Mode Triggers

### Attended Mode (Default)
**Trigger**: Start normally
```bash
claude
```

**Behavior**:
- Plans shown, wait for manual approval
- Prompts at critical steps
- Full control, more interaction

### Unattended Mode
**Trigger**: Use skip-permissions flag
```bash
claude --dangerously-skip-permissions
```

**Behavior**:
- Plans shown with countdown approval
- Auto-proceeds after timeout
- Minimal interaction required

---

## 📊 Countdown Control

During countdown timers:

| Action | Effect |
|--------|--------|
| Type `stop` | Cancel countdown, pause |
| Type `yes` | Skip countdown, proceed now |
| Type `revise` | Cancel and modify plan |
| Type nothing | Auto-approve when countdown reaches 0 |

**Countdown displays:**
```
🤖 Auto-approving in 20 seconds...
[20... 19... 18... 17... 16...]
```

---

## 🔧 Command Overrides

Manual commands work anytime:

| Command | Purpose |
|---------|---------|
| `/status` | Check current state |
| `/progress` | See progress stats |
| `/sync` | Force TodoWrite sync |
| `/verify-phase` | Run verification |
| `/checkpoint` | Create checkpoint |
| `/help` | Show all commands |

---

## 🛑 Auto-Pause Triggers

Automation **automatically pauses** on:
- ❌ Test failures
- ❌ Build failures
- ❌ Any error state
- ⚠️ Phase completion (30s countdown)
- ⚠️ Compaction (30s countdown)
- ⚠️ File deletion/overwrite

---

## 🎯 Context Reference

**How to know which mode you're in:**

```
Attended Mode:
"Ready to continue? (yes/no)"

Unattended Mode:
"🤖 Auto-approving in X seconds..."
```

---

## 💡 Quick Examples

### Stop during countdown:
```
[20... 19... 18...]
You: stop
⏸️  Paused
```

### Revise a plan:
```
[Plan shown with countdown]
You: revise
→ Plan revision mode activated
```

### Manual command during automation:
```
[Automation running]
You: /status
→ Shows status, automation pauses
```

### Resume after pause:
```
⏸️  Paused
You: continue
▶️  Resumed
```

---

For detailed guidance, see:
- **DECISION_TREE.md** - Complete workflow flowchart
- **CONTROL_REFERENCE.md** - One-page control guide
- **INTERRUPT_GUIDE.md** - Interrupt scenarios
- **UNATTENDED_MODE_GUIDE.md** - Unattended operation guide
