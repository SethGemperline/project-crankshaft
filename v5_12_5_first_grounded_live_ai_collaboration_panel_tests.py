from __future__ import annotations

import inspect
import json
from types import SimpleNamespace

from collaboration_ai import (
    GROUNDED_NODE_AI_COLLABORATION_VERSION,
    GroundedNodeAICollaborationTurnResult,
    build_grounded_node_ai_collaboration_prompt,
    format_grounded_node_ai_collaboration_turn,
    request_grounded_node_ai_collaboration_turn,
)
from collaboration_context import SelectedNodeCollaborationContextPackage
from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.12.5
# FIRST GROUNDED LIVE AI COLLABORATION PANEL TESTS
# ============================================================
#
# Purpose:
# - Prove an operator query can be answered through a provider using the
#   V5.12.4 selected-node context package.
# - Prove the UI introduces a compact freeform Ask Node AI entry point.
# - Prove the turn is conversational only and performs no durable writeback.
#
# Boundary:
# - No live Ollama call in smoke tests.
# - No approved guidance writeback.
# - No review status change.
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
        lineage_labels=["Writer a Novel", "Character System", "Protagonist"],
        selected_review_item_id="review_item_protagonist_question_1",
        selected_review_item_status="open",
        selected_question_or_prompt=(
            "Protagonist: How does Lila's past connect to her investigation?"
        ),
        source_artifact_id="artifact_character_system_1",
        source_artifact_title="Character System — Synthesis Draft",
        source_artifact_summary=(
            "Lila investigates a cover-up connected to her father's disappearance."
        ),
        active_question_count_for_context_node=4,
        accepted_child_output_available=True,
        accepted_child_output_source_id="child_output_source_protagonist_1",
        accepted_child_output_summary=(
            "Lila's investigation exposes the cover-up."
        ),
        accepted_child_output_objective=(
            "Define protagonist motivation and investigation."
        ),
        available_grounding=[
            "ObjectiveTree lineage is available.",
            "Source parent synthesis artifact is available.",
            "Accepted child upward-source context is available.",
        ],
        missing_grounding=[],
        future_collaboration_affordances=[
            "Ask for an explanation of the selected question.",
        ],
        warning_flags=[],
        blocking_flags=[],
    )


def fake_collaboration_provider(prompt: str, schema: dict) -> str:
    assert "PROJECT CRANKSHAFT V5.12.6" in prompt
    assert "Context Node: Protagonist" in prompt
    assert "Owning Workstream: Character System" in prompt
    assert "Lila's past connect to her investigation" in prompt
    assert "What do I know about Lila" in prompt
    assert "response_text" in schema["properties"]

    return json.dumps(
        {
            "response_text": (
                "The available context establishes that Lila investigates a "
                "cover-up linked to her father's disappearance. It does not "
                "yet establish the details of her earlier past, so that premise "
                "should be confirmed or revised by the operator."
            ),
            "grounding_used": [
                "Character System synthesis draft",
                "Accepted Protagonist upward-source summary",
            ],
            "questions_for_operator": [
                "Should Lila's past be directly tied to her father's disappearance?"
            ],
            "suggested_direction": (
                "Keep the investigation/father connection; define or remove "
                "any unsupported backstory assumption."
            ),
            "confidence_note": (
                "Grounded in the attached artifact and accepted child source only."
            ),
        }
    )


def test_live_collaboration_contract_exists() -> None:
    import collaboration_ai

    source = inspect.getsource(collaboration_ai)

    assert (
        GROUNDED_NODE_AI_COLLABORATION_VERSION
        == "v5_12_5_first_grounded_live_ai_collaboration_turn"
    )
    assert "class GroundedNodeAICollaborationTurnResult" in source
    assert "def request_grounded_node_ai_collaboration_turn" in source
    assert "Response-only live AI turn." in source

    print("PASS: live_collaboration_contract_exists")
    print()


def test_prompt_is_grounded_in_selected_node_context_package() -> None:
    prompt = build_grounded_node_ai_collaboration_prompt(
        context_package=make_context_package(),
        operator_query="What do I know about Lila before I answer this?",
    )

    assert "Context Node: Protagonist" in prompt
    assert "Owning Workstream: Character System" in prompt
    assert "Character System — Synthesis Draft" in prompt
    assert "Accepted: True" not in prompt
    assert "Accepted child upward-source context is available." in prompt
    assert "Do not claim a suggestion has been approved or saved." in prompt

    print("PASS: prompt_is_grounded_in_selected_node_context_package")
    print()


