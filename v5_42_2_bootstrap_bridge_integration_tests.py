from __future__ import annotations

from pathlib import Path

from crankshaft_runtime_bridge import (
    bootstrap_crankshaft_workflow,
    run_crankshaft_one_step,
    validate_crankshaft_runtime_bridge_result,
)
from crankshaft_workflow_bootstrap import (
    CRANKSHAFT_WORKFLOW_BOOTSTRAP_STATUS_READY,
    validate_crankshaft_workflow_bootstrap_result,
)
from objective_agent_registry import make_objective_agent_registry
from objective_agent_runtime_step import (
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_PAUSE_REPORT,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION,
)
from objective_tree_demo_templates import build_default_novel_objective_tree_static


def test_v5_42_2_bridge_exposes_bootstrap_entrypoint():
    assert callable(bootstrap_crankshaft_workflow)


def test_v5_42_2_bridge_bootstrap_passes():
    tree = build_default_novel_objective_tree_static()
    registry = make_objective_agent_registry()

    bootstrap_result = bootstrap_crankshaft_workflow(
        tree=tree,
        registry=registry,
    )
    blockers = validate_crankshaft_workflow_bootstrap_result(bootstrap_result)

    assert bootstrap_result.bootstrapped is True, bootstrap_result.blocking_flags
    assert bootstrap_result.status == CRANKSHAFT_WORKFLOW_BOOTSTRAP_STATUS_READY
    assert blockers == []
    assert bootstrap_result.updated_registry is not None
    assert bootstrap_result.workflow is not None
    assert bootstrap_result.child_question_plan is not None


def test_v5_42_2_bridge_bootstrap_then_step_returns_non_pause():
    tree = build_default_novel_objective_tree_static()
    registry = make_objective_agent_registry()

    bootstrap_result = bootstrap_crankshaft_workflow(
        tree=tree,
        registry=registry,
    )

    step_result = run_crankshaft_one_step(
        tree=tree,
        registry=bootstrap_result.updated_registry,
        workflow=bootstrap_result.workflow,
        child_question_plan=bootstrap_result.child_question_plan,
    )
    blockers = validate_crankshaft_runtime_bridge_result(step_result)

    assert step_result.ran is True, step_result.blocking_flags
    assert blockers == []
    assert step_result.selected_step_type == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION
    assert step_result.selected_step_type != OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_PAUSE_REPORT
    assert step_result.last_result_ref == "child_question_route_execution_result"


def test_v5_42_2_bridge_bootstrap_keeps_registry_threaded_into_step():
    tree = build_default_novel_objective_tree_static()
    registry = make_objective_agent_registry()

    bootstrap_result = bootstrap_crankshaft_workflow(
        tree=tree,
        registry=registry,
    )

    step_result = run_crankshaft_one_step(
        tree=tree,
        registry=bootstrap_result.updated_registry,
        workflow=bootstrap_result.workflow,
        child_question_plan=bootstrap_result.child_question_plan,
    )

    assert bootstrap_result.root_node_id in bootstrap_result.updated_registry.states_by_node_id
    assert bootstrap_result.child_node_id in bootstrap_result.updated_registry.states_by_node_id
    assert step_result.updated_registry is bootstrap_result.updated_registry


def test_v5_42_2_bridge_bootstrap_preserves_backend_boundaries():
    tree = build_default_novel_objective_tree_static()
    registry = make_objective_agent_registry()

    bootstrap_result = bootstrap_crankshaft_workflow(
        tree=tree,
        registry=registry,
    )

    assert bootstrap_result.bootstrap_only is True
    assert bootstrap_result.completes_objectives is False
    assert bootstrap_result.completes_backbone_stage is False
    assert bootstrap_result.calls_live_provider is False
    assert bootstrap_result.mutates_objective_tree_structure is False
    assert bootstrap_result.mutates_runtime_topology is False
    assert bootstrap_result.creates_runtime_tasks is False
    assert bootstrap_result.routes_or_controls_judgment is False
    assert bootstrap_result.organic_growth_enabled is False


def test_v5_42_2_bridge_has_no_pyqt_imports():
    source = Path("crankshaft_runtime_bridge.py").read_text(encoding="utf-8")

    forbidden_import_lines = [
        "from PyQt6",
        "import PyQt6",
        "from PyQt5",
        "import PyQt5",
        "from tkinter",
        "import tkinter",
    ]

    for forbidden in forbidden_import_lines:
        assert forbidden not in source

    assert "QApplication(" not in source
    assert "QWidget(" not in source
    assert "QMainWindow(" not in source


def run_all_tests():
    tests = [
        test_v5_42_2_bridge_exposes_bootstrap_entrypoint,
        test_v5_42_2_bridge_bootstrap_passes,
        test_v5_42_2_bridge_bootstrap_then_step_returns_non_pause,
        test_v5_42_2_bridge_bootstrap_keeps_registry_threaded_into_step,
        test_v5_42_2_bridge_bootstrap_preserves_backend_boundaries,
        test_v5_42_2_bridge_has_no_pyqt_imports,
    ]

    for test in tests:
        test()
        print(f"PASS: {test.__name__}")

    print("PASS: V5.42.2 bootstrap bridge integration")


if __name__ == "__main__":
    run_all_tests()