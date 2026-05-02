from __future__ import annotations

from microcycle import build_demo_microcycle
from objective_tree import (
    build_objective_tree_from_cycle,
    format_objective_tree,
    validate_objective_tree,
)
from triad_registry import (
    TRIAD_REGISTRY_STATUS_ACTIVE,
    TRIAD_REGISTRY_STATUS_COMPLETE,
    build_triad_registry_from_cycle,
    format_triad_registry,
    format_triad_registry_validation_result,
    validate_triad_registry,
)


# ============================================================
# PROJECT CRANKSHAFT V4.2
# TRIAD REGISTRY RUNTIME BRIDGE SMOKE TESTS
# ============================================================
#
# Purpose:
# - Prove the current single-triad runtime can become a TriadRegistry.
# - Prove triad_001 is assigned to the current local objective tree node.
# - Prove registry validation can check objective-node assignment.
#
# Boundary:
# - No live multi-triad runtime.
# - No autonomous triad spawning.
# - No routing.
# - No parent-triad orchestration.
# - No Judgment or Completion changes.


def assert_bridge_shape(cycle, tree, registry, *, label: str) -> None:
    tree_validation = validate_objective_tree(tree)
    registry_validation = validate_triad_registry(
        registry,
        objective_tree=tree,
    )

    assert tree_validation.is_valid, (
        f"{label}: expected objective tree valid, "
        f"warnings={tree_validation.warning_flags}"
    )

    assert registry_validation.is_valid, (
        f"{label}: expected triad registry valid, "
        f"warnings={registry_validation.warning_flags}"
    )

    assert registry.has_triad(cycle.triad.triad_id)

    registration = registry.get_triad(cycle.triad.triad_id)

    root = tree.get_root_node()
    assert root is not None

    children = tree.get_children(root.objective_node_id)
    assert len(children) == 1

    local_node = children[0]

    assert registration.assigned_objective_node_id == local_node.objective_node_id
    assert registration.triad_ref == cycle.triad.triad_id
    assert registration.label == cycle.triad.label

    assert registration.status in {
        TRIAD_REGISTRY_STATUS_ACTIVE,
        TRIAD_REGISTRY_STATUS_COMPLETE,
    }

    print(f"PASS: {label}")
    print(format_objective_tree(tree))
    print()
    print(format_triad_registry(registry))
    print()
    print(format_triad_registry_validation_result(registry_validation))
    print()


def test_build_registry_from_default_cycle() -> None:
    cycle = build_demo_microcycle()

    tree = build_objective_tree_from_cycle(cycle)
    registry = build_triad_registry_from_cycle(
        cycle,
        objective_tree=tree,
    )

    assert_bridge_shape(
        cycle,
        tree,
        registry,
        label="build_registry_from_default_cycle",
    )


def test_build_registry_from_operator_defined_cycle() -> None:
    cycle = build_demo_microcycle()

    cycle.start_new_job(
        objective_label="Design a Gold Prospecting Research Plan for Ohio",
        objective_description=(
            "Create a practical research plan for investigating historical, legal, "
            "and practical gold prospecting opportunities in Ohio."
        ),
        artifact_target="Ohio gold prospecting research plan",
        constraints=(
            "Include historical research, legal constraints, equipment notes, "
            "safety cautions, and a realistic next-step checklist."
        ),
    )

    tree = build_objective_tree_from_cycle(cycle)
    registry = build_triad_registry_from_cycle(
        cycle,
        objective_tree=tree,
    )

    assert_bridge_shape(
        cycle,
        tree,
        registry,
        label="build_registry_from_operator_defined_cycle",
    )

    registration = registry.get_triad(cycle.triad.triad_id)

    assert registration.metadata["local_objective_field_ref"] == (
        cycle.job.local_objective_field.field_id
    )


def test_rejects_missing_matching_objective_node() -> None:
    cycle = build_demo_microcycle()

    tree = build_objective_tree_from_cycle(cycle)

    root = tree.get_root_node()
    assert root is not None

    local_node = tree.get_children(root.objective_node_id)[0]
    local_node.objective_field_ref = "wrong_field_ref"

    try:
        build_triad_registry_from_cycle(
            cycle,
            objective_tree=tree,
        )
    except ValueError as exc:
        assert "no objective tree node matches" in str(exc)
        print("PASS: rejects_missing_matching_objective_node")
        print(str(exc))
        print()
        return

    raise AssertionError(
        "Expected build_triad_registry_from_cycle to reject missing objective node."
    )


def main() -> None:
    print("=" * 72)
    print("PROJECT CRANKSHAFT V4.2 TRIAD REGISTRY BRIDGE SMOKE TESTS")
    print("=" * 72)

    test_build_registry_from_default_cycle()
    test_build_registry_from_operator_defined_cycle()
    test_rejects_missing_matching_objective_node()

    print("=" * 72)
    print("ALL V4.2 TRIAD REGISTRY BRIDGE SMOKE TESTS PASSED")
    print("=" * 72)


if __name__ == "__main__":
    main()
    