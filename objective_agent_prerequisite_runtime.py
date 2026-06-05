from __future__ import annotations

from dataclasses import asdict, dataclass, field, replace
from datetime import datetime, timezone
from typing import Any, Optional
from uuid import uuid4


# ============================================================
# PROJECT CRANKSHAFT V5.23.1
# BIDIRECTIONAL GROWTH WORKFLOW CONTRACT
# ============================================================
#
# Purpose:
# - Define the first contract layer for planned prerequisite execution.
# - Represent planned child questions, planned leaf needs, human needs,
#   blocked-context needs, readiness, and safe-pause behavior as one
#   bidirectional workflow unit.
# - Bridge V5.22's non-executing plans toward later bounded execution.
#
# Boundary:
# - Contract/readiness representation only.
# - No question routing.
# - No leaf task realization.
# - No leaf task execution.
# - No answer packet creation.
# - No parent answer consumption.
# - No ObjectiveTree structural mutation.
# - No RuntimeTopology mutation.
# - No RuntimeTask creation.
# - No provider/model calls.
# - No live Ollama dependency.
# - No Human Maintenance Mode UI.
# - No autonomous recursion.
# - No Judgment routing/control.


OBJECTIVE_AGENT_PREREQUISITE_RUNTIME_VERSION = (
    "v5_23_1_bidirectional_growth_workflow_contract"
)

OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_KIND = (
    "bidirectional_growth_workflow_unit"
)

OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_PENDING = "pending_prerequisites"
OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_READY = "ready_to_answer_uphill"
OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_BLOCKED = "blocked"
OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_EMPTY = "empty"

OBJECTIVE_AGENT_PREREQUISITE_TYPE_CHILD_QUESTION = "child_question"
OBJECTIVE_AGENT_PREREQUISITE_TYPE_CHILD_ANSWER = "child_answer"
OBJECTIVE_AGENT_PREREQUISITE_TYPE_LEAF_NEED = "leaf_need"
OBJECTIVE_AGENT_PREREQUISITE_TYPE_LEAF_RESULT = "leaf_result"
OBJECTIVE_AGENT_PREREQUISITE_TYPE_HUMAN_INPUT = "human_input"
OBJECTIVE_AGENT_PREREQUISITE_TYPE_BLOCKED_CONTEXT = "blocked_context"

OBJECTIVE_AGENT_PREREQUISITE_STATUS_PENDING = "pending"
OBJECTIVE_AGENT_PREREQUISITE_STATUS_COMPLETE = "complete"
OBJECTIVE_AGENT_PREREQUISITE_STATUS_BLOCKED = "blocked"
OBJECTIVE_AGENT_PREREQUISITE_STATUS_FUTURE_MAINTENANCE = "future_maintenance"

_ALLOWED_PREREQUISITE_TYPES = {
    OBJECTIVE_AGENT_PREREQUISITE_TYPE_CHILD_QUESTION,
    OBJECTIVE_AGENT_PREREQUISITE_TYPE_CHILD_ANSWER,
    OBJECTIVE_AGENT_PREREQUISITE_TYPE_LEAF_NEED,
    OBJECTIVE_AGENT_PREREQUISITE_TYPE_LEAF_RESULT,
    OBJECTIVE_AGENT_PREREQUISITE_TYPE_HUMAN_INPUT,
    OBJECTIVE_AGENT_PREREQUISITE_TYPE_BLOCKED_CONTEXT,
}

_ALLOWED_PREREQUISITE_STATUSES = {
    OBJECTIVE_AGENT_PREREQUISITE_STATUS_PENDING,
    OBJECTIVE_AGENT_PREREQUISITE_STATUS_COMPLETE,
    OBJECTIVE_AGENT_PREREQUISITE_STATUS_BLOCKED,
    OBJECTIVE_AGENT_PREREQUISITE_STATUS_FUTURE_MAINTENANCE,
}


