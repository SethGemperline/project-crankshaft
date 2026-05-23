from __future__ import annotations

import inspect
import json
from types import SimpleNamespace

from collaboration_ai import (
    build_grounded_node_ai_collaboration_prompt,
    request_grounded_node_ai_collaboration_turn,
)
from collaboration_context import SelectedNodeCollaborationContextPackage
from collaboration_conversation import (
    NODE_COLLABORATION_CONVERSATION_VERSION,
    MESSAGE_ROLE_ASSISTANT,
    MESSAGE_ROLE_OPERATOR,
    append_ai_result_to_thread,
    append_operator_message_to_thread,
    build_node_collaboration_thread,
    build_node_collaboration_thread_key,
    format_node_collaboration_compact_header,
    format_node_collaboration_thread,
    provider_history_from_thread,
)
from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.12.6
# NODE COLLABORATION CONVERSATION SURFACE TESTS
# ============================================================
#
# Purpose:
# - Prove conversation history is retained per selected grounded issue.
# - Prove prior visible discussion is returned to the live AI prompt.
# - Prove Node Chat becomes the center-map collaboration entry surface while
#   legacy V5.11 tools remain available as a secondary tab.
#
# Boundary:
# - No live provider call.
# - No approved guidance writeback.
# - No review item status change.
# - No regeneration.
# - No upward write.
# - No parent rebuild.
# - No ObjectiveTree or RuntimeTopology mutation.
# - No automatic resume.


