from __future__ import annotations

import copy
import inspect
import json
from types import SimpleNamespace

from objective_tree_demo_templates import build_default_novel_objective_tree

from upward_synthesis import (
    CHILD_OUTPUT_ACCEPTANCE_STATUS_ACCEPTED,
    CHILD_OUTPUT_ACCEPTANCE_STATUS_GENERATED,
    CHILD_OUTPUT_REGENERATION_METADATA_KEY,
    CHILD_OUTPUT_REGENERATION_WITH_NOTES_VERSION,
    ChildOutputSource,
    accept_child_output_source_for_upward_synthesis,
    build_child_output_prompt_context,
    build_child_output_source_from_generated_content,
    child_output_source_with_regeneration_metadata,
    format_child_output_regeneration_metadata,
    format_child_output_regeneration_prompt_from_context,
)

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.9.4
# REGENERATION WITH OPERATOR NOTES TESTS
# ============================================================
#
# Purpose:
# - Allow operator-guided regeneration of a selected child output.
# - Preserve selected node, parent context, lineage, and role-aware prompt context.
# - Keep regenerated output unaccepted until explicit operator acceptance.
#
# Boundary:
# - Regeneration only.
# - No review-item resolution.
# - No automatic revision loop.
# - No root synthesis.
# - No ObjectiveTree shape mutation.
# - No ParentOrchestrationUnit creation.
# - No ChildWorkAssignment creation.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No execution.
# - No artifact attachment.
# - No upward-source metadata write.
# - No Judgment routing.
# - No global memory flooding.


class FakeStatusVar:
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


def make_shell_stub(*, tree, selected_objective_node_id, provider=None):
    shell = SimpleNamespace(
        objective_tree_state=tree,
        selected_objective_node_id=selected_objective_node_id,
        objective_tree_selection_message="V5.9.4 regeneration fixture.",
        child_output_generation_provider=provider,
        ai_decomposition_response_provider=None,
        latest_child_output_source=None,
        latest_child_output_generation_message=(
            "No child output has been generated yet."
        ),
        latest_child_output_generation_raw_text="",
        latest_child_output_prompt_context=None,
        latest_child_output_quality_validation_result=None,
        latest_child_output_quality_validation_message=(
            "No child output quality validation has been performed yet."
        ),
        latest_child_output_regeneration_operator_notes="",
        latest_child_output_regeneration_message=(
            "No child output regeneration has been requested yet."
        ),
        latest_child_output_regeneration_count=0,
        latest_child_output_review_message=(
            "No child output has been reviewed yet."
        ),
        latest_child_output_upward_source_bridge_result=None,
        latest_child_output_upward_source_bridge_message=(
            "No accepted child output has been bridged into upward-source metadata yet."
        ),
        child_output_review_window=None,
        child_output_review_text=None,
        drawer_lines=[],
        status_var=FakeStatusVar(),
        objective_tree_selected_detail_text=None,
        objective_tree_workflow_state_text=None,
    )

    def _append_drawer_line(message):
        shell.drawer_lines.append(message)

    shell._append_drawer_line = _append_drawer_line

    return shell


def build_context_for_protagonist(tree):
    protagonist = find_node_by_label(tree, "Protagonist")
    character_system = find_node_by_label(tree, "Character System")

    return build_child_output_prompt_context(
        tree=tree,
        child_node=protagonist,
        parent_node=character_system,
    )


def build_previous_source(tree) -> ChildOutputSource:
    context = build_context_for_protagonist(tree)

    return accept_child_output_source_for_upward_synthesis(
        build_child_output_source_from_generated_content(
            child_objective_node_id=context.child_objective_node_id,
            parent_objective_node_id=context.parent_objective_node_id,
            child_label=context.child_label,
            child_structural_role=context.child_structural_role,
            objective_answered=(
                "Generate a protagonist component for Character System."
            ),
            generated_content=(
                "Mara is a previous protagonist draft. It is useful, but the operator "
                "wants a darker arc and stronger antagonist connection."
            ),
            parent_ready_summary=(
                "Previous Mara summary for Character System synthesis."
            ),
            key_decisions=[
                "Mara has a missing brother.",
            ],
            assumptions=[
                "Character System needs a protagonist branch.",
            ],
            open_questions=[],
            conflicts_or_risks=[],
            reusable_context=[
                "Previous protagonist context.",
            ],
            provider_name="fake_child_output_provider",
            provider_run_ref="previous_provider_run_v5_9_4",
            generation_prompt_ref="previous_prompt_v5_9_4",
        ),
        operator_acceptance_ref="operator_acceptance_previous_v5_9_4",
        accepted_at="2026-05-17T03:00:00+00:00",
    )


