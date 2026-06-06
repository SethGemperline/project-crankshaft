from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from objective_agent_child_question_route_execution import (
    ObjectiveAgentPlannedChildQuestionRoutingExecutionResult,
)
from objective_agent_leaf_result_consumption import (
    ObjectiveAgentLeafResultConsumptionRuntimeResult,
)
from objective_agent_prerequisite_runtime import (
    OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_READY,
    OBJECTIVE_AGENT_PREREQUISITE_RUNTIME_VERSION,
    OBJECTIVE_AGENT_PREREQUISITE_STATUS_COMPLETE,
    OBJECTIVE_AGENT_PREREQUISITE_TYPE_CHILD_QUESTION,
    OBJECTIVE_AGENT_PREREQUISITE_TYPE_LEAF_NEED,
    ObjectiveAgentBidirectionalGrowthWorkflowUnit,
    ObjectiveAgentPrerequisiteRuntimeRef,
    mark_bidirectional_workflow_prerequisite_complete,
    rebuild_bidirectional_growth_workflow_readiness,
    validate_bidirectional_growth_workflow_unit,
)


# ============================================================
# PROJECT CRANKSHAFT V5.23.9
# PREREQUISITE READINESS ROLLUP
# ============================================================
#
# What this module does:
# - Updates a V5.23.1 bidirectional workflow after bounded prerequisite work.
# - Marks planned child-question prerequisites complete after V5.23.4 routing.
# - Marks planned leaf-need prerequisites complete after V5.23.8 owner
#   consumption of completed leaf results.
# - Rebuilds workflow readiness so an owning agent can know whether it is
#   ready to answer uphill later.
#
# Boundary:
# - Readiness rollup only.
# - Does not route child questions.
# - Does not answer routed child questions.
# - Does not create leaf tasks.
# - Does not execute leaf tasks.
# - Does not consume leaf results.
# - Does not build child/parent packets.
# - Does not build uphill answer packets.
# - Does not consume answers at a parent.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not mutate ObjectiveTree structure.
# - Does not recursively execute.
# - Does not call live Ollama/provider.
# - Does not route or control Artificial Judgment.


OBJECTIVE_AGENT_PREREQUISITE_READINESS_VERSION = (
    "v5_23_9_prerequisite_readiness_rollup"
)

OBJECTIVE_AGENT_PREREQUISITE_READINESS_STATUS_READY = (
    "workflow_prerequisites_ready"
)
OBJECTIVE_AGENT_PREREQUISITE_READINESS_STATUS_PENDING = (
    "workflow_prerequisites_pending"
)
OBJECTIVE_AGENT_PREREQUISITE_READINESS_STATUS_BLOCKED = (
    "workflow_prerequisite_readiness_blocked"
)

OBJECTIVE_AGENT_PREREQUISITE_READINESS_KIND = "prerequisite_readiness_rollup"


@dataclass(frozen=True)
class ObjectiveAgentPrerequisiteReadinessUpdateRecord:
    prerequisite_id: str
    prerequisite_type: str
    update_attempted: bool
    updated: bool

    status_before: str = ""
    status_after: str = ""

    result_ref: str = ""
    source_execution_ref: str = ""

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentPrerequisiteReadinessRollupResult:
    version: str
    rolled_up: bool

    rollup_id: str
    rollup_kind: str
    status: str

    workflow_id: str
    workflow_version: str
    workflow_status_before: str
    workflow_status_after: str

    source_node_id: str
    source_node_label: str
    source_agent_id: str = ""

    prerequisite_count_before: int = 0
    prerequisite_count_after: int = 0

    required_prerequisite_count: int = 0
    complete_prerequisite_count_before: int = 0
    complete_prerequisite_count_after: int = 0
    pending_prerequisite_count_before: int = 0
    pending_prerequisite_count_after: int = 0
    blocked_prerequisite_count_before: int = 0
    blocked_prerequisite_count_after: int = 0

    child_question_prerequisites_completed: int = 0
    leaf_need_prerequisites_completed: int = 0
    total_prerequisites_completed_by_rollup: int = 0

    ready_to_answer_uphill_before: bool = False
    ready_to_answer_uphill_after: bool = False
    all_required_prerequisites_complete_after: bool = False

    update_records: list[ObjectiveAgentPrerequisiteReadinessUpdateRecord] = field(
        default_factory=list
    )
    updated_workflow: Optional[ObjectiveAgentBidirectionalGrowthWorkflowUnit] = None

    # V5.23.9 is readiness-only.
    routes_child_questions: bool = False
    answers_child_questions: bool = False
    realizes_leaf_tasks: bool = False
    executes_leaf_tasks: bool = False
    consumes_leaf_results: bool = False
    builds_child_or_parent_packets: bool = False
    builds_uphill_answer: bool = False
    consumes_uphill_answer_at_parent: bool = False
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

        payload["update_records"] = [
            record.to_dict()
            for record in self.update_records
        ]

        if self.updated_workflow is not None:
            payload["updated_workflow"] = self.updated_workflow.to_dict()

        return payload


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _workflow_validation_blockers(
    workflow: Optional[ObjectiveAgentBidirectionalGrowthWorkflowUnit],
) -> list[str]:
    if workflow is None:
        return ["missing_bidirectional_workflow"]

    blockers: list[str] = []

    if workflow.version != OBJECTIVE_AGENT_PREREQUISITE_RUNTIME_VERSION:
        blockers.append("invalid_bidirectional_workflow_version")

    validation = validate_bidirectional_growth_workflow_unit(workflow)

    # V5.23.1 validation warns on empty workflows. Do not treat warnings as blockers.
    blockers.extend(validation.blocking_flags)

    return blockers


