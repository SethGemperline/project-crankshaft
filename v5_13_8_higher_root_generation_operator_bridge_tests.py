from __future__ import annotations

import inspect
from types import SimpleNamespace

from higher_synthesis_generation import (
    HIGHER_SYNTHESIS_GENERATION_STATUS_GENERATED,
)
from objective_tree_demo_templates import build_default_novel_objective_tree
from upward_synthesis import (
    ParentSynthesisArtifact,
    attach_parent_synthesis_artifact_to_objective_node,
)
from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.13.8
# HIGHER ROOT GENERATION OPERATOR BRIDGE TESTS
# ============================================================
#
# Purpose:
# - Bridge existing UI/tree state to V5.13.7 provider-based higher/root draft generation.
# - Store generated draft candidate on the shell for display.
#
# Boundary:
# - No ObjectiveTree mutation.
# - No root artifact attachment.
# - No approval/save.
# - No question capture.
# - No Node Chat.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.


def find_node_by_label(tree, label: str):
    matches = [
        node
        for node in tree.nodes_by_id.values()
        if node.label == label
    ]

    assert matches, f"Missing node label: {label}"
    return matches[0]


def make_parent_artifact(workstream, marker: str) -> ParentSynthesisArtifact:
    return ParentSynthesisArtifact(
        artifact_id=f"artifact_{marker}_v5_13_8",
        owner_objective_node_id=workstream.objective_node_id,
        artifact_type="Parent Synthesis Artifact",
        title=f"{workstream.label} — Parent Artifact",
        integrated_summary=(
            f"{workstream.label} contributes UI-bridged higher synthesis "
            f"material for marker {marker}."
        ),
        accepted_facts=[
            f"{workstream.label} bridge fact one.",
            f"{workstream.label} bridge fact two.",
        ],
        resolved_conflicts=[],
        unresolved_questions=[
            "Optional maintenance-only question that must not interrupt bridge generation."
        ],
        revision_requests=[],
        recommended_next_actions=[
            "Use this workstream in the generated root draft candidate."
        ],
        source_child_packet_refs=[
            f"packet_{marker}_child_1",
            f"packet_{marker}_child_2",
        ],
        operator_approval_ref=f"operator_approval_{marker}_v5_13_8",
        created_at="2026-05-30T00:00:00+00:00",
        provider_run_ref=f"provider_run_{marker}_v5_13_8",
        metadata={
            "v5_13_8_fixture": True,
        },
    )


def attach_workstream_artifact(tree, label: str, marker: str):
    workstream = find_node_by_label(tree, label)
    artifact = make_parent_artifact(workstream, marker)

    result = attach_parent_synthesis_artifact_to_objective_node(
        tree=tree,
        objective_node_id=workstream.objective_node_id,
        artifact=artifact,
        operator_approval_ref=f"attach_{marker}_v5_13_8",
        notes="V5.13.8 higher root generation operator bridge fixture.",
        attached_at="2026-05-30T00:05:00+00:00",
    )

    assert result.attached is True
    return workstream, artifact, result


def attach_three_workstream_artifacts(tree):
    attach_workstream_artifact(tree, "Story Foundation", "story_foundation")
    attach_workstream_artifact(tree, "Character System", "character_system")
    attach_workstream_artifact(
        tree,
        "Plot and Chapter Structure",
        "plot_structure",
    )


def fake_higher_synthesis_provider(prompt: str) -> str:
    assert "PROJECT CRANKSHAFT V5.13.7" in prompt
    assert "Story Foundation" in prompt
    assert "Character System" in prompt
    assert "Plot and Chapter Structure" in prompt
    assert "operator review" in prompt.lower()

    return (
        "V5.13.8 UI-bridged generated root draft candidate. "
        "Story Foundation supplies the premise, Character System supplies "
        "the people and conflict pressure, and Plot and Chapter Structure "
        "supplies escalation and payoff. This remains an operator-review "
        "candidate only."
    )


def make_shell_stub(tree, provider=fake_higher_synthesis_provider):
    return SimpleNamespace(
        objective_tree_state=tree,
        selected_objective_node_id=find_node_by_label(
            tree,
            "Story Outline",
        ).objective_node_id,
        latest_higher_synthesis_packet=None,
        latest_higher_synthesis_generation_result=None,
        latest_higher_synthesis_generation_message="",
        higher_synthesis_response_provider=provider,
        drawer_lines=[],
        _append_drawer_line=lambda message: None,
    )


def test_operator_bridge_helpers_exist() -> None:
    source = inspect.getsource(CrankshaftUIShell)

    assert "_v5_13_8_provider_callable_for_higher_synthesis" in source
    assert "_v5_13_8_generate_higher_root_draft_candidate" in source
    assert "_format_v5_13_8_higher_root_generation_result" in source
    assert "V5.13.8 Higher Root Generation Operator Bridge" in source

    print("PASS: operator_bridge_helpers_exist")
    print()


def test_operator_bridge_uses_configured_provider_and_stores_generated_result() -> None:
    tree = build_default_novel_objective_tree()
    attach_three_workstream_artifacts(tree)

    shell = make_shell_stub(tree)

    result = CrankshaftUIShell._v5_13_8_generate_higher_root_draft_candidate(
        shell
    )

    assert result.generated is True
    assert result.status == HIGHER_SYNTHESIS_GENERATION_STATUS_GENERATED
    assert result.draft is not None

    assert shell.latest_higher_synthesis_packet is not None
    assert shell.latest_higher_synthesis_generation_result is result
    assert (
        shell.latest_higher_synthesis_generation_message
        == result.message
    )

    assert "Story Foundation" in result.draft.workstream_source_labels
    assert "Character System" in result.draft.workstream_source_labels
    assert "Plot and Chapter Structure" in result.draft.workstream_source_labels
    assert result.draft.attached_to_objective_tree is False
    assert result.draft.question_interruption_required is False

    print("PASS: operator_bridge_uses_configured_provider_and_stores_generated_result")
    print()


