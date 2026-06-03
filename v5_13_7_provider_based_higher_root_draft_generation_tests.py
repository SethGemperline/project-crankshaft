from __future__ import annotations

import inspect

from higher_synthesis import build_higher_synthesis_packet_from_tree
from higher_synthesis_generation import (
    HIGHER_SYNTHESIS_GENERATION_STATUS_GENERATED,
    HIGHER_SYNTHESIS_GENERATION_VERSION,
    build_higher_synthesis_generation_prompt_from_packet,
    format_higher_synthesis_generation_result,
    generate_higher_synthesis_root_draft_from_packet,
    validate_higher_synthesis_generated_root_draft,
)
from objective_tree_demo_templates import build_default_novel_objective_tree
from upward_synthesis import (
    ParentSynthesisArtifact,
    attach_parent_synthesis_artifact_to_objective_node,
)


# ============================================================
# PROJECT CRANKSHAFT V5.13.7
# PROVIDER-BASED HIGHER ROOT DRAFT GENERATION TESTS
# ============================================================
#
# Purpose:
# - Generate a higher/root draft candidate from a ready higher synthesis packet.
# - Prove multiple preserved workstream artifacts can drive a provider prompt.
#
# Boundary:
# - No ObjectiveTree mutation.
# - No root artifact attachment.
# - No operator approval/save.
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
        artifact_id=f"artifact_{marker}_v5_13_7",
        owner_objective_node_id=workstream.objective_node_id,
        artifact_type="Parent Synthesis Artifact",
        title=f"{workstream.label} — Parent Artifact",
        integrated_summary=(
            f"{workstream.label} contributes distinct material for provider "
            f"root synthesis marker {marker}."
        ),
        accepted_facts=[
            f"{workstream.label} preserved provider fact one.",
            f"{workstream.label} preserved provider fact two.",
        ],
        resolved_conflicts=[],
        unresolved_questions=[
            "Optional maintenance-only question that must not interrupt generation."
        ],
        revision_requests=[],
        recommended_next_actions=[
            "Use this workstream in provider-based higher synthesis."
        ],
        source_child_packet_refs=[
            f"packet_{marker}_child_1",
            f"packet_{marker}_child_2",
        ],
        operator_approval_ref=f"operator_approval_{marker}_v5_13_7",
        created_at="2026-05-30T00:00:00+00:00",
        provider_run_ref=f"provider_run_{marker}_v5_13_7",
        metadata={
            "v5_13_7_fixture": True,
        },
    )


