from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from objective_agent_provider_candidate_runtime_visibility_handler import (
    DEFAULT_PROVIDER_CANDIDATE_RUNTIME_INTAKE_HOLDER_KEY,
    DEFAULT_PROVIDER_CANDIDATE_VISIBLE_MATERIAL_HOLDER_KEY,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBILITY_HANDLER_VERSION,
    make_provider_candidate_runtime_visibility_handler,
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
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION,
)


# ============================================================
# PROJECT CRANKSHAFT V5.32.2
# PROVIDER CANDIDATE VISIBILITY REGISTRY ADAPTER
# ============================================================
#
# What this module does:
# - Registers the V5.32.1 provider candidate runtime visibility handler in the
#   existing runtime handler registry.
# - Exports an executor-compatible handler map.
# - Proves the handler is callable through registry lookup and handler-map export.
#
# Boundary:
# - Registry adapter only.
# - Does not execute runtime steps.
# - Does not run a runtime loop.
# - Does not consume child answers.
# - Does not complete child-question prerequisites.
# - Does not roll prerequisite readiness.
# - Does not build or consume uphill answers.
# - Does not mark workflow ready.
# - Does not mutate ObjectiveAgent registry/state.
# - Does not mutate workflow or node metadata.
# - Does not mutate ObjectiveTree structure.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not recursively execute.
# - Does not call live Ollama/provider.
# - Does not route or control Artificial Judgment.
# - Does not enable organic growth.


OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_REGISTRY_ADAPTER_VERSION = (
    "v5_32_2_provider_candidate_visibility_registry_adapter"
)

OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_REGISTRY_ADAPTER_KIND = (
    "objective_agent_provider_candidate_visibility_registry_adapter"
)

OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_REGISTRY_ADAPTER_STATUS_READY = (
    "provider_candidate_visibility_registry_adapter_ready"
)
OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_REGISTRY_ADAPTER_STATUS_BLOCKED = (
    "provider_candidate_visibility_registry_adapter_blocked"
)


OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_HANDLER_ID = (
    "v5_32_1_provider_candidate_runtime_visibility_handler"
)


@dataclass(frozen=True)
class ObjectiveAgentProviderCandidateVisibilityRegistryAdapterReport:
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

    intake_holder_key: str = ""
    visible_material_holder_key: str = ""

    # V5.32.2 intended behavior.
    registers_visibility_handler: bool = True
    exports_executor_handler_map: bool = True
    uses_existing_runtime_handler_registry: bool = True
    requires_explicit_handler: bool = True
    registry_adapter_only: bool = True

    # Registration permission flags.
    may_mutate_agent_registry: bool = False
    may_mutate_leaf_registry: bool = False
    may_mutate_workflow: bool = False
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
class ObjectiveAgentProviderCandidateVisibilityRegistryAdapterValidation:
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


def make_provider_candidate_visibility_handler_registry(
    *,
    holder: dict[str, Any],
    registry_id: str = "v5_32_2_provider_candidate_visibility_handler_registry",
    step_type: str = OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION,
    handler_id: str = OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_HANDLER_ID,
    intake_holder_key: str = DEFAULT_PROVIDER_CANDIDATE_RUNTIME_INTAKE_HOLDER_KEY,
    visible_material_holder_key: str = DEFAULT_PROVIDER_CANDIDATE_VISIBLE_MATERIAL_HOLDER_KEY,
) -> ObjectiveAgentRuntimeHandlerRegistry:
    registry = make_runtime_handler_registry(
        registry_id=registry_id,
        required_step_types=[step_type],
    )

    handler = make_provider_candidate_runtime_visibility_handler(
        holder=holder,
        handler_id=handler_id,
        intake_holder_key=intake_holder_key,
        visible_material_holder_key=visible_material_holder_key,
    )

    return register_runtime_step_handler_direct(
        registry=registry,
        step_type=step_type,
        handler_id=handler_id,
        handler=handler,
        description=(
            "V5.32.2 registry adapter for V5.32.1 provider candidate "
            "runtime visibility handler. Visibility only; no consumption."
        ),
        expected_result_ref=visible_material_holder_key,
        enabled=True,
        may_mutate_agent_registry=False,
        may_mutate_leaf_registry=False,
        may_mutate_workflow=False,
        may_mutate_node_metadata=False,
        metadata={
            "provider_candidate_visibility_handler_version": (
                OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBILITY_HANDLER_VERSION
            ),
            "intake_holder_key": intake_holder_key,
            "visible_material_holder_key": visible_material_holder_key,
            "registry_adapter_version": (
                OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_REGISTRY_ADAPTER_VERSION
            ),
        },
    )