def fake_regeneration_provider(prompt: str, schema: dict) -> str:
    assert "PROJECT CRANKSHAFT V5.9.4" in prompt
    assert "OPERATOR REGENERATION NOTES" in prompt
    assert "Make Mara older and connect her wound directly to the antagonist." in prompt
    assert "PREVIOUS GENERATED OUTPUT CONTEXT" in prompt
    assert "Previous Mara summary" in prompt
    assert (
        "Write a Novel > Character System > Protagonist" in prompt
        or "Story Outline > Character System > Protagonist" in prompt
    )
    assert "generated_content" in schema["properties"]

    return json.dumps(
        {
            "objective_answered": (
                "Regenerate the Protagonist child objective for the Character System workstream."
            ),
            "generated_content": (
                "Mara is now an older courier whose missing brother was recruited by the antagonist faction. "
                "Her wound is distrust of institutions, and her arc gives the Character System a darker "
                "protagonist pressure that connects directly to opposition, loyalty, and verification."
            ),
            "parent_ready_summary": (
                "For Character System synthesis, regenerated Mara now connects protagonist wound, "
                "antagonist pressure, loyalty, and verification into one parent-ready arc."
            ),
            "key_decisions": [
                "Mara is older.",
                "Her brother is tied directly to the antagonist faction.",
                "Her wound is distrust of institutions.",
            ],
            "assumptions": [
                "The antagonist faction has a direct relationship to Mara's missing brother.",
            ],
            "open_questions": [
                "Did Mara know the antagonist faction before the story begins?",
            ],
            "conflicts_or_risks": [
                "Risk: darker protagonist arc may pull tone away from other workstreams.",
            ],
            "reusable_context": [
                "Use antagonist faction connection as reusable parent synthesis context.",
            ],
            "provider_run_ref": "fake_provider_run_regenerated_protagonist_v5_9_4",
            "generation_prompt_ref": "fake_prompt_regenerated_protagonist_v5_9_4",
        }
    )


def test_regeneration_version_exists() -> None:
    assert (
        CHILD_OUTPUT_REGENERATION_WITH_NOTES_VERSION
        == "v5_9_4_regeneration_with_operator_notes"
    )

    print("PASS: regeneration_version_exists")
    print()


def test_regeneration_prompt_includes_operator_notes_and_previous_output() -> None:
    tree = build_default_novel_objective_tree()
    context = build_context_for_protagonist(tree)
    previous = build_previous_source(tree)

    prompt = format_child_output_regeneration_prompt_from_context(
        context,
        operator_notes="Make Mara older and connect her wound directly to the antagonist.",
        previous_source=previous,
    )

    assert "PROJECT CRANKSHAFT V5.9.4" in prompt
    assert "OPERATOR REGENERATION NOTES" in prompt
    assert "Make Mara older" in prompt
    assert "PREVIOUS GENERATED OUTPUT CONTEXT" in prompt
    assert previous.source_id in prompt
    assert "Previous Mara summary" in prompt
    assert (
        "Write a Novel > Character System > Protagonist" in prompt
        or "Story Outline > Character System > Protagonist" in prompt
    )
    assert "Do not accept the output automatically." in prompt
    assert "Do not write upward-source metadata." in prompt

    print("PASS: regeneration_prompt_includes_operator_notes_and_previous_output")
    print()


