from __future__ import annotations

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QApplication, QTreeWidget

from crankshaft_ui import build_crankshaft_main_window
from crankshaft_ui_map_panel import (
    AGENT_STATUS_NO_AGENT,
    CRANKSHAFT_UI_MAP_PANEL_VERSION,
    CrankshaftObjectiveAgentMapPanel,
    build_map_node_records,
    validate_crankshaft_map_panel_report,
)
from objective_agent_registry import make_objective_agent_registry
from objective_tree_demo_templates import build_default_novel_objective_tree_static


_TEST_APP = None


def _app():
    global _TEST_APP

    app = QApplication.instance()

    if app is None:
        _TEST_APP = QApplication([])
        app = _TEST_APP
    else:
        _TEST_APP = app

    return app


def _count_tree_items(tree_widget: QTreeWidget) -> int:
    def count_item(item):
        total = 1

        for index in range(item.childCount()):
            total += count_item(item.child(index))

        return total

    total = 0

    for index in range(tree_widget.topLevelItemCount()):
        total += count_item(tree_widget.topLevelItem(index))

    return total


def test_v5_41_3_map_panel_builds_from_real_objective_tree():
    _app()

    tree = build_default_novel_objective_tree_static()
    registry = make_objective_agent_registry()

    panel = CrankshaftObjectiveAgentMapPanel(
        tree=tree,
        registry=registry,
    )
    report = panel.inspect_panel()
    blockers = validate_crankshaft_map_panel_report(report)

    assert report.version == CRANKSHAFT_UI_MAP_PANEL_VERSION
    assert report.built is True
    assert blockers == []

    assert report.tree_id == tree.tree_id
    assert report.root_node_id == tree.root_objective_node_id
    assert report.node_count == len(tree.nodes_by_id)
    assert report.rendered_node_count == len(tree.nodes_by_id)


def test_v5_41_3_map_panel_renders_hierarchy_items():
    _app()

    tree = build_default_novel_objective_tree_static()
    panel = CrankshaftObjectiveAgentMapPanel(tree=tree)

    tree_widget = panel.findChild(QTreeWidget, "crankshaft_objective_agent_tree")

    assert tree_widget is not None
    assert tree_widget.topLevelItemCount() == 1
    assert _count_tree_items(tree_widget) == len(tree.nodes_by_id)

    root_item = tree_widget.topLevelItem(0)
    assert root_item.text(0) == "Story Outline"
    assert root_item.childCount() > 0


def test_v5_41_3_map_panel_builds_node_records():
    tree = build_default_novel_objective_tree_static()
    registry = make_objective_agent_registry()

    records = build_map_node_records(
        tree=tree,
        registry=registry,
    )

    assert len(records) == len(tree.nodes_by_id)

    labels = {record.label for record in records}

    assert "Story Outline" in labels
    assert "Character System" in labels
    assert "Plot and Chapter Structure" in labels

    for record in records:
        assert record.node_id
        assert record.label
        assert record.agent_status == AGENT_STATUS_NO_AGENT
        assert record.current_backbone_stage == "not started"


def test_v5_41_3_map_panel_emits_selected_node_signal():
    _app()

    tree = build_default_novel_objective_tree_static()
    panel = CrankshaftObjectiveAgentMapPanel(tree=tree)

    emitted_node_ids = []

    panel.node_selected.connect(lambda node_id: emitted_node_ids.append(node_id))

    tree_widget = panel.findChild(QTreeWidget, "crankshaft_objective_agent_tree")
    root_item = tree_widget.topLevelItem(0)

    tree_widget.setCurrentItem(root_item)

    assert emitted_node_ids
    assert emitted_node_ids[-1] == tree.root_objective_node_id
    assert panel.selected_node_id == tree.root_objective_node_id


def test_v5_41_3_main_window_uses_real_map_panel():
    _app()

    window = build_crankshaft_main_window()
    panel = window.findChild(
        CrankshaftObjectiveAgentMapPanel,
        "crankshaft_map_panel",
    )

    assert panel is not None

    report = panel.inspect_panel()

    assert report.uses_real_objective_tree_data is True
    assert report.hierarchy_rendered is True
    assert report.status_badges_rendered is True
    assert report.node_selection_signal_available is True


def test_v5_41_3_map_panel_preserves_boundaries():
    _app()

    panel = CrankshaftObjectiveAgentMapPanel()
    report = panel.inspect_panel()

    assert report.runtime_bridge_connected is False
    assert report.diagnostic_panel_connected is False
    assert report.run_controls_connected is False

    assert report.calls_live_provider is False
    assert report.mutates_runtime_topology is False
    assert report.mutates_objective_tree_structure is False
    assert report.creates_runtime_tasks is False
    assert report.routes_or_controls_judgment is False
    assert report.organic_growth_enabled is False


def test_v5_41_3_map_panel_points_to_diagnostic_panel_next():
    _app()

    panel = CrankshaftObjectiveAgentMapPanel()
    report = panel.inspect_panel()

    assert report.metadata["v5_41_slice"] == "V5.41.3"
    assert report.metadata["next_milestone"] == "V5.41.4 Node Diagnostic Panel"


def run_all_tests():
    tests = [
        test_v5_41_3_map_panel_builds_from_real_objective_tree,
        test_v5_41_3_map_panel_renders_hierarchy_items,
        test_v5_41_3_map_panel_builds_node_records,
        test_v5_41_3_map_panel_emits_selected_node_signal,
        test_v5_41_3_main_window_uses_real_map_panel,
        test_v5_41_3_map_panel_preserves_boundaries,
        test_v5_41_3_map_panel_points_to_diagnostic_panel_next,
    ]

    for test in tests:
        test()
        print(f"PASS: {test.__name__}")

    print("PASS: V5.41.3 Objective Agent Map Panel")


if __name__ == "__main__":
    run_all_tests()