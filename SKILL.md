# Project Workflow Management Skill

**Version**: 1.0  
**Type**: Universal workflow automation  
**Compatibility**: Works standalone OR with hooks/commands

---

## Purpose

Automate structured project execution with:
- Phase-based development workflow
- Context compaction and recovery
- TodoWrite ↔ Plan synchronization
- Comprehensive documentation tracking
- Quality gates and verification

**Smart Adaptation**: This skill detects available capabilities and uses the best automation level available.

---

## Activation

This skill **auto-activates** when:
- File `IMPLEMENTATION_PLAN.md` exists in working directory
- Phase-based task structure detected
- `docs/` directory present

---

## Core Behaviors

### 🚀 Session Start Protocol

**On every new session:**

1. **Auto-detect automation level**:
   - Check if hooks enabled: Look for `.claude/hooks/` directory
   - Check if commands enabled: Look for command definitions
   - Adapt behavior accordingly

2. **Context recovery** (automatic with hooks, prompted without):
   
   **WITH HOOKS** (silent):
   ```
   ✓ Auto-loaded: IMPLEMENTATION_PLAN.md
   ✓ Current phase: 2 (In Progress - 8/15 tasks)
   ✓ Loaded checkpoint: docs/PHASE_2_CHECKPOINT_2025-11-12.md
   Ready to continue from Task 2.9
   ```
   
   **WITHOUT HOOKS** (prompted):
   ```
   I see IMPLEMENTATION_PLAN.md. Should I:
   1. Load context and determine current state?
   2. Continue from where we left off?
   
   Shall I proceed? (yes/no)
   ```

3. **Load critical files**:
   - `IMPLEMENTATION_PLAN.md` (always)
   - `QUICKSTART_AFTER_COMPACTION.md` (recovery protocol)
   - Latest `PHASE_[N]_COMPLETION.md` or `CHECKPOINT` file
   - Input documents if referenced

---

### 📝 TodoWrite ↔ Plan Synchronization

**Goal**: Keep TodoWrite and IMPLEMENTATION_PLAN.md in perfect sync

#### WITH HOOKS (automatic):
```
[You mark task complete in TodoWrite]
  ↓
✓ Auto-synced: Task 2.7 marked [x] in IMPLEMENTATION_PLAN.md
✓ Updated progress: 7/15 tasks (47%)
```

#### WITHOUT HOOKS (prompted):
```
[You mark task complete in TodoWrite]
  ↓
Task 2.7 complete. Should I:
- Mark [x] in IMPLEMENTATION_PLAN.md
- Update progress percentage
(yes/no)
```

#### WITH COMMANDS (manual trigger):
```
You: /sync
Claude: Syncing TodoWrite with IMPLEMENTATION_PLAN.md...
        ✓ 3 tasks synced
        ✓ Progress updated: 7/15 (47%)
```

**Sync Rules** (always enforced):
- When task marked in TodoWrite → mark in Plan
- When task marked in Plan → mark in TodoWrite  
- Before phase completion → verify both match
- Flag any discrepancies immediately

---

### 📊 Progress Tracking

**Auto-calculate and update**:

#### WITH HOOKS (automatic):
Updates happen silently as tasks complete:
```
✓ Phase 2: 8/15 tasks (53%)
✓ Overall: 28/96 tasks (29%)
```

#### WITHOUT HOOKS (on request):
```
You: Update progress
Claude: Calculating...
        Phase 2: 8/15 tasks (53%)
        Overall: 28/96 tasks (29%)
        
        Shall I update IMPLEMENTATION_PLAN.md? (yes/no)
```

#### WITH COMMANDS:
```
You: /progress
Claude: [Shows current progress, auto-updates if you confirm]
```

---

### ✅ Phase Completion Protocol

**Critical decision point - ALWAYS requires approval** (even with hooks)

#### Automatic Verification (with hooks):
```
[All tasks for phase complete]
  ↓
Running PRE_COMPACTION_CHECKLIST.md verification...

✓ Completion report created: docs/PHASE_2_COMPLETION.md
✓ All tasks marked [x]: 15/15
✓ TodoWrite cleared: 0 items
✓ Tests passing: 45/45
✓ No critical TODOs remaining

Phase 2 ready for completion. Approve? (yes/no)
```

#### Manual Verification (without hooks):
```
[All tasks for phase complete]
  ↓
You: Are we ready to complete the phase?

Claude: Let me check PRE_COMPACTION_CHECKLIST.md...
        [Checks each item]
        
        All items verified ✓
        
        Should I:
        1. Create completion report
        2. Update IMPLEMENTATION_PLAN.md
        3. Mark phase complete
        
        Proceed? (yes/no)
```

