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

from parent_context_carryforward import (
    build_family_scoped_child_context_packet,
    format_family_scoped_child_context_packet,
    validate_family_scoped_context_packet,
)

from parent_orchestration_bridge import (
    build_runtime_task_from_child_assignment,
)


# ============================================================
# PROJECT CRANKSHAFT V4.10.5
# FAMILY-SCOPED CHILD CONTEXT CARRYFORWARD SMOKE TESTS
# ============================================================
#
# Purpose:
# - Prove completed child summaries carry forward to sibling child assignments.
# - Prove carryforward stays inside the same parent family.
# - Prove raw artifact bodies are not loaded into context.
# - Prove RuntimeTask instructions receive bounded family-scoped context.
#
# Boundary:
# - No Microcycle execution.
# - No UI wiring.
# - No map redraw.
# - No global memory flooding.
# - No unrelated branch context sharing.


def build_parent(label: str):
    return create_parent_orchestration_unit(
        label=label,
        parent_objective_ref=f"objective_{label.lower().replace(' ', '_')}",
        notes=(
            f"{label} parent context. Context should be shared only among this "
            "parent's own children unless explicitly rolled upward later."
        ),
    )


def add_child(parent, label: str, objective_ref: str):
    return add_child_work_assignment(
        parent,
        label=label,
        objective_ref=objective_ref,
        runtime_target_ref="triad_001",
        instructions=f"Produce child artifact for: {label}.",
        scope_notes="V4.10.5 family-scoped carryforward test.",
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
        reason="Ready for test completion.",
    )
    transition_child_assignment_status(
        parent,
        assignment.assignment_id,
        CHILD_ASSIGNMENT_STATUS_ACTIVE,
        reason="Active for test completion.",
    )
    transition_child_assignment_status(
        parent,
        assignment.assignment_id,
        CHILD_ASSIGNMENT_STATUS_REVIEW_PENDING,
        reason="Review pending for test completion.",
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
        reason="Complete for test summary.",
    )

    return record_child_result_summary(
        parent,
        assignment.assignment_id,
        summary_text=summary_text,
        artifact_path=artifact_path,
        runtime_task_ref=assignment.runtime_task_ref,
        operator_decision_ref=f"operator_review_{assignment.assignment_id[-8:]}",
    )


def assert_parent_valid(parent, label: str) -> None:
    result = validate_parent_orchestration_unit(parent)

    assert result.is_valid, (
        f"{label}: expected valid parent, warnings={result.warning_flags}"
    )

    print(f"PASS: {label}")


def test_packet_includes_completed_sibling_summary() -> None:
    parent = build_parent("Character Creation")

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

    summary = complete_child_with_summary(
        parent,
        protagonist,
        summary_text=(
            "Accepted protagonist canon: Kaelen Vale seeks the Lost Memory Key "
            "to restore his family honor."
        ),
        artifact_path="runtime_task_outputs/protagonist.md",
    )

    packet = build_family_scoped_child_context_packet(
        parent_unit=parent,
        target_assignment_id=antagonist.assignment_id,
    )

    assert packet.parent_unit_ref == parent.parent_unit_id
    assert packet.target_assignment_ref == antagonist.assignment_id
    assert len(packet.context_items) == 1
    assert packet.context_items[0].result_summary_ref == summary.result_summary_id
    assert "Kaelen Vale" in packet.context_items[0].summary_text
    assert "Lost Memory Key" in packet.context_items[0].summary_text

    warnings = validate_family_scoped_context_packet(
        packet=packet,
        parent_unit=parent,
    )

    assert warnings == []

    print("PASS: packet_includes_completed_sibling_summary")
    print(format_family_scoped_child_context_packet(packet))
    print()

    assert_parent_valid(parent, "packet_includes_completed_sibling_summary parent")


def test_packet_does_not_cross_parent_boundaries() -> None:
    character_parent = build_parent("Character Creation")
    world_parent = build_parent("World Building")

    protagonist = add_child(
        character_parent,
        "Create protagonist profile",
        "objective_protagonist_profile",
    )
    antagonist = add_child(
        character_parent,
        "Create antagonist profile",
        "objective_antagonist_profile",
    )

    setting = add_child(
        world_parent,
        "Create forbidden city setting",
        "objective_forbidden_city_setting",
    )

    complete_child_with_summary(
        character_parent,
        protagonist,
        summary_text="Character family context: Kaelen Vale is the protagonist.",
        artifact_path="runtime_task_outputs/protagonist.md",
    )

    complete_child_with_summary(
        world_parent,
        setting,
        summary_text=(
            "WORLD PARENT ONLY — SHOULD_NOT_LEAK_TO_CHARACTER_PARENT. "
            "This belongs to a different parent branch."
        ),
        artifact_path="runtime_task_outputs/world_setting.md",
    )

    packet = build_family_scoped_child_context_packet(
        parent_unit=character_parent,
        target_assignment_id=antagonist.assignment_id,
    )

    text = format_family_scoped_child_context_packet(packet)

    assert "Kaelen Vale" in text
    assert "SHOULD_NOT_LEAK_TO_CHARACTER_PARENT" not in text
    assert "World Building" not in text
    assert len(packet.context_items) == 1

    warnings = validate_family_scoped_context_packet(
        packet=packet,
        parent_unit=character_parent,
    )

    assert warnings == []

    print("PASS: packet_does_not_cross_parent_boundaries")
    print(text)
    print()


