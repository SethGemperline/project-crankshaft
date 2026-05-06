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
    validate_parent_orchestration_unit,
)

from parent_synthesis import (
    build_parent_synthesis_bundle,
    build_parent_synthesis_runtime_task_instructions,
    build_runtime_task_from_parent_synthesis,
    format_parent_synthesis_bundle,
    format_parent_synthesis_runtime_task_build_result,
    validate_parent_synthesis_bundle,
)

from runtime_task import (
    RUNTIME_TASK_STATE_IDLE,
    validate_runtime_task,
)

from runtime_topology import (
    RUNTIME_TRIAD_STATUS_ACTIVE,
    make_runtime_topology,
)


# ============================================================
# PROJECT CRANKSHAFT V4.10.6
# PARENT SYNTHESIS RUNTIME TASK SMOKE TESTS
# ============================================================
#
# Purpose:
# - Prove a parent can gather completed child summaries.
# - Prove incomplete children are not included in synthesis.
# - Prove raw artifact bodies are not loaded.
# - Prove a parent synthesis RuntimeTask can be created.
# - Prove the task preserves parent/child provenance metadata.
#
# Boundary:
# - No Microcycle execution yet.
# - No UI wiring.
# - No map redraw.
# - No global context flooding.


def build_sample_topology():
    topology = make_runtime_topology(label="V4.10.6 Parent Synthesis Test Topology")

    topology.add_agent_node(
        node_ref="node_a",
        label="Agent A",
        role_name="Planner / Interpreter",
    )
    topology.add_agent_node(
        node_ref="node_b",
        label="Agent B",
        role_name="Producer / Builder",
    )
    topology.add_agent_node(
        node_ref="node_c",
        label="Agent C",
        role_name="Reviewer / Verifier",
    )

    topology.register_triad_cell(
        triad_ref="triad_001",
        label="Worker Triad 1",
        agent_node_refs=["node_a", "node_b", "node_c"],
        assigned_objective_node_id="objective_parent_synthesis",
        status=RUNTIME_TRIAD_STATUS_ACTIVE,
        purpose="Current live worker triad target for parent synthesis.",
    )

    return topology


def build_parent():
    return create_parent_orchestration_unit(
        label="Fantasy Novel Concept Package",
        parent_objective_ref="objective_fantasy_novel_concept_package",
        notes=(
            "Create an original fantasy novel concept package using accepted child outputs. "
            "Normalize continuity and produce a parent-level artifact."
        ),
    )


def add_child(parent, label: str, objective_ref: str):
    return add_child_work_assignment(
        parent,
        label=label,
        objective_ref=objective_ref,
        runtime_target_ref="triad_001",
        instructions=f"Produce child artifact for: {label}.",
        scope_notes="V4.10.6 parent synthesis test child.",
    )


def complete_child_with_summary(
    parent,
    assignment,
    *,
    summary_text: str,
    artifact_path: str,
):
    transition_child_assignment_status(
        parent,
        assignment.assignment_id,
        CHILD_ASSIGNMENT_STATUS_READY,
        reason="Ready for parent synthesis test completion.",
    )
    transition_child_assignment_status(
        parent,
        assignment.assignment_id,
        CHILD_ASSIGNMENT_STATUS_ACTIVE,
        reason="Active for parent synthesis test completion.",
    )
    transition_child_assignment_status(
        parent,
        assignment.assignment_id,
        CHILD_ASSIGNMENT_STATUS_REVIEW_PENDING,
        reason="Review pending for parent synthesis test completion.",
    )

    attach_runtime_task_ref_to_child_assignment(
        parent,
        assignment.assignment_id,
        runtime_task_ref=f"runtime_task_{assignment.assignment_id[-8:]}",
    )

    attach_output_artifact_path_to_child_assignment(
        parent,
        assignment.assignment_id,
        accepted_output_artifact_path=artifact_path,
    )

    transition_child_assignment_status(
        parent,
        assignment.assignment_id,
        CHILD_ASSIGNMENT_STATUS_COMPLETE,
        reason="Complete for parent synthesis summary.",
    )

    return record_child_result_summary(
        parent,
        assignment.assignment_id,
        summary_text=summary_text,
        artifact_path=artifact_path,
        runtime_task_ref=assignment.runtime_task_ref,
        operator_decision_ref=f"operator_review_{assignment.assignment_id[-8:]}",
    )