def test_operator_bridge_blocks_without_ready_packet() -> None:
    tree = build_default_novel_objective_tree()

    attach_workstream_artifact(tree, "Story Foundation", "story_foundation")
    attach_workstream_artifact(tree, "Character System", "character_system")

    shell = make_shell_stub(tree)

    result = CrankshaftUIShell._v5_13_8_generate_higher_root_draft_candidate(
        shell
    )

    assert result.generated is False
    assert result.draft is None
    assert "higher_synthesis_packet_not_ready_for_generation" in result.blocking_flags

    print("PASS: operator_bridge_blocks_without_ready_packet")
    print()


def test_operator_bridge_blocks_without_configured_provider() -> None:
    tree = build_default_novel_objective_tree()
    attach_three_workstream_artifacts(tree)

    shell = make_shell_stub(tree, provider=None)

    result = CrankshaftUIShell._v5_13_8_generate_higher_root_draft_candidate(
        shell
    )

    assert result.generated is False
    assert result.draft is None
    assert "provider_not_callable" in result.blocking_flags

    print("PASS: operator_bridge_blocks_without_configured_provider")
    print()


def test_operator_bridge_formatter_surfaces_generated_candidate() -> None:
    tree = build_default_novel_objective_tree()
    attach_three_workstream_artifacts(tree)

    shell = make_shell_stub(tree)

    CrankshaftUIShell._v5_13_8_generate_higher_root_draft_candidate(shell)

    formatted = CrankshaftUIShell._format_v5_13_8_higher_root_generation_result(
        shell
    )

    assert "V5.13.7 HIGHER SYNTHESIS GENERATION RESULT" in formatted
    assert "Generated: True" in formatted
    assert "V5.13.7 PROVIDER-GENERATED HIGHER ROOT DRAFT" in formatted
    assert "UI-bridged generated root draft candidate" in formatted
    assert "Attached to ObjectiveTree: False" in formatted
    assert "Question Interruption Required: False" in formatted

    print("PASS: operator_bridge_formatter_surfaces_generated_candidate")
    print()


def test_existing_surfaces_reference_v5_13_8_without_new_button_wall() -> None:
    status_source = inspect.getsource(
        CrankshaftUIShell._format_accepted_output_parent_synthesis_status
    )
    preview_source = inspect.getsource(
        CrankshaftUIShell._format_parent_synthesis_packet_preview_window_content
    )
    build_source = inspect.getsource(
        CrankshaftUIShell._build_right_panels
    )

    assert "_format_v5_13_8_higher_root_generation_result" in status_source
    assert "_format_v5_13_8_higher_root_generation_result" in preview_source
    assert "V5.13.8 HIGHER ROOT GENERATION RESULT" in preview_source

    # V5.13.11 intentionally adds exactly one manual trigger for the
    # V5.13.8 generation bridge. This older V5.13.8 test should still
    # protect against a button wall, but must allow that one explicit action.
    # V5.13.11 intentionally adds one manual generation trigger.
    # V5.13.12 intentionally adds one manual attachment trigger.
    # This older V5.13.8 guard now protects against a button wall while
    # allowing those two explicit root-level operator actions.
    assert build_source.count("Generate Higher Root Draft") == 1
    assert build_source.count("Attach Higher Root Draft") == 1
    assert "Root Generation Button" not in build_source
    assert "Higher Root Button" not in build_source
    assert "Generate And Attach Root" not in build_source
    assert "Auto Generate Root" not in build_source
    assert "Auto Attach Root" not in build_source

    print("PASS: existing_surfaces_reference_v5_13_8_without_new_button_wall")
    print()


def test_operator_bridge_preserves_no_mutation_or_question_boundary() -> None:
    helper_source = inspect.getsource(
        CrankshaftUIShell._v5_13_8_generate_higher_root_draft_candidate
    )

    forbidden = [
        "attach_parent_synthesis_artifact_to_objective_node(",
        "capture_parent_synthesis_review_items_on_attached_artifact(",
        "request_grounded_node_ai_collaboration_turn(",
        "capture_approved_guidance_from_conversation(",
        "create_runtime_task(",
        "execute_runtime_task",
        "build_runtime_topology_from_cycle(",
        "add_child_node(",
    ]

    for forbidden_text in forbidden:
        assert forbidden_text not in helper_source, forbidden_text

    print("PASS: operator_bridge_preserves_no_mutation_or_question_boundary")
    print()


def main() -> None:
    test_operator_bridge_helpers_exist()
    test_operator_bridge_uses_configured_provider_and_stores_generated_result()
    test_operator_bridge_blocks_without_ready_packet()
    test_operator_bridge_blocks_without_configured_provider()
    test_operator_bridge_formatter_surfaces_generated_candidate()
    test_existing_surfaces_reference_v5_13_8_without_new_button_wall()
    test_operator_bridge_preserves_no_mutation_or_question_boundary()

    print("=" * 80)
    print("ALL V5.13.8 HIGHER ROOT GENERATION OPERATOR BRIDGE TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    main()