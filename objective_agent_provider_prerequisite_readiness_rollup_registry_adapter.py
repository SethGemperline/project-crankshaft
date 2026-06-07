from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from objective_agent_provider_prerequisite_readiness_rollup_handler import (
    DEFAULT_BIDIRECTIONAL_WORKFLOW_HOLDER_KEY,
    DEFAULT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_CONTRACT_HOLDER_KEY,
    OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_HANDLER_ID,
    DEFAULT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_RESULT_HOLDER_KEY,
    DEFAULT_PROVIDER_UPDATED_WORKFLOW_HOLDER_KEY,
    OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_HANDLER_VERSION,
    make_provider_prerequisite_readiness_rollup_handler,
)
from objective_agent_runtime_handler_registry import (
    OBJECTIVE_AGENT_RUNTIME_HANDLER_REGISTRY_STATUS_READY,
    ObjectiveAgentRuntimeHandlerRegistry,
    export_executor_step_handler_map,
    get_runtime_step_handler,
    make_runtime_handler_registry,
    register_runtime_step_handler_direct,
    validate_runtime_handler_registry,
)
from objective_agent_runtime_step import (
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COMPLETE_CHILD_QUESTION_PREREQUISITE,
)


# ============================================================
# PROJECT CRANKSHAFT V5.36.3
# PROVIDER READINESS ROLLUP REGISTRY ADAPTER
# ============================================================
#
# What this module does:
# - Registers the V5.36.2 provider prerequisite readiness rollup handler
#   in the runtime handler registry.
# - Exports the handler through the executor-compatible handler map.
# - Confirms registry lookup and handler-map export are callable.
#
# Boundary:
# - Registry adapter only.
# - Does not execute runtime steps.
# - Does not run a runtime loop.
# - Does not consume child answers.
# - Does not complete child-question prerequisites.
# - Does not build uphill answers.
# - Does not consume uphill answers.
# - Does not mark workflow ready.
# - Does not mutate ObjectiveAgent registry/state.
# - May authorize workflow mutation for the registered handler.
# - Does not mutate node metadata.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not mutate ObjectiveTree structure.
# - Does not recursively execute.
# - Does not call live Ollama/provider.
# - Does not route or control Artificial Judgment.
# - Does not enable organic growth.


OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_REGISTRY_ADAPTER_VERSION = (
    "v5_36_3_provider_prerequisite_readiness_rollup_registry_adapter"
)

OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_REGISTRY_ADAPTER_KIND = (
    "objective_agent_provider_prerequisite_readiness_rollup_registry_adapter"
)

OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_REGISTRY_ADAPTER_STATUS_READY = (
    "provider_prerequisite_readiness_rollup_registry_adapter_ready"
)
OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_REGISTRY_ADAPTER_STATUS_BLOCKED = (
    "provider_prerequisite_readiness_rollup_registry_adapter_blocked"
)

OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_REGISTRY_ID = (
    "v5_36_3_provider_readiness_rollup_handler_registry"
)