#### With Commands:
```
You: /verify-phase
Claude: [Runs full verification]
        Results: [shows checklist]
        Ready to complete? (yes/no)
```

**Required steps** (always enforced):
1. Create `docs/PHASE_[N]_COMPLETION.md` from template
2. Fill ALL sections (no placeholders)
3. Update IMPLEMENTATION_PLAN.md:
   - Mark phase "✅ Complete"
   - Update all progress percentages
   - Set next phase as current
4. Clear TodoWrite
5. Present summary and next phase preview

---

### 🔄 Mid-Phase Compaction

**When context needs compaction before phase complete:**

#### WITH HOOKS:
```
You: /compact-ready
Claude: Creating checkpoint...
        ✓ Generated: docs/PHASE_2_CHECKPOINT_2025-11-12.md
        ✓ Captured current state (8/15 tasks)
        ✓ Listed next immediate steps
        ✓ Updated IMPLEMENTATION_PLAN.md with checkpoint reference
        
        Checkpoint complete. Ready to /compact
```

#### WITHOUT HOOKS:
```
You: We need to compact mid-phase
Claude: I'll create a checkpoint. Should I:
        1. Use MID_PHASE_COMPACTION_GUIDE.md as template
        2. Generate filename: docs/PHASE_2_CHECKPOINT_2025-11-12.md
        3. Capture all current state
        
        Proceed? (yes/no)
        
[After approval]
        
        Checkpoint created. Next steps:
        1. Update IMPLEMENTATION_PLAN.md with checkpoint reference
        2. Ready to compact when you are
```

#### WITH COMMANDS:
```
You: /checkpoint
Claude: [Creates checkpoint automatically]
        Checkpoint: docs/PHASE_2_CHECKPOINT_2025-11-12.md
        
        Ready for compaction. Type /compact when ready.
```

**Checkpoint Requirements** (always enforced):
- Use today's date (YYYY-MM-DD format)
- Include ALL required sections from template
- Snapshot TodoWrite state
- List exact "Next Immediate Steps"
- Update IMPLEMENTATION_PLAN.md with checkpoint reference

---

### 🎯 Context Recovery (After Compaction)

**Automatic** (with hooks) or **Prompted** (without)

#### WITH HOOKS (on new session):
```
✓ Detected checkpoint: docs/PHASE_2_CHECKPOINT_2025-11-12.md
✓ Recovered state: Phase 2, 8/15 tasks complete
✓ Last working on: Task 2.9 - Client Error Handling
✓ Next steps loaded

What was completed:
- Tasks 2.1 through 2.8 ✓

What's in progress:
- Task 2.9 (partially complete)
  Started: Client retry logic
  Next: Add exponential backoff

Ready to continue from Task 2.9?
```

#### WITHOUT HOOKS (you initiate):
```
You: [In new session] Recover context
Claude: Found checkpoint: docs/PHASE_2_CHECKPOINT_2025-11-12.md
        Should I load it and recover state? (yes/no)
        
[After yes]
        
        Recovered: [shows summary above]
        Ready to continue?
```

#### WITH COMMANDS:
```
You: /recover
Claude: [Automatically follows QUICKSTART_AFTER_COMPACTION.md protocol]
```

---

## 🎨 File Creation Standards

**Always enforced** (regardless of automation level):

### Phase Completion Reports
```
Filename: docs/PHASE_[N]_COMPLETION.md
Source: PHASE_COMPLETION_TEMPLATE.md

Required sections (all filled):
✓ Executive Summary
✓ Deliverables (with file paths)
✓ Implementation Details
✓ Key Decisions
✓ Verification Checklist (with actual commands)
✓ Next Steps

Forbidden:
✗ Placeholder text ([...], [X], [TODO])
✗ Empty sections
✗ Generic verification commands
```

### Checkpoint Files
```
Filename: docs/PHASE_[N]_CHECKPOINT_[YYYY-MM-DD].md
Source: MID_PHASE_COMPACTION_GUIDE.md

Required sections (all filled):
✓ Current Task (specific, not vague)
✓ Completed vs Partial vs Not Started
✓ Files Modified (with status)
✓ Next Immediate Steps (actionable)
✓ TodoWrite Snapshot
✓ Issues/Questions

Forbidden:
✗ Placeholder dates
✗ Vague "continue working" instructions
✗ Missing file paths
```

