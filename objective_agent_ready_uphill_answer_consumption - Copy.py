from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from objective_agent_downhill_answer_consumption import (
    OBJECTIVE_AGENT_DOWNHILL_ANSWER_CONSUMPTION_VERSION,
    ObjectiveAgentDownhillAnswerConsumptionResult,
    consume_downhill_answer_packet_at_parent,
)
from objective_agent_prerequisite_runtime import (
    OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_READY,
    OBJECTIVE_AGENT_PREREQUISITE_RUNTIME_VERSION,
    ObjectiveAgentBidirectionalGrowthWorkflowUnit,
    validate_bidirectional_growth_workflow_unit,
)
from objective_agent_ready_uphill_answer import (
    OBJECTIVE_AGENT_READY_UPHILL_ANSWER_STATUS_BUILT,
    ObjectiveAgentReadyUphillAnswerResult,
)
from objective_agent_registry import (
    ObjectiveAgentRegistry,
    get_objective_agent_state_for_node,
    make_objective_agent_registry,
    validate_objective_agent_registry,
)


# ============================================================
# PROJECT CRANKSHAFT V5.23.11
# PARENT CONSUMES READY UPHILL ANSWER
# ============================================================
#
# What this module does:
# - Takes a ready V5.23.1 workflow and a built V5.23.10 uphill answer.
# - Lets the parent/source agent consume the child/workstream uphill answer.
# - Uses the existing V5.21.5 parent downhill-answer consumption helper.
# - Updates parent ObjectiveAgent state with the consumed answer record.
# - Marks the child/workstream answer packet consumed by parent.
#
# Boundary:
# - Parent answer consumption only.
# - Consumes an already-built uphill answer packet at the parent/source agent.
# - Mutates parent ObjectiveAgent state.
# - Mutates child/workstream ObjectiveAgent state by marking packet consumed.
# - Refreshes lightweight node metadata for parent and child.
# - Does not generate a new answer.
# - Does not route child questions.
# - Does not answer descendant child questions.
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


OBJECTIVE_AGENT_READY_UPHILL_ANSWER_CONSUMPTION_VERSION = (
    "v5_23_11_parent_consumes_ready_uphill_answer"
)

OBJECTIVE_AGENT_READY_UPHILL_ANSWER_CONSUMPTION_STATUS_CONSUMED = (
    "ready_uphill_answer_consumed_by_parent"
)
OBJECTIVE_AGENT_READY_UPHILL_ANSWER_CONSUMPTION_STATUS_BLOCKED = (
    "ready_uphill_answer_consumption_blocked"
)

OBJECTIVE_AGENT_READY_UPHILL_ANSWER_CONSUMPTION_KIND = (
    "ready_uphill_answer_parent_consumption"
)


@dataclass(frozen=True)
class ObjectiveAgentReadyUphillAnswerConsumptionRuntimeResult:
    version: str
    consumed: bool

    consumption_id: str
    consumption_kind: str
    status: str

    tree_id: str
    workflow_id: str
    workflow_status: str

    parent_node_id: str
    parent_node_label: str
    parent_agent_id: str = ""

    child_node_id: str = ""
    child_node_label: str = ""
    child_agent_id: str = ""

    answer_packet_id: str = ""
    question_id: str = ""
    answer_summary: str = ""

    ready_answer_id: str = ""
    ready_answer_status: str = ""

    parent_status_before: str = ""
    parent_status_after: str = ""
    parent_cycle_index_after: int = 0

    consumed_answer_count: int = 0

    parent_state_updated: bool = False
    child_state_updated: bool = False
    parent_node_metadata_refreshed: bool = False
    child_node_metadata_refreshed: bool = False

    answer_consumption_result: Optional[ObjectiveAgentDownhillAnswerConsumptionResult] = None
    updated_registry: Optional[ObjectiveAgentRegistry] = None

    registry_valid: bool = False
    registry_state_count_before: int = 0
    registry_state_count_after: int = 0

    # V5.23.11 intended mutation.
    consumes_uphill_answer_at_parent: bool = False
    mutates_parent_agent_state: bool = False
    marks_child_answer_packet_consumed: bool = False
    stores_consumed_answer_on_parent_state: bool = False

    # Protected boundaries.
    generates_new_answer: bool = False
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

        if self.answer_consumption_result is not None:
            payload["answer_consumption_result"] = (
                self.answer_consumption_result.to_dict()
            )

        if self.updated_registry is not None:
            payload["updated_registry"] = self.updated_registry.to_dict()

        return payload


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _tree_id(tree: Any) -> str:
    return _clean_text(getattr(tree, "tree_id", ""))


