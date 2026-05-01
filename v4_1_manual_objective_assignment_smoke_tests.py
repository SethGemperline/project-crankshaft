from __future__ import annotations

from objective_tree import (
    OBJECTIVE_NODE_STATUS_ACTIVE,
    format_objective_node_detail,
    format_objective_node_path,
    format_objective_tree,
    format_objective_tree_validation_result,
    make_objective_tree,
    validate_objective_tree,
)

# ============================================================
# PROJECT CRANKSHAFT V4.1
# MANUAL OBJECTIVE ASSIGNMENT SMOKE TESTS
# ============================================================
#
# Purpose:
# - Prove objective nodes can be manually reparented safely.
# - Prove circular parent assignments are blocked.
# - Prove subtree depths update after reassignment.
# - Prove sibling/path summaries work.
#
# Boundary:
# - No AI decomposition.
# - No parent triads.
# - No multi-triad runtime.
# - No autonomous routing.
# - No Judgment or Completion changes.


def build_sample_tree():
    tree = make_objective_tree(label="Build RPG Prototype")

    root = tree.add_root_node(
        label="Build RPG Prototype",
        objective_field_ref="field_root_rpg",
        status=OBJECTIVE_NODE_STATUS_ACTIVE,
    )

    world = tree.add_child_node(
        parent_objective_node_id=root.objective_node_id,
        label="World Design",
        objective_field_ref="field_world",
    )

    combat = tree.add_child_node(
        parent_objective_node_id=root.objective_node_id,
        label="Combat Design",
        objective_field_ref="field_combat",
    )

    starter_zone = tree.add_child_node(
        parent_objective_node_id=world.objective_node_id,
        label="Starter Zone",
        objective_field_ref="field_starter_zone",
    )

    tutorial_fight = tree.add_child_node(
        parent_objective_node_id=combat.objective_node_id,
        label="Tutorial Fight",
        objective_field_ref="field_tutorial_fight",
    )

    return tree, root, world, combat, starter_zone, tutorial_fight


def assert_valid_tree(tree, *, label: str) -> None:
    result = validate_objective_tree(tree)

    assert result.is_valid, (
        f"{label}: expected valid tree, warnings={result.warning_flags}"
    )

    print(f"PASS: {label}")
    print(format_objective_tree(tree))
    print()
    print(format_objective_tree_validation_result(result))
    print()


def test_reassign_leaf_node_to_new_parent() -> None:
    tree, root, world, combat, starter_zone, tutorial_fight = build_sample_tree()

    tree.reassign_parent(
        objective_node_id=starter_zone.objective_node_id,
        new_parent_objective_node_id=combat.objective_node_id,
    )

    assert starter_zone.parent_objective_node_id == combat.objective_node_id
    assert starter_zone.objective_node_id not in world.child_objective_node_ids
    assert starter_zone.objective_node_id in combat.child_objective_node_ids
    assert starter_zone.depth == 2

    path = format_objective_node_path(tree, starter_zone.objective_node_id)
    assert path == "Build RPG Prototype > Combat Design > Starter Zone"

    assert_valid_tree(tree, label="reassign_leaf_node_to_new_parent")


def test_reassign_subtree_updates_depths() -> None:
    tree, root, world, combat, starter_zone, tutorial_fight = build_sample_tree()

    cave = tree.add_child_node(
        parent_objective_node_id=starter_zone.objective_node_id,
        label="Starter Cave",
        objective_field_ref="field_starter_cave",
    )

    assert starter_zone.depth == 2
    assert cave.depth == 3

    tree.reassign_parent(
        objective_node_id=starter_zone.objective_node_id,
        new_parent_objective_node_id=root.objective_node_id,
    )

    assert starter_zone.parent_objective_node_id == root.objective_node_id
    assert starter_zone.depth == 1
    assert cave.depth == 2

    path = format_objective_node_path(tree, cave.objective_node_id)
    assert path == "Build RPG Prototype > Starter Zone > Starter Cave"

    assert_valid_tree(tree, label="reassign_subtree_updates_depths")


def test_rejects_reparenting_root() -> None:
    tree, root, world, combat, starter_zone, tutorial_fight = build_sample_tree()

    try:
        tree.reassign_parent(
            objective_node_id=root.objective_node_id,
            new_parent_objective_node_id=world.objective_node_id,
        )
    except ValueError as exc:
        assert "Cannot reassign the root objective node" in str(exc)
        print("PASS: rejects_reparenting_root")
        print(str(exc))
        print()
        return

    raise AssertionError("Expected reassign_parent to reject root reassignment.")


def test_rejects_self_parent_cycle() -> None:
    tree, root, world, combat, starter_zone, tutorial_fight = build_sample_tree()

    try:
        tree.reassign_parent(
            objective_node_id=world.objective_node_id,
            new_parent_objective_node_id=world.objective_node_id,
        )
    except ValueError as exc:
        assert "would create a cycle" in str(exc)
        print("PASS: rejects_self_parent_cycle")
        print(str(exc))
        print()
        return

    raise AssertionError("Expected self-parent reassignment to be rejected.")


def test_rejects_descendant_parent_cycle() -> None:
    tree, root, world, combat, starter_zone, tutorial_fight = build_sample_tree()

    try:
        tree.reassign_parent(
            objective_node_id=world.objective_node_id,
            new_parent_objective_node_id=starter_zone.objective_node_id,
        )
    except ValueError as exc:
        assert "would create a cycle" in str(exc)
        print("PASS: rejects_descendant_parent_cycle")
        print(str(exc))
        print()
        return

    raise AssertionError("Expected descendant-parent reassignment to be rejected.")


def test_sibling_and_node_summary() -> None:
    tree, root, world, combat, starter_zone, tutorial_fight = build_sample_tree()

    siblings = tree.get_sibling_nodes(world.objective_node_id)
    assert len(siblings) == 1
    assert siblings[0].label == "Combat Design"

    summary = tree.get_objective_node_summary(starter_zone.objective_node_id)

    assert summary["label"] == "Starter Zone"
    assert summary["parent_label"] == "World Design"
    assert summary["child_count"] == 0
    assert summary["sibling_count"] == 0
    assert summary["path"] == "Build RPG Prototype > World Design > Starter Zone"

    detail = format_objective_node_detail(
        tree,
        starter_zone.objective_node_id,
    )

    assert "OBJECTIVE NODE DETAIL" in detail
    assert "Label: Starter Zone" in detail
    assert "Parent Label: World Design" in detail
    assert "Path" in detail
    assert "Build RPG Prototype > World Design > Starter Zone" in detail

    print("PASS: sibling_and_node_summary")
    print(summary)
    print()
    print(detail)
    print()


def main() -> None:
    print("=" * 72)
    print("PROJECT CRANKSHAFT V4.1 MANUAL OBJECTIVE ASSIGNMENT SMOKE TESTS")
    print("=" * 72)

    test_reassign_leaf_node_to_new_parent()
    test_reassign_subtree_updates_depths()
    test_rejects_reparenting_root()
    test_rejects_self_parent_cycle()
    test_rejects_descendant_parent_cycle()
    test_sibling_and_node_summary()

    print("=" * 72)
    print("ALL V4.1 MANUAL OBJECTIVE ASSIGNMENT SMOKE TESTS PASSED")
    print("=" * 72)


if __name__ == "__main__":
    main()