@dataclass(frozen=True)
class ObjectiveAgentProviderPrerequisiteReadinessRollupRegistryAdapterReport:
    version: str
    built: bool

    report_id: str
    report_kind: str
    status: str

    registry_id: str = ""
    registry_status: str = ""
    registry_valid: bool = False

    registered_step_type: str = ""
    registered_handler_id: str = ""
    expected_result_ref: str = ""

    handler_registered: bool = False
    handler_callable: bool = False
    lookup_handler_callable: bool = False
    exported_handler_map_count: int = 0
    exported_handler_map_contains_step: bool = False
    exported_handler_callable: bool = False

    contract_holder_key: str = ""
    result_holder_key: str = ""
    updated_workflow_holder_key: str = ""
    workflow_holder_key: str = ""

    # V5.36.3 intended behavior.
    registers_readiness_rollup_handler: bool = True
    exports_executor_handler_map: bool = True
    uses_existing_runtime_handler_registry: bool = True
    requires_explicit_handler: bool = True
    registry_adapter_only: bool = True

    # Registration permission flags.
    may_mutate_agent_registry: bool = False
    may_mutate_leaf_registry: bool = False
    may_mutate_workflow: bool = True
    may_mutate_node_metadata: bool = False
    may_create_runtime_tasks: bool = False
    may_mutate_runtime_topology: bool = False
    may_mutate_objective_tree_structure: bool = False
    may_start_recursive_execution: bool = False
    may_call_live_provider: bool = False
    may_route_or_control_judgment: bool = False
    may_enable_organic_growth: bool = False

    # Protected boundaries.
    executes_runtime_step: bool = False
    runs_runtime_loop: bool = False
    consumes_child_answers: bool = False
    completes_child_question_prerequisites: bool = False
    rolls_prerequisite_readiness: bool = False
    builds_uphill_answers: bool = False
    consumes_uphill_answers: bool = False
    marks_workflow_ready: bool = False

    mutates_agent_registry: bool = False
    mutates_workflow: bool = False
    mutates_node_metadata: bool = False
    creates_runtime_tasks: bool = False
    mutates_runtime_topology: bool = False
    mutates_objective_tree_structure: bool = False
    recursive_execution_started: bool = False
    calls_live_provider: bool = False
    routes_or_controls_judgment: bool = False
    organic_growth_enabled: bool = False

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentProviderPrerequisiteReadinessRollupRegistryAdapterValidation:
    version: str
    is_valid: bool

    report_id: str = ""
    registry_id: str = ""

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def make_provider_prerequisite_readiness_rollup_handler_registry(
    *,
    holder: dict[str, Any],
    registry_id: str = OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_REGISTRY_ID,
    step_type: str = OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COMPLETE_CHILD_QUESTION_PREREQUISITE,
    handler_id: str = OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_HANDLER_ID,
    contract_holder_key: str = DEFAULT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_CONTRACT_HOLDER_KEY,
    result_holder_key: str = DEFAULT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_RESULT_HOLDER_KEY,
    updated_workflow_holder_key: str = DEFAULT_PROVIDER_UPDATED_WORKFLOW_HOLDER_KEY,
    workflow_holder_key: str = DEFAULT_BIDIRECTIONAL_WORKFLOW_HOLDER_KEY,
) -> ObjectiveAgentRuntimeHandlerRegistry:
    registry = make_runtime_handler_registry(
        registry_id=registry_id,
        required_step_types=[step_type],
    )

    handler = make_provider_prerequisite_readiness_rollup_handler(
        holder=holder,
        handler_id=handler_id,
        contract_holder_key=contract_holder_key,
        result_holder_key=result_holder_key,
        updated_workflow_holder_key=updated_workflow_holder_key,
        workflow_holder_key=workflow_holder_key,
    )

    return register_runtime_step_handler_direct(
        registry=registry,
        step_type=step_type,
        handler_id=handler_id,
        handler=handler,
        description=(
            "V5.36.3 registry adapter for V5.36.2 provider prerequisite "
            "readiness rollup handler. Readiness rollup only; no uphill build."
        ),
        expected_result_ref=result_holder_key,
        enabled=True,
        may_mutate_agent_registry=False,
        may_mutate_leaf_registry=False,
        may_mutate_workflow=True,
        may_mutate_node_metadata=False,
        metadata={
            "provider_readiness_rollup_handler_version": (
                OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_HANDLER_VERSION
            ),
            "contract_holder_key": contract_holder_key,
            "result_holder_key": result_holder_key,
            "updated_workflow_holder_key": updated_workflow_holder_key,
            "workflow_holder_key": workflow_holder_key,
            "registry_adapter_version": (
                OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_REGISTRY_ADAPTER_VERSION
            ),
            "rolls_prerequisite_readiness": True,
            "consumes_child_answers": False,
            "completes_child_question_prerequisites": False,
            "builds_uphill_answers": False,
            "marks_workflow_ready": False,
        },
    )


