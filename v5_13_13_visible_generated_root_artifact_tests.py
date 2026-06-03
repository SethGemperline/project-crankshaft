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
# PROJECT CRANKSHAFT V5.13.13
# VISIBLE GENERATED ROOT ARTIFACT TESTS
# ============================================================
#
# Purpose:
# - Make the generated higher/root draft candidate visible as an artifact-like
#   operator-review surface.
# - Prove the generated text can be inspected and then attachment status can
#   be shown against the same draft.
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
        artifact_id=f"artifact_{marker}_v5_13_13",
        owner_objective_node_id=workstream.objective_node_id,
        artifact_type="Parent Synthesis Artifact",
        title=f"{workstream.label} — Parent Artifact",
        integrated_summary=(
            f"{workstream.label} contributes visible root-artifact material "
            f"for marker {marker}."
        ),
        accepted_facts=[
            f"{workstream.label} visible root fact one.",
            f"{workstream.label} visible root fact two.",
        ],
        resolved_conflicts=[],
        unresolved_questions=[
            "Optional maintenance-only question that must not interrupt visible root generation."
        ],
        revision_requests=[],
        recommended_next_actions=[
            "Use this workstream in the generated root artifact candidate."
        ],
        source_child_packet_refs=[
            f"packet_{marker}_child_1",
            f"packet_{marker}_child_2",
        ],
        operator_approval_ref=f"operator_approval_{marker}_v5_13_13",
        created_at="2026-06-02T00:00:00+00:00",
        provider_run_ref=f"provider_run_{marker}_v5_13_13",
        metadata={
            "v5_13_13_fixture": True,
        },
    )


def attach_workstream_artifact(tree, label: str, marker: str):
    workstream = find_node_by_label(tree, label)
    artifact = make_parent_artifact(workstream, marker)

    result = attach_parent_synthesis_artifact_to_objective_node(
        tree=tree,
        objective_node_id=workstream.objective_node_id,
        artifact=artifact,
        operator_approval_ref=f"attach_{marker}_v5_13_13",
        notes="V5.13.13 visible generated root artifact fixture.",
        attached_at="2026-06-02T00:05:00+00:00",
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
        "VISIBLE ROOT ARTIFACT: The novel root draft integrates the Story "
        "Foundation, Character System, and Plot and Chapter Structure into one "
        "higher-level synthesis. The premise supplies the reader promise and "
        "theme. The character system supplies protagonist pressure, opposition, "
        "and supporting relationship dynamics. The plot structure supplies the "
        "act progression, escalation, and resolution path. This is a rough "
        "root-level artifact candidate, not a final novel."
    )


def build_generated_root_result(tree):
    packet = build_higher_synthesis_packet_from_tree(
        tree=tree,
        packet_id="packet_visible_root_v5_13_13",
        created_at="2026-06-02T00:10:00+00:00",
    )

    result = generate_higher_synthesis_root_draft_from_packet(
        packet=packet,
        provider=fake_higher_synthesis_provider,
        provider_name="fake_provider_v5_13_13",
        draft_id="generated_root_draft_visible_v5_13_13",
        provider_run_ref="provider_run_visible_v5_13_13",
        created_at="2026-06-02T00:15:00+00:00",
    )

    assert result.generated is True
    assert result.draft is not None

    return result


def make_shell_stub(tree, generation_result=None):
    return SimpleNamespace(
        root=None,
        objective_tree_state=tree,
        selected_objective_node_id=find_node_by_label(
            tree,
            "Story Outline",
        ).objective_node_id,
        latest_higher_synthesis_generation_result=generation_result,
        latest_higher_synthesis_generation_message="",
        latest_higher_synthesis_root_draft_attachment_result=None,
        latest_higher_synthesis_root_draft_attachment_message="",
        higher_root_artifact_window=None,
        higher_root_artifact_text=None,
        latest_visible_higher_root_artifact_message="",
        status_var=DummyStatusVar(),
        last_action_status_var=DummyStatusVar(),
        drawer_lines=[],
        _append_drawer_line=lambda message: None,
    )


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


def test_visible_root_artifact_helpers_exist() -> None:
    source = inspect.getsource(CrankshaftUIShell)

    assert "_format_v5_13_13_visible_higher_root_artifact" in source
    assert "open_v5_13_13_higher_root_artifact_window" in source
    assert "_refresh_v5_13_13_higher_root_artifact_window" in source
    assert "FIRST VISIBLE GENERATED ROOT ARTIFACT" in source

    print("PASS: visible_root_artifact_helpers_exist")
    print()


def test_visible_root_artifact_formatter_shows_generated_text() -> None:
    tree = build_default_novel_objective_tree()
    attach_three_workstream_artifacts(tree)

    generation_result = build_generated_root_result(tree)

    shell = make_shell_stub(
        tree=tree,
        generation_result=generation_result,
    )

    formatted = CrankshaftUIShell._format_v5_13_13_visible_higher_root_artifact(
        shell
    )

    assert "V5.13.13 VISIBLE GENERATED ROOT ARTIFACT" in formatted
    assert "Generated: True" in formatted
    assert "Draft ID: generated_root_draft_visible_v5_13_13" in formatted
    assert (
        "Root: Write a Novel" in formatted
        or "Root: Story Outline" in formatted
    )
    assert "Story Foundation" in formatted
    assert "Character System" in formatted
    assert "Plot and Chapter Structure" in formatted
    assert "VISIBLE ROOT ARTIFACT" in formatted
    assert "rough root-level artifact candidate" in formatted
    assert "Attached to ObjectiveTree: False" in formatted

    print("PASS: visible_root_artifact_formatter_shows_generated_text")
    print()


