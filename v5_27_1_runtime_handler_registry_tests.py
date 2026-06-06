from __future__ import annotations

import inspect

from objective_agent_runtime_executor import make_runtime_step_handler_result
from objective_agent_runtime_handler_registry import (
    OBJECTIVE_AGENT_RUNTIME_HANDLER_REGISTRY_STATUS_EMPTY,
    OBJECTIVE_AGENT_RUNTIME_HANDLER_REGISTRY_STATUS_READY,
    OBJECTIVE_AGENT_RUNTIME_HANDLER_REGISTRY_VERSION,
    export_executor_step_handler_map,
    format_runtime_handler_registry,
    make_runtime_handler_registration,
    make_runtime_handler_registry,
    make_v5_27_child_answer_chain_handler_registry,
    make_v5_27_child_answer_chain_required_step_types,
    objective_agent_runtime_handler_registry_boundary_summary,
    register_runtime_step_handler,
    register_runtime_step_handler_direct,
    validate_runtime_handler_registration,
    validate_runtime_handler_registry,
)
from objective_agent_runtime_step import (
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COMPLETE_CHILD_QUESTION_PREREQUISITE,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION,
)


# ============================================================
# PROJECT CRANKSHAFT V5.27.1
# RUNTIME HANDLER REGISTRY TESTS
# ============================================================
#
# What this test proves:
# - V5.27 has a deterministic runtime handler registry contract.
# - Handlers can be registered by supported RuntimeStep step_type.
# - The registry can export the executor-compatible step_handlers map.
# - Required V5.27 child-answer-chain handlers can be validated.
#
# Boundary:
# - No scanner.
# - No planner.
# - No executor call.
# - No trace builder.
# - No one-step driver call.
# - No bounded loop runner call.
# - No UI.
# - No live Ollama/provider call.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No recursive execution.
# - No Judgment routing/control.
# - No organic growth.


def dummy_handler(step):
    return make_runtime_step_handler_result(
        handler_id="dummy_handler",
        succeeded=True,
        result_ref="dummy_result",
        result_summary="Dummy handler result.",
    )


def test_runtime_handler_registry_contract_exists() -> None:
    import objective_agent_runtime_handler_registry

    source = inspect.getsource(objective_agent_runtime_handler_registry)

    assert (
        OBJECTIVE_AGENT_RUNTIME_HANDLER_REGISTRY_VERSION
        == "v5_27_1_runtime_handler_registry"
    )
    assert "class ObjectiveAgentRuntimeHandlerRegistration" in source
    assert "class ObjectiveAgentRuntimeHandlerRegistry" in source
    assert "def make_runtime_handler_registration" in source
    assert "def make_runtime_handler_registry" in source
    assert "def register_runtime_step_handler" in source
    assert "def register_runtime_step_handler_direct" in source
    assert "def export_executor_step_handler_map" in source
    assert "def validate_runtime_handler_registration" in source
    assert "def validate_runtime_handler_registry" in source
    assert "def objective_agent_runtime_handler_registry_boundary_summary" in source

    print("PASS: runtime_handler_registry_contract_exists")
    print()


def test_runtime_handler_registry_boundary_summary_states_registry_only_rules() -> None:
    summary = objective_agent_runtime_handler_registry_boundary_summary()
    text = "\n".join(summary)

    assert "deterministic runtime handler registry contract" in text
    assert "registers handlers by supported RuntimeStep step_type" in text
    assert "V5.25 RuntimeStep type list" in text
    assert "V5.27 child-answer chain" in text
    assert "executor-compatible step_handlers map" in text
    assert "does not call registered handlers" in text
    assert "does not scan runtime state" in text
    assert "does not plan a step" in text
    assert "does not execute a step" in text
    assert "does not trace a step" in text
    assert "does not run a loop" in text
    assert "does not call the V5.25 one-step driver" in text
    assert "does not call the V5.26 bounded loop runner" in text
    assert "does not create RuntimeTasks" in text
    assert "does not mutate RuntimeTopology" in text
    assert "does not mutate ObjectiveTree structure" in text
    assert "No live AI/provider call" in text
    assert "No Artificial Judgment" in text
    assert "No organic growth" in text

    print("PASS: runtime_handler_registry_boundary_summary_states_registry_only_rules")
    print()


