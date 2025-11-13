# Project Workflow Commands Reference

**Version**: 1.0  
**Purpose**: Quick-trigger commands for workflow automation

---

## Overview

These commands provide shortcuts for common workflow operations. They work with or without hooks:
- **With hooks**: Commands trigger automatic execution
- **Without hooks**: Commands prompt Claude to perform the action

---

## Command Categories

### 🔄 Context Management

#### `/recover`
**Purpose**: Load context and recover state  
**When to use**: After context compaction, or starting a new session  
**What it does**:
- Reads QUICKSTART_AFTER_COMPACTION.md
- Determines if recovering from checkpoint or completion
- Loads appropriate context file
- Summarizes current state

**Example**:
```
You: /recover

Claude: Reading QUICKSTART_AFTER_COMPACTION.md...
        Found checkpoint: docs/PHASE_2_CHECKPOINT_2025-11-12.md
        
        Recovered state:
        - Phase 2: CLI Process Pool Implementation
        - Progress: 8/15 tasks (53%)
        - Last working on: Task 2.9 - Request Routing
        - Next steps: Complete routing logic, add load balancing
        
        Ready to continue from Task 2.9?
```

---

#### `/status`
**Purpose**: Show current project status  
**When to use**: Quick progress check  
**What it does**:
- Shows current phase and status
- Shows progress (phase and overall)
- Shows recent completions
- Shows next task

**Example**:
```
You: /status

Claude: Project Status:
        
        Current Phase: 2 - CLI Process Pool Implementation
        Phase Status: 🔄 In Progress
        Phase Progress: 8/15 tasks (53%)
        Overall Progress: 28/96 tasks (29%)
        
        Recently Completed:
        - Task 2.7: CLIPoolManager Basic Structure
        - Task 2.8: Pool Lifecycle Management
        
        Next Task: 2.9 - Request Routing
```

---

#### `/history`
**Purpose**: Show completion history  
**When to use**: Review what's been accomplished  
**What it does**:
- Lists all completed phases
- Shows completion dates
- Shows key achievements
- Links to completion reports

**Example**:
```
You: /history

Claude: Completion History:
        
        ✅ Phase 0: Input Synthesis & Planning
           Completed: 2025-11-08
           Duration: 2 days
           Report: docs/PHASE_0_COMPLETION.md
           
        ✅ Phase 1: Environment & Infrastructure
           Completed: 2025-11-11
           Duration: 4 days
           Report: docs/PHASE_1_COMPLETION.md
           
        🔄 Phase 2: CLI Process Pool (In Progress)
           Started: 2025-11-12
           Progress: 8/15 tasks
```

---

### ✅ Task Management

#### `/sync`
**Purpose**: Synchronize TodoWrite with IMPLEMENTATION_PLAN.md  
**When to use**: After completing tasks, or if sync seems off  
**What it does**:
- Compares TodoWrite status with plan checkboxes
- Updates mismatches in both directions
- Recalculates progress percentages
- Shows sync results

**Example**:
```
You: /sync

Claude: Syncing TodoWrite with IMPLEMENTATION_PLAN.md...
        
        ✓ Found 3 completed tasks in TodoWrite
        ✓ Marked [x] in plan: Tasks 2.6, 2.7, 2.8
        ✓ Updated progress: 8/15 tasks (53%)
        ✓ Overall progress: 28/96 tasks (29%)
        
        Sync complete. Both sources now match.
```

---

#### `/progress`
**Purpose**: Calculate and update progress  
**When to use**: After completing multiple tasks  
**What it does**:
- Counts completed vs total tasks
- Calculates percentages
- Updates IMPLEMENTATION_PLAN.md
- Shows breakdown by phase

**Example**:
```
You: /progress

Claude: Calculating project progress...
        
        Phase 2:
        - Completed: 8 tasks
        - Total: 15 tasks
        - Progress: 53%
        
        Overall:
        - Completed: 28 tasks
        - Total: 96 tasks
        - Progress: 29%
        
        Update IMPLEMENTATION_PLAN.md with these values? (yes/no)
```

---

#### `/next-task`
**Purpose**: Show next incomplete task  
**When to use**: Ready to start next task  
**What it does**:
- Finds first unchecked task in current phase
- Shows task details and requirements
- Shows dependencies if any
- Suggests approach

