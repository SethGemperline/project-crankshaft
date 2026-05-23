from __future__ import annotations

import inspect
from types import SimpleNamespace

from collaboration_context import SelectedNodeCollaborationContextPackage
from collaboration_conversation import (
    append_ai_result_to_thread,
    append_operator_message_to_thread,
    build_node_collaboration_thread,
)
from collaboration_guidance import (
    CONVERSATION_GUIDANCE_CAPTURE_VERSION,
    GUIDANCE_CAPTURE_STATUS_APPROVED,
    capture_approved_guidance_from_conversation,
    format_conversation_guidance_capture_result,
)
from collaboration_maintenance import (
    COLLABORATION_ISSUE_STATUS_ADDRESSED,
)
from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.12.7
# CONVERSATION-TO-GUIDANCE CAPTURE TESTS
# ============================================================
#
# Purpose:
# - Convert a discussed Node Chat issue into explicit operator-approved
#   guidance for later production consumption.
# - Prove issue/node/thread provenance is retained through the V5.12.2
#   maintenance collaboration contract.
#
# Boundary:
# - No automatic guidance approval.
# - No visible Reconcile Origin action.
# - No map/review-item visible status reduction yet.
# - No ObjectiveTree mutation.
# - No RuntimeTasks.
# - No RuntimeTopology mutation.
# - No regeneration.
# - No upward write.
# - No parent rebuild.
# - No automatic resume.


def make_context_package() -> SelectedNodeCollaborationContextPackage:
    return SelectedNodeCollaborationContextPackage(
        context_version="v5_12_4_selected_node_collaboration_context_package",
        built=True,
        operator_selected_node_id="objective_node_character_system",
        operator_selected_node_label="Character System",
        context_node_id="objective_node_protagonist",
        context_node_label="Protagonist",
        context_node_description="Defines the protagonist's core motivations.",
        context_node_depth=2,
        owning_parent_node_id="objective_node_character_system",
        owning_parent_label="Character System",
        lineage_labels=["Write a Novel", "Character System", "Protagonist"],
        selected_review_item_id="review_item_protagonist_trauma_question_1",
        selected_review_item_status="open",
        selected_question_or_prompt=(
            "Protagonist: How does the protagonist's past trauma "
            "influence current decisions?"
        ),
        source_artifact_id="artifact_character_system_1",
        source_artifact_title="Character System — Synthesis Draft",
        source_artifact_summary="The protagonist investigates a cover-up.",
        active_question_count_for_context_node=4,
        accepted_child_output_available=True,
        accepted_child_output_source_id="child_output_source_protagonist_1",
        accepted_child_output_summary="The protagonist investigates the cover-up.",
        accepted_child_output_objective="Define protagonist motivation.",
        available_grounding=[
            "ObjectiveTree lineage is available.",
            "Source parent synthesis artifact is available.",
            "Accepted child upward-source context is available.",
        ],
        missing_grounding=[],
        future_collaboration_affordances=[],
        warning_flags=[],
        blocking_flags=[],
    )


def make_discussed_thread():
    package = make_context_package()
    thread = build_node_collaboration_thread(package)

    thread = append_operator_message_to_thread(
        thread,
        "Keep any unestablished trauma details undecided rather than canon.",
    )

    ai_result = SimpleNamespace(
        succeeded=True,
        provider_source="fixture_provider",
        response_text=(
            "That direction is consistent with the available grounding."
        ),
        grounding_used=["Source parent artifact"],
        questions_for_operator=[],
        suggested_direction="Do not canonize unsupported trauma details.",
        confidence_note="Guidance has not yet been approved.",
        error_message="",
    )

    thread = append_ai_result_to_thread(thread, ai_result)

    return package, thread


def test_guidance_capture_contract_exists() -> None:
    import collaboration_guidance

    source = inspect.getsource(collaboration_guidance)

    assert (
        CONVERSATION_GUIDANCE_CAPTURE_VERSION
        == "v5_12_7_conversation_to_guidance_capture"
    )
    assert "class ConversationGuidanceCaptureResult" in source
    assert "def capture_approved_guidance_from_conversation" in source
    assert "No visible \"Reconcile Origin\" action." in source

    print("PASS: guidance_capture_contract_exists")
    print()


def test_discussed_issue_can_capture_explicit_approved_guidance() -> None:
    package, thread = make_discussed_thread()

    result = capture_approved_guidance_from_conversation(
        package=package,
        thread=thread,
        approved_guidance_text=(
            "Preserve the protagonist's investigation motive, but keep any "
            "unestablished trauma details undecided rather than canon."
        ),
        guidance_ref="approved_guidance_fixture_1",
    )

    assert result.captured is True
    assert result.status == GUIDANCE_CAPTURE_STATUS_APPROVED
    assert result.context_node_label == "Protagonist"
    assert result.owning_parent_label == "Character System"
    assert result.selected_review_item_id == (
        "review_item_protagonist_trauma_question_1"
    )
    assert result.thread_key == thread.thread_key
    assert result.conversation_message_count == 2
    assert result.approved_guidance_ref == "approved_guidance_fixture_1"

    session = result.maintenance_session

    assert session is not None
    assert len(session.approved_guidance) == 1
    assert session.approved_guidance[0].originating_issue_ref == (
        "review_item_protagonist_trauma_question_1"
    )
    assert session.issues[0].status == COLLABORATION_ISSUE_STATUS_ADDRESSED
    assert "Node Chat thread" in session.approved_guidance[0].provenance_note

    print("PASS: discussed_issue_can_capture_explicit_approved_guidance")
    print()


def test_guidance_capture_allows_direct_operator_answer_but_requires_text() -> None:
    package = make_context_package()
    empty_thread = build_node_collaboration_thread(package)

    direct_answer = capture_approved_guidance_from_conversation(
        package=package,
        thread=empty_thread,
        approved_guidance_text=(
            "The hidden society is a membership scam disguised as a cult."
        ),
        guidance_ref="approved_guidance_direct_answer",
    )

    assert direct_answer.captured is True
    assert direct_answer.conversation_message_count == 0
    assert direct_answer.operator_message_count == 0
    assert direct_answer.assistant_message_count == 0
    assert (
        "without requiring an AI discussion turn"
        in direct_answer.maintenance_session.approved_guidance[0].provenance_note
    )

    no_text = capture_approved_guidance_from_conversation(
        package=package,
        thread=empty_thread,
        approved_guidance_text="",
    )

    assert no_text.captured is False
    assert "guidance text is empty" in no_text.error_message

    print("PASS: guidance_capture_allows_direct_operator_answer_but_requires_text")
    print()


def test_existing_guidance_cannot_be_silently_overwritten() -> None:
    package, thread = make_discussed_thread()

    first = capture_approved_guidance_from_conversation(
        package=package,
        thread=thread,
        approved_guidance_text="Preserve grounded motive only.",
        guidance_ref="approved_guidance_original",
    )

    second = capture_approved_guidance_from_conversation(
        package=package,
        thread=thread,
        approved_guidance_text="Replace this with another decision.",
        existing_session=first.maintenance_session,
        guidance_ref="approved_guidance_replacement",
    )

    assert first.captured is True
    assert second.captured is False
    assert "already exists" in second.error_message

    print("PASS: existing_guidance_cannot_be_silently_overwritten")
    print()


def test_guidance_formatter_states_visible_v5_12_8_boundary() -> None:
    package, thread = make_discussed_thread()

    result = capture_approved_guidance_from_conversation(
        package=package,
        thread=thread,
        approved_guidance_text="Keep unsupported trauma history undecided.",
        guidance_ref="approved_guidance_formatter",
    )

    formatted = format_conversation_guidance_capture_result(result)

    assert "APPROVED GUIDANCE" in formatted
    assert "approved_for_future_production_consumption" in formatted
    assert "Keep unsupported trauma history undecided." in formatted
    assert "Approved guidance marks the originating collaboration issue addressed." in formatted
    assert "V5.12.8 removes that addressed issue from active map/question counts." in formatted
    assert "No regeneration, parent rebuild, or cycle resume has run." in formatted

    print("PASS: guidance_formatter_states_visible_v5_12_8_boundary")
    print()


def test_ui_exposes_one_explicit_guidance_action_in_node_chat() -> None:
    source = inspect.getsource(CrankshaftUIShell)
    build_source = inspect.getsource(CrankshaftUIShell._build_right_panels)
    surface_source = inspect.getsource(
        CrankshaftUIShell._format_v5_12_6_node_chat_surface
    )
    approve_source = inspect.getsource(
        CrankshaftUIShell.approve_guidance_from_node_chat_conversation
    )

    assert "PROJECT CRANKSHAFT V5.12.7" in source
    assert "def approve_guidance_from_node_chat_conversation" in source
    assert "node_collaboration_guidance_registry" in source

    assert 'text="Apply Guidance"' in build_source
    assert "objective_tree_node_chat_guidance_entry" in build_source
    assert "Type a direct answer or discuss first; Apply Guidance stores " in build_source
    assert "the decision and removes the addressed issue from active counts." in build_source

    assert "_v5_12_7_format_guidance_block" in surface_source
    assert "capture_approved_guidance_from_conversation" in approve_source

    assert "update_parent_synthesis_review_capture_item_status" not in approve_source
    assert "write_child_output_source_to_upward_source_metadata" not in approve_source
    assert "build_parent_synthesis_rebuild_result" not in approve_source

    print("PASS: ui_exposes_one_explicit_guidance_action_in_node_chat")
    print()


def test_guidance_bridge_preserves_no_execution_boundary() -> None:
    import collaboration_guidance

    source = inspect.getsource(collaboration_guidance)

    forbidden = [
        "update_parent_synthesis_review_capture_item_status(",
        "write_child_output_source_to_upward_source_metadata(",
        "build_parent_synthesis_rebuild_result(",
        "create_runtime_task(",
        "execute_runtime_task",
        "runtime_topology_state",
        "add_child_node(",
    ]

    for forbidden_text in forbidden:
        assert forbidden_text not in source, forbidden_text

    print("PASS: guidance_bridge_preserves_no_execution_boundary")
    print()


def main() -> None:
    test_guidance_capture_contract_exists()
    test_discussed_issue_can_capture_explicit_approved_guidance()
    test_guidance_capture_allows_direct_operator_answer_but_requires_text()
    test_existing_guidance_cannot_be_silently_overwritten()
    test_guidance_formatter_states_visible_v5_12_8_boundary()
    test_ui_exposes_one_explicit_guidance_action_in_node_chat()
    test_guidance_bridge_preserves_no_execution_boundary()

    print("=" * 80)
    print("ALL V5.12.7 CONVERSATION-TO-GUIDANCE CAPTURE TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    main()