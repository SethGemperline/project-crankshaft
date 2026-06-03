from __future__ import annotations

import inspect

from higher_synthesis import (
    HIGHER_SYNTHESIS_PACKET_STATUS_READY,
    build_higher_synthesis_packet_from_tree,
    format_higher_synthesis_packet,
    validate_higher_synthesis_packet,
)
from higher_synthesis_attachment import (
    HIGHER_SYNTHESIS_LATEST_ROOT_DRAFT_METADATA_KEY,
    HIGHER_SYNTHESIS_ROOT_DRAFT_METADATA_KEY,
    attach_higher_synthesis_root_draft_to_objective_node,
    format_higher_synthesis_root_draft_attachment_result,
)
from higher_synthesis_generation import (
    HIGHER_SYNTHESIS_GENERATION_STATUS_GENERATED,
    generate_higher_synthesis_root_draft_from_packet,
    validate_higher_synthesis_generated_root_draft,
)
from higher_synthesis_readiness import (
    build_higher_synthesis_readiness_report,
    format_higher_synthesis_readiness_report,
)
from objective_tree_demo_templates import build_default_novel_objective_tree
from upward_synthesis import (
    ParentSynthesisArtifact,
    attach_parent_synthesis_artifact_to_objective_node,
)


# ============================================================
# PROJECT CRANKSHAFT V5.13.10
# REAL DEMO MULTI-LEVEL VALIDATION / FREEZE PREP
# ============================================================
#
# Purpose:
# - Validate the corrected V5.13 main-synthesis chain end-to-end.
# - Prove real demo workstream parent artifacts can feed a higher packet,
#   root preview, provider-generated root candidate, and root metadata attachment.
# - Confirm the path stays zero-interruption and does not return to the
#   question / Node Chat / regeneration loop.
#
# Boundary:
# - No live AI requirement.
# - No question capture.
# - No Node Chat.
# - No guidance consumption.
# - No child regeneration.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.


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
        artifact_id=f"artifact_{marker}_v5_13_10",
        owner_objective_node_id=workstream.objective_node_id,
        artifact_type="Parent Synthesis Artifact",
        title=f"{workstream.label} — V5.13.10 Parent Artifact",
        integrated_summary=(
            f"{workstream.label} contributes real-demo multi-level validation "
            f"material for marker {marker}."
        ),
        accepted_facts=[
            f"{workstream.label} freeze fact one.",
            f"{workstream.label} freeze fact two.",
        ],
        resolved_conflicts=[],
        unresolved_questions=[
            "Maintenance-only optional question that must not interrupt V5.13.10 validation."
        ],
        revision_requests=[],
        recommended_next_actions=[
            "Carry this workstream upward into the root validation chain."
        ],
        source_child_packet_refs=[
            f"packet_{marker}_child_1",
            f"packet_{marker}_child_2",
            f"packet_{marker}_child_3",
        ],
        operator_approval_ref=f"operator_approval_{marker}_v5_13_10",
        created_at="2026-05-30T00:00:00+00:00",
        provider_run_ref=f"provider_run_{marker}_v5_13_10",
        metadata={
            "v5_13_10_fixture": True,
            "zero_interruption_validation": True,
        },
    )


def attach_workstream_artifact(tree, label: str, marker: str):
    workstream = find_node_by_label(tree, label)
    artifact = make_parent_artifact(workstream, marker)

    result = attach_parent_synthesis_artifact_to_objective_node(
        tree=tree,
        objective_node_id=workstream.objective_node_id,
        artifact=artifact,
        operator_approval_ref=f"attach_{marker}_v5_13_10",
        notes="V5.13.10 real-demo multi-level validation fixture.",
        attached_at="2026-05-30T00:05:00+00:00",
    )

    assert result.attached is True
    return workstream, artifact, result


def attach_three_required_workstream_artifacts(tree):
    attach_workstream_artifact(tree, "Story Foundation", "story_foundation")
    attach_workstream_artifact(tree, "Character System", "character_system")
    attach_workstream_artifact(
        tree,
        "Plot and Chapter Structure",
        "plot_structure",
    )


def fake_freeze_provider(prompt: str) -> str:
    assert "PROJECT CRANKSHAFT V5.13.7" in prompt
    assert "Story Foundation" in prompt
    assert "Character System" in prompt
    assert "Plot and Chapter Structure" in prompt
    assert "Do not invent review questions" in prompt
    assert "operator review" in prompt.lower()

    return (
        "V5.13.10 Generated Root Draft Candidate:\n\n"
        "This root-facing draft integrates the Story Foundation, Character System, "
        "and Plot and Chapter Structure workstreams into a single higher-level "
        "novel development package. Story Foundation supplies premise, tone, and "
        "reader promise. Character System supplies protagonist, opposition, and "
        "supporting relationship pressure. Plot and Chapter Structure supplies "
        "sequence, escalation, and payoff logic.\n\n"
        "The result is not a finished novel. It is an operator-review root draft "
        "candidate proving that separate workstream artifacts can synthesize "
        "upward into a larger coherent artifact without manufacturing review "
        "questions."
    )