def build_parent_with_completed_children():
    parent = build_parent()

    premise = add_child(
        parent,
        "Create premise and genre definition",
        "objective_premise_genre",
    )
    protagonist = add_child(
        parent,
        "Create protagonist profile",
        "objective_protagonist_profile",
    )
    antagonist = add_child(
        parent,
        "Create antagonist profile",
        "objective_antagonist_profile",
    )
    setting = add_child(
        parent,
        "Create setting seed",
        "objective_setting_seed",
    )
    act_structure = add_child(
        parent,
        "Create act structure",
        "objective_act_structure",
    )

    complete_child_with_summary(
        parent,
        premise,
        summary_text=(
            "Premise canon: young archivist Kaelen Vale searches for the Lost Memory Key "
            "inside the archive-city of Vareth."
        ),
        artifact_path="runtime_task_outputs/premise.md",
    )

    complete_child_with_summary(
        parent,
        protagonist,
        summary_text=(
            "Protagonist canon: Kaelen Vale wants to restore his family honor and "
            "learn whether official records have been corrupted."
        ),
        artifact_path="runtime_task_outputs/protagonist.md",
    )

    complete_child_with_summary(
        parent,
        antagonist,
        summary_text=(
            "Antagonist canon: Lord Veydris Mournshroud hoards truth to protect "
            "House Mourn from exposure."
        ),
        artifact_path="runtime_task_outputs/antagonist.md",
    )

    complete_child_with_summary(
        parent,
        setting,
        summary_text=(
            "Setting canon: Vareth contains the Grand Archive, the Vault of Memory, "
            "and Echo-memory fragments."
        ),
        artifact_path="runtime_task_outputs/setting.md",
    )

    # Leave act structure incomplete on purpose.
    transition_child_assignment_status(
        parent,
        act_structure.assignment_id,
        CHILD_ASSIGNMENT_STATUS_READY,
        reason="Ready but not complete.",
    )

    return parent, {
        "premise": premise,
        "protagonist": protagonist,
        "antagonist": antagonist,
        "setting": setting,
        "act_structure": act_structure,
    }


def assert_parent_valid(parent, label: str) -> None:
    result = validate_parent_orchestration_unit(parent)

    assert result.is_valid, (
        f"{label}: expected valid parent, warnings={result.warning_flags}"
    )

    print(f"PASS: {label}")


def test_parent_synthesis_bundle_includes_completed_children_only() -> None:
    parent, children = build_parent_with_completed_children()

    bundle = build_parent_synthesis_bundle(
        parent_unit=parent,
        synthesis_goal=(
            "Create a normalized fantasy novel concept package from accepted children."
        ),
    )

    assert bundle.parent_unit_ref == parent.parent_unit_id
    assert bundle.parent_objective_ref == parent.parent_objective_ref
    assert len(bundle.source_items) == 4

    text = format_parent_synthesis_bundle(bundle)

    assert "Kaelen Vale" in text
    assert "Lord Veydris Mournshroud" in text
    assert "Vareth" in text
    assert "Create act structure" not in text

    warnings = validate_parent_synthesis_bundle(
        bundle=bundle,
        parent_unit=parent,
    )

    assert warnings == []

    assert_parent_valid(parent, "parent_synthesis_bundle_includes_completed_children_only")

    print("PASS: parent_synthesis_bundle_includes_completed_children_only")
    print(text)
    print()


def test_parent_synthesis_bundle_does_not_load_raw_artifacts() -> None:
    parent, children = build_parent_with_completed_children()

    bundle = build_parent_synthesis_bundle(parent_unit=parent)
    text = format_parent_synthesis_bundle(bundle)

    assert "runtime_task_outputs/premise.md" in text
    assert "full artifact body" not in text.lower()

    for item in bundle.source_items:
        assert item.metadata["raw_artifact_body_loaded"] is False

    print("PASS: parent_synthesis_bundle_does_not_load_raw_artifacts")
    print(text)
    print()


