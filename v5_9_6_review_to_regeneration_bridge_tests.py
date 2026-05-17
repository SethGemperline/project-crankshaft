from __future__ import annotations

import copy
import inspect
import json
from types import SimpleNamespace

from objective_tree_demo_templates import build_default_novel_objective_tree

from upward_synthesis import (
    CHILD_OUTPUT_ACCEPTANCE_STATUS_GENERATED,
    PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_REVISION_REQUESTED,
    PARENT_SYNTHESIS_REVIEW_TO_REGENERATION_BRIDGE_VERSION,
    ParentSynthesisArtifact,
    ParentSynthesisReviewCaptureResult,
    build_parent_synthesis_review_items_from_artifact,
    build_regeneration_feedback_from_review_item,
    first_revision_requested_review_item_for_child,
    format_parent_synthesis_review_item_regeneration_feedback,
    update_parent_synthesis_review_capture_item_status,
)

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.9.6
# REVIEW-TO-REVISION / REGENERATION BRIDGE TESTS
# ============================================================
#
# Purpose:
# - Convert revision-requested review items into targeted regeneration notes.
# - Require operator-selected child branch.
# - Preserve operator control: loading feedback does not regenerate automatically.
#
# Boundary:
# - Bridge only.
# - No automatic regeneration.
# - No automatic branch selection.
# - No automatic review resolution.
# - No automatic revision loop.
# - No root synthesis.
# - No ObjectiveTree shape mutation.
# - No ParentOrchestrationUnit creation.
# - No ChildWorkAssignment creation.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No execution.
# - No artifact attachment.
# - No upward-source metadata write.
# - No Judgment routing.
# - No global memory flooding.


class FakeStatusVar:
    def __init__(self):
        self.value = ""

    def set(self, value):
        self.value = value


def find_node_by_label(tree, label: str):
    matches = [
        node
        for node in tree.nodes_by_id.values()
        if node.label == label
    ]

    assert matches, f"Missing node label: {label}"
    return matches[0]


def build_review_artifact() -> ParentSynthesisArtifact:
    return ParentSynthesisArtifact(
        artifact_id="parent_synthesis_artifact_review_to_regen_fixture",
        owner_objective_node_id="objective_node_character_system",
        artifact_type="Character System Synthesis Package",
        title="Character System — Review to Regeneration Fixture",
        integrated_summary="Fixture artifact for review-to-regeneration bridge.",
        accepted_facts=[],
        resolved_conflicts=[],
        unresolved_questions=[
            "Protagonist: Make Mara's wound more directly connected to the antagonist.",
            "Antagonist / Opposition: Clarify how the antagonist pressures Mara.",
        ],
        revision_requests=[
            "Supporting Cast: Give the mentor a concrete lesson to teach.",
        ],
        recommended_next_actions=[
            "Review the draft parent synthesis artifact.",
        ],
        source_child_packet_refs=[
            "upward_packet_protagonist",
            "upward_packet_antagonist",
            "upward_packet_supporting_cast",
        ],
    )


def build_capture_result_with_revision_requested_protagonist() -> ParentSynthesisReviewCaptureResult:
    artifact = build_review_artifact()
    review_items = build_parent_synthesis_review_items_from_artifact(artifact)

    result = ParentSynthesisReviewCaptureResult(
        captured=True,
        message="Captured review items for review-to-regeneration fixture.",
        objective_node_id=artifact.owner_objective_node_id,
        objective_node_label="Character System",
        artifact_id=artifact.artifact_id,
        operator_capture_ref="operator_capture_review_to_regen_fixture",
        review_item_count=len(review_items),
        open_item_count=len(review_items),
        review_items=review_items,
        warning_flags=[],
        blocking_flags=[],
        captured_at="2026-05-17T06:00:00+00:00",
    )

    protagonist_item = [
        item
        for item in result.review_items
        if item.prompt.startswith("Protagonist:")
    ][0]

    return update_parent_synthesis_review_capture_item_status(
        result,
        review_item_id=protagonist_item.review_item_id,
        new_status=PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_REVISION_REQUESTED,
        operator_status_ref="operator_status_revision_requested_protagonist_v5_9_6",
        reason="Operator wants this review item used as regeneration feedback.",
    )


