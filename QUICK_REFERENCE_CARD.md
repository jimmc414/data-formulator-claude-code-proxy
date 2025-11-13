# Quick Reference Card - Workflow Automation

**Print/bookmark this page for quick reference**

---

## 🚀 START

**1. Launch Claude:**
| Command | Result |
|---------|--------|
| `claude` | **Attended** mode (manual control) |
| `claude --dangerously-skip-permissions` | **Unattended** mode (auto with countdowns) |

**2. Start work (after hook loads):**
```
start Phase 0
```
or
```
begin Phase 0 - Input Synthesis & Planning
```

**Hook loads context, but YOU start the work!**

---

## ⌨️ KEYWORDS

**Stop:** `stop` `pause` `wait`
**Go:** `continue` `yes` `go`
**Change:** `revise` `skip` `retry`
**Cancel:** `no` `cancel` `abort`

---

## ⏱️ COUNTDOWNS (Unattended)

- Small plan: **10s**
- Medium plan: **20s**
- Large plan: **30s**
- Phase done: **30s**
- Errors: **∞** (waits)

---

## 🔧 COMMANDS

```
/status      Current state
/progress    Progress stats
/sync        Force sync
/verify-phase Check ready
/checkpoint  Save progress
/help        Show all
```

---

## 🛑 AUTO-PAUSE

Auto-pauses on:
- ❌ Tests fail
- ❌ Build fails
- ❌ Any error
- ⚠️ Phase complete
- ⚠️ Compaction

---

## 📊 WORKFLOW

```
1. PLAN    → Shows plan
2. APPROVE → Countdown/manual
3. EXECUTE → Step-by-step
4. COMPLETE→ Verify + approve
```

---

## 💡 SCENARIOS

**Stop countdown:**
`[20...19...] → type: stop`

**Skip countdown:**
`[30...29...] → type: yes`

**Revise plan:**
`[Plan shown] → type: revise`

**Resume:**
`[Paused] → type: continue`

**Error:**
`[Failed] → fix → type: retry`

---

## ⚡ KEY POINTS

✅ **See everything** (⚡→✓ markers)
✅ **Control anytime** (type 'stop')
✅ **Safe on errors** (auto-pause)

**Type 'stop' anytime!**

---

**Full docs:** DECISION_TREE.md | CONTROL_REFERENCE.md | UNATTENDED_MODE_GUIDE.md