def make_context_package(
    *,
    review_item_id: str = "review_item_protagonist_question_1",
) -> SelectedNodeCollaborationContextPackage:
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
        lineage_labels=["Writer a Novel", "Character System", "Protagonist"],
        selected_review_item_id=review_item_id,
        selected_review_item_status="open",
        selected_question_or_prompt=(
            "Protagonist: What prior history is actually established?"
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


def fake_second_turn_provider(prompt: str, schema: dict) -> str:
    assert "PROJECT CRANKSHAFT V5.12.6" in prompt
    assert "PRIOR CONVERSATION FOR THIS ISSUE" in prompt
    assert "Operator: What is already established?" in prompt
    assert "Node AI: The established fact is that the protagonist investigates a cover-up." in prompt
    assert "CURRENT OPERATOR MESSAGE" in prompt
    assert "Then remove the unsupported family-history premise." in prompt
    assert "response_text" in schema["properties"]

    return json.dumps(
        {
            "response_text": (
                "That correction is consistent with the available grounding. "
                "The unsupported family-history premise can be removed from "
                "future guidance once you explicitly apply it."
            ),
            "grounding_used": ["Source parent artifact", "Prior conversation"],
            "questions_for_operator": [],
            "suggested_direction": "Reject the unsupported premise.",
            "confidence_note": "No guidance has been written back yet.",
        }
    )


def test_conversation_contract_exists() -> None:
    import collaboration_conversation

    source = inspect.getsource(collaboration_conversation)

    assert (
        NODE_COLLABORATION_CONVERSATION_VERSION
        == "v5_12_6_node_collaboration_conversation_surface"
    )
    assert "class NodeCollaborationThread" in source
    assert "def provider_history_from_thread" in source
    assert "No approved guidance writeback." in source

    print("PASS: conversation_contract_exists")
    print()


def test_thread_key_is_issue_scoped_and_threads_do_not_collide() -> None:
    first = make_context_package(review_item_id="issue_1")
    second = make_context_package(review_item_id="issue_2")

    assert build_node_collaboration_thread_key(first) != (
        build_node_collaboration_thread_key(second)
    )

    print("PASS: thread_key_is_issue_scoped_and_threads_do_not_collide")
    print()


def test_thread_preserves_operator_and_assistant_messages() -> None:
    package = make_context_package()
    thread = build_node_collaboration_thread(package)

    thread = append_operator_message_to_thread(
        thread,
        "What is already established?",
    )

    first_result = SimpleNamespace(
        succeeded=True,
        provider_source="fixture_provider",
        response_text=(
            "The established fact is that the protagonist investigates a cover-up."
        ),
        grounding_used=["Source parent artifact"],
        questions_for_operator=[],
        suggested_direction="",
        confidence_note="",
        error_message="",
    )

    thread = append_ai_result_to_thread(thread, first_result)

    assert len(thread.messages) == 2
    assert thread.messages[0].role == MESSAGE_ROLE_OPERATOR
    assert thread.messages[1].role == MESSAGE_ROLE_ASSISTANT

    formatted = format_node_collaboration_thread(thread)

    assert "You" in formatted
    assert "What is already established?" in formatted
    assert "Node AI" in formatted
    assert "investigates a cover-up" in formatted

    print("PASS: thread_preserves_operator_and_assistant_messages")
    print()


def test_prior_thread_history_is_supplied_to_next_ai_turn() -> None:
    package = make_context_package()
    thread = build_node_collaboration_thread(package)
    thread = append_operator_message_to_thread(thread, "What is already established?")

    first_result = SimpleNamespace(
        succeeded=True,
        provider_source="fixture_provider",
        response_text=(
            "The established fact is that the protagonist investigates a cover-up."
        ),
        grounding_used=[],
        questions_for_operator=[],
        suggested_direction="",
        confidence_note="",
        error_message="",
    )
    thread = append_ai_result_to_thread(thread, first_result)

    result = request_grounded_node_ai_collaboration_turn(
        context_package=package,
        operator_query="Then remove the unsupported family-history premise.",
        response_provider=fake_second_turn_provider,
        provider_source="fixture_provider",
        conversation_history=provider_history_from_thread(thread),
    )

    assert result.succeeded is True
    assert "correction is consistent" in result.response_text
    assert "No guidance has been written back yet." in result.confidence_note

    print("PASS: prior_thread_history_is_supplied_to_next_ai_turn")
    print()


def test_compact_header_keeps_grounding_readable_without_raw_context_dump() -> None:
    header = format_node_collaboration_compact_header(make_context_package())

    assert "Node: Protagonist" in header
    assert "Workstream: Character System" in header
    assert "ACTIVE ISSUE" in header
    assert "artifact available" in header
    assert "accepted child output available" in header
    assert "V5.12.4 SELECTED-NODE COLLABORATION CONTEXT PACKAGE" not in header

    print("PASS: compact_header_keeps_grounding_readable_without_raw_context_dump")
    print()


def test_ui_exposes_primary_node_chat_and_preserves_legacy_tools_tab() -> None:
    source = inspect.getsource(CrankshaftUIShell)
    build_source = inspect.getsource(CrankshaftUIShell._build_right_panels)
    entry_source = inspect.getsource(
        CrankshaftUIShell.open_v5_11_review_collaboration_panel_from_center_map
    )
    ask_source = inspect.getsource(
        CrankshaftUIShell.ask_selected_node_ai_about_review_item
    )

    assert "PROJECT CRANKSHAFT V5.12.6" in source
    assert "def _format_v5_12_6_node_chat_surface" in source
    assert 'text="Node Chat"' in build_source
    assert 'text="Legacy Review Tools"' in build_source
    assert 'text="Send Message"' in build_source
    assert "objective_tree_node_chat_tab" in entry_source
    assert "conversation_history=provider_history" in ask_source
    assert "append_operator_message_to_thread" in ask_source
    assert "append_ai_result_to_thread" in ask_source

    print("PASS: ui_exposes_primary_node_chat_and_preserves_legacy_tools_tab")
    print()


def test_next_issue_navigation_moves_across_still_open_review_items() -> None:
    first_item = SimpleNamespace(
        review_item_id="issue_1",
        status="open",
        question_or_prompt="Protagonist: First open question.",
    )
    second_item = SimpleNamespace(
        review_item_id="issue_2",
        status="open",
        question_or_prompt="Protagonist: Second open question.",
    )

    shell = SimpleNamespace(
        latest_parent_synthesis_review_capture_result=SimpleNamespace(
            review_items=[first_item, second_item],
        ),
        objective_tree_review_collaboration_selected_item_id="issue_1",
        objective_tree_review_collaboration_message="",
        drawer_lines=[],
        status_var=SimpleNamespace(set=lambda _message: None),
    )

    shell._append_drawer_line = lambda message: shell.drawer_lines.append(message)
    shell._refresh_v5_11_review_collaboration_panel = lambda: None

    selected = CrankshaftUIShell._v5_11_select_next_open_review_item(shell)

    assert selected is True
    assert shell.objective_tree_review_collaboration_selected_item_id == "issue_2"

    selected = CrankshaftUIShell._v5_11_select_next_open_review_item(shell)

    assert selected is True
    assert shell.objective_tree_review_collaboration_selected_item_id == "issue_1"

    print("PASS: next_issue_navigation_moves_across_still_open_review_items")
    print()

def test_conversation_surface_preserves_response_only_boundary() -> None:
    import collaboration_conversation

    source = inspect.getsource(collaboration_conversation)

    forbidden = [
        "approve_collaboration_guidance(",
        "begin_maintenance_collaboration_session(",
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

    print("PASS: conversation_surface_preserves_response_only_boundary")
    print()


def main() -> None:
    test_conversation_contract_exists()
    test_thread_key_is_issue_scoped_and_threads_do_not_collide()
    test_thread_preserves_operator_and_assistant_messages()
    test_prior_thread_history_is_supplied_to_next_ai_turn()
    test_compact_header_keeps_grounding_readable_without_raw_context_dump()
    test_ui_exposes_primary_node_chat_and_preserves_legacy_tools_tab()
    test_next_issue_navigation_moves_across_still_open_review_items()
    test_conversation_surface_preserves_response_only_boundary()

    print("=" * 80)
    print("ALL V5.12.6 NODE COLLABORATION CONVERSATION SURFACE TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    main()