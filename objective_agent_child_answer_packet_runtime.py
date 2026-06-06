from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from objective_agent_child_question_answer_context import (
    OBJECTIVE_AGENT_CHILD_QUESTION_ANSWER_CONTEXT_STATUS_READY,
    ObjectiveAgentPendingChildQuestionAnswerContext,
    ObjectiveAgentPendingChildQuestionAnswerContextReport,
)
from objective_agent_downhill_answer import (
    OBJECTIVE_AGENT_DOWNHILL_ANSWER_VERSION,
    ObjectiveAgentDownhillAnswerBuildResult,
    build_downhill_answer_packet_for_target_agent,
)
from objective_agent_downhill_question_router import (
    get_pending_downhill_questions_from_state,
)
from objective_agent_registry import (
    ObjectiveAgentRegistry,
    get_objective_agent_state_for_node,
    make_objective_agent_registry,
    validate_objective_agent_registry,
)


# ============================================================
# PROJECT CRANKSHAFT V5.24.3
# CHILD ANSWERS ROUTED QUESTION
# ============================================================
#
# What this module does:
# - Reads V5.24.2 pending child-question answer contexts.
# - Builds answer packets from each child agent for its routed pending question.
# - Marks each routed pending child question answered on the child agent state.
# - Preserves the planned-question/prerequisite mapping for later parent
#   consumption and readiness rollup.
#
# Boundary:
# - Child answer packet build only.
# - Builds child answer packets for routed child questions.
# - Mutates child ObjectiveAgent states by storing answer packets.
# - Marks routed pending child questions answered on child states.
# - Does not consume child answers at the asking/source node.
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


OBJECTIVE_AGENT_CHILD_ANSWER_PACKET_RUNTIME_VERSION = (
    "v5_24_3_child_answers_routed_question"
)

OBJECTIVE_AGENT_CHILD_ANSWER_PACKET_RUNTIME_STATUS_BUILT = (
    "child_answer_packets_built"
)
OBJECTIVE_AGENT_CHILD_ANSWER_PACKET_RUNTIME_STATUS_BLOCKED = (
    "child_answer_packet_build_blocked"
)

OBJECTIVE_AGENT_CHILD_ANSWER_PACKET_RUNTIME_KIND = (
    "child_answer_packet_runtime"
)


@dataclass(frozen=True)
class ObjectiveAgentChildAnswerPacketRecord:
    answer_record_id: str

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
    answer_direction: str = "uphill"
    answer_summary: str = ""

    child_pending_answer_count_before: int = 0
    child_pending_answer_count_after: int = 0

    answer_build_attempted: bool = False
    answer_packet_built: bool = False
    pending_question_marked_answered: bool = False

    expected_parent_consumption_ref: str = ""
    expected_completion_event: str = "asking_node_consumes_child_answer"

    prerequisite_completion_deferred: bool = True
    parent_consumption_deferred: bool = True
    readiness_rollup_deferred: bool = True

    route_execution_is_sufficient_for_completion: bool = False
    would_mark_prerequisite_complete_now: bool = False

    answer_build_result: Optional[ObjectiveAgentDownhillAnswerBuildResult] = None

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)

        if self.answer_build_result is not None:
            payload["answer_build_result"] = self.answer_build_result.to_dict()

        return payload


@dataclass(frozen=True)
class ObjectiveAgentChildAnswerPacketRuntimeResult:
    version: str
    built: bool

    result_id: str
    result_kind: str
    status: str

    tree_id: str
    asking_node_id: str
    asking_node_label: str
    asking_agent_id: str = ""

    answer_context_report_id: str = ""
    source_route_execution_id: str = ""
    parent_question_id: str = ""

    answer_context_count: int = 0
    attempted_answer_count: int = 0
    built_answer_count: int = 0
    blocked_answer_count: int = 0

    answer_packet_ids: list[str] = field(default_factory=list)
    answer_records: list[ObjectiveAgentChildAnswerPacketRecord] = field(
        default_factory=list
    )

    updated_registry: Optional[ObjectiveAgentRegistry] = None
    registry_valid: bool = False
    registry_state_count_before: int = 0
    registry_state_count_after: int = 0

    # V5.24.3 intended mutation.
    answers_child_questions: bool = False
    builds_child_answer_packets: bool = False
    mutates_child_agent_states: bool = False
    marks_child_questions_answered: bool = False

    # Protected boundaries.
    consumes_child_answers_at_asking_node: bool = False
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

        payload["answer_records"] = [
            record.to_dict()
            for record in self.answer_records
        ]

        if self.updated_registry is not None:
            payload["updated_registry"] = self.updated_registry.to_dict()

        return payload


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _tree_id(tree: Any) -> str:
    return _clean_text(getattr(tree, "tree_id", ""))


