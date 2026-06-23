from __future__ import annotations

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PyQt6.QtWidgets import QApplication, QTreeWidget

from crankshaft_runtime_bridge import bootstrap_crankshaft_workflow, run_crankshaft_one_step
import crankshaft_ui
from crankshaft_trace_registry import get_latest_trace, make_crankshaft_trace_registry
from crankshaft_ui import build_crankshaft_main_window
from crankshaft_ui_diagnostic_panel import (
    CrankshaftNodeDiagnosticPanel,
    build_node_diagnostic_snapshot,
)
from crankshaft_ui_map_panel import (
    CrankshaftObjectiveAgentMapPanel,
    build_map_node_records,
)
from objective_agent_registry import make_objective_agent_registry
from objective_agent_runtime_step import OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION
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


def _stepped_sources():
    tree = build_default_novel_objective_tree_static()
    agent_registry = make_objective_agent_registry()
    trace_registry = make_crankshaft_trace_registry()

    bootstrap_result = bootstrap_crankshaft_workflow(
        tree=tree,
        registry=agent_registry,
    )

    step_result = run_crankshaft_one_step(
        tree=tree,
        registry=bootstrap_result.updated_registry,
        workflow=bootstrap_result.workflow,
        child_question_plan=bootstrap_result.child_question_plan,
        trace_registry=trace_registry,
    )

    return tree, bootstrap_result, step_result


def test_v5_42_4_map_records_read_trace_registry():
    tree, bootstrap_result, step_result = _stepped_sources()

    child_node_id = bootstrap_result.child_node_id

    records = build_map_node_records(
        tree=tree,
        registry=bootstrap_result.updated_registry,
        trace_registry=step_result.updated_trace_registry,
    )
    records_by_node_id = {record.node_id: record for record in records}

    assert records_by_node_id[child_node_id].current_backbone_stage == (
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION
    )
    assert records_by_node_id[bootstrap_result.root_node_id].current_backbone_stage == (
        "not started"
    )


def test_v5_42_4_diagnostic_snapshot_reads_trace_registry():
    tree, bootstrap_result, step_result = _stepped_sources()

    child_node_id = bootstrap_result.child_node_id

    snapshot = build_node_diagnostic_snapshot(
        tree=tree,
        node_id=child_node_id,
        registry=bootstrap_result.updated_registry,
        workflow=bootstrap_result.workflow,
        trace_registry=step_result.updated_trace_registry,
    )

    assert snapshot is not None
    assert snapshot.current_stage == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION
    assert snapshot.last_result_ref == "child_question_route_execution_result"
    assert "runtime_trace" in snapshot.source_fields_present


def test_v5_42_4_map_panel_refresh_accepts_trace_registry():
    _app()

    tree, bootstrap_result, step_result = _stepped_sources()

    panel = CrankshaftObjectiveAgentMapPanel(
        tree=tree,
        registry=bootstrap_result.updated_registry,
        trace_registry=step_result.updated_trace_registry,
    )

    report = panel.inspect_panel()
    records_by_node_id = {record.node_id: record for record in report.node_records}

    assert records_by_node_id[bootstrap_result.child_node_id].current_backbone_stage == (
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION
    )

    panel.refresh_from_sources(
        registry=bootstrap_result.updated_registry,
        trace_registry=step_result.updated_trace_registry,
    )

    refreshed_report = panel.inspect_panel()
    refreshed_records_by_node_id = {
        record.node_id: record
        for record in refreshed_report.node_records
    }

    assert refreshed_records_by_node_id[
        bootstrap_result.child_node_id
    ].current_backbone_stage == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION


def test_v5_42_4_diagnostic_panel_refresh_accepts_trace_registry():
    _app()

    tree, bootstrap_result, step_result = _stepped_sources()

    panel = CrankshaftNodeDiagnosticPanel(
        tree=tree,
        registry=bootstrap_result.updated_registry,
        workflow=bootstrap_result.workflow,
        trace_registry=step_result.updated_trace_registry,
    )
    panel.select_node(bootstrap_result.child_node_id)

    report = panel.inspect_panel()

    assert report.snapshot is not None
    assert report.snapshot.current_stage == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION
    assert report.snapshot.last_result_ref == "child_question_route_execution_result"

    panel.refresh_from_sources(
        registry=bootstrap_result.updated_registry,
        workflow=bootstrap_result.workflow,
        trace_registry=step_result.updated_trace_registry,
    )

    refreshed_report = panel.inspect_panel()

    assert refreshed_report.snapshot.current_stage == (
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION
    )


def test_v5_42_4_main_window_owns_trace_registry():
    _app()

    window = build_crankshaft_main_window()

    assert hasattr(window, "trace_registry")
    assert window.trace_registry is not None

    map_panel = window.findChild(
        CrankshaftObjectiveAgentMapPanel,
        "crankshaft_map_panel",
    )
    diagnostic_panel = window.findChild(
        CrankshaftNodeDiagnosticPanel,
        "crankshaft_diagnostic_panel",
    )

    assert map_panel.trace_registry is window.trace_registry
    assert diagnostic_panel.trace_registry is window.trace_registry


def test_v5_42_4_main_window_step_updates_trace_registry_and_panels():
    _app()

    previous_tree_builder = crankshaft_ui.build_default_novel_objective_tree
    crankshaft_ui.build_default_novel_objective_tree = (
        build_default_novel_objective_tree_static
    )

    try:
        window = build_crankshaft_main_window()

        controls = window.top_bar
        controls.step_button.click()

        assert window.latest_bridge_result is not None
        assert window.latest_bridge_result.updated_trace_registry is not None
        assert window.trace_registry is window.latest_bridge_result.updated_trace_registry

        owner_node_ids = list(window.trace_registry.latest_trace_by_node_id.keys())

        assert owner_node_ids

        owner_node_id = owner_node_ids[0]
        trace = get_latest_trace(window.trace_registry, owner_node_id)

        assert trace is not None
        assert trace.selected_step_type == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION

        window.map_panel.refresh_from_sources(trace_registry=window.trace_registry)
        window.diagnostic_panel.select_node(owner_node_id)

        assert window.diagnostic_panel.current_snapshot is not None
        assert window.diagnostic_panel.current_snapshot.current_stage == (
            OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION
        )
    finally:
        crankshaft_ui.build_default_novel_objective_tree = previous_tree_builder


def test_v5_42_4_ui_does_not_show_trace_on_root_fallback():
    _app()

    tree, bootstrap_result, step_result = _stepped_sources()

    root_snapshot = build_node_diagnostic_snapshot(
        tree=tree,
        node_id=bootstrap_result.root_node_id,
        registry=bootstrap_result.updated_registry,
        workflow=bootstrap_result.workflow,
        trace_registry=step_result.updated_trace_registry,
    )
    child_snapshot = build_node_diagnostic_snapshot(
        tree=tree,
        node_id=bootstrap_result.child_node_id,
        registry=bootstrap_result.updated_registry,
        workflow=bootstrap_result.workflow,
        trace_registry=step_result.updated_trace_registry,
    )

    assert root_snapshot.current_stage == "not started"
    assert root_snapshot.last_result_ref == "none"
    assert child_snapshot.current_stage == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION
    assert child_snapshot.last_result_ref == "child_question_route_execution_result"


def run_all_tests():
    tests = [
        test_v5_42_4_map_records_read_trace_registry,
        test_v5_42_4_diagnostic_snapshot_reads_trace_registry,
        test_v5_42_4_map_panel_refresh_accepts_trace_registry,
        test_v5_42_4_diagnostic_panel_refresh_accepts_trace_registry,
        test_v5_42_4_main_window_owns_trace_registry,
        test_v5_42_4_main_window_step_updates_trace_registry_and_panels,
        test_v5_42_4_ui_does_not_show_trace_on_root_fallback,
    ]

    for test in tests:
        test()
        print(f"PASS: {test.__name__}")

    print("PASS: V5.42.4 trace registry UI wiring")


if __name__ == "__main__":
    run_all_tests()