def test_parent_synthesis_instructions_are_parent_level_not_pasteup() -> None:
    parent, children = build_parent_with_completed_children()

    bundle = build_parent_synthesis_bundle(parent_unit=parent)
    instructions = build_parent_synthesis_runtime_task_instructions(bundle)

    assert "PARENT SYNTHESIS RUNTIME TASK" in instructions
    assert "Do not simply concatenate child outputs." in instructions
    assert "Normalize contradictions" in instructions
    assert "Kaelen Vale" in instructions
    assert "Lord Veydris Mournshroud" in instructions
    assert "Vareth" in instructions

    print("PASS: parent_synthesis_instructions_are_parent_level_not_pasteup")
    print(instructions)
    print()


def test_build_parent_synthesis_runtime_task() -> None:
    topology = build_sample_topology()
    parent, children = build_parent_with_completed_children()

    task, result = build_runtime_task_from_parent_synthesis(
        parent_unit=parent,
        runtime_target_ref="triad_001",
        runtime_topology=topology,
        synthesis_goal="Create the parent-level fantasy novel concept package.",
    )

    assert task.task_id
    assert task.state == RUNTIME_TASK_STATE_IDLE
    assert task.label == "Synthesize parent artifact: Fantasy Novel Concept Package"
    assert task.runtime_target_ref == "triad_001"
    assert task.objective_ref == parent.parent_objective_ref
    assert task.created_by == "parent_synthesis"

    assert "PARENT SYNTHESIS RUNTIME TASK" in task.instructions
    assert "Kaelen Vale" in task.instructions
    assert "Lord Veydris Mournshroud" in task.instructions
    assert "Vareth" in task.instructions

    assert task.metadata["parent_unit_ref"] == parent.parent_unit_id
    assert task.metadata["parent_synthesis_bundle_ref"] == result.bundle_ref
    assert task.metadata["parent_synthesis_source_child_count"] == 4
    assert len(task.metadata["parent_synthesis_result_summary_refs"]) == 4
    assert len(task.metadata["parent_synthesis_artifact_paths"]) == 4

    assert parent.metadata["latest_parent_synthesis_task_ref"] == task.task_id
    assert parent.metadata["latest_parent_synthesis_bundle_ref"] == result.bundle_ref
    assert parent.metadata["latest_parent_synthesis_source_child_count"] == 4

    task_validation = validate_runtime_task(
        task,
        runtime_topology=topology,
    )

    assert task_validation.is_valid
    assert result.task_validation_valid

    print("PASS: build_parent_synthesis_runtime_task")
    print(format_parent_synthesis_runtime_task_build_result(result))
    print()


def test_parent_synthesis_rejects_no_completed_children() -> None:
    parent = build_parent()

    add_child(
        parent,
        "Create premise and genre definition",
        "objective_premise_genre",
    )

    try:
        build_runtime_task_from_parent_synthesis(
            parent_unit=parent,
            runtime_target_ref="triad_001",
            runtime_topology=None,
        )
    except ValueError as exc:
        assert "without completed child summaries" in str(exc)
        print("PASS: parent_synthesis_rejects_no_completed_children")
        print(str(exc))
        print()
        return

    raise AssertionError("Expected parent synthesis with no completed children to fail.")


def test_parent_synthesis_rejects_invalid_runtime_target_when_validated() -> None:
    topology = build_sample_topology()
    parent, children = build_parent_with_completed_children()

    try:
        build_runtime_task_from_parent_synthesis(
            parent_unit=parent,
            runtime_target_ref="missing_triad",
            runtime_topology=topology,
        )
    except ValueError as exc:
        assert "failed validation" in str(exc)
        print("PASS: parent_synthesis_rejects_invalid_runtime_target_when_validated")
        print(str(exc))
        print()
        return

    raise AssertionError("Expected invalid parent synthesis runtime target to fail.")


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V4.10.6 PARENT SYNTHESIS RUNTIME TASK SMOKE TESTS")
    print("=" * 80)
    print()

    test_parent_synthesis_bundle_includes_completed_children_only()
    test_parent_synthesis_bundle_does_not_load_raw_artifacts()
    test_parent_synthesis_instructions_are_parent_level_not_pasteup()
    test_build_parent_synthesis_runtime_task()
    test_parent_synthesis_rejects_no_completed_children()
    test_parent_synthesis_rejects_invalid_runtime_target_when_validated()

    print("=" * 80)
    print("ALL V4.10.6 PARENT SYNTHESIS RUNTIME TASK TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()