**Example**:
```
You: /next-task

Claude: Next Task: 2.9 - Request Routing
        
        Description:
        Implement request routing logic with round-robin load balancing.
        Queue requests when all workers busy.
        
        Requirements:
        - REQ-THRU-003: Queue requests when pool full
        - REQ-THRU-004: Max queue depth of 20
        - REQ-THRU-005: Return HTTP 503 when queue full
        
        Deliverables:
        - execute_request() method implemented
        - Load balancing logic working
        - Queue management functional
        
        Ready to start this task?
```

---

#### `/current`
**Purpose**: Show current task details  
**When to use**: Need reminder of what you're working on  
**What it does**:
- Shows current task (in progress or most recent)
- Shows what's been done
- Shows what's left
- Shows related requirements

**Example**:
```
You: /current

Claude: Current Task: 2.9 - Request Routing
        
        Status: In Progress (50%)
        
        Completed:
        ✓ Basic method structure
        ✓ Round-robin worker selection
        
        Remaining:
        ⬜ Queue management
        ⬜ HTTP 503 handling
        ⬜ Unit tests
        
        Requirements: REQ-THRU-003, REQ-THRU-004, REQ-THRU-005
```

---

#### `/blockers`
**Purpose**: List blocking issues  
**When to use**: Stuck or need to track impediments  
**What it does**:
- Scans for TODO comments with BLOCKER, CRITICAL
- Checks open questions from checkpoints
- Shows dependencies not met
- Suggests resolutions

**Example**:
```
You: /blockers

Claude: Blocking Issues:
        
        🚨 BLOCKER (1):
        - src/cli_pool/manager.py:145
          TODO: BLOCKER - Need to implement queue overflow handling
          Impact: Cannot complete Task 2.9 without this
        
        ⚠️ Dependencies (0):
        None - all dependencies met
        
        ❓ Open Questions (2):
        - Should queue be FIFO or priority-based?
        - What timeout for queued requests?
        
        Recommended: Resolve blocker in manager.py first
```

---

### 🔍 Verification & Quality

#### `/verify-phase`
**Purpose**: Run full phase completion verification  
**When to use**: Before marking phase complete  
**What it does**:
- Checks all items in PRE_COMPACTION_CHECKLIST.md
- Runs tests
- Verifies files exist
- Checks for TODOs
- Shows pass/fail for each item

**Example**:
```
You: /verify-phase

Claude: Running Pre-Compaction Verification...
        
        ✓ Phase 2 tasks: 15/15 complete
        ✓ Completion report: docs/PHASE_2_COMPLETION.md exists
        ✓ IMPLEMENTATION_PLAN.md updated
        ✓ TodoWrite cleared: 0 items
        ✓ Tests passing: 45/45 tests
        ✓ No critical TODOs found
        
        ✅ All verification checks passed
        
        Phase 2 is ready for completion.
        Mark phase complete? (yes/no)
```

---

#### `/checkpoint`
**Purpose**: Create mid-phase checkpoint  
**When to use**: Need to compact before phase complete  
**What it does**:
- Uses MID_PHASE_COMPACTION_GUIDE.md as template
- Auto-generates filename with today's date
- Captures current state completely
- Updates IMPLEMENTATION_PLAN.md
- Prepares for compaction

**Example**:
```
You: /checkpoint

Claude: Creating mid-phase checkpoint...
        
        ✓ Current phase: 2
        ✓ Progress captured: 8/15 tasks (53%)
        ✓ Current task: 2.9 (in progress)
        ✓ TodoWrite snapshot: 7 items
        ✓ Modified files: 3 files
        
        Created: docs/PHASE_2_CHECKPOINT_2025-11-12.md
        
        Updated IMPLEMENTATION_PLAN.md with checkpoint reference.
        
        Ready to compact. Type /compact when ready.
```

---

### 📁 Documentation

#### `/docs`
**Purpose**: List relevant documentation  
**When to use**: Need to reference workflow files  
**What it does**:
- Lists core workflow documents
- Lists input documents
- Lists completion reports
- Shows file purposes

