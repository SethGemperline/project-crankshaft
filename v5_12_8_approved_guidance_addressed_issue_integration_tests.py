from __future__ import annotations

import inspect
from types import SimpleNamespace

from upward_synthesis import (
    PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_OPEN,
    PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_RESOLVED,
)
from ui_shell import CrankshaftUIShell

from collaboration_context import SelectedNodeCollaborationContextPackage
from collaboration_conversation import build_node_collaboration_thread
from collaboration_guidance import capture_approved_guidance_from_conversation


# ============================================================
# PROJECT CRANKSHAFT V5.12.8
# APPROVED GUIDANCE ADDRESSED-ISSUE INTEGRATION TESTS
# ============================================================
#
# Purpose:
# - Apply approved Node Chat guidance to its originating visible review item.
# - Remove addressed issues from active parent/child map question counts.
# - Advance Node Chat to the next open issue without a visible reconcile step.
# - Surface rejected replacement guidance clearly in Node Chat.
#
# Boundary:
# - No regeneration.
# - No upward write.
# - No parent rebuild.
# - No cycle resume.
# - No ObjectiveTree structural mutation.
# - No RuntimeTopology mutation.


class FakeStatusVar:
    def __init__(self):
        self.value = ""

    def set(self, value):
        self.value = value


def make_review_item(
    review_item_id: str,
    question: str,
    *,
    child_id: str,
) -> SimpleNamespace:
    return SimpleNamespace(
        review_item_id=review_item_id,
        item_type="open_question",
        status=PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_OPEN,
        question_or_prompt=question,
        source_label="Character System",
        source_node_id="parent_character_system",
        source_artifact_ref="artifact_character_system",
        target_type="child",
        target_label="Protagonist",
        target_node_id=child_id,
        metadata={},
    )


def make_shell_stub() -> SimpleNamespace:
    first = make_review_item(
        "issue_1",
        "Protagonist: What fact must be decided?",
        child_id="child_protagonist",
    )
    second = make_review_item(
        "issue_2",
        "Protagonist: What second fact remains open?",
        child_id="child_protagonist",
    )

    capture = SimpleNamespace(
        captured=True,
        objective_node_id="parent_character_system",
        objective_node_label="Character System",
        artifact_id="artifact_character_system",
        operator_capture_ref="capture_character_system",
        review_item_count=2,
        open_item_count=2,
        review_items=[first, second],
        message="Captured 2 synthesis review item(s) for Character System.",
    )

    shell = SimpleNamespace(
        latest_parent_synthesis_review_capture_result=capture,
        latest_parent_synthesis_review_capture_message=capture.message,
        latest_parent_synthesis_review_status_message="",
        objective_tree_review_collaboration_selected_item_id="issue_1",
        objective_tree_review_collaboration_message="",
        objective_tree_collaboration_issue_registry={
            "parent_character_system": capture,
        },
        objective_tree_collaboration_issue_registry_message="",
        node_collaboration_guidance_action_message="",
        status_var=FakeStatusVar(),
        drawer_lines=[],
    )

    shell._append_drawer_line = lambda message: shell.drawer_lines.append(message)
    shell._refresh_v5_11_review_collaboration_panel = lambda: None
    shell._safe_refresh_selected_objective_detail_panel = lambda: None
    shell._safe_refresh_objective_tree_workflow_state_panel = lambda: None
    shell._safe_refresh_objective_tree_visual_skeleton_surface = lambda: None

    return shell


def make_captured_guidance_result() -> SimpleNamespace:
    return SimpleNamespace(
        captured=True,
        selected_review_item_id="issue_1",
        approved_guidance_ref="approved_guidance_issue_1",
    )


def child_statuses() -> list[dict]:
    return [
        {
            "child_id": "child_protagonist",
            "child_label": "Protagonist",
        }
    ]


def test_addressed_issue_integration_helpers_exist() -> None:
    source = inspect.getsource(CrankshaftUIShell)

    assert "PROJECT CRANKSHAFT V5.12.8" in source
    assert "def _v5_12_8_mark_approved_guidance_issue_addressed" in source
    assert "def _v5_12_8_advance_after_addressed_guidance" in source
    assert "def _v5_12_8_format_guidance_action_notice" in source
    assert "no visible Reconcile Origin action" in source

    print("PASS: addressed_issue_integration_helpers_exist")
    print()


def test_approved_guidance_resolves_originating_visible_issue() -> None:
    shell = make_shell_stub()

    result = CrankshaftUIShell._v5_12_8_mark_approved_guidance_issue_addressed(
        shell,
        make_captured_guidance_result(),
    )

    assert result is True
    assert shell.latest_parent_synthesis_review_capture_result.review_items[0].status == (
        PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_RESOLVED
    )
    assert shell.latest_parent_synthesis_review_capture_result.review_items[1].status == (
        PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_OPEN
    )
    assert shell.latest_parent_synthesis_review_capture_result.open_item_count == 1

    print("PASS: approved_guidance_resolves_originating_visible_issue")
    print()

def test_approved_guidance_resolves_fallback_visible_issue_without_stored_selection() -> None:
    shell = make_shell_stub()

    # Node Chat can display the first open item through fallback selection
    # without having persisted an explicit selected-item ID yet.
    shell.objective_tree_review_collaboration_selected_item_id = None

    result = CrankshaftUIShell._v5_12_8_mark_approved_guidance_issue_addressed(
        shell,
        make_captured_guidance_result(),
    )

    assert result is True
    assert shell.objective_tree_review_collaboration_selected_item_id == "issue_1"
    assert shell.latest_parent_synthesis_review_capture_result.review_items[0].status == (
        PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_RESOLVED
    )
    assert shell.latest_parent_synthesis_review_capture_result.open_item_count == 1

    print("PASS: approved_guidance_resolves_fallback_visible_issue_without_stored_selection")
    print()

def test_resolved_guidance_issue_drops_from_center_map_question_counts() -> None:
    shell = make_shell_stub()

    before = CrankshaftUIShell._v5_12_node_question_counts_for_center_map(
        shell,
        parent_id="parent_character_system",
        child_statuses=child_statuses(),
    )

    assert before["active_total"] == 2
    assert before["child_counts"]["child_protagonist"] == 2

    CrankshaftUIShell._v5_12_8_mark_approved_guidance_issue_addressed(
        shell,
        make_captured_guidance_result(),
    )

    after = CrankshaftUIShell._v5_12_node_question_counts_for_center_map(
        shell,
        parent_id="parent_character_system",
        child_statuses=child_statuses(),
    )

    assert after["active_total"] == 1
    assert after["child_counts"]["child_protagonist"] == 1

    print("PASS: resolved_guidance_issue_drops_from_center_map_question_counts")
    print()


def test_addressed_guidance_advances_to_next_open_issue() -> None:
    shell = make_shell_stub()

    CrankshaftUIShell._v5_12_8_mark_approved_guidance_issue_addressed(
        shell,
        make_captured_guidance_result(),
    )

    advanced = CrankshaftUIShell._v5_12_8_advance_after_addressed_guidance(
        shell
    )

    assert advanced is True
    assert shell.objective_tree_review_collaboration_selected_item_id == "issue_2"

    print("PASS: addressed_guidance_advances_to_next_open_issue")
    print()


def test_action_notice_exposes_clear_rejection_or_success_message() -> None:
    shell = SimpleNamespace(
        node_collaboration_guidance_action_message=(
            "Approved guidance already exists for this selected issue. "
            "Editing/replacing guidance is reserved for a later slice."
        )
    )

    formatted = CrankshaftUIShell._v5_12_8_format_guidance_action_notice(shell)

    assert "GUIDANCE ACTION STATUS" in formatted
    assert "Approved guidance already exists" in formatted

    print("PASS: action_notice_exposes_clear_rejection_or_success_message")
    print()

def test_direct_operator_answer_can_be_applied_without_ai_turn() -> None:
    package = SelectedNodeCollaborationContextPackage(
        context_version="v5_12_4_selected_node_collaboration_context_package",
        built=True,
        operator_selected_node_id="parent_character_system",
        operator_selected_node_label="Character System",
        context_node_id="child_protagonist",
        context_node_label="Protagonist",
        context_node_description="",
        context_node_depth=2,
        owning_parent_node_id="parent_character_system",
        owning_parent_label="Character System",
        lineage_labels=["Write a Novel", "Character System", "Protagonist"],
        selected_review_item_id="issue_1",
        selected_review_item_status="open",
        selected_question_or_prompt=(
            "Protagonist: Is the hidden society real or a myth?"
        ),
        source_artifact_id="artifact_character_system",
        source_artifact_title="Character System Draft",
        source_artifact_summary="",
        active_question_count_for_context_node=2,
        accepted_child_output_available=True,
        accepted_child_output_source_id="child_output_protagonist",
        accepted_child_output_summary="",
        accepted_child_output_objective="",
        available_grounding=[],
        missing_grounding=[],
        future_collaboration_affordances=[],
        warning_flags=[],
        blocking_flags=[],
    )
    thread = build_node_collaboration_thread(package)

    result = capture_approved_guidance_from_conversation(
        package=package,
        thread=thread,
        approved_guidance_text=(
            "The hidden society is neither; it is a membership scam "
            "disguised as a cult."
        ),
        guidance_ref="approved_guidance_direct_operator_answer",
    )

    assert result.captured is True
    assert result.conversation_message_count == 0
    assert result.maintenance_session is not None
    assert (
        "without requiring an AI discussion turn"
        in result.maintenance_session.approved_guidance[0].provenance_note
    )

    print("PASS: direct_operator_answer_can_be_applied_without_ai_turn")
    print()

def test_approval_wiring_preserves_no_execution_boundary() -> None:
    approve_source = inspect.getsource(
        CrankshaftUIShell.approve_guidance_from_node_chat_conversation
    )
    address_source = inspect.getsource(
        CrankshaftUIShell._v5_12_8_mark_approved_guidance_issue_addressed
    )

    assert "_v5_12_8_mark_approved_guidance_issue_addressed" in approve_source
    assert "_v5_12_8_advance_after_addressed_guidance" in approve_source
    assert "_v5_11_set_selected_review_item_status" in address_source
    assert "PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_RESOLVED" in address_source

    forbidden = [
        "write_child_output_source_to_upward_source_metadata(",
        "build_parent_synthesis_rebuild_result(",
        "create_runtime_task(",
        "execute_runtime_task",
        "runtime_topology_state",
        "add_child_node(",
    ]

    for forbidden_text in forbidden:
        assert forbidden_text not in approve_source, forbidden_text
        assert forbidden_text not in address_source, forbidden_text

    print("PASS: approval_wiring_preserves_no_execution_boundary")
    print()


def main() -> None:
    test_addressed_issue_integration_helpers_exist()
    test_approved_guidance_resolves_originating_visible_issue()
    test_approved_guidance_resolves_fallback_visible_issue_without_stored_selection()
    test_resolved_guidance_issue_drops_from_center_map_question_counts()
    test_addressed_guidance_advances_to_next_open_issue()
    test_action_notice_exposes_clear_rejection_or_success_message()
    test_direct_operator_answer_can_be_applied_without_ai_turn()
    test_approval_wiring_preserves_no_execution_boundary()

    print("=" * 80)
    print("ALL V5.12.8 APPROVED GUIDANCE ADDRESSED-ISSUE INTEGRATION TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    main()