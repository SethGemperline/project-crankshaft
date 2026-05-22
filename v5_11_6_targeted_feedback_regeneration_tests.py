from __future__ import annotations

import inspect
import json
from types import SimpleNamespace

from objective_tree_demo_templates import build_default_novel_objective_tree

from upward_synthesis import (
    CHILD_OUTPUT_ACCEPTANCE_STATUS_GENERATED,
    ParentSynthesisReviewItem,
    PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_REVISION_REQUESTED,
    PARENT_SYNTHESIS_REVIEW_ITEM_TYPE_OPEN_QUESTION,
)

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.11.6
# TARGETED FEEDBACK REGENERATION TESTS
# ============================================================
#
# Purpose:
# - Use loaded V5.11.5 review feedback to regenerate the targeted child output.
# - Keep regenerated output generated/unaccepted.
#
# Boundary:
# - operator-triggered regeneration only.
# - Does not accept child output.
# - Does not write upward-source metadata.
# - Does not rebuild parent synthesis.
# - Does not resolve review items automatically.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not route through Judgment.


class FakeStatusVar:
    def __init__(self):
        self.value = ""

    def set(self, value):
        self.value = value


class FakeNotebook:
    def __init__(self):
        self.selected = None

    def select(self, tab):
        self.selected = tab


def find_node_by_label(tree, label: str):
    matches = [
        node
        for node in tree.nodes_by_id.values()
        if node.label == label
    ]

    assert matches, f"Missing node label: {label}"
    return matches[0]


def make_provider():
    calls = []

    def provider(prompt, schema):
        calls.append(
            {
                "prompt": prompt,
                "schema": schema,
            }
        )

        return json.dumps(
            {
                "objective_answered": "List protagonist external goal for Protagonist",
                "generated_content": (
                    "Revised protagonist output: the protagonist's wound is now "
                    "directly connected to the conspiracy through a failed rescue "
                    "that motivates the current external goal."
                ),
                "parent_ready_summary": (
                    "The revised protagonist goal now gives Character System a "
                    "clearer emotional and plot anchor for parent synthesis."
                ),
                "key_decisions": [
                    "Connect wound to conspiracy pressure.",
                    "Preserve the external rescue goal.",
                ],
                "assumptions": [
                    "The conspiracy is personally tied to the protagonist."
                ],
                "open_questions": [
                    "How much of the failed rescue is revealed early?"
                ],
                "conflicts_or_risks": [
                    "The wound could still overshadow the external action."
                ],
                "reusable_context": [
                    "Use the failed rescue as protagonist motivation."
                ],
                "provider_run_ref": "v5_11_6_fake_provider_run_protagonist",
                "generation_prompt_ref": "v5_11_6_fake_prompt_protagonist",
            }
        )

    provider.calls = calls
    return provider


def fake_review_capture_result(parent_node, protagonist_node):
    review_items = [
        ParentSynthesisReviewItem(
            review_item_id="review_item_regen_1",
            item_type=PARENT_SYNTHESIS_REVIEW_ITEM_TYPE_OPEN_QUESTION,
            status=PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_REVISION_REQUESTED,
            owner_objective_node_id=parent_node.objective_node_id,
            source_artifact_id="artifact_character_system_v5_11_6",
            source_field="unresolved_questions",
            prompt="Protagonist: Clarify protagonist wound and conspiracy link.",
            reason=(
                "The protagonist revision needs to connect the wound, external goal, "
                "and conspiracy pressure more directly."
            ),
            priority="normal",
            created_at="2026-05-20T00:00:00+00:00",
            metadata={
                "target_type": "child",
                "target_label": "Protagonist",
                "target_node_id": protagonist_node.objective_node_id,
                "targeting_version": "V5.11.4",
            },
        ),
    ]

    return SimpleNamespace(
        captured=True,
        objective_node_id=parent_node.objective_node_id,
        objective_node_label=parent_node.label,
        artifact_id="artifact_character_system_v5_11_6",
        operator_capture_ref="operator_capture_v5_11_6",
        review_item_count=1,
        open_item_count=0,
        review_items=review_items,
        message="Captured 1 synthesis review item for V5.11.6.",
    )