**Example**:
```
You: /docs

Claude: Available Documentation:
        
        Core Workflow:
        - IMPLEMENTATION_PLAN.md - Project roadmap
        - QUICKSTART_AFTER_COMPACTION.md - Recovery guide
        - READY_TO_PASTE_PROMPTS.md - Phase start prompts
        - PRE_COMPACTION_CHECKLIST.md - Verification checklist
        
        Templates:
        - PHASE_COMPLETION_TEMPLATE.md - Completion report template
        - MID_PHASE_COMPACTION_GUIDE.md - Checkpoint template
        
        Input Documents:
        - requirements.md - 251 requirements
        - architecture.md - Technical design
        - implementation.md - Implementation guide
        
        Completion Reports:
        - docs/PHASE_0_COMPLETION.md
        - docs/PHASE_1_COMPLETION.md
```

---

#### `/help`
**Purpose**: Show available commands  
**When to use**: Forgot command syntax  
**What it does**:
- Lists all commands by category
- Shows brief description of each
- Shows usage examples

**Example**:
```
You: /help

Claude: Available Commands:
        
        Context Management:
        /recover    - Load context after compaction
        /status     - Show current progress
        /history    - Show completion history
        
        Task Management:
        /sync       - Sync TodoWrite with plan
        /progress   - Calculate and update progress
        /next-task  - Show next task
        /current    - Show current task
        /blockers   - List blocking issues
        
        Verification:
        /verify-phase  - Run phase verification
        /checkpoint    - Create mid-phase checkpoint
        
        Documentation:
        /docs       - List documentation files
        /help       - Show this help
        
        Type command name for usage examples.
```

---

## Command Behavior with Hooks

### With Hooks Enabled

**Automatic execution**:
```
You: /sync
Claude: [Executes immediately]
        ✓ Synced 3 tasks
        ✓ Progress updated
```

**Result shown immediately**, no approval needed for safe operations.

### Without Hooks

**Prompted execution**:
```
You: /sync
Claude: Shall I sync TodoWrite with IMPLEMENTATION_PLAN.md?
        This will update task checkboxes and recalculate progress.
        
        Proceed? (yes/no)

You: yes
Claude: [Executes]
        ✓ Synced 3 tasks
        ✓ Progress updated
```

**Approval required** before execution.

---

## Custom Command Aliases

You can create shorthand aliases:

```bash
# In your shell rc file (.bashrc, .zshrc):
alias recover='echo "/recover"'
alias status='echo "/status"'
alias sync='echo "/sync"'
```

Then in Claude:
```
You: sync
Claude: [Recognizes as /sync command]
```

---

## Command Chaining

Some commands work well in sequence:

**Example: Complete task and check progress**
```
You: /sync then /progress
Claude: [Syncs first]
        ✓ Synced
        [Then calculates progress]
        ✓ Progress: 29%
```

**Example: Verify then checkpoint**
```
You: /verify-phase then /checkpoint if ready
Claude: [Verifies first]
        ✓ All checks passed
        [Then creates checkpoint]
        ✓ Checkpoint created
```

---

## Troubleshooting Commands

### Command not recognized

**Check syntax**:
- Use forward slash: `/recover` ✓ not `recover` ✗
- Case sensitive: `/sync` ✓ not `/Sync` ✗
- No spaces: `/next-task` ✓ not `/next task` ✗

### Command seems to do nothing

**Check conditions**:
- Some commands require IMPLEMENTATION_PLAN.md present
- Some require TodoWrite enabled
- Some require specific phase state

**Check mode**:
- Manual mode: Commands prompt for approval
- Auto mode: Commands execute immediately

### Command gives unexpected results

**Verify context**:
```
You: /status
```
Check that you're in the right project directory with all workflow files.

---

## Best Practices

### Use Commands Frequently
- `/status` at start of each session
- `/sync` after completing tasks
- `/verify-phase` before phase completion
- `/checkpoint` when context runs low

### Combine with Workflow
Commands enhance but don't replace the structured workflow:
1. Use READY_TO_PASTE_PROMPTS.md to start phases
2. Use commands for routine operations
3. Follow phase completion protocol

### Create Your Own Workflow
Find patterns that work for you:
```
My workflow:
- Start session: /recover
- Check progress: /status
- Complete tasks: [work]
- Sync: /sync
- Verify: /verify-phase
- Complete phase: [follow protocol]
```

---

## Version History

**v1.0** (2025-11-12)
- Initial command set
- 15 core commands across 4 categories
- Hook integration support
- Graceful fallback without hooks
