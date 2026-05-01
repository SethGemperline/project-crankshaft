from __future__ import annotations

from objective_tree import (
    OBJECTIVE_NODE_STATUS_ACTIVE,
    make_objective_tree,
)
from triad_registry import (
    TRIAD_REGISTRY_STATUS_ACTIVE,
    TRIAD_REGISTRY_STATUS_BLOCKED,
    TRIAD_REGISTRY_STATUS_COMPLETE,
    TRIAD_REGISTRY_STATUS_PROPOSED,
    format_triad_registration_detail,
    format_triad_registry,
    format_triad_registry_validation_result,
    make_triad_registry,
    validate_triad_registry,
)


# ============================================================
# PROJECT CRANKSHAFT V4.2
# TRIAD REGISTRY SMOKE TESTS
# ============================================================
#
# Purpose:
# - Prove multiple triads can be registered.
# - Prove triads can be assigned to objective tree nodes.
# - Prove parent/child triad metadata works.
# - Prove registry validation catches broken references.
#
# Boundary:
# - No live multi-triad runtime.
# - No autonomous triad spawning.
# - No routing.
# - No parent-triad orchestration.
# - No Judgment or Completion changes.


def build_sample_objective_tree():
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

    ui = tree.add_child_node(
        parent_objective_node_id=root.objective_node_id,
        label="UI Design",
        objective_field_ref="field_ui",
    )

    return tree, root, world, combat, ui


def assert_registry_valid(registry, *, label: str, objective_tree=None) -> None:
    result = validate_triad_registry(
        registry,
        objective_tree=objective_tree,
    )

    assert result.is_valid, (
        f"{label}: expected registry to be valid, warnings={result.warning_flags}"
    )

    print(f"PASS: {label}")
    print(format_triad_registry(registry))
    print()
    print(format_triad_registry_validation_result(result))
    print()


def test_register_single_triad() -> None:
    tree, root, world, combat, ui = build_sample_objective_tree()
    registry = make_triad_registry(label="RPG Prototype Triad Registry")

    triad = registry.register_triad(
        triad_ref="triad_001",
        label="Worker Triad 1",
        assigned_objective_node_id=root.objective_node_id,
        status=TRIAD_REGISTRY_STATUS_ACTIVE,
        purpose="Primary working triad for the root objective.",
    )

    assert triad.triad_ref == "triad_001"
    assert triad.assigned_objective_node_id == root.objective_node_id
    assert triad.status == TRIAD_REGISTRY_STATUS_ACTIVE
    assert registry.get_triad("triad_001") is triad
    assert registry.get_active_triads() == [triad]

    assert_registry_valid(
        registry,
        label="register_single_triad",
        objective_tree=tree,
    )


def test_register_multiple_triads_assigned_to_objectives() -> None:
    tree, root, world, combat, ui = build_sample_objective_tree()
    registry = make_triad_registry(label="RPG Prototype Triad Registry")

    root_triad = registry.register_triad(
        triad_ref="triad_root",
        label="Root Coordination Triad",
        assigned_objective_node_id=root.objective_node_id,
        status=TRIAD_REGISTRY_STATUS_ACTIVE,
        purpose="Coordinate the root objective.",
    )

    world_triad = registry.register_triad(
        triad_ref="triad_world",
        label="World Design Triad",
        assigned_objective_node_id=world.objective_node_id,
        status=TRIAD_REGISTRY_STATUS_PROPOSED,
        purpose="Work on world design.",
        parent_triad_ref=root_triad.triad_ref,
    )

    combat_triad = registry.register_triad(
        triad_ref="triad_combat",
        label="Combat Design Triad",
        assigned_objective_node_id=combat.objective_node_id,
        status=TRIAD_REGISTRY_STATUS_PROPOSED,
        purpose="Work on combat design.",
        parent_triad_ref=root_triad.triad_ref,
    )

    ui_triad = registry.register_triad(
        triad_ref="triad_ui",
        label="UI Design Triad",
        assigned_objective_node_id=ui.objective_node_id,
        status=TRIAD_REGISTRY_STATUS_PROPOSED,
        purpose="Work on UI design.",
        parent_triad_ref=root_triad.triad_ref,
    )

    assert registry.get_parent_triad(world_triad.triad_ref) is root_triad
    assert registry.get_parent_triad(combat_triad.triad_ref) is root_triad
    assert registry.get_parent_triad(ui_triad.triad_ref) is root_triad

    children = registry.get_child_triads(root_triad.triad_ref)
    child_refs = {child.triad_ref for child in children}
    assert child_refs == {"triad_world", "triad_combat", "triad_ui"}

    world_matches = registry.get_triads_for_objective_node(world.objective_node_id)
    assert world_matches == [world_triad]

    assert_registry_valid(
        registry,
        label="register_multiple_triads_assigned_to_objectives",
        objective_tree=tree,
    )