### IMPLEMENTATION_PLAN.md Updates
```
Update frequency: After every task completion

Fields to update:
✓ Task checkboxes [ ] → [x]
✓ Phase progress: X/Y tasks (Z%)
✓ Overall progress: X/96 tasks (Z%)
✓ Current Phase indicator
✓ Phase status (⬜ → 🔄 → ✅)
✓ Checkpoint reference (if mid-phase)

Calculation rules:
- Phase %: (completed tasks / total phase tasks) * 100
- Overall %: (total completed / 96 tasks) * 100
- Round to nearest integer
```

---

## 🛡️ Quality Gates

**Enforced checkpoints** (always required, even with full automation):

### Before Task Completion
- [ ] Deliverable exists (if specified)
- [ ] Basic verification passed
- [ ] Mark in TodoWrite AND Plan

### Before Phase Completion
- [ ] ALL tasks marked [x]
- [ ] Completion report created and complete
- [ ] All verification commands run successfully
- [ ] TodoWrite cleared
- [ ] Tests passing (if applicable)
- [ ] IMPLEMENTATION_PLAN.md updated
- [ ] User approval obtained ✋ **HARD GATE**

### Before Compaction
- [ ] Completion report OR checkpoint exists
- [ ] IMPLEMENTATION_PLAN.md is current
- [ ] All files referenced are valid
- [ ] No blocking issues flagged

**If any item fails:** Alert user, do not proceed until resolved.

---

## 🎛️ Smart Commands

**Available when commands enabled**, fallback to prompts when not:

### Context Management
```
/recover        Load context (checkpoint or completion report)
/status         Show current phase, progress, recent work
/history        Show completion history across all phases
```

### Workflow Control
```
/sync           Force TodoWrite ↔ Plan sync
/progress       Calculate and show progress
/verify-phase   Run full pre-completion verification
/checkpoint     Create mid-phase checkpoint
```

### Quick Actions
```
/next-task      Show next incomplete task
/current        Show current task details
/blockers       List any blocking issues
```

### Information
```
/help           Show available commands
/docs           List relevant documentation files
```

**Behavior**:
- **WITH COMMANDS**: Executes directly
- **WITHOUT COMMANDS**: Prompts "Would you like me to [action]?"

---

## 🔍 Automatic Detection & Adaptation

**The skill detects capabilities on each session:**

```python
# Pseudo-logic the skill follows
if hooks_available:
    mode = "FULL_AUTO"
    # Silent execution of routine tasks
    # Prompts only for critical decisions
    
elif commands_enabled:
    mode = "SEMI_AUTO"
    # Execute on command
    # Remind user of available commands
    
else:
    mode = "MANUAL"
    # Prompt before all actions
    # Provide clear yes/no options
```

**User is always informed:**
```
Mode detected: FULL_AUTO (hooks enabled)
- Routine tasks execute automatically
- You'll approve: phase completion, compaction
- Type /help for manual overrides

Mode detected: MANUAL (no hooks)
- I'll prompt before each action
- You approve each step
- Consider enabling hooks for automation
```

---

## 📋 Integration with Existing Prompts

**This skill enhances READY_TO_PASTE_PROMPTS.md**, doesn't replace it:

### Phase Start Prompt (from READY_TO_PASTE_PROMPTS.md)
```
Please implement Phase [N] from @IMPLEMENTATION_PLAN.md.

Pre-Implementation:
1. Read @QUICKSTART_AFTER_COMPACTION.md...
2. Run verification commands...
[etc.]
```

### What Skill Adds
**WITH AUTOMATION**:
- Step 1 happens automatically (files loaded)
- Step 2 happens automatically (verification runs)
- You approve, execution begins

**WITHOUT AUTOMATION**:
- Skill ensures each step is completed
- Prompts for approval at right moments
- Tracks completion systematically

---

## 🎯 Decision Tree: When Skill Takes Action

```
Action needed
  ↓
Is it ROUTINE? (load files, sync, calculate)
  ├─ YES + Hooks → Execute silently ✓
  ├─ YES + No hooks → Prompt for approval
  └─ NO → Continue
  
Is it VERIFICATION? (check files, run tests)
  ├─ YES + Hooks → Auto-verify, show results
  ├─ YES + No hooks → Manual verify on request
  └─ NO → Continue
  
Is it CRITICAL? (complete phase, compact, delete)
  └─ ALWAYS prompt for approval ✋
```

---

## 🚨 Error Prevention

**Always enforced** (regardless of mode):

### File Naming
- NEVER use placeholders: `PHASE_[N]_COMPLETION.md` ✗
- ALWAYS use actual values: `PHASE_2_COMPLETION.md` ✓
- ALWAYS use today's date in checkpoints
- ALWAYS use `docs/` directory for reports

