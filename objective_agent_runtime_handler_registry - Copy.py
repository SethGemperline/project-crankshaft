from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Optional

from objective_agent_runtime_executor import ObjectiveAgentRuntimeStepHandler
from objective_agent_runtime_step import (
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPES,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COMPLETE_CHILD_QUESTION_PREREQUISITE,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER,
)


# ============================================================
# PROJECT CRANKSHAFT V5.27.1
# RUNTIME HANDLER REGISTRY CONTRACT
# ============================================================
#
# What this module does:
# - Defines a deterministic registry for runtime step handlers.
# - Validates handler registration against known RuntimeStep types.
# - Exports executor-compatible handler maps.
# - Gives V5.27 a clean place to plug in real backend handlers.
#
# Boundary:
# - Registry/contract only.
# - Does not scan runtime state.
# - Does not plan a step.
# - Does not execute a step.
# - Does not trace a step.
# - Does not run a loop.
# - Does not call the V5.25 one-step driver.
# - Does not call the V5.26 bounded loop runner.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not mutate ObjectiveTree structure.
# - Does not recursively execute.
# - Does not call live Ollama/provider.
# - Does not route or control Artificial Judgment.
# - Does not enable organic growth.


OBJECTIVE_AGENT_RUNTIME_HANDLER_REGISTRY_VERSION = (
    "v5_27_1_runtime_handler_registry"
)

OBJECTIVE_AGENT_RUNTIME_HANDLER_REGISTRY_KIND = (
    "objective_agent_runtime_handler_registry"
)

OBJECTIVE_AGENT_RUNTIME_HANDLER_REGISTRY_STATUS_EMPTY = (
    "runtime_handler_registry_empty"
)
OBJECTIVE_AGENT_RUNTIME_HANDLER_REGISTRY_STATUS_READY = (
    "runtime_handler_registry_ready"
)
OBJECTIVE_AGENT_RUNTIME_HANDLER_REGISTRY_STATUS_BLOCKED = (
    "runtime_handler_registry_blocked"
)


@dataclass(frozen=True)
class ObjectiveAgentRuntimeHandlerRegistration:
    step_type: str
    handler_id: str
    handler: Optional[ObjectiveAgentRuntimeStepHandler] = None

    description: str = ""
    expected_result_ref: str = ""

    enabled: bool = True
    requires_explicit_handler: bool = True

    # Declared intended mutation allowance. These are descriptive contract flags.
    may_mutate_agent_registry: bool = False
    may_mutate_leaf_registry: bool = False
    may_mutate_workflow: bool = False
    may_mutate_node_metadata: bool = False

    # Protected boundaries. V5.27.1 registry may not authorize these.
    may_create_runtime_tasks: bool = False
    may_mutate_runtime_topology: bool = False
    may_mutate_objective_tree_structure: bool = False
    may_start_recursive_execution: bool = False
    may_call_live_provider: bool = False
    may_route_or_control_judgment: bool = False
    may_enable_organic_growth: bool = False

    metadata: dict[str, Any] = field(default_factory=dict)

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "step_type": self.step_type,
            "handler_id": self.handler_id,
            "handler_registered": self.handler is not None,
            "handler_callable": callable(self.handler),
            "description": self.description,
            "expected_result_ref": self.expected_result_ref,
            "enabled": self.enabled,
            "requires_explicit_handler": self.requires_explicit_handler,
            "may_mutate_agent_registry": self.may_mutate_agent_registry,
            "may_mutate_leaf_registry": self.may_mutate_leaf_registry,
            "may_mutate_workflow": self.may_mutate_workflow,
            "may_mutate_node_metadata": self.may_mutate_node_metadata,
            "may_create_runtime_tasks": self.may_create_runtime_tasks,
            "may_mutate_runtime_topology": self.may_mutate_runtime_topology,
            "may_mutate_objective_tree_structure": self.may_mutate_objective_tree_structure,
            "may_start_recursive_execution": self.may_start_recursive_execution,
            "may_call_live_provider": self.may_call_live_provider,
            "may_route_or_control_judgment": self.may_route_or_control_judgment,
            "may_enable_organic_growth": self.may_enable_organic_growth,
            "metadata": dict(self.metadata),
            "warning_flags": list(self.warning_flags),
            "blocking_flags": list(self.blocking_flags),
        }