def test_runtime_handler_registry_registers_and_exports_executor_map() -> None:
    registry = make_runtime_handler_registry(
        registry_id="v5_27_1_test_registry",
    )

    assert registry.status == OBJECTIVE_AGENT_RUNTIME_HANDLER_REGISTRY_STATUS_EMPTY

    registry = register_runtime_step_handler_direct(
        registry=registry,
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION,
        handler_id="route_child_question_handler",
        handler=dummy_handler,
        description="Route planned child questions.",
        expected_result_ref="child_question_route_execution_result",
        may_mutate_agent_registry=True,
        may_mutate_node_metadata=True,
    )

    blockers = validate_runtime_handler_registry(registry)
    handler_map = export_executor_step_handler_map(registry=registry)

    assert blockers == []
    assert registry.status == OBJECTIVE_AGENT_RUNTIME_HANDLER_REGISTRY_STATUS_READY
    assert OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION in handler_map
    assert handler_map[OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION] is dummy_handler
    assert len(handler_map) == 1

    assert registry.exports_executor_handler_map is True
    assert registry.validates_supported_step_types is True
    assert registry.requires_explicit_handlers is True

    assert registry.scans_runtime_state is False
    assert registry.plans_step is False
    assert registry.executes_step is False
    assert registry.traces_step is False
    assert registry.runs_loop is False
    assert registry.calls_one_step_driver is False
    assert registry.calls_bounded_loop_runner is False
    assert registry.creates_runtime_tasks is False
    assert registry.mutates_runtime_topology is False
    assert registry.mutates_objective_tree_structure is False
    assert registry.calls_live_provider is False
    assert registry.judgment_control_enabled is False
    assert registry.organic_growth_enabled is False

    print("PASS: runtime_handler_registry_registers_and_exports_executor_map")
    print(format_runtime_handler_registry(registry))
    print()


def test_runtime_handler_registry_validates_v5_27_child_answer_chain_handlers() -> None:
    registry = make_v5_27_child_answer_chain_handler_registry(
        registry_id="v5_27_1_child_answer_chain_registry",
    )

    required = make_v5_27_child_answer_chain_required_step_types()

    assert required == [
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION,
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER,
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COMPLETE_CHILD_QUESTION_PREREQUISITE,
    ]

    registry = register_runtime_step_handler_direct(
        registry=registry,
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION,
        handler_id="answer_child_question_handler",
        handler=dummy_handler,
        description="Build child answer packets.",
        expected_result_ref="child_answer_packet_runtime_result",
        may_mutate_agent_registry=True,
        may_mutate_node_metadata=True,
    )

    registry = register_runtime_step_handler_direct(
        registry=registry,
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER,
        handler_id="consume_child_answer_handler",
        handler=dummy_handler,
        description="Consume child answer packets at asking node.",
        expected_result_ref="child_answer_consumption_result",
        may_mutate_agent_registry=True,
        may_mutate_node_metadata=True,
    )

    registry = register_runtime_step_handler_direct(
        registry=registry,
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COMPLETE_CHILD_QUESTION_PREREQUISITE,
        handler_id="complete_child_question_prerequisite_handler",
        handler=dummy_handler,
        description="Complete child-question prerequisites after consumed child answers.",
        expected_result_ref="child_question_prerequisite_completion_result",
        may_mutate_workflow=True,
        may_mutate_node_metadata=True,
    )

    blockers = validate_runtime_handler_registry(registry)
    handler_map = export_executor_step_handler_map(registry=registry)

    assert blockers == []
    assert len(handler_map) == 3
    assert set(handler_map.keys()) == set(required)

    print("PASS: runtime_handler_registry_validates_v5_27_child_answer_chain_handlers")
    print()


def test_runtime_handler_registry_blocks_missing_required_handler() -> None:
    registry = make_v5_27_child_answer_chain_handler_registry(
        registry_id="v5_27_1_missing_required_registry",
    )

    registry = register_runtime_step_handler_direct(
        registry=registry,
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION,
        handler_id="answer_child_question_handler",
        handler=dummy_handler,
    )

    blockers = validate_runtime_handler_registry(registry)

    assert (
        "missing_required_runtime_handler:consume_child_answer"
        in blockers
    )
    assert (
        "missing_required_runtime_handler:complete_child_question_prerequisite"
        in blockers
    )

    print("PASS: runtime_handler_registry_blocks_missing_required_handler")
    print()