def make_shell_stub(*, tree, selected_objective_node_id):
    provider = make_provider()

    shell = SimpleNamespace(
        objective_tree_state=tree,
        selected_objective_node_id=selected_objective_node_id,
        objective_tree_selection_message="V5.11.6 regeneration fixture.",
        latest_parent_synthesis_review_capture_result=None,
        latest_parent_synthesis_review_capture_message=(
            "No parent synthesis review items have been captured yet."
        ),
        latest_parent_synthesis_review_status_message=(
            "No parent synthesis review item status update has been performed yet."
        ),
        latest_review_item_regeneration_feedback=None,
        latest_review_item_regeneration_feedback_message=(
            "No review item has been converted into child-output regeneration feedback yet."
        ),
        latest_child_output_regeneration_operator_notes="",
        latest_child_output_regeneration_message=(
            "No child output regeneration has been requested yet."
        ),
        latest_child_output_regeneration_count=0,
        latest_child_output_source=None,
        latest_child_output_generation_message="No child output has been generated yet.",
        latest_child_output_generation_raw_text="",
        latest_child_output_quality_validation_result=None,
        latest_child_output_quality_validation_message=(
            "No child output quality validation has been performed yet."
        ),
        latest_child_output_upward_source_bridge_result="old_bridge_should_clear",
        latest_child_output_upward_source_bridge_message="old bridge message",
        latest_child_output_review_message="No child output has been reviewed yet.",
        latest_parent_synthesis_rebuild_result=None,
        latest_parent_synthesis_rebuild_message=(
            "No parent synthesis rebuild from revised outputs has been performed yet."
        ),
        latest_parent_synthesis_rebuild_count=0,
        latest_child_output_prompt_context=None,
        child_output_generation_provider=provider,
        ai_decomposition_response_provider=None,
        objective_tree_review_collaboration_selected_item_id=None,
        objective_tree_review_collaboration_message="No review item selected.",
        objective_tree_right_notebook=FakeNotebook(),
        objective_tree_review_collaboration_tab="review_collaboration_tab",
        objective_tree_review_collaboration_text=None,
        drawer_lines=[],
        status_var=FakeStatusVar(),
    )

    def _append_drawer_line(message):
        shell.drawer_lines.append(message)

    def refresh_views(message):
        shell.refreshed_message = message

    shell._append_drawer_line = _append_drawer_line
    shell.refresh_views = refresh_views
    shell.fake_provider = provider

    return shell


def prepare_shell_with_loaded_feedback():
    tree = build_default_novel_objective_tree()
    character_system = find_node_by_label(tree, "Character System")
    protagonist = find_node_by_label(tree, "Protagonist")

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=character_system.objective_node_id,
    )
    shell.latest_parent_synthesis_review_capture_result = fake_review_capture_result(
        character_system,
        protagonist,
    )
    shell.objective_tree_review_collaboration_selected_item_id = "review_item_regen_1"

    loaded = CrankshaftUIShell._v5_11_load_selected_review_item_as_regeneration_feedback(
        shell
    )

    assert loaded is True

    return shell, protagonist


def test_targeted_regeneration_helpers_exist() -> None:
    source = inspect.getsource(CrankshaftUIShell)

    assert "PROJECT CRANKSHAFT V5.11.6" in source
    assert "TARGETED FEEDBACK TO CHILD OUTPUT REGENERATION" in source
    assert "def _v5_11_regenerate_child_output_from_loaded_feedback" in source

    print("PASS: targeted_regeneration_helpers_exist")
    print()