@dataclass(frozen=True)
class ObjectiveAgentPrerequisiteRuntimeRef:
    prerequisite_id: str
    prerequisite_type: str
    status: str

    owner_node_id: str
    owner_node_label: str

    summary: str = ""
    required_before_uphill_answer: bool = True

    source_plan_id: str = ""
    source_plan_kind: str = ""
    source_planned_ref_id: str = ""

    target_node_id: str = ""
    target_node_label: str = ""

    routed_question_id: str = ""
    child_answer_packet_id: str = ""

    realized_leaf_task_id: str = ""
    leaf_result_artifact_ref: str = ""

    human_need_id: str = ""
    human_input_deferred_to_maintenance: bool = False

    blocked_context_summary: str = ""

    expected_direction: str = ""
    created_at: str = ""

    metadata: dict[str, Any] = field(default_factory=dict)
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentBidirectionalGrowthWorkflowUnit:
    version: str
    built: bool

    workflow_id: str
    workflow_kind: str
    status: str

    tree_id: str
    source_node_id: str
    source_node_label: str
    source_agent_id: str

    parent_question_id: str = ""
    parent_source_node_id: str = ""
    parent_source_node_label: str = ""
    parent_question_text: str = ""

    strategy_decision: str = ""

    prerequisite_refs: list[ObjectiveAgentPrerequisiteRuntimeRef] = field(
        default_factory=list
    )

    prerequisite_count: int = 0
    required_prerequisite_count: int = 0
    complete_prerequisite_count: int = 0
    pending_prerequisite_count: int = 0
    blocked_prerequisite_count: int = 0

    child_question_count: int = 0
    child_answer_count: int = 0
    leaf_need_count: int = 0
    leaf_result_count: int = 0
    human_input_count: int = 0
    blocked_context_count: int = 0

    has_child_question_prerequisites: bool = False
    has_leaf_need_prerequisites: bool = False
    has_human_input_prerequisites: bool = False
    has_blocked_context_prerequisites: bool = False

    all_required_prerequisites_complete: bool = False
    ready_to_answer_uphill: bool = False

    safe_pause_required: bool = True
    one_layer_only: bool = True

    mutates_objective_tree: bool = False
    mutates_runtime_topology: bool = False
    creates_runtime_tasks: bool = False

    routes_questions: bool = False
    realizes_leaves: bool = False
    executes_leaves: bool = False
    consumes_leaf_results: bool = False
    builds_uphill_answer: bool = False
    consumes_uphill_answer_at_parent: bool = False
    asks_human_now: bool = False

    created_at: str = ""

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["prerequisite_refs"] = [
            ref.to_dict()
            for ref in self.prerequisite_refs
        ]
        return payload


@dataclass(frozen=True)
class ObjectiveAgentBidirectionalGrowthWorkflowValidationResult:
    version: str
    is_valid: bool

    workflow_id: str = ""

    prerequisite_count: int = 0
    required_prerequisite_count: int = 0

    safe_pause_required: bool = False
    one_layer_only: bool = False

    mutates_objective_tree: bool = False
    mutates_runtime_topology: bool = False
    creates_runtime_tasks: bool = False

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _workflow_id(
    *,
    source_node_id: str,
    parent_question_id: str,
) -> str:
    cleaned_source = _clean_text(source_node_id) or "missing_source"
    cleaned_question = _clean_text(parent_question_id) or "no_parent_question"
    return (
        f"bidirectional_workflow_{cleaned_source}_"
        f"{cleaned_question}_{uuid4().hex[:10]}"
    )


def _normalize_prerequisite_type(value: Any) -> str:
    cleaned = _clean_text(value)

    if cleaned in _ALLOWED_PREREQUISITE_TYPES:
        return cleaned

    return OBJECTIVE_AGENT_PREREQUISITE_TYPE_BLOCKED_CONTEXT


def _normalize_prerequisite_status(value: Any) -> str:
    cleaned = _clean_text(value)

    if cleaned in _ALLOWED_PREREQUISITE_STATUSES:
        return cleaned

    return OBJECTIVE_AGENT_PREREQUISITE_STATUS_PENDING