@dataclass(frozen=True)
class ObjectiveAgentRuntimeHandlerRegistry:
    version: str
    registry_id: str
    registry_kind: str
    status: str

    registrations_by_step_type: dict[
        str,
        ObjectiveAgentRuntimeHandlerRegistration,
    ] = field(default_factory=dict)

    supported_step_types: list[str] = field(default_factory=list)
    required_step_types: list[str] = field(default_factory=list)

    # V5.27.1 intended behavior.
    exports_executor_handler_map: bool = True
    validates_supported_step_types: bool = True
    requires_explicit_handlers: bool = True

    # Protected boundaries.
    scans_runtime_state: bool = False
    plans_step: bool = False
    executes_step: bool = False
    traces_step: bool = False
    runs_loop: bool = False
    calls_one_step_driver: bool = False
    calls_bounded_loop_runner: bool = False

    creates_runtime_tasks: bool = False
    mutates_runtime_topology: bool = False
    mutates_objective_tree_structure: bool = False
    recursive_execution_started: bool = False
    calls_live_provider: bool = False
    judgment_control_enabled: bool = False
    organic_growth_enabled: bool = False

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "version": self.version,
            "registry_id": self.registry_id,
            "registry_kind": self.registry_kind,
            "status": self.status,
            "registrations_by_step_type": {
                step_type: registration.to_dict()
                for step_type, registration in self.registrations_by_step_type.items()
            },
            "registered_step_types": list(self.registrations_by_step_type.keys()),
            "registered_handler_count": len(self.registrations_by_step_type),
            "supported_step_types": list(self.supported_step_types),
            "required_step_types": list(self.required_step_types),
            "exports_executor_handler_map": self.exports_executor_handler_map,
            "validates_supported_step_types": self.validates_supported_step_types,
            "requires_explicit_handlers": self.requires_explicit_handlers,
            "scans_runtime_state": self.scans_runtime_state,
            "plans_step": self.plans_step,
            "executes_step": self.executes_step,
            "traces_step": self.traces_step,
            "runs_loop": self.runs_loop,
            "calls_one_step_driver": self.calls_one_step_driver,
            "calls_bounded_loop_runner": self.calls_bounded_loop_runner,
            "creates_runtime_tasks": self.creates_runtime_tasks,
            "mutates_runtime_topology": self.mutates_runtime_topology,
            "mutates_objective_tree_structure": self.mutates_objective_tree_structure,
            "recursive_execution_started": self.recursive_execution_started,
            "calls_live_provider": self.calls_live_provider,
            "judgment_control_enabled": self.judgment_control_enabled,
            "organic_growth_enabled": self.organic_growth_enabled,
            "warning_flags": list(self.warning_flags),
            "blocking_flags": list(self.blocking_flags),
        }


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _registry_status_from_registrations(
    registrations_by_step_type: dict[str, ObjectiveAgentRuntimeHandlerRegistration],
    blocking_flags: Optional[list[str]] = None,
) -> str:
    if blocking_flags:
        return OBJECTIVE_AGENT_RUNTIME_HANDLER_REGISTRY_STATUS_BLOCKED

    if registrations_by_step_type:
        return OBJECTIVE_AGENT_RUNTIME_HANDLER_REGISTRY_STATUS_READY

    return OBJECTIVE_AGENT_RUNTIME_HANDLER_REGISTRY_STATUS_EMPTY


def make_runtime_handler_registration(
    *,
    step_type: str,
    handler_id: str,
    handler: Optional[ObjectiveAgentRuntimeStepHandler],
    description: str = "",
    expected_result_ref: str = "",
    enabled: bool = True,
    requires_explicit_handler: bool = True,
    may_mutate_agent_registry: bool = False,
    may_mutate_leaf_registry: bool = False,
    may_mutate_workflow: bool = False,
    may_mutate_node_metadata: bool = False,
    may_create_runtime_tasks: bool = False,
    may_mutate_runtime_topology: bool = False,
    may_mutate_objective_tree_structure: bool = False,
    may_start_recursive_execution: bool = False,
    may_call_live_provider: bool = False,
    may_route_or_control_judgment: bool = False,
    may_enable_organic_growth: bool = False,
    metadata: Optional[dict[str, Any]] = None,
    warning_flags: Optional[list[str]] = None,
    blocking_flags: Optional[list[str]] = None,
) -> ObjectiveAgentRuntimeHandlerRegistration:
    return ObjectiveAgentRuntimeHandlerRegistration(
        step_type=_clean_text(step_type),
        handler_id=_clean_text(handler_id),
        handler=handler,
        description=_clean_text(description),
        expected_result_ref=_clean_text(expected_result_ref),
        enabled=bool(enabled),
        requires_explicit_handler=bool(requires_explicit_handler),
        may_mutate_agent_registry=bool(may_mutate_agent_registry),
        may_mutate_leaf_registry=bool(may_mutate_leaf_registry),
        may_mutate_workflow=bool(may_mutate_workflow),
        may_mutate_node_metadata=bool(may_mutate_node_metadata),
        may_create_runtime_tasks=bool(may_create_runtime_tasks),
        may_mutate_runtime_topology=bool(may_mutate_runtime_topology),
        may_mutate_objective_tree_structure=bool(may_mutate_objective_tree_structure),
        may_start_recursive_execution=bool(may_start_recursive_execution),
        may_call_live_provider=bool(may_call_live_provider),
        may_route_or_control_judgment=bool(may_route_or_control_judgment),
        may_enable_organic_growth=bool(may_enable_organic_growth),
        metadata=dict(metadata or {}),
        warning_flags=list(warning_flags or []),
        blocking_flags=list(blocking_flags or []),
    )


def make_runtime_handler_registry(
    *,
    registry_id: str,
    registrations_by_step_type: Optional[
        dict[str, ObjectiveAgentRuntimeHandlerRegistration]
    ] = None,
    required_step_types: Optional[list[str]] = None,
    warning_flags: Optional[list[str]] = None,
    blocking_flags: Optional[list[str]] = None,
) -> ObjectiveAgentRuntimeHandlerRegistry:
    registrations = dict(registrations_by_step_type or {})
    blockers = list(blocking_flags or [])

    return ObjectiveAgentRuntimeHandlerRegistry(
        version=OBJECTIVE_AGENT_RUNTIME_HANDLER_REGISTRY_VERSION,
        registry_id=_clean_text(registry_id),
        registry_kind=OBJECTIVE_AGENT_RUNTIME_HANDLER_REGISTRY_KIND,
        status=_registry_status_from_registrations(
            registrations_by_step_type=registrations,
            blocking_flags=blockers,
        ),
        registrations_by_step_type=registrations,
        supported_step_types=list(OBJECTIVE_AGENT_RUNTIME_STEP_TYPES),
        required_step_types=list(required_step_types or []),
        exports_executor_handler_map=True,
        validates_supported_step_types=True,
        requires_explicit_handlers=True,
        scans_runtime_state=False,
        plans_step=False,
        executes_step=False,
        traces_step=False,
        runs_loop=False,
        calls_one_step_driver=False,
        calls_bounded_loop_runner=False,
        creates_runtime_tasks=False,
        mutates_runtime_topology=False,
        mutates_objective_tree_structure=False,
        recursive_execution_started=False,
        calls_live_provider=False,
        judgment_control_enabled=False,
        organic_growth_enabled=False,
        warning_flags=list(warning_flags or []),
        blocking_flags=blockers,
    )


def register_runtime_step_handler(
    *,
    registry: ObjectiveAgentRuntimeHandlerRegistry,
    registration: ObjectiveAgentRuntimeHandlerRegistration,
) -> ObjectiveAgentRuntimeHandlerRegistry:
    registrations = dict(registry.registrations_by_step_type)
    registrations[registration.step_type] = registration

    return make_runtime_handler_registry(
        registry_id=registry.registry_id,
        registrations_by_step_type=registrations,
        required_step_types=registry.required_step_types,
        warning_flags=list(registry.warning_flags),
        blocking_flags=list(registry.blocking_flags),
    )


def register_runtime_step_handler_direct(
    *,
    registry: ObjectiveAgentRuntimeHandlerRegistry,
    step_type: str,
    handler_id: str,
    handler: ObjectiveAgentRuntimeStepHandler,
    description: str = "",
    expected_result_ref: str = "",
    enabled: bool = True,
    may_mutate_agent_registry: bool = False,
    may_mutate_leaf_registry: bool = False,
    may_mutate_workflow: bool = False,
    may_mutate_node_metadata: bool = False,
    metadata: Optional[dict[str, Any]] = None,
) -> ObjectiveAgentRuntimeHandlerRegistry:
    registration = make_runtime_handler_registration(
        step_type=step_type,
        handler_id=handler_id,
        handler=handler,
        description=description,
        expected_result_ref=expected_result_ref,
        enabled=enabled,
        may_mutate_agent_registry=may_mutate_agent_registry,
        may_mutate_leaf_registry=may_mutate_leaf_registry,
        may_mutate_workflow=may_mutate_workflow,
        may_mutate_node_metadata=may_mutate_node_metadata,
        metadata=metadata,
    )

    return register_runtime_step_handler(
        registry=registry,
        registration=registration,
    )


def make_v5_27_child_answer_chain_required_step_types() -> list[str]:
    return [
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION,
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER,
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COMPLETE_CHILD_QUESTION_PREREQUISITE,
    ]


def make_v5_27_child_answer_chain_handler_registry(
    *,
    registry_id: str = "v5_27_child_answer_chain_handler_registry",
) -> ObjectiveAgentRuntimeHandlerRegistry:
    return make_runtime_handler_registry(
        registry_id=registry_id,
        required_step_types=make_v5_27_child_answer_chain_required_step_types(),
    )


def get_runtime_step_handler(
    *,
    registry: ObjectiveAgentRuntimeHandlerRegistry,
    step_type: str,
) -> Optional[ObjectiveAgentRuntimeStepHandler]:
    registration = registry.registrations_by_step_type.get(_clean_text(step_type))

    if registration is None:
        return None

    if not registration.enabled:
        return None

    if not callable(registration.handler):
        return None

    return registration.handler


def export_executor_step_handler_map(
    *,
    registry: ObjectiveAgentRuntimeHandlerRegistry,
    enabled_only: bool = True,
) -> dict[str, ObjectiveAgentRuntimeStepHandler]:
    handler_map: dict[str, ObjectiveAgentRuntimeStepHandler] = {}

    for step_type, registration in registry.registrations_by_step_type.items():
        if enabled_only and not registration.enabled:
            continue

        if not callable(registration.handler):
            continue

        handler_map[step_type] = registration.handler

    return handler_map


def validate_runtime_handler_registration(
    registration: Optional[ObjectiveAgentRuntimeHandlerRegistration],
) -> list[str]:
    blockers: list[str] = []

    if registration is None:
        return ["missing_runtime_handler_registration"]

    if not _clean_text(registration.step_type):
        blockers.append("missing_handler_registration_step_type")

    if registration.step_type not in OBJECTIVE_AGENT_RUNTIME_STEP_TYPES:
        blockers.append(f"unsupported_runtime_step_type:{registration.step_type}")

    if not _clean_text(registration.handler_id):
        blockers.append("missing_runtime_handler_id")

    if registration.requires_explicit_handler and registration.handler is None:
        blockers.append(f"missing_explicit_runtime_handler:{registration.step_type}")

    if registration.handler is not None and not callable(registration.handler):
        blockers.append(f"runtime_handler_not_callable:{registration.step_type}")

    if registration.may_create_runtime_tasks:
        blockers.append("v5_27_1_handler_may_not_create_runtime_tasks")

    if registration.may_mutate_runtime_topology:
        blockers.append("v5_27_1_handler_may_not_mutate_runtime_topology")

    if registration.may_mutate_objective_tree_structure:
        blockers.append("v5_27_1_handler_may_not_mutate_objective_tree_structure")

    if registration.may_start_recursive_execution:
        blockers.append("v5_27_1_handler_may_not_start_recursive_execution")

    if registration.may_call_live_provider:
        blockers.append("v5_27_1_handler_may_not_call_live_provider")

    if registration.may_route_or_control_judgment:
        blockers.append("v5_27_1_handler_may_not_route_or_control_judgment")

    if registration.may_enable_organic_growth:
        blockers.append("v5_27_1_handler_may_not_enable_organic_growth")

    blockers.extend(registration.blocking_flags)

    return blockers