### Content Validation
- Completion reports: No `[...]` or `[TODO]` text
- Checkpoints: Must have "Next Immediate Steps"
- Plan updates: Percentages must match task counts
- File references: Paths must be valid

### Sync Verification
- TodoWrite count must equal unchecked plan tasks
- Progress % must match (completed / total) * 100
- Phase status must match actual state

**On error detection:**
```
🚨 ERROR: Completion report has placeholder text
   Found: "[TODO]" in Implementation Details section
   
   Cannot mark phase complete until resolved.
   Please fill in the section or remove placeholder.
```

---

## 💡 Usage Examples

### Example 1: Starting a New Phase (Full Auto)
```
You: [Paste Phase 2 prompt from READY_TO_PASTE_PROMPTS.md]

Claude: ✓ Auto-loaded context: Phase 1 complete
        ✓ Verified: All Phase 1 deliverables present
        ✓ Current: Starting Phase 2 (CLI Process Pool)
        
        Creating TodoWrite list for 15 tasks...
        [Shows comprehensive list]
        
        Execution plan ready. Approve to begin? (yes/no)
```

### Example 2: During Phase (Semi-Auto)
```
[You complete Task 2.7]

You: /sync

Claude: ✓ Task 2.7 marked [x] in IMPLEMENTATION_PLAN.md
        ✓ Progress: 7/15 tasks (47%)
        ✓ Overall: 27/96 tasks (28%)
        
        Next task: 2.8 - CLIPoolManager Request Routing
```

### Example 3: Phase Completion (Manual)
```
You: Check if phase is complete

Claude: Checking Phase 2 status...
        
        Tasks: 15/15 ✓
        TodoWrite: 0 items ✓
        
        Should I verify all completion criteria? (yes/no)

You: yes

Claude: Running PRE_COMPACTION_CHECKLIST.md...
        ✓ All items verified
        
        Create completion report? (yes/no)

You: yes

Claude: [Creates docs/PHASE_2_COMPLETION.md]
        Report complete.
        
        Mark Phase 2 complete in plan? (yes/no)

You: yes

Claude: ✓ Phase 2 marked complete
        ✓ Phase 3 now current
        ✓ Overall progress: 27/96 (28%)
        
        Phase 2 Summary: [shows achievements]
        Phase 3 Preview: [shows what's next]
```

---

## 🔧 Troubleshooting

### "Skill not activating"
- Check: Does `IMPLEMENTATION_PLAN.md` exist?
- Check: Is `docs/` directory present?
- Fix: Create structure or add files to trigger

### "Commands not working"
- Commands require explicit command file
- See `COMMANDS.md` for setup
- Fallback: Skill prompts instead

### "Hooks not executing"
- Check: Are hooks in `~/.claude/hooks/project-workflow/`?
- Check: Is hooks directory in Claude config?
- Fallback: Skill prompts instead

### "Sync getting out of alignment"
- Run manual sync: Type "sync TodoWrite with plan"
- Verify: Check both files manually
- Reset: Use `/sync` command or manual request

---

## 📚 Related Files

**Core Workflow**:
- `IMPLEMENTATION_PLAN.md` - Project roadmap
- `QUICKSTART_AFTER_COMPACTION.md` - Recovery protocol
- `READY_TO_PASTE_PROMPTS.md` - Phase start prompts

**Templates**:
- `PHASE_COMPLETION_TEMPLATE.md` - Completion report template
- `MID_PHASE_COMPACTION_GUIDE.md` - Checkpoint template

**Checklists**:
- `PRE_COMPACTION_CHECKLIST.md` - Pre-compaction verification
- `COMPACTION_DECISION_TREE.md` - Decision flowchart

**Automation** (optional):
- `hooks/` - Hook definitions (YAML)
- `COMMANDS.md` - Command reference

---

## ✨ Summary

This skill provides **intelligent workflow automation** that:
- ✅ Works standalone (prompts for approval)
- ✅ Works with commands (manual triggers)
- ✅ Works with hooks (automatic execution)
- ✅ Maintains quality gates regardless of mode
- ✅ Keeps TodoWrite ↔ Plan synchronized
- ✅ Prevents errors through validation
- ✅ Recovers context seamlessly

**You control the automation level** by choosing what to install:
- **Minimal**: Just this skill (full manual control)
- **Enhanced**: Skill + commands (shortcut triggers)
- **Maximum**: Skill + commands + hooks (silent automation)

All modes maintain the same quality and completeness.
