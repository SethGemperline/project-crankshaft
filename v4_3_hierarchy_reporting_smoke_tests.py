from __future__ import annotations

from objective_tree import (
    OBJECTIVE_NODE_STATUS_ACTIVE,
    OBJECTIVE_NODE_STATUS_BLOCKED,
    OBJECTIVE_NODE_STATUS_COMPLETE,
    OBJECTIVE_NODE_STATUS_PAUSED,
    OBJECTIVE_NODE_STATUS_PROPOSED,
    make_objective_tree,
    validate_objective_tree,
)
from triad_registry import (
    TRIAD_REGISTRY_STATUS_ACTIVE,
    TRIAD_REGISTRY_STATUS_BLOCKED,
    TRIAD_REGISTRY_STATUS_COMPLETE,
    TRIAD_REGISTRY_STATUS_PROPOSED,
    make_triad_registry,
    validate_triad_registry,
)
from hierarchy_reporting import (
    HIERARCHY_STATUS_ACTIVE,
    HIERARCHY_STATUS_BLOCKED,
    HIERARCHY_STATUS_COMPLETE,
    HIERARCHY_STATUS_NEEDS_DETAIL,
    HIERARCHY_STATUS_NOT_STARTED,
    HIERARCHY_STATUS_REVIEW_NEEDED,
    build_child_objective_status_report,
    build_objective_node_progress_summary,
    build_parent_objective_rollup,
    format_child_objective_status_report,
    format_objective_node_progress_summary,
    format_parent_objective_rollup,
)


# ============================================================
# PROJECT CRANKSHAFT V4.3
# HIERARCHY REPORTING SMOKE TESTS
# ============================================================
#
# Purpose:
# - Prove one objective node can be summarized.
# - Prove child objective statuses can report upward to a parent.
# - Prove parent objective rollups are compact and inspectable.
# - Prove complete / active / blocked / needs_detail / review_needed /
#   not_started categories are reachable.
#
# Boundary:
# - No parent triad control logic.
# - No autonomous parent intervention.
# - No hidden context injection.
# - No tree mutation through reporting.
# - No registry mutation through reporting.


def build_sample_tree_and_registry():
    tree = make_objective_tree(label="Build RPG Prototype")

    root = tree.add_root_node(
        label="Build RPG Prototype",
        objective_field_ref="field_root_rpg",
        description="Create a compact RPG prototype plan.",
        status=OBJECTIVE_NODE_STATUS_ACTIVE,
    )

    world = tree.add_child_node(
        parent_objective_node_id=root.objective_node_id,
        label="World Design",
        objective_field_ref="field_world",
        description="Define the starter region and exploration loop.",
        status=OBJECTIVE_NODE_STATUS_COMPLETE,
        assigned_triad_ref="triad_world",
    )

    combat = tree.add_child_node(
        parent_objective_node_id=root.objective_node_id,
        label="Combat Design",
        objective_field_ref="field_combat",
        description="Define the core combat loop and tutorial fight.",
        status=OBJECTIVE_NODE_STATUS_ACTIVE,
        assigned_triad_ref="triad_combat",
    )

    ui = tree.add_child_node(
        parent_objective_node_id=root.objective_node_id,
        label="UI Design",
        objective_field_ref="field_ui",
        description="Define the initial HUD and menu behavior.",
        status=OBJECTIVE_NODE_STATUS_BLOCKED,
        assigned_triad_ref="triad_ui",
    )

    economy = tree.add_child_node(
        parent_objective_node_id=root.objective_node_id,
        label="Economy Design",
        objective_field_ref="field_economy",
        description="",
        status=OBJECTIVE_NODE_STATUS_PROPOSED,
    )

    review = tree.add_child_node(
        parent_objective_node_id=root.objective_node_id,
        label="Prototype Review",
        objective_field_ref="field_review",
        description="Review the current RPG prototype plan before expanding scope.",
        status=OBJECTIVE_NODE_STATUS_PAUSED,
    )

    tutorial_fight = tree.add_child_node(
        parent_objective_node_id=combat.objective_node_id,
        label="Tutorial Fight",
        objective_field_ref="field_tutorial_fight",
        description="Create the first small combat encounter.",
        status=OBJECTIVE_NODE_STATUS_PROPOSED,
    )

    registry = make_triad_registry(label="RPG Prototype Registry")

    registry.register_triad(
        triad_ref="triad_world",
        label="World Design Triad",
        assigned_objective_node_id=world.objective_node_id,
        status=TRIAD_REGISTRY_STATUS_COMPLETE,
        purpose="Complete starter world design.",
    )

    registry.register_triad(
        triad_ref="triad_combat",
        label="Combat Design Triad",
        assigned_objective_node_id=combat.objective_node_id,
        status=TRIAD_REGISTRY_STATUS_ACTIVE,
        purpose="Work on combat design.",
    )

    registry.register_triad(
        triad_ref="triad_ui",
        label="UI Design Triad",
        assigned_objective_node_id=ui.objective_node_id,
        status=TRIAD_REGISTRY_STATUS_BLOCKED,
        purpose="Work on UI design after dependency clears.",
    )

    assert validate_objective_tree(tree).is_valid
    assert validate_triad_registry(registry, objective_tree=tree).is_valid

    return tree, registry, root, world, combat, ui, economy, review, tutorial_fight


