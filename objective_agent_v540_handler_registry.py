from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from objective_agent_runtime_handler_registry import (
    OBJECTIVE_AGENT_RUNTIME_HANDLER_REGISTRY_STATUS_READY,
    ObjectiveAgentRuntimeHandlerRegistry,
    export_executor_step_handler_map,
    get_runtime_step_handler,
    make_runtime_handler_registry,
    register_runtime_step_handler_direct,
    validate_runtime_handler_registry,
)
from objective_agent_v540_stub_handlers import (
    OBJECTIVE_AGENT_V540_EXPECTED_RESULT_REFS_BY_STEP_TYPE,
    OBJECTIVE_AGENT_V540_REQUIRED_STUB_STEP_TYPES,
    OBJECTIVE_AGENT_V540_STUB_HANDLERS_VERSION,
    export_v540_stub_handler_map,
    make_v540_stub_handler_catalog,
    validate_v540_stub_handler_catalog,
)


# ============================================================
# PROJECT CRANKSHAFT V5.40.2
# V5.40 STUB HANDLER REGISTRY POPULATION
# ============================================================
#
# What this module does:
# - Creates a parallel V5.40 runtime handler registry factory.
# - Registers every deterministic V5.40.1 stub handler.
# - Marks all V5.40 required backbone step types as required handlers.
# - Validates that the registry has zero blocking flags.
# - Exports an executor-compatible handler map.
#
# Boundary:
# - Registry population only.
# - Does not execute runtime steps.
# - Does not call the one-step executor.
# - Does not scan, plan, trace, or run a loop.
# - Does not run the full V5.33-V5.38 backbone stub flow.
# - Does not call live Ollama/provider.
# - Does not mutate RuntimeTopology.
# - Does not mutate ObjectiveTree structure.
# - Does not create RuntimeTasks.
# - Does not route or control Artificial Judgment.
# - Does not enable organic growth.


OBJECTIVE_AGENT_V540_HANDLER_REGISTRY_VERSION = (
    "v5_40_2_stub_handler_registry_population"
)

OBJECTIVE_AGENT_V540_HANDLER_REGISTRY_KIND = (
    "objective_agent_v540_stub_handler_registry_population"
)

OBJECTIVE_AGENT_V540_HANDLER_REGISTRY_STATUS_READY = (
    "v540_stub_handler_registry_ready"
)
OBJECTIVE_AGENT_V540_HANDLER_REGISTRY_STATUS_BLOCKED = (
    "v540_stub_handler_registry_blocked"
)

OBJECTIVE_AGENT_V540_HANDLER_REGISTRY_ID = (
    "v5_40_stub_backbone_handler_registry"
)


@dataclass(frozen=True)
class ObjectiveAgentV540HandlerRegistryPopulationReport:
    version: str
    built: bool

    report_id: str
    report_kind: str
    status: str

    source_stub_handler_version: str = ""
    source_stub_catalog_valid: bool = False

    registry_id: str = ""
    registry_status: str = ""
    registry_valid: bool = False

    required_step_types: list[str] = field(default_factory=list)
    registered_step_types: list[str] = field(default_factory=list)

    required_handler_count: int = 0
    registered_handler_count: int = 0
    exported_handler_map_count: int = 0

    all_required_handlers_registered: bool = False
    all_required_handlers_callable: bool = False
    all_expected_result_refs_match: bool = False
    registry_exports_executor_handler_map: bool = False

    # V5.40.2 intended behavior.
    populates_v540_handler_registry: bool = True
    uses_parallel_v540_registry_factory: bool = True
    validates_registry_with_zero_blockers: bool = True
    exports_executor_handler_map: bool = True
    stub_handler_implementation_was_prior_step: bool = True
    full_backbone_flow_is_later_step: bool = True
    smoke_all_signoff_is_later_step: bool = True

    # Explicit non-actions.
    executes_runtime_step: bool = False
    calls_one_step_executor: bool = False
    scans_runtime_state: bool = False
    plans_step: bool = False
    traces_step: bool = False
    runs_runtime_loop: bool = False
    creates_runtime_tasks: bool = False
    mutates_runtime_topology: bool = False
    mutates_objective_tree_structure: bool = False
    recursive_execution_started: bool = False
    calls_live_provider: bool = False
    routes_or_controls_judgment: bool = False
    organic_growth_enabled: bool = False

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _registration_mutation_flags_for_step_type(step_type: str) -> dict[str, bool]:
    catalog = make_v540_stub_handler_catalog()

    for definition in catalog.handler_definitions:
        if definition.step_type == step_type:
            return {
                "may_mutate_agent_registry": definition.mutates_agent_registry,
                "may_mutate_leaf_registry": definition.mutates_leaf_registry,
                "may_mutate_workflow": definition.mutates_workflow,
                "may_mutate_node_metadata": definition.mutates_node_metadata,
            }

    return {
        "may_mutate_agent_registry": False,
        "may_mutate_leaf_registry": False,
        "may_mutate_workflow": False,
        "may_mutate_node_metadata": False,
    }


def make_v540_stub_handler_registry(
    *,
    registry_id: str = OBJECTIVE_AGENT_V540_HANDLER_REGISTRY_ID,
) -> ObjectiveAgentRuntimeHandlerRegistry:
    registry = make_runtime_handler_registry(
        registry_id=_clean_text(registry_id) or OBJECTIVE_AGENT_V540_HANDLER_REGISTRY_ID,
        required_step_types=list(OBJECTIVE_AGENT_V540_REQUIRED_STUB_STEP_TYPES),
    )

    handler_map = export_v540_stub_handler_map()

    for step_type in OBJECTIVE_AGENT_V540_REQUIRED_STUB_STEP_TYPES:
        handler = handler_map.get(step_type)
        mutation_flags = _registration_mutation_flags_for_step_type(step_type)

        registry = register_runtime_step_handler_direct(
            registry=registry,
            step_type=step_type,
            handler_id=f"v5_40_2_registered_{step_type}_stub_handler",
            handler=handler,
            description=(
                "V5.40.2 registered deterministic stub handler for "
                f"{step_type}. Registry population only; no runtime execution."
            ),
            expected_result_ref=OBJECTIVE_AGENT_V540_EXPECTED_RESULT_REFS_BY_STEP_TYPE[
                step_type
            ],
            enabled=True,
            metadata={
                "v5_40_registry_version": OBJECTIVE_AGENT_V540_HANDLER_REGISTRY_VERSION,
                "source_stub_handler_version": OBJECTIVE_AGENT_V540_STUB_HANDLERS_VERSION,
                "deterministic_stub": True,
                "live_provider_called": False,
                "runtime_topology_mutated": False,
                "objective_tree_structure_mutated": False,
                "phase2_opened": False,
            },
            **mutation_flags,
        )

    return registry


def build_v540_handler_registry_population_report(
    *,
    report_id: str = "v5_40_2_handler_registry_population_report",
    registry_id: str = OBJECTIVE_AGENT_V540_HANDLER_REGISTRY_ID,
) -> ObjectiveAgentV540HandlerRegistryPopulationReport:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    stub_catalog = make_v540_stub_handler_catalog()
    stub_catalog_blockers = validate_v540_stub_handler_catalog(stub_catalog)

    if stub_catalog_blockers:
        blocking_flags.extend(
            f"v540_stub_catalog:{flag}"
            for flag in stub_catalog_blockers
        )

    registry = make_v540_stub_handler_registry(registry_id=registry_id)
    registry_blockers = validate_runtime_handler_registry(registry)
    exported_handler_map = export_executor_step_handler_map(registry=registry)

    if registry_blockers:
        blocking_flags.extend(
            f"runtime_handler_registry:{flag}"
            for flag in registry_blockers
        )

    required_step_types = list(OBJECTIVE_AGENT_V540_REQUIRED_STUB_STEP_TYPES)
    registered_step_types = list(registry.registrations_by_step_type.keys())

    all_required_handlers_registered = all(
        step_type in registry.registrations_by_step_type
        for step_type in required_step_types
    )

    all_required_handlers_callable = all(
        callable(get_runtime_step_handler(registry=registry, step_type=step_type))
        for step_type in required_step_types
    )

    all_expected_result_refs_match = all(
        registry.registrations_by_step_type[step_type].expected_result_ref
        == OBJECTIVE_AGENT_V540_EXPECTED_RESULT_REFS_BY_STEP_TYPE[step_type]
        for step_type in required_step_types
        if step_type in registry.registrations_by_step_type
    )

    exported_handler_map_contains_all_required = all(
        step_type in exported_handler_map
        for step_type in required_step_types
    )

    if not all_required_handlers_registered:
        blocking_flags.append("v540_registry_missing_required_stub_handler")

    if not all_required_handlers_callable:
        blocking_flags.append("v540_registry_required_handler_not_callable")

    if not all_expected_result_refs_match:
        blocking_flags.append("v540_registry_expected_result_ref_mismatch")

    if not exported_handler_map_contains_all_required:
        blocking_flags.append("v540_registry_exported_map_missing_required_handler")

    registry_valid = not registry_blockers
    built = bool(
        not blocking_flags
        and not stub_catalog_blockers
        and registry.status == OBJECTIVE_AGENT_RUNTIME_HANDLER_REGISTRY_STATUS_READY
        and registry_valid
        and all_required_handlers_registered
        and all_required_handlers_callable
        and all_expected_result_refs_match
        and exported_handler_map_contains_all_required
    )

    return ObjectiveAgentV540HandlerRegistryPopulationReport(
        version=OBJECTIVE_AGENT_V540_HANDLER_REGISTRY_VERSION,
        built=built,
        report_id=_clean_text(report_id) or "v5_40_2_handler_registry_population_report",
        report_kind=OBJECTIVE_AGENT_V540_HANDLER_REGISTRY_KIND,
        status=(
            OBJECTIVE_AGENT_V540_HANDLER_REGISTRY_STATUS_READY
            if built
            else OBJECTIVE_AGENT_V540_HANDLER_REGISTRY_STATUS_BLOCKED
        ),
        source_stub_handler_version=stub_catalog.version,
        source_stub_catalog_valid=not stub_catalog_blockers,
        registry_id=registry.registry_id,
        registry_status=registry.status,
        registry_valid=registry_valid,
        required_step_types=required_step_types,
        registered_step_types=registered_step_types,
        required_handler_count=len(required_step_types),
        registered_handler_count=len(registry.registrations_by_step_type),
        exported_handler_map_count=len(exported_handler_map),
        all_required_handlers_registered=all_required_handlers_registered,
        all_required_handlers_callable=all_required_handlers_callable,
        all_expected_result_refs_match=all_expected_result_refs_match,
        registry_exports_executor_handler_map=exported_handler_map_contains_all_required,
        populates_v540_handler_registry=True,
        uses_parallel_v540_registry_factory=True,
        validates_registry_with_zero_blockers=True,
        exports_executor_handler_map=True,
        stub_handler_implementation_was_prior_step=True,
        full_backbone_flow_is_later_step=True,
        smoke_all_signoff_is_later_step=True,
        executes_runtime_step=False,
        calls_one_step_executor=False,
        scans_runtime_state=False,
        plans_step=False,
        traces_step=False,
        runs_runtime_loop=False,
        creates_runtime_tasks=False,
        mutates_runtime_topology=False,
        mutates_objective_tree_structure=False,
        recursive_execution_started=False,
        calls_live_provider=False,
        routes_or_controls_judgment=False,
        organic_growth_enabled=False,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
        metadata={
            "v5_40_slice": "V5.40.2",
            "next_milestone": "V5.40.3 full backbone chain stub flow",
            "parallel_registry_factory": True,
            "phase2_opened": False,
        },
    )


def validate_v540_handler_registry_population_report(
    report: Optional[ObjectiveAgentV540HandlerRegistryPopulationReport],
) -> list[str]:
    blockers: list[str] = []

    if report is None:
        return ["missing_v540_handler_registry_population_report"]

    if report.version != OBJECTIVE_AGENT_V540_HANDLER_REGISTRY_VERSION:
        blockers.append("invalid_v540_handler_registry_population_report_version")

    if not _clean_text(report.report_id):
        blockers.append("missing_v540_handler_registry_population_report_id")

    if report.report_kind != OBJECTIVE_AGENT_V540_HANDLER_REGISTRY_KIND:
        blockers.append("invalid_v540_handler_registry_population_report_kind")

    if not report.built:
        blockers.append("v540_handler_registry_population_report_not_built")

    if report.status != OBJECTIVE_AGENT_V540_HANDLER_REGISTRY_STATUS_READY:
        blockers.append("v540_handler_registry_population_report_not_ready")

    if not report.source_stub_catalog_valid:
        blockers.append("v540_handler_registry_requires_valid_stub_catalog")

    if not report.registry_valid:
        blockers.append("v540_handler_registry_requires_valid_runtime_registry")

    if report.required_step_types != OBJECTIVE_AGENT_V540_REQUIRED_STUB_STEP_TYPES:
        blockers.append("v540_handler_registry_required_step_types_mismatch")

    if report.required_handler_count != len(OBJECTIVE_AGENT_V540_REQUIRED_STUB_STEP_TYPES):
        blockers.append("v540_handler_registry_required_handler_count_mismatch")

    if report.registered_handler_count != len(OBJECTIVE_AGENT_V540_REQUIRED_STUB_STEP_TYPES):
        blockers.append("v540_handler_registry_registered_handler_count_mismatch")

    if report.exported_handler_map_count != len(OBJECTIVE_AGENT_V540_REQUIRED_STUB_STEP_TYPES):
        blockers.append("v540_handler_registry_exported_handler_count_mismatch")

    required_true_flags = {
        "all_required_handlers_registered": report.all_required_handlers_registered,
        "all_required_handlers_callable": report.all_required_handlers_callable,
        "all_expected_result_refs_match": report.all_expected_result_refs_match,
        "registry_exports_executor_handler_map": report.registry_exports_executor_handler_map,
        "populates_v540_handler_registry": report.populates_v540_handler_registry,
        "uses_parallel_v540_registry_factory": report.uses_parallel_v540_registry_factory,
        "validates_registry_with_zero_blockers": report.validates_registry_with_zero_blockers,
        "exports_executor_handler_map": report.exports_executor_handler_map,
        "stub_handler_implementation_was_prior_step": (
            report.stub_handler_implementation_was_prior_step
        ),
        "full_backbone_flow_is_later_step": report.full_backbone_flow_is_later_step,
        "smoke_all_signoff_is_later_step": report.smoke_all_signoff_is_later_step,
    }

    for flag_name, flag_value in required_true_flags.items():
        if flag_value is not True:
            blockers.append(f"v540_handler_registry_requires_{flag_name}")

    forbidden_true_flags = {
        "executes_runtime_step": report.executes_runtime_step,
        "calls_one_step_executor": report.calls_one_step_executor,
        "scans_runtime_state": report.scans_runtime_state,
        "plans_step": report.plans_step,
        "traces_step": report.traces_step,
        "runs_runtime_loop": report.runs_runtime_loop,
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
            blockers.append(f"v540_handler_registry_may_not_{flag_name}")

    blockers.extend(report.blocking_flags)

    return blockers