def test_assignments_and_status_updates() -> None:
    tree, root, world, combat, ui = build_sample_objective_tree()
    registry = make_triad_registry(label="Assignment Registry")

    triad = registry.register_triad(
        triad_ref="triad_assignment",
        label="Assignment Triad",
        status=TRIAD_REGISTRY_STATUS_PROPOSED,
    )

    registry.assign_triad_to_objective_node(
        triad_ref=triad.triad_ref,
        objective_node_id=ui.objective_node_id,
    )

    registry.update_triad_status(
        triad_ref=triad.triad_ref,
        status=TRIAD_REGISTRY_STATUS_COMPLETE,
    )

    assert triad.assigned_objective_node_id == ui.objective_node_id
    assert triad.status == TRIAD_REGISTRY_STATUS_COMPLETE

    detail = format_triad_registration_detail(
        registry,
        triad.triad_ref,
    )

    assert "TRIAD REGISTRATION DETAIL" in detail
    assert "Assignment Triad" in detail
    assert "complete" in detail
    assert ui.objective_node_id in detail

    assert_registry_valid(
        registry,
        label="assignments_and_status_updates",
        objective_tree=tree,
    )


def test_reassign_parent_triad() -> None:
    tree, root, world, combat, ui = build_sample_objective_tree()
    registry = make_triad_registry(label="Parent Reassignment Registry")

    parent_a = registry.register_triad(
        triad_ref="triad_parent_a",
        label="Parent A",
        status=TRIAD_REGISTRY_STATUS_ACTIVE,
    )

    parent_b = registry.register_triad(
        triad_ref="triad_parent_b",
        label="Parent B",
        status=TRIAD_REGISTRY_STATUS_ACTIVE,
    )

    child = registry.register_triad(
        triad_ref="triad_child",
        label="Child Triad",
        status=TRIAD_REGISTRY_STATUS_PROPOSED,
        parent_triad_ref=parent_a.triad_ref,
    )

    assert child.parent_triad_ref == parent_a.triad_ref
    assert child.triad_ref in parent_a.child_triad_refs

    registry.reassign_parent_triad(
        triad_ref=child.triad_ref,
        new_parent_triad_ref=parent_b.triad_ref,
    )

    assert child.parent_triad_ref == parent_b.triad_ref
    assert child.triad_ref not in parent_a.child_triad_refs
    assert child.triad_ref in parent_b.child_triad_refs

    assert_registry_valid(
        registry,
        label="reassign_parent_triad",
        objective_tree=tree,
    )


def test_rejects_duplicate_triad() -> None:
    registry = make_triad_registry(label="Duplicate Registry")

    registry.register_triad(
        triad_ref="triad_dup",
        label="Duplicate Triad",
    )

    try:
        registry.register_triad(
            triad_ref="triad_dup",
            label="Duplicate Triad Again",
        )
    except ValueError as exc:
        assert "already registered" in str(exc)
        print("PASS: rejects_duplicate_triad")
        print(str(exc))
        print()
        return

    raise AssertionError("Expected duplicate triad registration to raise ValueError.")


