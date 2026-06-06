from __future__ import annotations

import inspect
from types import SimpleNamespace

from objective_agent_runtime_planner import (
    OBJECTIVE_AGENT_RUNTIME_PLANNER_VERSION,
    OBJECTIVE_AGENT_RUNTIME_PLAN_STATUS_BLOCKED,
    OBJECTIVE_AGENT_RUNTIME_PLAN_STATUS_PAUSED,
    OBJECTIVE_AGENT_RUNTIME_PLAN_STATUS_PLANNED,
    format_runtime_step_plan,
    objective_agent_runtime_planner_boundary_summary,
    plan_next_runtime_step,
    validate_runtime_step_plan,
)
from objective_agent_runtime_scanner import (
    scan_runtime_eligible_steps,
)
from objective_agent_runtime_step import (
    OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_PLANNED,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_PAUSE_REPORT,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_REALIZE_LEAF_NEED,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION,
    OBJECTIVE_AGENT_RUNTIME_STEP_VERSION,
    validate_objective_agent_runtime_step,
)


# ============================================================
# PROJECT CRANKSHAFT V5.25.3
# RUNTIME STEP PLANNER TESTS
# ============================================================
#
# What this test proves:
# - The runtime can choose one next step from V5.25.2 eligible candidates.
# - The planner uses deterministic priority ordering.
# - The planner records skipped candidate rationale.
# - The planner does not execute anything.
#
# Boundary:
# - No scanner mutation.
# - No executor.
# - No loop.
# - No UI.
# - No live Ollama/provider call.
# - No child routing/answering/consumption.
# - No leaf creation/execution/consumption.
# - No prerequisite readiness mutation.
# - No uphill answer build/consumption.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No recursive execution.
# - No Judgment routing/control.


def make_workflow():
    return SimpleNamespace(
        workflow_id="workflow_character_system",
        status="pending_prerequisites",
        source_node_id="objective_node_character_system",
        source_node_label="Character System",
        source_agent_id="objective_agent_character_system",
        ready_to_answer_uphill=False,
        complete_prerequisite_count=0,
        required_prerequisite_count=3,
    )


def test_runtime_planner_contract_exists() -> None:
    import objective_agent_runtime_planner

    source = inspect.getsource(objective_agent_runtime_planner)

    assert OBJECTIVE_AGENT_RUNTIME_PLANNER_VERSION == "v5_25_3_runtime_step_planner"
    assert "class ObjectiveAgentRuntimeSkippedStepRecord" in source
    assert "class ObjectiveAgentRuntimeStepPlan" in source
    assert "def plan_next_runtime_step" in source
    assert "def validate_runtime_step_plan" in source
    assert "def format_runtime_step_plan" in source
    assert "def objective_agent_runtime_planner_boundary_summary" in source

    print("PASS: runtime_planner_contract_exists")
    print()


def test_runtime_planner_boundary_summary_states_planner_only_rules() -> None:
    summary = objective_agent_runtime_planner_boundary_summary()
    text = "\n".join(summary)

    assert "plans the next runtime step" in text
    assert "chooses exactly one next step" in text
    assert "deterministic priority ordering" in text
    assert "records skipped candidates" in text
    assert "choose a pause report" in text
    assert "does not scan runtime state" in text
    assert "does not execute any step" in text
    assert "does not run a loop" in text
    assert "does not route child questions" in text
    assert "does not answer child questions" in text
    assert "does not consume child answers" in text
    assert "does not complete prerequisites" in text
    assert "does not create RuntimeTasks" in text
    assert "does not mutate RuntimeTopology" in text
    assert "does not mutate ObjectiveTree structure" in text
    assert "No live AI/provider call" in text
    assert "No Artificial Judgment" in text

    print("PASS: runtime_planner_boundary_summary_states_planner_only_rules")
    print()


def test_runtime_planner_selects_highest_priority_candidate() -> None:
    workflow = make_workflow()

    child_question_plan = SimpleNamespace(
        plan_id="child_question_plan_1",
        planned_question_count=3,
        target_node_id="objective_node_character_system",
        target_node_label="Character System",
    )

    leaf_need_plan = SimpleNamespace(
        plan_id="leaf_need_plan_1",
        planned_leaf_need_count=1,
        target_node_id="objective_node_character_system",
        target_node_label="Character System",
    )

    scan_report = scan_runtime_eligible_steps(
        scan_id="v5_25_3_multi_candidate_scan",
        workflow=workflow,
        child_question_plan=child_question_plan,
        leaf_need_plan=leaf_need_plan,
    )

    assert scan_report.eligible_step_count == 2

    plan = plan_next_runtime_step(
        scan_report=scan_report,
        plan_id="v5_25_3_runtime_step_plan",
    )

    blockers = validate_runtime_step_plan(plan)

    assert blockers == []
    assert plan.version == OBJECTIVE_AGENT_RUNTIME_PLANNER_VERSION
    assert plan.planned is True
    assert plan.status == OBJECTIVE_AGENT_RUNTIME_PLAN_STATUS_PLANNED
    assert plan.plan_id == "v5_25_3_runtime_step_plan"
    assert plan.scan_id == "v5_25_3_multi_candidate_scan"
    assert plan.candidate_step_count == 2
    assert plan.eligible_step_count == 2
    assert plan.skipped_step_count == 1

    assert plan.selected_step is not None
    assert plan.selected_step.version == OBJECTIVE_AGENT_RUNTIME_STEP_VERSION
    assert plan.selected_step.step_type == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION
    assert plan.selected_step.status == OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_PLANNED
    assert plan.selected_step.priority == 100
    assert plan.selected_step.planner_id == "v5_25_3_runtime_step_plan"
    assert plan.selected_step.metadata["planned_by"] == OBJECTIVE_AGENT_RUNTIME_PLANNER_VERSION

    assert plan.selected_step_id == plan.selected_step.step_id
    assert plan.selected_step_type == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION
    assert plan.selected_step_priority == 100

    skipped = plan.skipped_steps[0]

    assert skipped.step_type == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_REALIZE_LEAF_NEED
    assert "higher priority" in skipped.skipped_reason

    assert plan.chooses_next_step is True
    assert plan.scans_runtime_state is False
    assert plan.executes_step is False
    assert plan.runs_loop is False
    assert plan.creates_runtime_tasks is False
    assert plan.mutates_runtime_topology is False
    assert plan.mutates_objective_tree_structure is False
    assert plan.calls_live_provider is False
    assert plan.judgment_control_enabled is False

    step_validation = validate_objective_agent_runtime_step(plan.selected_step)
    assert step_validation.is_valid is True

    print("PASS: runtime_planner_selects_highest_priority_candidate")
    print(format_runtime_step_plan(plan))
    print()


