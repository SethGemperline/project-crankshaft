from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from objective_agent_child_question_completion import (
    OBJECTIVE_AGENT_CHILD_QUESTION_COMPLETION_STATUS_READY,
    ObjectiveAgentChildQuestionCompletionContractReport,
    ObjectiveAgentChildQuestionCompletionTarget,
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
# PROJECT CRANKSHAFT V5.24.2
# PENDING CHILD QUESTION ANSWER CONTEXT
# ============================================================
#
# What this module does:
# - Reads V5.24.1 child-question completion targets.
# - Loads the routed pending downhill question from each child agent state.
# - Packages each pending child question as an answerable child context.
# - Preserves the completion mapping:
#     planned question id
#     routed question id
#     prerequisite id
#     asking/source node
#     child node
#     expected answer direction
#
# Boundary:
# - Context/report only.
# - Does not answer child questions.
# - Does not build child answer packets.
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


OBJECTIVE_AGENT_CHILD_QUESTION_ANSWER_CONTEXT_VERSION = (
    "v5_24_2_pending_child_question_answer_context"
)

OBJECTIVE_AGENT_CHILD_QUESTION_ANSWER_CONTEXT_STATUS_READY = (
    "pending_child_question_answer_context_ready"
)
OBJECTIVE_AGENT_CHILD_QUESTION_ANSWER_CONTEXT_STATUS_BLOCKED = (
    "pending_child_question_answer_context_blocked"
)

OBJECTIVE_AGENT_CHILD_QUESTION_ANSWER_CONTEXT_KIND = (
    "pending_child_question_answer_context"
)


@dataclass(frozen=True)
class ObjectiveAgentPendingChildQuestionAnswerContext:
    answer_context_id: str

    planned_question_id: str
    routed_question_id: str
    prerequisite_id: str
    completion_target_id: str

    asking_node_id: str
    asking_node_label: str
    asking_agent_id: str = ""

    child_node_id: str = ""
    child_node_label: str = ""
    child_agent_id: str = ""

    parent_question_id: str = ""
    routed_prerequisite_ref: str = ""
    source_route_execution_id: str = ""

    question_kind: str = ""
    question_text: str = ""
    reason: str = ""
    requested_output: str = ""
    context_summary: str = ""

    child_state_present: bool = False
    pending_question_found: bool = False
    child_needs_answer_cycle: bool = False

    child_local_state_summary: str = ""
    child_latest_artifact_ref: str = ""

    expected_answer_direction: str = "uphill"
    expected_answer_packet_ref: str = ""
    expected_parent_consumption_ref: str = ""
    expected_completion_event: str = "asking_node_consumes_child_answer"

    ready_for_child_answer_packet: bool = False

    answer_generation_deferred: bool = True
    parent_consumption_deferred: bool = True
    prerequisite_completion_deferred: bool = True
    readiness_rollup_deferred: bool = True

    route_execution_is_sufficient_for_completion: bool = False
    would_mark_prerequisite_complete_now: bool = False

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentPendingChildQuestionAnswerContextReport:
    version: str
    built: bool

    report_id: str
    report_kind: str
    status: str

    tree_id: str
    asking_node_id: str
    asking_node_label: str
    asking_agent_id: str = ""

    completion_contract_report_id: str = ""
    source_route_execution_id: str = ""
    parent_question_id: str = ""

    completion_target_count: int = 0
    answer_context_count: int = 0
    ready_answer_context_count: int = 0
    blocked_answer_context_count: int = 0

    answer_contexts: list[ObjectiveAgentPendingChildQuestionAnswerContext] = field(
        default_factory=list
    )

    updated_registry: Optional[ObjectiveAgentRegistry] = None
    registry_valid: bool = False
    registry_state_count: int = 0

    # V5.24.2 is context/report only.
    answers_child_questions: bool = False
    builds_child_answer_packets: bool = False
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

        payload["answer_contexts"] = [
            context.to_dict()
            for context in self.answer_contexts
        ]

        if self.updated_registry is not None:
            payload["updated_registry"] = self.updated_registry.to_dict()

        return payload


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _tree_id(tree: Any) -> str:
    return _clean_text(getattr(tree, "tree_id", ""))


def _find_pending_question(
    *,
    registry: ObjectiveAgentRegistry,
    child_node_id: str,
    routed_question_id: str,
) -> dict[str, Any]:
    child_state = get_objective_agent_state_for_node(
        registry,
        child_node_id,
    )

    if child_state is None:
        return {}

    for question in get_pending_downhill_questions_from_state(child_state):
        if _clean_text(question.get("question_id", "")) == _clean_text(routed_question_id):
            return dict(question)

    return {}


def validate_pending_child_question_answer_context_inputs(
    *,
    tree: Any,
    registry: Optional[ObjectiveAgentRegistry],
    completion_report: Optional[ObjectiveAgentChildQuestionCompletionContractReport],
) -> list[str]:
    blockers: list[str] = []

    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        blockers.append("missing_objective_tree")

    if registry is None:
        blockers.append("missing_objective_agent_registry")

    if completion_report is None:
        return blockers + ["missing_child_question_completion_contract_report"]

    if not completion_report.built:
        blockers.append("child_question_completion_contract_not_built")

    if completion_report.status != OBJECTIVE_AGENT_CHILD_QUESTION_COMPLETION_STATUS_READY:
        blockers.append("child_question_completion_contract_status_not_ready")

    if not list(completion_report.completion_targets or []):
        blockers.append("missing_child_question_completion_targets")

    if not _clean_text(completion_report.asking_node_id):
        blockers.append("missing_asking_node_id")

    if not _clean_text(completion_report.parent_question_id):
        blockers.append("missing_parent_question_id")

    return blockers


def build_pending_child_question_answer_context(
    *,
    registry: ObjectiveAgentRegistry,
    target: ObjectiveAgentChildQuestionCompletionTarget,
) -> ObjectiveAgentPendingChildQuestionAnswerContext:
    warning_flags = list(target.warning_flags)
    blocking_flags = list(target.blocking_flags)

    child_state = get_objective_agent_state_for_node(
        registry,
        target.child_node_id,
    )

    pending_question = _find_pending_question(
        registry=registry,
        child_node_id=target.child_node_id,
        routed_question_id=target.routed_question_id,
    )

    child_state_present = child_state is not None
    pending_question_found = bool(pending_question)

    if not child_state_present:
        blocking_flags.append(f"missing_child_agent_state:{target.child_node_id}")

    if not pending_question_found:
        blocking_flags.append(
            f"pending_child_question_not_found:{target.routed_question_id}"
        )

    child_needs_answer_cycle = False

    if child_state is not None:
        child_needs_answer_cycle = bool(
            dict(child_state.metadata).get("needs_downhill_answer_cycle", False)
        )

    if not child_needs_answer_cycle:
        blocking_flags.append(
            f"child_not_marked_for_downhill_answer_cycle:{target.child_node_id}"
        )

    ready_for_child_answer_packet = bool(
        child_state_present
        and pending_question_found
        and child_needs_answer_cycle
        and not blocking_flags
    )

    return ObjectiveAgentPendingChildQuestionAnswerContext(
        answer_context_id=f"pending_child_answer_context_{target.routed_question_id}",
        planned_question_id=target.planned_question_id,
        routed_question_id=target.routed_question_id,
        prerequisite_id=target.prerequisite_id,
        completion_target_id=target.completion_target_id,
        asking_node_id=target.asking_node_id,
        asking_node_label=target.asking_node_label,
        asking_agent_id=target.asking_agent_id,
        child_node_id=target.child_node_id,
        child_node_label=target.child_node_label,
        child_agent_id=target.child_agent_id,
        parent_question_id=target.parent_question_id,
        routed_prerequisite_ref=target.routed_prerequisite_ref,
        source_route_execution_id=target.source_route_execution_id,
        question_kind=_clean_text(pending_question.get("question_kind", "")),
        question_text=_clean_text(pending_question.get("question_text", "")),
        reason=_clean_text(pending_question.get("reason", "")),
        requested_output=_clean_text(pending_question.get("requested_output", "")),
        context_summary=_clean_text(pending_question.get("context_summary", "")),
        child_state_present=child_state_present,
        pending_question_found=pending_question_found,
        child_needs_answer_cycle=child_needs_answer_cycle,
        child_local_state_summary=(
            _clean_text(child_state.local_state_summary)
            if child_state is not None
            else ""
        ),
        child_latest_artifact_ref=(
            _clean_text(child_state.latest_agent_artifact_ref)
            if child_state is not None
            else ""
        ),
        expected_answer_direction=target.expected_child_answer_direction,
        expected_answer_packet_ref=target.expected_answer_packet_ref,
        expected_parent_consumption_ref=target.expected_parent_consumption_ref,
        expected_completion_event=target.expected_completion_event,
        ready_for_child_answer_packet=ready_for_child_answer_packet,
        answer_generation_deferred=True,
        parent_consumption_deferred=True,
        prerequisite_completion_deferred=True,
        readiness_rollup_deferred=True,
        route_execution_is_sufficient_for_completion=False,
        would_mark_prerequisite_complete_now=False,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )


def build_pending_child_question_answer_context_report(
    *,
    tree: Any,
    registry: Optional[ObjectiveAgentRegistry],
    completion_report: Optional[ObjectiveAgentChildQuestionCompletionContractReport],
    report_id: str = "",
) -> ObjectiveAgentPendingChildQuestionAnswerContextReport:
    current_registry = registry or make_objective_agent_registry()

    input_blockers = validate_pending_child_question_answer_context_inputs(
        tree=tree,
        registry=current_registry,
        completion_report=completion_report,
    )

    registry_validation = validate_objective_agent_registry(current_registry)

    if input_blockers or completion_report is None:
        return ObjectiveAgentPendingChildQuestionAnswerContextReport(
            version=OBJECTIVE_AGENT_CHILD_QUESTION_ANSWER_CONTEXT_VERSION,
            built=False,
            report_id=(
                _clean_text(report_id)
                or "pending_child_question_answer_context_blocked"
            ),
            report_kind=OBJECTIVE_AGENT_CHILD_QUESTION_ANSWER_CONTEXT_KIND,
            status=OBJECTIVE_AGENT_CHILD_QUESTION_ANSWER_CONTEXT_STATUS_BLOCKED,
            tree_id=_tree_id(tree),
            asking_node_id=_clean_text(
                getattr(completion_report, "asking_node_id", "")
            ),
            asking_node_label=_clean_text(
                getattr(completion_report, "asking_node_label", "")
            ),
            asking_agent_id=_clean_text(
                getattr(completion_report, "asking_agent_id", "")
            ),
            completion_contract_report_id=_clean_text(
                getattr(completion_report, "report_id", "")
            ),
            source_route_execution_id=_clean_text(
                getattr(completion_report, "source_route_execution_id", "")
            ),
            parent_question_id=_clean_text(
                getattr(completion_report, "parent_question_id", "")
            ),
            updated_registry=current_registry,
            registry_valid=registry_validation.is_valid,
            registry_state_count=len(current_registry.states_by_node_id),
            message="Cannot build pending child-question answer contexts: inputs are invalid.",
            warning_flags=list(registry_validation.warning_flags),
            blocking_flags=[
                *input_blockers,
                *list(registry_validation.blocking_flags),
            ],
        )

    answer_contexts = [
        build_pending_child_question_answer_context(
            registry=current_registry,
            target=target,
        )
        for target in list(completion_report.completion_targets or [])
    ]

    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    for context in answer_contexts:
        warning_flags.extend(context.warning_flags)
        blocking_flags.extend(context.blocking_flags)

    ready_count = len(
        [
            context
            for context in answer_contexts
            if context.ready_for_child_answer_packet
        ]
    )
    blocked_count = len(
        [
            context
            for context in answer_contexts
            if not context.ready_for_child_answer_packet
        ]
    )

    built = bool(
        answer_contexts
        and ready_count == len(answer_contexts)
        and not blocking_flags
        and registry_validation.is_valid
    )

    return ObjectiveAgentPendingChildQuestionAnswerContextReport(
        version=OBJECTIVE_AGENT_CHILD_QUESTION_ANSWER_CONTEXT_VERSION,
        built=built,
        report_id=(
            _clean_text(report_id)
            or f"pending_child_question_answer_context_{completion_report.report_id}"
        ),
        report_kind=OBJECTIVE_AGENT_CHILD_QUESTION_ANSWER_CONTEXT_KIND,
        status=(
            OBJECTIVE_AGENT_CHILD_QUESTION_ANSWER_CONTEXT_STATUS_READY
            if built
            else OBJECTIVE_AGENT_CHILD_QUESTION_ANSWER_CONTEXT_STATUS_BLOCKED
        ),
        tree_id=completion_report.tree_id or _tree_id(tree),
        asking_node_id=completion_report.asking_node_id,
        asking_node_label=completion_report.asking_node_label,
        asking_agent_id=completion_report.asking_agent_id,
        completion_contract_report_id=completion_report.report_id,
        source_route_execution_id=completion_report.source_route_execution_id,
        parent_question_id=completion_report.parent_question_id,
        completion_target_count=completion_report.completion_target_count,
        answer_context_count=len(answer_contexts),
        ready_answer_context_count=ready_count,
        blocked_answer_context_count=blocked_count,
        answer_contexts=answer_contexts,
        updated_registry=current_registry,
        registry_valid=registry_validation.is_valid,
        registry_state_count=len(current_registry.states_by_node_id),
        answers_child_questions=False,
        builds_child_answer_packets=False,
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
            f"Built {len(answer_contexts)} pending child-question answer context(s)."
            if built
            else "Pending child-question answer context report was blocked."
        ),
        warning_flags=[
            *warning_flags,
            *list(registry_validation.warning_flags),
        ],
        blocking_flags=[
            *blocking_flags,
            *list(registry_validation.blocking_flags),
        ],
    )


def format_pending_child_question_answer_context_report(
    report: ObjectiveAgentPendingChildQuestionAnswerContextReport,
) -> str:
    lines = [
        "PENDING CHILD QUESTION ANSWER CONTEXT",
        "=====================================",
        f"Version: {report.version}",
        f"Built: {report.built}",
        f"Status: {report.status}",
        f"Asking node: {report.asking_node_label} [{report.asking_agent_id}]",
        f"Parent question id: {report.parent_question_id}",
        f"Completion contract: {report.completion_contract_report_id}",
        f"Completion targets: {report.completion_target_count}",
        f"Answer contexts: {report.answer_context_count}",
        f"Ready contexts: {report.ready_answer_context_count}",
        f"Blocked contexts: {report.blocked_answer_context_count}",
        "",
        "Execution boundary:",
        f"- Answers child questions: {report.answers_child_questions}",
        f"- Builds child answer packets: {report.builds_child_answer_packets}",
        f"- Consumes child answers at asking node: {report.consumes_child_answers_at_asking_node}",
        f"- Marks prerequisites complete: {report.marks_prerequisites_complete}",
        f"- Rolls up workflow readiness: {report.rolls_up_workflow_readiness}",
        f"- Creates leaf tasks: {report.creates_leaf_tasks}",
        f"- Executes leaf tasks: {report.executes_leaf_tasks}",
        f"- Consumes leaf results: {report.consumes_leaf_results}",
        f"- Builds original parent uphill answer: {report.builds_original_parent_uphill_answer}",
        f"- Creates RuntimeTasks: {report.creates_runtime_tasks}",
        f"- Mutates RuntimeTopology: {report.mutates_runtime_topology}",
        f"- Mutates ObjectiveTree structure: {report.mutates_objective_tree_structure}",
        f"- Recursive execution started: {report.recursive_execution_started}",
    ]

    if report.answer_contexts:
        lines.extend(["", "Answer contexts:"])

        for context in report.answer_contexts:
            lines.append(
                f"- {context.child_node_label}: {context.routed_question_id}"
            )
            lines.append(f"  Planned question: {context.planned_question_id}")
            lines.append(f"  Prerequisite id: {context.prerequisite_id}")
            lines.append(f"  Pending question found: {context.pending_question_found}")
            lines.append(f"  Child answer cycle: {context.child_needs_answer_cycle}")
            lines.append(f"  Ready for answer packet: {context.ready_for_child_answer_packet}")
            lines.append(f"  Question: {context.question_text}")

            if context.blocking_flags:
                lines.append(
                    "  Blocking flags: "
                    + ", ".join(context.blocking_flags)
                )

    if report.message:
        lines.extend(["", "Message:", report.message])

    if report.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in report.blocking_flags)

    if report.warning_flags:
        lines.extend(["", "Warning flags:"])
        lines.extend(f"- {flag}" for flag in report.warning_flags)

    return "\n".join(lines).strip()


def objective_agent_child_question_answer_context_boundary_summary() -> list[str]:
    return [
        "V5.24.2 builds answer contexts for pending routed child questions.",
        "It reads V5.24.1 child-question completion targets.",
        "It loads the pending routed downhill question from each child agent state.",
        "It preserves the planned question id, routed question id, and prerequisite id.",
        "It prepares the next slice to build child answer packets.",
        "It does not answer child questions.",
        "It does not build child answer packets.",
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
    ]