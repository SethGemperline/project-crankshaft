from __future__ import annotations

import copy
import inspect
from types import SimpleNamespace

from upward_synthesis import (
    PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_DEFERRED,
    PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_IGNORED,
    PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_OPEN,
    PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_RESOLVED,
    PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_REVISION_REQUESTED,
    PARENT_SYNTHESIS_REVIEW_STATUS_HISTORY_METADATA_KEY,
    PARENT_SYNTHESIS_REVIEW_STATUS_MODEL_VERSION,
    ParentSynthesisArtifact,
    ParentSynthesisReviewCaptureResult,
    build_parent_synthesis_review_items_from_artifact,
    first_parent_synthesis_review_item_id_with_status,
    format_parent_synthesis_review_capture_result,
    format_parent_synthesis_review_status_summary,
    summarize_parent_synthesis_review_item_statuses,
    update_parent_synthesis_review_capture_item_status,
    update_parent_synthesis_review_item_status,
)

from objective_tree_demo_templates import build_default_novel_objective_tree
from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.9.5
# REVIEW ITEM STATUS MODEL TESTS
# ============================================================
#
# Purpose:
# - Give captured review items explicit operator-controlled statuses.
# - Support open, resolved, deferred, ignored, and revision_requested.
# - Preserve review item type/reason/priority/history while changing status.
#
# Boundary:
# - Status model only.
# - No answer generation.
# - No regeneration.
# - No review-to-revision bridge yet.
# - No automatic revision loop.
# - No root synthesis.
# - No ObjectiveTree shape mutation.
# - No ParentOrchestrationUnit creation.
# - No ChildWorkAssignment creation.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No execution.
# - No artifact attachment.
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
        artifact_id="parent_synthesis_artifact_status_fixture",
        owner_objective_node_id="objective_node_character_system",
        artifact_type="Character System Synthesis Package",
        title="Character System — Status Fixture",
        integrated_summary="Fixture artifact for review status model.",
        accepted_facts=[
            "Protagonist accepted summary.",
        ],
        resolved_conflicts=[],
        unresolved_questions=[
            "Protagonist: What first forces Mara to question loyalty?",
            "Antagonist / Opposition: What pressure does the antagonist apply?",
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


def build_capture_result() -> ParentSynthesisReviewCaptureResult:
    artifact = build_review_artifact()
    review_items = build_parent_synthesis_review_items_from_artifact(artifact)

    return ParentSynthesisReviewCaptureResult(
        captured=True,
        message="Captured review items for status model fixture.",
        objective_node_id=artifact.owner_objective_node_id,
        objective_node_label="Character System",
        artifact_id=artifact.artifact_id,
        operator_capture_ref="operator_capture_status_model_fixture",
        review_item_count=len(review_items),
        open_item_count=len(review_items),
        review_items=review_items,
        warning_flags=[],
        blocking_flags=[],
        captured_at="2026-05-17T05:00:00+00:00",
    )


def make_shell_stub(*, tree, selected_objective_node_id, result):
    shell = SimpleNamespace(
        objective_tree_state=tree,
        selected_objective_node_id=selected_objective_node_id,
        latest_parent_synthesis_review_capture_result=result,
        latest_parent_synthesis_review_capture_message=(
            "Captured review items for status model fixture."
        ),
        latest_parent_synthesis_review_status_message=(
            "No parent synthesis review item status update has been performed yet."
        ),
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


def test_review_status_model_version_and_statuses_exist() -> None:
    assert (
        PARENT_SYNTHESIS_REVIEW_STATUS_MODEL_VERSION
        == "v5_9_5_review_item_status_model"
    )

    statuses = {
        PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_OPEN,
        PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_RESOLVED,
        PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_DEFERRED,
        PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_IGNORED,
        PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_REVISION_REQUESTED,
    }

    assert statuses == {
        "open",
        "resolved",
        "deferred",
        "ignored",
        "revision_requested",
    }

    print("PASS: review_status_model_version_and_statuses_exist")
    print()


def test_update_single_review_item_status_preserves_history() -> None:
    result = build_capture_result()
    item = result.review_items[0]

    updated = update_parent_synthesis_review_item_status(
        item,
        new_status=PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_RESOLVED,
        operator_status_ref="operator_status_resolve_first",
        reason="Answered during manual review.",
        updated_at="2026-05-17T05:05:00+00:00",
    )

    assert updated.status == PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_RESOLVED
    assert updated.item_type == item.item_type
    assert updated.prompt == item.prompt
    assert updated.reason == item.reason
    assert PARENT_SYNTHESIS_REVIEW_STATUS_HISTORY_METADATA_KEY in updated.metadata

    history = updated.metadata[PARENT_SYNTHESIS_REVIEW_STATUS_HISTORY_METADATA_KEY]

    assert len(history) == 1
    assert history[0]["previous_status"] == "open"
    assert history[0]["new_status"] == "resolved"
    assert history[0]["operator_status_ref"] == "operator_status_resolve_first"
    assert history[0]["automatic_revision_loop"] is False
    assert history[0]["automation_allowed"] is False

    print("PASS: update_single_review_item_status_preserves_history")
    print()


def test_update_capture_result_recalculates_open_count() -> None:
    result = build_capture_result()
    first_id = result.review_items[0].review_item_id

    updated = update_parent_synthesis_review_capture_item_status(
        result,
        review_item_id=first_id,
        new_status=PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_DEFERRED,
        operator_status_ref="operator_status_defer_first",
        reason="Need more context before resolving.",
    )

    assert updated.review_item_count == result.review_item_count
    assert updated.open_item_count == result.open_item_count - 1
    assert updated.review_items[0].status == PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_DEFERRED
    assert updated.message == f"Updated review item {first_id} to deferred."

    status_summary = summarize_parent_synthesis_review_item_statuses(
        updated.review_items
    )

    assert status_summary["open_item_count"] == result.open_item_count - 1
    assert status_summary["deferred_item_count"] == 1

    print("PASS: update_capture_result_recalculates_open_count")
    print()


def test_first_open_review_item_helper_skips_non_open_items() -> None:
    result = build_capture_result()
    first_id = result.review_items[0].review_item_id

    updated = update_parent_synthesis_review_capture_item_status(
        result,
        review_item_id=first_id,
        new_status=PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_IGNORED,
        operator_status_ref="operator_status_ignore_first",
        reason="Not relevant right now.",
    )

    next_open = first_parent_synthesis_review_item_id_with_status(
        updated,
        status=PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_OPEN,
    )

    assert next_open
    assert next_open != first_id

    print("PASS: first_open_review_item_helper_skips_non_open_items")
    print()


def test_formatter_shows_status_summary_and_item_ids() -> None:
    result = build_capture_result()
    first_id = result.review_items[0].review_item_id

    updated = update_parent_synthesis_review_capture_item_status(
        result,
        review_item_id=first_id,
        new_status=PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_REVISION_REQUESTED,
        operator_status_ref="operator_status_revision_first",
        reason="Turn this into later revision feedback.",
    )

    text = format_parent_synthesis_review_capture_result(updated)

    assert "Status Model: v5_9_5_review_item_status_model" in text
    assert "Review Item Status Summary:" in text
    assert "- Open:" in text
    assert "- Revision Requested: 1" in text
    assert "Review Item ID:" in text
    assert first_id in text
    assert "Latest Status Update: open -> revision_requested" in text

    summary_text = format_parent_synthesis_review_status_summary(updated.review_items)

    assert "Review Item Status Summary:" in summary_text
    assert "- Revision Requested: 1" in summary_text

    print("PASS: formatter_shows_status_summary_and_item_ids")
    print()


def test_ui_status_update_marks_first_open_item_without_tree_shape_mutation() -> None:
    tree = build_default_novel_objective_tree()
    character_system = find_node_by_label(tree, "Character System")
    result = build_capture_result()

    # Align fixture result node id to real selected node id.
    result = ParentSynthesisReviewCaptureResult(
        captured=result.captured,
        message=result.message,
        objective_node_id=character_system.objective_node_id,
        objective_node_label=character_system.label,
        artifact_id=result.artifact_id,
        operator_capture_ref=result.operator_capture_ref,
        review_item_count=result.review_item_count,
        open_item_count=result.open_item_count,
        review_items=result.review_items,
        warning_flags=result.warning_flags,
        blocking_flags=result.blocking_flags,
        captured_at=result.captured_at,
    )

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=character_system.objective_node_id,
        result=result,
    )

    shape_before = {
        node_id: tuple(node.child_objective_node_ids)
        for node_id, node in tree.nodes_by_id.items()
    }

    ok = CrankshaftUIShell._main_workflow_resolve_first_open_review_item(shell)

    assert ok is True
    assert shell.latest_parent_synthesis_review_capture_result.open_item_count == (
        result.open_item_count - 1
    )
    assert "resolved" in shell.latest_parent_synthesis_review_status_message
    assert shell.status_var.value

    shape_after = {
        node_id: tuple(node.child_objective_node_ids)
        for node_id, node in tree.nodes_by_id.items()
    }

    assert shape_after == shape_before

    print("PASS: ui_status_update_marks_first_open_item_without_tree_shape_mutation")
    print()


def test_ui_review_status_buttons_are_exposed() -> None:
    source = inspect.getsource(CrankshaftUIShell._build_right_panels)

    assert 'text="Resolve First Open"' in source
    assert 'text="Defer First Open"' in source
    assert 'text="Ignore First Open"' in source
    assert 'text="Request Revision"' in source

    assert "command=self._main_workflow_resolve_first_open_review_item" in source
    assert "command=self._main_workflow_defer_first_open_review_item" in source
    assert "command=self._main_workflow_ignore_first_open_review_item" in source
    assert "command=self._main_workflow_request_revision_for_first_open_review_item" in source

    print("PASS: ui_review_status_buttons_are_exposed")
    print()


def test_preview_content_includes_review_status_message() -> None:
    source = inspect.getsource(
        CrankshaftUIShell._format_parent_synthesis_packet_preview_window_content
    )

    assert "REVIEW STATUS MESSAGE" in source
    assert "latest_parent_synthesis_review_status_message" in source

    print("PASS: preview_content_includes_review_status_message")
    print()


def test_v5_9_5_preserves_status_model_only_boundary() -> None:
    methods = [
        update_parent_synthesis_review_item_status,
        update_parent_synthesis_review_capture_item_status,
        summarize_parent_synthesis_review_item_statuses,
        format_parent_synthesis_review_status_summary,
        CrankshaftUIShell.update_latest_parent_synthesis_review_item_status,
        CrankshaftUIShell._main_workflow_set_first_open_review_item_status,
        CrankshaftUIShell._main_workflow_resolve_first_open_review_item,
        CrankshaftUIShell._main_workflow_defer_first_open_review_item,
        CrankshaftUIShell._main_workflow_ignore_first_open_review_item,
        CrankshaftUIShell._main_workflow_request_revision_for_first_open_review_item,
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

    print("PASS: v5_9_5_preserves_status_model_only_boundary")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V5.9.5 REVIEW ITEM STATUS MODEL TESTS")
    print("=" * 80)
    print()

    test_review_status_model_version_and_statuses_exist()
    test_update_single_review_item_status_preserves_history()
    test_update_capture_result_recalculates_open_count()
    test_first_open_review_item_helper_skips_non_open_items()
    test_formatter_shows_status_summary_and_item_ids()
    test_ui_status_update_marks_first_open_item_without_tree_shape_mutation()
    test_ui_review_status_buttons_are_exposed()
    test_preview_content_includes_review_status_message()
    test_v5_9_5_preserves_status_model_only_boundary()

    print("=" * 80)
    print("ALL V5.9.5 REVIEW ITEM STATUS MODEL TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()