def make_shell_stub(*, tree, selected_objective_node_id, result, provider=None):
    shell = SimpleNamespace(
        objective_tree_state=tree,
        selected_objective_node_id=selected_objective_node_id,
        latest_parent_synthesis_review_capture_result=result,
        latest_parent_synthesis_review_capture_message=result.message,
        latest_parent_synthesis_review_status_message=result.message,
        latest_review_item_regeneration_feedback=None,
        latest_review_item_regeneration_feedback_message=(
            "No review item has been converted into child-output regeneration feedback yet."
        ),
        latest_child_output_regeneration_operator_notes="",
        latest_child_output_regeneration_message=(
            "No child output regeneration has been requested yet."
        ),
        latest_child_output_regeneration_count=0,
        latest_child_output_source=None,
        latest_child_output_generation_message=(
            "No child output has been generated yet."
        ),
        latest_child_output_generation_raw_text="",
        latest_child_output_prompt_context=None,
        latest_child_output_quality_validation_result=None,
        latest_child_output_quality_validation_message=(
            "No child output quality validation has been performed yet."
        ),
        latest_child_output_review_message=(
            "No child output has been reviewed yet."
        ),
        latest_child_output_upward_source_bridge_result=None,
        latest_child_output_upward_source_bridge_message=(
            "No accepted child output has been bridged into upward-source metadata yet."
        ),
        child_output_generation_provider=provider,
        ai_decomposition_response_provider=None,
        child_output_review_window=None,
        child_output_review_text=None,
        parent_synthesis_packet_preview_window=None,
        parent_synthesis_packet_preview_text=None,
        objective_tree_selected_detail_text=None,
        objective_tree_workflow_state_text=None,
        drawer_lines=[],
        status_var=FakeStatusVar(),
    )

    def _append_drawer_line(message):
        shell.drawer_lines.append(message)

    shell._append_drawer_line = _append_drawer_line

    return shell


def fake_regeneration_provider(prompt: str, schema: dict) -> str:
    assert "PROJECT CRANKSHAFT V5.9.4" in prompt
    assert "OPERATOR REGENERATION NOTES" in prompt
    assert "Review item targeted for regeneration" in prompt
    assert "Make Mara's wound more directly connected to the antagonist" in prompt
    assert "Target child: Protagonist" in prompt

    return json.dumps(
        {
            "objective_answered": (
                "Regenerate the Protagonist child objective using review-item feedback."
            ),
            "generated_content": (
                "Mara's wound now comes from discovering that the antagonist faction "
                "used her brother as bait. This directly connects her protagonist arc "
                "to opposition pressure and gives Character System a stronger emotional conflict."
            ),
            "parent_ready_summary": (
                "For Character System synthesis, regenerated Mara now links her wound "
                "directly to antagonist pressure and strengthens the protagonist-opposition axis."
            ),
            "key_decisions": [
                "Mara's wound is tied directly to antagonist faction manipulation.",
            ],
            "assumptions": [
                "The antagonist faction can plausibly use family pressure as leverage.",
            ],
            "open_questions": [
                "How early should Mara learn the antagonist faction used her brother?",
            ],
            "conflicts_or_risks": [
                "Risk: stronger antagonist linkage may require plot revisions.",
            ],
            "reusable_context": [
                "Carry the protagonist-opposition wound into parent Character System synthesis.",
            ],
            "provider_run_ref": "fake_provider_run_review_to_regen_v5_9_6",
            "generation_prompt_ref": "fake_prompt_review_to_regen_v5_9_6",
        }
    )


def test_review_to_regeneration_bridge_version_exists() -> None:
    assert (
        PARENT_SYNTHESIS_REVIEW_TO_REGENERATION_BRIDGE_VERSION
        == "v5_9_6_review_to_revision_regeneration_bridge"
    )

    print("PASS: review_to_regeneration_bridge_version_exists")
    print()