def test_regeneration_metadata_marks_output_unaccepted_and_operator_controlled() -> None:
    tree = build_default_novel_objective_tree()
    context = build_context_for_protagonist(tree)

    source = build_child_output_source_from_generated_content(
        child_objective_node_id=context.child_objective_node_id,
        parent_objective_node_id=context.parent_objective_node_id,
        child_label=context.child_label,
        child_structural_role=context.child_structural_role,
        objective_answered="Regenerate Protagonist.",
        generated_content=(
            "Regenerated Protagonist Mara now connects directly to Character System and antagonist pressure."
        ),
        parent_ready_summary=(
            "Regenerated Mara provides Character System with a darker antagonist-linked arc."
        ),
        key_decisions=["Mara is older."],
        assumptions=["Antagonist faction is tied to Mara's family."],
        provider_name="fake_child_output_provider",
    )

    updated = child_output_source_with_regeneration_metadata(
        source,
        operator_notes=[
            "Make Mara older.",
            "Tie wound to antagonist.",
        ],
        previous_source_id="previous_source_v5_9_4",
        regeneration_index=2,
    )

    assert updated.acceptance_status == CHILD_OUTPUT_ACCEPTANCE_STATUS_GENERATED
    assert CHILD_OUTPUT_REGENERATION_METADATA_KEY in updated.metadata

    payload = updated.metadata[CHILD_OUTPUT_REGENERATION_METADATA_KEY]

    assert payload["regeneration_version"] == CHILD_OUTPUT_REGENERATION_WITH_NOTES_VERSION
    assert payload["previous_source_id"] == "previous_source_v5_9_4"
    assert payload["regeneration_index"] == 2
    assert payload["operator_controlled"] is True
    assert payload["automatic_revision_loop"] is False
    assert payload["requires_operator_acceptance"] is True
    assert payload["upward_source_metadata_written"] is False

    text = format_child_output_regeneration_metadata(updated)

    assert "CHILD OUTPUT REGENERATION" in text
    assert "Regenerated: True" in text
    assert "Previous Source ID: previous_source_v5_9_4" in text
    assert "Make Mara older." in text

    print("PASS: regeneration_metadata_marks_output_unaccepted_and_operator_controlled")
    print()


def test_ui_sets_operator_notes_without_generation() -> None:
    tree = build_default_novel_objective_tree()
    protagonist = find_node_by_label(tree, "Protagonist")

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=protagonist.objective_node_id,
    )

    CrankshaftUIShell.set_child_output_regeneration_operator_notes(
        shell,
        "Make Mara older and connect her wound directly to the antagonist.",
    )

    assert shell.latest_child_output_regeneration_operator_notes.startswith(
        "Make Mara older"
    )
    assert "Operator regeneration notes set" in (
        shell.latest_child_output_regeneration_message
    )
    assert shell.latest_child_output_source is None

    print("PASS: ui_sets_operator_notes_without_generation")
    print()


def test_ui_regenerates_selected_child_output_without_tree_mutation() -> None:
    tree = build_default_novel_objective_tree()
    protagonist = find_node_by_label(tree, "Protagonist")
    tree_before = copy.deepcopy(tree.to_dict())

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=protagonist.objective_node_id,
        provider=fake_regeneration_provider,
    )
    shell.latest_child_output_source = build_previous_source(tree)

    CrankshaftUIShell.set_child_output_regeneration_operator_notes(
        shell,
        "Make Mara older and connect her wound directly to the antagonist.",
    )

    result = CrankshaftUIShell._main_workflow_regenerate_child_output_with_operator_notes(
        shell
    )

    assert result is True
    assert shell.latest_child_output_source is not None
    assert shell.latest_child_output_source.acceptance_status == (
        CHILD_OUTPUT_ACCEPTANCE_STATUS_GENERATED
    )
    assert shell.latest_child_output_quality_validation_result is not None
    assert shell.latest_child_output_regeneration_count == 1
    assert "Regenerated V5.9.4 child output for Protagonist" in (
        shell.latest_child_output_regeneration_message
    )
    assert "Child output regenerated." in shell.status_var.value

    source = shell.latest_child_output_source

    assert "older courier" in source.generated_content
    assert source.provider_run_ref == "fake_provider_run_regenerated_protagonist_v5_9_4"
    assert CHILD_OUTPUT_REGENERATION_METADATA_KEY in source.metadata
    assert source.metadata[CHILD_OUTPUT_REGENERATION_METADATA_KEY][
        "requires_operator_acceptance"
    ] is True

    # Regeneration is UI/latest-source state only; no ObjectiveTree shape/metadata write.
    assert tree.to_dict() == tree_before

    print("PASS: ui_regenerates_selected_child_output_without_tree_mutation")
    print()


def test_regeneration_requires_operator_notes() -> None:
    tree = build_default_novel_objective_tree()
    protagonist = find_node_by_label(tree, "Protagonist")

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=protagonist.objective_node_id,
        provider=fake_regeneration_provider,
    )

    result = CrankshaftUIShell._main_workflow_regenerate_child_output_with_operator_notes(
        shell
    )

    assert result is False
    assert shell.latest_child_output_source is None
    assert "no operator regeneration notes" in (
        shell.latest_child_output_regeneration_message
    )

    print("PASS: regeneration_requires_operator_notes")
    print()


