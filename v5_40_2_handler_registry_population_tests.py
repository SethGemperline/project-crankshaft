from __future__ import annotations

from objective_agent_runtime_handler_registry import (
    OBJECTIVE_AGENT_RUNTIME_HANDLER_REGISTRY_STATUS_READY,
    export_executor_step_handler_map,
    get_runtime_step_handler,
    validate_runtime_handler_registry,
)
from objective_agent_runtime_step import (
    OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_ELIGIBLE,
    make_objective_agent_runtime_step,
)
from objective_agent_v540_handler_registry import (
    OBJECTIVE_AGENT_V540_HANDLER_REGISTRY_ID,
    OBJECTIVE_AGENT_V540_HANDLER_REGISTRY_STATUS_READY,
    OBJECTIVE_AGENT_V540_HANDLER_REGISTRY_VERSION,
    build_v540_handler_registry_population_report,
    make_v540_stub_handler_registry,
    validate_v540_handler_registry_population_report,
)
from objective_agent_v540_stub_handlers import (
    OBJECTIVE_AGENT_V540_EXPECTED_RESULT_REFS_BY_STEP_TYPE,
    OBJECTIVE_AGENT_V540_REQUIRED_STUB_STEP_TYPES,
)


def _make_step(step_type: str):
    return make_objective_agent_runtime_step(
        step_id=f"v5_40_2_test_{step_type}",
        step_type=step_type,
        title=f"V5.40.2 test {step_type}",
        rationale="Verify registered V5.40.2 handler remains callable.",
        status=OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_ELIGIBLE,
        eligible=True,
        eligibility_reason="V5.40.2 registry population test step.",
    )


def test_v5_40_2_handler_registry_population_report_passes():
    report = build_v540_handler_registry_population_report()
    blockers = validate_v540_handler_registry_population_report(report)

    assert report.version == OBJECTIVE_AGENT_V540_HANDLER_REGISTRY_VERSION
    assert report.built is True
    assert report.status == OBJECTIVE_AGENT_V540_HANDLER_REGISTRY_STATUS_READY
    assert blockers == []


def test_v5_40_2_registry_factory_builds_valid_runtime_registry():
    registry = make_v540_stub_handler_registry()
    blockers = validate_runtime_handler_registry(registry)

    assert registry.registry_id == OBJECTIVE_AGENT_V540_HANDLER_REGISTRY_ID
    assert registry.status == OBJECTIVE_AGENT_RUNTIME_HANDLER_REGISTRY_STATUS_READY
    assert registry.required_step_types == OBJECTIVE_AGENT_V540_REQUIRED_STUB_STEP_TYPES
    assert blockers == []


def test_v5_40_2_registry_registers_all_required_stub_handlers():
    registry = make_v540_stub_handler_registry()

    assert len(registry.registrations_by_step_type) == len(
        OBJECTIVE_AGENT_V540_REQUIRED_STUB_STEP_TYPES
    )

    for step_type in OBJECTIVE_AGENT_V540_REQUIRED_STUB_STEP_TYPES:
        assert step_type in registry.registrations_by_step_type

        registration = registry.registrations_by_step_type[step_type]

        assert registration.enabled is True
        assert registration.requires_explicit_handler is True
        assert callable(registration.handler)
        assert registration.expected_result_ref == (
            OBJECTIVE_AGENT_V540_EXPECTED_RESULT_REFS_BY_STEP_TYPE[step_type]
        )
        assert registration.may_create_runtime_tasks is False
        assert registration.may_mutate_runtime_topology is False
        assert registration.may_mutate_objective_tree_structure is False
        assert registration.may_start_recursive_execution is False
        assert registration.may_call_live_provider is False
        assert registration.may_route_or_control_judgment is False
        assert registration.may_enable_organic_growth is False