def test_loaded_feedback_regenerates_target_child_output() -> None:
    shell, protagonist = prepare_shell_with_loaded_feedback()

    result = CrankshaftUIShell._v5_11_regenerate_child_output_from_loaded_feedback(
        shell
    )

    source = shell.latest_child_output_source

    assert result is True
    assert source is not None
    assert source.child_label == "Protagonist"
    assert source.child_objective_node_id == protagonist.objective_node_id
    assert source.acceptance_status == CHILD_OUTPUT_ACCEPTANCE_STATUS_GENERATED
    assert "Revised protagonist output" in source.generated_content
    assert shell.selected_objective_node_id == protagonist.objective_node_id
    assert shell.latest_child_output_upward_source_bridge_result is None
    assert "Output remains unaccepted" in shell.latest_child_output_regeneration_message
    assert shell.latest_child_output_regeneration_count == 1
    assert len(shell.fake_provider.calls) == 1
    assert "Clarify protagonist wound" in shell.fake_provider.calls[0]["prompt"]

    print("PASS: loaded_feedback_regenerates_target_child_output")
    print()


def test_regeneration_requires_loaded_feedback() -> None:
    tree = build_default_novel_objective_tree()
    character_system = find_node_by_label(tree, "Character System")

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=character_system.objective_node_id,
    )

    result = CrankshaftUIShell._v5_11_regenerate_child_output_from_loaded_feedback(
        shell
    )

    assert result is False
    assert shell.latest_child_output_source is None
    assert "no targeted feedback has been loaded" in (
        shell.latest_child_output_regeneration_message
    )

    print("PASS: regeneration_requires_loaded_feedback")
    print()


def test_regeneration_rejects_missing_target_child() -> None:
    tree = build_default_novel_objective_tree()
    character_system = find_node_by_label(tree, "Character System")

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=character_system.objective_node_id,
    )

    shell.latest_review_item_regeneration_feedback = SimpleNamespace(
        review_item_id="review_item_missing_child",
        target_child_label="Missing Child",
        regeneration_notes=(
            "Regenerate the missing child output with clearer review feedback."
        ),
        blocking_flags=[],
    )

    result = CrankshaftUIShell._v5_11_regenerate_child_output_from_loaded_feedback(
        shell
    )

    assert result is False
    assert "Missing Child was not found" in (
        shell.latest_child_output_regeneration_message
    )

    print("PASS: regeneration_rejects_missing_target_child")
    print()


def test_review_panel_source_exposes_regenerate_child_button() -> None:
    source = inspect.getsource(CrankshaftUIShell._build_right_panels)

    assert "V5.11.6 Targeted Feedback -> Child Output Regeneration" in source
    assert "Regenerate Child" in source

    print("PASS: review_panel_source_exposes_regenerate_child_button")
    print()


def test_context_block_shows_regeneration_status() -> None:
    source = inspect.getsource(
        CrankshaftUIShell._v5_11_format_selected_review_item_context_block
    )

    assert "Regeneration run: completed; output remains unaccepted." in source
    assert "Available now in V5.11." in source
    assert "regenerate targeted child output from loaded feedback" in source

    print("PASS: context_block_shows_regeneration_status")
    print()


def test_targeted_regeneration_preserves_boundaries() -> None:
    source = inspect.getsource(
        CrankshaftUIShell._v5_11_regenerate_child_output_from_loaded_feedback
    )

    forbidden_calls = [
        "accept_child_output_source_for_upward_synthesis(",
        "write_child_output_source_to_upward_source_metadata(",
        "build_parent_synthesis_rebuild_result(",
        "update_parent_synthesis_review_capture_item_status(",
        "create_runtime_task(",
        "execute_runtime_task",
        "runtime_topology_state",
        "request_ai_decomposition_proposal(",
    ]

    for forbidden in forbidden_calls:
        assert forbidden not in source, forbidden

    assert "_main_workflow_regenerate_child_output_with_operator_notes" in source

    print("PASS: targeted_regeneration_preserves_boundaries")
    print()


def main() -> None:
    test_targeted_regeneration_helpers_exist()
    test_loaded_feedback_regenerates_target_child_output()
    test_regeneration_requires_loaded_feedback()
    test_regeneration_rejects_missing_target_child()
    test_review_panel_source_exposes_regenerate_child_button()
    test_context_block_shows_regeneration_status()
    test_targeted_regeneration_preserves_boundaries()

    print("=" * 80)
    print("ALL V5.11.6 TARGETED FEEDBACK REGENERATION TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    main()