from __future__ import annotations

import inspect
from types import SimpleNamespace

from objective_agent_runtime_scanner import (
    OBJECTIVE_AGENT_RUNTIME_SCANNER_VERSION,
    OBJECTIVE_AGENT_RUNTIME_SCAN_STATUS_CANDIDATES_FOUND,
    OBJECTIVE_AGENT_RUNTIME_SCAN_STATUS_NO_ELIGIBLE_STEPS,
    format_runtime_eligibility_scan_report,
    objective_agent_runtime_scanner_boundary_summary,
    scan_runtime_eligible_steps,
    validate_runtime_eligibility_scan_report,
)
from objective_agent_runtime_step import (
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_UPHILL,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COMPLETE_CHILD_QUESTION_PREREQUISITE,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_LEAF_RESULT,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_UPHILL_ANSWER,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_EXECUTE_LEAF,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_PAUSE_REPORT,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_REALIZE_LEAF_NEED,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROLL_PREREQUISITE_READINESS,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_SURFACE_MISSING_OWNER,
    OBJECTIVE_AGENT_RUNTIME_STEP_VERSION,
    validate_objective_agent_runtime_step,
)


# ============================================================
# PROJECT CRANKSHAFT V5.25.2
# RUNTIME ELIGIBILITY SCANNER TESTS
# ============================================================
#
# What this test proves:
# - The runtime can scan known artifacts and return eligible RuntimeStep
#   candidates.
# - The scanner uses the V5.25.1 RuntimeStep contract.
# - The scanner does not choose, execute, or loop.
#
# Boundary:
# - No planner.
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


def make_workflow(
    *,
    ready: bool = False,
    complete_count: int = 0,
    required_count: int = 3,
):
    return SimpleNamespace(
        workflow_id="workflow_character_system",
        status="ready_to_answer_uphill" if ready else "pending_prerequisites",
        source_node_id="objective_node_character_system",
        source_node_label="Character System",
        source_agent_id="objective_agent_character_system",
        ready_to_answer_uphill=ready,
        complete_prerequisite_count=complete_count,
        required_prerequisite_count=required_count,
    )


def test_runtime_scanner_contract_exists() -> None:
    import objective_agent_runtime_scanner

    source = inspect.getsource(objective_agent_runtime_scanner)

    assert OBJECTIVE_AGENT_RUNTIME_SCANNER_VERSION == "v5_25_2_runtime_eligibility_scanner"
    assert "class ObjectiveAgentRuntimeEligibilityScanReport" in source
    assert "def scan_runtime_eligible_steps" in source
    assert "def validate_runtime_eligibility_scan_report" in source
    assert "def format_runtime_eligibility_scan_report" in source
    assert "def objective_agent_runtime_scanner_boundary_summary" in source

    print("PASS: runtime_scanner_contract_exists")
    print()


def test_runtime_scanner_boundary_summary_states_scanner_only_rules() -> None:
    summary = objective_agent_runtime_scanner_boundary_summary()
    text = "\n".join(summary)

    assert "scans known runtime artifacts" in text
    assert "RuntimeStep contract" in text
    assert "child-question routing" in text
    assert "child answering" in text
    assert "child answer consumption" in text
    assert "leaf realization" in text
    assert "readiness rollup" in text
    assert "uphill answer" in text
    assert "missing-owner reporting" in text
    assert "does not choose the next step" in text
    assert "does not execute any step" in text
    assert "does not run a loop" in text
    assert "does not create RuntimeTasks" in text
    assert "does not mutate RuntimeTopology" in text
    assert "does not mutate ObjectiveTree structure" in text
    assert "No live AI/provider call" in text
    assert "No Artificial Judgment" in text

    print("PASS: runtime_scanner_boundary_summary_states_scanner_only_rules")
    print()


def test_runtime_scanner_finds_route_child_question_candidate() -> None:
    workflow = make_workflow()

    child_question_plan = SimpleNamespace(
        plan_id="child_question_plan_1",
        planned_question_count=3,
        target_node_id="objective_node_character_system",
        target_node_label="Character System",
    )

    report = scan_runtime_eligible_steps(
        scan_id="v5_25_2_route_scan",
        workflow=workflow,
        child_question_plan=child_question_plan,
    )

    blockers = validate_runtime_eligibility_scan_report(report)

    assert blockers == []
    assert report.scanned is True
    assert report.version == OBJECTIVE_AGENT_RUNTIME_SCANNER_VERSION
    assert report.status == OBJECTIVE_AGENT_RUNTIME_SCAN_STATUS_CANDIDATES_FOUND
    assert report.candidate_step_count == 1
    assert report.eligible_step_count == 1
    assert report.candidate_step_types == [
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION
    ]
    assert "child_question_plan" in report.inspected_artifact_kinds

    step = report.eligible_steps[0]
    validation = validate_objective_agent_runtime_step(step)

    assert validation.is_valid is True
    assert step.version == OBJECTIVE_AGENT_RUNTIME_STEP_VERSION
    assert step.step_type == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION
    assert step.eligible is True
    assert step.priority == 100
    assert step.boundary.may_mutate_agent_registry is True
    assert step.boundary.may_mutate_node_metadata is True
    assert step.boundary.may_create_runtime_tasks is False

    assert report.chooses_next_step is False
    assert report.executes_step is False
    assert report.runs_loop is False
    assert report.routes_child_questions is False
    assert report.mutates_runtime_topology is False
    assert report.mutates_objective_tree_structure is False

    print("PASS: runtime_scanner_finds_route_child_question_candidate")
    print(format_runtime_eligibility_scan_report(report))
    print()