def make_child_question_prerequisite_ref(
    *,
    owner_node_id: str,
    owner_node_label: str,
    planned_question: Any,
    source_plan_id: str = "",
    source_plan_kind: str = "",
    created_at: Optional[str] = None,
) -> ObjectiveAgentPrerequisiteRuntimeRef:
    planned_question_id = _clean_text(
        getattr(planned_question, "planned_question_id", "")
    )

    target_node_id = _clean_text(getattr(planned_question, "target_node_id", ""))
    target_node_label = _clean_text(getattr(planned_question, "target_node_label", ""))

    question_text = _clean_text(getattr(planned_question, "question_text", ""))
    summary = (
        f"Route planned downhill question to {target_node_label or target_node_id}."
    )

    if question_text:
        summary = f"{summary} {question_text}"

    return ObjectiveAgentPrerequisiteRuntimeRef(
        prerequisite_id=f"prereq_child_question_{planned_question_id}",
        prerequisite_type=OBJECTIVE_AGENT_PREREQUISITE_TYPE_CHILD_QUESTION,
        status=OBJECTIVE_AGENT_PREREQUISITE_STATUS_PENDING,
        owner_node_id=_clean_text(owner_node_id),
        owner_node_label=_clean_text(owner_node_label),
        summary=summary.strip(),
        required_before_uphill_answer=True,
        source_plan_id=_clean_text(source_plan_id),
        source_plan_kind=_clean_text(source_plan_kind),
        source_planned_ref_id=planned_question_id,
        target_node_id=target_node_id,
        target_node_label=target_node_label,
        expected_direction="downhill_then_uphill_answer",
        created_at=_clean_text(created_at) or _utc_now_iso(),
        warning_flags=list(getattr(planned_question, "warning_flags", []) or []),
        blocking_flags=list(getattr(planned_question, "blocking_flags", []) or []),
        metadata={
            "v5_23_1_contract_only": True,
            "routing_not_executed": True,
        },
    )


def make_leaf_need_prerequisite_ref(
    *,
    owner_node_id: str,
    owner_node_label: str,
    planned_leaf_need: Any,
    source_plan_id: str = "",
    source_plan_kind: str = "",
    created_at: Optional[str] = None,
) -> ObjectiveAgentPrerequisiteRuntimeRef:
    planned_leaf_id = _clean_text(getattr(planned_leaf_need, "planned_leaf_id", ""))

    leaf_summary = _clean_text(getattr(planned_leaf_need, "leaf_summary", ""))
    leaf_instruction = _clean_text(getattr(planned_leaf_need, "leaf_instruction", ""))

    summary = leaf_summary or "Realize planned local leaf need."
    if leaf_instruction:
        summary = f"{summary} Instruction: {leaf_instruction}"

    return ObjectiveAgentPrerequisiteRuntimeRef(
        prerequisite_id=f"prereq_leaf_need_{planned_leaf_id}",
        prerequisite_type=OBJECTIVE_AGENT_PREREQUISITE_TYPE_LEAF_NEED,
        status=OBJECTIVE_AGENT_PREREQUISITE_STATUS_PENDING,
        owner_node_id=_clean_text(owner_node_id),
        owner_node_label=_clean_text(owner_node_label),
        summary=summary.strip(),
        required_before_uphill_answer=bool(
            getattr(planned_leaf_need, "artifact_required_for_answer", True)
        ),
        source_plan_id=_clean_text(source_plan_id),
        source_plan_kind=_clean_text(source_plan_kind),
        source_planned_ref_id=planned_leaf_id,
        target_node_id=_clean_text(getattr(planned_leaf_need, "source_node_id", "")),
        target_node_label=_clean_text(getattr(planned_leaf_need, "source_node_label", "")),
        expected_direction=_clean_text(
            getattr(planned_leaf_need, "expected_result_direction", "")
        )
        or "local_then_uphill",
        created_at=_clean_text(created_at) or _utc_now_iso(),
        warning_flags=list(getattr(planned_leaf_need, "warning_flags", []) or []),
        blocking_flags=list(getattr(planned_leaf_need, "blocking_flags", []) or []),
        metadata={
            "v5_23_1_contract_only": True,
            "leaf_realization_not_executed": True,
        },
    )


def make_human_input_prerequisite_ref(
    *,
    owner_node_id: str,
    owner_node_label: str,
    human_input_need: Any,
    source_plan_id: str = "",
    source_plan_kind: str = "",
    created_at: Optional[str] = None,
) -> ObjectiveAgentPrerequisiteRuntimeRef:
    human_need_id = _clean_text(getattr(human_input_need, "human_need_id", ""))
    human_question = _clean_text(getattr(human_input_need, "human_question", ""))

    return ObjectiveAgentPrerequisiteRuntimeRef(
        prerequisite_id=f"prereq_human_input_{human_need_id}",
        prerequisite_type=OBJECTIVE_AGENT_PREREQUISITE_TYPE_HUMAN_INPUT,
        status=OBJECTIVE_AGENT_PREREQUISITE_STATUS_PENDING,
        owner_node_id=_clean_text(owner_node_id),
        owner_node_label=_clean_text(owner_node_label),
        summary=human_question or "Human input need recorded for future Maintenance Mode.",
        required_before_uphill_answer=bool(
            getattr(human_input_need, "answer_required_before_uphill_response", True)
        ),
        source_plan_id=_clean_text(source_plan_id),
        source_plan_kind=_clean_text(source_plan_kind),
        source_planned_ref_id=human_need_id,
        human_need_id=human_need_id,
        human_input_deferred_to_maintenance=True,
        expected_direction=_clean_text(
            getattr(human_input_need, "expected_result_direction", "")
        )
        or "human_then_local_then_uphill",
        created_at=_clean_text(created_at) or _utc_now_iso(),
        warning_flags=list(getattr(human_input_need, "warning_flags", []) or []),
        blocking_flags=list(getattr(human_input_need, "blocking_flags", []) or []),
        metadata={
            "v5_23_1_contract_only": True,
            "human_need_visible": True,
            "ask_human_not_executed": True,
        },
    )