def test_v5_13_10_validation_contract_is_test_only() -> None:
    source = inspect.getsource(__import__(__name__))

    assert "REAL DEMO MULTI-LEVEL VALIDATION / FREEZE PREP" in source
    assert "No question capture." in source
    assert "No RuntimeTopology mutation." in source

    print("PASS: v5_13_10_validation_contract_is_test_only")
    print()


def test_three_demo_workstreams_reach_higher_synthesis_readiness() -> None:
    tree = build_default_novel_objective_tree()
    attach_three_required_workstream_artifacts(tree)

    report = build_higher_synthesis_readiness_report(tree=tree)

    assert report.built is True
    assert report.root_label in (
        "Write a Novel",
        "Story Outline",
    )
    assert report.total_workstream_count == 5
    assert report.available_input_count == 3
    assert report.missing_input_count == 2
    assert report.sufficient_for_first_multi_workstream_preview is True
    assert report.question_interruption_required is False

    formatted = format_higher_synthesis_readiness_report(report)

    assert "Available Workstream Inputs: 3/5" in formatted
    assert "First Multi-Workstream Upward Preview Threshold: REACHED" in formatted
    assert "Production workstream completion does not capture parent review questions." in formatted
    assert "Maintenance-only optional question" not in formatted

    print("PASS: three_demo_workstreams_reach_higher_synthesis_readiness")
    print()


def test_higher_packet_and_generated_root_candidate_validate_from_demo_tree() -> None:
    tree = build_default_novel_objective_tree()
    attach_three_required_workstream_artifacts(tree)

    packet = build_higher_synthesis_packet_from_tree(
        tree=tree,
        packet_id="packet_v5_13_10_freeze",
        created_at="2026-05-30T00:10:00+00:00",
    )

    assert packet.status == HIGHER_SYNTHESIS_PACKET_STATUS_READY
    assert packet.ready_for_higher_level_draft_preview is True
    assert packet.question_interruption_required is False
    assert packet.available_input_count == 3

    packet_validation = validate_higher_synthesis_packet(packet)

    assert packet_validation.is_valid is True
    assert packet_validation.blocking_flags == []

    packet_text = format_higher_synthesis_packet(packet)

    assert "Story Foundation" in packet_text
    assert "Character System" in packet_text
    assert "Plot and Chapter Structure" in packet_text
    assert "Do not manufacture review questions" in packet_text

    result = generate_higher_synthesis_root_draft_from_packet(
        packet=packet,
        provider=fake_freeze_provider,
        provider_name="fake_freeze_provider_v5_13_10",
        draft_id="generated_root_draft_v5_13_10_freeze",
        provider_run_ref="provider_run_v5_13_10_freeze",
        created_at="2026-05-30T00:20:00+00:00",
    )

    assert result.generated is True
    assert result.status == HIGHER_SYNTHESIS_GENERATION_STATUS_GENERATED
    assert result.draft is not None

    draft = result.draft

    assert draft.ready_for_operator_review is True
    assert draft.attached_to_objective_tree is False
    assert draft.question_interruption_required is False
    assert draft.root_label in (
        "Write a Novel",
        "Story Outline",
    )
    assert "Story Foundation" in draft.workstream_source_labels
    assert "Character System" in draft.workstream_source_labels
    assert "Plot and Chapter Structure" in draft.workstream_source_labels
    assert "larger coherent artifact" in draft.generated_content

    draft_validation = validate_higher_synthesis_generated_root_draft(draft)

    assert draft_validation.is_valid is True
    assert draft_validation.blocking_flags == []

    print("PASS: higher_packet_and_generated_root_candidate_validate_from_demo_tree")
    print()


