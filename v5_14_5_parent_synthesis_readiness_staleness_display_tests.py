from __future__ import annotations

import inspect
from types import SimpleNamespace

from level_synthesis import (
    LEVEL_SYNTHESIS_DISPLAY_STATE_CHILDREN_READY_PARENT_MISSING,
    LEVEL_SYNTHESIS_DISPLAY_STATE_MISSING_LEVEL,
    LEVEL_SYNTHESIS_DISPLAY_STATE_PARENT_STALE,
    LEVEL_SYNTHESIS_DISPLAY_STATE_SUBMITTED_UPWARD,
    LEVEL_SYNTHESIS_DISPLAY_VERSION,
    build_level_synthesis_display_state,
    format_level_synthesis_display_state,
)
from objective_tree_demo_templates import build_default_novel_objective_tree
from upward_synthesis import (
    CHILD_OUTPUT_ACCEPTANCE_STATUS_ACCEPTED,
    ParentSynthesisArtifact,
    UPWARD_OUTPUT_SOURCE_METADATA_KEY,
    attach_parent_synthesis_artifact_to_objective_node,
)
from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.14.5
# PARENT SYNTHESIS READINESS / STALENESS DISPLAY TESTS
# ============================================================
#
# Purpose:
# - Show children-ready / parent-unsynthesized.
# - Show parent artifact ready / submitted upward.
# - Show stale-after-child-change.
# - Show missing synthesis levels on root/workstream cards.
# - Surface display through center ObjectiveTree card helpers, not a new
#   side-panel button wall.
#
# Boundary:
# - Display only.
# - No artifact generation.
# - No automatic attachment.
# - No AI call.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No question capture.


def find_node_by_label(tree, label: str):
    matches = [
        node
        for node in tree.nodes_by_id.values()
        if node.label == label
    ]

    assert matches, f"Missing node label: {label}"
    return matches[0]


def mark_child_output_accepted(
    tree,
    label: str,
    marker: str,
    *,
    accepted_at: str = "2026-06-02T08:00:00+00:00",
):
    node = find_node_by_label(tree, label)

    node.metadata[UPWARD_OUTPUT_SOURCE_METADATA_KEY] = {
        "source_kind": "accepted_child_output_source",
        "child_output_source_id": f"child_output_{marker}",
        "acceptance_status": CHILD_OUTPUT_ACCEPTANCE_STATUS_ACCEPTED,
        "synthesis_ready": True,
        "parent_ready_summary": f"{label} accepted output summary for {marker}.",
        "accepted_facts": [
            f"{label} accepted fact for {marker}.",
        ],
        "accepted_at": accepted_at,
    }

    return node


def mark_character_system_children_ready(tree) -> None:
    mark_child_output_accepted(tree, "Protagonist", "protagonist")
    mark_child_output_accepted(tree, "Antagonist / Opposition", "antagonist")
    mark_child_output_accepted(tree, "Supporting Cast", "supporting_cast")


def make_parent_artifact(
    node,
    marker: str,
    *,
    created_at: str = "2026-06-02T09:00:00+00:00",
) -> ParentSynthesisArtifact:
    return ParentSynthesisArtifact(
        artifact_id=f"parent_artifact_{marker}",
        owner_objective_node_id=node.objective_node_id,
        artifact_type="Parent Synthesis Artifact",
        title=f"{node.label} — V5.14.5 Parent Artifact",
        integrated_summary=(
            f"{node.label} integrates immediate child outputs for marker {marker}."
        ),
        accepted_facts=[
            f"{node.label} parent-level fact for {marker}.",
        ],
        resolved_conflicts=[],
        unresolved_questions=[],
        revision_requests=[],
        recommended_next_actions=[
            "Submit this synthesized parent artifact upward.",
        ],
        source_child_packet_refs=[
            f"child_output_{marker}_source_a",
            f"child_output_{marker}_source_b",
        ],
        operator_approval_ref=f"approval_{marker}",
        created_at=created_at,
        provider_run_ref=f"provider_run_{marker}",
        metadata={
            "v5_14_5_fixture": True,
        },
    )


