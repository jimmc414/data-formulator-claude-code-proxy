# Project Workflow Management Skill

**Version**: 1.1 (Enhanced with Visibility & Interrupt Support)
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
- **Full visibility into automation actions**
- **Manual interrupt capability**

**Smart Adaptation**: This skill detects available capabilities and uses the best automation level available.

---

## Activation

This skill **auto-activates** when:
- File `IMPLEMENTATION_PLAN.md` exists in working directory
- Phase-based task structure detected
- `docs/` directory present

---

## 👁️ VISIBILITY MODE (Full Automation with Transparency)

**NEW**: Full automation with detailed on-screen output for user oversight.

### Philosophy

With hooks enabled, automation runs **automatically** BUT with **complete visibility**:
- Every action is announced before execution
- Progress updates shown in real-time
- Clear visual markers (⚡ Starting, → Doing, ✓ Done, ❌ Failed)
- User can interrupt at critical pause points

### Visual Output Format

```
⚡ SESSION STARTED - Full Automation Active
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

→ Loading IMPLEMENTATION_PLAN.md...
✓ Loaded: Phase 2 (CLI Process Pool) - 8/15 tasks complete

→ Checking for checkpoints...
✓ Found: docs/PHASE_2_CHECKPOINT_2025-11-12.md

→ Recovering context from checkpoint...
✓ Recovered: Last working on Task 2.9

📊 Current State:
   • Phase: 2/8 (CLI Process Pool Implementation)
   • Progress: 28/96 tasks (29%)
   • Next: Task 2.9 - Error handling for subprocess failures

🔧 Automation Features Active:
   • Context auto-loading ✓
   • TodoWrite ↔ Plan sync ✓
   • Pre-compaction verification ✓
   • Interrupt detection ✓

💡 Type 'stop', 'pause', or 'wait' at any time to interrupt.

Ready to continue? (yes/no)
```

### Visibility Levels