def _registry_state_count(registry: Optional[ObjectiveAgentRegistry]) -> int:
    if registry is None:
        return 0

    return len(registry.states_by_node_id)


def validate_ready_uphill_answer_for_parent_consumption(
    *,
    tree: Any,
    registry: Optional[ObjectiveAgentRegistry],
    workflow: Optional[ObjectiveAgentBidirectionalGrowthWorkflowUnit],
    ready_answer_result: Optional[ObjectiveAgentReadyUphillAnswerResult],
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

    if not _clean_text(workflow.parent_source_node_id):
        blockers.append("missing_parent_source_node_id")

    if not _clean_text(workflow.source_node_id):
        blockers.append("missing_child_source_node_id")

    if tree is not None and isinstance(getattr(tree, "nodes_by_id", None), dict):
        if _clean_text(workflow.parent_source_node_id) not in tree.nodes_by_id:
            blockers.append("parent_source_node_missing")

        if _clean_text(workflow.source_node_id) not in tree.nodes_by_id:
            blockers.append("child_source_node_missing")

    if ready_answer_result is None:
        blockers.append("missing_ready_uphill_answer_result")
    else:
        if not ready_answer_result.built:
            blockers.append("ready_uphill_answer_not_built")

        if ready_answer_result.status != OBJECTIVE_AGENT_READY_UPHILL_ANSWER_STATUS_BUILT:
            blockers.append("ready_uphill_answer_status_not_built")

        if ready_answer_result.workflow_id != workflow.workflow_id:
            blockers.append("ready_answer_workflow_mismatch")

        if ready_answer_result.parent_source_node_id != workflow.parent_source_node_id:
            blockers.append("ready_answer_parent_mismatch")

        if ready_answer_result.source_node_id != workflow.source_node_id:
            blockers.append("ready_answer_child_mismatch")

        if not _clean_text(ready_answer_result.answer_packet_id):
            blockers.append("missing_ready_answer_packet_id")

    if registry is not None and _clean_text(workflow.source_node_id):
        child_state = get_objective_agent_state_for_node(
            registry,
            workflow.source_node_id,
        )

        if child_state is None:
            blockers.append("missing_child_answering_agent_state")

    return blockers


def _blocked_result(
    *,
    tree: Any = None,
    registry: Optional[ObjectiveAgentRegistry] = None,
    workflow: Optional[ObjectiveAgentBidirectionalGrowthWorkflowUnit] = None,
    ready_answer_result: Optional[ObjectiveAgentReadyUphillAnswerResult] = None,
    consumption_id: str = "",
    message: str,
    blocking_flags: list[str],
    warning_flags: Optional[list[str]] = None,
) -> ObjectiveAgentReadyUphillAnswerConsumptionRuntimeResult:
    current_registry = registry or make_objective_agent_registry()
    registry_validation = validate_objective_agent_registry(current_registry)

    return ObjectiveAgentReadyUphillAnswerConsumptionRuntimeResult(
        version=OBJECTIVE_AGENT_READY_UPHILL_ANSWER_CONSUMPTION_VERSION,
        consumed=False,
        consumption_id=(
            _clean_text(consumption_id)
            or f"ready_uphill_answer_consumption_blocked_{_clean_text(getattr(workflow, 'workflow_id', 'missing_workflow'))}"
        ),
        consumption_kind=OBJECTIVE_AGENT_READY_UPHILL_ANSWER_CONSUMPTION_KIND,
        status=OBJECTIVE_AGENT_READY_UPHILL_ANSWER_CONSUMPTION_STATUS_BLOCKED,
        tree_id=_tree_id(tree),
        workflow_id=_clean_text(getattr(workflow, "workflow_id", "")),
        workflow_status=_clean_text(getattr(workflow, "status", "")),
        parent_node_id=_clean_text(getattr(workflow, "parent_source_node_id", "")),
        parent_node_label=_clean_text(getattr(workflow, "parent_source_node_label", "")),
        child_node_id=_clean_text(getattr(workflow, "source_node_id", "")),
        child_node_label=_clean_text(getattr(workflow, "source_node_label", "")),
        ready_answer_id=_clean_text(getattr(ready_answer_result, "answer_id", "")),
        ready_answer_status=_clean_text(getattr(ready_answer_result, "status", "")),
        answer_packet_id=_clean_text(getattr(ready_answer_result, "answer_packet_id", "")),
        updated_registry=current_registry,
        registry_valid=registry_validation.is_valid,
        registry_state_count_before=_registry_state_count(current_registry),
        registry_state_count_after=_registry_state_count(current_registry),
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


def consume_ready_uphill_answer_at_parent(
    *,
    tree: Any,
    registry: Optional[ObjectiveAgentRegistry],
    workflow: Optional[ObjectiveAgentBidirectionalGrowthWorkflowUnit],
    ready_answer_result: Optional[ObjectiveAgentReadyUphillAnswerResult],
    consumption_id: str = "",
    consumed_at: Optional[str] = None,
) -> tuple[
    ObjectiveAgentRegistry,
    ObjectiveAgentReadyUphillAnswerConsumptionRuntimeResult,
]:
    """
    Consume a V5.23.10 ready uphill answer at its parent/source node.

    This wraps the existing V5.21.5 answer-consumption helper and adds
    V5.23.11 readiness/answer-result validation.
    """

    current_registry = registry or make_objective_agent_registry()
    registry_state_count_before = _registry_state_count(current_registry)

    blockers = validate_ready_uphill_answer_for_parent_consumption(
        tree=tree,
        registry=current_registry,
        workflow=workflow,
        ready_answer_result=ready_answer_result,
    )

    if blockers:
        result = _blocked_result(
            tree=tree,
            registry=current_registry,
            workflow=workflow,
            ready_answer_result=ready_answer_result,
            consumption_id=consumption_id,
            message="Cannot consume ready uphill answer at parent: inputs are invalid.",
            blocking_flags=blockers,
        )
        return current_registry, result

    assert workflow is not None
    assert ready_answer_result is not None

    current_registry, answer_consumption_result = consume_downhill_answer_packet_at_parent(
        tree=tree,
        registry=current_registry,
        parent_node_id=workflow.parent_source_node_id,
        child_node_id=workflow.source_node_id,
        consumed_at=consumed_at,
    )

    registry_validation = validate_objective_agent_registry(current_registry)

    consumed = bool(
        answer_consumption_result.consumed
        and answer_consumption_result.answer_packet_id
        == ready_answer_result.answer_packet_id
        and registry_validation.is_valid
    )

    return (
        current_registry,
        ObjectiveAgentReadyUphillAnswerConsumptionRuntimeResult(
            version=OBJECTIVE_AGENT_READY_UPHILL_ANSWER_CONSUMPTION_VERSION,
            consumed=consumed,
            consumption_id=(
                _clean_text(consumption_id)
                or f"ready_uphill_answer_consumption_{workflow.workflow_id}"
            ),
            consumption_kind=OBJECTIVE_AGENT_READY_UPHILL_ANSWER_CONSUMPTION_KIND,
            status=(
                OBJECTIVE_AGENT_READY_UPHILL_ANSWER_CONSUMPTION_STATUS_CONSUMED
                if consumed
                else OBJECTIVE_AGENT_READY_UPHILL_ANSWER_CONSUMPTION_STATUS_BLOCKED
            ),
            tree_id=workflow.tree_id or _tree_id(tree),
            workflow_id=workflow.workflow_id,
            workflow_status=workflow.status,
            parent_node_id=workflow.parent_source_node_id,
            parent_node_label=workflow.parent_source_node_label,
            parent_agent_id=answer_consumption_result.parent_agent_id,
            child_node_id=workflow.source_node_id,
            child_node_label=workflow.source_node_label,
            child_agent_id=answer_consumption_result.child_agent_id,
            answer_packet_id=answer_consumption_result.answer_packet_id,
            question_id=answer_consumption_result.question_id,
            answer_summary=answer_consumption_result.answer_summary,
            ready_answer_id=ready_answer_result.answer_id,
            ready_answer_status=ready_answer_result.status,
            parent_status_before=answer_consumption_result.parent_status_before,
            parent_status_after=answer_consumption_result.parent_status_after,
            parent_cycle_index_after=answer_consumption_result.parent_cycle_index,
            consumed_answer_count=answer_consumption_result.consumed_answer_count,
            parent_state_updated=answer_consumption_result.parent_state_updated,
            child_state_updated=answer_consumption_result.child_state_updated,
            parent_node_metadata_refreshed=(
                answer_consumption_result.parent_node_metadata_refreshed
            ),
            child_node_metadata_refreshed=(
                answer_consumption_result.child_node_metadata_refreshed
            ),
            answer_consumption_result=answer_consumption_result,
            updated_registry=current_registry,
            registry_valid=registry_validation.is_valid,
            registry_state_count_before=registry_state_count_before,
            registry_state_count_after=_registry_state_count(current_registry),
            consumes_uphill_answer_at_parent=consumed,
            mutates_parent_agent_state=answer_consumption_result.parent_state_updated,
            marks_child_answer_packet_consumed=answer_consumption_result.child_state_updated,
            stores_consumed_answer_on_parent_state=(
                answer_consumption_result.consumed_answer_count >= 1
            ),
            generates_new_answer=False,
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
                f"{workflow.parent_source_node_label} consumed ready uphill answer "
                f"{answer_consumption_result.answer_packet_id} from "
                f"{workflow.source_node_label}."
                if consumed
                else "Ready uphill answer parent consumption did not complete cleanly."
            ),
            warning_flags=[
                *list(answer_consumption_result.warning_flags),
                *list(registry_validation.warning_flags),
            ],
            blocking_flags=[
                *list(answer_consumption_result.blocking_flags),
                *list(registry_validation.blocking_flags),
            ],
        ),
    )


def format_ready_uphill_answer_consumption_result(
    result: ObjectiveAgentReadyUphillAnswerConsumptionRuntimeResult,
) -> str:
    lines = [
        "PARENT CONSUMES READY UPHILL ANSWER",
        "===================================",
        f"Version: {result.version}",
        f"Consumed: {result.consumed}",
        f"Status: {result.status}",
        f"Workflow: {result.workflow_id}",
        f"Parent: {result.parent_node_label} [{result.parent_agent_id}]",
        f"Child/workstream: {result.child_node_label} [{result.child_agent_id}]",
        f"Answer packet id: {result.answer_packet_id}",
        f"Question id: {result.question_id}",
        f"Consumed answer count: {result.consumed_answer_count}",
        f"Parent status: {result.parent_status_before} -> {result.parent_status_after}",
        f"Parent cycle index: {result.parent_cycle_index_after}",
        "",
        "Execution boundary:",
        f"- Consumes uphill answer at parent: {result.consumes_uphill_answer_at_parent}",
        f"- Mutates parent agent state: {result.mutates_parent_agent_state}",
        f"- Marks child answer packet consumed: {result.marks_child_answer_packet_consumed}",
        f"- Stores consumed answer on parent state: {result.stores_consumed_answer_on_parent_state}",
        f"- Generates new answer: {result.generates_new_answer}",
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


def objective_agent_ready_uphill_answer_consumption_boundary_summary() -> list[str]:
    return [
        "V5.23.11 consumes a ready uphill answer at the parent/source agent.",
        "It requires a ready V5.23.1 workflow and a built V5.23.10 uphill answer result.",
        "It uses the existing V5.21.5 parent answer consumption helper.",
        "It applies the child/workstream answer to the parent ObjectiveAgent state.",
        "It marks the child/workstream answer packet consumed by the parent.",
        "It refreshes lightweight node metadata for parent and child.",
        "It does not generate a new answer.",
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
        f"Parent answer consumption helper version: {OBJECTIVE_AGENT_DOWNHILL_ANSWER_CONSUMPTION_VERSION}.",
    ]