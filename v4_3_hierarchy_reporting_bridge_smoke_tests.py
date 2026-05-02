from __future__ import annotations

from microcycle import build_demo_microcycle
from objective_tree import (
    build_objective_tree_from_cycle,
    validate_objective_tree,
    format_objective_tree,
)
from triad_registry import (
    build_triad_registry_from_cycle,
    validate_triad_registry,
    format_triad_registry,
)
from hierarchy_reporting import (
    HIERARCHY_STATUS_ACTIVE,
    build_objective_node_progress_summary,
    build_parent_objective_rollup,
    format_objective_node_progress_summary,
    format_parent_objective_rollup,
)


# ============================================================
# PROJECT CRANKSHAFT V4.3
# HIERARCHY REPORTING RUNTIME BRIDGE SMOKE TESTS
# ============================================================
#
# Purpose:
# - Prove the current single-triad runtime can produce hierarchy reports.
# - Prove ObjectiveTree + TriadRegistry + hierarchy reporting connect cleanly.
# - Prove the current local objective can be summarized.
# - Prove the root objective can receive a parent rollup.
#
# Boundary:
# - No parent triad control logic.
# - No autonomous parent intervention.
# - No hidden context injection.
# - No live multi-triad runtime.
# - No routing.
# - No spawning.
# - No Judgment or Completion changes.


def assert_runtime_reporting_bridge_shape(cycle, *, label: str) -> None:
    tree = build_objective_tree_from_cycle(cycle)
    registry = build_triad_registry_from_cycle(
        cycle,
        objective_tree=tree,
    )

    tree_validation = validate_objective_tree(tree)
    registry_validation = validate_triad_registry(
        registry,
        objective_tree=tree,
    )

    assert tree_validation.is_valid, (
        f"{label}: expected objective tree to be valid, "
        f"warnings={tree_validation.warning_flags}"
    )

    assert registry_validation.is_valid, (
        f"{label}: expected triad registry to be valid, "
        f"warnings={registry_validation.warning_flags}"
    )

    root = tree.get_root_node()
    assert root is not None, f"{label}: missing root objective node"

    children = tree.get_children(root.objective_node_id)
    assert len(children) == 1, (
        f"{label}: expected one local objective child under root"
    )

    local_node = children[0]

    root_summary = build_objective_node_progress_summary(
        tree,
        root.objective_node_id,
        triad_registry=registry,
    )

    local_summary = build_objective_node_progress_summary(
        tree,
        local_node.objective_node_id,
        triad_registry=registry,
    )

    root_rollup = build_parent_objective_rollup(
        tree,
        root.objective_node_id,
        triad_registry=registry,
    )

    assert root_summary.objective_node_id == root.objective_node_id
    assert local_summary.objective_node_id == local_node.objective_node_id

    assert local_summary.status_category == HIERARCHY_STATUS_ACTIVE
    assert cycle.triad.triad_id in local_summary.assigned_triad_refs

    assert root_rollup.parent_objective_node_id == root.objective_node_id
    assert root_rollup.total_child_count == 1
    assert len(root_rollup.child_reports) == 1
    assert root_rollup.child_reports[0].child_objective_node_id == local_node.objective_node_id

    print(f"PASS: {label}")
    print(format_objective_tree(tree))
    print()
    print(format_triad_registry(registry))
    print()
    print(format_objective_node_progress_summary(local_summary))
    print()
    print(format_parent_objective_rollup(root_rollup))
    print()


def test_default_cycle_hierarchy_reporting_bridge() -> None:
    cycle = build_demo_microcycle()

    assert_runtime_reporting_bridge_shape(
        cycle,
        label="default_cycle_hierarchy_reporting_bridge",
    )


def test_operator_defined_cycle_hierarchy_reporting_bridge() -> None:
    cycle = build_demo_microcycle()

    cycle.start_new_job(
        objective_label="Design a Prototype Dungeon Room",
        objective_description=(
            "Create a concise design brief for one playable dungeon room "
            "with layout, encounter logic, reward logic, and player-facing purpose."
        ),
        artifact_target="Dungeon room design brief",
        constraints=(
            "Keep it prototype-sized. Include enemy placement, exploration beat, "
            "reward beat, and one risk."
        ),
    )

    assert_runtime_reporting_bridge_shape(
        cycle,
        label="operator_defined_cycle_hierarchy_reporting_bridge",
    )


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V4.3 HIERARCHY REPORTING RUNTIME BRIDGE SMOKE TESTS")
    print("=" * 80)

    test_default_cycle_hierarchy_reporting_bridge()
    test_operator_defined_cycle_hierarchy_reporting_bridge()

    print("=" * 80)
    print("ALL V4.3 HIERARCHY REPORTING RUNTIME BRIDGE SMOKE TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()