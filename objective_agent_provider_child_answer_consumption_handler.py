from __future__ import annotations

from dataclasses import asdict, dataclass, field, replace
from typing import Any, Optional

from objective_agent import OBJECTIVE_AGENT_STATUS_READY
from objective_agent_downhill_answer import (
    OBJECTIVE_AGENT_DOWNHILL_ANSWER_STATUS_BUILT,
    OBJECTIVE_AGENT_DOWNHILL_ANSWER_VERSION,
    ObjectiveAgentDownhillAnswerPacket,
)
from objective_agent_downhill_answer_consumption import (
    OBJECTIVE_AGENT_DOWNHILL_ANSWER_CONSUMPTION_STATUS_CONSUMED,
    OBJECTIVE_AGENT_DOWNHILL_ANSWER_CONSUMPTION_VERSION,
    ObjectiveAgentDownhillAnswerConsumptionResult,
    consume_downhill_answer_packet_at_parent,
)
from objective_agent_provider_answer_packet_builder import (
    DEFAULT_PROVIDER_CHILD_ANSWER_PACKET_HOLDER_KEY,
    validate_provider_derived_child_answer_packet,
)
from objective_agent_provider_child_answer_consumption_guard import (
    OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_GUARD_STATUS_ALLOWED,
    OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_GUARD_VERSION,
    ObjectiveAgentProviderChildAnswerConsumptionGuard,
    validate_provider_child_answer_consumption_guard,
)
from objective_agent_registry import (
    ObjectiveAgentRegistry,
    acquire_or_initialize_objective_agent_state_for_node,
    get_objective_agent_state_for_node,
    make_objective_agent_registry,
    refresh_objective_agent_node_metadata_from_registry,
    update_objective_agent_state_in_registry,
    validate_objective_agent_registry,
)
from objective_agent_runtime_executor import (
    ObjectiveAgentRuntimeStepHandler,
    make_runtime_step_handler_result,
)


# ============================================================
# PROJECT CRANKSHAFT V5.35.4
# PROVIDER CHILD-ANSWER CONSUMPTION HANDLER
# ============================================================
#
# What this module does:
# - Reads a V5.35.3 provider child-answer consumption guard.
# - Reads a provider-derived child-answer packet.
# - Stages that packet onto the child ObjectiveAgent state in the same shape
#   expected by the existing V5.21.5 parent consumption helper.
# - Calls the existing parent consumption path.
# - Stores the updated registry and consumption result in a safe holder.
#
# Boundary:
# - Consumes child answer packet at parent/source.
# - Mutates ObjectiveAgent parent/child state through the existing
#   answer-consumption path.
# - Mutates lightweight node metadata through the existing registry refresh path.
# - Does not complete child-question prerequisites.
# - Does not roll prerequisite readiness.
# - Does not build or consume uphill answers.
# - Does not mark workflow ready.
# - Does not mutate ObjectiveTree structure.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not recursively execute.
# - Does not call live Ollama/provider.
# - Does not route or control Artificial Judgment.
# - Does not enable organic growth.


OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_HANDLER_VERSION = (
    "v5_35_4_provider_child_answer_consumption_handler"
)

OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_HANDLER_ID = (
    "v5_35_4_provider_child_answer_consumption_handler"
)

OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_RESULT_KIND = (
    "objective_agent_provider_child_answer_consumption_result"
)

OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_STATUS_CONSUMED = (
    "provider_child_answer_consumed_by_parent"
)
OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_STATUS_BLOCKED = (
    "provider_child_answer_consumption_blocked"
)

DEFAULT_PROVIDER_CHILD_ANSWER_CONSUMPTION_GUARD_HOLDER_KEY = (
    "provider_child_answer_consumption_guard"
)
DEFAULT_PROVIDER_CHILD_ANSWER_CONSUMPTION_RESULT_HOLDER_KEY = (
    "provider_child_answer_consumption_result"
)
DEFAULT_OBJECTIVE_AGENT_TREE_HOLDER_KEY = "objective_tree"
DEFAULT_OBJECTIVE_AGENT_REGISTRY_HOLDER_KEY = "objective_agent_registry"


@dataclass(frozen=True)
class ObjectiveAgentProviderChildAnswerConsumptionHandlerResult:
    version: str
    consumed: bool

    result_id: str
    result_kind: str
    status: str

    handler_id: str = OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_HANDLER_ID

    guard_id: str = ""
    packet_id: str = ""
    tree_id: str = ""

    parent_node_id: str = ""
    parent_node_label: str = ""
    parent_agent_id: str = ""
    parent_state_updated: bool = False
    parent_node_metadata_refreshed: bool = False
    parent_status_after: str = ""
    parent_cycle_index_after: int = 0

    child_node_id: str = ""
    child_node_label: str = ""
    child_agent_id: str = ""
    child_state_updated: bool = False
    child_node_metadata_refreshed: bool = False

    question_id: str = ""
    question_ref: str = ""
    prerequisite_ref: str = ""
    answer_summary: str = ""

    registry_valid: bool = False
    registry_state_count: int = 0

    existing_consumption_result_version: str = ""
    existing_consumption_status: str = ""

    # Intended V5.35.4 action.
    consumes_child_answers: bool = True
    uses_existing_parent_consumption_path: bool = True
    stages_provider_packet_on_child_state: bool = True
    stores_consumed_answer_on_parent_state: bool = True
    marks_child_answer_packet_consumed: bool = True

    # Still deferred.
    completes_child_question_prerequisites: bool = False
    rolls_prerequisite_readiness: bool = False
    builds_uphill_answers: bool = False
    consumes_uphill_answers: bool = False
    marks_workflow_ready: bool = False

    # Protected boundaries.
    creates_runtime_tasks: bool = False
    mutates_runtime_topology: bool = False
    mutates_objective_tree_structure: bool = False
    recursive_execution_started: bool = False
    calls_live_provider: bool = False
    routes_or_controls_judgment: bool = False
    organic_growth_enabled: bool = False

    updated_registry: Optional[ObjectiveAgentRegistry] = None
    answer_consumption_result: Optional[ObjectiveAgentDownhillAnswerConsumptionResult] = None

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)

        if self.updated_registry is not None:
            payload["updated_registry"] = self.updated_registry.to_dict()

        if self.answer_consumption_result is not None:
            payload["answer_consumption_result"] = (
                self.answer_consumption_result.to_dict()
            )

        return payload


@dataclass(frozen=True)
class ObjectiveAgentProviderChildAnswerConsumptionHandlerValidation:
    version: str
    is_valid: bool

    result_id: str = ""

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _blocked_result(
    *,
    result_id: str,
    guard: Optional[ObjectiveAgentProviderChildAnswerConsumptionGuard] = None,
    packet: Optional[ObjectiveAgentDownhillAnswerPacket] = None,
    registry: Optional[ObjectiveAgentRegistry] = None,
    message: str,
    warning_flags: Optional[list[str]] = None,
    blocking_flags: Optional[list[str]] = None,
) -> ObjectiveAgentProviderChildAnswerConsumptionHandlerResult:
    return ObjectiveAgentProviderChildAnswerConsumptionHandlerResult(
        version=OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_HANDLER_VERSION,
        consumed=False,
        result_id=_clean_text(result_id) or "provider_child_answer_consumption_result",
        result_kind=OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_RESULT_KIND,
        status=OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_STATUS_BLOCKED,
        guard_id=(
            _clean_text(getattr(guard, "guard_id", ""))
            if guard is not None
            else ""
        ),
        packet_id=(
            _clean_text(getattr(packet, "answer_packet_id", ""))
            if packet is not None
            else ""
        ),
        tree_id=(
            _clean_text(getattr(guard, "tree_id", ""))
            if guard is not None
            else ""
        ),
        parent_node_id=(
            _clean_text(getattr(guard, "parent_node_id", ""))
            if guard is not None
            else ""
        ),
        child_node_id=(
            _clean_text(getattr(guard, "child_node_id", ""))
            if guard is not None
            else ""
        ),
        question_id=(
            _clean_text(getattr(guard, "question_id", ""))
            if guard is not None
            else ""
        ),
        question_ref=(
            _clean_text(getattr(guard, "question_ref", ""))
            if guard is not None
            else ""
        ),
        prerequisite_ref=(
            _clean_text(getattr(guard, "prerequisite_ref", ""))
            if guard is not None
            else ""
        ),
        registry_valid=(
            validate_objective_agent_registry(registry).is_valid
            if registry is not None
            else False
        ),
        registry_state_count=(
            len(registry.states_by_node_id)
            if registry is not None
            else 0
        ),
        consumes_child_answers=False,
        uses_existing_parent_consumption_path=False,
        stages_provider_packet_on_child_state=False,
        stores_consumed_answer_on_parent_state=False,
        marks_child_answer_packet_consumed=False,
        message=message,
        warning_flags=list(warning_flags or []),
        blocking_flags=list(blocking_flags or []),
    )


def stage_provider_child_answer_packet_on_child_state(
    *,
    tree: Any,
    registry: Optional[ObjectiveAgentRegistry],
    packet: ObjectiveAgentDownhillAnswerPacket,
    staged_at: str = "",
) -> tuple[ObjectiveAgentRegistry, bool, list[str]]:
    current_registry = registry or make_objective_agent_registry()
    actual_staged_at = _clean_text(staged_at) or _clean_text(
        getattr(packet, "created_at", "")
    )

    current_registry, child_binding = acquire_or_initialize_objective_agent_state_for_node(
        tree=tree,
        registry=current_registry,
        objective_node_id=packet.target_node_id,
        bind_to_node_metadata=True,
        created_at=actual_staged_at,
        bound_at=actual_staged_at,
    )

    if not child_binding.bound:
        return current_registry, False, list(child_binding.blocking_flags)

    child_state = get_objective_agent_state_for_node(
        current_registry,
        packet.target_node_id,
    )

    if child_state is None:
        return current_registry, False, ["missing_child_agent_state_after_binding"]

    metadata = dict(child_state.metadata)
    answer_packets = list(metadata.get("downhill_answer_packets", []) or [])

    if not any(
        _clean_text(payload.get("answer_packet_id", "")) == packet.answer_packet_id
        for payload in answer_packets
        if isinstance(payload, dict)
    ):
        answer_packets.append(packet.to_dict())

    updated_child_state = replace(
        child_state,
        status=OBJECTIVE_AGENT_STATUS_READY,
        readiness="ready",
        warning_flags=list(child_state.warning_flags),
        blocking_flags=[],
        metadata={
            **metadata,
            "downhill_answer_version": OBJECTIVE_AGENT_DOWNHILL_ANSWER_VERSION,
            "downhill_answer_status": OBJECTIVE_AGENT_DOWNHILL_ANSWER_STATUS_BUILT,
            "latest_downhill_answer_packet_id": packet.answer_packet_id,
            "latest_answered_downhill_question_id": packet.question_id,
            "latest_downhill_answer_source_node_id": packet.target_node_id,
            "latest_downhill_answer_target_parent_node_id": packet.source_node_id,
            "latest_downhill_answer_summary": packet.answer_summary,
            "latest_downhill_answer_text": packet.answer_text,
            "latest_downhill_answer_packet_payload": packet.to_dict(),
            "downhill_answer_packets": answer_packets,
            "downhill_answer_packet_count": len(answer_packets),
            "answer_direction": "uphill",
            "provider_derived_packet_staged_for_parent_consumption": True,
            "does_not_complete_prerequisite_yet": True,
            "does_not_roll_readiness_yet": True,
            "does_not_mark_workflow_ready": True,
            "does_not_create_runtime_task": True,
            "does_not_mutate_runtime_topology": True,
            "updated_at": actual_staged_at,
        },
    )

    current_registry = update_objective_agent_state_in_registry(
        registry=current_registry,
        state=updated_child_state,
    )

    refresh = refresh_objective_agent_node_metadata_from_registry(
        tree=tree,
        registry=current_registry,
        objective_node_id=packet.target_node_id,
        bound_at=actual_staged_at,
    )

    return current_registry, bool(refresh.bound), list(refresh.blocking_flags)


def consume_provider_child_answer_packet_at_parent(
    *,
    tree: Any,
    registry: Optional[ObjectiveAgentRegistry],
    guard: Optional[ObjectiveAgentProviderChildAnswerConsumptionGuard],
    packet: Optional[ObjectiveAgentDownhillAnswerPacket],
    result_id: str = "v5_35_4_provider_child_answer_consumption_result",
    consumed_at: str = "",
) -> ObjectiveAgentProviderChildAnswerConsumptionHandlerResult:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    guard_validation = validate_provider_child_answer_consumption_guard(guard)
    warning_flags.extend(
        f"provider_child_answer_consumption_guard:{flag}"
        for flag in guard_validation.warning_flags
    )
    blocking_flags.extend(
        f"provider_child_answer_consumption_guard:{flag}"
        for flag in guard_validation.blocking_flags
    )

    packet_blockers = validate_provider_derived_child_answer_packet(packet)
    blocking_flags.extend(
        f"provider_child_answer_packet:{flag}"
        for flag in packet_blockers
    )

    current_registry = registry or make_objective_agent_registry()

    if guard is None:
        blocking_flags.append("missing_provider_child_answer_consumption_guard")

    if packet is None:
        blocking_flags.append("missing_provider_child_answer_packet")

    if guard is not None:
        if guard.status != OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_GUARD_STATUS_ALLOWED:
            blocking_flags.append("provider_child_answer_consumption_guard_not_allowed")

        if guard.version != OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_GUARD_VERSION:
            blocking_flags.append("invalid_provider_child_answer_consumption_guard_version")

    if packet is not None and guard is not None:
        if packet.answer_packet_id != guard.packet_id:
            blocking_flags.append("provider_child_answer_consumption_packet_id_mismatch")

        if packet.tree_id != guard.tree_id:
            blocking_flags.append("provider_child_answer_consumption_tree_id_mismatch")

        if packet.source_node_id != guard.parent_node_id:
            blocking_flags.append("provider_child_answer_consumption_parent_node_mismatch")

        if packet.target_node_id != guard.child_node_id:
            blocking_flags.append("provider_child_answer_consumption_child_node_mismatch")

        if packet.question_id != guard.question_id:
            blocking_flags.append("provider_child_answer_consumption_question_id_mismatch")

    if blocking_flags:
        return _blocked_result(
            result_id=result_id,
            guard=guard,
            packet=packet,
            registry=current_registry,
            message="Provider child-answer packet consumption was blocked before parent consumption.",
            warning_flags=warning_flags,
            blocking_flags=blocking_flags,
        )

    assert guard is not None
    assert packet is not None

    actual_consumed_at = _clean_text(consumed_at) or _clean_text(
        getattr(packet, "created_at", "")
    )

    current_registry, staged, staging_blockers = (
        stage_provider_child_answer_packet_on_child_state(
            tree=tree,
            registry=current_registry,
            packet=packet,
            staged_at=actual_consumed_at,
        )
    )

    if not staged:
        return _blocked_result(
            result_id=result_id,
            guard=guard,
            packet=packet,
            registry=current_registry,
            message="Provider child-answer packet could not be staged on child state.",
            warning_flags=warning_flags,
            blocking_flags=[*blocking_flags, *staging_blockers],
        )

    current_registry, consumption = consume_downhill_answer_packet_at_parent(
        tree=tree,
        registry=current_registry,
        parent_node_id=guard.parent_node_id,
        child_node_id=guard.child_node_id,
        consumed_at=actual_consumed_at,
    )

    registry_validation = validate_objective_agent_registry(current_registry)

    warning_flags.extend(
        f"objective_agent_registry:{flag}"
        for flag in registry_validation.warning_flags
    )
    blocking_flags.extend(
        f"objective_agent_registry:{flag}"
        for flag in registry_validation.blocking_flags
    )
    blocking_flags.extend(
        f"downhill_answer_consumption:{flag}"
        for flag in consumption.blocking_flags
    )

    consumed = bool(
        consumption.consumed
        and consumption.answer_packet_id == guard.packet_id
        and consumption.question_id == guard.question_id
        and consumption.parent_state_updated
        and consumption.child_state_updated
        and consumption.parent_node_metadata_refreshed
        and consumption.child_node_metadata_refreshed
        and registry_validation.is_valid
    )

    return ObjectiveAgentProviderChildAnswerConsumptionHandlerResult(
        version=OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_HANDLER_VERSION,
        consumed=consumed,
        result_id=_clean_text(result_id)
        or "provider_child_answer_consumption_result",
        result_kind=OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_RESULT_KIND,
        status=(
            OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_STATUS_CONSUMED
            if consumed
            else OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_STATUS_BLOCKED
        ),
        guard_id=guard.guard_id,
        packet_id=packet.answer_packet_id,
        tree_id=packet.tree_id,
        parent_node_id=consumption.parent_node_id,
        parent_node_label=consumption.parent_node_label,
        parent_agent_id=consumption.parent_agent_id,
        parent_state_updated=consumption.parent_state_updated,
        parent_node_metadata_refreshed=consumption.parent_node_metadata_refreshed,
        parent_status_after=consumption.parent_status_after,
        parent_cycle_index_after=consumption.parent_cycle_index,
        child_node_id=consumption.child_node_id,
        child_node_label=consumption.child_node_label,
        child_agent_id=consumption.child_agent_id,
        child_state_updated=consumption.child_state_updated,
        child_node_metadata_refreshed=consumption.child_node_metadata_refreshed,
        question_id=consumption.question_id,
        question_ref=guard.question_ref,
        prerequisite_ref=guard.prerequisite_ref,
        answer_summary=consumption.answer_summary,
        registry_valid=registry_validation.is_valid,
        registry_state_count=len(current_registry.states_by_node_id),
        existing_consumption_result_version=consumption.version,
        existing_consumption_status=(
            OBJECTIVE_AGENT_DOWNHILL_ANSWER_CONSUMPTION_STATUS_CONSUMED
            if consumption.consumed
            else "downhill_answer_consumption_blocked"
        ),
        consumes_child_answers=True,
        uses_existing_parent_consumption_path=True,
        stages_provider_packet_on_child_state=True,
        stores_consumed_answer_on_parent_state=True,
        marks_child_answer_packet_consumed=True,
        completes_child_question_prerequisites=False,
        rolls_prerequisite_readiness=False,
        builds_uphill_answers=False,
        consumes_uphill_answers=False,
        marks_workflow_ready=False,
        creates_runtime_tasks=False,
        mutates_runtime_topology=False,
        mutates_objective_tree_structure=False,
        recursive_execution_started=False,
        calls_live_provider=False,
        routes_or_controls_judgment=False,
        organic_growth_enabled=False,
        updated_registry=current_registry,
        answer_consumption_result=consumption,
        message=(
            "Provider-derived child-answer packet was consumed by parent without completing prerequisites."
            if consumed
            else "Provider-derived child-answer packet consumption did not complete."
        ),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
        metadata={
            "existing_consumption_version": OBJECTIVE_AGENT_DOWNHILL_ANSWER_CONSUMPTION_VERSION,
            "guard_id": guard.guard_id,
            "packet_id": packet.answer_packet_id,
            "question_ref": guard.question_ref,
            "prerequisite_ref": guard.prerequisite_ref,
            "consumes_child_answers": True,
            "completes_child_question_prerequisites": False,
            "rolls_prerequisite_readiness": False,
            "marks_workflow_ready": False,
            "next_milestone": "V5.35.5 exact prerequisite completion handler",
        },
    )


def validate_provider_child_answer_consumption_handler_result(
    result: Optional[ObjectiveAgentProviderChildAnswerConsumptionHandlerResult],
) -> ObjectiveAgentProviderChildAnswerConsumptionHandlerValidation:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    if result is None:
        return ObjectiveAgentProviderChildAnswerConsumptionHandlerValidation(
            version=OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_HANDLER_VERSION,
            is_valid=False,
            blocking_flags=[
                "missing_provider_child_answer_consumption_handler_result"
            ],
        )

    if result.version != OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_HANDLER_VERSION:
        blocking_flags.append(
            "invalid_provider_child_answer_consumption_handler_result_version"
        )

    if not _clean_text(result.result_id):
        blocking_flags.append("missing_provider_child_answer_consumption_result_id")

    if result.result_kind != OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_RESULT_KIND:
        blocking_flags.append("invalid_provider_child_answer_consumption_result_kind")

    if result.consumed:
        if result.status != OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_STATUS_CONSUMED:
            blocking_flags.append("consumed_provider_child_answer_must_have_consumed_status")

        required_fields = {
            "guard_id": result.guard_id,
            "packet_id": result.packet_id,
            "tree_id": result.tree_id,
            "parent_node_id": result.parent_node_id,
            "child_node_id": result.child_node_id,
            "question_id": result.question_id,
            "question_ref": result.question_ref,
            "prerequisite_ref": result.prerequisite_ref,
            "answer_summary": result.answer_summary,
        }

        for field_name, field_value in required_fields.items():
            if not _clean_text(field_value):
                blocking_flags.append(
                    f"consumed_provider_child_answer_missing_{field_name}"
                )

        if not result.parent_state_updated:
            blocking_flags.append("consumed_provider_child_answer_requires_parent_state_update")

        if not result.child_state_updated:
            blocking_flags.append("consumed_provider_child_answer_requires_child_state_update")

        if not result.parent_node_metadata_refreshed:
            blocking_flags.append("consumed_provider_child_answer_requires_parent_metadata_refresh")

        if not result.child_node_metadata_refreshed:
            blocking_flags.append("consumed_provider_child_answer_requires_child_metadata_refresh")

        if not result.registry_valid:
            blocking_flags.append("consumed_provider_child_answer_requires_valid_registry")

    if not result.consumed:
        if result.status != OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_STATUS_BLOCKED:
            blocking_flags.append("blocked_provider_child_answer_must_have_blocked_status")

    required_true_flags = {
        "uses_existing_parent_consumption_path": (
            result.uses_existing_parent_consumption_path
        ),
        "stages_provider_packet_on_child_state": (
            result.stages_provider_packet_on_child_state
        ),
        "stores_consumed_answer_on_parent_state": (
            result.stores_consumed_answer_on_parent_state
        ),
        "marks_child_answer_packet_consumed": (
            result.marks_child_answer_packet_consumed
        ),
    }

    if result.consumed:
        required_true_flags["consumes_child_answers"] = result.consumes_child_answers

    for flag_name, flag_value in required_true_flags.items():
        if flag_value is not True:
            blocking_flags.append(
                f"provider_child_answer_consumption_requires_{flag_name}"
            )

    forbidden_true_flags = {
        "completes_child_question_prerequisites": (
            result.completes_child_question_prerequisites
        ),
        "rolls_prerequisite_readiness": result.rolls_prerequisite_readiness,
        "builds_uphill_answers": result.builds_uphill_answers,
        "consumes_uphill_answers": result.consumes_uphill_answers,
        "marks_workflow_ready": result.marks_workflow_ready,
        "creates_runtime_tasks": result.creates_runtime_tasks,
        "mutates_runtime_topology": result.mutates_runtime_topology,
        "mutates_objective_tree_structure": result.mutates_objective_tree_structure,
        "recursive_execution_started": result.recursive_execution_started,
        "calls_live_provider": result.calls_live_provider,
        "routes_or_controls_judgment": result.routes_or_controls_judgment,
        "organic_growth_enabled": result.organic_growth_enabled,
    }

    for flag_name, flag_value in forbidden_true_flags.items():
        if flag_value is True:
            blocking_flags.append(
                f"provider_child_answer_consumption_may_not_{flag_name}"
            )

    blocking_flags.extend(result.blocking_flags)
    warning_flags.extend(result.warning_flags)

    return ObjectiveAgentProviderChildAnswerConsumptionHandlerValidation(
        version=OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_HANDLER_VERSION,
        is_valid=not blocking_flags,
        result_id=result.result_id,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )


def make_provider_child_answer_consumption_handler(
    *,
    holder: dict[str, Any],
    handler_id: str = OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_HANDLER_ID,
    tree_holder_key: str = DEFAULT_OBJECTIVE_AGENT_TREE_HOLDER_KEY,
    registry_holder_key: str = DEFAULT_OBJECTIVE_AGENT_REGISTRY_HOLDER_KEY,
    guard_holder_key: str = DEFAULT_PROVIDER_CHILD_ANSWER_CONSUMPTION_GUARD_HOLDER_KEY,
    packet_holder_key: str = DEFAULT_PROVIDER_CHILD_ANSWER_PACKET_HOLDER_KEY,
    result_holder_key: str = DEFAULT_PROVIDER_CHILD_ANSWER_CONSUMPTION_RESULT_HOLDER_KEY,
) -> ObjectiveAgentRuntimeStepHandler:
    def _handler(step):
        tree = holder.get(tree_holder_key)
        registry = holder.get(registry_holder_key)
        guard = holder.get(guard_holder_key)
        packet = holder.get(packet_holder_key)

        result = consume_provider_child_answer_packet_at_parent(
            tree=tree,
            registry=registry,
            guard=guard,
            packet=packet,
            result_id=f"provider_child_answer_consumption_{getattr(step, 'step_id', '')}",
            consumed_at=getattr(step, "created_at", ""),
        )

        holder[result_holder_key] = result

        if result.updated_registry is not None:
            holder[registry_holder_key] = result.updated_registry

        validation = validate_provider_child_answer_consumption_handler_result(result)

        return make_runtime_step_handler_result(
            handler_id=handler_id,
            succeeded=validation.is_valid,
            result_ref=result.result_id,
            result_summary=result.message,
            mutated_agent_registry=result.consumed,
            mutated_workflow=False,
            mutated_node_metadata=result.consumed,
            created_runtime_tasks=False,
            mutated_runtime_topology=False,
            mutated_objective_tree_structure=False,
            started_recursive_execution=False,
            called_live_provider=False,
            routed_or_controlled_judgment=False,
            warning_flags=validation.warning_flags,
            blocking_flags=validation.blocking_flags,
            metadata={
                "handler_version": (
                    OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_HANDLER_VERSION
                ),
                "consumes_child_answers": result.consumes_child_answers,
                "completes_child_question_prerequisites": (
                    result.completes_child_question_prerequisites
                ),
                "rolls_prerequisite_readiness": result.rolls_prerequisite_readiness,
                "marks_workflow_ready": result.marks_workflow_ready,
                "mutates_agent_registry": result.consumed,
                "mutates_node_metadata": result.consumed,
                "answer_packet_id": result.packet_id,
                "question_ref": result.question_ref,
                "prerequisite_ref": result.prerequisite_ref,
            },
        )

    return _handler