def test_visible_root_artifact_formatter_updates_after_attachment() -> None:
    tree = build_default_novel_objective_tree()
    attach_three_workstream_artifacts(tree)

    generation_result = build_generated_root_result(tree)

    shell = make_shell_stub(
        tree=tree,
        generation_result=generation_result,
    )

    originals = patch_safe_refreshes()

    try:
        attachment_result = (
            CrankshaftUIShell._v5_13_12_attach_higher_root_draft_manual_action(
                shell
            )
        )
    finally:
        restore_safe_refreshes(originals)

    assert attachment_result.attached is True

    formatted = CrankshaftUIShell._format_v5_13_13_visible_higher_root_artifact(
        shell
    )

    assert "Attached to ObjectiveTree: True" in formatted
    assert "Attached: True" in formatted
    assert "operator_approval_attach_generated_root_draft_visible_v5_13_13" in formatted

    root = find_node_by_label(tree, "Story Outline")
    metadata = getattr(root, "metadata", {}) or {}

    assert HIGHER_SYNTHESIS_ROOT_DRAFT_METADATA_KEY in metadata
    assert HIGHER_SYNTHESIS_LATEST_ROOT_DRAFT_METADATA_KEY in metadata

    latest = metadata[HIGHER_SYNTHESIS_LATEST_ROOT_DRAFT_METADATA_KEY]

    assert latest["draft_id"] == "generated_root_draft_visible_v5_13_13"

    print("PASS: visible_root_artifact_formatter_updates_after_attachment")
    print()


def test_generation_manual_action_opens_visible_artifact_when_generated() -> None:
    action_source = inspect.getsource(
        CrankshaftUIShell._v5_13_11_generate_higher_root_draft_manual_action
    )

    assert "open_v5_13_13_higher_root_artifact_window" in action_source
    assert 'getattr(result, "generated", False)' in action_source

    print("PASS: generation_manual_action_opens_visible_artifact_when_generated")
    print()


def test_attachment_manual_action_refreshes_visible_artifact_when_attached() -> None:
    action_source = inspect.getsource(
        CrankshaftUIShell._v5_13_12_attach_higher_root_draft_manual_action
    )

    assert "open_v5_13_13_higher_root_artifact_window" in action_source
    assert "_refresh_v5_13_13_higher_root_artifact_window" in action_source
    assert 'getattr(result, "attached", False)' in action_source

    print("PASS: attachment_manual_action_refreshes_visible_artifact_when_attached")
    print()


def test_selected_detail_includes_visible_root_artifact_block() -> None:
    status_source = inspect.getsource(
        CrankshaftUIShell._format_accepted_output_parent_synthesis_status
    )

    assert "_format_v5_13_13_visible_higher_root_artifact" in status_source

    print("PASS: selected_detail_includes_visible_root_artifact_block")
    print()


def test_visible_root_artifact_preserves_no_question_or_runtime_boundary() -> None:
    formatter_source = inspect.getsource(
        CrankshaftUIShell._format_v5_13_13_visible_higher_root_artifact
    )
    open_source = inspect.getsource(
        CrankshaftUIShell.open_v5_13_13_higher_root_artifact_window
    )

    combined_source = formatter_source + "\n" + open_source

    forbidden = [
        "generate_higher_synthesis_root_draft_from_packet(",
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
        assert forbidden_text not in combined_source, forbidden_text

    print("PASS: visible_root_artifact_preserves_no_question_or_runtime_boundary")
    print()

def test_higher_root_provider_adapter_supports_schema_based_ollama_shape() -> None:
    calls = []

    def schema_based_provider(prompt: str, schema: dict) -> str:
        calls.append(
            {
                "prompt": prompt,
                "schema": schema,
            }
        )

        return (
            '{"root_synthesis_text": "VISIBLE ROOT ARTIFACT FROM SCHEMA PROVIDER: '
            'Story Foundation, Character System, and Plot and Chapter Structure '
            'were synthesized into one root draft."}'
        )

    shell = SimpleNamespace(
        higher_synthesis_response_provider=None,
        higher_synthesis_provider=None,
        ai_decomposition_response_provider=schema_based_provider,
        ai_response_provider=None,
        response_provider=None,
        provider=None,
    )

    provider, source = CrankshaftUIShell._v5_13_8_provider_callable_for_higher_synthesis(
        shell
    )

    assert source == "ai_decomposition_response_provider"
    assert callable(provider)

    result_text = provider("PROJECT CRANKSHAFT V5.13.13 provider adapter test")

    assert calls
    assert calls[0]["schema"]["required"] == ["root_synthesis_text"]
    assert "VISIBLE ROOT ARTIFACT FROM SCHEMA PROVIDER" in result_text
    assert "Story Foundation" in result_text

    print("PASS: higher_root_provider_adapter_supports_schema_based_ollama_shape")
    print()

def main() -> None:
    test_visible_root_artifact_helpers_exist()
    test_higher_root_provider_adapter_supports_schema_based_ollama_shape()
    test_visible_root_artifact_formatter_shows_generated_text()
    test_visible_root_artifact_formatter_updates_after_attachment()
    test_generation_manual_action_opens_visible_artifact_when_generated()
    test_attachment_manual_action_refreshes_visible_artifact_when_attached()
    test_selected_detail_includes_visible_root_artifact_block()
    test_visible_root_artifact_preserves_no_question_or_runtime_boundary()

    print("=" * 80)
    print("ALL V5.13.13 VISIBLE GENERATED ROOT ARTIFACT TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    main()