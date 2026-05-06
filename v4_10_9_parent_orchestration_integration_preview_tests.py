from __future__ import annotations

from parent_orchestration import (
    CHILD_ASSIGNMENT_STATUS_ACTIVE,
    CHILD_ASSIGNMENT_STATUS_COMPLETE,
    CHILD_ASSIGNMENT_STATUS_READY,
    CHILD_ASSIGNMENT_STATUS_REVIEW_PENDING,
    add_child_work_assignment,
    attach_output_artifact_path_to_child_assignment,
    attach_runtime_task_ref_to_child_assignment,
    create_parent_orchestration_unit,
    record_child_result_summary,
    transition_child_assignment_status,
)

from parent_canon import (
    add_or_update_parent_canon_fact,
    build_parent_canon_context_block,
)

from parent_context_carryforward import (
    build_family_scoped_child_context_packet,
    format_family_scoped_child_context_packet,
)

from parent_dependency import (
    build_parent_dependency_plan,
    set_child_assignment_dependencies,
)

from parent_orchestration_bridge import (
    build_runtime_task_from_child_assignment,
)

from parent_synthesis import (
    build_parent_synthesis_bundle,
    build_runtime_task_from_parent_synthesis,
)


# ============================================================
# PROJECT CRANKSHAFT V4.10.9
# PARENT ORCHESTRATION INTEGRATION PREVIEW TESTS
# ============================================================
#
# Purpose:
# - Prove V4.10.5 carryforward, V4.10.6 synthesis, V4.10.7 canon,
#   and V4.10.8 dependencies work together.
#
# Boundary:
# - No UI automation.
# - No Microcycle execution.
# - No map redraw.
# - No global memory flooding.


def build_parent():
    return create_parent_orchestration_unit(
        label="Fantasy Novel Concept Package",
        parent_objective_ref="objective_fantasy_novel_concept_package",
        notes=(
            "Integration preview parent. Context should move through family-scoped "
            "carryforward, canon, dependency ordering, and parent synthesis."
        ),
    )


def add_child(parent, label: str, objective_ref: str):
    return add_child_work_assignment(
        parent,
        label=label,
        objective_ref=objective_ref,
        runtime_target_ref="triad_001",
        instructions=f"Produce child artifact for: {label}.",
        scope_notes="V4.10.9 parent orchestration integration preview.",
    )


def complete_child_with_summary(parent, assignment, *, summary_text: str):
    transition_child_assignment_status(
        parent,
        assignment.assignment_id,
        CHILD_ASSIGNMENT_STATUS_READY,
        reason="Ready for integration test completion.",
    )
    transition_child_assignment_status(
        parent,
        assignment.assignment_id,
        CHILD_ASSIGNMENT_STATUS_ACTIVE,
        reason="Active for integration test completion.",
    )
    transition_child_assignment_status(
        parent,
        assignment.assignment_id,
        CHILD_ASSIGNMENT_STATUS_REVIEW_PENDING,
        reason="Review pending for integration test completion.",
    )

    attach_runtime_task_ref_to_child_assignment(
        parent,
        assignment.assignment_id,
        runtime_task_ref=f"runtime_task_{assignment.assignment_id[-8:]}",
    )

    attach_output_artifact_path_to_child_assignment(
        parent,
        assignment.assignment_id,
        accepted_output_artifact_path=f"runtime_task_outputs/{assignment.assignment_id}.md",
    )

    transition_child_assignment_status(
        parent,
        assignment.assignment_id,
        CHILD_ASSIGNMENT_STATUS_COMPLETE,
        reason="Complete for integration test.",
    )

    return record_child_result_summary(
        parent,
        assignment.assignment_id,
        summary_text=summary_text,
        artifact_path=assignment.accepted_output_artifact_path,
        runtime_task_ref=assignment.runtime_task_ref,
        operator_decision_ref=f"operator_review_{assignment.assignment_id[-8:]}",
    )


