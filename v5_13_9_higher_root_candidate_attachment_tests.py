from __future__ import annotations

import inspect
from types import SimpleNamespace

from higher_synthesis import build_higher_synthesis_packet_from_tree
from higher_synthesis_attachment import (
    HIGHER_SYNTHESIS_LATEST_ROOT_DRAFT_METADATA_KEY,
    HIGHER_SYNTHESIS_ROOT_DRAFT_ATTACHMENT_VERSION,
    HIGHER_SYNTHESIS_ROOT_DRAFT_METADATA_KEY,
    attach_higher_synthesis_root_draft_to_objective_node,
    format_higher_synthesis_root_draft_attachment_result,
)
from higher_synthesis_generation import (
    generate_higher_synthesis_root_draft_from_packet,
)
from objective_tree_demo_templates import build_default_novel_objective_tree
from upward_synthesis import (
    ParentSynthesisArtifact,
    attach_parent_synthesis_artifact_to_objective_node,
)
from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.13.9
# HIGHER ROOT CANDIDATE ATTACHMENT TESTS
# ============================================================
#
# Purpose:
# - Attach an operator-approved generated higher/root draft candidate to the
#   existing root ObjectiveTree node metadata.
# - Preserve source packet, provider, workstream, and approval provenance.
#
# Boundary:
# - No AI call in attachment.
# - No generation in attachment.
# - No question capture.
# - No Node Chat.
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
        artifact_id=f"artifact_{marker}_v5_13_9",
        owner_objective_node_id=workstream.objective_node_id,
        artifact_type="Parent Synthesis Artifact",
        title=f"{workstream.label} — Parent Artifact",
        integrated_summary=(
            f"{workstream.label} contributes attachment-test material "
            f"for marker {marker}."
        ),
        accepted_facts=[
            f"{workstream.label} attachment fact one.",
            f"{workstream.label} attachment fact two.",
        ],
        resolved_conflicts=[],
        unresolved_questions=[
            "Optional maintenance-only question that must not interrupt attachment."
        ],
        revision_requests=[],
        recommended_next_actions=[
            "Use this workstream in the generated root draft candidate."
        ],
        source_child_packet_refs=[
            f"packet_{marker}_child_1",
            f"packet_{marker}_child_2",
        ],
        operator_approval_ref=f"operator_approval_{marker}_v5_13_9",
        created_at="2026-05-30T00:00:00+00:00",
        provider_run_ref=f"provider_run_{marker}_v5_13_9",
        metadata={
            "v5_13_9_fixture": True,
        },
    )