def attach_parent_artifact(
    tree,
    label: str,
    marker: str,
    *,
    attached_at: str = "2026-06-02T09:05:00+00:00",
):
    node = find_node_by_label(tree, label)
    artifact = make_parent_artifact(
        node,
        marker,
        created_at=attached_at,
    )

    result = attach_parent_synthesis_artifact_to_objective_node(
        tree=tree,
        objective_node_id=node.objective_node_id,
        artifact=artifact,
        operator_approval_ref=f"attach_{marker}",
        notes="V5.14.5 display fixture.",
        attached_at=attached_at,
    )

    assert result.attached is True

    return node, artifact, result


def make_shell_stub(tree):
    return SimpleNamespace(
        objective_tree_state=tree,
    )


def test_level_synthesis_display_contract_exists() -> None:
    import level_synthesis

    source = inspect.getsource(level_synthesis)

    assert (
        LEVEL_SYNTHESIS_DISPLAY_VERSION
        == "v5_14_5_parent_synthesis_readiness_staleness_display"
    )
    assert "class LevelSynthesisDisplayState" in source
    assert "def build_level_synthesis_display_state" in source
    assert "def format_level_synthesis_display_state" in source

    print("PASS: level_synthesis_display_contract_exists")
    print()


def test_children_ready_parent_missing_display_state() -> None:
    tree = build_default_novel_objective_tree()
    mark_character_system_children_ready(tree)

    character_system = find_node_by_label(tree, "Character System")

    display = build_level_synthesis_display_state(
        tree=tree,
        objective_node_id=character_system.objective_node_id,
    )

    assert display.built is True
    assert (
        display.display_state
        == LEVEL_SYNTHESIS_DISPLAY_STATE_CHILDREN_READY_PARENT_MISSING
    )
    assert display.children_ready is True
    assert display.parent_artifact_available is False
    assert display.submitted_upward_ready is False
    assert display.badge_text == "[CHILDREN READY]"
    assert "parent missing" in display.card_line
    assert "needs its own parent/workstream synthesis artifact" in display.detail_line

    formatted = format_level_synthesis_display_state(display)
    assert "Children Ready: True" in formatted
    assert "Parent Artifact Available: False" in formatted

    print("PASS: children_ready_parent_missing_display_state")
    print(formatted)
    print()


def test_parent_ready_submitted_upward_display_state() -> None:
    tree = build_default_novel_objective_tree()
    mark_character_system_children_ready(tree)
    attach_parent_artifact(tree, "Character System", "character_system")

    character_system = find_node_by_label(tree, "Character System")

    display = build_level_synthesis_display_state(
        tree=tree,
        objective_node_id=character_system.objective_node_id,
    )

    assert display.built is True
    assert display.display_state == LEVEL_SYNTHESIS_DISPLAY_STATE_SUBMITTED_UPWARD
    assert display.children_ready is True
    assert display.parent_artifact_available is True
    assert display.submitted_upward_ready is True
    assert display.badge_text == "[SUBMITTED UPWARD]"
    assert "parent artifact ready upward" in display.card_line
    assert display.source_artifact_id == "parent_artifact_character_system"

    print("PASS: parent_ready_submitted_upward_display_state")
    print(format_level_synthesis_display_state(display))
    print()


def test_parent_stale_after_child_change_display_state() -> None:
    tree = build_default_novel_objective_tree()

    mark_child_output_accepted(
        tree,
        "Protagonist",
        "protagonist",
        accepted_at="2026-06-02T08:00:00+00:00",
    )
    mark_child_output_accepted(
        tree,
        "Antagonist / Opposition",
        "antagonist",
        accepted_at="2026-06-02T08:00:00+00:00",
    )
    mark_child_output_accepted(
        tree,
        "Supporting Cast",
        "supporting_cast",
        accepted_at="2026-06-02T08:00:00+00:00",
    )

    attach_parent_artifact(
        tree,
        "Character System",
        "character_system_stale",
        attached_at="2026-06-02T09:00:00+00:00",
    )

    mark_child_output_accepted(
        tree,
        "Supporting Cast",
        "supporting_cast_revised",
        accepted_at="2026-06-02T10:00:00+00:00",
    )

    character_system = find_node_by_label(tree, "Character System")

    display = build_level_synthesis_display_state(
        tree=tree,
        objective_node_id=character_system.objective_node_id,
    )

    assert display.built is True
    assert display.display_state == LEVEL_SYNTHESIS_DISPLAY_STATE_PARENT_STALE
    assert display.parent_artifact_available is True
    assert display.parent_artifact_stale is True
    assert display.submitted_upward_ready is False
    assert display.badge_text == "[PARENT STALE]"
    assert "stale after child change" in display.card_line

    print("PASS: parent_stale_after_child_change_display_state")
    print(format_level_synthesis_display_state(display))
    print()