def test_parent_orchestration_integration_preview_backend() -> None:
    parent = build_parent()

    premise = add_child(parent, "Create premise and genre definition", "objective_premise")
    protagonist = add_child(parent, "Create protagonist profile", "objective_protagonist")
    antagonist = add_child(parent, "Create antagonist profile", "objective_antagonist")
    setting = add_child(parent, "Create setting seed", "objective_setting")

    set_child_assignment_dependencies(
        parent_unit=parent,
        assignment_id=protagonist.assignment_id,
        depends_on_assignment_refs=[premise.assignment_id],
    )

    set_child_assignment_dependencies(
        parent_unit=parent,
        assignment_id=antagonist.assignment_id,
        depends_on_assignment_refs=[premise.assignment_id, protagonist.assignment_id],
    )

    set_child_assignment_dependencies(
        parent_unit=parent,
        assignment_id=setting.assignment_id,
        depends_on_assignment_refs=[premise.assignment_id],
    )

    add_or_update_parent_canon_fact(
        parent_unit=parent,
        key="project_domain",
        value="Original fantasy novel concept package",
        category="scope",
    )

    add_or_update_parent_canon_fact(
        parent_unit=parent,
        key="primary_relic",
        value="Lost Memory Key",
        category="artifact",
    )

    initial_plan = build_parent_dependency_plan(parent)

    assert initial_plan.ready_assignment_refs == [premise.assignment_id]

    complete_child_with_summary(
        parent,
        premise,
        summary_text=(
            "Accepted premise: Kaelen Vale searches for the Lost Memory Key "
            "in the archive-city of Vareth."
        ),
    )

    complete_child_with_summary(
        parent,
        protagonist,
        summary_text=(
            "Accepted protagonist: Kaelen Vale wants to restore family honor "
            "and distrusts official records."
        ),
    )

    plan_after = build_parent_dependency_plan(parent)

    assert antagonist.assignment_id in plan_after.ready_assignment_refs
    assert setting.assignment_id in plan_after.ready_assignment_refs

    context_packet = build_family_scoped_child_context_packet(
        parent_unit=parent,
        target_assignment_id=antagonist.assignment_id,
    )

    context_text = format_family_scoped_child_context_packet(context_packet)

    assert "Kaelen Vale" in context_text
    assert "Lost Memory Key" in context_text

    canon_context = build_parent_canon_context_block(parent_unit=parent)

    assert "project_domain: Original fantasy novel concept package" in canon_context
    assert "primary_relic: Lost Memory Key" in canon_context

    antagonist_task, antagonist_bridge_result = build_runtime_task_from_child_assignment(
        parent_unit=parent,
        assignment_id=antagonist.assignment_id,
        runtime_topology=None,
    )

    assert "FAMILY-SCOPED ACCEPTED CHILD CONTEXT CARRYFORWARD" in antagonist_task.instructions
    assert "FAMILY-SCOPED PARENT CANON CONTEXT" in antagonist_task.instructions
    assert "Kaelen Vale" in antagonist_task.instructions
    assert "Lost Memory Key" in antagonist_task.instructions

    complete_child_with_summary(
        parent,
        antagonist,
        summary_text=(
            "Accepted antagonist: Lord Veydris Mournshroud hoards truth "
            "to protect House Mourn."
        ),
    )

    synthesis_bundle = build_parent_synthesis_bundle(
        parent_unit=parent,
        synthesis_goal="Synthesize accepted children into a parent-level concept package.",
    )

    assert len(synthesis_bundle.source_items) == 3
    assert "PARENT CANON STATE" in synthesis_bundle.parent_canon_context
    assert "Lost Memory Key" in synthesis_bundle.parent_canon_context

    synthesis_task, synthesis_result = build_runtime_task_from_parent_synthesis(
        parent_unit=parent,
        runtime_target_ref="triad_001",
        runtime_topology=None,
    )

    assert synthesis_task.task_id
    assert synthesis_result.source_child_count == 3
    assert "PARENT SYNTHESIS RUNTIME TASK" in synthesis_task.instructions
    assert "Kaelen Vale" in synthesis_task.instructions
    assert "Lord Veydris Mournshroud" in synthesis_task.instructions
    assert "Lost Memory Key" in synthesis_task.instructions

    print("PASS: parent_orchestration_integration_preview_backend")
    print(f"Antagonist task: {antagonist_task.task_id}")
    print(f"Synthesis task: {synthesis_task.task_id}")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V4.10.9 PARENT ORCHESTRATION INTEGRATION PREVIEW TESTS")
    print("=" * 80)
    print()

    test_parent_orchestration_integration_preview_backend()

    print("=" * 80)
    print("ALL V4.10.9 PARENT ORCHESTRATION INTEGRATION PREVIEW TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()