def test_fake_provider_returns_grounded_response_only_turn() -> None:
    result = request_grounded_node_ai_collaboration_turn(
        context_package=make_context_package(),
        operator_query="What do I know about Lila before I answer this?",
        response_provider=fake_collaboration_provider,
        provider_source="collaboration_response_provider",
    )

    assert result.succeeded is True
    assert result.context_node_label == "Protagonist"
    assert result.owning_parent_label == "Character System"
    assert "does not yet establish" in result.response_text
    assert len(result.grounding_used) == 2
    assert len(result.questions_for_operator) == 1
    assert result.error_message == ""

    formatted = format_grounded_node_ai_collaboration_turn(result)

    assert "V5.12.5 GROUNDED NODE AI COLLABORATION" in formatted
    assert "NODE AI RESPONSE" in formatted
    assert "No guidance has been approved or written back" in formatted

    print("PASS: fake_provider_returns_grounded_response_only_turn")
    print()


def test_missing_provider_fails_visibly_without_state_writeback() -> None:
    result = request_grounded_node_ai_collaboration_turn(
        context_package=make_context_package(),
        operator_query="Explain this question.",
        response_provider=None,
        provider_source="none",
    )

    assert result.succeeded is False
    assert "no collaboration-capable provider" in result.error_message

    print("PASS: missing_provider_fails_visibly_without_state_writeback")
    print()


def test_ui_reuses_configured_provider_and_adds_one_compact_ai_action() -> None:
    shell_source = inspect.getsource(CrankshaftUIShell)
    build_panel_source = inspect.getsource(CrankshaftUIShell._build_right_panels)
    panel_format_source = inspect.getsource(
        CrankshaftUIShell._format_v5_11_review_collaboration_panel
    )

    assert "PROJECT CRANKSHAFT V5.12.5" in shell_source
    assert "def _v5_12_5_get_grounded_collaboration_provider" in shell_source
    assert "def ask_selected_node_ai_about_review_item" in shell_source
    assert "ai_decomposition_response_provider" in inspect.getsource(
        CrankshaftUIShell._v5_12_5_get_grounded_collaboration_provider
    )

    assert 'text="Ask Node AI"' in build_panel_source
    assert "objective_tree_collaboration_query_entry" in build_panel_source
    assert "Responses are not approved guidance." in build_panel_source
    assert "_v5_12_5_format_live_grounded_collaboration_block" in panel_format_source

    print("PASS: ui_reuses_configured_provider_and_adds_one_compact_ai_action")
    print()


def test_dedicated_provider_outranks_reused_configured_provider() -> None:
    dedicated = lambda prompt, schema: "{}"
    configured = lambda prompt, schema: "{}"

    shell = SimpleNamespace(
        collaboration_response_provider=dedicated,
        ai_decomposition_response_provider=configured,
    )

    provider, source = CrankshaftUIShell._v5_12_5_get_grounded_collaboration_provider(
        shell
    )

    assert provider is dedicated
    assert source == "collaboration_response_provider"

    shell.collaboration_response_provider = None

    provider, source = CrankshaftUIShell._v5_12_5_get_grounded_collaboration_provider(
        shell
    )

    assert provider is configured
    assert source == "ai_decomposition_response_provider"

    print("PASS: dedicated_provider_outranks_reused_configured_provider")
    print()


def test_collaboration_ai_preserves_response_only_boundary() -> None:
    import collaboration_ai

    source = inspect.getsource(collaboration_ai)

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

    for item in forbidden:
        assert item not in source, item

    print("PASS: collaboration_ai_preserves_response_only_boundary")
    print()


def main() -> None:
    test_live_collaboration_contract_exists()
    test_prompt_is_grounded_in_selected_node_context_package()
    test_fake_provider_returns_grounded_response_only_turn()
    test_missing_provider_fails_visibly_without_state_writeback()
    test_ui_reuses_configured_provider_and_adds_one_compact_ai_action()
    test_dedicated_provider_outranks_reused_configured_provider()
    test_collaboration_ai_preserves_response_only_boundary()

    print("=" * 80)
    print("ALL V5.12.5 FIRST GROUNDED LIVE AI COLLABORATION PANEL TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    main()