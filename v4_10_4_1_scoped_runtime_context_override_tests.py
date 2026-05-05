from __future__ import annotations

import agent_runtime

from agent_backend import AgentBackend, BackendTurnResult
from microcycle import build_demo_microcycle
from objective_tree import build_objective_tree_from_cycle
from runtime_topology import build_runtime_topology_from_cycle

from parent_orchestration import (
    CHILD_ASSIGNMENT_STATUS_REVIEW_PENDING,
    add_child_work_assignment,
    create_parent_orchestration_unit,
)

from parent_orchestration_bridge import (
    execute_child_assignment_with_microcycle,
)


# ============================================================
# PROJECT CRANKSHAFT V4.10.4.1
# SCOPED RUNTIME CONTEXT OVERRIDE TESTS
# ============================================================
#
# Purpose:
# - Prove RuntimeTask instructions become the controlling live-triad objective.
# - Prove Agent A/B/C all receive the scoped task override through shared context.
# - Prove Agent B receives Agent A's scoped handoff through prior-report context.
# - Prove the original cycle.job context is restored after execution.
#
# Boundary:
# - No multi-triad execution.
# - No autonomous routing.
# - No ObjectiveTree mutation.
# - No RuntimeTopology mutation.
# - No automatic approval.
#
# Important note:
# - operator_guidance is not guaranteed to be populated in every backend call path.
# - The required override is verified through:
#   objective_label,
#   objective_description,
#   shared_context,
#   prior_report_summary,
#   and the actual generated contributions.


class ScopedContextSpyBackend(AgentBackend):
    def __init__(self) -> None:
        self.calls: list[dict] = []

    def run_turn(
        self,
        *,
        node_id: str,
        role_name: str,
        objective_label: str,
        objective_description: str,
        shared_context: str,
        prior_report_summary: str,
        operator_guidance: str | None,
    ) -> BackendTurnResult:
        call = {
            "node_id": node_id,
            "role_name": role_name,
            "objective_label": objective_label,
            "objective_description": objective_description,
            "shared_context": shared_context,
            "prior_report_summary": prior_report_summary,
            "operator_guidance": operator_guidance or "",
        }
        self.calls.append(call)

        if node_id == "node_a":
            return BackendTurnResult(
                current_task_interpretation=(
                    f"Plan scoped task: {objective_label}. "
                    "Identify protagonist motivation, weakness, external goal, "
                    "internal need, and arc seed."
                ),
                turn_contribution=(
                    f"Planner handoff for {objective_label}: Node B should produce "
                    "a protagonist profile with motivation, weakness, external goal, "
                    "internal need, and arc seed."
                ),
                state_update="Scoped task planning complete.",
                handoff_to_next_node=(
                    "node_b: Produce the protagonist profile directly. "
                    "Do not write a Project Crankshaft concept brief."
                ),
                risks_uncertainties="Risk: falling back to older concept-brief context.",
                self_assessment="Planner stayed aligned to the scoped protagonist task.",
                readiness_vote="ready",
                readiness_confidence=0.95,
                readiness_reason="Planning is sufficient for production.",
            )

        if node_id == "node_b":
            return BackendTurnResult(
                current_task_interpretation=(
                    f"Produce scoped artifact for {objective_label} using node_a handoff."
                ),
                turn_contribution=(
                    "PROTAGONIST PROFILE\n"
                    "Name: Mara Venn\n"
                    "Motivation: recover the lost archive key.\n"
                    "Weakness: over-controls uncertain situations.\n"
                    "External Goal: find the archive before the rival house.\n"
                    "Internal Need: learn to trust others with partial truth.\n"
                    "Arc Seed: control gives way to chosen trust."
                ),
                state_update="Scoped protagonist profile artifact produced.",
                handoff_to_next_node=(
                    "node_c: Review the protagonist profile for alignment with the scoped task."
                ),
                risks_uncertainties="Low. Artifact directly follows the scoped task.",
                self_assessment=(
                    "Produced the requested protagonist profile, not the older concept brief."
                ),
                readiness_vote="ready",
                readiness_confidence=0.96,
                readiness_reason="Artifact is ready for review.",
            )

        return BackendTurnResult(
            current_task_interpretation=(
                f"Review scoped artifact for {objective_label}."
            ),
            turn_contribution=(
                "Reviewed the protagonist profile and confirmed it includes motivation, "
                "weakness, external goal, internal need, and arc seed."
            ),
            state_update="Scoped protagonist profile reviewed.",
            handoff_to_next_node="Operator checkpoint approval recommended.",
            risks_uncertainties="None significant.",
            self_assessment="Review stayed aligned to the scoped protagonist task.",
            readiness_vote="ready",
            readiness_confidence=0.94,
            readiness_reason="The child artifact satisfies the scoped task.",
        )