def _blocked_result(
    *,
    workflow: Optional[ObjectiveAgentBidirectionalGrowthWorkflowUnit],
    rollup_id: str = "",
    message: str,
    blocking_flags: list[str],
    warning_flags: Optional[list[str]] = None,
) -> ObjectiveAgentPrerequisiteReadinessRollupResult:
    return ObjectiveAgentPrerequisiteReadinessRollupResult(
        version=OBJECTIVE_AGENT_PREREQUISITE_READINESS_VERSION,
        rolled_up=False,
        rollup_id=(
            _clean_text(rollup_id)
            or f"prerequisite_readiness_blocked_{_clean_text(getattr(workflow, 'workflow_id', 'missing_workflow'))}"
        ),
        rollup_kind=OBJECTIVE_AGENT_PREREQUISITE_READINESS_KIND,
        status=OBJECTIVE_AGENT_PREREQUISITE_READINESS_STATUS_BLOCKED,
        workflow_id=_clean_text(getattr(workflow, "workflow_id", "")),
        workflow_version=_clean_text(getattr(workflow, "version", "")),
        workflow_status_before=_clean_text(getattr(workflow, "status", "")),
        workflow_status_after=_clean_text(getattr(workflow, "status", "")),
        source_node_id=_clean_text(getattr(workflow, "source_node_id", "")),
        source_node_label=_clean_text(getattr(workflow, "source_node_label", "")),
        source_agent_id=_clean_text(getattr(workflow, "source_agent_id", "")),
        prerequisite_count_before=int(getattr(workflow, "prerequisite_count", 0) or 0),
        prerequisite_count_after=int(getattr(workflow, "prerequisite_count", 0) or 0),
        required_prerequisite_count=int(
            getattr(workflow, "required_prerequisite_count", 0) or 0
        ),
        complete_prerequisite_count_before=int(
            getattr(workflow, "complete_prerequisite_count", 0) or 0
        ),
        complete_prerequisite_count_after=int(
            getattr(workflow, "complete_prerequisite_count", 0) or 0
        ),
        pending_prerequisite_count_before=int(
            getattr(workflow, "pending_prerequisite_count", 0) or 0
        ),
        pending_prerequisite_count_after=int(
            getattr(workflow, "pending_prerequisite_count", 0) or 0
        ),
        blocked_prerequisite_count_before=int(
            getattr(workflow, "blocked_prerequisite_count", 0) or 0
        ),
        blocked_prerequisite_count_after=int(
            getattr(workflow, "blocked_prerequisite_count", 0) or 0
        ),
        ready_to_answer_uphill_before=bool(
            getattr(workflow, "ready_to_answer_uphill", False)
        ),
        ready_to_answer_uphill_after=bool(
            getattr(workflow, "ready_to_answer_uphill", False)
        ),
        updated_workflow=workflow,
        message=message,
        warning_flags=list(warning_flags or []),
        blocking_flags=list(blocking_flags),
    )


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


