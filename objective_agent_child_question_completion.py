from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from objective_agent_child_question_route_execution import (
    OBJECTIVE_AGENT_CHILD_QUESTION_ROUTE_EXECUTION_STATUS_ROUTED,
    ObjectiveAgentPlannedChildQuestionRoutingExecutionResult,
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
# PROJECT CRANKSHAFT V5.24.1
# CHILD QUESTION COMPLETION CONTRACT
# ============================================================
#
# What this module does:
# - Defines the completion contract for routed planned child questions.
# - Reads V5.23.4 planned child-question route execution results.
# - Maps each routed child question back to the planned prerequisite it will
#   eventually complete.
# - Proves that routing alone is not final prerequisite completion.
# - Declares the expected completion path:
#     routed child question
#     -> child answer packet
#     -> asking/source node consumes child answer
#     -> child-question prerequisite becomes complete.
#
# Boundary:
# - Contract/report only.
# - Does not answer child questions.
# - Does not build answer packets.
# - Does not consume answers at the asking/source node.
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


OBJECTIVE_AGENT_CHILD_QUESTION_COMPLETION_VERSION = (
    "v5_24_1_child_question_completion_contract"
)

OBJECTIVE_AGENT_CHILD_QUESTION_COMPLETION_STATUS_READY = (
    "child_question_completion_contract_ready"
)
OBJECTIVE_AGENT_CHILD_QUESTION_COMPLETION_STATUS_BLOCKED = (
    "child_question_completion_contract_blocked"
)

OBJECTIVE_AGENT_CHILD_QUESTION_COMPLETION_KIND = (
    "child_question_completion_contract"
)


@dataclass(frozen=True)
class ObjectiveAgentChildQuestionCompletionTarget:
    completion_target_id: str

    planned_question_id: str
    routed_question_id: str
    prerequisite_id: str

    asking_node_id: str
    asking_node_label: str
    asking_agent_id: str = ""

    child_node_id: str = ""
    child_node_label: str = ""
    child_agent_id: str = ""

    parent_question_id: str = ""
    routed_prerequisite_ref: str = ""
    source_route_execution_id: str = ""

    child_question_is_routed: bool = False
    child_question_pending_on_child: bool = False
    child_is_current_immediate_child: bool = False

    child_answer_required: bool = True
    child_answer_packet_expected: bool = True
    asking_node_consumption_required: bool = True

    expected_child_answer_direction: str = "uphill"
    expected_completion_event: str = "asking_node_consumes_child_answer"
    expected_answer_packet_ref: str = ""
    expected_parent_consumption_ref: str = ""

    route_execution_is_sufficient_for_completion: bool = False
    would_mark_prerequisite_complete_now: bool = False

    child_answer_generation_deferred: bool = True
    parent_consumption_deferred: bool = True
    readiness_rollup_deferred: bool = True

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentChildQuestionCompletionContractReport:
    version: str
    built: bool

    report_id: str
    report_kind: str
    status: str

    tree_id: str
    asking_node_id: str
    asking_node_label: str
    asking_agent_id: str = ""

    source_route_execution_id: str = ""
    source_route_execution_status: str = ""
    parent_question_id: str = ""

    routed_child_question_count: int = 0
    completion_target_count: int = 0
    blocked_completion_target_count: int = 0

    child_answer_required_count: int = 0
    parent_consumption_required_count: int = 0
    route_only_completion_count: int = 0

    completion_targets: list[ObjectiveAgentChildQuestionCompletionTarget] = field(
        default_factory=list
    )

    updated_registry: Optional[ObjectiveAgentRegistry] = None
    registry_valid: bool = False
    registry_state_count: int = 0

    # V5.24.1 is contract/report only.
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

        payload["completion_targets"] = [
            target.to_dict()
            for target in self.completion_targets
        ]

        if self.updated_registry is not None:
            payload["updated_registry"] = self.updated_registry.to_dict()

        return payload


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _tree_id(tree: Any) -> str:
    return _clean_text(getattr(tree, "tree_id", ""))


def _node_label(tree: Any, node_id: str) -> str:
    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        return ""

    cleaned_node_id = _clean_text(node_id)

    if cleaned_node_id not in tree.nodes_by_id:
        return ""

    node = tree.get_node(cleaned_node_id)
    return _clean_text(getattr(node, "label", "")) or cleaned_node_id


def _planned_question_id_from_routed_ref(value: str) -> str:
    cleaned = _clean_text(value)

    # V5.23.4 format:
    # planned_child_question:{planned_question_id}:question:{question_id}
    prefix = "planned_child_question:"
    marker = ":question:"

    if not cleaned.startswith(prefix):
        return ""

    remainder = cleaned[len(prefix):]

    if marker not in remainder:
        return remainder

    return remainder.split(marker, 1)[0]


def _prerequisite_id_for_planned_question(planned_question_id: str) -> str:
    return f"prereq_child_question_{_clean_text(planned_question_id)}"


def _is_current_immediate_child(
    *,
    tree: Any,
    asking_node_id: str,
    child_node_id: str,
) -> bool:
    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        return False

    cleaned_asking_node_id = _clean_text(asking_node_id)
    cleaned_child_node_id = _clean_text(child_node_id)

    if cleaned_asking_node_id not in tree.nodes_by_id:
        return False

    asking_node = tree.get_node(cleaned_asking_node_id)
    child_ids = list(getattr(asking_node, "child_objective_node_ids", []) or [])

    return cleaned_child_node_id in child_ids


def _pending_question_exists_on_child(
    *,
    registry: ObjectiveAgentRegistry,
    child_node_id: str,
    question_id: str,
) -> bool:
    child_state = get_objective_agent_state_for_node(
        registry,
        child_node_id,
    )

    if child_state is None:
        return False

    pending_questions = get_pending_downhill_questions_from_state(child_state)

    return any(
        _clean_text(question.get("question_id", "")) == _clean_text(question_id)
        for question in pending_questions
    )


def validate_child_question_completion_contract_inputs(
    *,
    tree: Any,
    registry: Optional[ObjectiveAgentRegistry],
    route_execution_result: Optional[ObjectiveAgentPlannedChildQuestionRoutingExecutionResult],
) -> list[str]:
    blockers: list[str] = []

    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        blockers.append("missing_objective_tree")

    if registry is None:
        blockers.append("missing_objective_agent_registry")

    if route_execution_result is None:
        return blockers + ["missing_child_question_route_execution_result"]

    if not route_execution_result.executed:
        blockers.append("child_question_route_execution_not_executed")

    if route_execution_result.status != OBJECTIVE_AGENT_CHILD_QUESTION_ROUTE_EXECUTION_STATUS_ROUTED:
        blockers.append("child_question_route_execution_status_not_routed")

    if not list(route_execution_result.route_records or []):
        blockers.append("missing_child_question_route_records")

    if not list(route_execution_result.routed_prerequisite_refs or []):
        blockers.append("missing_routed_prerequisite_refs")

    if not _clean_text(route_execution_result.source_node_id):
        blockers.append("missing_asking_node_id")

    if not _clean_text(route_execution_result.parent_question_id):
        blockers.append("missing_parent_question_id")

    return blockers


def build_child_question_completion_target(
    *,
    tree: Any,
    registry: ObjectiveAgentRegistry,
    route_execution_result: ObjectiveAgentPlannedChildQuestionRoutingExecutionResult,
    route_record: Any,
) -> ObjectiveAgentChildQuestionCompletionTarget:
    planned_question_id = _clean_text(route_record.planned_question_id)
    routed_question_id = _clean_text(route_record.question_id)
    routed_prerequisite_ref = _clean_text(route_record.prerequisite_ref)

    if not planned_question_id:
        planned_question_id = _planned_question_id_from_routed_ref(
            routed_prerequisite_ref
        )

    prerequisite_id = _prerequisite_id_for_planned_question(planned_question_id)

    blocking_flags = list(getattr(route_record, "blocking_flags", []) or [])
    warning_flags = list(getattr(route_record, "warning_flags", []) or [])

    child_question_pending = _pending_question_exists_on_child(
        registry=registry,
        child_node_id=route_record.target_node_id,
        question_id=routed_question_id,
    )

    child_is_immediate = _is_current_immediate_child(
        tree=tree,
        asking_node_id=route_execution_result.source_node_id,
        child_node_id=route_record.target_node_id,
    )

    if not planned_question_id:
        blocking_flags.append("missing_planned_question_id")

    if not routed_question_id:
        blocking_flags.append("missing_routed_question_id")

    if not child_question_pending:
        blocking_flags.append(f"routed_question_not_pending_on_child:{routed_question_id}")

    if not child_is_immediate:
        blocking_flags.append(f"child_not_current_immediate_child:{route_record.target_node_id}")

    return ObjectiveAgentChildQuestionCompletionTarget(
        completion_target_id=(
            f"child_question_completion_target_{planned_question_id or routed_question_id}"
        ),
        planned_question_id=planned_question_id,
        routed_question_id=routed_question_id,
        prerequisite_id=prerequisite_id,
        asking_node_id=_clean_text(route_execution_result.source_node_id),
        asking_node_label=_clean_text(route_execution_result.source_node_label),
        asking_agent_id=_clean_text(route_execution_result.source_agent_id),
        child_node_id=_clean_text(route_record.target_node_id),
        child_node_label=_clean_text(route_record.target_node_label),
        child_agent_id=_clean_text(route_record.target_agent_id),
        parent_question_id=_clean_text(route_execution_result.parent_question_id),
        routed_prerequisite_ref=routed_prerequisite_ref,
        source_route_execution_id=_clean_text(route_execution_result.execution_id),
        child_question_is_routed=bool(route_record.routed),
        child_question_pending_on_child=child_question_pending,
        child_is_current_immediate_child=child_is_immediate,
        child_answer_required=True,
        child_answer_packet_expected=True,
        asking_node_consumption_required=True,
        expected_child_answer_direction="uphill",
        expected_completion_event="asking_node_consumes_child_answer",
        expected_answer_packet_ref=f"expected_child_answer_packet_for_{routed_question_id}",
        expected_parent_consumption_ref=f"expected_parent_consumption_for_{routed_question_id}",
        route_execution_is_sufficient_for_completion=False,
        would_mark_prerequisite_complete_now=False,
        child_answer_generation_deferred=True,
        parent_consumption_deferred=True,
        readiness_rollup_deferred=True,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )


def build_child_question_completion_contract_report(
    *,
    tree: Any,
    registry: Optional[ObjectiveAgentRegistry],
    route_execution_result: Optional[ObjectiveAgentPlannedChildQuestionRoutingExecutionResult],
    report_id: str = "",
) -> ObjectiveAgentChildQuestionCompletionContractReport:
    current_registry = registry or make_objective_agent_registry()

    input_blockers = validate_child_question_completion_contract_inputs(
        tree=tree,
        registry=current_registry,
        route_execution_result=route_execution_result,
    )

    registry_validation = validate_objective_agent_registry(current_registry)

    if input_blockers or route_execution_result is None:
        return ObjectiveAgentChildQuestionCompletionContractReport(
            version=OBJECTIVE_AGENT_CHILD_QUESTION_COMPLETION_VERSION,
            built=False,
            report_id=(
                _clean_text(report_id)
                or "child_question_completion_contract_blocked"
            ),
            report_kind=OBJECTIVE_AGENT_CHILD_QUESTION_COMPLETION_KIND,
            status=OBJECTIVE_AGENT_CHILD_QUESTION_COMPLETION_STATUS_BLOCKED,
            tree_id=_tree_id(tree),
            asking_node_id=_clean_text(
                getattr(route_execution_result, "source_node_id", "")
            ),
            asking_node_label=_clean_text(
                getattr(route_execution_result, "source_node_label", "")
            ),
            asking_agent_id=_clean_text(
                getattr(route_execution_result, "source_agent_id", "")
            ),
            source_route_execution_id=_clean_text(
                getattr(route_execution_result, "execution_id", "")
            ),
            source_route_execution_status=_clean_text(
                getattr(route_execution_result, "status", "")
            ),
            parent_question_id=_clean_text(
                getattr(route_execution_result, "parent_question_id", "")
            ),
            updated_registry=current_registry,
            registry_valid=registry_validation.is_valid,
            registry_state_count=len(current_registry.states_by_node_id),
            message="Cannot build child-question completion contract: inputs are invalid.",
            warning_flags=list(registry_validation.warning_flags),
            blocking_flags=[
                *input_blockers,
                *list(registry_validation.blocking_flags),
            ],
        )

    completion_targets = [
        build_child_question_completion_target(
            tree=tree,
            registry=current_registry,
            route_execution_result=route_execution_result,
            route_record=route_record,
        )
        for route_record in list(route_execution_result.route_records or [])
        if route_record.routed
    ]

    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    for target in completion_targets:
        warning_flags.extend(target.warning_flags)
        blocking_flags.extend(target.blocking_flags)

    child_answer_required_count = len(
        [
            target
            for target in completion_targets
            if target.child_answer_required
        ]
    )
    parent_consumption_required_count = len(
        [
            target
            for target in completion_targets
            if target.asking_node_consumption_required
        ]
    )
    route_only_completion_count = len(
        [
            target
            for target in completion_targets
            if target.route_execution_is_sufficient_for_completion
        ]
    )
    blocked_target_count = len(
        [
            target
            for target in completion_targets
            if target.blocking_flags
        ]
    )

    built = bool(
        completion_targets
        and not blocking_flags
        and registry_validation.is_valid
    )

    return ObjectiveAgentChildQuestionCompletionContractReport(
        version=OBJECTIVE_AGENT_CHILD_QUESTION_COMPLETION_VERSION,
        built=built,
        report_id=(
            _clean_text(report_id)
            or f"child_question_completion_contract_{route_execution_result.execution_id}"
        ),
        report_kind=OBJECTIVE_AGENT_CHILD_QUESTION_COMPLETION_KIND,
        status=(
            OBJECTIVE_AGENT_CHILD_QUESTION_COMPLETION_STATUS_READY
            if built
            else OBJECTIVE_AGENT_CHILD_QUESTION_COMPLETION_STATUS_BLOCKED
        ),
        tree_id=_clean_text(route_execution_result.tree_id) or _tree_id(tree),
        asking_node_id=_clean_text(route_execution_result.source_node_id),
        asking_node_label=(
            _clean_text(route_execution_result.source_node_label)
            or _node_label(tree, route_execution_result.source_node_id)
        ),
        asking_agent_id=_clean_text(route_execution_result.source_agent_id),
        source_route_execution_id=_clean_text(route_execution_result.execution_id),
        source_route_execution_status=_clean_text(route_execution_result.status),
        parent_question_id=_clean_text(route_execution_result.parent_question_id),
        routed_child_question_count=int(route_execution_result.routed_route_count or 0),
        completion_target_count=len(completion_targets),
        blocked_completion_target_count=blocked_target_count,
        child_answer_required_count=child_answer_required_count,
        parent_consumption_required_count=parent_consumption_required_count,
        route_only_completion_count=route_only_completion_count,
        completion_targets=completion_targets,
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
            f"Built {len(completion_targets)} child-question completion target(s). "
            "Routing is not final prerequisite completion; child answers must be consumed."
            if built
            else "Child-question completion contract was blocked."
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


def format_child_question_completion_contract_report(
    report: ObjectiveAgentChildQuestionCompletionContractReport,
) -> str:
    lines = [
        "CHILD QUESTION COMPLETION CONTRACT",
        "==================================",
        f"Version: {report.version}",
        f"Built: {report.built}",
        f"Status: {report.status}",
        f"Asking node: {report.asking_node_label} [{report.asking_agent_id}]",
        f"Parent question id: {report.parent_question_id}",
        f"Route execution id: {report.source_route_execution_id}",
        f"Routed child questions: {report.routed_child_question_count}",
        f"Completion targets: {report.completion_target_count}",
        f"Blocked targets: {report.blocked_completion_target_count}",
        f"Child answers required: {report.child_answer_required_count}",
        f"Parent consumptions required: {report.parent_consumption_required_count}",
        f"Route-only completions: {report.route_only_completion_count}",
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

    if report.completion_targets:
        lines.extend(["", "Completion targets:"])

        for target in report.completion_targets:
            lines.append(
                f"- {target.child_node_label}: {target.routed_question_id}"
            )
            lines.append(f"  Planned question: {target.planned_question_id}")
            lines.append(f"  Prerequisite id: {target.prerequisite_id}")
            lines.append(f"  Pending on child: {target.child_question_pending_on_child}")
            lines.append(f"  Completion event: {target.expected_completion_event}")
            lines.append(
                f"  Route sufficient for completion: "
                f"{target.route_execution_is_sufficient_for_completion}"
            )

            if target.blocking_flags:
                lines.append(
                    "  Blocking flags: "
                    + ", ".join(target.blocking_flags)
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


def objective_agent_child_question_completion_boundary_summary() -> list[str]:
    return [
        "V5.24.1 defines the completion contract for routed planned child questions.",
        "It reads V5.23.4 child-question route execution results.",
        "It maps routed child questions back to prerequisite ids.",
        "It states that routing alone is not final child-question prerequisite completion.",
        "A routed child-question prerequisite completes only after the child answer is consumed by the asking node.",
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