def test_v5_40_2_registry_lookup_returns_callable_handlers():
    registry = make_v540_stub_handler_registry()

    for step_type in OBJECTIVE_AGENT_V540_REQUIRED_STUB_STEP_TYPES:
        handler = get_runtime_step_handler(
            registry=registry,
            step_type=step_type,
        )

        assert callable(handler)

        result = handler(_make_step(step_type))

        assert result.succeeded is True
        assert result.result_ref == (
            OBJECTIVE_AGENT_V540_EXPECTED_RESULT_REFS_BY_STEP_TYPE[step_type]
        )
        assert result.called_live_provider is False
        assert result.created_runtime_tasks is False
        assert result.mutated_runtime_topology is False
        assert result.mutated_objective_tree_structure is False
        assert result.started_recursive_execution is False
        assert result.routed_or_controlled_judgment is False


def test_v5_40_2_registry_exports_executor_handler_map():
    registry = make_v540_stub_handler_registry()
    handler_map = export_executor_step_handler_map(registry=registry)

    assert len(handler_map) == len(OBJECTIVE_AGENT_V540_REQUIRED_STUB_STEP_TYPES)

    for step_type in OBJECTIVE_AGENT_V540_REQUIRED_STUB_STEP_TYPES:
        assert step_type in handler_map
        assert callable(handler_map[step_type])


def test_v5_40_2_population_report_confirms_required_counts_and_flags():
    report = build_v540_handler_registry_population_report()

    assert report.source_stub_catalog_valid is True
    assert report.registry_valid is True

    assert report.required_handler_count == len(
        OBJECTIVE_AGENT_V540_REQUIRED_STUB_STEP_TYPES
    )
    assert report.registered_handler_count == len(
        OBJECTIVE_AGENT_V540_REQUIRED_STUB_STEP_TYPES
    )
    assert report.exported_handler_map_count == len(
        OBJECTIVE_AGENT_V540_REQUIRED_STUB_STEP_TYPES
    )

    assert report.all_required_handlers_registered is True
    assert report.all_required_handlers_callable is True
    assert report.all_expected_result_refs_match is True
    assert report.registry_exports_executor_handler_map is True


def test_v5_40_2_population_report_is_registry_only():
    report = build_v540_handler_registry_population_report()

    assert report.populates_v540_handler_registry is True
    assert report.uses_parallel_v540_registry_factory is True
    assert report.validates_registry_with_zero_blockers is True
    assert report.exports_executor_handler_map is True
    assert report.stub_handler_implementation_was_prior_step is True
    assert report.full_backbone_flow_is_later_step is True
    assert report.smoke_all_signoff_is_later_step is True

    assert report.executes_runtime_step is False
    assert report.calls_one_step_executor is False
    assert report.scans_runtime_state is False
    assert report.plans_step is False
    assert report.traces_step is False
    assert report.runs_runtime_loop is False
    assert report.creates_runtime_tasks is False
    assert report.mutates_runtime_topology is False
    assert report.mutates_objective_tree_structure is False
    assert report.recursive_execution_started is False
    assert report.calls_live_provider is False
    assert report.routes_or_controls_judgment is False
    assert report.organic_growth_enabled is False


def test_v5_40_2_population_report_points_to_5_40_3_next():
    report = build_v540_handler_registry_population_report()

    assert report.metadata["next_milestone"] == (
        "V5.40.3 full backbone chain stub flow"
    )
    assert report.metadata["parallel_registry_factory"] is True
    assert report.metadata["phase2_opened"] is False


def run_all_tests():
    tests = [
        test_v5_40_2_handler_registry_population_report_passes,
        test_v5_40_2_registry_factory_builds_valid_runtime_registry,
        test_v5_40_2_registry_registers_all_required_stub_handlers,
        test_v5_40_2_registry_lookup_returns_callable_handlers,
        test_v5_40_2_registry_exports_executor_handler_map,
        test_v5_40_2_population_report_confirms_required_counts_and_flags,
        test_v5_40_2_population_report_is_registry_only,
        test_v5_40_2_population_report_points_to_5_40_3_next,
    ]

    for test in tests:
        test()
        print(f"PASS: {test.__name__}")

    print("PASS: V5.40.2 handler registry population")


if __name__ == "__main__":
    run_all_tests()