from __future__ import annotations

import inspect

from objective_agent_v5_26_runtime_loop_freeze import (
    OBJECTIVE_AGENT_V5_26_RUNTIME_LOOP_FREEZE_STATUS_PASSED,
    OBJECTIVE_AGENT_V5_26_RUNTIME_LOOP_FREEZE_VERSION,
    build_objective_agent_v5_26_runtime_loop_module_inventory,
    format_objective_agent_v5_26_runtime_loop_freeze_report,
    objective_agent_v5_26_runtime_loop_freeze_boundary_summary,
    run_objective_agent_v5_26_runtime_loop_freeze_validation,
)
from objective_agent_runtime_loop_contract import (
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_MAX_STEPS_REACHED,
)


# ============================================================
# PROJECT CRANKSHAFT V5.26.6
# RUNTIME BOUNDED LOOP FREEZE TESTS
# ============================================================
#
# What this test proves:
# - V5.26 deterministic bounded runtime loop is frozen.
# - Loop contract, stop evaluator, loop runner, history, and fixed-tree proof
#   are inventoried.
# - Fixed-tree proof executes multiple real backend steps through the loop.
# - The loop remains deterministic, bounded, provider-free, Judgment-free, and
#   organic-growth-free.
#
# Boundary:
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


def test_v5_26_runtime_loop_freeze_contract_exists() -> None:
    import objective_agent_v5_26_runtime_loop_freeze

    source = inspect.getsource(objective_agent_v5_26_runtime_loop_freeze)

    assert (
        OBJECTIVE_AGENT_V5_26_RUNTIME_LOOP_FREEZE_VERSION
        == "v5_26_6_runtime_bounded_loop_freeze"
    )
    assert "class ObjectiveAgentV526RuntimeLoopFreezeModuleRecord" in source
    assert "class ObjectiveAgentV526RuntimeLoopFreezeReport" in source
    assert "def build_objective_agent_v5_26_runtime_loop_module_inventory" in source
    assert "def objective_agent_v5_26_runtime_loop_freeze_boundary_summary" in source
    assert "def run_objective_agent_v5_26_runtime_loop_freeze_validation" in source
    assert "def format_objective_agent_v5_26_runtime_loop_freeze_report" in source

    print("PASS: v5_26_runtime_loop_freeze_contract_exists")
    print()


def test_v5_26_runtime_loop_module_inventory_lists_bounded_loop_chain() -> None:
    inventory = build_objective_agent_v5_26_runtime_loop_module_inventory()

    labels = [record.slice_label for record in inventory]
    modules = [record.module_name for record in inventory]
    versions = [record.version for record in inventory]

    assert len(inventory) == 5
    assert labels == [
        "V5.26.1",
        "V5.26.2",
        "V5.26.3",
        "V5.26.4",
        "V5.26.5",
    ]

    assert "objective_agent_runtime_loop_contract.py" in modules
    assert "objective_agent_runtime_loop_stop.py" in modules
    assert "objective_agent_runtime_loop_runner.py" in modules
    assert "objective_agent_runtime_loop_history.py" in modules
    assert "objective_agent_runtime_fixed_tree_loop_proof.py" in modules

    assert "v5_26_1_runtime_loop_contract" in versions
    assert "v5_26_2_runtime_loop_stop_evaluator" in versions
    assert "v5_26_3_runtime_bounded_loop_runner" in versions
    assert "v5_26_4_runtime_loop_history_report" in versions
    assert "v5_26_5_fixed_tree_runtime_bounded_loop_proof" in versions

    print("PASS: v5_26_runtime_loop_module_inventory_lists_bounded_loop_chain")
    print()


def test_v5_26_runtime_loop_freeze_boundary_summary_states_freeze_rules() -> None:
    summary = objective_agent_v5_26_runtime_loop_freeze_boundary_summary()
    text = "\n".join(summary)

    assert "deterministic bounded runtime loop" in text
    assert "loop contract" in text
    assert "budgets" in text
    assert "stop reasons" in text
    assert "stop evaluator" in text
    assert "bounded loop runner" in text
    assert "runtime history" in text
    assert "fixed-tree proof" in text
    assert "multiple real backend steps" in text
    assert "route planned child questions" in text
    assert "child-question completion targets" in text
    assert "max step budget" in text
    assert "does not introduce provider calls" in text
    assert "does not introduce Artificial Judgment control" in text
    assert "does not enable organic growth" in text
    assert "does not create RuntimeTasks" in text
    assert "does not mutate RuntimeTopology" in text
    assert "does not mutate ObjectiveTree structure" in text
    assert "does not answer child questions" in text
    assert "does not consume child answers" in text
    assert "does not create, execute, or consume leaf work" in text
    assert "does not build or consume uphill answers" in text

    print("PASS: v5_26_runtime_loop_freeze_boundary_summary_states_freeze_rules")
    print()


def test_v5_26_runtime_loop_freeze_validation_runs_fixed_tree_bounded_loop_proof() -> None:
    tree, registry, loop_report, history_report, report = (
        run_objective_agent_v5_26_runtime_loop_freeze_validation(
            report_id="v5_26_6_runtime_bounded_loop_freeze_report"
        )
    )

    assert report.passed is True
    assert report.version == OBJECTIVE_AGENT_V5_26_RUNTIME_LOOP_FREEZE_VERSION
    assert report.status == OBJECTIVE_AGENT_V5_26_RUNTIME_LOOP_FREEZE_STATUS_PASSED
    assert report.report_id == "v5_26_6_runtime_bounded_loop_freeze_report"

    assert report.module_inventory_count == 5
    assert len(report.module_records) == 5

    assert report.has_loop_contract is True
    assert report.has_stop_evaluator is True
    assert report.has_bounded_loop_runner is True
    assert report.has_loop_history_report is True
    assert report.has_fixed_tree_loop_proof is True

    assert report.fixed_tree_loop_proof_passed is True
    assert report.loop_ran is True
    assert report.loop_stop_reason == OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_MAX_STEPS_REACHED
    assert report.attempted_step_count == 2
    assert report.completed_step_count == 2
    assert report.failed_step_count == 0
    assert report.pause_step_count == 0

    assert report.history_built is True
    assert report.history_record_count == 2
    assert report.history_step_types == [
        "route_child_question",
        "complete_child_question_prerequisite",
    ]

    assert report.route_executed is True
    assert report.routed_child_question_count == 3
    assert report.child_pending_question_count == 3
    assert report.completion_contract_built is True
    assert report.completion_target_count == 3

    assert loop_report.ran is True
    assert loop_report.final_stop_reason == OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_MAX_STEPS_REACHED
    assert loop_report.attempted_step_count == 2
    assert loop_report.completed_step_count == 2

    assert history_report.built is True
    assert history_report.total_history_records == 2

    assert report.runs_bounded_loop is True
    assert report.uses_v5_25_one_step_driver is True
    assert report.uses_v5_26_stop_evaluator is True
    assert report.builds_runtime_history is True
    assert report.deterministic_control_only is True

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

    print("PASS: v5_26_runtime_loop_freeze_validation_runs_fixed_tree_bounded_loop_proof")
    print(format_objective_agent_v5_26_runtime_loop_freeze_report(report))
    print()


if __name__ == "__main__":
    test_v5_26_runtime_loop_freeze_contract_exists()
    test_v5_26_runtime_loop_module_inventory_lists_bounded_loop_chain()
    test_v5_26_runtime_loop_freeze_boundary_summary_states_freeze_rules()
    test_v5_26_runtime_loop_freeze_validation_runs_fixed_tree_bounded_loop_proof()