def test_root_missing_synthesis_level_display_state() -> None:
    tree = build_default_novel_objective_tree()
    mark_character_system_children_ready(tree)

    root = find_node_by_label(tree, "Story Outline")

    display = build_level_synthesis_display_state(
        tree=tree,
        objective_node_id=root.objective_node_id,
    )

    assert display.built is True
    assert display.display_state == LEVEL_SYNTHESIS_DISPLAY_STATE_MISSING_LEVEL
    assert display.children_ready is False
    assert display.parent_artifact_available is False
    assert display.submitted_upward_ready is False
    assert display.badge_text == "[SYNTHESIS MISSING]"
    assert "0/5 immediate sources ready" in display.card_line
    assert "Character System" in display.detail_line

    print("PASS: root_missing_synthesis_level_display_state")
    print(format_level_synthesis_display_state(display))
    print()


def test_ui_card_helper_surfaces_level_synthesis_display_line() -> None:
    tree = build_default_novel_objective_tree()
    mark_character_system_children_ready(tree)

    shell = make_shell_stub(tree)
    character_system = find_node_by_label(tree, "Character System")

    card_line = CrankshaftUIShell._v5_14_5_level_synthesis_card_line_for_node_id(
        shell,
        character_system.objective_node_id,
    )

    assert "[CHILDREN READY]" in card_line
    assert "parent missing" in card_line

    root = find_node_by_label(tree, "Story Outline")

    root_card_line = CrankshaftUIShell._v5_14_5_level_synthesis_card_line_for_node_id(
        shell,
        root.objective_node_id,
    )

    assert "[SYNTHESIS MISSING]" in root_card_line
    assert "0/5 immediate sources ready" in root_card_line

    print("PASS: ui_card_helper_surfaces_level_synthesis_display_line")
    print(card_line)
    print(root_card_line)
    print()


def test_ui_card_builder_includes_v5_14_5_display_hook_without_button_wall() -> None:
    source = inspect.getsource(CrankshaftUIShell._build_objective_tree_visual_card)
    right_panels_source = inspect.getsource(CrankshaftUIShell._build_right_panels)

    # V5.14.5 originally surfaced synthesis state directly through
    # _v5_14_5_level_synthesis_card_line_for_node_id.
    #
    # V5.15.2 moved visible card status/action ownership into the map-card
    # action model, so the card builder now consumes V5.14 readiness/display
    # indirectly through _v5_15_2_map_card_action_state_for_node_id.
    assert (
        "_v5_14_5_level_synthesis_card_line_for_node_id" in source
        or "_v5_15_2_map_card_action_state_for_node_id" in source
    )

    assert (
        "synthesis_card_line" in source
        or "action_card_line" in source
        or "_v5_15_12_compact_card_progress_line" in source
    )

    assert (
        "status_lines.append(synthesis_card_line)" in source
        or "status_lines.append(action_card_line)" in source
        or "_v5_15_12_compact_card_progress_line" in source
    )

    assert "build_level_synthesis_display_state" not in right_panels_source
    assert "format_level_synthesis_display_state" not in right_panels_source

    print("PASS: ui_card_builder_includes_v5_14_5_display_hook_without_button_wall")
    print()

if __name__ == "__main__":
    test_level_synthesis_display_contract_exists()
    test_children_ready_parent_missing_display_state()
    test_parent_ready_submitted_upward_display_state()
    test_parent_stale_after_child_change_display_state()
    test_root_missing_synthesis_level_display_state()
    test_ui_card_helper_surfaces_level_synthesis_display_line()
    test_ui_card_builder_includes_v5_14_5_display_hook_without_button_wall()

    print("ALL V5.14.5 PARENT SYNTHESIS READINESS / STALENESS DISPLAY TESTS PASSED")