def test_summarize_one_objective_node() -> None:
    tree, registry, root, world, combat, ui, economy, review, tutorial_fight = (
        build_sample_tree_and_registry()
    )

    summary = build_objective_node_progress_summary(
        tree,
        combat.objective_node_id,
        triad_registry=registry,
    )

    assert summary.objective_node_id == combat.objective_node_id
    assert summary.label == "Combat Design"
    assert summary.status_category == HIERARCHY_STATUS_ACTIVE
    assert "triad_combat" in summary.assigned_triad_refs
    assert summary.child_count == 1
    assert summary.not_started_child_count == 1

    print("PASS: summarize_one_objective_node")
    print(format_objective_node_progress_summary(summary))
    print()


def test_child_objective_status_report() -> None:
    tree, registry, root, world, combat, ui, economy, review, tutorial_fight = (
        build_sample_tree_and_registry()
    )

    report = build_child_objective_status_report(
        tree,
        ui.objective_node_id,
        triad_registry=registry,
    )

    assert report.parent_objective_node_id == root.objective_node_id
    assert report.child_objective_node_id == ui.objective_node_id
    assert report.child_status_category == HIERARCHY_STATUS_BLOCKED
    assert "triad_ui" in report.assigned_triad_refs
    assert "blocked" in report.summary_for_parent.lower()
    assert "objective_blocked" in report.warning_flags

    print("PASS: child_objective_status_report")
    print(format_child_objective_status_report(report))
    print()


def test_parent_objective_rollup() -> None:
    tree, registry, root, world, combat, ui, economy, review, tutorial_fight = (
        build_sample_tree_and_registry()
    )

    rollup = build_parent_objective_rollup(
        tree,
        root.objective_node_id,
        triad_registry=registry,
    )

    assert rollup.parent_objective_node_id == root.objective_node_id
    assert rollup.total_child_count == 5

    assert rollup.status_counts[HIERARCHY_STATUS_COMPLETE] == 1
    assert rollup.status_counts[HIERARCHY_STATUS_ACTIVE] == 1
    assert rollup.status_counts[HIERARCHY_STATUS_BLOCKED] == 1
    assert rollup.status_counts[HIERARCHY_STATUS_NEEDS_DETAIL] == 1
    assert rollup.status_counts[HIERARCHY_STATUS_REVIEW_NEEDED] == 1

    assert "parent_has_blocked_children" in rollup.warning_flags
    assert "blocked" in rollup.parent_should_know.lower()

    print("PASS: parent_objective_rollup")
    print(format_parent_objective_rollup(rollup))
    print()


def test_status_categories_are_reachable() -> None:
    tree, registry, root, world, combat, ui, economy, review, tutorial_fight = (
        build_sample_tree_and_registry()
    )

    world_summary = build_objective_node_progress_summary(
        tree,
        world.objective_node_id,
        triad_registry=registry,
    )
    combat_summary = build_objective_node_progress_summary(
        tree,
        combat.objective_node_id,
        triad_registry=registry,
    )
    ui_summary = build_objective_node_progress_summary(
        tree,
        ui.objective_node_id,
        triad_registry=registry,
    )
    economy_summary = build_objective_node_progress_summary(
        tree,
        economy.objective_node_id,
        triad_registry=registry,
    )
    review_summary = build_objective_node_progress_summary(
        tree,
        review.objective_node_id,
        triad_registry=registry,
    )
    tutorial_summary = build_objective_node_progress_summary(
        tree,
        tutorial_fight.objective_node_id,
        triad_registry=registry,
    )

    assert world_summary.status_category == HIERARCHY_STATUS_COMPLETE
    assert combat_summary.status_category == HIERARCHY_STATUS_ACTIVE
    assert ui_summary.status_category == HIERARCHY_STATUS_BLOCKED
    assert economy_summary.status_category == HIERARCHY_STATUS_NEEDS_DETAIL
    assert review_summary.status_category == HIERARCHY_STATUS_REVIEW_NEEDED
    assert tutorial_summary.status_category == HIERARCHY_STATUS_NOT_STARTED

    print("PASS: status_categories_are_reachable")
    print("  complete:", world_summary.label)
    print("  active:", combat_summary.label)
    print("  blocked:", ui_summary.label)
    print("  needs_detail:", economy_summary.label)
    print("  review_needed:", review_summary.label)
    print("  not_started:", tutorial_summary.label)
    print()


def test_root_node_cannot_be_child_report() -> None:
    tree, registry, root, world, combat, ui, economy, review, tutorial_fight = (
        build_sample_tree_and_registry()
    )

    try:
        build_child_objective_status_report(
            tree,
            root.objective_node_id,
            triad_registry=registry,
        )
    except ValueError as exc:
        assert "root node" in str(exc)
        print("PASS: root_node_cannot_be_child_report")
        print(exc)
        print()
        return

    raise AssertionError("Expected root node child-report creation to fail.")


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V4.3 HIERARCHY REPORTING SMOKE TESTS")
    print("=" * 80)

    test_summarize_one_objective_node()
    test_child_objective_status_report()
    test_parent_objective_rollup()
    test_status_categories_are_reachable()
    test_root_node_cannot_be_child_report()

    print("=" * 80)
    print("ALL V4.3 HIERARCHY REPORTING SMOKE TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()