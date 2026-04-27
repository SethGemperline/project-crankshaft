# V3 Idea Backlog

## Role-Aware Judgment Transition Layer

Raw pairwise judgment currently detects field motion between node reports:

- A → B: Planner / Interpreter → Producer / Builder
- B → C: Producer / Builder → Reviewer / Verifier
- C → next A: Reviewer / Verifier → Planner / Interpreter

These role-angle shifts should not automatically be treated as drift or judgment failure. They may be useful structural pressure created by the triadic runtime itself.

Future layer idea:

`judgment_role_transition.py`

Purpose:

Read raw pairwise judgment observations and interpret them relative to expected role transitions.

Potential interpretations:

- expected_role_rotation
- productive_review_pressure
- weak_role_differentiation
- rubber_stamping
- handoff_break
- role_angle_overrotation
- context_carryover_failure

Key principle:

Raw observer stays unchanged.  
Role-aware interpreter explains whether the observed motion is expected, useful, suspicious, or harmful.

Related UI idea:

Update the triad diagram so nodes show functional roles, not only Agent A/B/C:

- Agent A — Planner / Interpreter
- Agent B — Producer / Builder
- Agent C — Reviewer / Verifier