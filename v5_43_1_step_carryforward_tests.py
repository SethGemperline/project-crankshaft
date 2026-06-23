from __future__ import annotations

from crankshaft_runtime_bridge import (
    bootstrap_crankshaft_workflow,
    build_crankshaft_handler_registry,
    run_crankshaft_one_step,
)
from crankshaft_step_carryforward import (
    CARRYFORWARD_INPUT_BY_STEP_TYPE,
    carryforward_input_name_for_step_type,
    make_initial_step_carryforward_state,
    update_step_carryforward_after_bridge_result,
    validate_step_carryforward_state,
)
from crankshaft_trace_registry import make_crankshaft_trace_registry
from objective_agent_registry import make_objective_agent_registry
from objective_agent_runtime_step import (
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION,
)
from objective_tree_demo_templates import build_default_novel_objective_tree_static


def _run_step_with_state(
    *,
    tree,
    registry,
    workflow,
    child_question_plan,
    trace_registry,
    handler_registry,
    state,
):
    result = run_crankshaft_one_step(
        tree=tree,
        registry=registry,
        workflow=workflow,
        child_question_plan=child_question_plan,
        trace_registry=trace_registry,
        handler_registry=handler_registry,
        **state.to_bridge_kwargs(),
    )

    state = update_step_carryforward_after_bridge_result(
        state=state,
        bridge_result=result,
        workflow=workflow,
        child_question_plan=child_question_plan,
    )

    if result.updated_trace_registry is not None:
        trace_registry = result.updated_trace_registry

    if result.updated_registry is not None:
        registry = result.updated_registry

    if state.workflow is not None:
        workflow = state.workflow

    return result, state, registry, workflow, trace_registry


def test_v5_43_1_routing_table_declares_expected_inputs():
    assert CARRYFORWARD_INPUT_BY_STEP_TYPE[
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION
    ] == "child_route_execution_result"

    assert CARRYFORWARD_INPUT_BY_STEP_TYPE[
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION
    ] == "child_answer_result"

    assert CARRYFORWARD_INPUT_BY_STEP_TYPE[
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER
    ] == "child_answer_consumption_result"

    assert carryforward_input_name_for_step_type(
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION
    ) == "child_route_execution_result"


def test_v5_43_1_initial_carryforward_state_validates():
    state = make_initial_step_carryforward_state()
    blockers = validate_step_carryforward_state(state)

    assert blockers == []
    assert state.step_count == 0
    assert state.to_bridge_kwargs() == {}


def test_v5_43_1_route_step_creates_answer_context_carryforward():
    tree = build_default_novel_objective_tree_static()
    registry = make_objective_agent_registry()
    trace_registry = make_crankshaft_trace_registry()
    handler_registry, handler_blockers = build_crankshaft_handler_registry()

    assert handler_blockers == []

    bootstrap = bootstrap_crankshaft_workflow(
        tree=tree,
        registry=registry,
    )
    state = make_initial_step_carryforward_state(workflow=bootstrap.workflow)

    result, state, registry, workflow, trace_registry = _run_step_with_state(
        tree=tree,
        registry=bootstrap.updated_registry,
        workflow=bootstrap.workflow,
        child_question_plan=bootstrap.child_question_plan,
        trace_registry=trace_registry,
        handler_registry=handler_registry,
        state=state,
    )

    assert result.selected_step_type == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION
    assert state.step_count == 1
    assert "child_route_execution_result" in state.artifacts_by_input_name
    assert "answer_context_report" in state.artifacts_by_input_name

    route_result = state.artifacts_by_input_name["child_route_execution_result"]
    answer_context = state.artifacts_by_input_name["answer_context_report"]

    assert route_result.executed is True
    assert answer_context.built is True
    assert answer_context.answer_context_count == 1
    assert answer_context.ready_answer_context_count == 1


def test_v5_43_1_three_repeated_steps_advance_distinct_stages():
    tree = build_default_novel_objective_tree_static()
    registry = make_objective_agent_registry()
    trace_registry = make_crankshaft_trace_registry()
    handler_registry, handler_blockers = build_crankshaft_handler_registry()

    assert handler_blockers == []

    bootstrap = bootstrap_crankshaft_workflow(
        tree=tree,
        registry=registry,
    )
    state = make_initial_step_carryforward_state(workflow=bootstrap.workflow)
    workflow = bootstrap.workflow
    registry = bootstrap.updated_registry

    observed_step_types: list[str] = []

    for _ in range(3):
        result, state, registry, workflow, trace_registry = _run_step_with_state(
            tree=tree,
            registry=registry,
            workflow=workflow,
            child_question_plan=bootstrap.child_question_plan,
            trace_registry=trace_registry,
            handler_registry=handler_registry,
            state=state,
        )

        assert result.ran is True, result.blocking_flags
        assert not result.blocking_flags
        observed_step_types.append(result.selected_step_type)

    assert observed_step_types == [
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION,
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION,
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER,
    ]

    assert state.step_count == 3
    assert state.last_step_type == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER
    assert "child_answer_consumption_result" in state.artifacts_by_input_name

    consumption = state.artifacts_by_input_name["child_answer_consumption_result"]

    assert consumption.consumed is True
    assert consumption.prerequisite_ids_ready_for_completion


def test_v5_43_1_carryforward_preserves_boundaries():
    state = make_initial_step_carryforward_state()
    blockers = validate_step_carryforward_state(state)

    assert blockers == []
    assert state.calls_runtime_bridge is False
    assert state.scans_runtime_state is False
    assert state.executes_runtime_step is False
    assert state.calls_live_provider is False
    assert state.mutates_runtime_topology is False
    assert state.mutates_objective_tree_structure is False
    assert state.creates_runtime_tasks is False
    assert state.routes_or_controls_judgment is False
    assert state.organic_growth_enabled is False


def run_all_tests():
    tests = [
        test_v5_43_1_routing_table_declares_expected_inputs,
        test_v5_43_1_initial_carryforward_state_validates,
        test_v5_43_1_route_step_creates_answer_context_carryforward,
        test_v5_43_1_three_repeated_steps_advance_distinct_stages,
        test_v5_43_1_carryforward_preserves_boundaries,
    ]

    for test in tests:
        test()
        print(f"PASS: {test.__name__}")

    print("PASS: V5.43.1 step carryforward")


if __name__ == "__main__":
    run_all_tests()