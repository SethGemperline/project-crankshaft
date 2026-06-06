from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from objective_agent_downhill_answer import (
    OBJECTIVE_AGENT_DOWNHILL_ANSWER_VERSION,
    ObjectiveAgentDownhillAnswerBuildResult,
    build_downhill_answer_packet_for_target_agent,
)
from objective_agent_prerequisite_readiness import (
    OBJECTIVE_AGENT_PREREQUISITE_READINESS_STATUS_READY,
    ObjectiveAgentPrerequisiteReadinessRollupResult,
)
from objective_agent_prerequisite_runtime import (
    OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_READY,
    OBJECTIVE_AGENT_PREREQUISITE_RUNTIME_VERSION,
    ObjectiveAgentBidirectionalGrowthWorkflowUnit,
    validate_bidirectional_growth_workflow_unit,
)
from objective_agent_registry import (
    ObjectiveAgentRegistry,
    get_objective_agent_state_for_node,
    make_objective_agent_registry,
    validate_objective_agent_registry,
)


# ============================================================
# PROJECT CRANKSHAFT V5.23.10
# READY WORKFLOW UPHILL ANSWER
# ============================================================
#
# What this module does:
# - Takes a V5.23.1 workflow that has become ready through V5.23.9 readiness.
# - Builds the owning agent's uphill answer packet for the original parent
#   downhill question.
# - Uses the existing V5.21.4 deterministic downhill-answer packet builder.
# - Marks the original pending parent question answered on the owning agent.
# - Stores the latest uphill answer packet on the owning agent state metadata.
#
# Boundary:
# - Uphill answer packet build only.
# - Builds a child/workstream-to-parent answer packet.
# - Mutates the answering ObjectiveAgent state by storing the answer packet.
# - Marks the selected pending parent question answered on the answering agent.
# - Refreshes existing node metadata through the V5.21.4 answer builder.
# - Does not consume the answer at the parent.
# - Does not route child questions.
# - Does not answer routed child questions below this agent.
# - Does not create leaf tasks.
# - Does not execute leaf tasks.
# - Does not consume leaf results.
# - Does not build parent/higher packets.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not mutate ObjectiveTree structure.
# - Does not recursively execute.
# - Does not call live Ollama/provider.
# - Does not route or control Artificial Judgment.


OBJECTIVE_AGENT_READY_UPHILL_ANSWER_VERSION = (
    "v5_23_10_ready_workflow_uphill_answer"
)

OBJECTIVE_AGENT_READY_UPHILL_ANSWER_STATUS_BUILT = (
    "ready_workflow_uphill_answer_built"
)
OBJECTIVE_AGENT_READY_UPHILL_ANSWER_STATUS_BLOCKED = (
    "ready_workflow_uphill_answer_blocked"
)

OBJECTIVE_AGENT_READY_UPHILL_ANSWER_KIND = "ready_workflow_uphill_answer"


@dataclass(frozen=True)
class ObjectiveAgentReadyUphillAnswerResult:
    version: str
    built: bool

    answer_id: str
    answer_kind: str
    status: str

    tree_id: str
    workflow_id: str
    workflow_status: str

    source_node_id: str
    source_node_label: str
    source_agent_id: str = ""

    parent_question_id: str = ""
    parent_source_node_id: str = ""
    parent_source_node_label: str = ""

    answer_packet_id: str = ""
    answer_direction: str = "uphill"
    answer_summary: str = ""

    answer_build_result: Optional[ObjectiveAgentDownhillAnswerBuildResult] = None
    updated_registry: Optional[ObjectiveAgentRegistry] = None

    registry_valid: bool = False
    registry_state_count_before: int = 0
    registry_state_count_after: int = 0

    pending_downhill_answer_count_before: int = 0
    pending_downhill_answer_count_after: int = 0

    latest_agent_artifact_ref: str = ""

    # V5.23.10 intended mutation.
    builds_uphill_answer: bool = False
    mutates_answering_agent_state: bool = False
    marks_parent_question_answered: bool = False
    stores_answer_packet_on_agent_state: bool = False

    # Protected boundaries.
    consumes_uphill_answer_at_parent: bool = False
    routes_child_questions: bool = False
    answers_descendant_child_questions: bool = False
    realizes_leaf_tasks: bool = False
    executes_leaf_tasks: bool = False
    consumes_leaf_results: bool = False
    builds_parent_or_higher_packets: bool = False
    mutates_runtime_topology: bool = False
    creates_runtime_tasks: bool = False
    mutates_objective_tree_structure: bool = False
    recursive_execution_started: bool = False
    calls_live_provider: bool = False
    judgment_control_enabled: bool = False

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)

        if self.answer_build_result is not None:
            payload["answer_build_result"] = self.answer_build_result.to_dict()

        if self.updated_registry is not None:
            payload["updated_registry"] = self.updated_registry.to_dict()

        return payload


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _tree_id(tree: Any) -> str:
    return _clean_text(getattr(tree, "tree_id", ""))


