from __future__ import annotations

import inspect

from objective_agent_runtime_step import (
    OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_BLOCKED,
    OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_CANDIDATE,
    OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_ELIGIBLE,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_UPHILL,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COHERENCE_REVIEW,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COMPLETE_CHILD_QUESTION_PREREQUISITE,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COMPOUND_ARTIFACT,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_COHERENCE_REVIEW,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_COMPOUND_ARTIFACT,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_LEAF_RESULT,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_UPHILL_ANSWER,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_EXECUTE_LEAF,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_PAUSE_REPORT,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_REALIZE_LEAF_NEED,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROLL_PREREQUISITE_READINESS,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_SEED_CHECK,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_SURFACE_MISSING_OWNER,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPES,
    OBJECTIVE_AGENT_RUNTIME_STEP_VERSION,
    OBJECTIVE_AGENT_RUNTIME_STOP_BEHAVIOR_PAUSE_AFTER_STEP,
    format_objective_agent_runtime_step,
    make_objective_agent_runtime_step,
    make_runtime_step_boundary,
    make_runtime_step_expected_mutation,
    make_runtime_step_ref,
    objective_agent_runtime_step_boundary_summary,
    validate_objective_agent_runtime_step,
)


# ============================================================
# PROJECT CRANKSHAFT V5.25.1 / V5.71.1
# RUNTIME STEP CONTRACT TESTS
# ============================================================
#
# What this test proves:
# - The runtime conductor now has a shared RuntimeStep contract.
# - A runtime step can represent exactly one bounded action.
# - The contract can represent expected refs, expected mutation, eligibility,
#   priority, stop behavior, and safety boundaries.
# - V5.68 compound artifact step types and V5.71 coherence review step types
#   are registered in the shared runtime step type list.
#
# Boundary:
# - No scanner.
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


def test_runtime_step_contract_exists() -> None:
    import objective_agent_runtime_step

    source = inspect.getsource(objective_agent_runtime_step)

    assert OBJECTIVE_AGENT_RUNTIME_STEP_VERSION == "v5_25_1_runtime_step_contract"
    assert "class ObjectiveAgentRuntimeStepRef" in source
    assert "class ObjectiveAgentRuntimeStepBoundary" in source
    assert "class ObjectiveAgentRuntimeStepExpectedMutation" in source
    assert "class ObjectiveAgentRuntimeStep" in source
    assert "class ObjectiveAgentRuntimeStepValidationResult" in source
    assert "def make_runtime_step_ref" in source
    assert "def make_runtime_step_expected_mutation" in source
    assert "def make_runtime_step_boundary" in source
    assert "def make_objective_agent_runtime_step" in source
    assert "def validate_objective_agent_runtime_step" in source
    assert "def format_objective_agent_runtime_step" in source
    assert "def objective_agent_runtime_step_boundary_summary" in source

    print("PASS: runtime_step_contract_exists")
    print()


def test_runtime_step_types_cover_v5_25_candidate_actions() -> None:
    expected_step_types = {
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION,
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION,
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER,
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COMPLETE_CHILD_QUESTION_PREREQUISITE,
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_REALIZE_LEAF_NEED,
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_EXECUTE_LEAF,
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_LEAF_RESULT,
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_SEED_CHECK,
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COMPOUND_ARTIFACT,
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_COMPOUND_ARTIFACT,
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COHERENCE_REVIEW,
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_COHERENCE_REVIEW,
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROLL_PREREQUISITE_READINESS,
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_UPHILL,
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_UPHILL_ANSWER,
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_SURFACE_MISSING_OWNER,
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_PAUSE_REPORT,
    }

    assert set(OBJECTIVE_AGENT_RUNTIME_STEP_TYPES) == expected_step_types
    assert len(OBJECTIVE_AGENT_RUNTIME_STEP_TYPES) == 17

    print("PASS: runtime_step_types_cover_v5_25_candidate_actions")
    print()


def test_runtime_step_boundary_summary_states_contract_only_rules() -> None:
    summary = objective_agent_runtime_step_boundary_summary()
    text = "\n".join(summary)

    assert "deterministic runtime step contract" in text
    assert "exactly one bounded executable action" in text
    assert "source refs, target refs, prerequisite refs, workflow refs" in text
    assert "expected mutation" in text
    assert "eligibility" in text
    assert "priority" in text
    assert "stop behavior" in text
    assert "does not scan runtime state" in text
    assert "does not choose the next step" in text
    assert "does not execute any step" in text
    assert "does not run a loop" in text
    assert "does not route child questions" in text
    assert "does not answer child questions" in text
    assert "does not consume child answers" in text
    assert "does not create, execute, or consume leaf work" in text
    assert "does not roll prerequisite readiness" in text
    assert "does not build or consume uphill answers" in text
    assert "does not create RuntimeTasks" in text
    assert "does not mutate RuntimeTopology" in text
    assert "does not mutate ObjectiveTree structure" in text
    assert "No live AI/provider call" in text
    assert "No Artificial Judgment" in text

    print("PASS: runtime_step_boundary_summary_states_contract_only_rules")
    print()