def build_provider_prerequisite_readiness_rollup_registry_adapter_report(
    *,
    report_id: str = "v5_36_3_provider_readiness_rollup_registry_adapter_report",
    holder: Optional[dict[str, Any]] = None,
    registry_id: str = OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_REGISTRY_ID,
    step_type: str = OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COMPLETE_CHILD_QUESTION_PREREQUISITE,
    handler_id: str = OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_HANDLER_ID,
    contract_holder_key: str = DEFAULT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_CONTRACT_HOLDER_KEY,
    result_holder_key: str = DEFAULT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_RESULT_HOLDER_KEY,
    updated_workflow_holder_key: str = DEFAULT_PROVIDER_UPDATED_WORKFLOW_HOLDER_KEY,
    workflow_holder_key: str = DEFAULT_BIDIRECTIONAL_WORKFLOW_HOLDER_KEY,
) -> ObjectiveAgentProviderPrerequisiteReadinessRollupRegistryAdapterReport:
    runtime_holder = holder if holder is not None else {}

    registry = make_provider_prerequisite_readiness_rollup_handler_registry(
        holder=runtime_holder,
        registry_id=registry_id,
        step_type=step_type,
        handler_id=handler_id,
        contract_holder_key=contract_holder_key,
        result_holder_key=result_holder_key,
        updated_workflow_holder_key=updated_workflow_holder_key,
        workflow_holder_key=workflow_holder_key,
    )

    registry_blockers = validate_runtime_handler_registry(registry)
    registration = registry.registrations_by_step_type.get(step_type)
    lookup_handler = get_runtime_step_handler(
        registry=registry,
        step_type=step_type,
    )
    handler_map = export_executor_step_handler_map(registry=registry)
    exported_handler = handler_map.get(step_type)

    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    if not _clean_text(report_id):
        blocking_flags.append(
            "missing_provider_readiness_rollup_registry_adapter_report_id"
        )

    blocking_flags.extend(
        f"runtime_handler_registry:{flag}"
        for flag in registry_blockers
    )

    if registration is None:
        blocking_flags.append("provider_readiness_rollup_registration_missing")

    if step_type not in handler_map:
        blocking_flags.append("provider_readiness_rollup_handler_not_exported")

    if lookup_handler is None or not callable(lookup_handler):
        blocking_flags.append("provider_readiness_rollup_lookup_handler_not_callable")

    if exported_handler is None or not callable(exported_handler):
        blocking_flags.append("provider_readiness_rollup_exported_handler_not_callable")

    if registration is not None:
        if registration.may_mutate_agent_registry:
            blocking_flags.append(
                "provider_readiness_rollup_registration_may_not_mutate_agent_registry"
            )

        if registration.may_mutate_leaf_registry:
            blocking_flags.append(
                "provider_readiness_rollup_registration_may_not_mutate_leaf_registry"
            )

        if not registration.may_mutate_workflow:
            blocking_flags.append(
                "provider_readiness_rollup_registration_must_allow_workflow_mutation"
            )

        if registration.may_mutate_node_metadata:
            blocking_flags.append(
                "provider_readiness_rollup_registration_may_not_mutate_node_metadata"
            )

        if registration.may_create_runtime_tasks:
            blocking_flags.append(
                "provider_readiness_rollup_registration_may_not_create_runtime_tasks"
            )

        if registration.may_mutate_runtime_topology:
            blocking_flags.append(
                "provider_readiness_rollup_registration_may_not_mutate_runtime_topology"
            )

        if registration.may_mutate_objective_tree_structure:
            blocking_flags.append(
                "provider_readiness_rollup_registration_may_not_mutate_objective_tree"
            )

        if registration.may_call_live_provider:
            blocking_flags.append(
                "provider_readiness_rollup_registration_may_not_call_provider"
            )

        if registration.may_route_or_control_judgment:
            blocking_flags.append(
                "provider_readiness_rollup_registration_may_not_route_judgment"
            )

        if registration.may_enable_organic_growth:
            blocking_flags.append(
                "provider_readiness_rollup_registration_may_not_enable_organic_growth"
            )

    built = not blocking_flags

    return ObjectiveAgentProviderPrerequisiteReadinessRollupRegistryAdapterReport(
        version=(
            OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_REGISTRY_ADAPTER_VERSION
        ),
        built=built,
        report_id=_clean_text(report_id)
        or "provider_readiness_rollup_registry_adapter_report",
        report_kind=(
            OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_REGISTRY_ADAPTER_KIND
        ),
        status=(
            OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_REGISTRY_ADAPTER_STATUS_READY
            if built
            else OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_REGISTRY_ADAPTER_STATUS_BLOCKED
        ),
        registry_id=registry.registry_id,
        registry_status=registry.status,
        registry_valid=not registry_blockers,
        registered_step_type=step_type,
        registered_handler_id=(
            _clean_text(getattr(registration, "handler_id", ""))
            if registration is not None
            else ""
        ),
        expected_result_ref=(
            _clean_text(getattr(registration, "expected_result_ref", ""))
            if registration is not None
            else ""
        ),
        handler_registered=registration is not None,
        handler_callable=bool(
            registration is not None and callable(getattr(registration, "handler", None))
        ),
        lookup_handler_callable=callable(lookup_handler),
        exported_handler_map_count=len(handler_map),
        exported_handler_map_contains_step=step_type in handler_map,
        exported_handler_callable=callable(exported_handler),
        contract_holder_key=contract_holder_key,
        result_holder_key=result_holder_key,
        updated_workflow_holder_key=updated_workflow_holder_key,
        workflow_holder_key=workflow_holder_key,
        registers_readiness_rollup_handler=True,
        exports_executor_handler_map=True,
        uses_existing_runtime_handler_registry=True,
        requires_explicit_handler=True,
        registry_adapter_only=True,
        may_mutate_agent_registry=False,
        may_mutate_leaf_registry=False,
        may_mutate_workflow=True,
        may_mutate_node_metadata=False,
        may_create_runtime_tasks=False,
        may_mutate_runtime_topology=False,
        may_mutate_objective_tree_structure=False,
        may_start_recursive_execution=False,
        may_call_live_provider=False,
        may_route_or_control_judgment=False,
        may_enable_organic_growth=False,
        executes_runtime_step=False,
        runs_runtime_loop=False,
        consumes_child_answers=False,
        completes_child_question_prerequisites=False,
        rolls_prerequisite_readiness=False,
        builds_uphill_answers=False,
        consumes_uphill_answers=False,
        marks_workflow_ready=False,
        mutates_agent_registry=False,
        mutates_workflow=False,
        mutates_node_metadata=False,
        creates_runtime_tasks=False,
        mutates_runtime_topology=False,
        mutates_objective_tree_structure=False,
        recursive_execution_started=False,
        calls_live_provider=False,
        routes_or_controls_judgment=False,
        organic_growth_enabled=False,
        message=(
            "Provider readiness rollup handler registry adapter is ready."
            if built
            else "Provider readiness rollup handler registry adapter was blocked."
        ),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
        metadata={
            "handler_version": (
                OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_HANDLER_VERSION
            ),
            "registered_step_type": step_type,
            "handler_id": handler_id,
            "next_milestone": "V5.36.4 provider readiness rollup executor proof",
        },
    )