def attach_workstream_artifact(tree, label: str, marker: str):
    workstream = find_node_by_label(tree, label)
    artifact = make_parent_artifact(workstream, marker)

    result = attach_parent_synthesis_artifact_to_objective_node(
        tree=tree,
        objective_node_id=workstream.objective_node_id,
        artifact=artifact,
        operator_approval_ref=f"attach_{marker}_v5_13_7",
        notes="V5.13.7 provider higher synthesis fixture.",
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
    assert "Do not invent review questions" in prompt

    return (
        "Generated Root Draft Candidate:\n\n"
        "The novel centers on a coherent premise, a defined protagonist system, "
        "and a structured plot escalation. Story Foundation supplies the promise "
        "and thematic container; Character System supplies protagonist pressure, "
        "opposition, and supporting relationships; Plot and Chapter Structure "
        "supplies act-level motion and payoff logic.\n\n"
        "This is an operator-review draft candidate, not a final approved root artifact."
    )


def test_provider_generation_contract_exists() -> None:
    import higher_synthesis_generation

    source = inspect.getsource(higher_synthesis_generation)

    assert (
        HIGHER_SYNTHESIS_GENERATION_VERSION
        == "v5_13_7_provider_based_higher_root_draft_generation"
    )
    assert "class HigherSynthesisGeneratedRootDraft" in source
    assert "def build_higher_synthesis_generation_prompt_from_packet" in source
    assert "def generate_higher_synthesis_root_draft_from_packet" in source
    assert "No ObjectiveTree mutation." in source

    print("PASS: provider_generation_contract_exists")
    print()


def test_ready_packet_builds_provider_prompt_with_three_workstreams() -> None:
    tree = build_default_novel_objective_tree()
    attach_three_workstream_artifacts(tree)

    packet = build_higher_synthesis_packet_from_tree(
        tree=tree,
        packet_id="packet_prompt_v5_13_7",
        created_at="2026-05-30T00:10:00+00:00",
    )

    prompt = build_higher_synthesis_generation_prompt_from_packet(packet)

    assert "PROJECT CRANKSHAFT V5.13.7" in prompt
    assert "Root Objective:" in prompt
    assert (
        "Write a Novel" in prompt
        or "Story Outline" in prompt
    )
    assert "Story Foundation" in prompt
    assert "Character System" in prompt
    assert "Plot and Chapter Structure" in prompt
    assert "Do not flatten" not in prompt
    assert "Do not invent review questions" in prompt
    assert "operator review" in prompt.lower()

    print("PASS: ready_packet_builds_provider_prompt_with_three_workstreams")
    print()


def test_fake_provider_generates_unattached_root_draft_candidate() -> None:
    tree = build_default_novel_objective_tree()
    attach_three_workstream_artifacts(tree)

    packet = build_higher_synthesis_packet_from_tree(
        tree=tree,
        packet_id="packet_provider_v5_13_7",
        created_at="2026-05-30T00:10:00+00:00",
    )

    result = generate_higher_synthesis_root_draft_from_packet(
        packet=packet,
        provider=fake_higher_synthesis_provider,
        provider_name="fake_higher_synthesis_provider",
        draft_id="generated_root_draft_v5_13_7",
        provider_run_ref="provider_run_v5_13_7",
        created_at="2026-05-30T00:20:00+00:00",
    )

    assert result.generated is True
    assert result.status == HIGHER_SYNTHESIS_GENERATION_STATUS_GENERATED
    assert result.draft is not None

    draft = result.draft

    assert draft.draft_id == "generated_root_draft_v5_13_7"
    assert draft.source_packet_id == "packet_provider_v5_13_7"
    assert draft.root_label in (
        "Write a Novel",
        "Story Outline",
    )
    assert draft.ready_for_operator_review is True
    assert draft.attached_to_objective_tree is False
    assert draft.question_interruption_required is False
    assert "Story Foundation" in draft.workstream_source_labels
    assert "Character System" in draft.workstream_source_labels
    assert "Plot and Chapter Structure" in draft.workstream_source_labels
    assert "Generated Root Draft Candidate" in draft.generated_content
    assert "operator-review draft candidate" in draft.generated_content

    validation = validate_higher_synthesis_generated_root_draft(draft)

    assert validation.is_valid is True
    assert validation.blocking_flags == []

    print("PASS: fake_provider_generates_unattached_root_draft_candidate")
    print()


def test_insufficient_packet_blocks_provider_generation() -> None:
    tree = build_default_novel_objective_tree()

    attach_workstream_artifact(tree, "Story Foundation", "story_foundation")
    attach_workstream_artifact(tree, "Character System", "character_system")

    packet = build_higher_synthesis_packet_from_tree(
        tree=tree,
        packet_id="packet_two_inputs_v5_13_7",
        created_at="2026-05-30T00:10:00+00:00",
    )

    result = generate_higher_synthesis_root_draft_from_packet(
        packet=packet,
        provider=fake_higher_synthesis_provider,
        provider_name="fake_higher_synthesis_provider",
    )

    assert result.generated is False
    assert result.draft is None
    assert "higher_synthesis_packet_not_ready_for_generation" in result.blocking_flags

    print("PASS: insufficient_packet_blocks_provider_generation")
    print()


def test_generation_formatter_shows_draft_and_boundary() -> None:
    tree = build_default_novel_objective_tree()
    attach_three_workstream_artifacts(tree)

    packet = build_higher_synthesis_packet_from_tree(
        tree=tree,
        packet_id="packet_format_v5_13_7",
        created_at="2026-05-30T00:10:00+00:00",
    )

    result = generate_higher_synthesis_root_draft_from_packet(
        packet=packet,
        provider=fake_higher_synthesis_provider,
        provider_name="fake_higher_synthesis_provider",
        draft_id="generated_root_draft_format_v5_13_7",
        provider_run_ref="provider_run_format_v5_13_7",
    )

    formatted = format_higher_synthesis_generation_result(result)

    assert "V5.13.7 HIGHER SYNTHESIS GENERATION RESULT" in formatted
    assert "Generated: True" in formatted
    assert "V5.13.7 PROVIDER-GENERATED HIGHER ROOT DRAFT" in formatted
    assert "Generated Root Draft Candidate" in formatted
    assert "Attached to ObjectiveTree: False" in formatted
    assert "Question Interruption Required: False" in formatted
    assert "not attached to the ObjectiveTree" in formatted

    print("PASS: generation_formatter_shows_draft_and_boundary")
    print()


def test_provider_generation_preserves_no_mutation_or_question_boundary() -> None:
    import higher_synthesis_generation

    source = inspect.getsource(higher_synthesis_generation)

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
        assert forbidden_text not in source, forbidden_text

    print("PASS: provider_generation_preserves_no_mutation_or_question_boundary")
    print()


def main() -> None:
    test_provider_generation_contract_exists()
    test_ready_packet_builds_provider_prompt_with_three_workstreams()
    test_fake_provider_generates_unattached_root_draft_candidate()
    test_insufficient_packet_blocks_provider_generation()
    test_generation_formatter_shows_draft_and_boundary()
    test_provider_generation_preserves_no_mutation_or_question_boundary()

    print("=" * 80)
    print("ALL V5.13.7 PROVIDER-BASED HIGHER ROOT DRAFT GENERATION TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    main()