def test_review_and_workflow_buttons_expose_regeneration_controls() -> None:
    right_panel_source = inspect.getsource(CrankshaftUIShell._build_right_panels)
    review_window_source = inspect.getsource(CrankshaftUIShell.open_child_output_review_window)

    assert 'text="Add Regen Note"' in right_panel_source
    assert 'text="Regenerate Output"' in right_panel_source
    assert "command=self._main_workflow_set_child_output_regeneration_notes" in (
        right_panel_source
    )
    assert "command=self._main_workflow_regenerate_child_output_with_operator_notes" in (
        right_panel_source
    )

    assert 'text="Add Regen Note"' in review_window_source
    assert 'text="Regenerate Output"' in review_window_source

    print("PASS: review_and_workflow_buttons_expose_regeneration_controls")
    print()


def test_regeneration_status_is_operator_readable() -> None:
    tree = build_default_novel_objective_tree()
    protagonist = find_node_by_label(tree, "Protagonist")

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=protagonist.objective_node_id,
        provider=fake_regeneration_provider,
    )
    shell.latest_child_output_source = build_previous_source(tree)

    CrankshaftUIShell.set_child_output_regeneration_operator_notes(
        shell,
        "Make Mara older and connect her wound directly to the antagonist.",
    )
    CrankshaftUIShell._main_workflow_regenerate_child_output_with_operator_notes(shell)

    text = CrankshaftUIShell._format_child_output_regeneration_status(shell)

    assert "CHILD OUTPUT REGENERATION STATUS" in text
    assert "Regenerated V5.9.4 child output for Protagonist" in text
    assert "Operator Notes:" in text
    assert "Make Mara older" in text
    assert "CHILD OUTPUT REGENERATION" in text
    assert "Regenerated: True" in text

    review_text = CrankshaftUIShell._format_child_output_review_window_content(shell)

    assert "CHILD OUTPUT REGENERATION STATUS" in review_text
    assert "output remains unaccepted until operator acceptance" in review_text

    print("PASS: regeneration_status_is_operator_readable")
    print()


def test_v5_9_4_preserves_regeneration_only_boundary() -> None:
    methods = [
        format_child_output_regeneration_prompt_from_context,
        child_output_source_with_regeneration_metadata,
        format_child_output_regeneration_metadata,
        CrankshaftUIShell.set_child_output_regeneration_operator_notes,
        CrankshaftUIShell.regenerate_child_output_for_selected_objective_node_with_operator_notes,
        CrankshaftUIShell._main_workflow_regenerate_child_output_with_operator_notes,
        CrankshaftUIShell._format_child_output_regeneration_status,
    ]

    combined = "\n".join(inspect.getsource(method) for method in methods)

    forbidden_calls = [
        "request_ai_decomposition_proposal(",
        "create_parent_orchestration_unit(",
        "add_child_work_assignment(",
        "approve_decomposition_proposal_into_parent_assignments(",
        "create_runtime_task(",
        "execute_runtime_task_with_microcycle(",
        "build_runtime_topology_from_cycle(",
        "apply_objective_tree_preview_to_tree(",
        "link_parent_orchestration_to_objective_tree(",
        ".add_child_node(",
        ".add_root_node(",
        "run_full_cycle(",
        "run_active_scoped_runtime_task(",
        "assign_triad_to_objective_node(",
        "attach_parent_synthesis_artifact_to_objective_node(",
        "capture_parent_synthesis_review_items_on_attached_artifact(",
        "build_parent_synthesis_artifact_from_packet(",
        "write_child_output_source_to_upward_source_metadata(",
        "accept_child_output_source_for_upward_synthesis(",
    ]

    for forbidden in forbidden_calls:
        assert forbidden not in combined, forbidden

    print("PASS: v5_9_4_preserves_regeneration_only_boundary")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V5.9.4 REGENERATION WITH OPERATOR NOTES TESTS")
    print("=" * 80)
    print()

    test_regeneration_version_exists()
    test_regeneration_prompt_includes_operator_notes_and_previous_output()
    test_regeneration_metadata_marks_output_unaccepted_and_operator_controlled()
    test_ui_sets_operator_notes_without_generation()
    test_ui_regenerates_selected_child_output_without_tree_mutation()
    test_regeneration_requires_operator_notes()
    test_review_and_workflow_buttons_expose_regeneration_controls()
    test_regeneration_status_is_operator_readable()
    test_v5_9_4_preserves_regeneration_only_boundary()

    print("=" * 80)
    print("ALL V5.9.4 REGENERATION WITH OPERATOR NOTES TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()