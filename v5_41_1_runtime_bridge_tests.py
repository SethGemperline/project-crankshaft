from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from crankshaft_runtime_bridge import (
    CRANKSHAFT_RUNTIME_BRIDGE_STATUS_READY,
    CRANKSHAFT_RUNTIME_BRIDGE_VERSION,
    run_crankshaft_one_step,
    validate_crankshaft_runtime_bridge_result,
)
from objective_agent_prerequisite_runtime import (
    build_bidirectional_growth_workflow_unit,
)
from objective_agent_registry import make_objective_agent_registry
from objective_agent_runtime_loop_contract import (
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_MAX_STEPS_REACHED,
)
from objective_agent_runtime_step import (
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION,
)
from objective_agent_v540_handler_registry import (
    OBJECTIVE_AGENT_V540_HANDLER_REGISTRY_STATUS_READY,
)
from objective_tree_demo_templates import build_default_novel_objective_tree_static


@dataclass(frozen=True)
class _FakeChildQuestionPlan:
    plan_id: str = "v5_41_1_fake_child_question_plan"
    planned_question_count: int = 1
    target_node_id: str = "v5_41_1_target_node"
    target_node_label: str = "V5.41.1 Target Node"
    source_node_id: str = "v5_41_1_source_node"
    source_node_label: str = "V5.41.1 Source Node"


def _make_workflow():
    return build_bidirectional_growth_workflow_unit(
        tree_id="v5_41_1_tree",
        source_node_id="v5_41_1_source_node",
        source_node_label="V5.41.1 Source Node",
        source_agent_id="objective_agent_v5_41_1_source",
        parent_question_id="v5_41_1_parent_question",
        parent_source_node_id="v5_41_1_parent_node",
        parent_source_node_label="V5.41.1 Parent Node",
        parent_question_text="Exercise the V5.41.1 runtime bridge.",
        strategy_decision="route_child_question",
        prerequisite_refs=[],
        workflow_id="v5_41_1_workflow",
        created_at="2026-06-09T00:00:00+00:00",
    )


def test_v5_41_1_runtime_bridge_runs_one_step():
    tree = build_default_novel_objective_tree_static()
    registry = make_objective_agent_registry()
    workflow = _make_workflow()

    result = run_crankshaft_one_step(
        tree=tree,
        registry=registry,
        workflow=workflow,
        child_question_plan=_FakeChildQuestionPlan(),
    )
    blockers = validate_crankshaft_runtime_bridge_result(result)

    assert result.version == CRANKSHAFT_RUNTIME_BRIDGE_VERSION
    assert result.ran is True, result.blocking_flags
    assert result.status == CRANKSHAFT_RUNTIME_BRIDGE_STATUS_READY, result.blocking_flags
    assert blockers == []


def test_v5_41_1_bridge_uses_v5_40_registry():
    result = run_crankshaft_one_step(
        tree=build_default_novel_objective_tree_static(),
        registry=make_objective_agent_registry(),
        workflow=_make_workflow(),
        child_question_plan=_FakeChildQuestionPlan(),
    )

    assert result.source_registry_valid is True
    assert result.source_registry_status == OBJECTIVE_AGENT_V540_HANDLER_REGISTRY_STATUS_READY
    assert result.handler_map_count > 0
    assert result.wires_v540_registry_to_v526_loop_runner is True


def test_v5_41_1_bridge_returns_loop_report_and_registry():
    registry = make_objective_agent_registry()

    result = run_crankshaft_one_step(
        tree=build_default_novel_objective_tree_static(),
        registry=registry,
        workflow=_make_workflow(),
        child_question_plan=_FakeChildQuestionPlan(),
    )

    assert result.updated_registry is registry
    assert result.loop_run_report is not None
    assert result.loop_run_report.ran is True
    assert result.loop_run_report.attempted_step_count == 1
    assert len(result.loop_run_report.one_step_results) == 1
    assert len(result.loop_run_report.stop_evaluations) == 1


def test_v5_41_1_bridge_executes_registered_route_handler():
    result = run_crankshaft_one_step(
        tree=build_default_novel_objective_tree_static(),
        registry=make_objective_agent_registry(),
        workflow=_make_workflow(),
        child_question_plan=_FakeChildQuestionPlan(),
    )

    one_step = result.loop_run_report.one_step_results[0]

    assert one_step.selected_step_type == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION
    assert result.selected_step_type == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION
    assert result.last_result_ref == "child_question_route_execution_result"
    assert "Deterministic stub routed" in result.last_result_summary


def test_v5_41_1_bridge_uses_one_step_budget():
    result = run_crankshaft_one_step(
        tree=build_default_novel_objective_tree_static(),
        registry=make_objective_agent_registry(),
        workflow=_make_workflow(),
        child_question_plan=_FakeChildQuestionPlan(),
    )

    assert result.required_one_step_budget is True
    assert result.loop_run_report.attempted_step_count == 1
    assert result.final_stop_reason == OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_MAX_STEPS_REACHED


def test_v5_41_1_bridge_preserves_boundaries():
    result = run_crankshaft_one_step(
        tree=build_default_novel_objective_tree_static(),
        registry=make_objective_agent_registry(),
        workflow=_make_workflow(),
        child_question_plan=_FakeChildQuestionPlan(),
    )

    assert result.backend_only_bridge is True
    assert result.pyqt6_imports_used is False
    assert result.creates_ui_components is False
    assert result.calls_live_provider is False
    assert result.starts_phase2_backend_behavior is False
    assert result.implements_parent_root_completion is False
    assert result.creates_runtime_tasks is False
    assert result.mutates_runtime_topology is False
    assert result.mutates_objective_tree_structure is False
    assert result.recursive_execution_started is False
    assert result.routes_or_controls_judgment is False
    assert result.organic_growth_enabled is False

    assert result.loop_run_report.calls_live_provider is False
    assert result.loop_run_report.creates_runtime_tasks is False
    assert result.loop_run_report.mutates_runtime_topology is False
    assert result.loop_run_report.mutates_objective_tree_structure is False
    assert result.loop_run_report.recursive_execution_started is False
    assert result.loop_run_report.judgment_control_enabled is False
    assert result.loop_run_report.organic_growth_enabled is False


def test_v5_41_1_bridge_has_no_pyqt6_imports():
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


def test_v5_41_1_bridge_points_to_pyqt_shell_next():
    result = run_crankshaft_one_step(
        tree=build_default_novel_objective_tree_static(),
        registry=make_objective_agent_registry(),
        workflow=_make_workflow(),
        child_question_plan=_FakeChildQuestionPlan(),
    )

    assert result.metadata["v5_41_slice"] == "V5.41.1"
    assert result.metadata["next_milestone"] == "V5.41.2 PyQt6 application shell"
    assert result.metadata["phase2_thin_visibility_opened"] is True
    assert result.metadata["backend_behavior_added"] is False
    assert result.metadata["pyqt6_imports_used"] is False


def run_all_tests():
    tests = [
        test_v5_41_1_runtime_bridge_runs_one_step,
        test_v5_41_1_bridge_uses_v5_40_registry,
        test_v5_41_1_bridge_returns_loop_report_and_registry,
        test_v5_41_1_bridge_executes_registered_route_handler,
        test_v5_41_1_bridge_uses_one_step_budget,
        test_v5_41_1_bridge_preserves_boundaries,
        test_v5_41_1_bridge_has_no_pyqt6_imports,
        test_v5_41_1_bridge_points_to_pyqt_shell_next,
    ]

    for test in tests:
        test()
        print(f"PASS: {test.__name__}")

    print("PASS: V5.41.1 runtime bridge")


if __name__ == "__main__":
    run_all_tests()