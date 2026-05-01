from __future__ import annotations

from microcycle import build_demo_microcycle
from objective_tree import (
    build_objective_tree_from_cycle,
    format_objective_node_path,
    format_objective_tree,
    format_objective_tree_validation_result,
    validate_objective_tree,
)


def assert_runtime_tree_shape(tree, *, label: str) -> None:
    result = validate_objective_tree(tree)

    assert result.is_valid, (
        f"{label}: expected valid tree, warnings={result.warning_flags}"
    )

    root = tree.get_root_node()
    assert root is not None, f"{label}: missing root node"

    children = tree.get_children(root.objective_node_id)
    assert len(children) == 1, f"{label}: expected one local objective child"

    local_node = children[0]

    assert root.depth == 0
    assert local_node.depth == 1
    assert local_node.parent_objective_node_id == root.objective_node_id
    assert local_node.assigned_triad_ref == "triad_001"

    print(f"PASS: {label}")
    print(format_objective_tree(tree))
    print()
    print(format_objective_tree_validation_result(result))
    print()


def test_build_tree_from_default_cycle() -> None:
    cycle = build_demo_microcycle()

    tree = build_objective_tree_from_cycle(cycle)

    assert_runtime_tree_shape(tree, label="build_tree_from_default_cycle")

    root = tree.get_root_node()
    local_node = tree.get_children(root.objective_node_id)[0]

    assert root.objective_field_ref == cycle.job.root_objective_field.field_id
    assert local_node.objective_field_ref == cycle.job.local_objective_field.field_id

    path = format_objective_node_path(tree, local_node.objective_node_id)
    assert cycle.job.root_objective_field.label in path
    assert cycle.job.local_objective_field.label in path


def test_build_tree_from_operator_defined_cycle() -> None:
    cycle = build_demo_microcycle()

    cycle.start_new_job(
        objective_label="Design a Gold Prospecting Research Plan for Ohio",
        objective_description=(
            "Create a practical research plan for investigating historical and legal "
            "gold prospecting opportunities in Ohio."
        ),
        artifact_target="Ohio gold prospecting research plan",
        constraints=(
            "Include historical research, legal constraints, equipment notes, "
            "risk warnings, and a realistic next-step checklist."
        ),
    )

    tree = build_objective_tree_from_cycle(cycle)

    assert_runtime_tree_shape(tree, label="build_tree_from_operator_defined_cycle")

    root = tree.get_root_node()
    local_node = tree.get_children(root.objective_node_id)[0]

    assert root.label == "Design a Gold Prospecting Research Plan for Ohio"
    assert local_node.label == "Ohio gold prospecting research plan"
    assert local_node.assigned_triad_ref == cycle.triad.triad_id


def main() -> None:
    print("=" * 72)
    print("PROJECT CRANKSHAFT V4.0 OBJECTIVE TREE BRIDGE SMOKE TESTS")
    print("=" * 72)

    test_build_tree_from_default_cycle()
    test_build_tree_from_operator_defined_cycle()

    print("=" * 72)
    print("ALL V4.0 OBJECTIVE TREE BRIDGE SMOKE TESTS PASSED")
    print("=" * 72)


if __name__ == "__main__":
    main()