# Project Crankshaft V4.9 Freeze Checklist

Status: In review  
Phase: V4.9 — Scoped Runtime Execution Loop

## V4.9 Purpose

V4.9 created the first controlled bridge from manual runtime topology toward real execution.

The system can now represent a small scoped runtime task, run it through the current live single-triad Microcycle path, capture output, create an operator checkpoint, and require an explicit operator review decision before marking the task complete.

## Completed Components

### Backend

- [x] `runtime_task.py`
  - RuntimeTask
  - RuntimeExecutionAttempt
  - RuntimeCheckpoint
  - OperatorReviewDecision
  - RuntimeTaskValidationResult
  - Allowed task lifecycle transitions
  - Task formatting and validation

- [x] `runtime_execution_bridge.py`
  - Executes one scoped RuntimeTask through the current live Microcycle
  - Captures reports, packets, validations, completion decisions, and judgment observation refs
  - Creates RuntimeExecutionAttempt
  - Creates RuntimeCheckpoint
  - Rejects topology-only targets as non-live execution targets

### Tests

- [x] `v4_9_runtime_task_smoke_tests.py`
  - Task creation
  - Runtime target validation
  - State lifecycle
  - Approve / revise / block / follow-up decisions
  - Invalid transitions

- [x] `v4_9_runtime_execution_bridge_tests.py`
  - Live Microcycle bridge
  - Attempt/checkpoint capture
  - Operator approval after bridge output
  - Topology-only target rejection
  - RuntimeTopology non-mutation
  - Idle/active-only execution rule

- [x] Added V4.9 tests to `smoke_all.py`

### UI

- [x] `ui_shell.py`
  - New Scoped Runtime Task dialog
  - Runtime Task / Checkpoint window
  - Active task state indicator
  - Run Active Task
  - Approve / Revise / Block / Follow-Up review controls
  - No center map overhaul
  - No autonomous routing

## Protected Boundaries Confirmed

- [x] Operator remains the authority.
- [x] Completion still owns stop/continue for the live triad cycle.
- [x] Judgment remains read-only and diagnostic.
- [x] RuntimeTopology remains structure-first.
- [x] Topology-only agents/triads do not become live execution workers.
- [x] No autonomous multi-triad orchestration.
- [x] No parent-triad orchestration.
- [x] No hidden routing.
- [x] No objective rewriting.
- [x] No center map overhaul.
- [x] No full project save/load implementation.

## Manual UI Verification

- [x] App launches.
- [x] New Scoped Task dialog opens.
- [x] Runtime target defaults to live triad.
- [x] Scoped task can be created.
- [x] Runtime Task / Checkpoint window opens.
- [x] Run Active Task captures output.
- [x] Task moves to `review_pending`.
- [x] Approve moves task to `complete`.
- [x] Revise moves task back to `active`.
- [x] Block moves task to `blocked`.
- [x] Task state indicator updates.
- [x] UI remains usable without center-map changes.

## Known Limitations

- Only the current live Microcycle triad can execute.
- Manual topology agents and triads are structural only.
- Runtime tasks are currently in-memory only.
- Task history is visible in UI but not persisted to a project folder.
- Follow-up task creation is recorded as a decision but not automatically converted into a new task.
- The Runtime Task window is still developer-heavy and diagnostic.
- The center map still visualizes the original live A/B/C triad only.

## Recommended Next Phase Options

### Option A — V4.10 Runtime Task Refinement

Focus on making the scoped task layer more practical:

- Compact operator summary view
- Cleaner task list / selected task behavior
- Manual follow-up task creation from review decision
- Better artifact extraction from captured output
- Runtime task history panel

### Option B — V4.10 Project Workspace Persistence

Begin saving/loading:

- ObjectiveTree
- RuntimeTopology
- RuntimeTask records
- Artifacts
- History
- Settings

This should remain explicit project-folder persistence, not hidden memory.

### Option C — V5 Planning

Begin larger architecture planning for:

- multiple live triads
- parent/child execution semantics
- task scheduling
- runtime topology execution semantics
- map redesign

This should not begin until V4.9 is frozen cleanly.

## Freeze Decision

V4.9 may be considered frozen when:

- [ ] `python smoke_all.py` passes.
- [ ] Manual UI verification passes.
- [ ] Freeze checklist is committed.
- [ ] No protected boundary has been violated.
- [ ] Next phase direction is chosen deliberately.