def test_rejects_missing_parent_triad_on_registration() -> None:
    registry = make_triad_registry(label="Missing Parent Registry")

    try:
        registry.register_triad(
            triad_ref="triad_child",
            label="Child Triad",
            parent_triad_ref="missing_parent",
        )
    except KeyError as exc:
        assert "missing parent triad" in str(exc)
        print("PASS: rejects_missing_parent_triad_on_registration")
        print(str(exc))
        print()
        return

    raise AssertionError("Expected missing parent triad registration to raise KeyError.")


def test_rejects_bad_status() -> None:
    registry = make_triad_registry(label="Bad Status Registry")

    try:
        registry.register_triad(
            triad_ref="triad_bad_status",
            label="Bad Status Triad",
            status="not_a_real_status",
        )
    except ValueError as exc:
        assert "Unsupported triad registry status" in str(exc)
        print("PASS: rejects_bad_status")
        print(str(exc))
        print()
        return

    raise AssertionError("Expected unsupported triad status to raise ValueError.")


def test_detects_missing_assigned_objective_node() -> None:
    tree, root, world, combat, ui = build_sample_objective_tree()
    registry = make_triad_registry(label="Missing Objective Assignment Registry")

    registry.register_triad(
        triad_ref="triad_missing_objective",
        label="Missing Objective Triad",
        assigned_objective_node_id="missing_objective_node",
        status=TRIAD_REGISTRY_STATUS_ACTIVE,
    )

    result = validate_triad_registry(
        registry,
        objective_tree=tree,
    )

    assert not result.is_valid
    assert "assigned_objective_node_exists:triad_missing_objective" in result.warning_flags

    print("PASS: detects_missing_assigned_objective_node")
    print(format_triad_registry_validation_result(result))
    print()


def test_detects_triad_cycle() -> None:
    registry = make_triad_registry(label="Cycle Registry")

    parent = registry.register_triad(
        triad_ref="triad_parent",
        label="Parent Triad",
    )

    child = registry.register_triad(
        triad_ref="triad_child",
        label="Child Triad",
        parent_triad_ref=parent.triad_ref,
    )

    # Simulate corruption: child lists parent as its child.
    child.child_triad_refs.append(parent.triad_ref)

    result = validate_triad_registry(registry)

    assert not result.is_valid
    assert "triad_registry_has_no_cycles" in result.warning_flags

    print("PASS: detects_triad_cycle")
    print(format_triad_registry_validation_result(result))
    print()


def test_rejects_reparent_cycle() -> None:
    registry = make_triad_registry(label="Reparent Cycle Registry")

    parent = registry.register_triad(
        triad_ref="triad_parent",
        label="Parent Triad",
    )

    child = registry.register_triad(
        triad_ref="triad_child",
        label="Child Triad",
        parent_triad_ref=parent.triad_ref,
    )

    try:
        registry.reassign_parent_triad(
            triad_ref=parent.triad_ref,
            new_parent_triad_ref=child.triad_ref,
        )
    except ValueError as exc:
        assert "would create a cycle" in str(exc)
        print("PASS: rejects_reparent_cycle")
        print(str(exc))
        print()
        return

    raise AssertionError("Expected reparent cycle to raise ValueError.")


def main() -> None:
    print("=" * 72)
    print("PROJECT CRANKSHAFT V4.2 TRIAD REGISTRY SMOKE TESTS")
    print("=" * 72)

    test_register_single_triad()
    test_register_multiple_triads_assigned_to_objectives()
    test_assignments_and_status_updates()
    test_reassign_parent_triad()
    test_rejects_duplicate_triad()
    test_rejects_missing_parent_triad_on_registration()
    test_rejects_bad_status()
    test_detects_missing_assigned_objective_node()
    test_detects_triad_cycle()
    test_rejects_reparent_cycle()

    print("=" * 72)
    print("ALL V4.2 TRIAD REGISTRY SMOKE TESTS PASSED")
    print("=" * 72)


if __name__ == "__main__":
    main()