def attach_workstream_artifact(tree, label: str, marker: str):
    workstream = find_node_by_label(tree, label)
    artifact = make_parent_artifact(workstream, marker)

    result = attach_parent_synthesis_artifact_to_objective_node(
        tree=tree,
        objective_node_id=workstream.objective_node_id,
        artifact=artifact,
        operator_approval_ref=f"attach_{marker}_v5_13_9",
        notes="V5.13.9 higher root attachment fixture.",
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


def fake_provider(prompt: str) -> str:
    assert "Story Foundation" in prompt
    assert "Character System" in prompt
    assert "Plot and Chapter Structure" in prompt

    return (
        "Generated root draft candidate for attachment testing. "
        "It integrates premise, characters, and plot structure into a "
        "single operator-review root draft."
    )


def build_generated_draft(tree):
    packet = build_higher_synthesis_packet_from_tree(
        tree=tree,
        packet_id="packet_attach_v5_13_9",
        created_at="2026-05-30T00:10:00+00:00",
    )

    result = generate_higher_synthesis_root_draft_from_packet(
        packet=packet,
        provider=fake_provider,
        provider_name="fake_provider_v5_13_9",
        draft_id="generated_root_draft_attach_v5_13_9",
        provider_run_ref="provider_run_attach_v5_13_9",
        created_at="2026-05-30T00:15:00+00:00",
    )

    assert result.generated is True
    assert result.draft is not None

    return result.draft


def test_attachment_contract_exists() -> None:
    import higher_synthesis_attachment

    source = inspect.getsource(higher_synthesis_attachment)

    assert (
        HIGHER_SYNTHESIS_ROOT_DRAFT_ATTACHMENT_VERSION
        == "v5_13_9_higher_root_candidate_attachment_contract"
    )
    assert "class HigherSynthesisRootDraftAttachmentResult" in source
    assert "def attach_higher_synthesis_root_draft_to_objective_node" in source
    assert "def format_higher_synthesis_root_draft_attachment_result" in source
    assert "No RuntimeTopology mutation." in source

    print("PASS: attachment_contract_exists")
    print()


def test_operator_approved_root_draft_attaches_to_root_metadata() -> None:
    tree = build_default_novel_objective_tree()
    attach_three_workstream_artifacts(tree)

    root = find_node_by_label(tree, "Story Outline")
    draft = build_generated_draft(tree)

    result = attach_higher_synthesis_root_draft_to_objective_node(
        tree=tree,
        objective_node_id=root.objective_node_id,
        draft=draft,
        operator_approval_ref="operator_approval_attach_root_v5_13_9",
        notes="Attach generated root draft candidate for test.",
        attached_at="2026-05-30T00:20:00+00:00",
    )

    assert result.attached is True
    assert result.objective_node_id == root.objective_node_id
    assert result.objective_node_label in (
        "Write a Novel",
        "Story Outline",
    )
    assert result.draft_id == "generated_root_draft_attach_v5_13_9"
    assert result.operator_approval_ref == "operator_approval_attach_root_v5_13_9"
    assert result.source_packet_id == "packet_attach_v5_13_9"
    assert result.provider_run_ref == "provider_run_attach_v5_13_9"

    root_metadata = root.metadata

    assert HIGHER_SYNTHESIS_ROOT_DRAFT_METADATA_KEY in root_metadata
    assert HIGHER_SYNTHESIS_LATEST_ROOT_DRAFT_METADATA_KEY in root_metadata

    attachments = root_metadata[HIGHER_SYNTHESIS_ROOT_DRAFT_METADATA_KEY]
    latest = root_metadata[HIGHER_SYNTHESIS_LATEST_ROOT_DRAFT_METADATA_KEY]

    assert len(attachments) == 1
    assert latest["draft_id"] == "generated_root_draft_attach_v5_13_9"
    assert latest["attached_to_objective_tree"] is True
    assert latest["operator_approval_ref"] == "operator_approval_attach_root_v5_13_9"
    assert "Story Foundation" in latest["workstream_source_labels"]

    print("PASS: operator_approved_root_draft_attaches_to_root_metadata")
    print()


def test_attachment_rejects_wrong_selected_node() -> None:
    tree = build_default_novel_objective_tree()
    attach_three_workstream_artifacts(tree)

    character_system = find_node_by_label(tree, "Character System")
    draft = build_generated_draft(tree)

    result = attach_higher_synthesis_root_draft_to_objective_node(
        tree=tree,
        objective_node_id=character_system.objective_node_id,
        draft=draft,
        operator_approval_ref="operator_approval_wrong_node_v5_13_9",
    )

    assert result.attached is False
    assert "selected_node_does_not_match_draft_root_node" in result.blocking_flags

    print("PASS: attachment_rejects_wrong_selected_node")
    print()


def test_attachment_rejects_duplicate_draft_ref() -> None:
    tree = build_default_novel_objective_tree()
    attach_three_workstream_artifacts(tree)

    root = find_node_by_label(tree, "Story Outline")
    draft = build_generated_draft(tree)

    first = attach_higher_synthesis_root_draft_to_objective_node(
        tree=tree,
        objective_node_id=root.objective_node_id,
        draft=draft,
        operator_approval_ref="operator_approval_first_v5_13_9",
    )

    second = attach_higher_synthesis_root_draft_to_objective_node(
        tree=tree,
        objective_node_id=root.objective_node_id,
        draft=draft,
        operator_approval_ref="operator_approval_second_v5_13_9",
    )

    assert first.attached is True
    assert second.attached is False
    assert "duplicate_higher_root_draft_attachment" in second.blocking_flags

    print("PASS: attachment_rejects_duplicate_draft_ref")
    print()


def test_attachment_formatter_is_readable_and_boundary_safe() -> None:
    tree = build_default_novel_objective_tree()
    attach_three_workstream_artifacts(tree)

    root = find_node_by_label(tree, "Story Outline")
    draft = build_generated_draft(tree)

    result = attach_higher_synthesis_root_draft_to_objective_node(
        tree=tree,
        objective_node_id=root.objective_node_id,
        draft=draft,
        operator_approval_ref="operator_approval_format_v5_13_9",
    )

    formatted = format_higher_synthesis_root_draft_attachment_result(result)

    assert "V5.13.9 HIGHER ROOT CANDIDATE ATTACHMENT" in formatted
    assert "Attached: True" in formatted
    assert (
        "Root Node: Write a Novel" in formatted
        or "Root Node: Story Outline" in formatted
    )
    assert "generated_root_draft_attach_v5_13_9" in formatted
    assert "operator_approval_format_v5_13_9" in formatted
    assert "does not generate content" in formatted
    assert "RuntimeTopology" in formatted

    print("PASS: attachment_formatter_is_readable_and_boundary_safe")
    print()


def test_ui_attachment_bridge_attaches_latest_generated_candidate() -> None:
    tree = build_default_novel_objective_tree()
    attach_three_workstream_artifacts(tree)

    draft = build_generated_draft(tree)

    shell = SimpleNamespace(
        objective_tree_state=tree,
        latest_higher_synthesis_generation_result=SimpleNamespace(draft=draft),
        latest_higher_synthesis_root_draft_attachment_result=None,
        latest_higher_synthesis_root_draft_attachment_message="",
        drawer_lines=[],
    )
    shell._append_drawer_line = lambda message: shell.drawer_lines.append(message)

    result = CrankshaftUIShell._v5_13_9_attach_latest_higher_root_draft_candidate(
        shell
    )

    assert result.attached is True
    assert shell.latest_higher_synthesis_root_draft_attachment_result is result
    assert "Attached generated higher/root draft candidate" in (
        shell.latest_higher_synthesis_root_draft_attachment_message
    )

    formatted = (
        CrankshaftUIShell._format_v5_13_9_higher_root_draft_attachment_result(
            shell
        )
    )

    assert "Attached: True" in formatted
    assert (
        "Write a Novel" in formatted
        or "Story Outline" in formatted
    )
    print("PASS: ui_attachment_bridge_attaches_latest_generated_candidate")
    print()


def test_ui_surfaces_attachment_without_new_button_wall() -> None:
    status_source = inspect.getsource(
        CrankshaftUIShell._format_accepted_output_parent_synthesis_status
    )
    preview_source = inspect.getsource(
        CrankshaftUIShell._format_parent_synthesis_packet_preview_window_content
    )
    build_source = inspect.getsource(CrankshaftUIShell._build_right_panels)

    assert "_format_v5_13_9_higher_root_draft_attachment_result" in status_source
    assert "_format_v5_13_9_higher_root_draft_attachment_result" in preview_source
    assert "V5.13.9 HIGHER ROOT CANDIDATE ATTACHMENT" in preview_source

    # V5.13.11 intentionally adds one manual generation trigger.
    # V5.13.12 intentionally adds one manual attachment trigger.
    # This older V5.13.9 guard should allow those two explicit actions while
    # still blocking a return to a root-action button wall.
    assert build_source.count("Generate Higher Root Draft") == 1
    assert build_source.count("Attach Higher Root Draft") == 1

    assert "Generate And Attach Root" not in build_source
    assert "Auto Generate Root" not in build_source
    assert "Auto Attach Root" not in build_source
    assert "Root Attachment Button" not in build_source
    assert "Approve Root Candidate Button" not in build_source
    assert "Run Root Attachment" not in build_source

    print("PASS: ui_surfaces_attachment_without_new_button_wall")
    print()


def test_attachment_preserves_no_generation_or_question_boundary() -> None:
    import higher_synthesis_attachment

    source = inspect.getsource(higher_synthesis_attachment)

    forbidden = [
        "generate_higher_synthesis_root_draft_from_packet(",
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

    print("PASS: attachment_preserves_no_generation_or_question_boundary")
    print()


def main() -> None:
    test_attachment_contract_exists()
    test_operator_approved_root_draft_attaches_to_root_metadata()
    test_attachment_rejects_wrong_selected_node()
    test_attachment_rejects_duplicate_draft_ref()
    test_attachment_formatter_is_readable_and_boundary_safe()
    test_ui_attachment_bridge_attaches_latest_generated_candidate()
    test_ui_surfaces_attachment_without_new_button_wall()
    test_attachment_preserves_no_generation_or_question_boundary()

    print("=" * 80)
    print("ALL V5.13.9 HIGHER ROOT CANDIDATE ATTACHMENT TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    main()