def _child_question_update_targets_from_route_result(
    route_result: Optional[ObjectiveAgentPlannedChildQuestionRoutingExecutionResult],
) -> dict[str, str]:
    if route_result is None or not route_result.executed:
        return {}

    targets: dict[str, str] = {}

    for routed_ref in route_result.routed_prerequisite_refs:
        planned_question_id = _planned_question_id_from_routed_ref(routed_ref)

        if planned_question_id:
            prerequisite_id = f"prereq_child_question_{planned_question_id}"
            targets[prerequisite_id] = routed_ref

    return targets


def _pending_leaf_need_refs(
    workflow: ObjectiveAgentBidirectionalGrowthWorkflowUnit,
) -> list[ObjectiveAgentPrerequisiteRuntimeRef]:
    return [
        ref
        for ref in workflow.prerequisite_refs
        if (
            ref.prerequisite_type == OBJECTIVE_AGENT_PREREQUISITE_TYPE_LEAF_NEED
            and ref.status != OBJECTIVE_AGENT_PREREQUISITE_STATUS_COMPLETE
        )
    ]


def _leaf_need_update_targets_from_consumption_result(
    *,
    workflow: ObjectiveAgentBidirectionalGrowthWorkflowUnit,
    leaf_consumption_result: Optional[ObjectiveAgentLeafResultConsumptionRuntimeResult],
) -> dict[str, str]:
    if leaf_consumption_result is None or not leaf_consumption_result.consumed:
        return {}

    pending_leaf_refs = _pending_leaf_need_refs(workflow)
    consumed_artifact_refs = list(leaf_consumption_result.consumed_artifact_refs)

    targets: dict[str, str] = {}

    for index, artifact_ref in enumerate(consumed_artifact_refs):
        if index >= len(pending_leaf_refs):
            break

        targets[pending_leaf_refs[index].prerequisite_id] = artifact_ref

    return targets


def _record_for_ref(
    *,
    before_ref: ObjectiveAgentPrerequisiteRuntimeRef,
    after_workflow: ObjectiveAgentBidirectionalGrowthWorkflowUnit,
    result_ref: str,
    source_execution_ref: str,
) -> ObjectiveAgentPrerequisiteReadinessUpdateRecord:
    after_ref = next(
        (
            ref
            for ref in after_workflow.prerequisite_refs
            if ref.prerequisite_id == before_ref.prerequisite_id
        ),
        before_ref,
    )

    return ObjectiveAgentPrerequisiteReadinessUpdateRecord(
        prerequisite_id=before_ref.prerequisite_id,
        prerequisite_type=before_ref.prerequisite_type,
        update_attempted=True,
        updated=after_ref.status == OBJECTIVE_AGENT_PREREQUISITE_STATUS_COMPLETE,
        status_before=before_ref.status,
        status_after=after_ref.status,
        result_ref=result_ref,
        source_execution_ref=source_execution_ref,
    )


