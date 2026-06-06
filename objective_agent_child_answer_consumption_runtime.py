from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from objective_agent_child_answer_packet_runtime import (
    OBJECTIVE_AGENT_CHILD_ANSWER_PACKET_RUNTIME_STATUS_BUILT,
    ObjectiveAgentChildAnswerPacketRecord,
    ObjectiveAgentChildAnswerPacketRuntimeResult,
)
from objective_agent_downhill_answer_consumption import (
    OBJECTIVE_AGENT_DOWNHILL_ANSWER_CONSUMPTION_VERSION,
    ObjectiveAgentDownhillAnswerConsumptionResult,
    consume_downhill_answer_packet_at_parent,
)
from objective_agent_registry import (
    ObjectiveAgentRegistry,
    get_objective_agent_state_for_node,
    make_objective_agent_registry,
    validate_objective_agent_registry,
)


# ============================================================
# PROJECT CRANKSHAFT V5.24.4
# ASKING NODE CONSUMES CHILD ANSWERS
# ============================================================
#
# What this module does:
# - Reads V5.24.3 child answer packet runtime results.
# - Lets the asking/source node consume each child answer packet.
# - Uses the existing V5.21.5 parent answer consumption helper.
# - Preserves the planned-question/prerequisite mapping for V5.24.5.
# - Marks child answer packets consumed by the asking node.
#
# Boundary:
# - Child answer consumption only.
# - Consumes already-built child answer packets at the asking/source node.
# - Mutates the asking/source ObjectiveAgent state.
# - Mutates child ObjectiveAgent states by marking answer packets consumed.
# - Does not build child answer packets.
# - Does not answer child questions.
# - Does not mark workflow prerequisites complete.
# - Does not roll up workflow readiness.
# - Does not create leaf tasks.
# - Does not execute leaf tasks.
# - Does not consume leaf results.
# - Does not build uphill answers for the original parent.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not mutate ObjectiveTree structure.
# - Does not recursively execute.
# - Does not call live Ollama/provider.
# - Does not route or control Artificial Judgment.


OBJECTIVE_AGENT_CHILD_ANSWER_CONSUMPTION_RUNTIME_VERSION = (
    "v5_24_4_asking_node_consumes_child_answers"
)

OBJECTIVE_AGENT_CHILD_ANSWER_CONSUMPTION_RUNTIME_STATUS_CONSUMED = (
    "child_answers_consumed_by_asking_node"
)
OBJECTIVE_AGENT_CHILD_ANSWER_CONSUMPTION_RUNTIME_STATUS_BLOCKED = (
    "child_answer_consumption_blocked"
)

OBJECTIVE_AGENT_CHILD_ANSWER_CONSUMPTION_RUNTIME_KIND = (
    "child_answer_consumption_runtime"
)


@dataclass(frozen=True)
class ObjectiveAgentChildAnswerConsumptionRecord:
    consumption_record_id: str

    planned_question_id: str
    routed_question_id: str
    prerequisite_id: str
    completion_target_id: str
    answer_context_id: str

    asking_node_id: str
    asking_node_label: str
    asking_agent_id: str = ""

    child_node_id: str = ""
    child_node_label: str = ""
    child_agent_id: str = ""

    answer_packet_id: str = ""
    answer_summary: str = ""

    consumption_attempted: bool = False
    consumed: bool = False

    parent_status_before: str = ""
    parent_status_after: str = ""
    parent_cycle_index_after: int = 0
    consumed_answer_count_after: int = 0

    asking_node_state_updated: bool = False
    child_state_updated: bool = False
    asking_node_metadata_refreshed: bool = False
    child_node_metadata_refreshed: bool = False

    expected_completion_event: str = "asking_node_consumes_child_answer"

    prerequisite_completion_ready: bool = False
    prerequisite_completion_deferred: bool = True
    readiness_rollup_deferred: bool = True

    route_execution_is_sufficient_for_completion: bool = False
    answer_packet_build_is_sufficient_for_completion: bool = False
    would_mark_prerequisite_complete_now: bool = False

    answer_consumption_result: Optional[ObjectiveAgentDownhillAnswerConsumptionResult] = None

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)

        if self.answer_consumption_result is not None:
            payload["answer_consumption_result"] = (
                self.answer_consumption_result.to_dict()
            )

        return payload


