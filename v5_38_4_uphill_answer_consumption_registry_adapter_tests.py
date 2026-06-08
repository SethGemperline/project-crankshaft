from __future__ import annotations

from objective_agent_runtime_handler_registry import (
    OBJECTIVE_AGENT_RUNTIME_HANDLER_REGISTRY_STATUS_READY,
    export_executor_step_handler_map,
    get_runtime_step_handler,
    validate_runtime_handler_registry,
)
from objective_agent_runtime_step import (
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_UPHILL_ANSWER,
)
from objective_agent_uphill_answer_consumption import (
    DEFAULT_UPHILL_ANSWER_CONSUMPTION_CONTRACT_HOLDER_KEY,
    DEFAULT_UPHILL_ANSWER_CONSUMPTION_RESULT_HOLDER_KEY,
    DEFAULT_UPHILL_ANSWER_PARENT_CONSUMPTION_RECORD_HOLDER_KEY,
    OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_HANDLER_ID,
)
from objective_agent_uphill_answer_consumption_registry_adapter import (
    OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_REGISTRY_ADAPTER_STATUS_READY,
    OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_REGISTRY_ADAPTER_VERSION,
    OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_REGISTRY_ID,
    build_uphill_answer_consumption_registry_adapter_report,
    make_uphill_answer_consumption_handler_registry,
    validate_uphill_answer_consumption_registry_adapter_report,
)


def test_v5_38_4_registry_adapter_report_passes():
    report = build_uphill_answer_consumption_registry_adapter_report()
    validation = validate_uphill_answer_consumption_registry_adapter_report(report)

    assert report.version == (
        OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_REGISTRY_ADAPTER_VERSION
    )
    assert report.built is True
    assert report.status == (
        OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_REGISTRY_ADAPTER_STATUS_READY
    )
    assert validation.is_valid is True
    assert validation.blocking_flags == []


def test_v5_38_4_registry_adapter_registers_consume_uphill_handler():
    holder = {}

    registry = make_uphill_answer_consumption_handler_registry(holder=holder)
    blockers = validate_runtime_handler_registry(registry)

    assert blockers == []
    assert registry.registry_id == OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_REGISTRY_ID
    assert registry.status == OBJECTIVE_AGENT_RUNTIME_HANDLER_REGISTRY_STATUS_READY

    registration = registry.registrations_by_step_type[
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_UPHILL_ANSWER
    ]

    assert registration.handler_id == OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_HANDLER_ID
    assert callable(registration.handler)
    assert registration.expected_result_ref == (
        DEFAULT_UPHILL_ANSWER_CONSUMPTION_RESULT_HOLDER_KEY
    )


def test_v5_38_4_registry_adapter_exports_executor_handler_map():
    holder = {}

    registry = make_uphill_answer_consumption_handler_registry(holder=holder)

    lookup_handler = get_runtime_step_handler(
        registry=registry,
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_UPHILL_ANSWER,
    )
    handler_map = export_executor_step_handler_map(registry=registry)

    assert callable(lookup_handler)
    assert OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_UPHILL_ANSWER in handler_map
    assert callable(handler_map[OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_UPHILL_ANSWER])


def test_v5_38_4_registry_adapter_declares_no_mutation_permissions():
    holder = {}

    registry = make_uphill_answer_consumption_handler_registry(holder=holder)
    registration = registry.registrations_by_step_type[
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_UPHILL_ANSWER
    ]

    assert registration.may_mutate_agent_registry is False
    assert registration.may_mutate_leaf_registry is False
    assert registration.may_mutate_workflow is False
    assert registration.may_mutate_node_metadata is False

    assert registration.may_create_runtime_tasks is False
    assert registration.may_mutate_runtime_topology is False
    assert registration.may_mutate_objective_tree_structure is False
    assert registration.may_start_recursive_execution is False
    assert registration.may_call_live_provider is False
    assert registration.may_route_or_control_judgment is False
    assert registration.may_enable_organic_growth is False


def test_v5_38_4_registry_adapter_report_preserves_holder_keys():
    report = build_uphill_answer_consumption_registry_adapter_report()

    assert report.contract_holder_key == (
        DEFAULT_UPHILL_ANSWER_CONSUMPTION_CONTRACT_HOLDER_KEY
    )
    assert report.result_holder_key == (
        DEFAULT_UPHILL_ANSWER_CONSUMPTION_RESULT_HOLDER_KEY
    )
    assert report.record_holder_key == (
        DEFAULT_UPHILL_ANSWER_PARENT_CONSUMPTION_RECORD_HOLDER_KEY
    )


def test_v5_38_4_registry_adapter_report_is_adapter_only():
    report = build_uphill_answer_consumption_registry_adapter_report()

    assert report.registers_uphill_answer_consumption_handler is True
    assert report.exports_executor_handler_map is True
    assert report.uses_existing_runtime_handler_registry is True
    assert report.requires_explicit_handler is True
    assert report.registry_adapter_only is True

    assert report.executes_runtime_step is False
    assert report.runs_runtime_loop is False
    assert report.consumes_uphill_answer_at_parent is False
    assert report.marks_parent_or_root_complete is False
    assert report.marks_workflow_ready is False


def test_v5_38_4_registry_adapter_does_not_reopen_build_or_lower_boundaries():
    report = build_uphill_answer_consumption_registry_adapter_report()

    assert report.builds_uphill_answer is False
    assert report.creates_uphill_answer_packet is False
    assert report.consumes_child_answers is False
    assert report.completes_child_question_prerequisites is False
    assert report.rolls_prerequisite_readiness is False


def test_v5_38_4_registry_adapter_preserves_protected_boundaries():
    report = build_uphill_answer_consumption_registry_adapter_report()

    assert report.mutates_agent_registry is False
    assert report.mutates_workflow is False
    assert report.mutates_node_metadata is False
    assert report.creates_runtime_tasks is False
    assert report.mutates_runtime_topology is False
    assert report.mutates_objective_tree_structure is False
    assert report.recursive_execution_started is False
    assert report.calls_live_provider is False
    assert report.routes_or_controls_judgment is False
    assert report.organic_growth_enabled is False


def test_v5_38_4_registry_adapter_points_to_executor_proof_next():
    report = build_uphill_answer_consumption_registry_adapter_report()

    assert report.metadata["next_milestone"] == (
        "V5.38.5 uphill answer consumption executor proof"
    )


def run_all_tests():
    tests = [
        test_v5_38_4_registry_adapter_report_passes,
        test_v5_38_4_registry_adapter_registers_consume_uphill_handler,
        test_v5_38_4_registry_adapter_exports_executor_handler_map,
        test_v5_38_4_registry_adapter_declares_no_mutation_permissions,
        test_v5_38_4_registry_adapter_report_preserves_holder_keys,
        test_v5_38_4_registry_adapter_report_is_adapter_only,
        test_v5_38_4_registry_adapter_does_not_reopen_build_or_lower_boundaries,
        test_v5_38_4_registry_adapter_preserves_protected_boundaries,
        test_v5_38_4_registry_adapter_points_to_executor_proof_next,
    ]

    for test in tests:
        test()
        print(f"PASS: {test.__name__}")

    print("PASS: V5.38.4 uphill answer consumption registry adapter")


if __name__ == "__main__":
    run_all_tests()