def build_parent_and_child(cycle):
    parent = create_parent_orchestration_unit(
        label="Novel Concept Parent Unit",
        parent_objective_ref="objective_write_short_fantasy_novel_concept_package",
    )

    assignment = add_child_work_assignment(
        parent,
        label="Create protagonist profile",
        objective_ref=cycle.job.local_objective_field.field_id,
        runtime_target_ref=cycle.triad.triad_id,
        instructions=(
            "Create one protagonist profile with motivation, weakness, external goal, "
            "internal need, and arc seed."
        ),
        scope_notes=(
            "This must produce a protagonist profile, "
            "not a Project Crankshaft concept brief."
        ),
    )

    return parent, assignment


def test_scoped_runtime_context_override_reaches_all_nodes() -> None:
    original_backend = agent_runtime.DEFAULT_BACKEND
    spy_backend = ScopedContextSpyBackend()
    agent_runtime.DEFAULT_BACKEND = spy_backend

    try:
        cycle = build_demo_microcycle()

        original_root_label = cycle.job.root_objective_field.label
        original_local_label = cycle.job.local_objective_field.label
        original_shared_context = cycle.job.shared_context
        original_operator_guidance = cycle.job.last_operator_guidance

        tree = build_objective_tree_from_cycle(cycle)
        topology = build_runtime_topology_from_cycle(
            cycle,
            objective_tree=tree,
        )

        parent, assignment = build_parent_and_child(cycle)

        task, result = execute_child_assignment_with_microcycle(
            parent_unit=parent,
            assignment_id=assignment.assignment_id,
            cycle=cycle,
            runtime_topology=topology,
            operator_note="Scoped context override smoke test.",
            create_checkpoint=True,
        )

        assert assignment.status == CHILD_ASSIGNMENT_STATUS_REVIEW_PENDING
        assert task.label == "Create protagonist profile"
        assert len(spy_backend.calls) == 3

        for call in spy_backend.calls:
            assert call["objective_label"] == "Create protagonist profile"
            assert "ACTIVE SCOPED RUNTIME TASK OVERRIDE" in call["shared_context"]
            assert "motivation, weakness, external goal" in call["objective_description"]
            assert "Project Crankshaft concept brief" in call["shared_context"]
            assert "do not let it override" in call["shared_context"].lower()

        

        node_b_call = spy_backend.calls[1]

        assert "Planner handoff" in node_b_call["prior_report_summary"]
        assert "protagonist profile" in node_b_call["prior_report_summary"].lower()

        new_contributions = "\n".join(
            report.turn_contribution
            for report in cycle.reports[-3:]
        )

        assert "PROTAGONIST PROFILE" in new_contributions
        assert "Mara Venn" in new_contributions
        assert "Project Crankshaft Concept Brief Project Overview" not in new_contributions

        # Confirm the live cycle job was restored after the scoped execution attempt.
        assert cycle.job.root_objective_field.label == original_root_label
        assert cycle.job.local_objective_field.label == original_local_label
        assert cycle.job.shared_context == original_shared_context
        assert cycle.job.last_operator_guidance == original_operator_guidance

        print("PASS: scoped_runtime_context_override_reaches_all_nodes")
        print(f"RuntimeTask: {task.task_id}")
        print(f"Checkpoint: {result.runtime_checkpoint_ref}")
        print()

    finally:
        agent_runtime.DEFAULT_BACKEND = original_backend


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V4.10.4.1 SCOPED RUNTIME CONTEXT OVERRIDE TESTS")
    print("=" * 80)
    print()

    test_scoped_runtime_context_override_reaches_all_nodes()

    print("=" * 80)
    print("ALL V4.10.4.1 SCOPED RUNTIME CONTEXT OVERRIDE TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()