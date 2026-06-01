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
# PROJECT CRANKSHAFT V5.13.11
# HIGHER ROOT GENERATION MANUAL TRIGGER TESTS
# ============================================================
#
# Purpose:
# - Expose provider-based higher/root draft generation as one clear manual
#   operator trigger.
# - Keep attachment/approval separate for V5.13.12.
#
# Boundary:
# - No ObjectiveTree mutation.
# - No root candidate attachment.
# - No approval/save.
# - No question capture.
# - No Node Chat.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.


class DummyStatusVar:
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


def make_parent_artifact(workstream, marker: str) -> ParentSynthesisArtifact:
    return ParentSynthesisArtifact(
        artifact_id=f"artifact_{marker}_v5_13_11",
        owner_objective_node_id=workstream.objective_node_id,
        artifact_type="Parent Synthesis Artifact",
        title=f"{workstream.label} — Parent Artifact",
        integrated_summary=(
            f"{workstream.label} contributes manual-trigger higher synthesis "
            f"material for marker {marker}."
        ),
        accepted_facts=[
            f"{workstream.label} manual trigger fact one.",
            f"{workstream.label} manual trigger fact two.",
        ],
        resolved_conflicts=[],
        unresolved_questions=[
            "Optional maintenance-only question that must not interrupt manual trigger."
        ],
        revision_requests=[],
        recommended_next_actions=[
            "Use this workstream in the generated root draft candidate."
        ],
        source_child_packet_refs=[
            f"packet_{marker}_child_1",
            f"packet_{marker}_child_2",
        ],
        operator_approval_ref=f"operator_approval_{marker}_v5_13_11",
        created_at="2026-05-31T00:00:00+00:00",
        provider_run_ref=f"provider_run_{marker}_v5_13_11",
        metadata={
            "v5_13_11_fixture": True,
        },
    )