def make_blocked_context_prerequisite_ref(
    *,
    owner_node_id: str,
    owner_node_label: str,
    blocked_context_summary: str,
    source_plan_id: str = "",
    source_plan_kind: str = "",
    created_at: Optional[str] = None,
) -> ObjectiveAgentPrerequisiteRuntimeRef:
    cleaned_summary = _clean_text(blocked_context_summary)

    return ObjectiveAgentPrerequisiteRuntimeRef(
        prerequisite_id=f"prereq_blocked_context_{uuid4().hex[:10]}",
        prerequisite_type=OBJECTIVE_AGENT_PREREQUISITE_TYPE_BLOCKED_CONTEXT,
        status=OBJECTIVE_AGENT_PREREQUISITE_STATUS_BLOCKED,
        owner_node_id=_clean_text(owner_node_id),
        owner_node_label=_clean_text(owner_node_label),
        summary=cleaned_summary or "Required context is missing.",
        required_before_uphill_answer=True,
        source_plan_id=_clean_text(source_plan_id),
        source_plan_kind=_clean_text(source_plan_kind),
        blocked_context_summary=cleaned_summary,
        expected_direction="blocked_until_context_available",
        created_at=_clean_text(created_at) or _utc_now_iso(),
        blocking_flags=["blocked_context_prerequisite"],
        metadata={
            "v5_23_1_contract_only": True,
            "blocked_context_visible": True,
        },
    )


def _counts_for_prerequisites(
    prerequisite_refs: list[ObjectiveAgentPrerequisiteRuntimeRef],
) -> dict[str, int]:
    counts = {
        "prerequisite_count": len(prerequisite_refs),
        "required_prerequisite_count": 0,
        "complete_prerequisite_count": 0,
        "pending_prerequisite_count": 0,
        "blocked_prerequisite_count": 0,
        "child_question_count": 0,
        "child_answer_count": 0,
        "leaf_need_count": 0,
        "leaf_result_count": 0,
        "human_input_count": 0,
        "blocked_context_count": 0,
    }

    for ref in prerequisite_refs:
        if ref.required_before_uphill_answer:
            counts["required_prerequisite_count"] += 1

        if ref.status == OBJECTIVE_AGENT_PREREQUISITE_STATUS_COMPLETE:
            counts["complete_prerequisite_count"] += 1
        elif ref.status == OBJECTIVE_AGENT_PREREQUISITE_STATUS_BLOCKED:
            counts["blocked_prerequisite_count"] += 1
        else:
            counts["pending_prerequisite_count"] += 1

        if ref.prerequisite_type == OBJECTIVE_AGENT_PREREQUISITE_TYPE_CHILD_QUESTION:
            counts["child_question_count"] += 1
        elif ref.prerequisite_type == OBJECTIVE_AGENT_PREREQUISITE_TYPE_CHILD_ANSWER:
            counts["child_answer_count"] += 1
        elif ref.prerequisite_type == OBJECTIVE_AGENT_PREREQUISITE_TYPE_LEAF_NEED:
            counts["leaf_need_count"] += 1
        elif ref.prerequisite_type == OBJECTIVE_AGENT_PREREQUISITE_TYPE_LEAF_RESULT:
            counts["leaf_result_count"] += 1
        elif ref.prerequisite_type == OBJECTIVE_AGENT_PREREQUISITE_TYPE_HUMAN_INPUT:
            counts["human_input_count"] += 1
        elif ref.prerequisite_type == OBJECTIVE_AGENT_PREREQUISITE_TYPE_BLOCKED_CONTEXT:
            counts["blocked_context_count"] += 1

    return counts