def test_packet_does_not_load_raw_artifact_body() -> None:
    parent = build_parent("Character Creation")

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

    complete_child_with_summary(
        parent,
        protagonist,
        summary_text="Accepted compact summary only: Kaelen Vale protagonist.",
        artifact_path=(
            "runtime_task_outputs/protagonist_contains_RAW_ARTIFACT_BODY_MARKER.md"
        ),
    )

    packet = build_family_scoped_child_context_packet(
        parent_unit=parent,
        target_assignment_id=antagonist.assignment_id,
    )

    text = format_family_scoped_child_context_packet(packet)

    assert "Accepted compact summary only" in text
    assert "RAW_ARTIFACT_BODY_MARKER" in text  # path may contain marker
    assert "full artifact body contents" not in text.lower()

    for item in packet.context_items:
        assert item.metadata["raw_artifact_body_loaded"] is False

    print("PASS: packet_does_not_load_raw_artifact_body")
    print(text)
    print()


def test_empty_packet_is_safe_for_first_child() -> None:
    parent = build_parent("Character Creation")

    protagonist = add_child(
        parent,
        "Create protagonist profile",
        "objective_protagonist_profile",
    )

    packet = build_family_scoped_child_context_packet(
        parent_unit=parent,
        target_assignment_id=protagonist.assignment_id,
    )

    text = format_family_scoped_child_context_packet(packet)

    assert len(packet.context_items) == 0
    assert "No accepted sibling context is available yet." in text

    warnings = validate_family_scoped_context_packet(
        packet=packet,
        parent_unit=parent,
    )

    assert warnings == []

    print("PASS: empty_packet_is_safe_for_first_child")
    print(text)
    print()


def test_runtime_task_instructions_include_family_context() -> None:
    parent = build_parent("Character Creation")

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

    summary = complete_child_with_summary(
        parent,
        protagonist,
        summary_text=(
            "Accepted protagonist canon: Kaelen Vale seeks the Lost Memory Key "
            "and distrusts official records."
        ),
        artifact_path="runtime_task_outputs/protagonist.md",
    )

    task, bridge_result = build_runtime_task_from_child_assignment(
        parent_unit=parent,
        assignment_id=antagonist.assignment_id,
        runtime_topology=None,
    )

    assert "FAMILY-SCOPED ACCEPTED CHILD CONTEXT CARRYFORWARD" in task.instructions
    assert "Kaelen Vale" in task.instructions
    assert "Lost Memory Key" in task.instructions
    assert task.metadata["family_scoped_context_summary_count"] == 1
    assert task.metadata["family_scoped_context_summary_refs"] == [
        summary.result_summary_id
    ]

    print("PASS: runtime_task_instructions_include_family_context")
    print(task.instructions)
    print()


def test_runtime_task_first_child_has_empty_family_context() -> None:
    parent = build_parent("Character Creation")

    protagonist = add_child(
        parent,
        "Create protagonist profile",
        "objective_protagonist_profile",
    )

    task, bridge_result = build_runtime_task_from_child_assignment(
        parent_unit=parent,
        assignment_id=protagonist.assignment_id,
        runtime_topology=None,
    )

    assert "FAMILY-SCOPED ACCEPTED CHILD CONTEXT CARRYFORWARD" in task.instructions
    assert "No accepted sibling context is available yet." in task.instructions
    assert task.metadata["family_scoped_context_summary_count"] == 0
    assert task.metadata["family_scoped_context_summary_refs"] == []

    print("PASS: runtime_task_first_child_has_empty_family_context")
    print(task.instructions)
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V4.10.5 FAMILY-SCOPED CHILD CONTEXT CARRYFORWARD SMOKE TESTS")
    print("=" * 80)
    print()

    test_packet_includes_completed_sibling_summary()
    test_packet_does_not_cross_parent_boundaries()
    test_packet_does_not_load_raw_artifact_body()
    test_empty_packet_is_safe_for_first_child()
    test_runtime_task_instructions_include_family_context()
    test_runtime_task_first_child_has_empty_family_context()

    print("=" * 80)
    print("ALL V4.10.5 FAMILY-SCOPED CHILD CONTEXT CARRYFORWARD TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()