@dataclass(frozen=True)
class ObjectiveAgentChildAnswerConsumptionRuntimeResult:
    version: str
    consumed: bool

    result_id: str
    result_kind: str
    status: str

    tree_id: str
    asking_node_id: str
    asking_node_label: str
    asking_agent_id: str = ""

    child_answer_runtime_result_id: str = ""
    source_route_execution_id: str = ""
    parent_question_id: str = ""

    child_answer_record_count: int = 0
    attempted_consumption_count: int = 0
    consumed_answer_count: int = 0
    blocked_consumption_count: int = 0

    consumed_answer_packet_ids: list[str] = field(default_factory=list)
    prerequisite_ids_ready_for_completion: list[str] = field(default_factory=list)

    consumption_records: list[ObjectiveAgentChildAnswerConsumptionRecord] = field(
        default_factory=list
    )

    updated_registry: Optional[ObjectiveAgentRegistry] = None
    registry_valid: bool = False
    registry_state_count_before: int = 0
    registry_state_count_after: int = 0

    asking_consumed_answer_count_before: int = 0
    asking_consumed_answer_count_after: int = 0

    # V5.24.4 intended mutation.
    consumes_child_answers_at_asking_node: bool = False
    mutates_asking_node_state: bool = False
    marks_child_answer_packets_consumed: bool = False
    stores_consumed_answers_on_asking_node: bool = False

    # Protected boundaries.
    answers_child_questions: bool = False
    builds_child_answer_packets: bool = False
    marks_prerequisites_complete: bool = False
    rolls_up_workflow_readiness: bool = False

    creates_leaf_tasks: bool = False
    executes_leaf_tasks: bool = False
    consumes_leaf_results: bool = False
    builds_original_parent_uphill_answer: bool = False

    creates_runtime_tasks: bool = False
    mutates_runtime_topology: bool = False
    mutates_objective_tree_structure: bool = False
    recursive_execution_started: bool = False
    calls_live_provider: bool = False
    judgment_control_enabled: bool = False

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)

        payload["consumption_records"] = [
            record.to_dict()
            for record in self.consumption_records
        ]

        if self.updated_registry is not None:
            payload["updated_registry"] = self.updated_registry.to_dict()

        return payload


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _tree_id(tree: Any) -> str:
    return _clean_text(getattr(tree, "tree_id", ""))


def _consumed_answer_count(
    *,
    registry: ObjectiveAgentRegistry,
    node_id: str,
) -> int:
    state = get_objective_agent_state_for_node(
        registry,
        node_id,
    )

    if state is None:
        return 0

    return int(dict(state.metadata).get("consumed_downhill_answer_count", 0) or 0)


def validate_child_answer_consumption_runtime_inputs(
    *,
    tree: Any,
    registry: Optional[ObjectiveAgentRegistry],
    child_answer_result: Optional[ObjectiveAgentChildAnswerPacketRuntimeResult],
) -> list[str]:
    blockers: list[str] = []

    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        blockers.append("missing_objective_tree")

    if registry is None:
        blockers.append("missing_objective_agent_registry")

    if child_answer_result is None:
        return blockers + ["missing_child_answer_packet_runtime_result"]

    if not child_answer_result.built:
        blockers.append("child_answer_packet_runtime_not_built")

    if child_answer_result.status != OBJECTIVE_AGENT_CHILD_ANSWER_PACKET_RUNTIME_STATUS_BUILT:
        blockers.append("child_answer_packet_runtime_status_not_built")

    if not list(child_answer_result.answer_records or []):
        blockers.append("missing_child_answer_records")

    if child_answer_result.built_answer_count != child_answer_result.answer_context_count:
        blockers.append("not_all_child_answer_packets_built")

    if not _clean_text(child_answer_result.asking_node_id):
        blockers.append("missing_asking_node_id")

    if not _clean_text(child_answer_result.parent_question_id):
        blockers.append("missing_parent_question_id")

    if registry is not None and _clean_text(child_answer_result.asking_node_id):
        asking_state = get_objective_agent_state_for_node(
            registry,
            child_answer_result.asking_node_id,
        )

        if asking_state is None:
            blockers.append("missing_asking_node_agent_state")

    for record in list(getattr(child_answer_result, "answer_records", []) or []):
        if not _clean_text(record.child_node_id):
            blockers.append("missing_child_node_id")

        if not _clean_text(record.answer_packet_id):
            blockers.append(f"missing_answer_packet_id:{record.routed_question_id}")

        if not record.answer_packet_built:
            blockers.append(f"child_answer_packet_not_built:{record.routed_question_id}")

        if not record.pending_question_marked_answered:
            blockers.append(f"child_question_not_marked_answered:{record.routed_question_id}")

        if registry is not None and _clean_text(record.child_node_id):
            child_state = get_objective_agent_state_for_node(
                registry,
                record.child_node_id,
            )

            if child_state is None:
                blockers.append(f"missing_child_agent_state:{record.child_node_id}")

    return blockers