def _all_required_prerequisites_complete(
    prerequisite_refs: list[ObjectiveAgentPrerequisiteRuntimeRef],
) -> bool:
    required_refs = [
        ref for ref in prerequisite_refs
        if ref.required_before_uphill_answer
    ]

    if not required_refs:
        return False

    return all(
        ref.status == OBJECTIVE_AGENT_PREREQUISITE_STATUS_COMPLETE
        for ref in required_refs
    )


def _status_for_prerequisites(
    *,
    prerequisite_refs: list[ObjectiveAgentPrerequisiteRuntimeRef],
    blocking_flags: list[str],
) -> str:
    if blocking_flags:
        return OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_BLOCKED

    if not prerequisite_refs:
        return OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_EMPTY

    if any(
        ref.status == OBJECTIVE_AGENT_PREREQUISITE_STATUS_BLOCKED
        for ref in prerequisite_refs
    ):
        return OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_BLOCKED

    if _all_required_prerequisites_complete(prerequisite_refs):
        return OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_READY

    return OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_PENDING


def rebuild_bidirectional_growth_workflow_readiness(
    workflow: ObjectiveAgentBidirectionalGrowthWorkflowUnit,
) -> ObjectiveAgentBidirectionalGrowthWorkflowUnit:
    counts = _counts_for_prerequisites(workflow.prerequisite_refs)
    all_required_complete = _all_required_prerequisites_complete(
        workflow.prerequisite_refs
    )

    status = _status_for_prerequisites(
        prerequisite_refs=workflow.prerequisite_refs,
        blocking_flags=list(workflow.blocking_flags),
    )

    return replace(
        workflow,
        status=status,
        prerequisite_count=counts["prerequisite_count"],
        required_prerequisite_count=counts["required_prerequisite_count"],
        complete_prerequisite_count=counts["complete_prerequisite_count"],
        pending_prerequisite_count=counts["pending_prerequisite_count"],
        blocked_prerequisite_count=counts["blocked_prerequisite_count"],
        child_question_count=counts["child_question_count"],
        child_answer_count=counts["child_answer_count"],
        leaf_need_count=counts["leaf_need_count"],
        leaf_result_count=counts["leaf_result_count"],
        human_input_count=counts["human_input_count"],
        blocked_context_count=counts["blocked_context_count"],
        has_child_question_prerequisites=counts["child_question_count"] > 0,
        has_leaf_need_prerequisites=counts["leaf_need_count"] > 0,
        has_human_input_prerequisites=counts["human_input_count"] > 0,
        has_blocked_context_prerequisites=counts["blocked_context_count"] > 0,
        all_required_prerequisites_complete=all_required_complete,
        ready_to_answer_uphill=(
            status == OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_READY
        ),
    )