def build_provider_candidate_visibility_registry_adapter_report(
    *,
    report_id: str = "v5_32_2_provider_candidate_visibility_registry_adapter_report",
    holder: Optional[dict[str, Any]] = None,
    registry_id: str = "v5_32_2_provider_candidate_visibility_handler_registry",
    step_type: str = OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION,
    handler_id: str = OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_HANDLER_ID,
    intake_holder_key: str = DEFAULT_PROVIDER_CANDIDATE_RUNTIME_INTAKE_HOLDER_KEY,
    visible_material_holder_key: str = DEFAULT_PROVIDER_CANDIDATE_VISIBLE_MATERIAL_HOLDER_KEY,
) -> ObjectiveAgentProviderCandidateVisibilityRegistryAdapterReport:
    runtime_holder = holder if holder is not None else {}

    registry = make_provider_candidate_visibility_handler_registry(
        holder=runtime_holder,
        registry_id=registry_id,
        step_type=step_type,
        handler_id=handler_id,
        intake_holder_key=intake_holder_key,
        visible_material_holder_key=visible_material_holder_key,
    )

    registry_blockers = validate_runtime_handler_registry(registry)
    registration = registry.registrations_by_step_type.get(step_type)
    lookup_handler = get_runtime_step_handler(
        registry=registry,
        step_type=step_type,
    )
    handler_map = export_executor_step_handler_map(registry=registry)

    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    if not _clean_text(report_id):
        blocking_flags.append("missing_provider_candidate_visibility_registry_report_id")

    blocking_flags.extend(
        f"runtime_handler_registry:{flag}"
        for flag in registry_blockers
    )

    if registration is None:
        blocking_flags.append("provider_candidate_visibility_registration_missing")

    if step_type not in handler_map:
        blocking_flags.append("provider_candidate_visibility_handler_not_exported")

    if lookup_handler is None or not callable(lookup_handler):
        blocking_flags.append("provider_candidate_visibility_lookup_handler_not_callable")

    exported_handler = handler_map.get(step_type)

    if exported_handler is None or not callable(exported_handler):
        blocking_flags.append("provider_candidate_visibility_exported_handler_not_callable")

    built = not blocking_flags

    return ObjectiveAgentProviderCandidateVisibilityRegistryAdapterReport(
        version=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_REGISTRY_ADAPTER_VERSION,
        built=built,
        report_id=_clean_text(report_id) or "provider_candidate_visibility_registry_adapter_report",
        report_kind=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_REGISTRY_ADAPTER_KIND,
        status=(
            OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_REGISTRY_ADAPTER_STATUS_READY
            if built
            else OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_REGISTRY_ADAPTER_STATUS_BLOCKED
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
        intake_holder_key=intake_holder_key,
        visible_material_holder_key=visible_material_holder_key,
        registers_visibility_handler=True,
        exports_executor_handler_map=True,
        uses_existing_runtime_handler_registry=True,
        requires_explicit_handler=True,
        registry_adapter_only=True,
        may_mutate_agent_registry=False,
        may_mutate_leaf_registry=False,
        may_mutate_workflow=False,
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
            "Provider candidate visibility handler was registered and exported without execution."
            if built
            else "Provider candidate visibility registry adapter was blocked."
        ),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
        metadata={
            "registered_step_types": list(registry.registrations_by_step_type.keys()),
            "handler_map_keys": list(handler_map.keys()),
        },
    )


def validate_provider_candidate_visibility_registry_adapter_report(
    report: Optional[ObjectiveAgentProviderCandidateVisibilityRegistryAdapterReport],
) -> ObjectiveAgentProviderCandidateVisibilityRegistryAdapterValidation:
    blocking_flags: list[str] = []
    warning_flags: list[str] = []

    if report is None:
        return ObjectiveAgentProviderCandidateVisibilityRegistryAdapterValidation(
            version=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_REGISTRY_ADAPTER_VERSION,
            is_valid=False,
            blocking_flags=["missing_provider_candidate_visibility_registry_adapter_report"],
        )

    if report.version != OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_REGISTRY_ADAPTER_VERSION:
        blocking_flags.append("invalid_provider_candidate_visibility_registry_adapter_version")

    if not report.built:
        blocking_flags.append("provider_candidate_visibility_registry_adapter_not_built")

    if report.registry_status != OBJECTIVE_AGENT_RUNTIME_HANDLER_REGISTRY_STATUS_READY:
        blocking_flags.append("provider_candidate_visibility_registry_not_ready")

    if not report.registry_valid:
        blocking_flags.append("provider_candidate_visibility_registry_invalid")

    if not report.handler_registered:
        blocking_flags.append("provider_candidate_visibility_handler_not_registered")

    if not report.handler_callable:
        blocking_flags.append("provider_candidate_visibility_handler_not_callable")

    if not report.lookup_handler_callable:
        blocking_flags.append("provider_candidate_visibility_lookup_handler_not_callable")

    if not report.exported_handler_map_contains_step:
        blocking_flags.append("provider_candidate_visibility_handler_map_missing_step")

    if not report.exported_handler_callable:
        blocking_flags.append("provider_candidate_visibility_exported_handler_not_callable")

    if not report.registry_adapter_only:
        blocking_flags.append("provider_candidate_visibility_registry_adapter_must_remain_adapter_only")

    if report.may_mutate_agent_registry:
        blocking_flags.append("v5_32_2_visibility_registration_may_not_mutate_agent_registry")

    if report.may_mutate_leaf_registry:
        blocking_flags.append("v5_32_2_visibility_registration_may_not_mutate_leaf_registry")

    if report.may_mutate_workflow:
        blocking_flags.append("v5_32_2_visibility_registration_may_not_mutate_workflow")

    if report.may_mutate_node_metadata:
        blocking_flags.append("v5_32_2_visibility_registration_may_not_mutate_node_metadata")

    if report.may_create_runtime_tasks:
        blocking_flags.append("v5_32_2_visibility_registration_may_not_create_runtime_tasks")

    if report.may_mutate_runtime_topology:
        blocking_flags.append("v5_32_2_visibility_registration_may_not_mutate_runtime_topology")

    if report.may_mutate_objective_tree_structure:
        blocking_flags.append(
            "v5_32_2_visibility_registration_may_not_mutate_objective_tree_structure"
        )

    if report.may_call_live_provider:
        blocking_flags.append("v5_32_2_visibility_registration_may_not_call_live_provider")

    if report.executes_runtime_step:
        blocking_flags.append("v5_32_2_visibility_registry_adapter_may_not_execute_step")

    if report.runs_runtime_loop:
        blocking_flags.append("v5_32_2_visibility_registry_adapter_may_not_run_loop")

    if report.consumes_child_answers:
        blocking_flags.append("v5_32_2_visibility_registry_adapter_may_not_consume_child_answers")

    if report.completes_child_question_prerequisites:
        blocking_flags.append(
            "v5_32_2_visibility_registry_adapter_may_not_complete_child_question_prerequisites"
        )

    if report.rolls_prerequisite_readiness:
        blocking_flags.append("v5_32_2_visibility_registry_adapter_may_not_roll_readiness")

    if report.mutates_workflow:
        blocking_flags.append("v5_32_2_visibility_registry_adapter_may_not_mutate_workflow")

    if report.mutates_node_metadata:
        blocking_flags.append("v5_32_2_visibility_registry_adapter_may_not_mutate_node_metadata")

    if report.creates_runtime_tasks:
        blocking_flags.append("v5_32_2_visibility_registry_adapter_may_not_create_runtime_tasks")

    if report.mutates_runtime_topology:
        blocking_flags.append("v5_32_2_visibility_registry_adapter_may_not_mutate_runtime_topology")

    if report.mutates_objective_tree_structure:
        blocking_flags.append(
            "v5_32_2_visibility_registry_adapter_may_not_mutate_objective_tree_structure"
        )

    if report.calls_live_provider:
        blocking_flags.append("v5_32_2_visibility_registry_adapter_may_not_call_live_provider")

    if report.routes_or_controls_judgment:
        blocking_flags.append("v5_32_2_visibility_registry_adapter_may_not_route_judgment")

    if report.organic_growth_enabled:
        blocking_flags.append("v5_32_2_visibility_registry_adapter_may_not_enable_organic_growth")

    merged_warning_flags = [
        *warning_flags,
        *list(report.warning_flags),
    ]

    merged_blocking_flags = [
        *blocking_flags,
        *list(report.blocking_flags),
    ]

    return ObjectiveAgentProviderCandidateVisibilityRegistryAdapterValidation(
        version=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_REGISTRY_ADAPTER_VERSION,
        is_valid=not merged_blocking_flags,
        report_id=report.report_id,
        registry_id=report.registry_id,
        warning_flags=merged_warning_flags,
        blocking_flags=merged_blocking_flags,
    )