def _pending_downhill_answer_count(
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

    return int(dict(state.metadata).get("pending_downhill_answer_count", 0) or 0)


def _latest_artifact_ref(
    *,
    registry: ObjectiveAgentRegistry,
    node_id: str,
) -> str:
    state = get_objective_agent_state_for_node(
        registry,
        node_id,
    )

    if state is None:
        return ""

    return _clean_text(state.latest_agent_artifact_ref)


def validate_ready_workflow_for_uphill_answer(
    *,
    tree: Any,
    registry: Optional[ObjectiveAgentRegistry],
    workflow: Optional[ObjectiveAgentBidirectionalGrowthWorkflowUnit],
    readiness_result: Optional[ObjectiveAgentPrerequisiteReadinessRollupResult] = None,
) -> list[str]:
    blockers: list[str] = []

    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        blockers.append("missing_objective_tree")

    if registry is None:
        blockers.append("missing_objective_agent_registry")

    if workflow is None:
        return blockers + ["missing_bidirectional_workflow"]

    if workflow.version != OBJECTIVE_AGENT_PREREQUISITE_RUNTIME_VERSION:
        blockers.append("invalid_bidirectional_workflow_version")

    workflow_validation = validate_bidirectional_growth_workflow_unit(workflow)
    blockers.extend(workflow_validation.blocking_flags)

    if workflow.status != OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_READY:
        blockers.append("workflow_not_ready_to_answer_uphill")

    if not workflow.ready_to_answer_uphill:
        blockers.append("workflow_ready_flag_false")

    if not workflow.all_required_prerequisites_complete:
        blockers.append("workflow_required_prerequisites_not_complete")

    if not _clean_text(workflow.parent_question_id):
        blockers.append("missing_parent_question_id")

    if not _clean_text(workflow.source_node_id):
        blockers.append("missing_source_node_id")

    if tree is not None and isinstance(getattr(tree, "nodes_by_id", None), dict):
        if _clean_text(workflow.source_node_id) not in tree.nodes_by_id:
            blockers.append("source_node_missing")

    if registry is not None and _clean_text(workflow.source_node_id):
        state = get_objective_agent_state_for_node(
            registry,
            workflow.source_node_id,
        )

        if state is None:
            blockers.append("missing_answering_agent_state")

    if readiness_result is not None:
        if readiness_result.status != OBJECTIVE_AGENT_PREREQUISITE_READINESS_STATUS_READY:
            blockers.append("readiness_result_not_ready")

        if not readiness_result.ready_to_answer_uphill_after:
            blockers.append("readiness_result_ready_flag_false")

        if readiness_result.workflow_id != workflow.workflow_id:
            blockers.append("readiness_result_workflow_mismatch")

    return blockers


def _blocked_result(
    *,
    tree: Any = None,
    registry: Optional[ObjectiveAgentRegistry] = None,
    workflow: Optional[ObjectiveAgentBidirectionalGrowthWorkflowUnit] = None,
    answer_id: str = "",
    message: str,
    blocking_flags: list[str],
    warning_flags: Optional[list[str]] = None,
) -> ObjectiveAgentReadyUphillAnswerResult:
    current_registry = registry or make_objective_agent_registry()
    source_node_id = _clean_text(getattr(workflow, "source_node_id", ""))

    registry_validation = validate_objective_agent_registry(current_registry)

    pending_count = _pending_downhill_answer_count(
        registry=current_registry,
        node_id=source_node_id,
    )

    return ObjectiveAgentReadyUphillAnswerResult(
        version=OBJECTIVE_AGENT_READY_UPHILL_ANSWER_VERSION,
        built=False,
        answer_id=(
            _clean_text(answer_id)
            or f"ready_uphill_answer_blocked_{_clean_text(getattr(workflow, 'workflow_id', 'missing_workflow'))}"
        ),
        answer_kind=OBJECTIVE_AGENT_READY_UPHILL_ANSWER_KIND,
        status=OBJECTIVE_AGENT_READY_UPHILL_ANSWER_STATUS_BLOCKED,
        tree_id=_tree_id(tree),
        workflow_id=_clean_text(getattr(workflow, "workflow_id", "")),
        workflow_status=_clean_text(getattr(workflow, "status", "")),
        source_node_id=source_node_id,
        source_node_label=_clean_text(getattr(workflow, "source_node_label", "")),
        source_agent_id=_clean_text(getattr(workflow, "source_agent_id", "")),
        parent_question_id=_clean_text(getattr(workflow, "parent_question_id", "")),
        parent_source_node_id=_clean_text(getattr(workflow, "parent_source_node_id", "")),
        parent_source_node_label=_clean_text(
            getattr(workflow, "parent_source_node_label", "")
        ),
        updated_registry=current_registry,
        registry_valid=registry_validation.is_valid,
        registry_state_count_before=len(current_registry.states_by_node_id),
        registry_state_count_after=len(current_registry.states_by_node_id),
        pending_downhill_answer_count_before=pending_count,
        pending_downhill_answer_count_after=pending_count,
        latest_agent_artifact_ref=_latest_artifact_ref(
            registry=current_registry,
            node_id=source_node_id,
        ),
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


def build_ready_workflow_uphill_answer_packet(
    *,
    tree: Any,
    registry: Optional[ObjectiveAgentRegistry],
    workflow: Optional[ObjectiveAgentBidirectionalGrowthWorkflowUnit],
    readiness_result: Optional[ObjectiveAgentPrerequisiteReadinessRollupResult] = None,
    answer_id: str = "",
    answer_packet_id: str = "",
    built_at: Optional[str] = None,
    answered_at: Optional[str] = None,
) -> tuple[ObjectiveAgentRegistry, ObjectiveAgentReadyUphillAnswerResult]:
    """
    Build the ready workflow's uphill answer packet.

    This answers the original parent downhill question on the owning agent.
    It does not consume the answer at the parent.
    """

    current_registry = registry or make_objective_agent_registry()

    blockers = validate_ready_workflow_for_uphill_answer(
        tree=tree,
        registry=current_registry,
        workflow=workflow,
        readiness_result=readiness_result,
    )

    if blockers:
        result = _blocked_result(
            tree=tree,
            registry=current_registry,
            workflow=workflow,
            answer_id=answer_id,
            message="Cannot build ready workflow uphill answer: workflow is not ready.",
            blocking_flags=blockers,
        )
        return current_registry, result

    assert workflow is not None

    registry_state_count_before = len(current_registry.states_by_node_id)
    pending_before = _pending_downhill_answer_count(
        registry=current_registry,
        node_id=workflow.source_node_id,
    )

    current_registry, answer_build_result = build_downhill_answer_packet_for_target_agent(
        tree=tree,
        registry=current_registry,
        target_node_id=workflow.source_node_id,
        selected_question_id=workflow.parent_question_id,
        answer_packet_id=(
            _clean_text(answer_packet_id)
            or f"v5_23_10_uphill_answer_{workflow.parent_question_id}"
        ),
        built_at=built_at,
        answered_at=answered_at,
    )

    registry_validation = validate_objective_agent_registry(current_registry)

    pending_after = _pending_downhill_answer_count(
        registry=current_registry,
        node_id=workflow.source_node_id,
    )

    built = bool(
        answer_build_result.built
        and answer_build_result.answer_packet is not None
        and answer_build_result.pending_question_marked_answered
        and registry_validation.is_valid
    )

    return (
        current_registry,
        ObjectiveAgentReadyUphillAnswerResult(
            version=OBJECTIVE_AGENT_READY_UPHILL_ANSWER_VERSION,
            built=built,
            answer_id=(
                _clean_text(answer_id)
                or f"ready_uphill_answer_{workflow.workflow_id}"
            ),
            answer_kind=OBJECTIVE_AGENT_READY_UPHILL_ANSWER_KIND,
            status=(
                OBJECTIVE_AGENT_READY_UPHILL_ANSWER_STATUS_BUILT
                if built
                else OBJECTIVE_AGENT_READY_UPHILL_ANSWER_STATUS_BLOCKED
            ),
            tree_id=workflow.tree_id or _tree_id(tree),
            workflow_id=workflow.workflow_id,
            workflow_status=workflow.status,
            source_node_id=workflow.source_node_id,
            source_node_label=workflow.source_node_label,
            source_agent_id=workflow.source_agent_id,
            parent_question_id=workflow.parent_question_id,
            parent_source_node_id=workflow.parent_source_node_id,
            parent_source_node_label=workflow.parent_source_node_label,
            answer_packet_id=answer_build_result.answer_packet_id,
            answer_direction=answer_build_result.answer_direction,
            answer_summary=answer_build_result.answer_summary,
            answer_build_result=answer_build_result,
            updated_registry=current_registry,
            registry_valid=registry_validation.is_valid,
            registry_state_count_before=registry_state_count_before,
            registry_state_count_after=len(current_registry.states_by_node_id),
            pending_downhill_answer_count_before=pending_before,
            pending_downhill_answer_count_after=pending_after,
            latest_agent_artifact_ref=_latest_artifact_ref(
                registry=current_registry,
                node_id=workflow.source_node_id,
            ),
            builds_uphill_answer=built,
            mutates_answering_agent_state=built,
            marks_parent_question_answered=bool(
                answer_build_result.pending_question_marked_answered
            ),
            stores_answer_packet_on_agent_state=bool(
                answer_build_result.answer_packet_built
            ),
            consumes_uphill_answer_at_parent=False,
            routes_child_questions=False,
            answers_descendant_child_questions=False,
            realizes_leaf_tasks=False,
            executes_leaf_tasks=False,
            consumes_leaf_results=False,
            builds_parent_or_higher_packets=False,
            mutates_runtime_topology=False,
            creates_runtime_tasks=False,
            mutates_objective_tree_structure=False,
            recursive_execution_started=False,
            calls_live_provider=False,
            judgment_control_enabled=False,
            message=(
                f"{workflow.source_node_label} built an uphill answer packet "
                f"for {workflow.parent_source_node_label}."
                if built
                else "Ready workflow uphill answer did not complete cleanly."
            ),
            warning_flags=[
                *list(answer_build_result.warning_flags),
                *list(registry_validation.warning_flags),
            ],
            blocking_flags=[
                *list(answer_build_result.blocking_flags),
                *list(registry_validation.blocking_flags),
            ],
        ),
    )


def format_ready_workflow_uphill_answer_result(
    result: ObjectiveAgentReadyUphillAnswerResult,
) -> str:
    lines = [
        "READY WORKFLOW UPHILL ANSWER",
        "============================",
        f"Version: {result.version}",
        f"Built: {result.built}",
        f"Status: {result.status}",
        f"Workflow: {result.workflow_id}",
        f"Node: {result.source_node_label} [{result.source_agent_id}]",
        f"Parent question: {result.parent_question_id}",
        f"Answer packet id: {result.answer_packet_id}",
        f"Answer direction: {result.answer_direction}",
        f"Pending answers: {result.pending_downhill_answer_count_before} -> {result.pending_downhill_answer_count_after}",
        f"Latest artifact: {result.latest_agent_artifact_ref}",
        "",
        "Execution boundary:",
        f"- Builds uphill answer: {result.builds_uphill_answer}",
        f"- Mutates answering agent state: {result.mutates_answering_agent_state}",
        f"- Marks parent question answered: {result.marks_parent_question_answered}",
        f"- Stores answer packet on agent state: {result.stores_answer_packet_on_agent_state}",
        f"- Consumes uphill answer at parent: {result.consumes_uphill_answer_at_parent}",
        f"- Routes child questions: {result.routes_child_questions}",
        f"- Answers descendant child questions: {result.answers_descendant_child_questions}",
        f"- Realizes leaf tasks: {result.realizes_leaf_tasks}",
        f"- Executes leaf tasks: {result.executes_leaf_tasks}",
        f"- Consumes leaf results: {result.consumes_leaf_results}",
        f"- Builds parent/higher packets: {result.builds_parent_or_higher_packets}",
        f"- Creates RuntimeTasks: {result.creates_runtime_tasks}",
        f"- Mutates RuntimeTopology: {result.mutates_runtime_topology}",
        f"- Mutates ObjectiveTree structure: {result.mutates_objective_tree_structure}",
        f"- Recursive execution started: {result.recursive_execution_started}",
    ]

    if result.answer_summary:
        lines.extend(["", "Answer summary:", result.answer_summary])

    if result.message:
        lines.extend(["", "Message:", result.message])

    if result.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in result.blocking_flags)

    if result.warning_flags:
        lines.extend(["", "Warning flags:"])
        lines.extend(f"- {flag}" for flag in result.warning_flags)

    return "\n".join(lines).strip()


def objective_agent_ready_uphill_answer_boundary_summary() -> list[str]:
    return [
        "V5.23.10 builds an uphill answer packet after prerequisite readiness is complete.",
        "It requires a V5.23.1 workflow that is ready_to_answer_uphill.",
        "It may use a V5.23.9 readiness rollup as readiness evidence.",
        "It uses the existing V5.21.4 deterministic downhill answer packet builder.",
        "It marks the original parent downhill question answered on the owning agent.",
        "It stores the uphill answer packet on the owning agent state.",
        "It does not consume the answer at the parent.",
        "It does not route child questions.",
        "It does not answer descendant child questions.",
        "It does not create leaf tasks.",
        "It does not execute leaf tasks.",
        "It does not consume leaf results.",
        "It does not build parent/higher packets.",
        "It does not create RuntimeTasks.",
        "It does not mutate RuntimeTopology.",
        "It does not mutate ObjectiveTree structure.",
        "It does not start recursive execution.",
        "No live AI/provider call.",
        "No Artificial Judgment routing/control.",
        f"Answer packet helper version: {OBJECTIVE_AGENT_DOWNHILL_ANSWER_VERSION}.",
    ]