def roll_up_prerequisite_readiness_from_execution_results(
    *,
    workflow: Optional[ObjectiveAgentBidirectionalGrowthWorkflowUnit],
    child_route_result: Optional[ObjectiveAgentPlannedChildQuestionRoutingExecutionResult] = None,
    leaf_consumption_result: Optional[ObjectiveAgentLeafResultConsumptionRuntimeResult] = None,
    rollup_id: str = "",
) -> ObjectiveAgentPrerequisiteReadinessRollupResult:
    """
    Mark prerequisite refs complete after bounded prerequisite work.

    Child-question route results complete child-question routing prerequisites.
    Leaf-consumption results complete leaf-need prerequisites.

    This does not build the final uphill answer. It only rebuilds readiness.
    """

    blockers = _workflow_validation_blockers(workflow)

    if blockers:
        return _blocked_result(
            workflow=workflow,
            rollup_id=rollup_id,
            message="Cannot roll up prerequisite readiness: workflow is invalid.",
            blocking_flags=blockers,
        )

    assert workflow is not None

    updated_workflow = rebuild_bidirectional_growth_workflow_readiness(workflow)
    workflow_before = updated_workflow

    update_records: list[ObjectiveAgentPrerequisiteReadinessUpdateRecord] = []

    child_targets = _child_question_update_targets_from_route_result(child_route_result)
    child_source_ref = _clean_text(getattr(child_route_result, "execution_id", ""))

    for before_ref in workflow_before.prerequisite_refs:
        if before_ref.prerequisite_id not in child_targets:
            continue

        updated_workflow = mark_bidirectional_workflow_prerequisite_complete(
            workflow=updated_workflow,
            prerequisite_id=before_ref.prerequisite_id,
            result_ref=child_targets[before_ref.prerequisite_id],
        )

        update_records.append(
            _record_for_ref(
                before_ref=before_ref,
                after_workflow=updated_workflow,
                result_ref=child_targets[before_ref.prerequisite_id],
                source_execution_ref=child_source_ref,
            )
        )

    leaf_targets = _leaf_need_update_targets_from_consumption_result(
        workflow=updated_workflow,
        leaf_consumption_result=leaf_consumption_result,
    )
    leaf_source_ref = _clean_text(getattr(leaf_consumption_result, "consumption_id", ""))

    for before_ref in updated_workflow.prerequisite_refs:
        if before_ref.prerequisite_id not in leaf_targets:
            continue

        updated_workflow = mark_bidirectional_workflow_prerequisite_complete(
            workflow=updated_workflow,
            prerequisite_id=before_ref.prerequisite_id,
            result_ref=leaf_targets[before_ref.prerequisite_id],
        )

        update_records.append(
            _record_for_ref(
                before_ref=before_ref,
                after_workflow=updated_workflow,
                result_ref=leaf_targets[before_ref.prerequisite_id],
                source_execution_ref=leaf_source_ref,
            )
        )

    updated_workflow = rebuild_bidirectional_growth_workflow_readiness(updated_workflow)

    child_completed = len(
        [
            record
            for record in update_records
            if (
                record.updated
                and record.prerequisite_type
                == OBJECTIVE_AGENT_PREREQUISITE_TYPE_CHILD_QUESTION
            )
        ]
    )
    leaf_completed = len(
        [
            record
            for record in update_records
            if (
                record.updated
                and record.prerequisite_type
                == OBJECTIVE_AGENT_PREREQUISITE_TYPE_LEAF_NEED
            )
        ]
    )
    total_completed = len([record for record in update_records if record.updated])

    rolled_up = bool(
        total_completed > 0
        and not updated_workflow.blocking_flags
    )

    status = (
        OBJECTIVE_AGENT_PREREQUISITE_READINESS_STATUS_READY
        if updated_workflow.ready_to_answer_uphill
        else OBJECTIVE_AGENT_PREREQUISITE_READINESS_STATUS_PENDING
        if rolled_up
        else OBJECTIVE_AGENT_PREREQUISITE_READINESS_STATUS_BLOCKED
    )

    return ObjectiveAgentPrerequisiteReadinessRollupResult(
        version=OBJECTIVE_AGENT_PREREQUISITE_READINESS_VERSION,
        rolled_up=rolled_up,
        rollup_id=(
            _clean_text(rollup_id)
            or f"prerequisite_readiness_rollup_{workflow.workflow_id}"
        ),
        rollup_kind=OBJECTIVE_AGENT_PREREQUISITE_READINESS_KIND,
        status=status,
        workflow_id=updated_workflow.workflow_id,
        workflow_version=updated_workflow.version,
        workflow_status_before=workflow_before.status,
        workflow_status_after=updated_workflow.status,
        source_node_id=updated_workflow.source_node_id,
        source_node_label=updated_workflow.source_node_label,
        source_agent_id=updated_workflow.source_agent_id,
        prerequisite_count_before=workflow_before.prerequisite_count,
        prerequisite_count_after=updated_workflow.prerequisite_count,
        required_prerequisite_count=updated_workflow.required_prerequisite_count,
        complete_prerequisite_count_before=workflow_before.complete_prerequisite_count,
        complete_prerequisite_count_after=updated_workflow.complete_prerequisite_count,
        pending_prerequisite_count_before=workflow_before.pending_prerequisite_count,
        pending_prerequisite_count_after=updated_workflow.pending_prerequisite_count,
        blocked_prerequisite_count_before=workflow_before.blocked_prerequisite_count,
        blocked_prerequisite_count_after=updated_workflow.blocked_prerequisite_count,
        child_question_prerequisites_completed=child_completed,
        leaf_need_prerequisites_completed=leaf_completed,
        total_prerequisites_completed_by_rollup=total_completed,
        ready_to_answer_uphill_before=workflow_before.ready_to_answer_uphill,
        ready_to_answer_uphill_after=updated_workflow.ready_to_answer_uphill,
        all_required_prerequisites_complete_after=(
            updated_workflow.all_required_prerequisites_complete
        ),
        update_records=update_records,
        updated_workflow=updated_workflow,
        routes_child_questions=False,
        answers_child_questions=False,
        realizes_leaf_tasks=False,
        executes_leaf_tasks=False,
        consumes_leaf_results=False,
        builds_child_or_parent_packets=False,
        builds_uphill_answer=False,
        consumes_uphill_answer_at_parent=False,
        mutates_runtime_topology=False,
        creates_runtime_tasks=False,
        mutates_objective_tree_structure=False,
        recursive_execution_started=False,
        calls_live_provider=False,
        judgment_control_enabled=False,
        message=(
            f"Rolled up {total_completed} completed prerequisite(s)."
            if rolled_up
            else "No prerequisite readiness updates were applied."
        ),
    )


def format_prerequisite_readiness_rollup_result(
    result: ObjectiveAgentPrerequisiteReadinessRollupResult,
) -> str:
    lines = [
        "PREREQUISITE READINESS ROLLUP",
        "=============================",
        f"Version: {result.version}",
        f"Rolled up: {result.rolled_up}",
        f"Status: {result.status}",
        f"Workflow: {result.workflow_id}",
        f"Node: {result.source_node_label} [{result.source_agent_id}]",
        f"Workflow status: {result.workflow_status_before} -> {result.workflow_status_after}",
        f"Prerequisites: {result.prerequisite_count_before} -> {result.prerequisite_count_after}",
        f"Complete: {result.complete_prerequisite_count_before} -> {result.complete_prerequisite_count_after}",
        f"Pending: {result.pending_prerequisite_count_before} -> {result.pending_prerequisite_count_after}",
        f"Blocked: {result.blocked_prerequisite_count_before} -> {result.blocked_prerequisite_count_after}",
        f"Child-question completions: {result.child_question_prerequisites_completed}",
        f"Leaf-need completions: {result.leaf_need_prerequisites_completed}",
        f"Ready to answer uphill: {result.ready_to_answer_uphill_before} -> {result.ready_to_answer_uphill_after}",
        "",
        "Execution boundary:",
        f"- Routes child questions: {result.routes_child_questions}",
        f"- Answers child questions: {result.answers_child_questions}",
        f"- Realizes leaf tasks: {result.realizes_leaf_tasks}",
        f"- Executes leaf tasks: {result.executes_leaf_tasks}",
        f"- Consumes leaf results: {result.consumes_leaf_results}",
        f"- Builds child/parent packets: {result.builds_child_or_parent_packets}",
        f"- Builds uphill answer: {result.builds_uphill_answer}",
        f"- Creates RuntimeTasks: {result.creates_runtime_tasks}",
        f"- Mutates RuntimeTopology: {result.mutates_runtime_topology}",
        f"- Mutates ObjectiveTree structure: {result.mutates_objective_tree_structure}",
        f"- Recursive execution started: {result.recursive_execution_started}",
    ]

    if result.update_records:
        lines.extend(["", "Update records:"])

        for record in result.update_records:
            lines.append(
                f"- {record.prerequisite_id} [{record.prerequisite_type}]"
            )
            lines.append(f"  Updated: {record.updated}")
            lines.append(f"  Status: {record.status_before} -> {record.status_after}")
            lines.append(f"  Result ref: {record.result_ref}")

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


def objective_agent_prerequisite_readiness_boundary_summary() -> list[str]:
    return [
        "V5.23.9 rolls bounded prerequisite execution results back into workflow readiness.",
        "It marks child-question prerequisites complete after V5.23.4 routing results.",
        "It marks leaf-need prerequisites complete after V5.23.8 leaf result consumption.",
        "It rebuilds V5.23.1 workflow readiness.",
        "It can make a workflow ready to answer uphill later.",
        "It does not route child questions.",
        "It does not answer child questions.",
        "It does not create leaf tasks.",
        "It does not execute leaf tasks.",
        "It does not consume leaf results.",
        "It does not build child/parent packets.",
        "It does not build uphill answer packets.",
        "It does not consume answers at a parent.",
        "It does not create RuntimeTasks.",
        "It does not mutate RuntimeTopology.",
        "It does not mutate ObjectiveTree structure.",
        "It does not start recursive execution.",
        "No live AI/provider call.",
        "No Artificial Judgment routing/control.",
    ]