def objective_agent_provider_candidate_visibility_registry_adapter_boundary_summary() -> list[str]:
    return [
        "V5.32.2 registers the provider candidate runtime visibility handler.",
        "It uses the existing runtime handler registry.",
        "It exports an executor-compatible handler map.",
        "It proves the registered visibility handler is callable through registry lookup.",
        "It proves the registered visibility handler is callable through handler-map export.",
        "It remains registry-adapter only.",
        "It does not execute runtime steps.",
        "It does not run a runtime loop.",
        "It does not consume child answers.",
        "It does not complete child-question prerequisites.",
        "It does not roll prerequisite readiness.",
        "It does not build or consume uphill answers.",
        "It does not mark workflow ready.",
        "It does not mutate ObjectiveAgent registry/state.",
        "It does not mutate workflow or node metadata.",
        "It does not create RuntimeTasks.",
        "It does not mutate RuntimeTopology.",
        "It does not mutate ObjectiveTree structure.",
        "It does not recursively execute.",
        "It does not call live Ollama/provider.",
        "It does not route or control Artificial Judgment.",
        "It does not enable organic growth.",
    ]


def format_provider_candidate_visibility_registry_adapter_report(
    report: ObjectiveAgentProviderCandidateVisibilityRegistryAdapterReport,
) -> str:
    lines = [
        "OBJECTIVE AGENT PROVIDER CANDIDATE VISIBILITY REGISTRY ADAPTER",
        "================================================================",
        f"Version: {report.version}",
        f"Built: {report.built}",
        f"Status: {report.status}",
        f"Report id: {report.report_id}",
        "",
        "Registry:",
        f"- Registry id: {report.registry_id}",
        f"- Registry status: {report.registry_status}",
        f"- Registry valid: {report.registry_valid}",
        f"- Registered step type: {report.registered_step_type}",
        f"- Registered handler id: {report.registered_handler_id}",
        f"- Expected result ref: {report.expected_result_ref}",
        "",
        "Handler availability:",
        f"- Handler registered: {report.handler_registered}",
        f"- Handler callable: {report.handler_callable}",
        f"- Lookup handler callable: {report.lookup_handler_callable}",
        f"- Exported handler map count: {report.exported_handler_map_count}",
        f"- Exported handler map contains step: {report.exported_handler_map_contains_step}",
        f"- Exported handler callable: {report.exported_handler_callable}",
        "",
        "Adapter behavior:",
        f"- Registers visibility handler: {report.registers_visibility_handler}",
        f"- Exports executor handler map: {report.exports_executor_handler_map}",
        f"- Uses existing runtime handler registry: {report.uses_existing_runtime_handler_registry}",
        f"- Requires explicit handler: {report.requires_explicit_handler}",
        f"- Registry adapter only: {report.registry_adapter_only}",
        "",
        "Registration permissions:",
        f"- May mutate agent registry: {report.may_mutate_agent_registry}",
        f"- May mutate workflow: {report.may_mutate_workflow}",
        f"- May mutate node metadata: {report.may_mutate_node_metadata}",
        f"- May create RuntimeTasks: {report.may_create_runtime_tasks}",
        f"- May mutate RuntimeTopology: {report.may_mutate_runtime_topology}",
        f"- May mutate ObjectiveTree structure: {report.may_mutate_objective_tree_structure}",
        f"- May call live provider: {report.may_call_live_provider}",
        "",
        "Protected boundaries:",
        f"- Executes runtime step: {report.executes_runtime_step}",
        f"- Runs runtime loop: {report.runs_runtime_loop}",
        f"- Consumes child answers: {report.consumes_child_answers}",
        f"- Completes child-question prerequisites: {report.completes_child_question_prerequisites}",
        f"- Rolls prerequisite readiness: {report.rolls_prerequisite_readiness}",
        f"- Marks workflow ready: {report.marks_workflow_ready}",
        f"- Mutates workflow: {report.mutates_workflow}",
        f"- Mutates node metadata: {report.mutates_node_metadata}",
        f"- Creates RuntimeTasks: {report.creates_runtime_tasks}",
        f"- Mutates RuntimeTopology: {report.mutates_runtime_topology}",
        f"- Mutates ObjectiveTree structure: {report.mutates_objective_tree_structure}",
        f"- Calls live provider: {report.calls_live_provider}",
        f"- Routes/controls Judgment: {report.routes_or_controls_judgment}",
        f"- Organic growth enabled: {report.organic_growth_enabled}",
    ]

    if report.message:
        lines.extend(["", "Message:", report.message])

    if report.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in report.blocking_flags)

    if report.warning_flags:
        lines.extend(["", "Warning flags:"])
        lines.extend(f"- {flag}" for flag in report.warning_flags)

    return "\n".join(lines).strip()