def test_runtime_planner_selects_consume_child_answer_when_only_candidate() -> None:
    workflow = make_workflow()

    child_answer_result = SimpleNamespace(
        result_id="child_answer_result_1",
        built=True,
        built_answer_count=3,
        answer_context_count=3,
        asking_node_id="objective_node_character_system",
        asking_node_label="Character System",
    )

    scan_report = scan_runtime_eligible_steps(
        scan_id="v5_25_3_consume_child_scan",
        workflow=workflow,
        child_answer_result=child_answer_result,
    )

    plan = plan_next_runtime_step(
        scan_report=scan_report,
        plan_id="v5_25_3_consume_child_plan",
    )

    assert validate_runtime_step_plan(plan) == []
    assert plan.planned is True
    assert plan.status == OBJECTIVE_AGENT_RUNTIME_PLAN_STATUS_PLANNED
    assert plan.selected_step is not None
    assert plan.selected_step_type == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER
    assert plan.selected_step.step_type == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER
    assert plan.selected_step.status == OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_PLANNED
    assert plan.skipped_step_count == 0
    assert plan.executes_step is False

    print("PASS: runtime_planner_selects_consume_child_answer_when_only_candidate")
    print()


def test_runtime_planner_selects_pause_when_no_eligible_non_pause_step() -> None:
    scan_report = scan_runtime_eligible_steps(
        scan_id="v5_25_3_no_eligible_scan",
    )

    plan = plan_next_runtime_step(
        scan_report=scan_report,
        plan_id="v5_25_3_pause_plan",
    )

    assert validate_runtime_step_plan(plan) == []
    assert plan.planned is True
    assert plan.status == OBJECTIVE_AGENT_RUNTIME_PLAN_STATUS_PAUSED
    assert plan.selected_step is not None
    assert plan.selected_step_type == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_PAUSE_REPORT
    assert plan.selected_step.step_type == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_PAUSE_REPORT
    assert plan.selected_step.status == OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_PLANNED
    assert plan.selected_step.eligible is False
    assert plan.pause_reason
    assert "No eligible non-pause runtime step" in plan.pause_reason
    assert plan.executes_step is False
    assert plan.runs_loop is False

    print("PASS: runtime_planner_selects_pause_when_no_eligible_non_pause_step")
    print(format_runtime_step_plan(plan))
    print()


def test_runtime_planner_blocks_missing_scan_report() -> None:
    plan = plan_next_runtime_step(
        scan_report=None,
        plan_id="v5_25_3_missing_scan_plan",
    )

    assert plan.planned is False
    assert plan.status == OBJECTIVE_AGENT_RUNTIME_PLAN_STATUS_BLOCKED
    assert plan.selected_step is not None
    assert plan.selected_step.step_type == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_PAUSE_REPORT
    assert "missing_runtime_eligibility_scan_report" in plan.blocking_flags
    assert plan.executes_step is False
    assert plan.runs_loop is False

    print("PASS: runtime_planner_blocks_missing_scan_report")
    print()


def test_runtime_planner_serializes_to_plain_dict() -> None:
    workflow = make_workflow()

    child_question_plan = SimpleNamespace(
        plan_id="child_question_plan_1",
        planned_question_count=3,
        target_node_id="objective_node_character_system",
        target_node_label="Character System",
    )

    scan_report = scan_runtime_eligible_steps(
        scan_id="v5_25_3_serialization_scan",
        workflow=workflow,
        child_question_plan=child_question_plan,
    )

    plan = plan_next_runtime_step(
        scan_report=scan_report,
        plan_id="v5_25_3_serialization_plan",
    )

    payload = plan.to_dict()

    assert payload["version"] == OBJECTIVE_AGENT_RUNTIME_PLANNER_VERSION
    assert payload["plan_id"] == "v5_25_3_serialization_plan"
    assert payload["selected_step"]["step_type"] == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION
    assert payload["selected_step"]["status"] == OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_PLANNED
    assert payload["executes_step"] is False
    assert payload["runs_loop"] is False
    assert payload["creates_runtime_tasks"] is False

    print("PASS: runtime_planner_serializes_to_plain_dict")
    print()


if __name__ == "__main__":
    test_runtime_planner_contract_exists()
    test_runtime_planner_boundary_summary_states_planner_only_rules()
    test_runtime_planner_selects_highest_priority_candidate()
    test_runtime_planner_selects_consume_child_answer_when_only_candidate()
    test_runtime_planner_selects_pause_when_no_eligible_non_pause_step()
    test_runtime_planner_blocks_missing_scan_report()
    test_runtime_planner_serializes_to_plain_dict()