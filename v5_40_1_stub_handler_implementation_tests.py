from __future__ import annotations

from objective_agent_runtime_step import (
    OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_ELIGIBLE,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_LEAF_RESULT,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_EXECUTE_LEAF,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_PAUSE_REPORT,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION,
    make_objective_agent_runtime_step,
)
from objective_agent_v540_stub_handlers import (
    OBJECTIVE_AGENT_V540_EXPECTED_RESULT_REFS_BY_STEP_TYPE,
    OBJECTIVE_AGENT_V540_REQUIRED_STUB_STEP_TYPES,
    OBJECTIVE_AGENT_V540_STUB_HANDLER_STATUS_READY,
    OBJECTIVE_AGENT_V540_STUB_HANDLERS_VERSION,
    export_v540_stub_handler_map,
    get_v540_stub_handler_for_step_type,
    make_v540_stub_handler_catalog,
    validate_v540_stub_handler_catalog,
)


def _make_step(step_type: str):
    return make_objective_agent_runtime_step(
        step_id=f"test_{step_type}",
        step_type=step_type,
        title=f"Test {step_type}",
        rationale="Exercise deterministic V5.40.1 stub handler.",
        status=OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_ELIGIBLE,
        eligible=True,
        eligibility_reason="Test step is explicitly eligible.",
    )


def test_v5_40_1_stub_handler_catalog_passes():
    catalog = make_v540_stub_handler_catalog()
    blockers = validate_v540_stub_handler_catalog(catalog)

    assert catalog.version == OBJECTIVE_AGENT_V540_STUB_HANDLERS_VERSION
    assert catalog.built is True
    assert catalog.status == OBJECTIVE_AGENT_V540_STUB_HANDLER_STATUS_READY
    assert blockers == []


def test_v5_40_1_stub_handler_catalog_contains_all_required_step_types():
    catalog = make_v540_stub_handler_catalog()

    assert catalog.required_step_types == OBJECTIVE_AGENT_V540_REQUIRED_STUB_STEP_TYPES
    assert catalog.handler_count == len(OBJECTIVE_AGENT_V540_REQUIRED_STUB_STEP_TYPES)
    assert catalog.all_required_handlers_present is True
    assert catalog.all_handlers_callable is True

    handler_map = export_v540_stub_handler_map()

    for step_type in OBJECTIVE_AGENT_V540_REQUIRED_STUB_STEP_TYPES:
        assert step_type in handler_map
        assert callable(handler_map[step_type])
        assert get_v540_stub_handler_for_step_type(step_type) is handler_map[step_type]


def test_v5_40_1_stub_handlers_return_expected_result_refs():
    handler_map = export_v540_stub_handler_map()

    for step_type, handler in handler_map.items():
        result = handler(_make_step(step_type))

        assert result.succeeded is True
        assert result.handler_id == f"v5_40_1_stub_handler_{step_type}"
        assert (
            result.result_ref
            == OBJECTIVE_AGENT_V540_EXPECTED_RESULT_REFS_BY_STEP_TYPE[step_type]
        )
        assert result.called_live_provider is False
        assert result.created_runtime_tasks is False
        assert result.mutated_runtime_topology is False
        assert result.mutated_objective_tree_structure is False
        assert result.started_recursive_execution is False
        assert result.routed_or_controlled_judgment is False
        assert result.blocking_flags == []
        assert result.metadata["deterministic_stub"] is True
        assert result.metadata["phase2_opened"] is False


def test_v5_40_1_stub_handlers_expose_expected_mutation_flags():
    handler_map = export_v540_stub_handler_map()

    route_result = handler_map[OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION](
        _make_step(OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION)
    )
    answer_result = handler_map[
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION
    ](
        _make_step(OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION)
    )
    consume_result = handler_map[
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER
    ](
        _make_step(OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER)
    )
    execute_leaf_result = handler_map[OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_EXECUTE_LEAF](
        _make_step(OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_EXECUTE_LEAF)
    )
    consume_leaf_result = handler_map[
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_LEAF_RESULT
    ](
        _make_step(OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_LEAF_RESULT)
    )
    pause_result = handler_map[OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_PAUSE_REPORT](
        _make_step(OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_PAUSE_REPORT)
    )

    assert route_result.mutated_agent_registry is True
    assert route_result.mutated_workflow is False
    assert route_result.mutated_node_metadata is True

    assert answer_result.mutated_agent_registry is True
    assert answer_result.mutated_node_metadata is True

    assert consume_result.mutated_agent_registry is True
    assert consume_result.mutated_node_metadata is True

    assert execute_leaf_result.mutated_leaf_registry is True
    assert consume_leaf_result.mutated_agent_registry is True
    assert consume_leaf_result.mutated_leaf_registry is True

    assert pause_result.mutated_agent_registry is False
    assert pause_result.mutated_leaf_registry is False
    assert pause_result.mutated_workflow is False
    assert pause_result.mutated_node_metadata is False


def test_v5_40_1_stub_handlers_block_wrong_step_type():
    handler = get_v540_stub_handler_for_step_type(
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION
    )

    result = handler(_make_step(OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION))

    assert result.succeeded is False
    assert result.result_ref == "child_question_route_execution_result"
    assert result.blocking_flags == [
        "v540_stub_handler_step_type_mismatch:answer_child_question"
    ]
    assert result.called_live_provider is False
    assert result.mutated_runtime_topology is False
    assert result.mutated_objective_tree_structure is False


def test_v5_40_1_stub_handler_catalog_is_not_registry_or_flow():
    catalog = make_v540_stub_handler_catalog()

    assert catalog.implements_stub_handlers is True
    assert catalog.registry_population_is_later_step is True
    assert catalog.full_backbone_flow_is_later_step is True
    assert catalog.smoke_all_integration_is_later_step is True

    assert catalog.registers_handlers is False
    assert catalog.scans_runtime_state is False
    assert catalog.plans_step is False
    assert catalog.executes_runtime_step is False
    assert catalog.runs_runtime_loop is False
    assert catalog.creates_runtime_tasks is False
    assert catalog.mutates_runtime_topology is False
    assert catalog.mutates_objective_tree_structure is False
    assert catalog.recursive_execution_started is False
    assert catalog.calls_live_provider is False
    assert catalog.routes_or_controls_judgment is False
    assert catalog.organic_growth_enabled is False


def run_all_tests():
    tests = [
        test_v5_40_1_stub_handler_catalog_passes,
        test_v5_40_1_stub_handler_catalog_contains_all_required_step_types,
        test_v5_40_1_stub_handlers_return_expected_result_refs,
        test_v5_40_1_stub_handlers_expose_expected_mutation_flags,
        test_v5_40_1_stub_handlers_block_wrong_step_type,
        test_v5_40_1_stub_handler_catalog_is_not_registry_or_flow,
    ]

    for test in tests:
        test()
        print(f"PASS: {test.__name__}")

    print("PASS: V5.40.1 deterministic backbone stub handlers")


if __name__ == "__main__":
    run_all_tests()