def build_bidirectional_growth_workflow_unit(
    *,
    tree_id: str,
    source_node_id: str,
    source_node_label: str,
    source_agent_id: str = "",
    parent_question_id: str = "",
    parent_source_node_id: str = "",
    parent_source_node_label: str = "",
    parent_question_text: str = "",
    strategy_decision: str = "",
    prerequisite_refs: Optional[list[ObjectiveAgentPrerequisiteRuntimeRef]] = None,
    workflow_id: str = "",
    created_at: Optional[str] = None,
    message: str = "",
    warning_flags: Optional[list[str]] = None,
    blocking_flags: Optional[list[str]] = None,
) -> ObjectiveAgentBidirectionalGrowthWorkflowUnit:
    actual_created_at = _clean_text(created_at) or _utc_now_iso()
    cleaned_source_node_id = _clean_text(source_node_id)
    actual_workflow_id = _clean_text(workflow_id) or _workflow_id(
        source_node_id=cleaned_source_node_id,
        parent_question_id=parent_question_id,
    )

    actual_prerequisites = list(prerequisite_refs or [])
    actual_warning_flags = list(warning_flags or [])
    actual_blocking_flags = list(blocking_flags or [])

    if not _clean_text(tree_id):
        actual_blocking_flags.append("missing_tree_id")

    if not cleaned_source_node_id:
        actual_blocking_flags.append("missing_source_node_id")

    for ref in actual_prerequisites:
        if ref.prerequisite_type not in _ALLOWED_PREREQUISITE_TYPES:
            actual_blocking_flags.append("invalid_prerequisite_type")

        if ref.status not in _ALLOWED_PREREQUISITE_STATUSES:
            actual_blocking_flags.append("invalid_prerequisite_status")

        actual_warning_flags.extend(ref.warning_flags)
        actual_blocking_flags.extend(ref.blocking_flags)

    built = bool(_clean_text(tree_id) and cleaned_source_node_id)

    workflow = ObjectiveAgentBidirectionalGrowthWorkflowUnit(
        version=OBJECTIVE_AGENT_PREREQUISITE_RUNTIME_VERSION,
        built=built,
        workflow_id=actual_workflow_id,
        workflow_kind=OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_KIND,
        status=OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_PENDING,
        tree_id=_clean_text(tree_id),
        source_node_id=cleaned_source_node_id,
        source_node_label=_clean_text(source_node_label),
        source_agent_id=_clean_text(source_agent_id),
        parent_question_id=_clean_text(parent_question_id),
        parent_source_node_id=_clean_text(parent_source_node_id),
        parent_source_node_label=_clean_text(parent_source_node_label),
        parent_question_text=_clean_text(parent_question_text),
        strategy_decision=_clean_text(strategy_decision),
        prerequisite_refs=actual_prerequisites,
        safe_pause_required=True,
        one_layer_only=True,
        mutates_objective_tree=False,
        mutates_runtime_topology=False,
        creates_runtime_tasks=False,
        routes_questions=False,
        realizes_leaves=False,
        executes_leaves=False,
        consumes_leaf_results=False,
        builds_uphill_answer=False,
        consumes_uphill_answer_at_parent=False,
        asks_human_now=False,
        created_at=actual_created_at,
        message=(
            _clean_text(message)
            or "V5.23.1 workflow contract built; execution has not run."
        ),
        warning_flags=actual_warning_flags,
        blocking_flags=actual_blocking_flags,
    )

    return rebuild_bidirectional_growth_workflow_readiness(workflow)