def validate_provider_prerequisite_readiness_rollup_registry_adapter_report(
    report: Optional[
        ObjectiveAgentProviderPrerequisiteReadinessRollupRegistryAdapterReport
    ],
) -> ObjectiveAgentProviderPrerequisiteReadinessRollupRegistryAdapterValidation:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    if report is None:
        return ObjectiveAgentProviderPrerequisiteReadinessRollupRegistryAdapterValidation(
            version=(
                OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_REGISTRY_ADAPTER_VERSION
            ),
            is_valid=False,
            blocking_flags=[
                "missing_provider_readiness_rollup_registry_adapter_report"
            ],
        )

    if (
        report.version
        != OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_REGISTRY_ADAPTER_VERSION
    ):
        blocking_flags.append(
            "invalid_provider_readiness_rollup_registry_adapter_version"
        )

    if not _clean_text(report.report_id):
        blocking_flags.append(
            "missing_provider_readiness_rollup_registry_adapter_report_id"
        )

    if (
        report.report_kind
        != OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_REGISTRY_ADAPTER_KIND
    ):
        blocking_flags.append(
            "invalid_provider_readiness_rollup_registry_adapter_kind"
        )

    if report.built:
        if (
            report.status
            != OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_REGISTRY_ADAPTER_STATUS_READY
        ):
            blocking_flags.append(
                "built_provider_readiness_rollup_registry_adapter_must_have_ready_status"
            )

        if report.registry_status != OBJECTIVE_AGENT_RUNTIME_HANDLER_REGISTRY_STATUS_READY:
            blocking_flags.append(
                "built_provider_readiness_rollup_registry_must_be_ready"
            )

        if not report.registry_valid:
            blocking_flags.append(
                "built_provider_readiness_rollup_registry_must_be_valid"
            )

        if not report.handler_registered:
            blocking_flags.append(
                "built_provider_readiness_rollup_handler_must_be_registered"
            )

        if not report.handler_callable:
            blocking_flags.append(
                "built_provider_readiness_rollup_handler_must_be_callable"
            )

        if not report.lookup_handler_callable:
            blocking_flags.append(
                "built_provider_readiness_rollup_lookup_handler_must_be_callable"
            )

        if not report.exported_handler_map_contains_step:
            blocking_flags.append(
                "built_provider_readiness_rollup_handler_map_must_contain_step"
            )

        if not report.exported_handler_callable:
            blocking_flags.append(
                "built_provider_readiness_rollup_exported_handler_must_be_callable"
            )

        if not report.may_mutate_workflow:
            blocking_flags.append(
                "built_provider_readiness_rollup_registration_must_allow_workflow_mutation"
            )

    if not report.built:
        if (
            report.status
            != OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_REGISTRY_ADAPTER_STATUS_BLOCKED
        ):
            blocking_flags.append(
                "blocked_provider_readiness_rollup_registry_adapter_must_have_blocked_status"
            )

    required_true_flags = {
        "registers_readiness_rollup_handler": (
            report.registers_readiness_rollup_handler
        ),
        "exports_executor_handler_map": report.exports_executor_handler_map,
        "uses_existing_runtime_handler_registry": (
            report.uses_existing_runtime_handler_registry
        ),
        "requires_explicit_handler": report.requires_explicit_handler,
        "registry_adapter_only": report.registry_adapter_only,
        "may_mutate_workflow": report.may_mutate_workflow,
    }

    for flag_name, flag_value in required_true_flags.items():
        if flag_value is not True:
            blocking_flags.append(
                f"provider_readiness_rollup_registry_adapter_requires_{flag_name}"
            )

    forbidden_true_flags = {
        "may_mutate_agent_registry": report.may_mutate_agent_registry,
        "may_mutate_leaf_registry": report.may_mutate_leaf_registry,
        "may_mutate_node_metadata": report.may_mutate_node_metadata,
        "may_create_runtime_tasks": report.may_create_runtime_tasks,
        "may_mutate_runtime_topology": report.may_mutate_runtime_topology,
        "may_mutate_objective_tree_structure": (
            report.may_mutate_objective_tree_structure
        ),
        "may_start_recursive_execution": report.may_start_recursive_execution,
        "may_call_live_provider": report.may_call_live_provider,
        "may_route_or_control_judgment": report.may_route_or_control_judgment,
        "may_enable_organic_growth": report.may_enable_organic_growth,
        "executes_runtime_step": report.executes_runtime_step,
        "runs_runtime_loop": report.runs_runtime_loop,
        "consumes_child_answers": report.consumes_child_answers,
        "completes_child_question_prerequisites": (
            report.completes_child_question_prerequisites
        ),
        "rolls_prerequisite_readiness": report.rolls_prerequisite_readiness,
        "builds_uphill_answers": report.builds_uphill_answers,
        "consumes_uphill_answers": report.consumes_uphill_answers,
        "marks_workflow_ready": report.marks_workflow_ready,
        "mutates_agent_registry": report.mutates_agent_registry,
        "mutates_workflow": report.mutates_workflow,
        "mutates_node_metadata": report.mutates_node_metadata,
        "creates_runtime_tasks": report.creates_runtime_tasks,
        "mutates_runtime_topology": report.mutates_runtime_topology,
        "mutates_objective_tree_structure": report.mutates_objective_tree_structure,
        "recursive_execution_started": report.recursive_execution_started,
        "calls_live_provider": report.calls_live_provider,
        "routes_or_controls_judgment": report.routes_or_controls_judgment,
        "organic_growth_enabled": report.organic_growth_enabled,
    }

    for flag_name, flag_value in forbidden_true_flags.items():
        if flag_value is True:
            blocking_flags.append(
                f"provider_readiness_rollup_registry_adapter_may_not_{flag_name}"
            )

    blocking_flags.extend(report.blocking_flags)
    warning_flags.extend(report.warning_flags)

    return ObjectiveAgentProviderPrerequisiteReadinessRollupRegistryAdapterValidation(
        version=(
            OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_REGISTRY_ADAPTER_VERSION
        ),
        is_valid=not blocking_flags,
        report_id=report.report_id,
        registry_id=report.registry_id,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )