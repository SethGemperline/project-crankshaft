from __future__ import annotations

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PyQt6.QtWidgets import QApplication

from crankshaft_runtime_bridge import (
    build_crankshaft_handler_registry,
    bootstrap_crankshaft_workflow,
    run_crankshaft_one_step,
)
from crankshaft_trace_registry import make_crankshaft_trace_registry
from crankshaft_ui import build_crankshaft_main_window
from objective_agent_registry import make_objective_agent_registry
from objective_agent_runtime_handler_registry import validate_runtime_handler_registry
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


def test_v5_42_5_build_crankshaft_handler_registry_passes():
    handler_registry, blocking_flags = build_crankshaft_handler_registry()

    assert blocking_flags == []
    assert handler_registry is not None
    assert validate_runtime_handler_registry(handler_registry) == []


def test_v5_42_5_bridge_accepts_prebuilt_handler_registry():
    tree = build_default_novel_objective_tree_static()
    agent_registry = make_objective_agent_registry()
    trace_registry = make_crankshaft_trace_registry()
    handler_registry, blocking_flags = build_crankshaft_handler_registry()

    assert blocking_flags == []
    assert handler_registry is not None

    bootstrap_result = bootstrap_crankshaft_workflow(
        tree=tree,
        registry=agent_registry,
    )

    result = run_crankshaft_one_step(
        tree=tree,
        registry=bootstrap_result.updated_registry,
        workflow=bootstrap_result.workflow,
        child_question_plan=bootstrap_result.child_question_plan,
        trace_registry=trace_registry,
        handler_registry=handler_registry,
    )

    assert result.ran is True, result.blocking_flags
    assert result.registry_was_provided is True
    assert result.selected_step_type == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION
    assert result.last_result_ref == "child_question_route_execution_result"


def test_v5_42_5_bridge_preserves_backward_compatible_internal_registry_build():
    tree = build_default_novel_objective_tree_static()
    agent_registry = make_objective_agent_registry()

    bootstrap_result = bootstrap_crankshaft_workflow(
        tree=tree,
        registry=agent_registry,
    )

    result = run_crankshaft_one_step(
        tree=tree,
        registry=bootstrap_result.updated_registry,
        workflow=bootstrap_result.workflow,
        child_question_plan=bootstrap_result.child_question_plan,
        trace_registry=make_crankshaft_trace_registry(),
    )

    assert result.ran is True, result.blocking_flags
    assert result.registry_was_provided is False
    assert result.selected_step_type == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION


def test_v5_42_5_main_window_builds_handler_registry_once_on_startup():
    _app()

    window = build_crankshaft_main_window()

    assert hasattr(window, "handler_registry")
    assert window.handler_registry is not None
    assert window.handler_registry_blocking_flags == []


def test_v5_42_5_main_window_step_uses_prebuilt_handler_registry():
    _app()

    window = build_crankshaft_main_window()

    window.top_bar.step_button.click()

    assert window.latest_bridge_result is not None
    assert window.latest_bridge_result.ran is True
    assert window.latest_bridge_result.registry_was_provided is True


def test_v5_42_5_main_window_exposes_rebuild_registry_action():
    _app()

    window = build_crankshaft_main_window()

    assert hasattr(window, "rebuild_registry_action")
    assert window.rebuild_registry_action is not None
    assert window.rebuild_registry_action.objectName() == (
        "crankshaft_rebuild_handler_registry_action"
    )

    old_registry = window.handler_registry

    window.rebuild_registry_action.trigger()

    assert window.handler_registry is not None
    assert window.handler_registry_blocking_flags == []
    assert window.handler_registry is not old_registry


def test_v5_42_5_registry_lifecycle_preserves_boundaries():
    _app()

    window = build_crankshaft_main_window()
    window.top_bar.step_button.click()

    result = window.latest_bridge_result

    assert result.calls_live_provider is False
    assert result.creates_runtime_tasks is False
    assert result.mutates_runtime_topology is False
    assert result.mutates_objective_tree_structure is False
    assert result.routes_or_controls_judgment is False
    assert result.organic_growth_enabled is False


def run_all_tests():
    tests = [
        test_v5_42_5_build_crankshaft_handler_registry_passes,
        test_v5_42_5_bridge_accepts_prebuilt_handler_registry,
        test_v5_42_5_bridge_preserves_backward_compatible_internal_registry_build,
        test_v5_42_5_main_window_builds_handler_registry_once_on_startup,
        test_v5_42_5_main_window_step_uses_prebuilt_handler_registry,
        test_v5_42_5_main_window_exposes_rebuild_registry_action,
        test_v5_42_5_registry_lifecycle_preserves_boundaries,
    ]

    for test in tests:
        test()
        print(f"PASS: {test.__name__}")

    print("PASS: V5.42.5 registry lifecycle")


if __name__ == "__main__":
    run_all_tests()