def test_runtime_handler_registry_blocks_unsupported_or_non_callable_handler() -> None:
    bad_registration = make_runtime_handler_registration(
        step_type="invented_step_type",
        handler_id="bad_handler",
        handler=dummy_handler,
    )

    bad_handler_registration = make_runtime_handler_registration(
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER,
        handler_id="not_callable_handler",
        handler="not callable",  # type: ignore[arg-type]
    )

    unsafe_registration = make_runtime_handler_registration(
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION,
        handler_id="unsafe_handler",
        handler=dummy_handler,
        may_create_runtime_tasks=True,
        may_mutate_runtime_topology=True,
        may_mutate_objective_tree_structure=True,
        may_start_recursive_execution=True,
        may_call_live_provider=True,
        may_route_or_control_judgment=True,
        may_enable_organic_growth=True,
    )

    assert (
        "unsupported_runtime_step_type:invented_step_type"
        in validate_runtime_handler_registration(bad_registration)
    )

    assert (
        "runtime_handler_not_callable:consume_child_answer"
        in validate_runtime_handler_registration(bad_handler_registration)
    )

    unsafe_blockers = validate_runtime_handler_registration(unsafe_registration)

    assert "v5_27_1_handler_may_not_create_runtime_tasks" in unsafe_blockers
    assert "v5_27_1_handler_may_not_mutate_runtime_topology" in unsafe_blockers
    assert "v5_27_1_handler_may_not_mutate_objective_tree_structure" in unsafe_blockers
    assert "v5_27_1_handler_may_not_start_recursive_execution" in unsafe_blockers
    assert "v5_27_1_handler_may_not_call_live_provider" in unsafe_blockers
    assert "v5_27_1_handler_may_not_route_or_control_judgment" in unsafe_blockers
    assert "v5_27_1_handler_may_not_enable_organic_growth" in unsafe_blockers

    print("PASS: runtime_handler_registry_blocks_unsupported_or_non_callable_handler")
    print()


def test_runtime_handler_registry_export_does_not_call_handlers() -> None:
    calls = []

    def counting_handler(step):
        calls.append(step.step_type)

        return make_runtime_step_handler_result(
            handler_id="counting_handler",
            succeeded=True,
            result_ref="counting_result",
            result_summary="Should not be called by registry export.",
        )

    registry = make_runtime_handler_registry(
        registry_id="v5_27_1_no_call_export_registry",
    )

    registry = register_runtime_step_handler_direct(
        registry=registry,
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION,
        handler_id="counting_handler",
        handler=counting_handler,
    )

    handler_map = export_executor_step_handler_map(registry=registry)

    assert OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION in handler_map
    assert calls == []

    print("PASS: runtime_handler_registry_export_does_not_call_handlers")
    print()


def test_runtime_handler_registry_serializes_without_handler_objects() -> None:
    registry = make_runtime_handler_registry(
        registry_id="v5_27_1_serialization_registry",
    )

    registry = register_runtime_step_handler_direct(
        registry=registry,
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION,
        handler_id="route_child_question_handler",
        handler=dummy_handler,
        description="Route planned child questions.",
    )

    payload = registry.to_dict()

    assert payload["version"] == OBJECTIVE_AGENT_RUNTIME_HANDLER_REGISTRY_VERSION
    assert payload["registry_id"] == "v5_27_1_serialization_registry"
    assert payload["registered_handler_count"] == 1
    assert payload["registrations_by_step_type"][
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION
    ]["handler_registered"] is True
    assert "handler" not in payload["registrations_by_step_type"][
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION
    ]
    assert payload["runs_loop"] is False
    assert payload["calls_one_step_driver"] is False
    assert payload["creates_runtime_tasks"] is False
    assert payload["organic_growth_enabled"] is False

    print("PASS: runtime_handler_registry_serializes_without_handler_objects")
    print()


if __name__ == "__main__":
    test_runtime_handler_registry_contract_exists()
    test_runtime_handler_registry_boundary_summary_states_registry_only_rules()
    test_runtime_handler_registry_registers_and_exports_executor_map()
    test_runtime_handler_registry_validates_v5_27_child_answer_chain_handlers()
    test_runtime_handler_registry_blocks_missing_required_handler()
    test_runtime_handler_registry_blocks_unsupported_or_non_callable_handler()
    test_runtime_handler_registry_export_does_not_call_handlers()
    test_runtime_handler_registry_serializes_without_handler_objects()