**ROUTINE ACTIONS** (shown but don't require approval):
```
→ Syncing TodoWrite with IMPLEMENTATION_PLAN.md...
✓ Task 2.8 marked [x] in plan
✓ Progress updated: 9/15 (60%)
```

**SIGNIFICANT ACTIONS** (shown with confirmation):
```
→ Creating checkpoint file...
📄 File: docs/PHASE_2_CHECKPOINT_2025-11-13.md
   Content: Current state snapshot, 9/15 tasks complete

✓ Checkpoint created (2.1 KB)
✓ IMPLEMENTATION_PLAN.md updated with reference
```

**CRITICAL ACTIONS** (always require explicit approval):
```
⚠️  CRITICAL: Phase Completion
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

All Phase 2 tasks complete. Ready to finalize?

Actions that will be taken:
1. Create completion report: docs/PHASE_2_COMPLETION.md
2. Mark Phase 2 as complete in IMPLEMENTATION_PLAN.md
3. Update overall progress to 30%
4. Set Phase 3 as current phase
5. Clear TodoWrite for new phase

This cannot be undone. Proceed? (yes/no)
```

---

## ⏸️ INTERRUPT PROTOCOL

**NEW**: Manual control over automation flow

### How to Interrupt

At ANY point during automation, you can type:
- **`stop`** - Immediately pause automation
- **`pause`** - Pause before next major action
- **`wait`** - Hold automation, await instructions
- **`continue`** - Resume after pause

### Interrupt Behavior

#### Immediate Stop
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

#### Automatic Pause Points

Automation **automatically pauses** (even without user typing "stop") before:
- Phase completion
- Context compaction
- Deleting or overwriting files
- Significant structural changes to IMPLEMENTATION_PLAN.md

```
🛑 AUTO-PAUSE: Phase Completion Detected
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

All Phase 2 tasks are complete.

Automation paused to allow review before finalizing.

Review checklist:
✓ 15/15 tasks complete
✓ All deliverables created
✓ Tests passing (45/45)
✓ No TODO/FIXME in deliverables

Type 'continue' to proceed with phase completion,
or provide specific instructions.
```

### Interrupt Safety

**What's safe to interrupt:**
- File reads (no side effects)
- Progress calculations (can be redone)
- Status updates (informational only)

**What's risky to interrupt:**
- Mid-file write (file may be incomplete)
- Mid-test run (tests may be left running)
- During git operations (repository state uncertain)

**On risky interrupt:**
```
⚠️  INTERRUPT DURING FILE WRITE

You interrupted while writing: docs/PHASE_2_COMPLETION.md

Status: File partially written (65% complete)

Options:
1. Resume - Finish writing the file
2. Discard - Delete partial file and start over
3. Inspect - Show what was written so far

Recommended: Resume (safest option)
```

### Resume After Interrupt

```
You: continue

▶️  RESUMING AUTOMATION
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Resuming from: Update IMPLEMENTATION_PLAN.md

→ Marking Task 2.9 as [x]...
✓ Task marked complete
→ Updating progress percentages...
✓ Progress: 10/15 (67%)

Automation resumed. Type 'stop' to pause again.
```

---

## 🚀 Session Start Protocol

**On every new session:**

1. **Auto-detect automation level**:
   - Check if hooks enabled: Look for `.claude/hooks/` or `.claude/settings.json`
   - Check if commands enabled: Look for `.claude/commands/*.md` files
   - Adapt behavior accordingly

2. **Context recovery** (automatic with hooks, prompted without):

   **WITH HOOKS** (with visibility):
   ```
   ⚡ SESSION STARTED
   ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

   → Loading project context...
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

## 📝 TodoWrite ↔ Plan Synchronization

**Goal**: Keep TodoWrite and IMPLEMENTATION_PLAN.md in perfect sync

#### WITH HOOKS + VISIBILITY (automatic with feedback):
```
[You mark task complete in TodoWrite]
  ↓
→ Syncing with IMPLEMENTATION_PLAN.md...
✓ Auto-synced: Task 2.7 marked [x] in IMPLEMENTATION_PLAN.md
✓ Updated progress: 7/15 tasks (47%)
✓ Overall progress: 27/96 tasks (28%)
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
Claude: → Syncing TodoWrite with IMPLEMENTATION_PLAN.md...
        ✓ 3 tasks synced
        ✓ Progress updated: 7/15 (47%)
```

**Sync Rules** (always enforced):
- When task marked in TodoWrite → mark in Plan
- When task marked in Plan → mark in TodoWrite
- Before phase completion → verify both match
- Flag any discrepancies immediately

---

## 📊 Progress Tracking

**Auto-calculate and update**:

#### WITH HOOKS + VISIBILITY (automatic with output):
Updates happen with clear feedback:
```
→ Calculating progress...
✓ Phase 2: 8/15 tasks (53%)
✓ Overall: 28/96 tasks (29%)
→ Updating IMPLEMENTATION_PLAN.md...
✓ Progress percentages updated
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

## ✅ Phase Completion Protocol

**Critical decision point - ALWAYS requires approval** (even with hooks)

#### Automatic Verification (with hooks + visibility):
```
[All tasks for phase complete]
  ↓
⚡ Running PRE_COMPACTION_CHECKLIST.md verification...
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

→ Checking completion report...
✓ Exists: docs/PHASE_2_COMPLETION.md

→ Checking task completion...
✓ All tasks marked [x]: 15/15

→ Checking TodoWrite...
✓ TodoWrite cleared: 0 items

→ Running tests...
✓ Tests passing: 45/45

→ Scanning for TODOs/FIXMEs...
✓ No critical TODOs remaining

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
✅ ALL CHECKS PASSED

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

## 🔄 Mid-Phase Compaction

**When context needs compaction before phase complete:**

#### WITH HOOKS + VISIBILITY:
```
You: Create checkpoint

→ Gathering current state...
✓ Phase: 2 (8/15 tasks complete)
✓ TodoWrite: 7 items captured
✓ Files modified: 12 files listed

→ Generating checkpoint filename...
✓ docs/PHASE_2_CHECKPOINT_2025-11-13.md

→ Writing checkpoint file...
✓ Checkpoint created (2.3 KB)

→ Updating IMPLEMENTATION_PLAN.md reference...
✓ Checkpoint reference added

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
✅ CHECKPOINT COMPLETE

File: docs/PHASE_2_CHECKPOINT_2025-11-13.md
Ready for compaction. Type /compact when ready.
```

#### WITHOUT HOOKS:
```
You: We need to compact mid-phase
Claude: I'll create a checkpoint. Should I:
        1. Use MID_PHASE_COMPACTION_GUIDE.md as template
        2. Generate filename: docs/PHASE_2_CHECKPOINT_2025-11-13.md
        3. Capture all current state

        Proceed? (yes/no)
```

**Checkpoint Requirements** (always enforced):
- Use today's date (YYYY-MM-DD format)
- Include ALL required sections from template
- Snapshot TodoWrite state
- List exact "Next Immediate Steps"
- Update IMPLEMENTATION_PLAN.md with checkpoint reference

---

## 🎯 Context Recovery (After Compaction)

**Automatic** (with hooks) or **Prompted** (without)

#### WITH HOOKS + VISIBILITY (on new session):
```
⚡ SESSION RECOVERY
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

→ Scanning for checkpoints...
✓ Detected checkpoint: docs/PHASE_2_CHECKPOINT_2025-11-13.md

→ Loading checkpoint...
✓ Recovered state: Phase 2, 8/15 tasks complete
✓ Last working on: Task 2.9 - Client Error Handling
✓ Next steps loaded (3 steps)

📊 What was completed:
   • Tasks 2.1 through 2.8 ✓

🔄 What's in progress:
   • Task 2.9 (partially complete)
     Started: Client retry logic
     Next: Add exponential backoff

Ready to continue from Task 2.9? (yes/no)
```

#### WITHOUT HOOKS (you initiate):
```
You: [In new session] Recover context
Claude: Found checkpoint: docs/PHASE_2_CHECKPOINT_2025-11-13.md
        Should I load it and recover state? (yes/no)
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
/files          List all workflow files
/phases         Show all phases overview
/quick          Quick reference guide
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
    mode = "FULL_AUTO_WITH_VISIBILITY"
    # Automatic execution with detailed output
    # Clear visual markers for every action
    # Interrupt capability at all times
    # Prompts only for critical decisions

elif commands_enabled:
    mode = "SEMI_AUTO"
    # Execute on command
    # Remind user of available commands
    # Show command results clearly

else:
    mode = "MANUAL"
    # Prompt before all actions
    # Provide clear yes/no options
    # Guide user through each step
```

**User is always informed:**
```
Mode detected: FULL_AUTO_WITH_VISIBILITY (hooks enabled)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
• Routine tasks execute automatically with feedback
• All actions shown with visual markers (⚡→✓❌)
• You'll approve: phase completion, compaction
• Interrupt anytime: type 'stop', 'pause', or 'wait'
• Manual override: /help for commands

Mode detected: MANUAL (no hooks)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
• I'll prompt before each action
• You approve each step
• Consider enabling hooks for automation
```

---

## 🎯 Decision Tree: When Skill Takes Action

```
Action needed
  ↓
Is it ROUTINE? (load files, sync, calculate)
  ├─ YES + Hooks → Execute with visibility output ✓
  ├─ YES + No hooks → Prompt for approval
  └─ NO → Continue

Is it VERIFICATION? (check files, run tests)
  ├─ YES + Hooks → Auto-verify, show detailed results
  ├─ YES + No hooks → Manual verify on request
  └─ NO → Continue

Is it CRITICAL? (complete phase, compact, delete)
  └─ ALWAYS prompt for approval ✋ + show preview of actions

Did user type 'stop'/'pause'/'wait'?
  └─ YES → IMMEDIATE PAUSE + show current state + await instructions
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

   Options:
   1. Fix the section now
   2. Skip phase completion for now
   3. Delete incomplete report and start over
```

---

## 💡 Usage Examples

### Example 1: Starting a New Phase (Full Auto with Visibility)
```
You: [Paste Phase 2 prompt from READY_TO_PASTE_PROMPTS.md]

Claude: ⚡ STARTING PHASE 2
        ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

        → Loading context...
        ✓ Auto-loaded: IMPLEMENTATION_PLAN.md
        ✓ Verified: Phase 1 complete (all deliverables present)
        ✓ Current: Starting Phase 2 (CLI Process Pool)

        → Creating TodoWrite list for 15 tasks...
        [Shows comprehensive list with descriptions]

        📋 Tasks loaded:
           • 2.1: Design process pool architecture
           • 2.2: Implement ProcessPoolManager class
           • ... (13 more)

        Execution plan ready. Approve to begin? (yes/no)
```

### Example 2: Auto-Sync with Visibility
```
[You mark Task 2.7 complete in TodoWrite]
  ↓
→ TodoWrite updated detected...
→ Syncing with IMPLEMENTATION_PLAN.md...
✓ Task 2.7 marked [x] in plan
→ Recalculating progress...
✓ Phase 2: 7/15 tasks (47%)
✓ Overall: 27/96 tasks (28%)
→ Finding next task...
✓ Next: Task 2.8 - CLIPoolManager Request Routing

Continue to Task 2.8? (yes/no)
```

### Example 3: Interrupt During Automation
```
[Automation running, about to update IMPLEMENTATION_PLAN.md]

You: stop

⏸️  AUTOMATION PAUSED
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Paused before: Edit IMPLEMENTATION_PLAN.md

Completed this cycle:
✓ Task 2.8 marked complete in TodoWrite
✓ Progress calculated (8/15 = 53%)

Pending:
⏳ Update IMPLEMENTATION_PLAN.md with Task 2.8
⏳ Update progress percentages in plan

Current file state:
• TodoWrite: Up to date ✓
• IMPLEMENTATION_PLAN.md: Task 2.8 still [ ]

Options:
1. 'continue' - Resume and complete the sync
2. 'skip' - Skip the plan update for now
3. 'manual' - Let me update the plan myself

What would you like to do?
```

---

## 🔧 Troubleshooting

### "Skill not activating"
- Check: Does `IMPLEMENTATION_PLAN.md` exist?
- Check: Is `docs/` directory present?
- Fix: Create structure or add files to trigger

### "Commands not working"
- Check: Are command files in `.claude/commands/*.md`?
- Verify: Use `ls .claude/commands/` to list
- Fallback: Skill prompts instead

### "Hooks not executing"
- Check: Is `.claude/settings.json` present?
- Check: Are hook scripts in `.claude/hooks/` and executable?
- Test: Run a hook script manually to verify
- Fallback: Skill prompts instead

### "Visibility output not showing"
- Hooks may not be configured correctly
- Check: `.claude/settings.json` hook configurations
- Verify: Hook scripts are outputting correctly

### "Can't interrupt automation"
- Type 'stop', 'pause', or 'wait' clearly
- Check: Interrupt detection hook is configured
- Manual fallback: Close and restart session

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

**Automation** (project-scoped):
- `.claude/settings.json` - Hook configurations
- `.claude/hooks/` - Hook scripts
- `.claude/commands/` - Slash commands (15 commands)

---

## ✨ Summary

This skill provides **intelligent workflow automation** that:
- ✅ Works standalone (prompts for approval)
- ✅ Works with commands (manual triggers)
- ✅ Works with hooks (automatic execution **with visibility**)
- ✅ Maintains quality gates regardless of mode
- ✅ Keeps TodoWrite ↔ Plan synchronized
- ✅ Prevents errors through validation
- ✅ Recovers context seamlessly
- ✅ **Shows every action with clear visual feedback**
- ✅ **Allows manual interruption at any time**

**You control the automation level** by choosing what to install:
- **Minimal**: Just this skill (full manual control)
- **Enhanced**: Skill + commands (shortcut triggers)
- **Maximum**: Skill + commands + hooks (automatic with full visibility & interrupt capability)

All modes maintain the same quality and completeness. The visibility mode ensures you're never surprised by automation - you see everything that's happening in real-time.

---

## 📋 PLANNING PROTOCOL (Quality Through Planning)

**NEW in v1.2**: All significant work follows a plan-first approach.

### Philosophy

**Plan before execute** for better quality:
- Analyze requirements holistically
- Identify dependencies and ordering
- Estimate realistic timeframes
- Break work into concrete steps
- Think before acting

### When to Create a Plan

**Always create a plan for:**
- Starting a new phase (all 8 phases)
- Complex tasks (>3 steps or >30 minutes)
- Tasks with dependencies
- Multi-file changes
- Integration work
- Refactoring

**Skip planning for:**
- Single-file edits
- Simple bug fixes
- Documentation updates (unless extensive)
- Running existing tests
- Status checks

### Plan Format Standard

```
📋 EXECUTION PLAN
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

[Task/Phase Name]

Step 1: [Action Title] (Estimated: X minutes)
  • Concrete action item
  • Specific command or operation
  • File path if applicable
  • Expected outcome

Step 2: [Action Title] (Estimated: X minutes)
  • [Details...]

[Continue for all steps...]

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📊 Plan Summary:
  • Total steps: X
  • Estimated time: X minutes/hours
  • Files to create: X
  • Files to modify: X
  • Commands to run: X
  • Tests to write: X

Dependencies: [List any prerequisites]
Risks: [Note potential issues]
```

### Plan Quality Standards

**Required elements:**
- ✅ Concrete actions (not vague "set up X")
- ✅ Actual file paths specified
- ✅ Real commands to run
- ✅ Realistic time estimates
- ✅ Correct dependency order
- ✅ Clear success criteria

**Forbidden:**
- ❌ Vague steps ("configure the system")
- ❌ Missing details ("create necessary files")
- ❌ Unrealistic estimates
- ❌ Missing dependencies

---

## 🤖 UNATTENDED MODE (Automatic Operation with Planning)

**NEW in v1.2**: Full automation triggered by `--dangerously-skip-permissions` flag.

### Auto-Detection

The skill **automatically detects** unattended mode when:
- User starts with `--dangerously-skip-permissions` flag
- Tool permission prompts are skipped (indicator of flag usage)
- User's intent is for minimal interaction

**Detection message:**
```
🤖 UNATTENDED MODE DETECTED
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Running with minimal interaction.

Behavior changes:
• Plans shown with countdown approval
• Routine actions: Immediate execution
• Critical actions: Countdown then auto-approve
• Errors: Pause indefinitely (requires human)

You can still:
• Type 'stop' to pause anytime
• Type 'revise' to modify plans
• Review everything via visibility output

Ready to begin? (Auto-proceeding in 5 seconds...)
```

### Countdown Approval System

Different actions have different countdown durations:

**Immediate (0 seconds):**
- Routine file operations
- Status updates
- Progress calculations
- TodoWrite sync

**Short countdown (10 seconds):**
- Small plans (<5 steps)
- Single-task operations
- Checkpoint creation
- Report generation

**Medium countdown (20 seconds):**
- Medium plans (5-10 steps)
- Multi-task operations
- Significant milestones

**Long countdown (30 seconds):**
- Large plans (>10 steps, full phases)
- Phase completion
- Context compaction
- Major structural changes

**Indefinite wait (∞):**
- Errors requiring intervention
- Test failures
- Build failures
- Any blocking issue

### Countdown Display Format

```
🤖 Auto-approving in 20 seconds...
   Type 'stop' to cancel
   Type 'yes' to proceed immediately
   Type 'revise' to modify plan

[20... 19... 18... 17... 16...]

[At 10 seconds]
⚡ Proceeding in 10 seconds...
[10... 9... 8... 7... 6... 5... 4... 3... 2... 1...]

[If no input]
✓ Auto-approved - proceeding with execution
```

### User Control During Countdown

**Available commands during countdown:**

| Command | Effect | When |
|---------|--------|------|
| `stop` | Cancel immediately, pause automation | Anytime |
| `pause` | Cancel countdown, await instructions | Anytime |
| `wait` | Cancel, pause indefinitely | Anytime |
| `yes` | Skip countdown, proceed now | Anytime |
| `continue` | Resume countdown from current point | After pause |
| `revise` | Cancel and enter plan revision | Before execution |

---

## 🎯 PLANNING + UNATTENDED INTEGRATION

### Complete Workflow

**1. Work Request** (Phase start, task assignment, etc.)
```
Starting Phase 2: CLI Process Pool Implementation
```

**2. Planning Phase** (Always happens)
```
📋 CREATING EXECUTION PLAN
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

→ Analyzing Phase 2 requirements...
✓ 15 tasks identified
→ Determining dependencies...
✓ Dependency graph created
→ Estimating timeframes...
✓ Total: 7-8 hours

[Shows complete plan with all 15 tasks detailed]
```

**3. Plan Approval** (With countdown in unattended mode)
```
📊 Plan Summary:
  • Tasks: 15
  • Time: 7-8 hours
  • Files: 42 to create
  • Tests: 67 to write

🤖 Unattended Mode: Auto-approving in 30 seconds...
   This is a major phase. Review carefully.

[30... 29... 28... 27...]
```

**4. Execution Phase** (Following the plan)
```
✓ Plan approved - beginning execution

⚡ EXECUTING PLAN
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

→ Task 1/15: Design Process Pool Architecture
  → Step 1.1: Create architecture diagram
  ✓ Created docs/architecture/process_pool.md
  → Step 1.2: Document pool lifecycle
  ✓ Created docs/architecture/lifecycle.md
  ✓ Task 1 complete (32 min actual vs 30 min estimated)

→ Task 2/15: Implement ProcessPoolManager
  [Continues execution...]
```

**5. Progress Tracking** (Throughout execution)
```
📊 Progress Update
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Completed: 8/15 tasks (53%)
Time elapsed: 3h 45min
Time remaining: ~4h (estimate)
Current: Task 9 - Health check implementation

On track: Yes (slightly ahead of schedule)
```

**6. Phase Completion** (With countdown)
```
✅ ALL TASKS COMPLETE
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

→ Running phase completion verification...
✓ All 15 tasks marked [x]
✓ All deliverables created
✓ Tests passing: 67/67

⚠️  CRITICAL: Phase 2 Completion
Ready to finalize phase and advance to Phase 3

🤖 Auto-approving in 30 seconds...
[30... 29... 28...]
```

### Error Handling in Unattended Mode

**When errors occur:**
```
→ Task 12/15: Integration testing
  → Running: pytest tests/integration/
  ❌ 3 tests failed

🛑 AUTO-PAUSE: Test Failures Detected
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Unattended mode suspended - human intervention required

Failures:
  • test_pool_creation_race_condition
  • test_concurrent_requests
  • test_graceful_shutdown

Completed: 11/15 tasks
Remaining: 4 tasks (blocked by failures)

Options:
1. Fix the failing tests
2. Type 'skip' to continue despite failures (not recommended)
3. Type 'debug' for detailed error output

Automation will resume after issues are resolved.
Type 'continue' when ready to proceed.
```

### Plan Revision During Countdown

**If you type 'revise' during countdown:**
```
[Countdown at 15 seconds]

You: revise

⏸️  Plan revision requested
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Original plan has 15 tasks estimated at 7-8 hours.

What would you like to revise?
1. Adjust task order
2. Skip certain tasks
3. Add additional tasks
4. Change approach
5. [Provide specific instructions]

[After revision]

📋 REVISED EXECUTION PLAN
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

[Shows updated plan]

🤖 Auto-approving revised plan in 20 seconds...
```

---

## 📊 MODE COMPARISON

### Attended Mode (Without --dangerously-skip-permissions)

```
You: Start Phase 2

Claude: Let me create an execution plan...
        [Shows plan]
        
        Approve this plan? (yes/no/revise)

You: yes

Claude: [Executes plan]
        [Prompts for approval at each critical step]
```

### Unattended Mode (With --dangerously-skip-permissions)

```
You: Start Phase 2

Claude: 📋 Creating execution plan...
        [Shows plan]
        
        🤖 Auto-approving in 30 seconds...
        [30... 29... 28...]
        
[You can walk away here]

Claude: ✓ Plan approved
        [Executes automatically]
        [Shows progress]
        [Pauses only on errors]
        
        ✅ Phase 2 complete
        Auto-proceeding to Phase 3 in 30 seconds...
```

### Key Differences

| Aspect | Attended | Unattended |
|--------|----------|------------|
| Planning | Always | Always |
| Plan approval | Manual yes/no | Countdown auto-approve |
| Execution | Prompts at steps | Automatic |
| Progress | On request | Automatic |
| Errors | Prompts | Auto-pause |
| Phase completion | Manual approval | Countdown auto-approve |
| User presence | Required | Optional |

**Same in both modes:**
- ✅ Planning quality
- ✅ Visibility output
- ✅ Interrupt capability ('stop' works anytime)
- ✅ Error detection and pausing
- ✅ Quality gates

---

## 🔧 Configuration

### Unattended Mode Settings

Create `.claude/unattended.json` to customize:

```json
{
  "enabled": "auto-detect",
  "countdown_durations": {
    "small_plan": 10,
    "medium_plan": 20,
    "large_plan": 30,
    "phase_completion": 30,
    "compaction": 30
  },
  "planning": {
    "always_plan_first": true,
    "show_time_estimates": true,
    "track_actual_time": true,
    "compare_estimate_vs_actual": true
  },
  "safety": {
    "pause_on_errors": true,
    "pause_on_test_failures": true,
    "require_all_tests_pass": true,
    "show_countdown_warnings": true
  },
  "visibility": {
    "show_detailed_progress": true,
    "show_file_changes": true,
    "show_command_output": true,
    "log_all_actions": true
  }
}
```

### Customizing Timeouts

**For faster iteration (testing):**
```json
{
  "countdown_durations": {
    "small_plan": 3,
    "medium_plan": 5,
    "large_plan": 10,
    "phase_completion": 15,
    "compaction": 15
  }
}
```

**For production (more review time):**
```json
{
  "countdown_durations": {
    "small_plan": 15,
    "medium_plan": 30,
    "large_plan": 60,
    "phase_completion": 60,
    "compaction": 60
  }
}
```

---

## ✨ Updated Summary

This skill now provides:
- ✅ **Planning-first approach** for all significant work
- ✅ **Unattended mode** triggered by `--dangerously-skip-permissions`
- ✅ **Countdown approvals** with clear timeouts
- ✅ **Full visibility** throughout planning and execution
- ✅ **Manual control** anytime (stop, revise, skip)
- ✅ **Error handling** that pauses for human intervention
- ✅ **Progress tracking** with actual vs estimated time
- ✅ **Configurable timeouts** via unattended.json

**Version**: 1.2 (Planning + Unattended Mode)
**Best for**: Unattended long-running implementations with quality planning
**Control**: Full user control at every stage despite automation