def _blocked_result(
    *,
    tree: Any = None,
    registry: Optional[ObjectiveAgentRegistry] = None,
    child_answer_result: Optional[ObjectiveAgentChildAnswerPacketRuntimeResult] = None,
    result_id: str = "",
    message: str,
    blocking_flags: list[str],
    warning_flags: Optional[list[str]] = None,
) -> ObjectiveAgentChildAnswerConsumptionRuntimeResult:
    current_registry = registry or make_objective_agent_registry()
    registry_validation = validate_objective_agent_registry(current_registry)

    asking_node_id = _clean_text(
        getattr(child_answer_result, "asking_node_id", "")
    )

    consumed_before = _consumed_answer_count(
        registry=current_registry,
        node_id=asking_node_id,
    )

    return ObjectiveAgentChildAnswerConsumptionRuntimeResult(
        version=OBJECTIVE_AGENT_CHILD_ANSWER_CONSUMPTION_RUNTIME_VERSION,
        consumed=False,
        result_id=(
            _clean_text(result_id)
            or "child_answer_consumption_runtime_blocked"
        ),
        result_kind=OBJECTIVE_AGENT_CHILD_ANSWER_CONSUMPTION_RUNTIME_KIND,
        status=OBJECTIVE_AGENT_CHILD_ANSWER_CONSUMPTION_RUNTIME_STATUS_BLOCKED,
        tree_id=_tree_id(tree),
        asking_node_id=asking_node_id,
        asking_node_label=_clean_text(
            getattr(child_answer_result, "asking_node_label", "")
        ),
        asking_agent_id=_clean_text(
            getattr(child_answer_result, "asking_agent_id", "")
        ),
        child_answer_runtime_result_id=_clean_text(
            getattr(child_answer_result, "result_id", "")
        ),
        source_route_execution_id=_clean_text(
            getattr(child_answer_result, "source_route_execution_id", "")
        ),
        parent_question_id=_clean_text(
            getattr(child_answer_result, "parent_question_id", "")
        ),
        updated_registry=current_registry,
        registry_valid=registry_validation.is_valid,
        registry_state_count_before=len(current_registry.states_by_node_id),
        registry_state_count_after=len(current_registry.states_by_node_id),
        asking_consumed_answer_count_before=consumed_before,
        asking_consumed_answer_count_after=consumed_before,
        message=message,
        warning_flags=[
            *list(warning_flags or []),
            *list(registry_validation.warning_flags),
        ],
        blocking_flags=[
            *list(blocking_flags),
            *list(registry_validation.blocking_flags),
        ],
    )


def _consume_child_answer_record(
    *,
    tree: Any,
    registry: ObjectiveAgentRegistry,
    record: ObjectiveAgentChildAnswerPacketRecord,
) -> tuple[ObjectiveAgentRegistry, ObjectiveAgentChildAnswerConsumptionRecord]:
    registry, consumption_result = consume_downhill_answer_packet_at_parent(
        tree=tree,
        registry=registry,
        parent_node_id=record.asking_node_id,
        child_node_id=record.child_node_id,
    )

    consumed = bool(
        consumption_result.consumed
        and consumption_result.answer_packet_id == record.answer_packet_id
    )

    blocking_flags = list(consumption_result.blocking_flags)
    warning_flags = list(consumption_result.warning_flags)

    if not consumed and consumption_result.answer_packet_id != record.answer_packet_id:
        blocking_flags.append(
            f"consumed_answer_packet_mismatch:{record.answer_packet_id}"
        )

    return (
        registry,
        ObjectiveAgentChildAnswerConsumptionRecord(
            consumption_record_id=f"child_answer_consumption_{record.routed_question_id}",
            planned_question_id=record.planned_question_id,
            routed_question_id=record.routed_question_id,
            prerequisite_id=record.prerequisite_id,
            completion_target_id=record.completion_target_id,
            answer_context_id=record.answer_context_id,
            asking_node_id=record.asking_node_id,
            asking_node_label=record.asking_node_label,
            asking_agent_id=record.asking_agent_id,
            child_node_id=record.child_node_id,
            child_node_label=record.child_node_label,
            child_agent_id=consumption_result.child_agent_id or record.child_agent_id,
            answer_packet_id=consumption_result.answer_packet_id,
            answer_summary=consumption_result.answer_summary,
            consumption_attempted=True,
            consumed=consumed,
            parent_status_before=consumption_result.parent_status_before,
            parent_status_after=consumption_result.parent_status_after,
            parent_cycle_index_after=consumption_result.parent_cycle_index,
            consumed_answer_count_after=consumption_result.consumed_answer_count,
            asking_node_state_updated=consumption_result.parent_state_updated,
            child_state_updated=consumption_result.child_state_updated,
            asking_node_metadata_refreshed=(
                consumption_result.parent_node_metadata_refreshed
            ),
            child_node_metadata_refreshed=(
                consumption_result.child_node_metadata_refreshed
            ),
            expected_completion_event=record.expected_completion_event,
            prerequisite_completion_ready=consumed,
            prerequisite_completion_deferred=True,
            readiness_rollup_deferred=True,
            route_execution_is_sufficient_for_completion=False,
            answer_packet_build_is_sufficient_for_completion=False,
            would_mark_prerequisite_complete_now=False,
            answer_consumption_result=consumption_result,
            warning_flags=warning_flags,
            blocking_flags=blocking_flags,
        ),
    )