def test_runtime_scanner_finds_child_question_completion_chain_candidates() -> None:
    workflow = make_workflow()

    answer_context_report = SimpleNamespace(
        report_id="answer_context_report_1",
        built=True,
        answer_context_count=3,
        ready_answer_context_count=3,
        asking_node_id="objective_node_character_system",
        asking_node_label="Character System",
    )

    child_answer_result = SimpleNamespace(
        result_id="child_answer_result_1",
        built=True,
        built_answer_count=3,
        answer_context_count=3,
        asking_node_id="objective_node_character_system",
        asking_node_label="Character System",
    )

    child_answer_consumption_result = SimpleNamespace(
        result_id="child_answer_consumption_1",
        consumed=True,
        consumed_answer_count=3,
        asking_node_id="objective_node_character_system",
        asking_node_label="Character System",
        prerequisite_ids_ready_for_completion=[
            "prereq_child_question_protagonist",
            "prereq_child_question_antagonist",
            "prereq_child_question_supporting_cast",
        ],
    )

    context_scan = scan_runtime_eligible_steps(
        scan_id="v5_25_2_answer_child_scan",
        workflow=workflow,
        answer_context_report=answer_context_report,
    )

    assert context_scan.candidate_step_types == [
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION
    ]

    consume_scan = scan_runtime_eligible_steps(
        scan_id="v5_25_2_consume_child_scan",
        workflow=workflow,
        child_answer_result=child_answer_result,
    )

    assert consume_scan.candidate_step_types == [
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER
    ]

    completion_scan = scan_runtime_eligible_steps(
        scan_id="v5_25_2_complete_child_prereq_scan",
        workflow=workflow,
        child_answer_consumption_result=child_answer_consumption_result,
    )

    assert completion_scan.candidate_step_types == [
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COMPLETE_CHILD_QUESTION_PREREQUISITE
    ]

    for report in [context_scan, consume_scan, completion_scan]:
        assert validate_runtime_eligibility_scan_report(report) == []
        assert report.eligible_step_count == 1
        assert report.executes_step is False
        assert report.runs_loop is False
        assert report.creates_runtime_tasks is False

    print("PASS: runtime_scanner_finds_child_question_completion_chain_candidates")
    print()


def test_runtime_scanner_finds_leaf_candidates() -> None:
    workflow = make_workflow()

    leaf_need_plan = SimpleNamespace(
        plan_id="leaf_need_plan_1",
        planned_leaf_need_count=1,
        target_node_id="objective_node_character_system",
        target_node_label="Character System",
    )

    realize_scan = scan_runtime_eligible_steps(
        scan_id="v5_25_2_realize_leaf_scan",
        workflow=workflow,
        leaf_need_plan=leaf_need_plan,
    )

    execute_scan = scan_runtime_eligible_steps(
        scan_id="v5_25_2_execute_leaf_scan",
        workflow=workflow,
        pending_leaf_task_ids=["leaf_task_1"],
    )

    consume_scan = scan_runtime_eligible_steps(
        scan_id="v5_25_2_consume_leaf_scan",
        workflow=workflow,
        completed_leaf_task_ids=["leaf_task_1"],
    )

    assert realize_scan.candidate_step_types == [
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_REALIZE_LEAF_NEED
    ]
    assert execute_scan.candidate_step_types == [
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_EXECUTE_LEAF
    ]
    assert consume_scan.candidate_step_types == [
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_LEAF_RESULT
    ]

    assert realize_scan.eligible_steps[0].boundary.may_mutate_leaf_registry is True
    assert execute_scan.eligible_steps[0].boundary.may_mutate_leaf_registry is True
    assert consume_scan.eligible_steps[0].boundary.may_mutate_agent_registry is True
    assert consume_scan.eligible_steps[0].boundary.may_mutate_leaf_registry is True

    print("PASS: runtime_scanner_finds_leaf_candidates")
    print()