def test_runtime_step_can_represent_child_answer_consumption_candidate() -> None:
    step = make_objective_agent_runtime_step(
        step_id="v5_25_1_consume_child_answer_step",
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER,
        status=OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_ELIGIBLE,
        title="Consume child answer packet",
        rationale=(
            "Character System has built child answer packets from immediate "
            "children that are ready to consume."
        ),
        source_refs=[
            make_runtime_step_ref(
                ref_type="child_answer_runtime_result",
                ref_id="v5_24_4_child_answer_packet_runtime",
                label="Built child answer packets",
            )
        ],
        target_refs=[
            make_runtime_step_ref(
                ref_type="objective_agent",
                ref_id="objective_agent_character_system",
                label="Character System",
                role="asking_node",
            )
        ],
        prerequisite_refs=[
            make_runtime_step_ref(
                ref_type="prerequisite",
                ref_id="prereq_child_question_protagonist",
                label="Protagonist answer prerequisite",
            )
        ],
        workflow_refs=[
            make_runtime_step_ref(
                ref_type="workflow",
                ref_id="workflow_character_system_question",
                label="Character System workflow",
            )
        ],
        expected_mutation=make_runtime_step_expected_mutation(
            mutation_kind="consume_child_answer",
            mutation_summary=(
                "Consume child answer packet at asking node and mark child "
                "answer packet consumed."
            ),
            expected_registry_change="asking node and child agent states update",
            expected_workflow_change="none until prerequisite completion rollup",
            expected_result_ref="child_answer_consumption_result",
            expected_completion_signal="prerequisite_ids_ready_for_completion",
        ),
        boundary=make_runtime_step_boundary(
            may_mutate_agent_registry=True,
            may_mutate_node_metadata=True,
            may_create_runtime_tasks=False,
            may_mutate_runtime_topology=False,
            may_mutate_objective_tree_structure=False,
            may_start_recursive_execution=False,
            may_call_live_provider=False,
            may_route_or_control_judgment=False,
        ),
        eligible=True,
        eligibility_reason="A child answer packet exists and is not consumed.",
        priority=40,
        stop_behavior=OBJECTIVE_AGENT_RUNTIME_STOP_BEHAVIOR_PAUSE_AFTER_STEP,
        pause_after_step=True,
        scanner_id="v5_25_1_test_scanner",
        created_at="2026-06-06T09:00:00+00:00",
    )

    validation = validate_objective_agent_runtime_step(step)

    assert validation.is_valid is True
    assert validation.blocking_flags == []

    assert step.version == OBJECTIVE_AGENT_RUNTIME_STEP_VERSION
    assert step.step_id == "v5_25_1_consume_child_answer_step"
    assert step.step_type == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER
    assert step.status == OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_ELIGIBLE
    assert step.eligible is True
    assert step.priority == 40
    assert step.pause_after_step is True
    assert step.stop_behavior == OBJECTIVE_AGENT_RUNTIME_STOP_BEHAVIOR_PAUSE_AFTER_STEP

    assert len(step.source_refs) == 1
    assert len(step.target_refs) == 1
    assert len(step.prerequisite_refs) == 1
    assert len(step.workflow_refs) == 1

    assert step.expected_mutation is not None
    assert step.expected_mutation.mutation_kind == "consume_child_answer"
    assert step.expected_mutation.expected_completion_signal == (
        "prerequisite_ids_ready_for_completion"
    )

    assert step.boundary.may_mutate_agent_registry is True
    assert step.boundary.may_mutate_node_metadata is True
    assert step.boundary.may_create_runtime_tasks is False
    assert step.boundary.may_mutate_runtime_topology is False
    assert step.boundary.may_mutate_objective_tree_structure is False
    assert step.boundary.may_start_recursive_execution is False
    assert step.boundary.may_call_live_provider is False
    assert step.boundary.may_route_or_control_judgment is False
    assert step.boundary.executes_exactly_one_bounded_action is True
    assert step.boundary.requires_explicit_loop_budget is True
    assert step.boundary.requires_trace_record is True

    print("PASS: runtime_step_can_represent_child_answer_consumption_candidate")
    print(format_objective_agent_runtime_step(step))
    print()


