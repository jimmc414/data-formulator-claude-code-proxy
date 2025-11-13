# Workflow Automation - Complete Decision Tree

**Visual flowchart showing all decision points, controls, and automation paths**

---

## 🎯 Quick Navigation

- [Entry Point & Mode Detection](#entry-point--mode-detection)
- [Planning Stage](#planning-stage)
- [Approval Stage](#approval-stage)
- [Execution Stage](#execution-stage)
- [Error Handling](#error-handling)
- [Phase Completion](#phase-completion)
- [User Control Points](#user-control-points)

---

## 🚀 Entry Point & Mode Detection

```
┌─────────────────────────────────────┐
│  User Starts Claude Code            │
│  in project directory               │
└──────────────┬──────────────────────┘
               │
               ▼
        ┌──────────────┐
        │ Which flag?  │
        └──────┬───────┘
               │
       ┌───────┴────────┐
       │                │
       ▼                ▼
  ┌─────────┐    ┌────────────────────┐
  │  claude │    │ claude --dangerously│
  │         │    │  -skip-permissions │
  └────┬────┘    └─────────┬──────────┘
       │                   │
       ▼                   ▼
  ┌──────────┐      ┌────────────────┐
  │ ATTENDED │      │  UNATTENDED    │
  │   MODE   │      │     MODE       │
  └────┬─────┘      └───────┬────────┘
       │                    │
       ▼                    ▼
┌────────────┐      ┌──────────────────┐
│Hook loads  │      │Hook loads        │
│context     │      │context           │
│Shows status│      │Shows status      │
│WAITS       │      │WAITS             │
└────┬───────┘      └────────┬─────────┘
     │                       │
     └───────────┬───────────┘
                 │
                 ▼
        ┌────────────────┐
        │ USER GIVES     │
        │ INSTRUCTION    │
        │                │
        │ "start Phase 0"│
        │ or similar     │
        └────────┬───────┘
                 │
                 ▼
         [Planning Stage]
```

**Detection Message:**
- **Attended**: "Ready to continue? (yes/no)" then WAITS
- **Unattended**: "🤖 UNATTENDED MODE DETECTED" then WAITS

**Important**: Hook loads and shows status, but YOU must start the work!

**Start commands:**
- `start Phase 0`
- `begin Phase 0 - Input Synthesis & Planning`
- `Please implement Phase 0 from IMPLEMENTATION_PLAN.md`

---

## 📋 Planning Stage

```
┌───────────────────────────────┐
│  Work Request                 │
│  (Phase start, task, etc.)    │
└─────────────┬─────────────────┘
              │
              ▼
      ┌───────────────┐
      │ Need a plan?  │
      └───────┬───────┘
              │
      ┌───────┴─────────┐
      │                 │
      ▼                 ▼
    YES               NO
      │                 │
      │                 │
      ▼                 ▼
┌──────────────┐  ┌────────────┐
│CREATE PLAN   │  │ Execute    │
│              │  │ directly   │
│• Analyze     │  └──────┬─────┘
│• Design      │         │
│• Estimate    │         │
│• Structure   │         │
└──────┬───────┘         │
       │                 │
       ▼                 │
┌────────────────────┐   │
│ Show Plan          │   │
│                    │   │
│📋 EXECUTION PLAN   │   │
│Step 1: ...         │   │
│Step 2: ...         │   │
│...                 │   │
│                    │   │
│Summary: X steps    │   │
│Time: Y minutes     │   │
└──────────┬─────────┘   │
           │             │
           └──────┬──────┘
                  │
                  ▼
           [Approval Stage]
```

**Plan Triggers:**
- ✅ Phase start
- ✅ Complex task (>3 steps)
- ✅ Multiple files
- ✅ Dependencies involved

**Skip Planning:**
- Single file edit
- Simple bug fix
- Status check
- Run existing tests

---

## ✅ Approval Stage

```
┌────────────────────────────┐
│   Plan/Action Ready        │
└─────────────┬──────────────┘
              │
              ▼
       ┌──────────────┐
       │ Which mode?  │
       └──────┬───────┘
              │
      ┌───────┴─────────┐
      │                 │
      ▼                 ▼
 ATTENDED          UNATTENDED
      │                 │
      ▼                 ▼
┌────────────┐    ┌──────────────────┐
│Show plan   │    │Show plan +       │
│            │    │  countdown       │
│Prompt:     │    │                  │
│"Approve?"  │    │🤖 Auto-approving │
│            │    │in X seconds...   │
│            │    │[X...X-1...X-2...]│
└──────┬─────┘    └────────┬─────────┘
       │                   │
       ▼                   ▼
  ┌─────────┐       ┌─────────────┐
  │Wait for │       │Start        │
  │ user    │       │countdown    │
  │response │       │timer        │
  └────┬────┘       └──────┬──────┘
       │                   │
       │    ┌──────────────┼──────────────┐
       │    │              │              │
       │    │          User input?        │
       │    │              │              │
       │    ▼              ▼              ▼
       │  'stop'         'yes'        'revise'
       │    │              │              │
       │    ▼              ▼              ▼
       │ [Pause]      [Execute]      [Revise Plan]
       │                  │              │
       │                  │              └──┐
       │    Countdown     │                 │
       │    reaches 0     │                 │
       │         │        │                 │
       └─────────┴────────┴─────────────────┤
                          │                 │
                          ▼                 ▼
                    [Execute]          [Show revised
                                        plan, restart
                                        approval]
```

**Countdown Durations:**
- Small plan (<5 steps): 10 seconds
- Medium plan (5-10): 20 seconds
- Large plan (>10): 30 seconds
- Phase completion: 30 seconds

**User Options During Countdown:**
- `stop` → Pause automation
- `yes` → Skip countdown, proceed now
- `revise` → Modify plan
- (nothing) → Auto-approve at 0

---

## ⚡ Execution Stage

```
┌────────────────────────────┐
│   Plan Approved            │
└─────────────┬──────────────┘
              │
              ▼
┌─────────────────────────────┐
│  BEGIN EXECUTION            │
│                             │
│  ⚡ EXECUTING PLAN          │
│  Step 1/X: [Description]   │
└─────────────┬───────────────┘
              │
              ▼
        ┌──────────┐
        │ For each │
        │   step   │
        └────┬─────┘
             │
   ┌─────────┴─────────┐
   │                   │
   ▼                   ▼
Execute            User typed
step             'stop'?
   │                   │
   │                   ▼
   │               ┌────────┐
   │               │ PAUSE  │
   │               └───┬────┘
   │                   │
   │                   ▼
   │           Wait for 'continue'
   │                   │
   ▼                   │
Success?               │
   │                   │
┌──┴──┐               │
│     │               │
YES   NO              │
│     │               │
│     ▼               │
│  [Error            │
│   Handling]        │
│                    │
▼                    │
Mark step ✓          │
Show progress        │
│                    │
▼                    │
More steps?          │
│                    │
YES ─────┘           │
│                    │
NO                   │
│                    │
▼                    │
[Phase              │
Completion]         │
                    │
                    └────→ [Resume
                           when ready]
```

**Progress Display:**
```
→ Task 3/15: Implement feature X
  → Step 3.1: Create file...
  ✓ Created src/feature.py
  → Step 3.2: Add tests...
  ✓ Created tests/test_feature.py
  ✓ Task 3 complete (12 min actual vs 15 min est)
```

**Interrupt Points:**
- Before each step (if user typed 'stop')
- On any error
- On test failures
- User-initiated (type 'stop' anytime)

---

## ❌ Error Handling

```
┌────────────────────────────┐
│   Error Detected           │
│   (test fail, build fail,  │
│    command error, etc.)    │
└─────────────┬──────────────┘
              │
              ▼
     ┌────────────────┐
     │  Error Type?   │
     └────┬───────────┘
          │
  ┌───────┼───────┐
  │       │       │
  ▼       ▼       ▼
Tests  Build   Other
fail   fail    error
  │       │       │
  └───────┴───┬───┘
              │
              ▼
┌──────────────────────────────┐
│  🛑 AUTO-PAUSE               │
│                              │
│  Unattended mode suspended   │
│  Human intervention required │
│                              │
│  Error: [details]            │
│                              │
│  Options:                    │
│  1. Fix the issue            │
│  2. 'retry' to try again     │
│  3. 'skip' to bypass         │
│  4. 'abort' to cancel        │
└──────────────┬───────────────┘
               │
               ▼
         User fixes issue
               │
               ▼
        User types command
               │
     ┌─────────┼────────┐
     │         │        │
     ▼         ▼        ▼
  'retry'  'skip'   'abort'
     │         │        │
     │         │        └────→ [Cancel
     │         │               entire
     │         │               operation]
     │         │
     │         └────→ [Skip failed
     │                step, continue]
     │
     ▼
  Retry failed step
     │
     ▼
   Success?
     │
  ┌──┴──┐
  │     │
  YES   NO
  │     │
  │     └────→ [Pause again,
  │            show error]
  │
  ▼
[Continue
 execution]
```

**Error Pause Behavior:**
- ⏸️ Automation pauses indefinitely
- 📊 Shows error details
- 💡 Suggests fixes
- ⏳ Waits for user action
- ✅ Resumes after fix + 'retry'

**Errors That Auto-Pause:**
- Test failures
- Build failures
- Command errors
- File not found
- Permission denied
- Any exception

---

## ✅ Phase Completion

```
┌────────────────────────────┐
│  All Phase Tasks Complete  │
└─────────────┬──────────────┘
              │
              ▼
┌─────────────────────────────┐
│  Run Phase Verification     │
│                             │
│  ✓ All tasks marked [x]     │
│  ✓ Deliverables created     │
│  ✓ Tests passing            │
│  ✓ No TODOs remaining       │
└─────────────┬───────────────┘
              │
              ▼
       ┌─────────────┐
       │ All checks  │
       │   pass?     │
       └──────┬──────┘
              │
        ┌─────┴─────┐
        │           │
        YES         NO
        │           │
        │           ▼
        │    ┌──────────────┐
        │    │ Show failed  │
        │    │  checks      │
        │    │              │
        │    │ Pause until  │
        │    │ fixed        │
        │    └──────────────┘
        │
        ▼
┌────────────────────────────────┐
│  ⚠️  CRITICAL: Phase Completion│
│                                │
│  Actions to be taken:          │
│  1. Create completion report   │
│  2. Mark phase complete        │
│  3. Update progress            │
│  4. Advance to next phase      │
│                                │
│  [Mode-specific approval]      │
└───────────────┬────────────────┘
                │
        ┌───────┴────────┐
        │                │
        ▼                ▼
   ATTENDED         UNATTENDED
        │                │
        ▼                ▼
  ┌──────────┐    ┌──────────────┐
  │ Prompt:  │    │🤖 Auto-      │
  │ "Approve │    │  approving in│
  │  phase   │    │  30 seconds..│
  │complete?"│    │ [30...29...] │
  └────┬─────┘    └──────┬───────┘
       │                 │
       │        User can:│
       │        • stop   │
       │        • yes    │
       │        • (wait) │
       │                 │
       └────────┬────────┘
                │
                ▼
          User approves
          (or timeout)
                │
                ▼
┌────────────────────────────────┐
│  Execute Phase Completion      │
│                                │
│  → Creating completion report..│
│  ✓ docs/PHASE_X_COMPLETION.md │
│  → Marking phase complete...   │
│  ✓ IMPLEMENTATION_PLAN updated │
│  → Updating progress...        │
│  ✓ Progress: Y/96 (Z%)         │
│                                │
│  ✅ PHASE X COMPLETE           │
└────────────────┬───────────────┘
                 │
                 ▼
           Ready for
           compaction
           or next phase
```

**Phase Completion Triggers:**
- All tasks in phase marked [x]
- No pending items in TodoWrite
- All verification checks pass

**Auto-Pause Points:**
- Before creating completion report
- Before marking phase complete
- 30-second countdown (unattended)
- Manual approval (attended)

---

## 🎛️ User Control Points

### Throughout Workflow

```
┌─────────────────────────────────────────────┐
│  USER CONTROL AVAILABLE AT ALL TIMES       │
├─────────────────────────────────────────────┤
│                                             │
│  TYPE ANYTIME:                              │
│                                             │
│  'stop'    → Pause automation              │
│  'pause'   → Pause gracefully              │
│  'wait'    → Hold indefinitely             │
│                                             │
│  '/status' → Check current state           │
│  '/help'   → Show available commands       │
│                                             │
│  During Countdown:                          │
│  'yes'     → Skip countdown, go now        │
│  'revise'  → Modify plan                   │
│                                             │
│  After Pause:                               │
│  'continue'→ Resume automation             │
│  'abort'   → Cancel operation              │
│                                             │
└─────────────────────────────────────────────┘
```

### Control Points Map

```
Entry
  │
  ├──> Mode Selection
  │    └─> Control: Choose flag
  │
  ├──> Planning
  │    └─> Control: Review plan shown
  │
  ├──> Approval
  │    ├─> Control: stop/yes/revise
  │    └─> Countdown visible
  │
  ├──> Execution
  │    ├─> Control: stop anytime
  │    ├─> Progress visible
  │    └─> Each step shown
  │
  ├──> Errors
  │    ├─> Auto-pause
  │    └─> Control: retry/skip/abort
  │
  └──> Completion
       ├─> Control: Approve/stop
       └─> Countdown (if unattended)
```

---

## 🔄 Complete Flow Summary

```
START
  │
  ▼
┌─────────────┐
│ Mode        │
│ Detection   │  → Attended or Unattended
└──────┬──────┘
       │
       ▼
┌─────────────┐
│ Planning    │  → Create execution plan
└──────┬──────┘     (all significant work)
       │
       ▼
┌─────────────┐
│ Approval    │  → Manual or countdown
└──────┬──────┘     User can: stop/yes/revise
       │
       ▼
┌─────────────┐
│ Execution   │  → Step-by-step with progress
└──────┬──────┘     User can: stop anytime
       │
       ├─> Error? ──> Pause indefinitely
       │              User must: fix + retry
       │
       ▼
┌─────────────┐
│ Verify      │  → Check all completion criteria
└──────┬──────┘
       │
       ▼
┌─────────────┐
│ Complete    │  → Finalize with approval
└──────┬──────┘     (countdown if unattended)
       │
       ▼
     DONE
```

---

## 📊 Quick Reference Table

| Stage | Attended Mode | Unattended Mode | User Control |
|-------|---------------|-----------------|--------------|
| **Entry** | Normal start | `--dangerously-skip-permissions` | Choose flag |
| **Planning** | Shows plan, waits | Shows plan, countdown | Review, stop |
| **Approval** | Manual yes/no | 10-30s countdown | stop/yes/revise |
| **Execution** | Prompts per step | Auto-executes | stop anytime |
| **Progress** | On request | Automatic | /status anytime |
| **Errors** | Prompts | Auto-pause | retry/skip/abort |
| **Completion** | Manual approval | 30s countdown | stop/approve |

---

## 💡 Decision Points Summary

**You decide:**
1. ✅ Which mode (attended vs unattended)
2. ✅ Approve or revise plans
3. ✅ Stop automation anytime
4. ✅ How to handle errors (retry/skip)
5. ✅ When to complete phases
6. ✅ When to compact context

**Automation decides:**
- Plan structure and steps
- Execution order
- File operations
- Progress tracking
- Error detection

**Both see:**
- Complete visibility output
- All actions with ⚡→✓ markers
- Progress updates
- Error details
- Verification results

---

**The key insight**: Even in full unattended mode, you have complete control at every decision point. Automation handles execution, but you can interrupt, revise, or override at any time.

---

See also:
- **CONTROL_REFERENCE.md** - One-page control guide
- **UNATTENDED_MODE_GUIDE.md** - Detailed unattended guide
- **INTERRUPT_GUIDE.md** - Interrupt scenarios
- **QUICK_REFERENCE_CARD.md** - Pocket reference