def test_build_regeneration_feedback_from_revision_requested_review_item() -> None:
    result = build_capture_result_with_revision_requested_protagonist()
    item = first_revision_requested_review_item_for_child(
        result,
        child_label="Protagonist",
    )

    assert item is not None

    feedback = build_regeneration_feedback_from_review_item(
        item,
        target_child_label="Protagonist",
        operator_bridge_ref="operator_review_to_regen_protagonist",
        created_at="2026-05-17T06:05:00+00:00",
    )

    assert not feedback.blocking_flags
    assert feedback.review_item_id == item.review_item_id
    assert feedback.review_item_status == "revision_requested"
    assert feedback.target_child_label == "Protagonist"
    assert "Review item targeted for regeneration" in feedback.regeneration_notes
    assert "Make Mara's wound more directly connected" in feedback.regeneration_notes
    assert "Regenerate the selected child output" in feedback.regeneration_notes

    text = format_parent_synthesis_review_item_regeneration_feedback(feedback)

    assert "REVIEW ITEM → REGENERATION FEEDBACK" in text
    assert "Feedback Built: True" in text
    assert "Target Child: Protagonist" in text
    assert "Regeneration Notes:" in text

    print("PASS: build_regeneration_feedback_from_revision_requested_review_item")
    print()


def test_feedback_blocks_non_revision_requested_review_item() -> None:
    artifact = build_review_artifact()
    item = build_parent_synthesis_review_items_from_artifact(artifact)[0]

    feedback = build_regeneration_feedback_from_review_item(
        item,
        target_child_label="Protagonist",
        operator_bridge_ref="operator_review_to_regen_blocked",
    )

    assert "review_item_not_revision_requested" in feedback.blocking_flags

    print("PASS: feedback_blocks_non_revision_requested_review_item")
    print()


def test_feedback_requires_selected_child_match() -> None:
    result = build_capture_result_with_revision_requested_protagonist()
    item = first_revision_requested_review_item_for_child(
        result,
        child_label="Protagonist",
    )

    feedback = build_regeneration_feedback_from_review_item(
        item,
        target_child_label="Supporting Cast",
        operator_bridge_ref="operator_review_to_regen_wrong_child",
    )

    assert "review_item_does_not_target_selected_child" in feedback.blocking_flags

    print("PASS: feedback_requires_selected_child_match")
    print()


def test_ui_loads_review_feedback_as_regeneration_notes_without_regeneration() -> None:
    tree = build_default_novel_objective_tree()
    protagonist = find_node_by_label(tree, "Protagonist")
    result = build_capture_result_with_revision_requested_protagonist()
    tree_before = copy.deepcopy(tree.to_dict())

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=protagonist.objective_node_id,
        result=result,
    )

    ok = CrankshaftUIShell._main_workflow_load_review_feedback_for_selected_child_regeneration(
        shell
    )

    assert ok is True
    assert shell.latest_review_item_regeneration_feedback is not None
    assert shell.latest_child_output_regeneration_operator_notes
    assert "Make Mara's wound more directly connected" in (
        shell.latest_child_output_regeneration_operator_notes
    )
    assert "Review feedback loaded for regeneration." in shell.status_var.value

    # Loading feedback does not run generation by itself.
    assert shell.latest_child_output_source is None

    # No ObjectiveTree mutation.
    assert tree.to_dict() == tree_before

    print("PASS: ui_loads_review_feedback_as_regeneration_notes_without_regeneration")
    print()


def test_ui_does_not_autoselect_wrong_branch() -> None:
    tree = build_default_novel_objective_tree()
    supporting_cast = find_node_by_label(tree, "Supporting Cast")
    result = build_capture_result_with_revision_requested_protagonist()

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=supporting_cast.objective_node_id,
        result=result,
    )

    ok = CrankshaftUIShell._main_workflow_load_review_feedback_for_selected_child_regeneration(
        shell
    )

    assert ok is False
    assert shell.latest_review_item_regeneration_feedback is None
    assert "no revision-requested review item targets selected child Supporting Cast" in (
        shell.latest_review_item_regeneration_feedback_message
    )
    assert shell.latest_child_output_regeneration_operator_notes == ""

    print("PASS: ui_does_not_autoselect_wrong_branch")
    print()