def attach_workstream_artifact(tree, label: str, marker: str):
    workstream = find_node_by_label(tree, label)
    artifact = make_parent_artifact(workstream, marker)

    result = attach_parent_synthesis_artifact_to_objective_node(
        tree=tree,
        objective_node_id=workstream.objective_node_id,
        artifact=artifact,
        operator_approval_ref=f"attach_{marker}_v5_13_11",
        notes="V5.13.11 higher root manual trigger fixture.",
        attached_at="2026-05-31T00:05:00+00:00",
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

    return (
        "V5.13.11 manually triggered higher root draft candidate. "
        "The preserved workstream artifacts synthesize into a root-facing "
        "operator-review draft without question capture or attachment."
    )


def make_shell_stub(tree, provider=fake_higher_synthesis_provider):
    shell = SimpleNamespace(
        objective_tree_state=tree,
        selected_objective_node_id=find_node_by_label(
            tree,
            "Write a Novel",
        ).objective_node_id,
        latest_higher_synthesis_packet=None,
        latest_higher_synthesis_generation_result=None,
        latest_higher_synthesis_generation_message="",
        higher_synthesis_response_provider=provider,
        last_action_status_var=DummyStatusVar(),
        drawer_lines=[],
    )

    shell._append_drawer_line = lambda message: shell.drawer_lines.append(message)

    return shell


def patch_safe_refreshes():
    original_detail = CrankshaftUIShell._safe_refresh_selected_objective_detail_panel
    original_workflow = CrankshaftUIShell._safe_refresh_objective_tree_workflow_state_panel
    original_visual = CrankshaftUIShell._safe_refresh_objective_tree_visual_skeleton_surface

    CrankshaftUIShell._safe_refresh_selected_objective_detail_panel = lambda self: None
    CrankshaftUIShell._safe_refresh_objective_tree_workflow_state_panel = lambda self: None
    CrankshaftUIShell._safe_refresh_objective_tree_visual_skeleton_surface = lambda self: None

    return original_detail, original_workflow, original_visual


def restore_safe_refreshes(originals):
    (
        original_detail,
        original_workflow,
        original_visual,
    ) = originals

    CrankshaftUIShell._safe_refresh_selected_objective_detail_panel = original_detail
    CrankshaftUIShell._safe_refresh_objective_tree_workflow_state_panel = original_workflow
    CrankshaftUIShell._safe_refresh_objective_tree_visual_skeleton_surface = original_visual


def test_manual_trigger_helper_exists() -> None:
    source = inspect.getsource(CrankshaftUIShell)

    assert "_v5_13_11_generate_higher_root_draft_manual_action" in source
    assert "Generate Higher Root Draft" in source
    assert "HIGHER ROOT GENERATION MANUAL TRIGGER" in source

    print("PASS: manual_trigger_helper_exists")
    print()


def test_manual_trigger_generates_unattached_candidate_from_ready_workstreams() -> None:
    tree = build_default_novel_objective_tree()
    attach_three_workstream_artifacts(tree)

    shell = make_shell_stub(tree)
    originals = patch_safe_refreshes()

    try:
        result = CrankshaftUIShell._v5_13_11_generate_higher_root_draft_manual_action(
            shell
        )
    finally:
        restore_safe_refreshes(originals)

    assert result.generated is True
    assert result.status == HIGHER_SYNTHESIS_GENERATION_STATUS_GENERATED
    assert result.draft is not None

    assert shell.latest_higher_synthesis_generation_result is result
    assert shell.latest_higher_synthesis_packet is not None
    assert "Generated higher/root draft candidate" in shell.last_action_status_var.value

    draft = result.draft

    assert draft.attached_to_objective_tree is False
    assert draft.question_interruption_required is False
    assert "Story Foundation" in draft.workstream_source_labels
    assert "Character System" in draft.workstream_source_labels
    assert "Plot and Chapter Structure" in draft.workstream_source_labels
    assert "manually triggered higher root draft candidate" in draft.generated_content

    print("PASS: manual_trigger_generates_unattached_candidate_from_ready_workstreams")
    print()


def test_manual_trigger_blocks_without_configured_provider() -> None:
    tree = build_default_novel_objective_tree()
    attach_three_workstream_artifacts(tree)

    shell = make_shell_stub(tree, provider=None)
    originals = patch_safe_refreshes()

    try:
        result = CrankshaftUIShell._v5_13_11_generate_higher_root_draft_manual_action(
            shell
        )
    finally:
        restore_safe_refreshes(originals)

    assert result.generated is False
    assert result.draft is None
    assert "provider_not_callable" in result.blocking_flags
    assert "Cannot generate higher synthesis draft" in shell.last_action_status_var.value

    print("PASS: manual_trigger_blocks_without_configured_provider")
    print()


def test_manual_trigger_blocks_when_higher_packet_not_ready() -> None:
    tree = build_default_novel_objective_tree()

    attach_workstream_artifact(tree, "Story Foundation", "story_foundation")
    attach_workstream_artifact(tree, "Character System", "character_system")

    shell = make_shell_stub(tree)
    originals = patch_safe_refreshes()

    try:
        result = CrankshaftUIShell._v5_13_11_generate_higher_root_draft_manual_action(
            shell
        )
    finally:
        restore_safe_refreshes(originals)

    assert result.generated is False
    assert result.draft is None
    assert "higher_synthesis_packet_not_ready_for_generation" in result.blocking_flags

    print("PASS: manual_trigger_blocks_when_higher_packet_not_ready")
    print()


def test_manual_trigger_does_not_attach_or_mutate_tree_structure() -> None:
    tree = build_default_novel_objective_tree()
    initial_node_ids = set(tree.nodes_by_id.keys())

    attach_three_workstream_artifacts(tree)

    shell = make_shell_stub(tree)
    originals = patch_safe_refreshes()

    try:
        result = CrankshaftUIShell._v5_13_11_generate_higher_root_draft_manual_action(
            shell
        )
    finally:
        restore_safe_refreshes(originals)

    assert result.generated is True
    assert result.draft is not None
    assert result.draft.attached_to_objective_tree is False

    assert set(tree.nodes_by_id.keys()) == initial_node_ids

    root = find_node_by_label(tree, "Write a Novel")
    root_metadata = getattr(root, "metadata", {}) or {}

    assert "v5_13_higher_root_draft_candidates" not in root_metadata
    assert "v5_13_latest_higher_root_draft_candidate" not in root_metadata

    print("PASS: manual_trigger_does_not_attach_or_mutate_tree_structure")
    print()


def test_manual_trigger_is_single_button_not_button_wall() -> None:
    build_source = inspect.getsource(CrankshaftUIShell._build_right_panels)

    assert "Generate Higher Root Draft" in build_source
    assert build_source.count("Generate Higher Root Draft") == 1

    # V5.13.12 intentionally adds one companion attachment action.
    # The old V5.13.11 guard should allow that one button while still
    # blocking a return to a large root-action button wall.
    assert build_source.count("Attach Higher Root Draft") == 1

    forbidden_extra_buttons = [
        "Generate Higher Root Draft Candidate",
        "Run Higher Synthesis",
        "Root Generation",
        "Auto Generate Root",
        "Generate And Attach Root",
        "Auto Attach Root",
        "Approve Root Candidate Button",
        "Root Attachment Button",
        "Run Root Attachment",
    ]

    for text in forbidden_extra_buttons:
        assert text not in build_source, text

    print("PASS: manual_trigger_allows_single_generation_and_attachment_buttons")
    print()


def test_manual_trigger_preserves_no_question_or_runtime_boundary() -> None:
    helper_source = inspect.getsource(
        CrankshaftUIShell._v5_13_11_generate_higher_root_draft_manual_action
    )

    forbidden = [
        "attach_higher_synthesis_root_draft_to_objective_node(",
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

    print("PASS: manual_trigger_preserves_no_question_or_runtime_boundary")
    print()


def main() -> None:
    test_manual_trigger_helper_exists()
    test_manual_trigger_generates_unattached_candidate_from_ready_workstreams()
    test_manual_trigger_blocks_without_configured_provider()
    test_manual_trigger_blocks_when_higher_packet_not_ready()
    test_manual_trigger_does_not_attach_or_mutate_tree_structure()
    test_manual_trigger_is_single_button_not_button_wall()
    test_manual_trigger_preserves_no_question_or_runtime_boundary()

    print("=" * 80)
    print("ALL V5.13.11 HIGHER ROOT GENERATION MANUAL TRIGGER TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    main()