def validate_runtime_handler_registry(
    registry: Optional[ObjectiveAgentRuntimeHandlerRegistry],
) -> list[str]:
    blockers: list[str] = []

    if registry is None:
        return ["missing_runtime_handler_registry"]

    if registry.version != OBJECTIVE_AGENT_RUNTIME_HANDLER_REGISTRY_VERSION:
        blockers.append("invalid_runtime_handler_registry_version")

    if not _clean_text(registry.registry_id):
        blockers.append("missing_runtime_handler_registry_id")

    if registry.registry_kind != OBJECTIVE_AGENT_RUNTIME_HANDLER_REGISTRY_KIND:
        blockers.append("invalid_runtime_handler_registry_kind")

    if list(registry.supported_step_types) != list(OBJECTIVE_AGENT_RUNTIME_STEP_TYPES):
        blockers.append("runtime_handler_registry_supported_step_types_mismatch")

    for step_type, registration in registry.registrations_by_step_type.items():
        if step_type != registration.step_type:
            blockers.append(f"runtime_handler_registration_key_mismatch:{step_type}")

        registration_blockers = validate_runtime_handler_registration(registration)

        blockers.extend(
            f"registration:{flag}"
            for flag in registration_blockers
        )

    for required_step_type in registry.required_step_types:
        if required_step_type not in OBJECTIVE_AGENT_RUNTIME_STEP_TYPES:
            blockers.append(f"required_runtime_step_type_unsupported:{required_step_type}")
            continue

        registration = registry.registrations_by_step_type.get(required_step_type)

        if registration is None:
            blockers.append(f"missing_required_runtime_handler:{required_step_type}")
            continue

        if not registration.enabled:
            blockers.append(f"required_runtime_handler_disabled:{required_step_type}")

        if not callable(registration.handler):
            blockers.append(f"required_runtime_handler_not_callable:{required_step_type}")

    if registry.scans_runtime_state:
        blockers.append("v5_27_1_handler_registry_may_not_scan_runtime_state")

    if registry.plans_step:
        blockers.append("v5_27_1_handler_registry_may_not_plan_step")

    if registry.executes_step:
        blockers.append("v5_27_1_handler_registry_may_not_execute_step")

    if registry.traces_step:
        blockers.append("v5_27_1_handler_registry_may_not_trace_step")

    if registry.runs_loop:
        blockers.append("v5_27_1_handler_registry_may_not_run_loop")

    if registry.calls_one_step_driver:
        blockers.append("v5_27_1_handler_registry_may_not_call_one_step_driver")

    if registry.calls_bounded_loop_runner:
        blockers.append("v5_27_1_handler_registry_may_not_call_bounded_loop_runner")

    if registry.creates_runtime_tasks:
        blockers.append("v5_27_1_handler_registry_may_not_create_runtime_tasks")

    if registry.mutates_runtime_topology:
        blockers.append("v5_27_1_handler_registry_may_not_mutate_runtime_topology")

    if registry.mutates_objective_tree_structure:
        blockers.append("v5_27_1_handler_registry_may_not_mutate_objective_tree_structure")

    if registry.recursive_execution_started:
        blockers.append("v5_27_1_handler_registry_may_not_start_recursive_execution")

    if registry.calls_live_provider:
        blockers.append("v5_27_1_handler_registry_may_not_call_live_provider")

    if registry.judgment_control_enabled:
        blockers.append("v5_27_1_handler_registry_may_not_route_or_control_judgment")

    if registry.organic_growth_enabled:
        blockers.append("v5_27_1_handler_registry_may_not_enable_organic_growth")

    blockers.extend(registry.blocking_flags)

    return blockers


