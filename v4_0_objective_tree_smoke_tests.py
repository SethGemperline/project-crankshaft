from __future__ import annotations

from objective_tree import (
    OBJECTIVE_NODE_STATUS_ACTIVE,
    OBJECTIVE_NODE_STATUS_BLOCKED,
    OBJECTIVE_NODE_STATUS_COMPLETE,
    OBJECTIVE_NODE_STATUS_PROPOSED,
    ObjectiveTree,
    format_objective_node_path,
    format_objective_tree,
    format_objective_tree_validation_result,
    make_objective_tree,
    validate_objective_tree,
)


# ============================================================
# PROJECT CRANKSHAFT V4.0
# OBJECTIVE TREE SMOKE TESTS
# ============================================================
#
# Purpose:
# - Prove V4.0 can represent objective hierarchy.
# - Prove root / child / grandchild relationships work.
# - Prove parent/child consistency validation works.
# - Prove cycle detection works.
# - Prove triad assignment metadata can attach to objective nodes.
#
# Boundary:
# - These tests do not create parent triads.
# - These tests do not run multiple triads.
# - These tests do not decompose objectives automatically.
# - These tests do not change Completion or Judgment.


def assert_tree_valid(tree: ObjectiveTree, *, label: str) -> None:
    result = validate_objective_tree(tree)

    assert result.is_valid, (
        f"{label}: expected objective tree to be valid, "
        f"warnings={result.warning_flags}"
    )

    print(f"PASS: {label}")
    print(format_objective_tree(tree))
    print()
    print(format_objective_tree_validation_result(result))
    print()


def test_create_root_objective_tree() -> ObjectiveTree:
    tree = make_objective_tree(label="Build an RPG Prototype")

    root = tree.add_root_node(
        label="Build an RPG Prototype",
        objective_field_ref="field_root_rpg_prototype",
        description="Create a playable RPG prototype with a small but coherent scope.",
        status=OBJECTIVE_NODE_STATUS_ACTIVE,
        assigned_triad_ref="triad_001",
    )

    assert tree.root_objective_node_id == root.objective_node_id
    assert root.depth == 0
    assert root.parent_objective_node_id is None
    assert root.assigned_triad_ref == "triad_001"
    assert tree.get_root_node() is root

    assert_tree_valid(tree, label="create_root_objective_tree")

    return tree


def test_create_child_and_grandchild_objectives() -> ObjectiveTree:
    tree = make_objective_tree(label="Create a Small MMORPG Design Plan")

    root = tree.add_root_node(
        label="Create a Small MMORPG Design Plan",
        objective_field_ref="field_root_mmorpg_plan",
        description="Create a high-level but usable design plan for a small MMORPG prototype.",
        status=OBJECTIVE_NODE_STATUS_ACTIVE,
    )

    world_design = tree.add_child_node(
        parent_objective_node_id=root.objective_node_id,
        label="World Design",
        objective_field_ref="field_child_world_design",
        description="Define setting, core regions, exploration loop, and map structure.",
        status=OBJECTIVE_NODE_STATUS_PROPOSED,
    )

    combat_design = tree.add_child_node(
        parent_objective_node_id=root.objective_node_id,
        label="Combat Design",
        objective_field_ref="field_child_combat_design",
        description="Define combat loop, enemy behavior, player abilities, and difficulty curve.",
        status=OBJECTIVE_NODE_STATUS_PROPOSED,
    )

    starter_zone = tree.add_child_node(
        parent_objective_node_id=world_design.objective_node_id,
        label="Starter Zone",
        objective_field_ref="field_grandchild_starter_zone",
        description="Design the first playable starter zone for the prototype.",
        status=OBJECTIVE_NODE_STATUS_PROPOSED,
        assigned_triad_ref="triad_world_001",
    )

    assert world_design.depth == 1
    assert combat_design.depth == 1
    assert starter_zone.depth == 2

    assert world_design.parent_objective_node_id == root.objective_node_id
    assert starter_zone.parent_objective_node_id == world_design.objective_node_id

    assert world_design.objective_node_id in root.child_objective_node_ids
    assert combat_design.objective_node_id in root.child_objective_node_ids
    assert starter_zone.objective_node_id in world_design.child_objective_node_ids

    children = tree.get_children(root.objective_node_id)
    assert children == [world_design, combat_design]

    descendants = tree.get_descendants(root.objective_node_id)
    assert world_design in descendants
    assert combat_design in descendants
    assert starter_zone in descendants

    path = format_objective_node_path(
        tree,
        starter_zone.objective_node_id,
    )
    assert path == (
        "Create a Small MMORPG Design Plan > World Design > Starter Zone"
    )

    assert_tree_valid(tree, label="create_child_and_grandchild_objectives")

    return tree


def test_leaf_nodes_and_depth_queries() -> None:
    tree = test_create_child_and_grandchild_objectives()

    leaves = tree.get_leaf_nodes()
    leaf_labels = {node.label for node in leaves}

    assert leaf_labels == {"Combat Design", "Starter Zone"}

    depth_zero = tree.get_nodes_by_depth(0)
    depth_one = tree.get_nodes_by_depth(1)
    depth_two = tree.get_nodes_by_depth(2)

    assert len(depth_zero) == 1
    assert {node.label for node in depth_one} == {"World Design", "Combat Design"}
    assert {node.label for node in depth_two} == {"Starter Zone"}

    print("PASS: leaf_nodes_and_depth_queries")
    print(f"Leaf labels: {sorted(leaf_labels)}")
    print()


def test_assignment_and_status_updates() -> None:
    tree = make_objective_tree(label="Build Game Feature Set")

    root = tree.add_root_node(
        label="Build Game Feature Set",
        objective_field_ref="field_root_game_feature_set",
        status=OBJECTIVE_NODE_STATUS_ACTIVE,
    )

    inventory = tree.add_child_node(
        parent_objective_node_id=root.objective_node_id,
        label="Inventory System",
        objective_field_ref="field_child_inventory",
        status=OBJECTIVE_NODE_STATUS_PROPOSED,
    )

    tree.assign_triad_to_node(
        objective_node_id=inventory.objective_node_id,
        triad_ref="triad_inventory_001",
    )

    tree.update_node_status(
        objective_node_id=inventory.objective_node_id,
        status=OBJECTIVE_NODE_STATUS_COMPLETE,
    )

    assert inventory.assigned_triad_ref == "triad_inventory_001"
    assert inventory.status == OBJECTIVE_NODE_STATUS_COMPLETE

    assert_tree_valid(tree, label="assignment_and_status_updates")


def test_detects_orphaned_child_reference() -> None:
    tree = make_objective_tree(label="Broken Tree")

    root = tree.add_root_node(
        label="Broken Tree",
        objective_field_ref="field_root_broken",
        status=OBJECTIVE_NODE_STATUS_ACTIVE,
    )

    root.child_objective_node_ids.append("missing_child_node")

    result = validate_objective_tree(tree)

    assert not result.is_valid
    assert any(
        flag.startswith(f"child_exists:{root.objective_node_id}->missing_child_node")
        for flag in result.warning_flags
    )

    print("PASS: detects_orphaned_child_reference")
    print(format_objective_tree_validation_result(result))
    print()


def test_detects_parent_child_pointer_mismatch() -> None:
    tree = make_objective_tree(label="Pointer Mismatch Tree")

    root = tree.add_root_node(
        label="Pointer Mismatch Tree",
        objective_field_ref="field_root_pointer_mismatch",
        status=OBJECTIVE_NODE_STATUS_ACTIVE,
    )

    child = tree.add_child_node(
        parent_objective_node_id=root.objective_node_id,
        label="Child Node",
        objective_field_ref="field_child_pointer_mismatch",
    )

    child.parent_objective_node_id = "wrong_parent_id"

    result = validate_objective_tree(tree)

    assert not result.is_valid
    assert "parent_exists:" + child.objective_node_id in result.warning_flags

    print("PASS: detects_parent_child_pointer_mismatch")
    print(format_objective_tree_validation_result(result))
    print()


def test_detects_cycle() -> None:
    tree = make_objective_tree(label="Cycle Tree")

    root = tree.add_root_node(
        label="Cycle Tree",
        objective_field_ref="field_root_cycle",
        status=OBJECTIVE_NODE_STATUS_ACTIVE,
    )

    child = tree.add_child_node(
        parent_objective_node_id=root.objective_node_id,
        label="Child",
        objective_field_ref="field_child_cycle",
    )

    # Simulate corruption: child points back to root and root points to child,
    # then child also points back to root as a child, creating a traversal cycle.
    child.child_objective_node_ids.append(root.objective_node_id)

    result = validate_objective_tree(tree)

    assert not result.is_valid
    assert "tree_has_no_cycles" in result.warning_flags

    print("PASS: detects_cycle")
    print(format_objective_tree_validation_result(result))
    print()


def test_rejects_second_root() -> None:
    tree = make_objective_tree(label="Single Root Tree")

    tree.add_root_node(
        label="Root One",
        objective_field_ref="field_root_one",
    )

    try:
        tree.add_root_node(
            label="Root Two",
            objective_field_ref="field_root_two",
        )
    except ValueError as exc:
        assert "already has a root node" in str(exc)
        print("PASS: rejects_second_root")
        print(str(exc))
        print()
        return

    raise AssertionError("Expected add_root_node to reject a second root.")


def test_rejects_bad_status() -> None:
    tree = make_objective_tree(label="Bad Status Tree")

    try:
        tree.add_root_node(
            label="Root",
            objective_field_ref="field_root_bad_status",
            status="not_a_real_status",
        )
    except ValueError as exc:
        assert "Unsupported objective node status" in str(exc)
        print("PASS: rejects_bad_status")
        print(str(exc))
        print()
        return

    raise AssertionError("Expected unsupported status to raise ValueError.")


def main() -> None:
    print("=" * 72)
    print("PROJECT CRANKSHAFT V4.0 OBJECTIVE TREE SMOKE TESTS")
    print("=" * 72)

    test_create_root_objective_tree()
    test_create_child_and_grandchild_objectives()
    test_leaf_nodes_and_depth_queries()
    test_assignment_and_status_updates()
    test_detects_orphaned_child_reference()
    test_detects_parent_child_pointer_mismatch()
    test_detects_cycle()
    test_rejects_second_root()
    test_rejects_bad_status()

    print("=" * 72)
    print("ALL V4.0 OBJECTIVE TREE SMOKE TESTS PASSED")
    print("=" * 72)


if __name__ == "__main__":
    main()