def test_loaded_feedback_can_drive_manual_regeneration_after_operator_action() -> None:
    tree = build_default_novel_objective_tree()
    protagonist = find_node_by_label(tree, "Protagonist")
    result = build_capture_result_with_revision_requested_protagonist()

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=protagonist.objective_node_id,
        result=result,
        provider=fake_regeneration_provider,
    )

    loaded = CrankshaftUIShell._main_workflow_load_review_feedback_for_selected_child_regeneration(
        shell
    )
    assert loaded is True

    regenerated = CrankshaftUIShell._main_workflow_regenerate_child_output_with_operator_notes(
        shell
    )

    assert regenerated is True
    assert shell.latest_child_output_source is not None
    assert shell.latest_child_output_source.acceptance_status == (
        CHILD_OUTPUT_ACCEPTANCE_STATUS_GENERATED
    )
    assert "antagonist faction" in shell.latest_child_output_source.generated_content
    assert "fake_provider_run_review_to_regen_v5_9_6" == (
        shell.latest_child_output_source.provider_run_ref
    )

    print("PASS: loaded_feedback_can_drive_manual_regeneration_after_operator_action")
    print()


def test_review_feedback_button_and_status_sources_are_exposed() -> None:
    right_panel_source = inspect.getsource(CrankshaftUIShell._build_right_panels)
    preview_source = inspect.getsource(
        CrankshaftUIShell._format_parent_synthesis_packet_preview_window_content
    )
    regeneration_status_source = inspect.getsource(
        CrankshaftUIShell._format_child_output_regeneration_status
    )

    assert 'text="Load Review Feedback"' in right_panel_source
    assert (
        "command=self._main_workflow_load_review_feedback_for_selected_child_regeneration"
        in right_panel_source
    )
    assert "REVIEW → REGENERATION FEEDBACK MESSAGE" in preview_source
    assert "_format_review_item_regeneration_feedback_status" in regeneration_status_source

    print("PASS: review_feedback_button_and_status_sources_are_exposed")
    print()


def test_v5_9_6_preserves_bridge_only_boundary() -> None:
    methods = [
        build_regeneration_feedback_from_review_item,
        first_revision_requested_review_item_for_child,
        format_parent_synthesis_review_item_regeneration_feedback,
        CrankshaftUIShell.load_review_feedback_for_selected_child_regeneration,
        CrankshaftUIShell._main_workflow_load_review_feedback_for_selected_child_regeneration,
        CrankshaftUIShell._format_review_item_regeneration_feedback_status,
    ]

    combined = "\n".join(inspect.getsource(method) for method in methods)

    forbidden_calls = [
        "request_ai_decomposition_proposal(",
        "create_parent_orchestration_unit(",
        "add_child_work_assignment(",
        "approve_decomposition_proposal_into_parent_assignments(",
        "create_runtime_task(",
        "execute_runtime_task_with_microcycle(",
        "build_runtime_topology_from_cycle(",
        "apply_objective_tree_preview_to_tree(",
        "link_parent_orchestration_to_objective_tree(",
        ".add_child_node(",
        ".add_root_node(",
        "run_full_cycle(",
        "run_active_scoped_runtime_task(",
        "assign_triad_to_objective_node(",
        "attach_parent_synthesis_artifact_to_objective_node(",
        "capture_parent_synthesis_review_items_on_attached_artifact(",
        "build_parent_synthesis_artifact_from_packet(",
        "write_child_output_source_to_upward_source_metadata(",
        "regenerate_child_output_for_selected_objective_node_with_operator_notes(",
    ]

    for forbidden in forbidden_calls:
        assert forbidden not in combined, forbidden

    print("PASS: v5_9_6_preserves_bridge_only_boundary")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V5.9.6 REVIEW-TO-REVISION / REGENERATION BRIDGE TESTS")
    print("=" * 80)
    print()

    test_review_to_regeneration_bridge_version_exists()
    test_build_regeneration_feedback_from_revision_requested_review_item()
    test_feedback_blocks_non_revision_requested_review_item()
    test_feedback_requires_selected_child_match()
    test_ui_loads_review_feedback_as_regeneration_notes_without_regeneration()
    test_ui_does_not_autoselect_wrong_branch()
    test_loaded_feedback_can_drive_manual_regeneration_after_operator_action()
    test_review_feedback_button_and_status_sources_are_exposed()
    test_v5_9_6_preserves_bridge_only_boundary()

    print("=" * 80)
    print("ALL V5.9.6 REVIEW-TO-REVISION / REGENERATION BRIDGE TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()