def _pending_answer_count(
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

    return len(
        [
            payload
            for payload in get_pending_downhill_questions_from_state(state)
            if _clean_text(payload.get("answer_status", "")) != "answered"
        ]
    )


def validate_child_answer_packet_runtime_inputs(
    *,
    tree: Any,
    registry: Optional[ObjectiveAgentRegistry],
    answer_context_report: Optional[ObjectiveAgentPendingChildQuestionAnswerContextReport],
) -> list[str]:
    blockers: list[str] = []

    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        blockers.append("missing_objective_tree")

    if registry is None:
        blockers.append("missing_objective_agent_registry")

    if answer_context_report is None:
        return blockers + ["missing_pending_child_question_answer_context_report"]

    if not answer_context_report.built:
        blockers.append("pending_child_question_answer_context_report_not_built")

    if answer_context_report.status != OBJECTIVE_AGENT_CHILD_QUESTION_ANSWER_CONTEXT_STATUS_READY:
        blockers.append("pending_child_question_answer_context_status_not_ready")

    if not list(answer_context_report.answer_contexts or []):
        blockers.append("missing_pending_child_question_answer_contexts")

    if answer_context_report.ready_answer_context_count != answer_context_report.answer_context_count:
        blockers.append("not_all_child_answer_contexts_ready")

    if not _clean_text(answer_context_report.asking_node_id):
        blockers.append("missing_asking_node_id")

    if not _clean_text(answer_context_report.parent_question_id):
        blockers.append("missing_parent_question_id")

    return blockers


def _build_child_answer_packet_for_context(
    *,
    tree: Any,
    registry: ObjectiveAgentRegistry,
    context: ObjectiveAgentPendingChildQuestionAnswerContext,
    answer_packet_id_prefix: str,
    built_at: Optional[str],
    answered_at: Optional[str],
) -> tuple[ObjectiveAgentRegistry, ObjectiveAgentChildAnswerPacketRecord]:
    pending_before = _pending_answer_count(
        registry=registry,
        node_id=context.child_node_id,
    )

    packet_id = (
        f"{_clean_text(answer_packet_id_prefix)}_{context.routed_question_id}"
        if _clean_text(answer_packet_id_prefix)
        else f"v5_24_3_child_answer_packet_{context.routed_question_id}"
    )

    registry, answer_build_result = build_downhill_answer_packet_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=context.child_node_id,
        selected_question_id=context.routed_question_id,
        answer_packet_id=packet_id,
        built_at=built_at,
        answered_at=answered_at,
    )

    pending_after = _pending_answer_count(
        registry=registry,
        node_id=context.child_node_id,
    )

    answer_packet_built = bool(
        answer_build_result.built
        and answer_build_result.answer_packet_built
        and answer_build_result.answer_packet is not None
    )

    blocking_flags = list(answer_build_result.blocking_flags)
    warning_flags = list(answer_build_result.warning_flags)

    return (
        registry,
        ObjectiveAgentChildAnswerPacketRecord(
            answer_record_id=f"child_answer_record_{context.routed_question_id}",
            planned_question_id=context.planned_question_id,
            routed_question_id=context.routed_question_id,
            prerequisite_id=context.prerequisite_id,
            completion_target_id=context.completion_target_id,
            answer_context_id=context.answer_context_id,
            asking_node_id=context.asking_node_id,
            asking_node_label=context.asking_node_label,
            asking_agent_id=context.asking_agent_id,
            child_node_id=context.child_node_id,
            child_node_label=context.child_node_label,
            child_agent_id=context.child_agent_id,
            answer_packet_id=answer_build_result.answer_packet_id,
            answer_direction=answer_build_result.answer_direction,
            answer_summary=answer_build_result.answer_summary,
            child_pending_answer_count_before=pending_before,
            child_pending_answer_count_after=pending_after,
            answer_build_attempted=True,
            answer_packet_built=answer_packet_built,
            pending_question_marked_answered=bool(
                answer_build_result.pending_question_marked_answered
            ),
            expected_parent_consumption_ref=context.expected_parent_consumption_ref,
            expected_completion_event=context.expected_completion_event,
            prerequisite_completion_deferred=True,
            parent_consumption_deferred=True,
            readiness_rollup_deferred=True,
            route_execution_is_sufficient_for_completion=False,
            would_mark_prerequisite_complete_now=False,
            answer_build_result=answer_build_result,
            warning_flags=warning_flags,
            blocking_flags=blocking_flags,
        ),
    )