def consume_child_answer_packets_at_asking_node(
    *,
    tree: Any,
    registry: Optional[ObjectiveAgentRegistry],
    child_answer_result: Optional[ObjectiveAgentChildAnswerPacketRuntimeResult],
    result_id: str = "",
) -> tuple[ObjectiveAgentRegistry, ObjectiveAgentChildAnswerConsumptionRuntimeResult]:
    """
    Consume V5.24.3 child answer packets at the asking/source node.

    This completes the answer-consumption event needed before a child-question
    prerequisite can be marked complete, but it does not mark the prerequisite
    complete yet. V5.24.5 should do that rollup.
    """

    current_registry = registry or make_objective_agent_registry()
    registry_state_count_before = len(current_registry.states_by_node_id)

    input_blockers = validate_child_answer_consumption_runtime_inputs(
        tree=tree,
        registry=current_registry,
        child_answer_result=child_answer_result,
    )

    if input_blockers or child_answer_result is None:
        result = _blocked_result(
            tree=tree,
            registry=current_registry,
            child_answer_result=child_answer_result,
            result_id=result_id,
            message="Cannot consume child answer packets: inputs are invalid.",
            blocking_flags=input_blockers,
        )
        return current_registry, result

    asking_consumed_before = _consumed_answer_count(
        registry=current_registry,
        node_id=child_answer_result.asking_node_id,
    )

    consumption_records: list[ObjectiveAgentChildAnswerConsumptionRecord] = []

    for answer_record in list(child_answer_result.answer_records or []):
        current_registry, consumption_record = _consume_child_answer_record(
            tree=tree,
            registry=current_registry,
            record=answer_record,
        )
        consumption_records.append(consumption_record)

    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    for record in consumption_records:
        warning_flags.extend(record.warning_flags)
        blocking_flags.extend(record.blocking_flags)

    attempted_count = len(
        [
            record
            for record in consumption_records
            if record.consumption_attempted
        ]
    )
    consumed_count = len(
        [
            record
            for record in consumption_records
            if record.consumed
        ]
    )
    blocked_count = len(
        [
            record
            for record in consumption_records
            if not record.consumed
        ]
    )

    consumed_answer_packet_ids = [
        record.answer_packet_id
        for record in consumption_records
        if record.consumed and record.answer_packet_id
    ]
    prerequisite_ids_ready = [
        record.prerequisite_id
        for record in consumption_records
        if record.prerequisite_completion_ready and record.prerequisite_id
    ]

    asking_consumed_after = _consumed_answer_count(
        registry=current_registry,
        node_id=child_answer_result.asking_node_id,
    )

    registry_validation = validate_objective_agent_registry(current_registry)

    consumed = bool(
        consumption_records
        and consumed_count == len(consumption_records)
        and not blocking_flags
        and registry_validation.is_valid
    )

    return (
        current_registry,
        ObjectiveAgentChildAnswerConsumptionRuntimeResult(
            version=OBJECTIVE_AGENT_CHILD_ANSWER_CONSUMPTION_RUNTIME_VERSION,
            consumed=consumed,
            result_id=(
                _clean_text(result_id)
                or f"child_answer_consumption_runtime_{child_answer_result.result_id}"
            ),
            result_kind=OBJECTIVE_AGENT_CHILD_ANSWER_CONSUMPTION_RUNTIME_KIND,
            status=(
                OBJECTIVE_AGENT_CHILD_ANSWER_CONSUMPTION_RUNTIME_STATUS_CONSUMED
                if consumed
                else OBJECTIVE_AGENT_CHILD_ANSWER_CONSUMPTION_RUNTIME_STATUS_BLOCKED
            ),
            tree_id=child_answer_result.tree_id or _tree_id(tree),
            asking_node_id=child_answer_result.asking_node_id,
            asking_node_label=child_answer_result.asking_node_label,
            asking_agent_id=child_answer_result.asking_agent_id,
            child_answer_runtime_result_id=child_answer_result.result_id,
            source_route_execution_id=child_answer_result.source_route_execution_id,
            parent_question_id=child_answer_result.parent_question_id,
            child_answer_record_count=child_answer_result.built_answer_count,
            attempted_consumption_count=attempted_count,
            consumed_answer_count=consumed_count,
            blocked_consumption_count=blocked_count,
            consumed_answer_packet_ids=consumed_answer_packet_ids,
            prerequisite_ids_ready_for_completion=prerequisite_ids_ready,
            consumption_records=consumption_records,
            updated_registry=current_registry,
            registry_valid=registry_validation.is_valid,
            registry_state_count_before=registry_state_count_before,
            registry_state_count_after=len(current_registry.states_by_node_id),
            asking_consumed_answer_count_before=asking_consumed_before,
            asking_consumed_answer_count_after=asking_consumed_after,
            consumes_child_answers_at_asking_node=consumed,
            mutates_asking_node_state=consumed,
            marks_child_answer_packets_consumed=consumed,
            stores_consumed_answers_on_asking_node=consumed,
            answers_child_questions=False,
            builds_child_answer_packets=False,
            marks_prerequisites_complete=False,
            rolls_up_workflow_readiness=False,
            creates_leaf_tasks=False,
            executes_leaf_tasks=False,
            consumes_leaf_results=False,
            builds_original_parent_uphill_answer=False,
            creates_runtime_tasks=False,
            mutates_runtime_topology=False,
            mutates_objective_tree_structure=False,
            recursive_execution_started=False,
            calls_live_provider=False,
            judgment_control_enabled=False,
            message=(
                f"Consumed {consumed_count} child answer packet(s) at "
                f"{child_answer_result.asking_node_label}."
                if consumed
                else "Child answer consumption runtime did not complete cleanly."
            ),
            warning_flags=[
                *warning_flags,
                *list(registry_validation.warning_flags),
            ],
            blocking_flags=[
                *blocking_flags,
                *list(registry_validation.blocking_flags),
            ],
        ),
    )


def format_child_answer_consumption_runtime_result(
    result: ObjectiveAgentChildAnswerConsumptionRuntimeResult,
) -> str:
    lines = [
        "CHILD ANSWER CONSUMPTION RUNTIME",
        "================================",
        f"Version: {result.version}",
        f"Consumed: {result.consumed}",
        f"Status: {result.status}",
        f"Asking node: {result.asking_node_label} [{result.asking_agent_id}]",
        f"Parent question id: {result.parent_question_id}",
        f"Child answer runtime: {result.child_answer_runtime_result_id}",
        f"Child answer records: {result.child_answer_record_count}",
        f"Attempted consumptions: {result.attempted_consumption_count}",
        f"Consumed answers: {result.consumed_answer_count}",
        f"Blocked consumptions: {result.blocked_consumption_count}",
        f"Asking consumed answer count: {result.asking_consumed_answer_count_before} -> {result.asking_consumed_answer_count_after}",
        "",
        "Execution boundary:",
        f"- Consumes child answers at asking node: {result.consumes_child_answers_at_asking_node}",
        f"- Mutates asking node state: {result.mutates_asking_node_state}",
        f"- Marks child answer packets consumed: {result.marks_child_answer_packets_consumed}",
        f"- Stores consumed answers on asking node: {result.stores_consumed_answers_on_asking_node}",
        f"- Answers child questions: {result.answers_child_questions}",
        f"- Builds child answer packets: {result.builds_child_answer_packets}",
        f"- Marks prerequisites complete: {result.marks_prerequisites_complete}",
        f"- Rolls up workflow readiness: {result.rolls_up_workflow_readiness}",
        f"- Creates leaf tasks: {result.creates_leaf_tasks}",
        f"- Executes leaf tasks: {result.executes_leaf_tasks}",
        f"- Consumes leaf results: {result.consumes_leaf_results}",
        f"- Builds original parent uphill answer: {result.builds_original_parent_uphill_answer}",
        f"- Creates RuntimeTasks: {result.creates_runtime_tasks}",
        f"- Mutates RuntimeTopology: {result.mutates_runtime_topology}",
        f"- Mutates ObjectiveTree structure: {result.mutates_objective_tree_structure}",
        f"- Recursive execution started: {result.recursive_execution_started}",
    ]

    if result.consumed_answer_packet_ids:
        lines.extend(["", "Consumed child answer packet ids:"])
        lines.extend(f"- {packet_id}" for packet_id in result.consumed_answer_packet_ids)

    if result.prerequisite_ids_ready_for_completion:
        lines.extend(["", "Prerequisite ids ready for completion:"])
        lines.extend(f"- {prereq_id}" for prereq_id in result.prerequisite_ids_ready_for_completion)

    if result.consumption_records:
        lines.extend(["", "Consumption records:"])

        for record in result.consumption_records:
            lines.append(
                f"- {record.child_node_label}: {record.answer_packet_id}"
            )
            lines.append(f"  Consumed: {record.consumed}")
            lines.append(f"  Routed question: {record.routed_question_id}")
            lines.append(f"  Prerequisite id: {record.prerequisite_id}")
            lines.append(f"  Prerequisite ready: {record.prerequisite_completion_ready}")
            lines.append(f"  Prerequisite completion deferred: {record.prerequisite_completion_deferred}")

            if record.blocking_flags:
                lines.append(
                    "  Blocking flags: "
                    + ", ".join(record.blocking_flags)
                )

    if result.message:
        lines.extend(["", "Message:", result.message])

    if result.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in result.blocking_flags)

    if result.warning_flags:
        lines.extend(["", "Warning flags:"])
        lines.extend(f"- {flag}" for flag in result.warning_flags)

    return "\n".join(lines).strip()


def objective_agent_child_answer_consumption_runtime_boundary_summary() -> list[str]:
    return [
        "V5.24.4 consumes routed child answer packets at the asking node.",
        "It reads V5.24.3 child answer packet runtime results.",
        "It uses the existing V5.21.5 parent answer consumption helper.",
        "It applies child answer packets to the asking/source ObjectiveAgent state.",
        "It marks child answer packets consumed by the asking node.",
        "It records which child-question prerequisite ids are ready for completion.",
        "It does not build child answer packets.",
        "It does not answer child questions.",
        "It does not mark workflow prerequisites complete.",
        "It does not roll up workflow readiness.",
        "It does not create leaf tasks.",
        "It does not execute leaf tasks.",
        "It does not consume leaf results.",
        "It does not build uphill answers for the original parent.",
        "It does not create RuntimeTasks.",
        "It does not mutate RuntimeTopology.",
        "It does not mutate ObjectiveTree structure.",
        "It does not start recursive execution.",
        "No live AI/provider call.",
        "No Artificial Judgment routing/control.",
        f"Answer consumption helper version: {OBJECTIVE_AGENT_DOWNHILL_ANSWER_CONSUMPTION_VERSION}.",
    ]