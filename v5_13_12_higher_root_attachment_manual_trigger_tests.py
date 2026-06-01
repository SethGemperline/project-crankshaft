from __future__ import annotations

import inspect
from types import SimpleNamespace

from higher_synthesis import build_higher_synthesis_packet_from_tree
from higher_synthesis_attachment import (
    HIGHER_SYNTHESIS_LATEST_ROOT_DRAFT_METADATA_KEY,
    HIGHER_SYNTHESIS_ROOT_DRAFT_METADATA_KEY,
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
# PROJECT CRANKSHAFT V5.13.12
# HIGHER ROOT CANDIDATE ATTACHMENT MANUAL TRIGGER TESTS
# ============================================================
#
# Purpose:
# - Expose higher/root draft candidate attachment as one clear manual
#   operator trigger.
# - Keep generation and attachment separate.
#
# Boundary:
# - No generation in attachment action.
# - No question capture.
# - No Node Chat.
# - No guidance consumption.
# - No child regeneration.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.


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
        artifact_id=f"artifact_{marker}_v5_13_12",
        owner_objective_node_id=workstream.objective_node_id,
        artifact_type="Parent Synthesis Artifact",
        title=f"{workstream.label} — Parent Artifact",
        integrated_summary=(
            f"{workstream.label} contributes manual attachment trigger "
            f"material for marker {marker}."
        ),
        accepted_facts=[
            f"{workstream.label} manual attachment fact one.",
            f"{workstream.label} manual attachment fact two.",
        ],
        resolved_conflicts=[],
        unresolved_questions=[
            "Optional maintenance-only question that must not interrupt manual attachment."
        ],
        revision_requests=[],
        recommended_next_actions=[
            "Use this workstream in the generated root draft candidate."
        ],
        source_child_packet_refs=[
            f"packet_{marker}_child_1",
            f"packet_{marker}_child_2",
        ],
        operator_approval_ref=f"operator_approval_{marker}_v5_13_12",
        created_at="2026-05-31T00:00:00+00:00",
        provider_run_ref=f"provider_run_{marker}_v5_13_12",
        metadata={
            "v5_13_12_fixture": True,
        },
    )


def attach_workstream_artifact(tree, label: str, marker: str):
    workstream = find_node_by_label(tree, label)
    artifact = make_parent_artifact(workstream, marker)

    result = attach_parent_synthesis_artifact_to_objective_node(
        tree=tree,
        objective_node_id=workstream.objective_node_id,
        artifact=artifact,
        operator_approval_ref=f"attach_{marker}_v5_13_12",
        notes="V5.13.12 higher root attachment manual trigger fixture.",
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
        "V5.13.12 generated higher root draft candidate ready for manual "
        "attachment. It remains a root-facing operator-review candidate."
    )


def build_generated_draft(tree):
    packet = build_higher_synthesis_packet_from_tree(
        tree=tree,
        packet_id="packet_manual_attach_v5_13_12",
        created_at="2026-05-31T00:10:00+00:00",
    )

    result = generate_higher_synthesis_root_draft_from_packet(
        packet=packet,
        provider=fake_higher_synthesis_provider,
        provider_name="fake_provider_v5_13_12",
        draft_id="generated_root_draft_manual_attach_v5_13_12",
        provider_run_ref="provider_run_manual_attach_v5_13_12",
        created_at="2026-05-31T00:15:00+00:00",
    )

    assert result.generated is True
    assert result.draft is not None

    return result