def test_runtime_scanner_finds_readiness_and_uphill_candidates() -> None:
    ready_workflow = make_workflow(ready=True, complete_count=3, required_count=3)
    complete_not_ready_workflow = make_workflow(
        ready=False,
        complete_count=3,
        required_count=3,
    )

    readiness_scan = scan_runtime_eligible_steps(
        scan_id="v5_25_2_readiness_scan",
        workflow=complete_not_ready_workflow,
    )

    answer_scan = scan_runtime_eligible_steps(
        scan_id="v5_25_2_answer_uphill_scan",
        workflow=ready_workflow,
    )

    ready_answer_result = SimpleNamespace(
        answer_id="ready_answer_1",
        built=True,
    )

    consume_scan = scan_runtime_eligible_steps(
        scan_id="v5_25_2_consume_uphill_scan",
        workflow=ready_workflow,
        ready_answer_result=ready_answer_result,
    )

    assert readiness_scan.candidate_step_types == [
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROLL_PREREQUISITE_READINESS
    ]
    assert answer_scan.candidate_step_types == [
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_UPHILL
    ]
    assert consume_scan.candidate_step_types == [
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_UPHILL_ANSWER
    ]

    for report in [readiness_scan, answer_scan, consume_scan]:
        assert validate_runtime_eligibility_scan_report(report) == []
        assert report.eligible_step_count == 1
        assert report.executes_step is False
        assert report.runs_loop is False
        assert report.creates_runtime_tasks is False
        assert report.builds_uphill_answers is False
        assert report.consumes_uphill_answers is False
        assert report.calls_live_provider is False

    answer_step = answer_scan.eligible_steps[0]

    assert answer_step.step_type == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_UPHILL
    assert answer_step.boundary.may_call_live_provider is False
    assert answer_step.boundary.may_mutate_agent_registry is True
    assert answer_step.boundary.may_mutate_node_metadata is True
    assert answer_step.boundary.may_mutate_workflow is False

    print("PASS: runtime_scanner_finds_readiness_and_uphill_candidates")
    print()

def test_runtime_scanner_finds_missing_owner_candidate() -> None:
    missing_owner = SimpleNamespace(
        record_id="missing_owner_record_1",
        label="Need child node for timeline continuity",
    )

    report = scan_runtime_eligible_steps(
        scan_id="v5_25_2_missing_owner_scan",
        missing_owner_records=[missing_owner],
    )

    assert validate_runtime_eligibility_scan_report(report) == []
    assert report.status == OBJECTIVE_AGENT_RUNTIME_SCAN_STATUS_CANDIDATES_FOUND
    assert report.candidate_step_types == [
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_SURFACE_MISSING_OWNER
    ]
    assert report.eligible_steps[0].eligible is True
    assert report.eligible_steps[0].boundary.may_mutate_objective_tree_structure is False

    print("PASS: runtime_scanner_finds_missing_owner_candidate")
    print()


def test_runtime_scanner_returns_pause_report_when_no_eligible_steps() -> None:
    report = scan_runtime_eligible_steps(
        scan_id="v5_25_2_no_eligible_scan",
    )

    assert validate_runtime_eligibility_scan_report(report) == []
    assert report.status == OBJECTIVE_AGENT_RUNTIME_SCAN_STATUS_NO_ELIGIBLE_STEPS
    assert report.candidate_step_count == 1
    assert report.eligible_step_count == 0
    assert report.pause_step_count == 1
    assert report.candidate_step_types == [
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_PAUSE_REPORT
    ]

    step = report.eligible_steps[0]

    assert step.step_type == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_PAUSE_REPORT
    assert step.eligible is False
    assert "no_eligible_runtime_step" in step.blocking_flags
    assert step.boundary.may_mutate_agent_registry is False
    assert step.boundary.may_create_runtime_tasks is False

    assert report.chooses_next_step is False
    assert report.executes_step is False
    assert report.runs_loop is False
    assert report.calls_live_provider is False
    assert report.judgment_control_enabled is False

    print("PASS: runtime_scanner_returns_pause_report_when_no_eligible_steps")
    print(format_runtime_eligibility_scan_report(report))
    print()


def test_runtime_scanner_can_return_multiple_candidates_without_planning() -> None:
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

    report = scan_runtime_eligible_steps(
        scan_id="v5_25_2_multi_candidate_scan",
        workflow=workflow,
        child_question_plan=child_question_plan,
        leaf_need_plan=leaf_need_plan,
    )

    assert validate_runtime_eligibility_scan_report(report) == []
    assert report.status == OBJECTIVE_AGENT_RUNTIME_SCAN_STATUS_CANDIDATES_FOUND
    assert report.candidate_step_count == 2
    assert report.eligible_step_count == 2
    assert OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION in report.candidate_step_types
    assert OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_REALIZE_LEAF_NEED in report.candidate_step_types

    # Scanner reports candidates only. V5.25.3 planner will choose between them.
    assert report.chooses_next_step is False
    assert report.executes_step is False
    assert report.runs_loop is False

    priorities = [
        step.priority
        for step in report.eligible_steps
    ]

    assert 100 in priorities
    assert 95 in priorities

    print("PASS: runtime_scanner_can_return_multiple_candidates_without_planning")
    print()


if __name__ == "__main__":
    test_runtime_scanner_contract_exists()
    test_runtime_scanner_boundary_summary_states_scanner_only_rules()
    test_runtime_scanner_finds_route_child_question_candidate()
    test_runtime_scanner_finds_child_question_completion_chain_candidates()
    test_runtime_scanner_finds_leaf_candidates()
    test_runtime_scanner_finds_readiness_and_uphill_candidates()
    test_runtime_scanner_finds_missing_owner_candidate()
    test_runtime_scanner_returns_pause_report_when_no_eligible_steps()
    test_runtime_scanner_can_return_multiple_candidates_without_planning()