def format_runtime_handler_registry(
    registry: ObjectiveAgentRuntimeHandlerRegistry,
) -> str:
    validation_blockers = validate_runtime_handler_registry(registry)

    lines = [
        "OBJECTIVE AGENT RUNTIME HANDLER REGISTRY",
        "========================================",
        f"Version: {registry.version}",
        f"Registry id: {registry.registry_id}",
        f"Status: {registry.status}",
        f"Registered handlers: {len(registry.registrations_by_step_type)}",
        f"Required handlers: {len(registry.required_step_types)}",
        "",
        "Registered step handlers:",
    ]

    if registry.registrations_by_step_type:
        for step_type, registration in registry.registrations_by_step_type.items():
            lines.append(
                f"- {step_type}: {registration.handler_id} "
                f"enabled={registration.enabled} callable={callable(registration.handler)}"
            )
    else:
        lines.append("- none")

    lines.extend(
        [
            "",
            "Required step types:",
        ]
    )

    if registry.required_step_types:
        lines.extend(f"- {step_type}" for step_type in registry.required_step_types)
    else:
        lines.append("- none")

    lines.extend(
        [
            "",
            "Registry boundary:",
            f"- Exports executor handler map: {registry.exports_executor_handler_map}",
            f"- Validates supported step types: {registry.validates_supported_step_types}",
            f"- Requires explicit handlers: {registry.requires_explicit_handlers}",
            f"- Scans runtime state: {registry.scans_runtime_state}",
            f"- Plans step: {registry.plans_step}",
            f"- Executes step: {registry.executes_step}",
            f"- Traces step: {registry.traces_step}",
            f"- Runs loop: {registry.runs_loop}",
            f"- Calls one-step driver: {registry.calls_one_step_driver}",
            f"- Calls bounded loop runner: {registry.calls_bounded_loop_runner}",
            f"- Creates RuntimeTasks: {registry.creates_runtime_tasks}",
            f"- Mutates RuntimeTopology: {registry.mutates_runtime_topology}",
            f"- Mutates ObjectiveTree structure: {registry.mutates_objective_tree_structure}",
            f"- Recursive execution started: {registry.recursive_execution_started}",
            f"- Calls live provider: {registry.calls_live_provider}",
            f"- Judgment control enabled: {registry.judgment_control_enabled}",
            f"- Organic growth enabled: {registry.organic_growth_enabled}",
        ]
    )

    if validation_blockers:
        lines.extend(["", "Validation blockers:"])
        lines.extend(f"- {flag}" for flag in validation_blockers)

    if registry.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in registry.blocking_flags)

    if registry.warning_flags:
        lines.extend(["", "Warning flags:"])
        lines.extend(f"- {flag}" for flag in registry.warning_flags)

    return "\n".join(lines).strip()


def objective_agent_runtime_handler_registry_boundary_summary() -> list[str]:
    return [
        "V5.27.1 defines a deterministic runtime handler registry contract.",
        "It registers handlers by supported RuntimeStep step_type.",
        "It validates handler registration against the V5.25 RuntimeStep type list.",
        "It can require a set of handlers for the V5.27 child-answer chain.",
        "It exports an executor-compatible step_handlers map.",
        "It does not call registered handlers.",
        "It does not scan runtime state.",
        "It does not plan a step.",
        "It does not execute a step.",
        "It does not trace a step.",
        "It does not run a loop.",
        "It does not call the V5.25 one-step driver.",
        "It does not call the V5.26 bounded loop runner.",
        "It does not create RuntimeTasks.",
        "It does not mutate RuntimeTopology.",
        "It does not mutate ObjectiveTree structure.",
        "It does not start recursive execution.",
        "No live AI/provider call.",
        "No Artificial Judgment routing/control.",
        "No organic growth.",
    ]