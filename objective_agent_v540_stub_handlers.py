from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from objective_agent_runtime_executor import (
    ObjectiveAgentRuntimeStepHandler,
    ObjectiveAgentRuntimeStepHandlerResult,
    make_runtime_step_handler_result,
)
from objective_agent_runtime_step import (
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_UPHILL,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COMPLETE_CHILD_QUESTION_PREREQUISITE,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_LEAF_RESULT,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_UPHILL_ANSWER,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_EXECUTE_LEAF,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_PAUSE_REPORT,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROLL_PREREQUISITE_READINESS,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION,
    ObjectiveAgentRuntimeStep,
)


# ============================================================
# PROJECT CRANKSHAFT V5.40.1
# DETERMINISTIC BACKBONE STUB HANDLERS
# ============================================================
#
# What this module does:
# - Implements deterministic stub handlers for the core runtime backbone step
#   types required by the V5.40 directive.
# - Each handler accepts one ObjectiveAgentRuntimeStep and returns an
#   executor-compatible ObjectiveAgentRuntimeStepHandlerResult.
# - Each handler produces a deterministic result_ref/result_summary matching
#   the expected result record vocabulary for its step type.
#
# Boundary:
# - Stub handler implementation only.
# - Does not register handlers in the runtime handler registry yet.
# - Does not scan, plan, execute a loop, or call the one-step driver.
# - Does not call live Ollama/provider.
# - Does not mutate RuntimeTopology.
# - Does not mutate ObjectiveTree structure.
# - Does not create RuntimeTasks.
# - Does not route or control Artificial Judgment.
# - Does not enable organic growth.


OBJECTIVE_AGENT_V540_STUB_HANDLERS_VERSION = (
    "v5_40_1_deterministic_backbone_stub_handlers"
)

OBJECTIVE_AGENT_V540_STUB_HANDLERS_KIND = (
    "objective_agent_v540_deterministic_backbone_stub_handlers"
)

OBJECTIVE_AGENT_V540_STUB_HANDLER_STATUS_READY = "v540_stub_handler_ready"
OBJECTIVE_AGENT_V540_STUB_HANDLER_STATUS_BLOCKED = "v540_stub_handler_blocked"

OBJECTIVE_AGENT_V540_STUB_HANDLER_ID_PREFIX = "v5_40_1_stub_handler"


OBJECTIVE_AGENT_V540_REQUIRED_STUB_STEP_TYPES = [
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COMPLETE_CHILD_QUESTION_PREREQUISITE,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROLL_PREREQUISITE_READINESS,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_UPHILL,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_UPHILL_ANSWER,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_EXECUTE_LEAF,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_LEAF_RESULT,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_PAUSE_REPORT,
]


OBJECTIVE_AGENT_V540_EXPECTED_RESULT_REFS_BY_STEP_TYPE = {
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION: (
        "child_question_route_execution_result"
    ),
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION: (
        "child_answer_packet_runtime_result"
    ),
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER: (
        "child_answer_consumption_runtime_result"
    ),
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COMPLETE_CHILD_QUESTION_PREREQUISITE: (
        "child_question_prerequisite_completion_result"
    ),
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROLL_PREREQUISITE_READINESS: (
        "prerequisite_readiness_rollup_result"
    ),
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_UPHILL: "ready_uphill_answer_result",
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_UPHILL_ANSWER: (
        "ready_uphill_answer_consumption_result"
    ),
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_EXECUTE_LEAF: "leaf_execution_result",
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_LEAF_RESULT: (
        "leaf_result_consumption_result"
    ),
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_PAUSE_REPORT: "pause_record",
}


