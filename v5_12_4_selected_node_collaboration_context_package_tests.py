from __future__ import annotations

import inspect
from types import SimpleNamespace

from collaboration_context import (
    SELECTED_NODE_COLLABORATION_CONTEXT_PACKAGE_VERSION,
    build_selected_node_collaboration_context_package,
    format_selected_node_collaboration_context_package,
    validate_selected_node_collaboration_context_package,
)
from objective_tree_demo_templates import build_default_novel_objective_tree
from upward_synthesis import (
    PARENT_SYNTHESIS_ARTIFACT_METADATA_KEY,
    PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_OPEN,
    PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_REVISION_REQUESTED,
    UPWARD_OUTPUT_SOURCE_METADATA_KEY,
)
from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.12.4
# SELECTED-NODE COLLABORATION CONTEXT PACKAGE TESTS
# ============================================================
#
# Purpose:
# - Build read-only grounding for a selected collaboration question.
# - Prove a question can connect to the correct child node, owning parent,
#   ObjectiveTree lineage, parent artifact, and accepted child upward source.
# - Preview the package in the existing Review / Collaboration panel without
#   adding more button machinery.
#
# Boundary:
# - Read-only context package only.
# - No AI/provider calls.
# - No approved guidance writeback.
# - No review status mutation.
# - No ObjectiveTree structural mutation.
# - No RuntimeTasks.
# - No RuntimeTopology mutation.
# - No regeneration or synthesis behavior changes.


def find_node_by_label(tree, label: str):
    matches = [
        node
        for node in tree.nodes_by_id.values()
        if node.label == label
    ]

    assert matches, f"Missing node label: {label}"
    return matches[0]


def build_grounded_fixture():
    tree = build_default_novel_objective_tree()
    character_system = find_node_by_label(tree, "Character System")
    protagonist = find_node_by_label(tree, "Protagonist")

    character_system.metadata[PARENT_SYNTHESIS_ARTIFACT_METADATA_KEY] = [
        {
            "artifact_id": "artifact_character_system_context_fixture",
            "artifact": {
                "artifact_id": "artifact_character_system_context_fixture",
                "title": "Character System — Synthesis Draft",
                "integrated_summary": (
                    "The character workstream establishes Lila as a local "
                    "investigator pressured by a corporate cover-up."
                ),
            },
        }
    ]

    protagonist.metadata[UPWARD_OUTPUT_SOURCE_METADATA_KEY] = {
        "source_kind": "accepted_child_output_source",
        "child_output_source_id": "child_output_source_protagonist_context_fixture",
        "child_objective_node_id": protagonist.objective_node_id,
        "parent_objective_node_id": character_system.objective_node_id,
        "child_label": protagonist.label,
        "objective_answered": (
            "Define the protagonist's motivation, wound, and investigation."
        ),
        "parent_ready_summary": (
            "Lila investigates her father's disappearance and discovers "
            "evidence of the cover-up."
        ),
        "acceptance_status": "accepted",
        "synthesis_ready": True,
    }

    items = [
        SimpleNamespace(
            review_item_id="question_protagonist_context_1",
            status=PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_OPEN,
            question_or_prompt=(
                "Protagonist: How does Lila's investigation expose the cover-up?"
            ),
            target_type="unresolved",
            target_node_id="",
            target_label="",
        ),
        SimpleNamespace(
            review_item_id="question_protagonist_context_2",
            status=PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_REVISION_REQUESTED,
            question_or_prompt=(
                "Protagonist: What personal risk makes the investigation costly?"
            ),
            target_type="child",
            target_node_id=protagonist.objective_node_id,
            target_label="Protagonist",
        ),
    ]

    capture_result = SimpleNamespace(
        captured=True,
        objective_node_id=character_system.objective_node_id,
        objective_node_label=character_system.label,
        artifact_id="artifact_character_system_context_fixture",
        operator_capture_ref="capture_context_fixture",
        review_item_count=len(items),
        open_item_count=1,
        review_items=items,
        message="Captured Character System context fixture.",
    )

    return tree, character_system, protagonist, items, capture_result


def test_context_package_contract_exists() -> None:
    import collaboration_context

    source = inspect.getsource(collaboration_context)

    assert (
        SELECTED_NODE_COLLABORATION_CONTEXT_PACKAGE_VERSION
        == "v5_12_4_selected_node_collaboration_context_package"
    )
    assert "class SelectedNodeCollaborationContextPackage" in source
    assert "def build_selected_node_collaboration_context_package" in source
    assert "def format_selected_node_collaboration_context_package" in source
    assert "No AI/provider calls." in source

    print("PASS: context_package_contract_exists")
    print()


