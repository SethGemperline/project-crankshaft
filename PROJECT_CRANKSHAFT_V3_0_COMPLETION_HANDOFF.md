# Project Crankshaft V3.0 Completion Handoff

## Artificial Judgment Engine — Read-Only Pairwise Observation Layer

Status: Complete  
Phase: V3.0  
Next Phase: V3.1 — Three-Point Local Structure Layer  
Date: 2026-04-26

---

## 1. Executive Summary

Project Crankshaft V3.0 successfully added the first live Artificial Judgment Engine bridge into the Crankshaft runtime.

The V3.0 target was intentionally narrow:

Read-only objective-field + pairwise report-flow judgment observation.

V3.0 did not add autonomous control, completion overrides, objective rewriting, routing decisions, or packet temporal analysis.

The system now observes report flow across the triad:

- `node_a -> node_b`
- `node_b -> node_c`
- `node_c -> next node_a`

This completes the first full pairwise judgment loop.

---

## 2. Protected Baseline

V3.0 was built on top of the V2.1 baseline.

V2.1 already included:

- Context Layer
- Completion Layer
- Workspace views
- Triad UI shell
- Maintenance flow
- Completion smoke tests

The V3.0 boundary remains:

- Judgment observes behavior.
- Completion decides stop/continue.
- Operator retains authority.

---

## 3. Files Added

V3.0 added these files:

- `objective_field_adapter.py`
- `judgment_report_adapter.py`
- `judgment_observer.py`
- `judgment_history.py`
- `v3_0_judgment_smoke_tests.py`

### `objective_field_adapter.py`

Converts Crankshaft runtime objectives into engine-facing objective fields.

Primary bridge:

- `Crankshaft ObjectiveField`
- to `EngineObjectiveField`
- to Open Field-compatible `field_points`

Default V3.0 field size:

- 3 objective points

Initial field points:

1. Primary Objective
2. Operational Interpretation
3. Success-Oriented Framing

Design rules:

- Start with 3.
- Design for N later.
- Do not hard-code prime-only behavior.
- Do not build objective decomposition yet.

---

### `judgment_report_adapter.py`

Converts Crankshaft node reports into judgment-readable report states.

Primary bridge:

- `NodeTurnReport`
- to `JudgmentReadableReport`
- to Open Field-compatible message shape when needed

Mapped report fields:

- `objective_interpretation` receives `current_task_interpretation`
- `work_summary` receives `turn_contribution`
- `delta_summary` receives `state_update`
- `handoff_summary` receives `handoff_to_next_node`
- `risk_summary` receives `risks_uncertainties`
- `self_assessment` receives `self_assessment`
- readiness metadata carries `readiness_vote`, `readiness_confidence`, and `readiness_reason`

Readiness metadata is carried, but it is not the primary judgment signal.

Completion still owns stop/continue.

---

### `judgment_observer.py`

Implements the V3.0 pairwise Artificial Judgment observer.

It measures:

- field vectors
- mean alignment
- peak alignment
- top-2 alignment
- regional compatibility
- regional progress
- field motion vector
- field motion magnitude
- local coherence
- dominant field point
- dominant field shifts
- light warning flags

Allowed V3.0 warning flags:

- `low_continuity`
- `negative_regional_progress`
- `dominant_field_shift`
- `high_field_motion`
- `possible_drift`

V3.0 does not perform full taxonomy classification.

Avoided in V3.0:

- false-progress classification
- convergence classification
- autonomous reroute recommendation
- completion override
- packet temporal analysis

---

### `judgment_history.py`

Stores judgment observations separately from context.

Important distinction:

Context answers:

- What does the next agent need to know?

Judgment history answers:

- How is the system behaving over time?

This file stores:

- `PairwiseJudgmentObservation`

It also includes duplicate protection for exact source-report to target-report observations, used by cross-cycle `node_c -> node_a` detection.

---

### `v3_0_judgment_smoke_tests.py`

Formal V3.0 smoke test file.

Covers:

- objective adapter
- report adapter
- pairwise observer
- judgment history
- cross-cycle `node_c -> next node_a`

Correct command:

- `python v3_0_judgment_smoke_tests.py`

---

## 4. Files Modified

V3.0 modified these existing files:

- `microcycle.py`
- `main.py`
- `ui_shell.py`

### `microcycle.py`

Added:

- `self.judgment_history = JudgmentHistory()`
- judgment history clearing on new job
- pairwise judgment observation during validation
- cross-cycle `node_c -> node_a` judgment observation when a new `node_a` report is created
- judgment failure handling that logs errors without breaking completion/runtime

Important behavior:

If judgment observation fails, runtime and completion should continue.

Judgment failure is logged as an event. It is not treated as a completion failure.

---

### `main.py`

Added console visibility for read-only Artificial Judgment diagnostics.

Console now can display:

- judgment history summary
- recent pairwise observations
- A->B and B->C observations
- cross-cycle observations once available

---

### `ui_shell.py`

Added UI visibility for read-only Artificial Judgment diagnostics in the Triad Metadata panel.

The UI now shows the layers in this order:

1. Completion Layer
2. Artificial Judgment Layer
3. Context Layer

The Artificial Judgment section is compact and operator-readable.

It displays:

- total pairwise observations
- latest pair
- latest regional progress
- latest local coherence
- latest field motion magnitude
- dominant field movement
- latest warning flags
- recent pairwise flow table

Also added role labels to the triad diagram:

- Agent A — Planner / Interpreter
- Agent B — Producer / Builder
- Agent C — Reviewer / Verifier

This improves readability and supports later role-aware judgment interpretation.

---

## 5. Runtime Pairwise Judgment Flow

V3.0 now observes the following sequence:

Cycle 1:

- `node_a -> node_b`
- `node_b -> node_c`

Cross-cycle:

- `node_c cycle 1 -> node_a cycle 2`

Cycle 2:

- `node_a -> node_b`
- `node_b -> node_c`

After two full cycles, expected observation count:

- 5 pairwise observations

This was confirmed in the live UI.

---

## 6. Read-Only Boundary Preserved

V3.0 judgment does not:

- override completion
- modify readiness votes
- reroute agents
- rewrite objectives
- stop runtime
- trigger maintenance
- change context injection
- perform operator actions
- replace human judgment

Judgment output is diagnostic only.

---

## 7. Completion Layer Remains Separate

Completion still follows V2.1 logic:

- all ready -> `complete` / `handoff_ready` / `GREEN`
- any revise -> `continue` / `revise_needed` / `YELLOW`
- any blocked -> `blocked` / `blocked` / `RED`
- unknown -> `uncertain` / `revise_needed` / `YELLOW`

Artificial Judgment may show warning flags even when Completion is GREEN.

That is expected.

Interpretation:

- Completion says whether the artifact is ready.
- Judgment says what the behavioral shape of the report flow looks like.

These are intentionally separate.

---

## 8. Test Results

Final verification passed.

### V2.1 Smoke Tests

Command:

- `python v2_1_smoke_tests.py`

Result:

- `ALL V2.1 SMOKE TESTS PASSED`

This confirms the V2.1 completion/context baseline survived V3.0 integration.

### V3.0 Judgment Smoke Tests

Command:

- `python v3_0_judgment_smoke_tests.py`

Result:

- `PASS: objective_field_adapter`
- `PASS: judgment_report_adapter`
- `PASS: judgment_observer + judgment_history`
- `PASS: cross-cycle node_c -> next node_a observation`
- `ALL V3.0 JUDGMENT SMOKE TESTS PASSED`

This confirms the V3.0 judgment bridge and cross-cycle observation are working.

### Git Status

Final check:

- `git status`

Result:

- `nothing to commit, working tree clean`

The V3.0 work is committed and clean.

---

## 9. Important Observation From V3.0

The raw pairwise observer frequently detects field shifts during role transitions.

This is not automatically a problem.

Crankshaft intentionally uses different node roles:

- A = Planner / Interpreter
- B = Producer / Builder
- C = Reviewer / Verifier

Therefore, some semantic movement is expected:

A -> B:

- planning language becomes production language

B -> C:

- production language becomes review/evaluation language

C -> A:

- review feedback should become next planning language

This means some warnings may reflect expected role-angle changes rather than true drift.

This idea has been preserved in the V3 idea backlog.

Future role-aware interpretation should distinguish:

- expected role rotation
- productive review pressure
- weak role differentiation
- rubber-stamping
- handoff break
- role-angle overrotation
- context carryover failure
- actual drift

Important principle:

Do not hide the raw judgment signal.  
Add interpretation on top of it.

---

## 10. Explicit Temporal Boundary

V3.0 does not implement triad temporal analysis.

The rejected overlapping temporal pattern remains excluded:

- `(1,2,3) -> (2,3,4) -> (3,4,5)`

This should not be added as a runtime path.

The approved future temporal direction is discrete packet comparison:

- Packet 1 = `(1,2,3)`
- Packet 2 = `(4,5,6)`
- Packet 3 = `(7,8,9)`

Compare:

- `(1,2,3) -> (4,5,6) -> (7,8,9)`

This belongs to V3.2 or later, not V3.1.

---

## 11. V3.0 Completion Criteria

V3.0 is complete because:

- ObjectiveField converts to engine-facing 3-point field.
- NodeTurnReport converts to judgment-readable report state.
- Pairwise A->B observation works.
- Pairwise B->C observation works.
- Cross-cycle C->next A observation works.
- JudgmentHistory stores observations separately from Context.
- Judgment diagnostics are visible in console.
- Judgment diagnostics are visible in UI.
- Completion behavior remains unchanged.
- Judgment remains read-only.
- V2.1 smoke tests pass.
- V3.0 smoke tests pass.
- Git working tree is clean.

Status:

- V3.0 COMPLETE

---

## 12. Recommended Next Phase: V3.1

V3.1 should introduce the first true three-point local structure layer.

V3.0 sees pairwise report flow:

- A -> B
- B -> C
- C -> next A

V3.1 should inspect the completed local triad shape:

- A / B / C

Plain-English question:

What shape did the completed triad form inside the objective field?

Potential V3.1 metrics from the R&D engine:

- internal coherence
- path coherence
- span coherence
- structural bend
- field-turn alignment
- structural efficiency
- triad net progress
- progress flip
- progress persistence
- dominant field switching

Likely future file:

- `judgment_local_structure.py`

V3.1 should remain read-only at first.

---

## 13. Recommended V3.1 Starting Rule

Do not start V3.1 by touching completion.

Do not start V3.1 by adding packet temporal logic.

Do not start V3.1 by adding role-aware interpretation yet.

Recommended order:

1. Build local A/B/C structure measurement.
2. Store local structure observations in JudgmentHistory.
3. Add console visibility.
4. Add UI visibility.
5. Preserve V3.0 pairwise behavior unchanged.
6. Run V2.1 and V3.0 smoke tests after each major wiring step.

---

## 14. Final Directive

Project Crankshaft V3.0 successfully added the first Artificial Judgment Engine layer to the live runtime.

The result is intentionally modest but architecturally important:

- Crankshaft runs A/B/C.
- Context carries memory.
- Completion decides stop/continue.
- Artificial Judgment observes report flow.
- The operator can see judgment diagnostics.
- Nothing is destabilized.

V3.0 is complete.

Next: plan V3.1 carefully.