@dataclass(frozen=True)
class ObjectiveAgentV540StubHandlerDefinition:
    step_type: str
    handler_id: str
    expected_result_ref: str
    description: str

    mutates_agent_registry: bool = False
    mutates_leaf_registry: bool = False
    mutates_workflow: bool = False
    mutates_node_metadata: bool = False

    # Protected boundary flags.
    creates_runtime_tasks: bool = False
    mutates_runtime_topology: bool = False
    mutates_objective_tree_structure: bool = False
    starts_recursive_execution: bool = False
    calls_live_provider: bool = False
    routes_or_controls_judgment: bool = False
    enables_organic_growth: bool = False

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentV540StubHandlerCatalog:
    version: str
    built: bool

    catalog_id: str
    catalog_kind: str
    status: str

    required_step_types: list[str] = field(default_factory=list)
    handler_count: int = 0
    expected_result_refs_by_step_type: dict[str, str] = field(default_factory=dict)
    handler_definitions: list[ObjectiveAgentV540StubHandlerDefinition] = field(
        default_factory=list
    )

    all_required_handlers_present: bool = False
    all_handlers_callable: bool = False
    all_handlers_provider_free: bool = False
    all_handlers_runtime_topology_safe: bool = False
    all_handlers_objective_tree_safe: bool = False
    all_handlers_judgment_safe: bool = False
    all_handlers_organic_growth_safe: bool = False

    # V5.40.1 intended behavior.
    implements_stub_handlers: bool = True
    registry_population_is_later_step: bool = True
    full_backbone_flow_is_later_step: bool = True
    smoke_all_integration_is_later_step: bool = True

    # Explicit non-actions.
    registers_handlers: bool = False
    scans_runtime_state: bool = False
    plans_step: bool = False
    executes_runtime_step: bool = False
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


def _handler_id_for_step_type(step_type: str) -> str:
    cleaned_step_type = _clean_text(step_type)
    return f"{OBJECTIVE_AGENT_V540_STUB_HANDLER_ID_PREFIX}_{cleaned_step_type}"


def _expected_result_ref_for_step_type(step_type: str) -> str:
    return OBJECTIVE_AGENT_V540_EXPECTED_RESULT_REFS_BY_STEP_TYPE.get(
        _clean_text(step_type),
        "unknown_v540_stub_result",
    )


def _step_type_from_step(step: Optional[ObjectiveAgentRuntimeStep]) -> str:
    return _clean_text(getattr(step, "step_type", ""))


def _step_id_from_step(step: Optional[ObjectiveAgentRuntimeStep]) -> str:
    return _clean_text(getattr(step, "step_id", "")) or "v540_stub_step"


def _make_stub_handler_result(
    *,
    step: Optional[ObjectiveAgentRuntimeStep],
    expected_step_type: str,
    result_summary: str,
    mutated_agent_registry: bool = False,
    mutated_leaf_registry: bool = False,
    mutated_workflow: bool = False,
    mutated_node_metadata: bool = False,
) -> ObjectiveAgentRuntimeStepHandlerResult:
    observed_step_type = _step_type_from_step(step)
    expected_step_type = _clean_text(expected_step_type)
    handler_id = _handler_id_for_step_type(expected_step_type)
    expected_result_ref = _expected_result_ref_for_step_type(expected_step_type)

    blocking_flags: list[str] = []

    if step is None:
        blocking_flags.append("missing_runtime_step_for_v540_stub_handler")

    if observed_step_type != expected_step_type:
        blocking_flags.append(
            f"v540_stub_handler_step_type_mismatch:{observed_step_type}"
        )

    succeeded = not blocking_flags

    return make_runtime_step_handler_result(
        handler_id=handler_id,
        succeeded=succeeded,
        result_ref=expected_result_ref,
        result_summary=result_summary,
        mutated_agent_registry=mutated_agent_registry,
        mutated_leaf_registry=mutated_leaf_registry,
        mutated_workflow=mutated_workflow,
        mutated_node_metadata=mutated_node_metadata,
        created_runtime_tasks=False,
        mutated_runtime_topology=False,
        mutated_objective_tree_structure=False,
        started_recursive_execution=False,
        called_live_provider=False,
        routed_or_controlled_judgment=False,
        blocking_flags=blocking_flags,
        metadata={
            "v5_40_version": OBJECTIVE_AGENT_V540_STUB_HANDLERS_VERSION,
            "step_id": _step_id_from_step(step),
            "step_type": expected_step_type,
            "deterministic_stub": True,
            "live_provider_called": False,
            "runtime_topology_mutated": False,
            "objective_tree_structure_mutated": False,
            "phase2_opened": False,
        },
    )


def handle_v540_route_child_question_stub(
    step: ObjectiveAgentRuntimeStep,
) -> ObjectiveAgentRuntimeStepHandlerResult:
    return _make_stub_handler_result(
        step=step,
        expected_step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION,
        result_summary=(
            "Deterministic stub routed one planned child question one layer down."
        ),
        mutated_agent_registry=True,
        mutated_node_metadata=True,
    )


def handle_v540_answer_child_question_stub(
    step: ObjectiveAgentRuntimeStep,
) -> ObjectiveAgentRuntimeStepHandlerResult:
    return _make_stub_handler_result(
        step=step,
        expected_step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION,
        result_summary=(
            "Deterministic stub built one child answer packet from ready context."
        ),
        mutated_agent_registry=True,
        mutated_node_metadata=True,
    )


def handle_v540_consume_child_answer_stub(
    step: ObjectiveAgentRuntimeStep,
) -> ObjectiveAgentRuntimeStepHandlerResult:
    return _make_stub_handler_result(
        step=step,
        expected_step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER,
        result_summary=(
            "Deterministic stub consumed one child answer packet at the asking node."
        ),
        mutated_agent_registry=True,
        mutated_node_metadata=True,
    )


def handle_v540_complete_child_question_prerequisite_stub(
    step: ObjectiveAgentRuntimeStep,
) -> ObjectiveAgentRuntimeStepHandlerResult:
    return _make_stub_handler_result(
        step=step,
        expected_step_type=(
            OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COMPLETE_CHILD_QUESTION_PREREQUISITE
        ),
        result_summary=(
            "Deterministic stub completed one exact child-question prerequisite."
        ),
        mutated_workflow=True,
    )


def handle_v540_roll_prerequisite_readiness_stub(
    step: ObjectiveAgentRuntimeStep,
) -> ObjectiveAgentRuntimeStepHandlerResult:
    return _make_stub_handler_result(
        step=step,
        expected_step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROLL_PREREQUISITE_READINESS,
        result_summary=(
            "Deterministic stub rolled prerequisite readiness from completed "
            "prerequisites."
        ),
        mutated_workflow=True,
    )


def handle_v540_answer_uphill_stub(
    step: ObjectiveAgentRuntimeStep,
) -> ObjectiveAgentRuntimeStepHandlerResult:
    return _make_stub_handler_result(
        step=step,
        expected_step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_UPHILL,
        result_summary="Deterministic stub built one ready uphill answer packet.",
        mutated_agent_registry=True,
        mutated_node_metadata=True,
    )


def handle_v540_consume_uphill_answer_stub(
    step: ObjectiveAgentRuntimeStep,
) -> ObjectiveAgentRuntimeStepHandlerResult:
    return _make_stub_handler_result(
        step=step,
        expected_step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_UPHILL_ANSWER,
        result_summary=(
            "Deterministic stub consumed one ready uphill answer at the immediate "
            "parent."
        ),
        mutated_agent_registry=True,
        mutated_node_metadata=True,
    )


def handle_v540_execute_leaf_stub(
    step: ObjectiveAgentRuntimeStep,
) -> ObjectiveAgentRuntimeStepHandlerResult:
    return _make_stub_handler_result(
        step=step,
        expected_step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_EXECUTE_LEAF,
        result_summary=(
            "Deterministic stub executed one pending leaf task with scripted output."
        ),
        mutated_leaf_registry=True,
    )


def handle_v540_consume_leaf_result_stub(
    step: ObjectiveAgentRuntimeStep,
) -> ObjectiveAgentRuntimeStepHandlerResult:
    return _make_stub_handler_result(
        step=step,
        expected_step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_LEAF_RESULT,
        result_summary=(
            "Deterministic stub consumed one completed leaf result at the owning "
            "agent."
        ),
        mutated_agent_registry=True,
        mutated_leaf_registry=True,
        mutated_node_metadata=True,
    )


def handle_v540_pause_report_stub(
    step: ObjectiveAgentRuntimeStep,
) -> ObjectiveAgentRuntimeStepHandlerResult:
    return _make_stub_handler_result(
        step=step,
        expected_step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_PAUSE_REPORT,
        result_summary="Deterministic stub recorded a pause report without mutation.",
    )


OBJECTIVE_AGENT_V540_STUB_HANDLERS_BY_STEP_TYPE: dict[
    str,
    ObjectiveAgentRuntimeStepHandler,
] = {
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION: (
        handle_v540_route_child_question_stub
    ),
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION: (
        handle_v540_answer_child_question_stub
    ),
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER: (
        handle_v540_consume_child_answer_stub
    ),
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COMPLETE_CHILD_QUESTION_PREREQUISITE: (
        handle_v540_complete_child_question_prerequisite_stub
    ),
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROLL_PREREQUISITE_READINESS: (
        handle_v540_roll_prerequisite_readiness_stub
    ),
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_UPHILL: handle_v540_answer_uphill_stub,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_UPHILL_ANSWER: (
        handle_v540_consume_uphill_answer_stub
    ),
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_EXECUTE_LEAF: handle_v540_execute_leaf_stub,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_LEAF_RESULT: (
        handle_v540_consume_leaf_result_stub
    ),
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_PAUSE_REPORT: handle_v540_pause_report_stub,
}


def get_v540_stub_handler_for_step_type(
    step_type: str,
) -> Optional[ObjectiveAgentRuntimeStepHandler]:
    return OBJECTIVE_AGENT_V540_STUB_HANDLERS_BY_STEP_TYPE.get(_clean_text(step_type))


def export_v540_stub_handler_map() -> dict[str, ObjectiveAgentRuntimeStepHandler]:
    return dict(OBJECTIVE_AGENT_V540_STUB_HANDLERS_BY_STEP_TYPE)


def make_v540_stub_handler_definition(
    step_type: str,
) -> ObjectiveAgentV540StubHandlerDefinition:
    cleaned_step_type = _clean_text(step_type)

    mutation_flags = {
        "mutates_agent_registry": cleaned_step_type
        in {
            OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION,
            OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION,
            OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER,
            OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_UPHILL,
            OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_UPHILL_ANSWER,
            OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_LEAF_RESULT,
        },
        "mutates_leaf_registry": cleaned_step_type
        in {
            OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_EXECUTE_LEAF,
            OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_LEAF_RESULT,
        },
            "mutates_workflow": cleaned_step_type
            in {
                OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COMPLETE_CHILD_QUESTION_PREREQUISITE,
                OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROLL_PREREQUISITE_READINESS,
            },
        "mutates_node_metadata": cleaned_step_type
        in {
            OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION,
            OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION,
            OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER,
            OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_UPHILL,
            OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_UPHILL_ANSWER,
            OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_LEAF_RESULT,
        },
    }

    return ObjectiveAgentV540StubHandlerDefinition(
        step_type=cleaned_step_type,
        handler_id=_handler_id_for_step_type(cleaned_step_type),
        expected_result_ref=_expected_result_ref_for_step_type(cleaned_step_type),
        description=f"Deterministic V5.40.1 stub handler for {cleaned_step_type}.",
        **mutation_flags,
    )


def make_v540_stub_handler_catalog(
    *,
    catalog_id: str = "v5_40_1_stub_handler_catalog",
) -> ObjectiveAgentV540StubHandlerCatalog:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    handler_map = export_v540_stub_handler_map()
    definitions = [
        make_v540_stub_handler_definition(step_type)
        for step_type in OBJECTIVE_AGENT_V540_REQUIRED_STUB_STEP_TYPES
    ]

    all_required_handlers_present = all(
        step_type in handler_map
        for step_type in OBJECTIVE_AGENT_V540_REQUIRED_STUB_STEP_TYPES
    )
    all_handlers_callable = all(callable(handler) for handler in handler_map.values())

    if not all_required_handlers_present:
        blocking_flags.append("v540_stub_handler_catalog_missing_required_handler")

    if not all_handlers_callable:
        blocking_flags.append("v540_stub_handler_catalog_contains_non_callable_handler")

    all_handlers_provider_free = all(
        not definition.calls_live_provider
        for definition in definitions
    )
    all_handlers_runtime_topology_safe = all(
        not definition.mutates_runtime_topology
        for definition in definitions
    )
    all_handlers_objective_tree_safe = all(
        not definition.mutates_objective_tree_structure
        for definition in definitions
    )
    all_handlers_judgment_safe = all(
        not definition.routes_or_controls_judgment
        for definition in definitions
    )
    all_handlers_organic_growth_safe = all(
        not definition.enables_organic_growth
        for definition in definitions
    )

    built = bool(
        not blocking_flags
        and all_required_handlers_present
        and all_handlers_callable
        and all_handlers_provider_free
        and all_handlers_runtime_topology_safe
        and all_handlers_objective_tree_safe
        and all_handlers_judgment_safe
        and all_handlers_organic_growth_safe
    )

    return ObjectiveAgentV540StubHandlerCatalog(
        version=OBJECTIVE_AGENT_V540_STUB_HANDLERS_VERSION,
        built=built,
        catalog_id=_clean_text(catalog_id) or "v5_40_1_stub_handler_catalog",
        catalog_kind=OBJECTIVE_AGENT_V540_STUB_HANDLERS_KIND,
        status=(
            OBJECTIVE_AGENT_V540_STUB_HANDLER_STATUS_READY
            if built
            else OBJECTIVE_AGENT_V540_STUB_HANDLER_STATUS_BLOCKED
        ),
        required_step_types=list(OBJECTIVE_AGENT_V540_REQUIRED_STUB_STEP_TYPES),
        handler_count=len(handler_map),
        expected_result_refs_by_step_type=dict(
            OBJECTIVE_AGENT_V540_EXPECTED_RESULT_REFS_BY_STEP_TYPE
        ),
        handler_definitions=definitions,
        all_required_handlers_present=all_required_handlers_present,
        all_handlers_callable=all_handlers_callable,
        all_handlers_provider_free=all_handlers_provider_free,
        all_handlers_runtime_topology_safe=all_handlers_runtime_topology_safe,
        all_handlers_objective_tree_safe=all_handlers_objective_tree_safe,
        all_handlers_judgment_safe=all_handlers_judgment_safe,
        all_handlers_organic_growth_safe=all_handlers_organic_growth_safe,
        implements_stub_handlers=True,
        registry_population_is_later_step=True,
        full_backbone_flow_is_later_step=True,
        smoke_all_integration_is_later_step=True,
        registers_handlers=False,
        scans_runtime_state=False,
        plans_step=False,
        executes_runtime_step=False,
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
            "v5_40_slice": "V5.40.1",
            "next_milestone": "V5.40.2 handler registry population",
            "phase2_opened": False,
        },
    )


def validate_v540_stub_handler_catalog(
    catalog: Optional[ObjectiveAgentV540StubHandlerCatalog],
) -> list[str]:
    blockers: list[str] = []

    if catalog is None:
        return ["missing_v540_stub_handler_catalog"]

    if catalog.version != OBJECTIVE_AGENT_V540_STUB_HANDLERS_VERSION:
        blockers.append("invalid_v540_stub_handler_catalog_version")

    if not _clean_text(catalog.catalog_id):
        blockers.append("missing_v540_stub_handler_catalog_id")

    if catalog.catalog_kind != OBJECTIVE_AGENT_V540_STUB_HANDLERS_KIND:
        blockers.append("invalid_v540_stub_handler_catalog_kind")

    if not catalog.built:
        blockers.append("v540_stub_handler_catalog_not_built")

    if catalog.status != OBJECTIVE_AGENT_V540_STUB_HANDLER_STATUS_READY:
        blockers.append("v540_stub_handler_catalog_not_ready")

    if catalog.required_step_types != OBJECTIVE_AGENT_V540_REQUIRED_STUB_STEP_TYPES:
        blockers.append("v540_stub_handler_required_step_types_mismatch")

    if catalog.handler_count != len(OBJECTIVE_AGENT_V540_REQUIRED_STUB_STEP_TYPES):
        blockers.append("v540_stub_handler_count_mismatch")

    required_true_flags = {
        "all_required_handlers_present": catalog.all_required_handlers_present,
        "all_handlers_callable": catalog.all_handlers_callable,
        "all_handlers_provider_free": catalog.all_handlers_provider_free,
        "all_handlers_runtime_topology_safe": catalog.all_handlers_runtime_topology_safe,
        "all_handlers_objective_tree_safe": catalog.all_handlers_objective_tree_safe,
        "all_handlers_judgment_safe": catalog.all_handlers_judgment_safe,
        "all_handlers_organic_growth_safe": catalog.all_handlers_organic_growth_safe,
        "implements_stub_handlers": catalog.implements_stub_handlers,
        "registry_population_is_later_step": catalog.registry_population_is_later_step,
        "full_backbone_flow_is_later_step": catalog.full_backbone_flow_is_later_step,
        "smoke_all_integration_is_later_step": catalog.smoke_all_integration_is_later_step,
    }

    for flag_name, flag_value in required_true_flags.items():
        if flag_value is not True:
            blockers.append(f"v540_stub_handler_catalog_requires_{flag_name}")

    forbidden_true_flags = {
        "registers_handlers": catalog.registers_handlers,
        "scans_runtime_state": catalog.scans_runtime_state,
        "plans_step": catalog.plans_step,
        "executes_runtime_step": catalog.executes_runtime_step,
        "runs_runtime_loop": catalog.runs_runtime_loop,
        "creates_runtime_tasks": catalog.creates_runtime_tasks,
        "mutates_runtime_topology": catalog.mutates_runtime_topology,
        "mutates_objective_tree_structure": catalog.mutates_objective_tree_structure,
        "recursive_execution_started": catalog.recursive_execution_started,
        "calls_live_provider": catalog.calls_live_provider,
        "routes_or_controls_judgment": catalog.routes_or_controls_judgment,
        "organic_growth_enabled": catalog.organic_growth_enabled,
    }

    for flag_name, flag_value in forbidden_true_flags.items():
        if flag_value is True:
            blockers.append(f"v540_stub_handler_catalog_may_not_{flag_name}")

    for definition in catalog.handler_definitions:
        if definition.step_type not in OBJECTIVE_AGENT_V540_REQUIRED_STUB_STEP_TYPES:
            blockers.append(
                f"v540_stub_handler_definition_unknown:{definition.step_type}"
            )

        if definition.expected_result_ref != _expected_result_ref_for_step_type(
            definition.step_type
        ):
            blockers.append(
                f"v540_stub_handler_definition_result_ref_mismatch:"
                f"{definition.step_type}"
            )

        if definition.calls_live_provider:
            blockers.append(
                f"v540_stub_handler_definition_calls_provider:"
                f"{definition.step_type}"
            )

        if definition.mutates_runtime_topology:
            blockers.append(
                f"v540_stub_handler_definition_mutates_topology:"
                f"{definition.step_type}"
            )

        if definition.mutates_objective_tree_structure:
            blockers.append(
                f"v540_stub_handler_definition_mutates_objective_tree:"
                f"{definition.step_type}"
            )

        if definition.routes_or_controls_judgment:
            blockers.append(
                f"v540_stub_handler_definition_routes_judgment:"
                f"{definition.step_type}"
            )

        if definition.enables_organic_growth:
            blockers.append(
                f"v540_stub_handler_definition_enables_growth:"
                f"{definition.step_type}"
            )

    blockers.extend(catalog.blocking_flags)

    return blockers