def test_question_infers_child_node_and_collects_grounding() -> None:
    tree, character_system, protagonist, items, capture_result = (
        build_grounded_fixture()
    )

    package = build_selected_node_collaboration_context_package(
        tree=tree,
        capture_result=capture_result,
        review_item=items[0],
        operator_selected_node_id=character_system.objective_node_id,
    )

    assert package.built is True
    assert package.context_node_id == protagonist.objective_node_id
    assert package.context_node_label == "Protagonist"
    assert package.owning_parent_node_id == character_system.objective_node_id
    assert package.owning_parent_label == "Character System"
    assert package.source_artifact_title == "Character System — Synthesis Draft"
    assert package.accepted_child_output_available is True
    assert (
        package.accepted_child_output_source_id
        == "child_output_source_protagonist_context_fixture"
    )
    assert package.active_question_count_for_context_node == 2
    assert "Protagonist" in package.lineage_labels

    validation = validate_selected_node_collaboration_context_package(package)

    assert validation.is_valid is True
    assert validation.blocking_flags == []

    print("PASS: question_infers_child_node_and_collects_grounding")
    print()


def test_missing_child_output_is_explicit_not_blocking() -> None:
    tree, character_system, protagonist, items, capture_result = (
        build_grounded_fixture()
    )

    protagonist.metadata.pop(UPWARD_OUTPUT_SOURCE_METADATA_KEY)

    package = build_selected_node_collaboration_context_package(
        tree=tree,
        capture_result=capture_result,
        review_item=items[0],
        operator_selected_node_id=character_system.objective_node_id,
    )

    assert package.built is True
    assert package.context_node_label == "Protagonist"
    assert package.accepted_child_output_available is False
    assert (
        "Accepted child upward-source context is unavailable for this node."
        in package.missing_grounding
    )

    validation = validate_selected_node_collaboration_context_package(package)

    assert validation.is_valid is True

    print("PASS: missing_child_output_is_explicit_not_blocking")
    print()


def test_formatter_reads_like_future_ai_grounding_preview() -> None:
    tree, character_system, _protagonist, items, capture_result = (
        build_grounded_fixture()
    )

    package = build_selected_node_collaboration_context_package(
        tree=tree,
        capture_result=capture_result,
        review_item=items[0],
        operator_selected_node_id=character_system.objective_node_id,
    )

    formatted = format_selected_node_collaboration_context_package(package)

    assert "V5.12.4 SELECTED-NODE COLLABORATION CONTEXT PACKAGE" in formatted
    assert "Context Node: Protagonist" in formatted
    assert "Owning Workstream: Character System" in formatted
    assert "SOURCE PARENT ARTIFACT" in formatted
    assert "ACCEPTED CHILD OUTPUT GROUNDING" in formatted
    assert "FUTURE AI COLLABORATION" in formatted
    assert "Ask for an explanation of the selected question." in formatted

    print("PASS: formatter_reads_like_future_ai_grounding_preview")
    print()


def test_ui_panel_embeds_context_preview_without_new_button_actions() -> None:
    shell_source = inspect.getsource(CrankshaftUIShell)
    panel_source = inspect.getsource(
        CrankshaftUIShell._format_v5_11_review_collaboration_panel
    )

    assert "PROJECT CRANKSHAFT V5.12.4" in shell_source
    assert "def _v5_12_4_build_selected_review_item_collaboration_context_package" in shell_source
    assert "def _v5_12_4_format_selected_review_item_collaboration_context_package" in shell_source
    assert "_v5_12_4_format_selected_review_item_collaboration_context_package" in panel_source

    assert "Ask AI" not in panel_source
    assert "Approve Guidance" not in panel_source
    assert "Send Guidance" not in panel_source

    print("PASS: ui_panel_embeds_context_preview_without_new_button_actions")
    print()


def test_context_package_preserves_read_only_boundary() -> None:
    import collaboration_context

    source = inspect.getsource(collaboration_context)

    forbidden = [
        "import tkinter",
        "from tkinter",
        "Ollama",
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

    print("PASS: context_package_preserves_read_only_boundary")
    print()


def main() -> None:
    test_context_package_contract_exists()
    test_question_infers_child_node_and_collects_grounding()
    test_missing_child_output_is_explicit_not_blocking()
    test_formatter_reads_like_future_ai_grounding_preview()
    test_ui_panel_embeds_context_preview_without_new_button_actions()
    test_context_package_preserves_read_only_boundary()

    print("=" * 80)
    print("ALL V5.12.4 SELECTED-NODE COLLABORATION CONTEXT PACKAGE TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    main()