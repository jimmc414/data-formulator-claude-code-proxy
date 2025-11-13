# Project Workflow Hooks

**Version**: 1.0  
**Purpose**: Automation hooks for project workflow management

---

## Overview

These hooks provide automatic execution of routine workflow tasks when enabled in Claude Code. They work in conjunction with the Project Workflow Management Skill.

## Hooks Included

### 1. `session-start.yaml`
**Trigger**: Start of each new session  
**Action**: Automatically loads context and determines current state  
**Approval**: Not required (information only)

**What it does**:
- Reads IMPLEMENTATION_PLAN.md
- Finds latest checkpoint or completion report
- Loads recovery context
- Displays current phase and progress

### 2. `task-complete.yaml`
**Trigger**: TodoWrite task marked complete  
**Action**: Syncs completion with IMPLEMENTATION_PLAN.md  
**Approval**: Not required (automatic sync)

**What it does**:
- Detects completed TodoWrite tasks
- Marks corresponding tasks [x] in plan
- Recalculates progress percentages
- Updates both phase and overall progress
- Notifies you of changes

### 3. `pre-compaction.yaml`
**Trigger**: `/compact-ready` command  
**Action**: Runs full verification checklist  
**Approval**: Required before compacting

**What it does**:
- Checks completion report or checkpoint exists
- Verifies all tasks marked
- Checks TodoWrite status
- Runs tests
- Scans for critical TODOs
- Presents comprehensive verification report

### 4. `checkpoint-create.yaml`
**Trigger**: `/checkpoint` command  
**Action**: Creates mid-phase checkpoint document  
**Approval**: Not required (automatic creation)

**What it does**:
- Determines current phase and date
- Identifies current task in progress
- Lists completed vs incomplete tasks
- Captures TodoWrite snapshot
- Generates properly named checkpoint file
- Updates IMPLEMENTATION_PLAN.md with reference

---

## Installation

### Step 1: Create Hooks Directory

```bash
# Create the hooks directory
mkdir -p ~/.claude/hooks/project-workflow

# Copy all hook files
cp session-start.yaml ~/.claude/hooks/project-workflow/
cp task-complete.yaml ~/.claude/hooks/project-workflow/
cp checkpoint-create.yaml ~/.claude/hooks/project-workflow/
cp pre-compaction.yaml ~/.claude/hooks/project-workflow/
```

### Step 2: Enable Hooks in Claude Code

```bash
# Enable hooks feature
claude config set hooks.enabled true

# Add hooks directory to paths
claude config add hooks.paths ~/.claude/hooks/project-workflow

# Verify configuration
claude config get hooks
```

### Step 3: Verify Installation

```bash
# List enabled hooks
claude hooks list

# Should show:
# - project_workflow_session_start
# - project_workflow_task_sync
# - project_workflow_pre_compaction
# - project_workflow_checkpoint_create
```

---

## Usage

### Automatic Hooks (No Action Needed)

**session-start**: Activates automatically when you start a new Claude session with IMPLEMENTATION_PLAN.md present.

**task-complete**: Activates automatically when you mark a task complete in TodoWrite.

### Manual Trigger Hooks (Commands)

**pre-compaction**:
```
You: /compact-ready
Claude: [Runs full verification]
        [Shows results]
        Ready to compact? (yes/no)
```

**checkpoint-create**:
```
You: /checkpoint
Claude: [Creates checkpoint document]
        Checkpoint: docs/PHASE_2_CHECKPOINT_2025-11-12.md
        Ready for compaction.
```

---

## Hook Behavior

### Silent Execution
Hooks that run silently (no approval needed):
- session-start (shows info)
- task-complete (shows confirmation)
- checkpoint-create (shows result)

### Approval Required
Hooks that always ask approval:
- pre-compaction (critical decision point)

### Error Handling
All hooks have fallback behavior:
- If hook fails, you're notified
- Gracefully degrades to manual prompts
- No workflow breakage

---

## Customization

### Modify Hook Behavior

Edit the YAML files to customize:

**Example: Change notification verbosity**
```yaml
# In any hook file, find the notify action
- action: notify
  silent: false  # Change to true for silent mode
```

**Example: Change pre-compaction checks**
```yaml
# In pre-compaction.yaml, modify the verification steps
- action: run_command
  command: "pytest tests/ -v"  # Add -v for verbose output
```

**Example: Change checkpoint filename format**
```yaml
# In checkpoint-create.yaml, modify the create_file action
file: "docs/PHASE_{{ phase_info.current_phase }}_CHECKPOINT_{{ today }}_{{ time }}.md"
```

---

## Troubleshooting

### "Hooks not executing"

**Check installation**:
```bash
# Verify hooks are in the right place
ls ~/.claude/hooks/project-workflow/

# Should show all 4 YAML files
```

**Check configuration**:
```bash
# Verify hooks enabled
claude config get hooks.enabled
# Should return: true

# Verify paths configured
claude config get hooks.paths
# Should include: ~/.claude/hooks/project-workflow
```

**Check file permissions**:
```bash
chmod 644 ~/.claude/hooks/project-workflow/*.yaml
```

### "Session-start not loading context"

**Verify trigger conditions**:
- IMPLEMENTATION_PLAN.md must exist in current directory
- QUICKSTART_AFTER_COMPACTION.md must exist
- You must start a NEW session (not mid-conversation)

### "Task-complete not syncing"

**Verify TodoWrite is active**:
- TodoWrite feature must be enabled in Claude Code
- Task must actually be marked complete (not just in progress)
- IMPLEMENTATION_PLAN.md must be in current directory

### "Commands not recognized"

**Verify command syntax**:
- Use `/compact-ready` (with slash)
- Use `/checkpoint` (with slash)
- Commands are case-sensitive

---

## Disabling Hooks

### Temporarily Disable All Hooks
```bash
claude config set hooks.enabled false
```

### Temporarily Disable Specific Hook
```bash
# Rename file to disable
mv ~/.claude/hooks/project-workflow/task-complete.yaml \
   ~/.claude/hooks/project-workflow/task-complete.yaml.disabled
```

### Re-enable
```bash
# Re-enable all hooks
claude config set hooks.enabled true

# Re-enable specific hook
mv ~/.claude/hooks/project-workflow/task-complete.yaml.disabled \
   ~/.claude/hooks/project-workflow/task-complete.yaml
```

---

## Compatibility

**Claude Code Version**: 1.0+  
**Operating Systems**: Linux, macOS  
**Dependencies**: None (hooks use built-in Claude Code features)

**Works with**:
- Project Workflow Management Skill (recommended)
- READY_TO_PASTE_PROMPTS.md workflow
- TodoWrite feature
- Context compaction

---

## Support

If hooks aren't working as expected:

1. Check Claude Code documentation: `claude help hooks`
2. Verify YAML syntax is valid
3. Check Claude Code logs: `~/.claude/logs/`
4. Fallback: Use skill without hooks (manual prompts)

---

## Version History

**v1.0** (2025-11-12)
- Initial release
- 4 core hooks: session-start, task-complete, pre-compaction, checkpoint-create
- Full integration with Project Workflow Management Skill
