# Control Reference - One Page Guide

**Quick reference for controlling workflow automation**

---

## 🎯 How to Start

**Step 1: Launch Claude**

| Command | Mode | Behavior |
|---------|------|----------|
| `claude` | Attended | Manual approvals, full control |
| `claude --dangerously-skip-permissions` | **Unattended** | **Countdown auto-approvals** |

**Step 2: After hook loads, start work**

```
start Phase 0
```
or
```
begin Phase 0 - Input Synthesis & Planning
```

**Important**: Hook shows status but waits for your instruction to begin!

---

## ⌨️ Control Keywords

### Stop/Pause
- `stop` - Pause immediately
- `pause` - Pause gracefully
- `wait` - Hold indefinitely

### Resume/Approve
- `continue` - Resume execution
- `yes` - Approve immediately
- `go` - Resume (alternative)

### Modify
- `revise` - Modify plan
- `skip` - Skip current step
- `retry` - Retry after error

### Cancel
- `no` - Decline approval
- `cancel` - Cancel operation
- `abort` - Emergency stop

---

## ⏱️ Countdown Timers (Unattended Mode)

| Action Type | Countdown |
|-------------|-----------|
| Small plan (<5 steps) | 10 seconds |
| Medium plan (5-10 steps) | 20 seconds |
| Large plan (>10 steps) | 30 seconds |
| Phase completion | 30 seconds |
| Compaction | 30 seconds |
| Errors | ∞ (waits forever) |

**During countdown:**
- Type `stop` → Cancel
- Type `yes` → Skip countdown, go now
- Type `revise` → Modify plan
- Wait → Auto-approve at 0

---

## 🔧 Manual Commands

| Command | Purpose |
|---------|---------|
| `/status` | Check current state |
| `/progress` | See progress stats |
| `/sync` | Force TodoWrite sync |
| `/verify-phase` | Run verification |
| `/checkpoint` | Create checkpoint |
| `/help` | Show all commands |

---

## 🛑 Auto-Pause Situations

Automation **automatically pauses** on:
- ❌ Test failures
- ❌ Build failures
- ❌ Any error
- ⚠️ Phase completion (30s countdown)
- ⚠️ Compaction (30s countdown)

---

## 📊 Workflow Stages

```
1. PLANNING    → Plan shown
2. APPROVAL    → Countdown or manual
3. EXECUTION   → Step-by-step
4. COMPLETION  → Verify then approve
```

**You control:** Every approval point
**You see:** Every action (⚡→✓ markers)
**You can:** Interrupt anytime (type 'stop')

---

## 💡 Quick Scenarios

**Interrupt during countdown:**
```
[20... 19... 18...]
You: stop
Result: ⏸️ Paused
```

**Skip countdown:**
```
[30... 29... 28...]
You: yes
Result: ▶️ Proceeds immediately
```

**Revise plan:**
```
[Plan shown with countdown]
You: revise
Result: → Plan modification mode
```

**Resume after pause:**
```
⏸️ Paused
You: continue
Result: ▶️ Resumed
```

**Error handling:**
```
❌ Test failed
→ Auto-paused
You: (fix issue)
You: retry
Result: ▶️ Retries the step
```

---

## 🎯 Key Principle

**Even in full unattended mode:**
- ✅ Complete visibility (see everything)
- ✅ Full control (interrupt anytime)
- ✅ Safety nets (auto-pause on errors)

**Type 'stop' anytime** - automation pauses immediately!

---

For detailed flowcharts: **DECISION_TREE.md**
For comprehensive guide: **UNATTENDED_MODE_GUIDE.md**
For pocket reference: **QUICK_REFERENCE_CARD.md**
