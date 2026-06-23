from __future__ import annotations

import os
from dataclasses import dataclass, field

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PyQt6.QtWidgets import QApplication, QLabel, QTreeWidget

from crankshaft_ui import build_crankshaft_main_window
from crankshaft_ui_diagnostic_panel import (
    CRANKSHAFT_UI_DIAGNOSTIC_PANEL_VERSION,
    CrankshaftNodeDiagnosticPanel,
    build_node_diagnostic_snapshot,
    validate_crankshaft_diagnostic_panel_report,
)
from crankshaft_ui_map_panel import CrankshaftObjectiveAgentMapPanel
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


@dataclass(frozen=True)
class _FakeTrace:
    trace_id: str = "trace_v5_41_4"
    selected_step_type: str = "route_child_question"
    result_ref: str = "child_question_route_execution_result"
    result_summary: str = "Route child question stub result."
    blocking_flags: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class _FakeWorkflow:
    required_prerequisite_count: int = 3
    complete_prerequisite_count: int = 1
    pending_prerequisite_count: int = 2


def _root_id(tree):
    return tree.root_objective_node_id


def test_v5_41_4_builds_snapshot_from_real_tree_node():
    tree = build_default_novel_objective_tree_static()
    node_id = _root_id(tree)

    snapshot = build_node_diagnostic_snapshot(
        tree=tree,
        node_id=node_id,
        registry=make_objective_agent_registry(),
    )

    assert snapshot is not None
    assert snapshot.node_id == node_id
    assert snapshot.node_label == "Story Outline"
    assert snapshot.depth == 0
    assert snapshot.objective_status == "active"
    assert snapshot.child_count > 0
    assert snapshot.agent_status == "no agent"
    assert snapshot.current_stage == "not started"
    assert snapshot.last_result_ref == "none"


def test_v5_41_4_diagnostic_panel_builds_and_selects_node():
    _app()

    tree = build_default_novel_objective_tree_static()
    node_id = _root_id(tree)

    panel = CrankshaftNodeDiagnosticPanel(
        tree=tree,
        registry=make_objective_agent_registry(),
    )
    panel.select_node(node_id)

    report = panel.inspect_panel()
    blockers = validate_crankshaft_diagnostic_panel_report(report)

    assert report.version == CRANKSHAFT_UI_DIAGNOSTIC_PANEL_VERSION
    assert report.built is True
    assert blockers == []

    assert report.selected_node_id == node_id
    assert report.selected_node_found is True
    assert report.reads_real_objective_tree_node is True
    assert report.snapshot.node_label == "Story Outline"


def test_v5_41_4_diagnostic_panel_renders_field_labels():
    _app()

    tree = build_default_novel_objective_tree_static()
    node_id = _root_id(tree)

    panel = CrankshaftNodeDiagnosticPanel(
        tree=tree,
        registry=make_objective_agent_registry(),
    )
    panel.select_node(node_id)

    node_label = panel.findChild(QLabel, "crankshaft_diagnostic_value_node_label")
    current_stage = panel.findChild(QLabel, "crankshaft_diagnostic_value_current_stage")
    last_result_ref = panel.findChild(QLabel, "crankshaft_diagnostic_value_last_result_ref")

    assert node_label is not None
    assert current_stage is not None
    assert last_result_ref is not None

    assert node_label.text() == "Story Outline"
    assert current_stage.text() == "not started"
    assert last_result_ref.text() == "none"


def test_v5_41_4_diagnostic_panel_reads_trace_and_workflow_when_available():
    _app()

    tree = build_default_novel_objective_tree_static()
    node_id = _root_id(tree)

    panel = CrankshaftNodeDiagnosticPanel(
        tree=tree,
        registry=make_objective_agent_registry(),
        workflow=_FakeWorkflow(),
        latest_trace_by_node_id={node_id: _FakeTrace()},
    )
    panel.select_node(node_id)

    report = panel.inspect_panel()

    assert report.snapshot.current_stage == "route_child_question"
    assert report.snapshot.last_result_ref == "child_question_route_execution_result"
    assert report.snapshot.pending_prerequisite_count == 2
    assert "runtime_trace" in report.snapshot.source_fields_present
    assert "workflow" in report.snapshot.source_fields_present


def test_v5_41_4_main_window_connects_map_selection_to_diagnostic_panel():
    _app()

    window = build_crankshaft_main_window()

    map_panel = window.findChild(
        CrankshaftObjectiveAgentMapPanel,
        "crankshaft_map_panel",
    )
    diagnostic_panel = window.findChild(
        CrankshaftNodeDiagnosticPanel,
        "crankshaft_diagnostic_panel",
    )
    tree_widget = window.findChild(QTreeWidget, "crankshaft_objective_agent_tree")

    assert map_panel is not None
    assert diagnostic_panel is not None
    assert tree_widget is not None

    root_item = tree_widget.topLevelItem(0)
    root_node_id = map_panel.tree.root_objective_node_id

    tree_widget.setCurrentItem(root_item)

    assert diagnostic_panel.selected_node_id == root_node_id
    assert diagnostic_panel.current_snapshot is not None
    assert diagnostic_panel.current_snapshot.node_label == "Story Outline"


def test_v5_41_4_diagnostic_panel_preserves_boundaries():
    _app()

    tree = build_default_novel_objective_tree_static()
    node_id = _root_id(tree)

    panel = CrankshaftNodeDiagnosticPanel(
        tree=tree,
        registry=make_objective_agent_registry(),
    )
    panel.select_node(node_id)

    report = panel.inspect_panel()

    assert report.runtime_bridge_connected is False
    assert report.run_controls_connected is False
    assert report.calls_live_provider is False
    assert report.mutates_runtime_topology is False
    assert report.mutates_objective_tree_structure is False
    assert report.creates_runtime_tasks is False
    assert report.routes_or_controls_judgment is False
    assert report.organic_growth_enabled is False


def test_v5_41_4_diagnostic_panel_points_to_run_controls_next():
    _app()

    tree = build_default_novel_objective_tree_static()
    node_id = _root_id(tree)

    panel = CrankshaftNodeDiagnosticPanel(
        tree=tree,
        registry=make_objective_agent_registry(),
    )
    panel.select_node(node_id)

    report = panel.inspect_panel()

    assert report.metadata["v5_41_slice"] == "V5.41.4"
    assert report.metadata["next_milestone"] == "V5.41.5 Run Controls Wiring"


def run_all_tests():
    tests = [
        test_v5_41_4_builds_snapshot_from_real_tree_node,
        test_v5_41_4_diagnostic_panel_builds_and_selects_node,
        test_v5_41_4_diagnostic_panel_renders_field_labels,
        test_v5_41_4_diagnostic_panel_reads_trace_and_workflow_when_available,
        test_v5_41_4_main_window_connects_map_selection_to_diagnostic_panel,
        test_v5_41_4_diagnostic_panel_preserves_boundaries,
        test_v5_41_4_diagnostic_panel_points_to_run_controls_next,
    ]

    for test in tests:
        test()
        print(f"PASS: {test.__name__}")

    print("PASS: V5.41.4 Node Diagnostic Panel")


if __name__ == "__main__":
    run_all_tests()