def build_child_answer_packets_for_pending_contexts(
    *,
    tree: Any,
    registry: Optional[ObjectiveAgentRegistry],
    answer_context_report: Optional[ObjectiveAgentPendingChildQuestionAnswerContextReport],
    result_id: str = "",
    answer_packet_id_prefix: str = "",
    built_at: Optional[str] = None,
    answered_at: Optional[str] = None,
) -> tuple[ObjectiveAgentRegistry, ObjectiveAgentChildAnswerPacketRuntimeResult]:
    """
    Build child answer packets for V5.24.2 pending child-question contexts.

    This answers the routed child questions at the child agents. It does not
    consume those child answers at the asking/source node.
    """

    current_registry = registry or make_objective_agent_registry()
    registry_state_count_before = len(current_registry.states_by_node_id)

    input_blockers = validate_child_answer_packet_runtime_inputs(
        tree=tree,
        registry=current_registry,
        answer_context_report=answer_context_report,
    )

    registry_validation = validate_objective_agent_registry(current_registry)

    if input_blockers or answer_context_report is None:
        return (
            current_registry,
            ObjectiveAgentChildAnswerPacketRuntimeResult(
                version=OBJECTIVE_AGENT_CHILD_ANSWER_PACKET_RUNTIME_VERSION,
                built=False,
                result_id=(
                    _clean_text(result_id)
                    or "child_answer_packet_runtime_blocked"
                ),
                result_kind=OBJECTIVE_AGENT_CHILD_ANSWER_PACKET_RUNTIME_KIND,
                status=OBJECTIVE_AGENT_CHILD_ANSWER_PACKET_RUNTIME_STATUS_BLOCKED,
                tree_id=_tree_id(tree),
                asking_node_id=_clean_text(
                    getattr(answer_context_report, "asking_node_id", "")
                ),
                asking_node_label=_clean_text(
                    getattr(answer_context_report, "asking_node_label", "")
                ),
                asking_agent_id=_clean_text(
                    getattr(answer_context_report, "asking_agent_id", "")
                ),
                answer_context_report_id=_clean_text(
                    getattr(answer_context_report, "report_id", "")
                ),
                source_route_execution_id=_clean_text(
                    getattr(answer_context_report, "source_route_execution_id", "")
                ),
                parent_question_id=_clean_text(
                    getattr(answer_context_report, "parent_question_id", "")
                ),
                updated_registry=current_registry,
                registry_valid=registry_validation.is_valid,
                registry_state_count_before=registry_state_count_before,
                registry_state_count_after=len(current_registry.states_by_node_id),
                message="Cannot build child answer packets: inputs are invalid.",
                warning_flags=list(registry_validation.warning_flags),
                blocking_flags=[
                    *input_blockers,
                    *list(registry_validation.blocking_flags),
                ],
            ),
        )

    answer_records: list[ObjectiveAgentChildAnswerPacketRecord] = []

    for context in list(answer_context_report.answer_contexts or []):
        current_registry, record = _build_child_answer_packet_for_context(
            tree=tree,
            registry=current_registry,
            context=context,
            answer_packet_id_prefix=answer_packet_id_prefix,
            built_at=built_at,
            answered_at=answered_at,
        )
        answer_records.append(record)

    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    for record in answer_records:
        warning_flags.extend(record.warning_flags)
        blocking_flags.extend(record.blocking_flags)

    attempted_count = len(
        [
            record
            for record in answer_records
            if record.answer_build_attempted
        ]
    )
    built_count = len(
        [
            record
            for record in answer_records
            if record.answer_packet_built
        ]
    )
    blocked_count = len(
        [
            record
            for record in answer_records
            if not record.answer_packet_built
        ]
    )

    answer_packet_ids = [
        record.answer_packet_id
        for record in answer_records
        if record.answer_packet_id
    ]

    registry_validation = validate_objective_agent_registry(current_registry)

    built = bool(
        answer_records
        and built_count == len(answer_records)
        and not blocking_flags
        and registry_validation.is_valid
    )

    return (
        current_registry,
        ObjectiveAgentChildAnswerPacketRuntimeResult(
            version=OBJECTIVE_AGENT_CHILD_ANSWER_PACKET_RUNTIME_VERSION,
            built=built,
            result_id=(
                _clean_text(result_id)
                or f"child_answer_packet_runtime_{answer_context_report.report_id}"
            ),
            result_kind=OBJECTIVE_AGENT_CHILD_ANSWER_PACKET_RUNTIME_KIND,
            status=(
                OBJECTIVE_AGENT_CHILD_ANSWER_PACKET_RUNTIME_STATUS_BUILT
                if built
                else OBJECTIVE_AGENT_CHILD_ANSWER_PACKET_RUNTIME_STATUS_BLOCKED
            ),
            tree_id=answer_context_report.tree_id or _tree_id(tree),
            asking_node_id=answer_context_report.asking_node_id,
            asking_node_label=answer_context_report.asking_node_label,
            asking_agent_id=answer_context_report.asking_agent_id,
            answer_context_report_id=answer_context_report.report_id,
            source_route_execution_id=answer_context_report.source_route_execution_id,
            parent_question_id=answer_context_report.parent_question_id,
            answer_context_count=answer_context_report.answer_context_count,
            attempted_answer_count=attempted_count,
            built_answer_count=built_count,
            blocked_answer_count=blocked_count,
            answer_packet_ids=answer_packet_ids,
            answer_records=answer_records,
            updated_registry=current_registry,
            registry_valid=registry_validation.is_valid,
            registry_state_count_before=registry_state_count_before,
            registry_state_count_after=len(current_registry.states_by_node_id),
            answers_child_questions=built,
            builds_child_answer_packets=built,
            mutates_child_agent_states=built,
            marks_child_questions_answered=built,
            consumes_child_answers_at_asking_node=False,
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
                f"Built {built_count} child answer packet(s) for routed child questions."
                if built
                else "Child answer packet runtime did not complete cleanly."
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


def format_child_answer_packet_runtime_result(
    result: ObjectiveAgentChildAnswerPacketRuntimeResult,
) -> str:
    lines = [
        "CHILD ANSWER PACKET RUNTIME",
        "===========================",
        f"Version: {result.version}",
        f"Built: {result.built}",
        f"Status: {result.status}",
        f"Asking node: {result.asking_node_label} [{result.asking_agent_id}]",
        f"Parent question id: {result.parent_question_id}",
        f"Answer context report: {result.answer_context_report_id}",
        f"Answer contexts: {result.answer_context_count}",
        f"Attempted answers: {result.attempted_answer_count}",
        f"Built answers: {result.built_answer_count}",
        f"Blocked answers: {result.blocked_answer_count}",
        "",
        "Execution boundary:",
        f"- Answers child questions: {result.answers_child_questions}",
        f"- Builds child answer packets: {result.builds_child_answer_packets}",
        f"- Mutates child agent states: {result.mutates_child_agent_states}",
        f"- Marks child questions answered: {result.marks_child_questions_answered}",
        f"- Consumes child answers at asking node: {result.consumes_child_answers_at_asking_node}",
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

    if result.answer_packet_ids:
        lines.extend(["", "Answer packet ids:"])
        lines.extend(f"- {packet_id}" for packet_id in result.answer_packet_ids)

    if result.answer_records:
        lines.extend(["", "Answer records:"])

        for record in result.answer_records:
            lines.append(
                f"- {record.child_node_label}: {record.routed_question_id}"
            )
            lines.append(f"  Answer packet: {record.answer_packet_id}")
            lines.append(f"  Planned question: {record.planned_question_id}")
            lines.append(f"  Prerequisite id: {record.prerequisite_id}")
            lines.append(f"  Pending answers: {record.child_pending_answer_count_before} -> {record.child_pending_answer_count_after}")
            lines.append(f"  Marked answered: {record.pending_question_marked_answered}")
            lines.append(f"  Parent consumption deferred: {record.parent_consumption_deferred}")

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


def objective_agent_child_answer_packet_runtime_boundary_summary() -> list[str]:
    return [
        "V5.24.3 builds child answer packets for routed child-question contexts.",
        "It reads V5.24.2 pending child-question answer contexts.",
        "It uses the existing V5.21.4 deterministic downhill answer packet builder.",
        "It marks routed child questions answered on child agent states.",
        "It stores answer packets on child agent states.",
        "It preserves planned-question and prerequisite linkage for later consumption.",
        "It does not consume child answers at the asking node.",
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
        f"Answer packet helper version: {OBJECTIVE_AGENT_DOWNHILL_ANSWER_VERSION}.",
    ]