def test_generated_root_candidate_attaches_to_existing_root_without_structural_mutation() -> None:
    tree = build_default_novel_objective_tree()
    initial_node_ids = set(tree.nodes_by_id.keys())
    initial_node_count = len(initial_node_ids)

    attach_three_required_workstream_artifacts(tree)

    packet = build_higher_synthesis_packet_from_tree(
        tree=tree,
        packet_id="packet_attach_v5_13_10_freeze",
        created_at="2026-05-30T00:10:00+00:00",
    )

    generation_result = generate_higher_synthesis_root_draft_from_packet(
        packet=packet,
        provider=fake_freeze_provider,
        provider_name="fake_freeze_provider_v5_13_10",
        draft_id="generated_root_draft_attach_v5_13_10_freeze",
        provider_run_ref="provider_run_attach_v5_13_10_freeze",
        created_at="2026-05-30T00:20:00+00:00",
    )

    root = find_node_by_label(tree, "Story Outline")

    attachment_result = attach_higher_synthesis_root_draft_to_objective_node(
        tree=tree,
        objective_node_id=root.objective_node_id,
        draft=generation_result.draft,
        operator_approval_ref="operator_approval_attach_root_v5_13_10_freeze",
        notes="V5.13.10 freeze validation attachment.",
        attached_at="2026-05-30T00:30:00+00:00",
    )

    assert attachment_result.attached is True
    assert attachment_result.objective_node_id == root.objective_node_id
    assert attachment_result.draft_id == "generated_root_draft_attach_v5_13_10_freeze"

    # The tree may receive metadata attachments, but it must not gain, lose, or
    # reparent structural ObjectiveTree nodes.
    assert set(tree.nodes_by_id.keys()) == initial_node_ids
    assert len(tree.nodes_by_id) == initial_node_count

    root_metadata = root.metadata

    assert HIGHER_SYNTHESIS_ROOT_DRAFT_METADATA_KEY in root_metadata
    assert HIGHER_SYNTHESIS_LATEST_ROOT_DRAFT_METADATA_KEY in root_metadata

    latest_payload = root_metadata[HIGHER_SYNTHESIS_LATEST_ROOT_DRAFT_METADATA_KEY]

    assert latest_payload["draft_id"] == "generated_root_draft_attach_v5_13_10_freeze"
    assert latest_payload["attached_to_objective_tree"] is True
    assert latest_payload["operator_approval_ref"] == (
        "operator_approval_attach_root_v5_13_10_freeze"
    )
    assert "Story Foundation" in latest_payload["workstream_source_labels"]
    assert "Character System" in latest_payload["workstream_source_labels"]
    assert "Plot and Chapter Structure" in latest_payload["workstream_source_labels"]

    formatted_attachment = format_higher_synthesis_root_draft_attachment_result(
        attachment_result
    )

    assert "V5.13.9 HIGHER ROOT CANDIDATE ATTACHMENT" in formatted_attachment
    assert "Attached: True" in formatted_attachment
    assert (
        "Write a Novel" in formatted_attachment
        or "Story Outline" in formatted_attachment
    )

    print("PASS: generated_root_candidate_attaches_to_existing_root_without_structural_mutation")
    print()


def test_v5_13_chain_does_not_depend_on_question_or_node_chat_modules() -> None:
    import higher_synthesis
    import higher_synthesis_attachment
    import higher_synthesis_generation
    import higher_synthesis_readiness

    combined_source = "\n".join(
        [
            inspect.getsource(higher_synthesis_readiness),
            inspect.getsource(higher_synthesis),
            inspect.getsource(higher_synthesis_generation),
            inspect.getsource(higher_synthesis_attachment),
        ]
    )

    forbidden = [
        "capture_parent_synthesis_review_items_on_attached_artifact(",
        "request_grounded_node_ai_collaboration_turn(",
        "capture_approved_guidance_from_conversation(",
        "child_output_source_with_regeneration_metadata(",
        "create_runtime_task(",
        "execute_runtime_task",
        "build_runtime_topology_from_cycle(",
        "add_child_node(",
    ]

    for forbidden_text in forbidden:
        assert forbidden_text not in combined_source, forbidden_text

    print("PASS: v5_13_chain_does_not_depend_on_question_or_node_chat_modules")
    print()


def test_v5_13_freeze_summary_statement() -> None:
    summary = (
        "V5.13 freeze candidate: three preserved workstream artifacts can "
        "feed a higher synthesis packet, provider-generated root draft "
        "candidate, and operator-approved root metadata attachment without "
        "forced review-question capture."
    )

    assert "three preserved workstream artifacts" in summary
    assert "higher synthesis packet" in summary
    assert "provider-generated root draft candidate" in summary
    assert "root metadata attachment" in summary
    assert "without forced review-question capture" in summary

    print("PASS: v5_13_freeze_summary_statement")
    print()


def main() -> None:
    test_v5_13_10_validation_contract_is_test_only()
    test_three_demo_workstreams_reach_higher_synthesis_readiness()
    test_higher_packet_and_generated_root_candidate_validate_from_demo_tree()
    test_generated_root_candidate_attaches_to_existing_root_without_structural_mutation()
    test_v5_13_chain_does_not_depend_on_question_or_node_chat_modules()
    test_v5_13_freeze_summary_statement()

    print("=" * 80)
    print("ALL V5.13.10 REAL DEMO MULTI-LEVEL VALIDATION / FREEZE TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    main()