def test_runtime_step_can_represent_pause_report_without_mutation() -> None:
    step = make_objective_agent_runtime_step(
        step_id="v5_25_1_pause_report_step",
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_PAUSE_REPORT,
        status=OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_BLOCKED,
        title="Pause runtime",
        rationale="No eligible runtime action exists.",
        expected_mutation=make_runtime_step_expected_mutation(
            mutation_kind="none",
            mutation_summary="Report no eligible action and pause.",
        ),
        boundary=make_runtime_step_boundary(
            may_mutate_agent_registry=False,
            may_mutate_leaf_registry=False,
            may_mutate_workflow=False,
            may_mutate_node_metadata=False,
        ),
        eligible=False,
        eligibility_reason="No eligible runtime action exists.",
        priority=0,
        pause_after_step=True,
        blocking_flags=["no_eligible_runtime_step"],
    )

    validation = validate_objective_agent_runtime_step(step)

    assert validation.is_valid is True
    assert step.step_type == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_PAUSE_REPORT
    assert step.eligible is False
    assert step.pause_after_step is True
    assert step.boundary.may_mutate_agent_registry is False
    assert step.boundary.may_mutate_workflow is False
    assert step.boundary.may_create_runtime_tasks is False
    assert step.blocking_flags == ["no_eligible_runtime_step"]

    print("PASS: runtime_step_can_represent_pause_report_without_mutation")
    print()


def test_runtime_step_validation_blocks_unknown_step_type() -> None:
    step = make_objective_agent_runtime_step(
        step_id="v5_25_1_unknown_step",
        step_type="invented_runtime_step",
        title="Unknown step",
        rationale="This should not validate.",
    )

    validation = validate_objective_agent_runtime_step(step)

    assert validation.is_valid is False
    assert "unknown_step_type:invented_runtime_step" in validation.blocking_flags

    print("PASS: runtime_step_validation_blocks_unknown_step_type")
    print()


def test_runtime_step_validation_blocks_protected_boundary_violations() -> None:
    step = make_objective_agent_runtime_step(
        step_id="v5_25_1_bad_boundary_step",
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION,
        title="Bad boundary step",
        rationale="This step tries to cross protected V5.25.1 boundaries.",
        boundary=make_runtime_step_boundary(
            may_create_runtime_tasks=True,
            may_mutate_runtime_topology=True,
            may_mutate_objective_tree_structure=True,
            may_start_recursive_execution=True,
            may_call_live_provider=True,
            may_route_or_control_judgment=True,
        ),
    )

    validation = validate_objective_agent_runtime_step(step)

    assert validation.is_valid is False
    assert "v5_25_1_runtime_step_may_not_create_runtime_tasks" in validation.blocking_flags
    assert "v5_25_1_runtime_step_may_not_mutate_runtime_topology" in validation.blocking_flags
    assert (
        "v5_25_1_runtime_step_may_not_mutate_objective_tree_structure"
        in validation.blocking_flags
    )
    assert "v5_25_1_runtime_step_may_not_start_recursive_execution" in validation.blocking_flags
    assert "v5_25_1_runtime_step_may_not_call_live_provider" in validation.blocking_flags
    assert "v5_25_1_runtime_step_may_not_route_or_control_judgment" in validation.blocking_flags

    print("PASS: runtime_step_validation_blocks_protected_boundary_violations")
    print()


def test_runtime_step_serializes_to_plain_dict() -> None:
    step = make_objective_agent_runtime_step(
        step_id="v5_25_1_serialization_step",
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_EXECUTE_LEAF,
        status=OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_CANDIDATE,
        title="Execute pending leaf",
        rationale="A pending leaf task may be executable.",
        source_refs=[
            make_runtime_step_ref(
                ref_type="leaf_task",
                ref_id="leaf_task_1",
                label="Leaf task 1",
            )
        ],
        expected_mutation=make_runtime_step_expected_mutation(
            mutation_kind="execute_leaf",
            mutation_summary="Execute one pending leaf task.",
            expected_leaf_registry_change="leaf task status pending -> complete",
        ),
        boundary=make_runtime_step_boundary(
            may_mutate_leaf_registry=True,
            may_mutate_node_metadata=True,
        ),
    )

    payload = step.to_dict()

    assert payload["version"] == OBJECTIVE_AGENT_RUNTIME_STEP_VERSION
    assert payload["step_id"] == "v5_25_1_serialization_step"
    assert payload["step_type"] == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_EXECUTE_LEAF
    assert payload["source_refs"][0]["ref_id"] == "leaf_task_1"
    assert payload["expected_mutation"]["mutation_kind"] == "execute_leaf"
    assert payload["boundary"]["may_mutate_leaf_registry"] is True
    assert payload["boundary"]["may_create_runtime_tasks"] is False

    print("PASS: runtime_step_serializes_to_plain_dict")
    print()


if __name__ == "__main__":
    test_runtime_step_contract_exists()
    test_runtime_step_types_cover_v5_25_candidate_actions()
    test_runtime_step_boundary_summary_states_contract_only_rules()
    test_runtime_step_can_represent_child_answer_consumption_candidate()
    test_runtime_step_can_represent_pause_report_without_mutation()
    test_runtime_step_validation_blocks_unknown_step_type()
    test_runtime_step_validation_blocks_protected_boundary_violations()
    test_runtime_step_serializes_to_plain_dict()