def make_shell_stub(tree, generation_result):
    shell = SimpleNamespace(
        objective_tree_state=tree,
        selected_objective_node_id=find_node_by_label(
            tree,
            "Write a Novel",
        ).objective_node_id,
        latest_higher_synthesis_generation_result=generation_result,
        latest_higher_synthesis_root_draft_attachment_result=None,
        latest_higher_synthesis_root_draft_attachment_message="",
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


def test_attachment_manual_trigger_helper_exists() -> None:
    source = inspect.getsource(CrankshaftUIShell)

    assert "_v5_13_12_attach_higher_root_draft_manual_action" in source
    assert "Attach Higher Root Draft" in source
    assert "HIGHER ROOT CANDIDATE ATTACHMENT MANUAL TRIGGER" in source

    print("PASS: attachment_manual_trigger_helper_exists")
    print()


def test_manual_attachment_trigger_attaches_latest_generated_candidate() -> None:
    tree = build_default_novel_objective_tree()
    attach_three_workstream_artifacts(tree)
    generation_result = build_generated_draft(tree)

    shell = make_shell_stub(tree, generation_result)
    originals = patch_safe_refreshes()

    try:
        result = CrankshaftUIShell._v5_13_12_attach_higher_root_draft_manual_action(
            shell
        )
    finally:
        restore_safe_refreshes(originals)

    assert result.attached is True
    assert result.draft_id == "generated_root_draft_manual_attach_v5_13_12"
    assert shell.latest_higher_synthesis_root_draft_attachment_result is result
    assert "Attached higher/root draft candidate" in shell.last_action_status_var.value

    root = find_node_by_label(tree, "Write a Novel")
    root_metadata = getattr(root, "metadata", {}) or {}

    assert HIGHER_SYNTHESIS_ROOT_DRAFT_METADATA_KEY in root_metadata
    assert HIGHER_SYNTHESIS_LATEST_ROOT_DRAFT_METADATA_KEY in root_metadata

    latest = root_metadata[HIGHER_SYNTHESIS_LATEST_ROOT_DRAFT_METADATA_KEY]

    assert latest["draft_id"] == "generated_root_draft_manual_attach_v5_13_12"
    assert latest["attached_to_objective_tree"] is True
    assert latest["operator_approval_ref"].startswith(
        "operator_approval_attach_generated_root_draft_manual_attach_v5_13_12"
    )

    print("PASS: manual_attachment_trigger_attaches_latest_generated_candidate")
    print()


def test_manual_attachment_trigger_blocks_without_generated_candidate() -> None:
    tree = build_default_novel_objective_tree()

    shell = make_shell_stub(tree, generation_result=None)
    originals = patch_safe_refreshes()

    try:
        result = CrankshaftUIShell._v5_13_12_attach_higher_root_draft_manual_action(
            shell
        )
    finally:
        restore_safe_refreshes(originals)

    assert result.attached is False
    assert "missing_generated_higher_root_draft_candidate" in result.blocking_flags
    assert "Cannot attach higher root draft" in shell.last_action_status_var.value

    print("PASS: manual_attachment_trigger_blocks_without_generated_candidate")
    print()


def test_manual_attachment_trigger_does_not_change_tree_structure() -> None:
    tree = build_default_novel_objective_tree()
    initial_node_ids = set(tree.nodes_by_id.keys())

    attach_three_workstream_artifacts(tree)
    generation_result = build_generated_draft(tree)

    shell = make_shell_stub(tree, generation_result)
    originals = patch_safe_refreshes()

    try:
        result = CrankshaftUIShell._v5_13_12_attach_higher_root_draft_manual_action(
            shell
        )
    finally:
        restore_safe_refreshes(originals)

    assert result.attached is True
    assert set(tree.nodes_by_id.keys()) == initial_node_ids

    print("PASS: manual_attachment_trigger_does_not_change_tree_structure")
    print()


def test_manual_attachment_trigger_is_second_button_not_button_wall() -> None:
    build_source = inspect.getsource(CrankshaftUIShell._build_right_panels)

    assert build_source.count("Generate Higher Root Draft") == 1
    assert build_source.count("Attach Higher Root Draft") == 1

    forbidden_extra_buttons = [
        "Generate And Attach Root",
        "Auto Attach Root",
        "Approve Root Candidate Button",
        "Root Attachment Button",
        "Run Root Attachment",
    ]

    for text in forbidden_extra_buttons:
        assert text not in build_source, text

    print("PASS: manual_attachment_trigger_is_second_button_not_button_wall")
    print()


def test_manual_attachment_trigger_preserves_no_generation_or_question_boundary() -> None:
    helper_source = inspect.getsource(
        CrankshaftUIShell._v5_13_12_attach_higher_root_draft_manual_action
    )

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
        assert forbidden_text not in helper_source, forbidden_text

    print("PASS: manual_attachment_trigger_preserves_no_generation_or_question_boundary")
    print()


def main() -> None:
    test_attachment_manual_trigger_helper_exists()
    test_manual_attachment_trigger_attaches_latest_generated_candidate()
    test_manual_attachment_trigger_blocks_without_generated_candidate()
    test_manual_attachment_trigger_does_not_change_tree_structure()
    test_manual_attachment_trigger_is_second_button_not_button_wall()
    test_manual_attachment_trigger_preserves_no_generation_or_question_boundary()

    print("=" * 80)
    print("ALL V5.13.12 HIGHER ROOT ATTACHMENT MANUAL TRIGGER TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    main()