def build_bidirectional_growth_workflow_unit_from_v522_plans(
    *,
    child_question_plan: Any = None,
    leaf_need_plan: Any = None,
    mixed_plan: Any = None,
    blocked_context_summary: str = "",
    workflow_id: str = "",
    created_at: Optional[str] = None,
) -> ObjectiveAgentBidirectionalGrowthWorkflowUnit:
    actual_created_at = _clean_text(created_at) or _utc_now_iso()

    if mixed_plan is not None:
        if child_question_plan is None:
            child_question_plan = getattr(mixed_plan, "child_question_plan", None)

        if leaf_need_plan is None:
            leaf_need_plan = getattr(mixed_plan, "leaf_need_plan", None)

        human_input_need = getattr(mixed_plan, "human_input_need", None)
        tree_id = _clean_text(getattr(mixed_plan, "tree_id", ""))
        source_node_id = _clean_text(getattr(mixed_plan, "source_node_id", ""))
        source_node_label = _clean_text(getattr(mixed_plan, "source_node_label", ""))
        source_agent_id = _clean_text(getattr(mixed_plan, "source_agent_id", ""))
        parent_question_id = _clean_text(getattr(mixed_plan, "parent_question_id", ""))
        parent_source_node_id = _clean_text(
            getattr(mixed_plan, "parent_source_node_id", "")
        )
        parent_source_node_label = _clean_text(
            getattr(mixed_plan, "parent_source_node_label", "")
        )
        parent_question_text = _clean_text(getattr(mixed_plan, "parent_question_text", ""))
        strategy_decision = "mixed_prerequisites"
        source_plan_id = _clean_text(getattr(mixed_plan, "plan_id", ""))
        source_plan_kind = _clean_text(getattr(mixed_plan, "plan_kind", ""))
    else:
        human_input_need = None
        source_plan = child_question_plan or leaf_need_plan
        tree_id = _clean_text(getattr(source_plan, "tree_id", ""))
        source_node_id = _clean_text(getattr(source_plan, "source_node_id", ""))
        source_node_label = _clean_text(getattr(source_plan, "source_node_label", ""))
        source_agent_id = _clean_text(getattr(source_plan, "source_agent_id", ""))
        parent_question_id = _clean_text(getattr(source_plan, "parent_question_id", ""))
        parent_source_node_id = _clean_text(
            getattr(source_plan, "parent_source_node_id", "")
        )
        parent_source_node_label = _clean_text(
            getattr(source_plan, "parent_source_node_label", "")
        )
        parent_question_text = _clean_text(getattr(source_plan, "parent_question_text", ""))
        strategy_decision = _clean_text(getattr(source_plan, "strategy_decision", ""))
        source_plan_id = _clean_text(getattr(source_plan, "plan_id", ""))
        source_plan_kind = _clean_text(getattr(source_plan, "plan_kind", ""))

    prerequisite_refs: list[ObjectiveAgentPrerequisiteRuntimeRef] = []
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    if child_question_plan is not None:
        warning_flags.extend(list(getattr(child_question_plan, "warning_flags", []) or []))
        blocking_flags.extend(list(getattr(child_question_plan, "blocking_flags", []) or []))

        for planned_question in list(
            getattr(child_question_plan, "planned_questions", []) or []
        ):
            prerequisite_refs.append(
                make_child_question_prerequisite_ref(
                    owner_node_id=source_node_id,
                    owner_node_label=source_node_label,
                    planned_question=planned_question,
                    source_plan_id=_clean_text(
                        getattr(child_question_plan, "plan_id", source_plan_id)
                    ),
                    source_plan_kind=_clean_text(
                        getattr(child_question_plan, "plan_kind", source_plan_kind)
                    ),
                    created_at=actual_created_at,
                )
            )

    if leaf_need_plan is not None:
        warning_flags.extend(list(getattr(leaf_need_plan, "warning_flags", []) or []))
        blocking_flags.extend(list(getattr(leaf_need_plan, "blocking_flags", []) or []))

        for planned_leaf_need in list(
            getattr(leaf_need_plan, "planned_leaf_needs", []) or []
        ):
            prerequisite_refs.append(
                make_leaf_need_prerequisite_ref(
                    owner_node_id=source_node_id,
                    owner_node_label=source_node_label,
                    planned_leaf_need=planned_leaf_need,
                    source_plan_id=_clean_text(
                        getattr(leaf_need_plan, "plan_id", source_plan_id)
                    ),
                    source_plan_kind=_clean_text(
                        getattr(leaf_need_plan, "plan_kind", source_plan_kind)
                    ),
                    created_at=actual_created_at,
                )
            )

    if human_input_need is not None:
        prerequisite_refs.append(
            make_human_input_prerequisite_ref(
                owner_node_id=source_node_id,
                owner_node_label=source_node_label,
                human_input_need=human_input_need,
                source_plan_id=source_plan_id,
                source_plan_kind=source_plan_kind,
                created_at=actual_created_at,
            )
        )

    if _clean_text(blocked_context_summary):
        prerequisite_refs.append(
            make_blocked_context_prerequisite_ref(
                owner_node_id=source_node_id,
                owner_node_label=source_node_label,
                blocked_context_summary=blocked_context_summary,
                source_plan_id=source_plan_id,
                source_plan_kind=source_plan_kind,
                created_at=actual_created_at,
            )
        )

    return build_bidirectional_growth_workflow_unit(
        tree_id=tree_id,
        source_node_id=source_node_id,
        source_node_label=source_node_label,
        source_agent_id=source_agent_id,
        parent_question_id=parent_question_id,
        parent_source_node_id=parent_source_node_id,
        parent_source_node_label=parent_source_node_label,
        parent_question_text=parent_question_text,
        strategy_decision=strategy_decision,
        prerequisite_refs=prerequisite_refs,
        workflow_id=workflow_id,
        created_at=actual_created_at,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )


def mark_bidirectional_workflow_prerequisite_complete(
    *,
    workflow: ObjectiveAgentBidirectionalGrowthWorkflowUnit,
    prerequisite_id: str,
    result_ref: str = "",
) -> ObjectiveAgentBidirectionalGrowthWorkflowUnit:
    cleaned_prerequisite_id = _clean_text(prerequisite_id)
    cleaned_result_ref = _clean_text(result_ref)

    updated_refs: list[ObjectiveAgentPrerequisiteRuntimeRef] = []

    for ref in workflow.prerequisite_refs:
        if ref.prerequisite_id != cleaned_prerequisite_id:
            updated_refs.append(ref)
            continue

        if ref.prerequisite_type == OBJECTIVE_AGENT_PREREQUISITE_TYPE_CHILD_QUESTION:
            updated_refs.append(
                replace(
                    ref,
                    status=OBJECTIVE_AGENT_PREREQUISITE_STATUS_COMPLETE,
                    routed_question_id=cleaned_result_ref,
                )
            )
        elif ref.prerequisite_type == OBJECTIVE_AGENT_PREREQUISITE_TYPE_LEAF_NEED:
            updated_refs.append(
                replace(
                    ref,
                    status=OBJECTIVE_AGENT_PREREQUISITE_STATUS_COMPLETE,
                    realized_leaf_task_id=cleaned_result_ref,
                )
            )
        elif ref.prerequisite_type == OBJECTIVE_AGENT_PREREQUISITE_TYPE_HUMAN_INPUT:
            updated_refs.append(
                replace(
                    ref,
                    status=OBJECTIVE_AGENT_PREREQUISITE_STATUS_COMPLETE,
                    metadata={
                        **dict(ref.metadata or {}),
                        "human_input_available": bool(cleaned_result_ref),
                        "human_input_ref": cleaned_result_ref,
                    },
                )
            )
        else:
            updated_refs.append(
                replace(
                    ref,
                    status=OBJECTIVE_AGENT_PREREQUISITE_STATUS_COMPLETE,
                    metadata={
                        **dict(ref.metadata or {}),
                        "completion_result_ref": cleaned_result_ref,
                    },
                )
            )

    updated_workflow = replace(workflow, prerequisite_refs=updated_refs)
    return rebuild_bidirectional_growth_workflow_readiness(updated_workflow)


def validate_bidirectional_growth_workflow_unit(
    workflow: ObjectiveAgentBidirectionalGrowthWorkflowUnit,
) -> ObjectiveAgentBidirectionalGrowthWorkflowValidationResult:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    if workflow.version != OBJECTIVE_AGENT_PREREQUISITE_RUNTIME_VERSION:
        blocking_flags.append("invalid_workflow_version")

    if not workflow.built:
        blocking_flags.append("workflow_not_built")

    if not workflow.safe_pause_required:
        blocking_flags.append("missing_safe_pause_requirement")

    if not workflow.one_layer_only:
        blocking_flags.append("workflow_not_limited_to_one_layer")

    if workflow.mutates_objective_tree:
        blocking_flags.append("workflow_claims_objective_tree_mutation")

    if workflow.mutates_runtime_topology:
        blocking_flags.append("workflow_claims_runtime_topology_mutation")

    if workflow.creates_runtime_tasks:
        blocking_flags.append("workflow_claims_runtime_task_creation")

    if workflow.routes_questions:
        blocking_flags.append("v5_23_1_must_not_route_questions")

    if workflow.realizes_leaves:
        blocking_flags.append("v5_23_1_must_not_realize_leaves")

    if workflow.executes_leaves:
        blocking_flags.append("v5_23_1_must_not_execute_leaves")

    if workflow.asks_human_now:
        blocking_flags.append("v5_23_1_must_not_ask_human_now")

    if not workflow.prerequisite_refs:
        warning_flags.append("workflow_has_no_prerequisites")

    for ref in workflow.prerequisite_refs:
        if ref.prerequisite_type not in _ALLOWED_PREREQUISITE_TYPES:
            blocking_flags.append("invalid_prerequisite_type")

        if ref.status not in _ALLOWED_PREREQUISITE_STATUSES:
            blocking_flags.append("invalid_prerequisite_status")

        if ref.prerequisite_type == OBJECTIVE_AGENT_PREREQUISITE_TYPE_HUMAN_INPUT:
            if not ref.human_input_deferred_to_maintenance:
                blocking_flags.append("human_input_not_deferred_to_maintenance")

    warning_flags.extend(workflow.warning_flags)
    blocking_flags.extend(workflow.blocking_flags)

    return ObjectiveAgentBidirectionalGrowthWorkflowValidationResult(
        version=OBJECTIVE_AGENT_PREREQUISITE_RUNTIME_VERSION,
        is_valid=not blocking_flags,
        workflow_id=workflow.workflow_id,
        prerequisite_count=workflow.prerequisite_count,
        required_prerequisite_count=workflow.required_prerequisite_count,
        safe_pause_required=workflow.safe_pause_required,
        one_layer_only=workflow.one_layer_only,
        mutates_objective_tree=workflow.mutates_objective_tree,
        mutates_runtime_topology=workflow.mutates_runtime_topology,
        creates_runtime_tasks=workflow.creates_runtime_tasks,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )