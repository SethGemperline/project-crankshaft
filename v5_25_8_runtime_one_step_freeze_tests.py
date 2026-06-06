from __future__ import annotations

import inspect

from objective_agent_v5_25_runtime_freeze import (
    OBJECTIVE_AGENT_V5_25_RUNTIME_FREEZE_STATUS_PASSED,
    OBJECTIVE_AGENT_V5_25_RUNTIME_FREEZE_VERSION,
    build_objective_agent_v5_25_runtime_module_inventory,
    format_objective_agent_v5_25_runtime_freeze_report,
    objective_agent_v5_25_runtime_freeze_boundary_summary,
    run_objective_agent_v5_25_runtime_freeze_validation,
)


# ============================================================
# PROJECT CRANKSHAFT V5.25.8
# RUNTIME ONE-STEP FREEZE TESTS
# ============================================================
#
# What this test proves:
# - V5.25 deterministic runtime one-step shell is frozen.
# - Runtime step contract, scanner, planner, executor, trace, one-step driver,
#   and fixed-tree proof are inventoried.
# - Fixed-tree proof executes a real route_child_question backend step.
# - Runtime still pauses after one step and does not loop.
#
# Boundary:
# - No loop.
# - No UI.
# - No live Ollama/provider call.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No recursive execution.
# - No Judgment routing/control.
# - No organic growth.
# - No child answer generation/consumption.
# - No leaf work.
# - No uphill answer build/consumption.


def test_v5_25_runtime_freeze_contract_exists() -> None:
    import objective_agent_v5_25_runtime_freeze

    source = inspect.getsource(objective_agent_v5_25_runtime_freeze)

    assert (
        OBJECTIVE_AGENT_V5_25_RUNTIME_FREEZE_VERSION
        == "v5_25_8_runtime_one_step_freeze"
    )
    assert "class ObjectiveAgentV525RuntimeFreezeModuleRecord" in source
    assert "class ObjectiveAgentV525RuntimeFreezeReport" in source
    assert "def build_objective_agent_v5_25_runtime_module_inventory" in source
    assert "def objective_agent_v5_25_runtime_freeze_boundary_summary" in source
    assert "def run_objective_agent_v5_25_runtime_freeze_validation" in source
    assert "def format_objective_agent_v5_25_runtime_freeze_report" in source

    print("PASS: v5_25_runtime_freeze_contract_exists")
    print()


def test_v5_25_runtime_module_inventory_lists_one_step_runtime_chain() -> None:
    inventory = build_objective_agent_v5_25_runtime_module_inventory()

    labels = [record.slice_label for record in inventory]
    modules = [record.module_name for record in inventory]
    versions = [record.version for record in inventory]

    assert len(inventory) == 7
    assert labels == [
        "V5.25.1",
        "V5.25.2",
        "V5.25.3",
        "V5.25.4",
        "V5.25.5",
        "V5.25.6",
        "V5.25.7",
    ]

    assert "objective_agent_runtime_step.py" in modules
    assert "objective_agent_runtime_scanner.py" in modules
    assert "objective_agent_runtime_planner.py" in modules
    assert "objective_agent_runtime_executor.py" in modules
    assert "objective_agent_runtime_trace.py" in modules
    assert "objective_agent_runtime_one_step.py" in modules
    assert "objective_agent_runtime_fixed_tree_one_step.py" in modules

    assert "v5_25_1_runtime_step_contract" in versions
    assert "v5_25_8_runtime_one_step_freeze" not in versions
    assert "v5_25_7_fixed_tree_runtime_one_step_proof" in versions

    print("PASS: v5_25_runtime_module_inventory_lists_one_step_runtime_chain")
    print()


def test_v5_25_runtime_freeze_boundary_summary_states_freeze_rules() -> None:
    summary = objective_agent_v5_25_runtime_freeze_boundary_summary()
    text = "\n".join(summary)

    assert "deterministic one-step runtime conductor shell" in text
    assert "runtime step contract" in text
    assert "scanner" in text
    assert "planner" in text
    assert "executor" in text
    assert "trace report" in text
    assert "one-step driver" in text
    assert "fixed-tree proof" in text
    assert "real child-question routing" in text
    assert "does not introduce a loop" in text
    assert "does not create RuntimeTasks" in text
    assert "does not mutate RuntimeTopology" in text
    assert "does not mutate ObjectiveTree structure" in text
    assert "does not call a live provider" in text
    assert "does not route or control Artificial Judgment" in text
    assert "does not enable organic growth" in text
    assert "does not answer child questions" in text
    assert "does not consume child answers" in text
    assert "does not create, execute, or consume leaf work" in text
    assert "does not build or consume uphill answers" in text

    print("PASS: v5_25_runtime_freeze_boundary_summary_states_freeze_rules")
    print()


def test_v5_25_runtime_freeze_validation_runs_fixed_tree_runtime_proof() -> None:
    tree, registry, runtime_result, report = (
        run_objective_agent_v5_25_runtime_freeze_validation(
            report_id="v5_25_8_runtime_one_step_freeze_report"
        )
    )

    assert report.passed is True
    assert report.version == OBJECTIVE_AGENT_V5_25_RUNTIME_FREEZE_VERSION
    assert report.status == OBJECTIVE_AGENT_V5_25_RUNTIME_FREEZE_STATUS_PASSED
    assert report.report_id == "v5_25_8_runtime_one_step_freeze_report"

    assert report.module_inventory_count == 7
    assert len(report.module_records) == 7

    assert report.has_runtime_step_contract is True
    assert report.has_runtime_scanner is True
    assert report.has_runtime_planner is True
    assert report.has_runtime_executor is True
    assert report.has_runtime_trace is True
    assert report.has_runtime_one_step_driver is True
    assert report.has_fixed_tree_one_step_proof is True

    assert report.fixed_tree_proof_passed is True
    assert report.fixed_tree_runtime_completed is True
    assert report.fixed_tree_route_executed is True
    assert report.fixed_tree_selected_step_type == "route_child_question"
    assert report.fixed_tree_routed_child_question_count == 3
    assert report.fixed_tree_child_pending_question_count == 3

    assert runtime_result.completed is True
    assert runtime_result.selected_step_type == "route_child_question"
    assert runtime_result.executed is True
    assert runtime_result.traced is True
    assert runtime_result.pause_after_step is True
    assert runtime_result.runs_loop is False

    assert report.scans_runtime_state is True
    assert report.chooses_next_step is True
    assert report.executes_one_step is True
    assert report.records_trace is True
    assert report.pauses_after_step is True

    assert report.runs_loop is False
    assert report.creates_runtime_tasks is False
    assert report.mutates_runtime_topology is False
    assert report.mutates_objective_tree_structure is False
    assert report.recursive_execution_started is False
    assert report.calls_live_provider is False
    assert report.judgment_control_enabled is False
    assert report.organic_growth_enabled is False

    assert report.answers_child_questions is False
    assert report.consumes_child_answers is False
    assert report.completes_prerequisites is False
    assert report.creates_leaf_tasks is False
    assert report.executes_leaf_tasks is False
    assert report.consumes_leaf_results is False
    assert report.builds_uphill_answers is False
    assert report.consumes_uphill_answers is False

    assert report.blocking_flags == []

    print("PASS: v5_25_runtime_freeze_validation_runs_fixed_tree_runtime_proof")
    print(format_objective_agent_v5_25_runtime_freeze_report(report))
    print()


if __name__ == "__main__":
    test_v5_25_runtime_freeze_contract_exists()
    test_v5_25_runtime_module_inventory_lists_one_step_runtime_chain()
    test_v5_25_runtime_freeze_boundary_summary_states_freeze_rules()
    test_v5_25_runtime_freeze_validation_runs_fixed_tree_runtime_proof()