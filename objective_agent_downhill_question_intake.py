from __future__ import annotations

from dataclasses import asdict, dataclass, field, replace
from datetime import datetime, timezone
from typing import Any, Optional

from objective_agent import (
    OBJECTIVE_AGENT_METADATA_KEY,
    OBJECTIVE_AGENT_STATUS_READY,
    ObjectiveAgentState,
)
from objective_agent_downhill_question import (
    OBJECTIVE_AGENT_DOWNHILL_QUESTION_VERSION,
)
from objective_agent_downhill_question_router import (
    OBJECTIVE_AGENT_DOWNHILL_QUESTION_METADATA_KEY,
    OBJECTIVE_AGENT_DOWNHILL_QUESTION_ROUTER_VERSION,
    get_pending_downhill_questions_from_state,
)
from objective_agent_registry import (
    ObjectiveAgentRegistry,
    get_objective_agent_state_for_node,
    make_objective_agent_registry,
    refresh_objective_agent_node_metadata_from_registry,
    update_objective_agent_state_in_registry,
    validate_objective_agent_registry,
)


# ============================================================
# PROJECT CRANKSHAFT V5.21.3
# CHILD QUESTION INTAKE / ANSWER READINESS
# ============================================================
#
# What this module does:
# - Reads pending downhill questions from a target child/workstream agent state.
# - Builds a child question intake report.
# - Selects one pending question and prepares an answer-cycle context.
# - Marks the child state as ready to answer uphill later.
#
# What this module does NOT do:
# - It does not generate the answer.
# - It does not consume an answer.
# - It does not execute a provider/model.
# - It does not create RuntimeTasks.
# - It does not mutate RuntimeTopology.
# - It does not change ObjectiveTree structure.
# - It does not execute leaf tasks.
# - It does not call live Ollama.
# - It does not route or control Artificial Judgment.


OBJECTIVE_AGENT_DOWNHILL_QUESTION_INTAKE_VERSION = (
    "v5_21_3_child_question_intake_answer_readiness"
)

OBJECTIVE_AGENT_DOWNHILL_QUESTION_INTAKE_STATUS_READY = (
    "downhill_question_intake_ready"
)
OBJECTIVE_AGENT_DOWNHILL_QUESTION_INTAKE_STATUS_BLOCKED = (
    "downhill_question_intake_blocked"
)

OBJECTIVE_AGENT_DOWNHILL_ANSWER_CONTEXT_KIND = "downhill_answer_cycle_context"


@dataclass(frozen=True)
class ObjectiveAgentPendingDownhillQuestionRecord:
    question_id: str
    source_node_id: str
    source_node_label: str
    target_node_id: str
    target_node_label: str

    question_kind: str
    question_text: str

    reason: str = ""
    requested_output: str = ""
    context_summary: str = ""

    route_version: str = ""
    route_status: str = ""
    answer_status: str = ""

    expected_answer_direction: str = "uphill"
    routed_at: str = ""
    created_at: str = ""

    is_answer_pending: bool = False
    is_routable_question: bool = False

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentDownhillQuestionIntakeReport:
    version: str
    built: bool

    tree_id: str
    target_node_id: str
    target_node_label: str

    target_agent_id: str = ""
    target_status: str = ""
    target_cycle_index: int = 0

    pending_question_count: int = 0
    answer_pending_count: int = 0
    routable_question_count: int = 0

    selected_question_id: str = ""
    selected_question_text: str = ""
    selected_source_node_id: str = ""
    selected_source_node_label: str = ""

    needs_downhill_answer_cycle: bool = False
    answer_context_ready: bool = False

    pending_question_records: list[ObjectiveAgentPendingDownhillQuestionRecord] = field(
        default_factory=list
    )
    selected_question_record: Optional[ObjectiveAgentPendingDownhillQuestionRecord] = None

    registry_valid: bool = False
    registry_state_count: int = 0

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)

        if self.selected_question_record is not None:
            payload["selected_question_record"] = (
                self.selected_question_record.to_dict()
            )

        payload["pending_question_records"] = [
            record.to_dict()
            for record in self.pending_question_records
        ]

        return payload


@dataclass(frozen=True)
class ObjectiveAgentDownhillAnswerCycleContext:
    version: str
    built: bool

    context_kind: str

    tree_id: str
    target_node_id: str
    target_node_label: str
    target_agent_id: str

    question_id: str
    source_node_id: str
    source_node_label: str

    question_kind: str
    question_text: str

    reason: str = ""
    requested_output: str = ""
    context_summary: str = ""

    child_local_state_summary: str = ""
    child_latest_artifact_ref: str = ""

    expected_answer_direction: str = "uphill"
    answer_required: bool = True

    built_at: str = ""

    intake_report: Optional[ObjectiveAgentDownhillQuestionIntakeReport] = None

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)

        if self.intake_report is not None:
            payload["intake_report"] = self.intake_report.to_dict()

        return payload


@dataclass(frozen=True)
class ObjectiveAgentDownhillQuestionIntakeApplyResult:
    version: str
    applied: bool

    tree_id: str
    target_node_id: str
    target_node_label: str

    target_agent_id: str = ""
    selected_question_id: str = ""

    answer_context_ready: bool = False
    target_state_updated: bool = False
    node_metadata_refreshed: bool = False

    intake_report: Optional[ObjectiveAgentDownhillQuestionIntakeReport] = None
    answer_context: Optional[ObjectiveAgentDownhillAnswerCycleContext] = None
    updated_state: Optional[ObjectiveAgentState] = None

    registry_valid: bool = False
    registry_state_count: int = 0

    applied_at: str = ""

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)

        if self.intake_report is not None:
            payload["intake_report"] = self.intake_report.to_dict()

        if self.answer_context is not None:
            payload["answer_context"] = self.answer_context.to_dict()

        if self.updated_state is not None:
            payload["updated_state"] = self.updated_state.to_dict()

        return payload


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _tree_id(tree: Any) -> str:
    return _clean_text(getattr(tree, "tree_id", ""))


def _node_label(tree: Any, node_id: str) -> str:
    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        return ""

    if node_id not in tree.nodes_by_id:
        return ""

    node = tree.get_node(node_id)

    return _clean_text(getattr(node, "label", "")) or node_id


def _blocked_intake_report(
    *,
    tree: Any = None,
    target_node_id: str = "",
    target_node_label: str = "",
    target_agent_id: str = "",
    message: str,
    blocking_flags: list[str],
    warning_flags: Optional[list[str]] = None,
) -> ObjectiveAgentDownhillQuestionIntakeReport:
    cleaned_target_id = _clean_text(target_node_id)

    return ObjectiveAgentDownhillQuestionIntakeReport(
        version=OBJECTIVE_AGENT_DOWNHILL_QUESTION_INTAKE_VERSION,
        built=False,
        tree_id=_tree_id(tree),
        target_node_id=cleaned_target_id,
        target_node_label=(
            _clean_text(target_node_label)
            or _node_label(tree, cleaned_target_id)
        ),
        target_agent_id=target_agent_id,
        message=message,
        warning_flags=list(warning_flags or []),
        blocking_flags=list(blocking_flags),
    )


def _blocked_context(
    *,
    tree: Any = None,
    target_node_id: str = "",
    target_node_label: str = "",
    target_agent_id: str = "",
    question_id: str = "",
    intake_report: Optional[ObjectiveAgentDownhillQuestionIntakeReport] = None,
    message: str,
    blocking_flags: list[str],
    warning_flags: Optional[list[str]] = None,
    built_at: Optional[str] = None,
) -> ObjectiveAgentDownhillAnswerCycleContext:
    cleaned_target_id = _clean_text(target_node_id)

    return ObjectiveAgentDownhillAnswerCycleContext(
        version=OBJECTIVE_AGENT_DOWNHILL_QUESTION_INTAKE_VERSION,
        built=False,
        context_kind=OBJECTIVE_AGENT_DOWNHILL_ANSWER_CONTEXT_KIND,
        tree_id=_tree_id(tree),
        target_node_id=cleaned_target_id,
        target_node_label=(
            _clean_text(target_node_label)
            or _node_label(tree, cleaned_target_id)
        ),
        target_agent_id=target_agent_id,
        question_id=_clean_text(question_id),
        source_node_id="",
        source_node_label="",
        question_kind="",
        question_text="",
        intake_report=intake_report,
        built_at=_clean_text(built_at) or _utc_now_iso(),
        message=message,
        warning_flags=list(warning_flags or []),
        blocking_flags=list(blocking_flags),
    )


def _blocked_apply_result(
    *,
    tree: Any = None,
    target_node_id: str = "",
    target_node_label: str = "",
    target_agent_id: str = "",
    selected_question_id: str = "",
    intake_report: Optional[ObjectiveAgentDownhillQuestionIntakeReport] = None,
    answer_context: Optional[ObjectiveAgentDownhillAnswerCycleContext] = None,
    message: str,
    blocking_flags: list[str],
    warning_flags: Optional[list[str]] = None,
    applied_at: Optional[str] = None,
) -> ObjectiveAgentDownhillQuestionIntakeApplyResult:
    cleaned_target_id = _clean_text(target_node_id)

    return ObjectiveAgentDownhillQuestionIntakeApplyResult(
        version=OBJECTIVE_AGENT_DOWNHILL_QUESTION_INTAKE_VERSION,
        applied=False,
        tree_id=_tree_id(tree),
        target_node_id=cleaned_target_id,
        target_node_label=(
            _clean_text(target_node_label)
            or _node_label(tree, cleaned_target_id)
        ),
        target_agent_id=target_agent_id,
        selected_question_id=_clean_text(selected_question_id),
        intake_report=intake_report,
        answer_context=answer_context,
        applied_at=_clean_text(applied_at) or _utc_now_iso(),
        message=message,
        warning_flags=list(warning_flags or []),
        blocking_flags=list(blocking_flags),
    )


def build_pending_downhill_question_record(
    question_payload: dict[str, Any],
) -> ObjectiveAgentPendingDownhillQuestionRecord:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    question_id = _clean_text(question_payload.get("question_id", ""))
    source_node_id = _clean_text(question_payload.get("source_node_id", ""))
    target_node_id = _clean_text(question_payload.get("target_node_id", ""))
    question_text = _clean_text(question_payload.get("question_text", ""))
    answer_status = _clean_text(question_payload.get("answer_status", ""))
    expected_answer_direction = _clean_text(
        question_payload.get("expected_answer_direction", "")
    )

    if not question_id:
        blocking_flags.append("pending_question_missing_question_id")

    if not source_node_id:
        blocking_flags.append("pending_question_missing_source_node_id")

    if not target_node_id:
        blocking_flags.append("pending_question_missing_target_node_id")

    if not question_text:
        blocking_flags.append("pending_question_missing_question_text")

    if expected_answer_direction != "uphill":
        blocking_flags.append("pending_question_expected_answer_not_uphill")

    is_answer_pending = answer_status in {"pending_answer", ""}
    is_routable_question = bool(
        not blocking_flags
        and _clean_text(question_payload.get("version", ""))
        == OBJECTIVE_AGENT_DOWNHILL_QUESTION_VERSION
        and _clean_text(question_payload.get("route_version", ""))
        == OBJECTIVE_AGENT_DOWNHILL_QUESTION_ROUTER_VERSION
        and is_answer_pending
    )

    if not is_routable_question and not blocking_flags:
        warning_flags.append("pending_question_not_routable_for_answer_context")

    return ObjectiveAgentPendingDownhillQuestionRecord(
        question_id=question_id,
        source_node_id=source_node_id,
        source_node_label=_clean_text(question_payload.get("source_node_label", "")),
        target_node_id=target_node_id,
        target_node_label=_clean_text(question_payload.get("target_node_label", "")),
        question_kind=_clean_text(question_payload.get("question_kind", "")),
        question_text=question_text,
        reason=_clean_text(question_payload.get("reason", "")),
        requested_output=_clean_text(question_payload.get("requested_output", "")),
        context_summary=_clean_text(question_payload.get("context_summary", "")),
        route_version=_clean_text(question_payload.get("route_version", "")),
        route_status=_clean_text(question_payload.get("route_status", "")),
        answer_status=answer_status or "pending_answer",
        expected_answer_direction=expected_answer_direction,
        routed_at=_clean_text(question_payload.get("routed_at", "")),
        created_at=_clean_text(question_payload.get("created_at", "")),
        is_answer_pending=is_answer_pending,
        is_routable_question=is_routable_question,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )


def build_downhill_question_intake_report(
    *,
    tree: Any,
    registry: Optional[ObjectiveAgentRegistry],
    target_node_id: str,
    selected_question_id: Optional[str] = None,
) -> ObjectiveAgentDownhillQuestionIntakeReport:
    """
    Build an intake report from a child/workstream target state.
    """

    if registry is None:
        registry = make_objective_agent_registry()

    cleaned_target_id = _clean_text(target_node_id)

    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        return _blocked_intake_report(
            tree=tree,
            target_node_id=cleaned_target_id,
            message="Cannot build downhill question intake: ObjectiveTree is missing.",
            blocking_flags=["missing_objective_tree"],
        )

    if cleaned_target_id not in tree.nodes_by_id:
        return _blocked_intake_report(
            tree=tree,
            target_node_id=cleaned_target_id,
            message="Cannot build downhill question intake: target node missing.",
            blocking_flags=["target_node_missing"],
        )

    state = get_objective_agent_state_for_node(
        registry,
        cleaned_target_id,
    )

    if state is None:
        return _blocked_intake_report(
            tree=tree,
            target_node_id=cleaned_target_id,
            message="Cannot build downhill question intake: target agent state missing.",
            blocking_flags=["missing_target_agent_state"],
        )

    pending_payloads = get_pending_downhill_questions_from_state(state)
    records = [
        build_pending_downhill_question_record(payload)
        for payload in pending_payloads
    ]

    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    for record in records:
        warning_flags.extend(record.warning_flags)
        blocking_flags.extend(record.blocking_flags)

    answer_pending_records = [
        record
        for record in records
        if record.is_answer_pending
    ]

    routable_records = [
        record
        for record in records
        if record.is_routable_question
    ]

    cleaned_selected_question_id = _clean_text(selected_question_id)

    selected_record: Optional[ObjectiveAgentPendingDownhillQuestionRecord] = None

    if cleaned_selected_question_id:
        matching = [
            record
            for record in routable_records
            if record.question_id == cleaned_selected_question_id
        ]

        if not matching:
            return _blocked_intake_report(
                tree=tree,
                target_node_id=cleaned_target_id,
                target_agent_id=state.agent_id,
                message="Cannot build downhill question intake: selected question is not pending/routable.",
                warning_flags=warning_flags,
                blocking_flags=[
                    *blocking_flags,
                    "selected_question_not_pending_or_routable",
                ],
            )

        selected_record = matching[0]
    elif routable_records:
        selected_record = routable_records[0]

    if not records:
        return _blocked_intake_report(
            tree=tree,
            target_node_id=cleaned_target_id,
            target_agent_id=state.agent_id,
            message="Cannot build downhill question intake: no pending downhill questions.",
            blocking_flags=["no_pending_downhill_questions"],
        )

    if not selected_record:
        return _blocked_intake_report(
            tree=tree,
            target_node_id=cleaned_target_id,
            target_agent_id=state.agent_id,
            message="Cannot build downhill question intake: no routable pending questions.",
            warning_flags=warning_flags,
            blocking_flags=[
                *blocking_flags,
                "no_routable_pending_downhill_questions",
            ],
        )

    registry_validation = validate_objective_agent_registry(registry)
    warning_flags.extend(registry_validation.warning_flags)
    blocking_flags.extend(registry_validation.blocking_flags)

    built = bool(
        selected_record is not None
        and registry_validation.is_valid
        and not blocking_flags
    )

    return ObjectiveAgentDownhillQuestionIntakeReport(
        version=OBJECTIVE_AGENT_DOWNHILL_QUESTION_INTAKE_VERSION,
        built=built,
        tree_id=_tree_id(tree),
        target_node_id=cleaned_target_id,
        target_node_label=_node_label(tree, cleaned_target_id),
        target_agent_id=state.agent_id,
        target_status=state.status,
        target_cycle_index=state.cycle_index,
        pending_question_count=len(records),
        answer_pending_count=len(answer_pending_records),
        routable_question_count=len(routable_records),
        selected_question_id=selected_record.question_id,
        selected_question_text=selected_record.question_text,
        selected_source_node_id=selected_record.source_node_id,
        selected_source_node_label=selected_record.source_node_label,
        needs_downhill_answer_cycle=bool(
            state.metadata.get("needs_downhill_answer_cycle", False)
        ),
        answer_context_ready=built,
        pending_question_records=records,
        selected_question_record=selected_record,
        registry_valid=registry_validation.is_valid,
        registry_state_count=len(registry.states_by_node_id),
        message=(
            f"{_node_label(tree, cleaned_target_id)} has a pending downhill "
            "question ready for answer context."
        ),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )


def build_downhill_answer_cycle_context(
    *,
    tree: Any,
    registry: Optional[ObjectiveAgentRegistry],
    target_node_id: str,
    selected_question_id: Optional[str] = None,
    built_at: Optional[str] = None,
) -> ObjectiveAgentDownhillAnswerCycleContext:
    """
    Build answer-cycle context for one selected pending downhill question.
    """

    if registry is None:
        registry = make_objective_agent_registry()

    cleaned_target_id = _clean_text(target_node_id)
    actual_built_at = _clean_text(built_at) or _utc_now_iso()

    intake_report = build_downhill_question_intake_report(
        tree=tree,
        registry=registry,
        target_node_id=cleaned_target_id,
        selected_question_id=selected_question_id,
    )

    if not intake_report.built or intake_report.selected_question_record is None:
        return _blocked_context(
            tree=tree,
            target_node_id=cleaned_target_id,
            target_node_label=intake_report.target_node_label,
            target_agent_id=intake_report.target_agent_id,
            question_id=_clean_text(selected_question_id),
            intake_report=intake_report,
            built_at=actual_built_at,
            message="Cannot build downhill answer context: intake report was not built.",
            warning_flags=list(intake_report.warning_flags),
            blocking_flags=list(
                intake_report.blocking_flags
                or ["downhill_question_intake_not_built"]
            ),
        )

    state = get_objective_agent_state_for_node(
        registry,
        cleaned_target_id,
    )

    if state is None:
        return _blocked_context(
            tree=tree,
            target_node_id=cleaned_target_id,
            target_node_label=intake_report.target_node_label,
            target_agent_id=intake_report.target_agent_id,
            question_id=intake_report.selected_question_id,
            intake_report=intake_report,
            built_at=actual_built_at,
            message="Cannot build downhill answer context: target state missing.",
            blocking_flags=["missing_target_agent_state"],
        )

    record = intake_report.selected_question_record

    return ObjectiveAgentDownhillAnswerCycleContext(
        version=OBJECTIVE_AGENT_DOWNHILL_QUESTION_INTAKE_VERSION,
        built=True,
        context_kind=OBJECTIVE_AGENT_DOWNHILL_ANSWER_CONTEXT_KIND,
        tree_id=intake_report.tree_id,
        target_node_id=intake_report.target_node_id,
        target_node_label=intake_report.target_node_label,
        target_agent_id=state.agent_id,
        question_id=record.question_id,
        source_node_id=record.source_node_id,
        source_node_label=record.source_node_label,
        question_kind=record.question_kind,
        question_text=record.question_text,
        reason=record.reason,
        requested_output=record.requested_output,
        context_summary=record.context_summary,
        child_local_state_summary=_clean_text(state.local_state_summary),
        child_latest_artifact_ref=_clean_text(state.latest_agent_artifact_ref),
        expected_answer_direction="uphill",
        answer_required=True,
        built_at=actual_built_at,
        intake_report=intake_report,
        message=(
            f"{intake_report.target_node_label} answer context prepared for "
            f"question {record.question_id}."
        ),
        warning_flags=list(intake_report.warning_flags),
        blocking_flags=[],
    )


def apply_downhill_question_intake_to_target_state(
    *,
    state: ObjectiveAgentState,
    answer_context: ObjectiveAgentDownhillAnswerCycleContext,
    applied_at: Optional[str] = None,
) -> ObjectiveAgentState:
    actual_applied_at = _clean_text(applied_at) or _utc_now_iso()

    metadata = {
        **dict(state.metadata),
        "downhill_question_intake_version": OBJECTIVE_AGENT_DOWNHILL_QUESTION_INTAKE_VERSION,
        "downhill_question_intake_status": OBJECTIVE_AGENT_DOWNHILL_QUESTION_INTAKE_STATUS_READY,
        "active_downhill_question_id": answer_context.question_id,
        "active_downhill_question_source_node_id": answer_context.source_node_id,
        "active_downhill_question_source_node_label": answer_context.source_node_label,
        "active_downhill_question_text": answer_context.question_text,
        "downhill_answer_context_kind": answer_context.context_kind,
        "downhill_answer_context_ready": True,
        "downhill_answer_context_payload": answer_context.to_dict(),
        "needs_downhill_answer_cycle": True,
        "expected_answer_direction": "uphill",
        "does_not_generate_answer_yet": True,
        "does_not_create_runtime_task": True,
        "does_not_mutate_runtime_topology": True,
        "updated_at": actual_applied_at,
    }

    return replace(
        state,
        status=OBJECTIVE_AGENT_STATUS_READY,
        readiness="ready",
        warning_flags=list(state.warning_flags),
        blocking_flags=[],
        metadata=metadata,
    )


def prepare_downhill_question_answer_context_for_target_agent(
    *,
    tree: Any,
    registry: Optional[ObjectiveAgentRegistry],
    target_node_id: str,
    selected_question_id: Optional[str] = None,
    built_at: Optional[str] = None,
    applied_at: Optional[str] = None,
) -> tuple[ObjectiveAgentRegistry, ObjectiveAgentDownhillQuestionIntakeApplyResult]:
    """
    Build intake + answer context and save answer-readiness metadata on target state.
    """

    if registry is None:
        registry = make_objective_agent_registry()

    cleaned_target_id = _clean_text(target_node_id)
    actual_applied_at = _clean_text(applied_at) or _clean_text(built_at) or _utc_now_iso()

    answer_context = build_downhill_answer_cycle_context(
        tree=tree,
        registry=registry,
        target_node_id=cleaned_target_id,
        selected_question_id=selected_question_id,
        built_at=built_at,
    )

    intake_report = answer_context.intake_report

    if not answer_context.built:
        return registry, _blocked_apply_result(
            tree=tree,
            target_node_id=cleaned_target_id,
            target_node_label=answer_context.target_node_label,
            target_agent_id=answer_context.target_agent_id,
            selected_question_id=answer_context.question_id,
            intake_report=intake_report,
            answer_context=answer_context,
            applied_at=actual_applied_at,
            message="Cannot prepare downhill answer context: answer context was not built.",
            warning_flags=list(answer_context.warning_flags),
            blocking_flags=list(
                answer_context.blocking_flags
                or ["downhill_answer_context_not_built"]
            ),
        )

    state = get_objective_agent_state_for_node(
        registry,
        cleaned_target_id,
    )

    if state is None:
        return registry, _blocked_apply_result(
            tree=tree,
            target_node_id=cleaned_target_id,
            target_node_label=answer_context.target_node_label,
            target_agent_id=answer_context.target_agent_id,
            selected_question_id=answer_context.question_id,
            intake_report=intake_report,
            answer_context=answer_context,
            applied_at=actual_applied_at,
            message="Cannot prepare downhill answer context: target state missing.",
            blocking_flags=["missing_target_agent_state"],
        )

    updated_state = apply_downhill_question_intake_to_target_state(
        state=state,
        answer_context=answer_context,
        applied_at=actual_applied_at,
    )

    registry = update_objective_agent_state_in_registry(
        registry=registry,
        state=updated_state,
    )

    refresh_result = refresh_objective_agent_node_metadata_from_registry(
        tree=tree,
        registry=registry,
        objective_node_id=cleaned_target_id,
        bound_at=actual_applied_at,
    )

    target_node = tree.get_node(cleaned_target_id)
    metadata = getattr(target_node, "metadata", {}) or {}
    agent_metadata = metadata.get(OBJECTIVE_AGENT_METADATA_KEY, {})

    if isinstance(agent_metadata, dict):
        agent_metadata["downhill_question_intake_version"] = (
            OBJECTIVE_AGENT_DOWNHILL_QUESTION_INTAKE_VERSION
        )
        agent_metadata["downhill_question_intake_status"] = (
            OBJECTIVE_AGENT_DOWNHILL_QUESTION_INTAKE_STATUS_READY
        )
        agent_metadata["active_downhill_question_id"] = answer_context.question_id
        agent_metadata["downhill_answer_context_ready"] = True
        agent_metadata["needs_downhill_answer_cycle"] = True
        metadata[OBJECTIVE_AGENT_METADATA_KEY] = agent_metadata
        target_node.metadata = metadata

    registry_validation = validate_objective_agent_registry(registry)

    applied = bool(
        answer_context.built
        and refresh_result.bound
        and registry_validation.is_valid
        and updated_state.metadata.get("downhill_answer_context_ready") is True
    )

    return registry, ObjectiveAgentDownhillQuestionIntakeApplyResult(
        version=OBJECTIVE_AGENT_DOWNHILL_QUESTION_INTAKE_VERSION,
        applied=applied,
        tree_id=_tree_id(tree),
        target_node_id=cleaned_target_id,
        target_node_label=answer_context.target_node_label,
        target_agent_id=updated_state.agent_id,
        selected_question_id=answer_context.question_id,
        answer_context_ready=answer_context.built,
        target_state_updated=True,
        node_metadata_refreshed=refresh_result.bound,
        intake_report=intake_report,
        answer_context=answer_context,
        updated_state=updated_state,
        registry_valid=registry_validation.is_valid,
        registry_state_count=len(registry.states_by_node_id),
        applied_at=actual_applied_at,
        message=(
            f"{answer_context.target_node_label} is ready for a downhill answer cycle."
            if applied
            else f"{answer_context.target_node_label} downhill question intake did not complete."
        ),
        warning_flags=[
            *list(answer_context.warning_flags),
            *registry_validation.warning_flags,
        ],
        blocking_flags=list(registry_validation.blocking_flags),
    )


def format_downhill_question_intake_report(
    report: ObjectiveAgentDownhillQuestionIntakeReport,
) -> str:
    lines = [
        "DOWNHILL QUESTION INTAKE REPORT",
        "================================",
        f"Version: {report.version}",
        f"Built: {report.built}",
        f"Target: {report.target_node_label} [{report.target_node_id}]",
        f"Target agent: {report.target_agent_id}",
        f"Target status: {report.target_status}",
        f"Pending questions: {report.pending_question_count}",
        f"Answer-pending questions: {report.answer_pending_count}",
        f"Routable questions: {report.routable_question_count}",
        f"Selected question id: {report.selected_question_id}",
        f"Selected source: {report.selected_source_node_label} [{report.selected_source_node_id}]",
        f"Needs answer cycle: {report.needs_downhill_answer_cycle}",
        f"Answer context ready: {report.answer_context_ready}",
        f"Registry valid: {report.registry_valid}",
        f"Registry state count: {report.registry_state_count}",
    ]

    if report.message:
        lines.extend(["", "Message:", report.message])

    if report.selected_question_text:
        lines.extend(["", "Selected question:", report.selected_question_text])

    if report.pending_question_records:
        lines.extend(["", "Pending question records:"])
        for record in report.pending_question_records:
            lines.append(
                f"- {record.question_id}: source={record.source_node_label}, "
                f"kind={record.question_kind}, answer_status={record.answer_status}, "
                f"routable={record.is_routable_question}"
            )

    if report.warning_flags:
        lines.extend(["", "Warnings:"])
        lines.extend(f"- {flag}" for flag in report.warning_flags)

    if report.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in report.blocking_flags)

    return "\n".join(lines).strip()


def format_downhill_answer_cycle_context(
    context: ObjectiveAgentDownhillAnswerCycleContext,
) -> str:
    lines = [
        "DOWNHILL ANSWER CYCLE CONTEXT",
        "=============================",
        f"Version: {context.version}",
        f"Built: {context.built}",
        f"Context kind: {context.context_kind}",
        f"Target: {context.target_node_label} [{context.target_node_id}]",
        f"Target agent: {context.target_agent_id}",
        f"Question id: {context.question_id}",
        f"Source: {context.source_node_label} [{context.source_node_id}]",
        f"Question kind: {context.question_kind}",
        f"Expected answer direction: {context.expected_answer_direction}",
        f"Answer required: {context.answer_required}",
        f"Built at: {context.built_at}",
    ]

    if context.message:
        lines.extend(["", "Message:", context.message])

    if context.question_text:
        lines.extend(["", "Question:", context.question_text])

    if context.requested_output:
        lines.extend(["", "Requested output:", context.requested_output])

    if context.context_summary:
        lines.extend(["", "Context summary:", context.context_summary])

    if context.child_local_state_summary:
        lines.extend(["", "Child local state summary:", context.child_local_state_summary])

    if context.child_latest_artifact_ref:
        lines.extend(["", "Child latest artifact ref:", context.child_latest_artifact_ref])

    if context.warning_flags:
        lines.extend(["", "Warnings:"])
        lines.extend(f"- {flag}" for flag in context.warning_flags)

    if context.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in context.blocking_flags)

    return "\n".join(lines).strip()


def format_downhill_question_intake_apply_result(
    result: ObjectiveAgentDownhillQuestionIntakeApplyResult,
) -> str:
    lines = [
        "DOWNHILL QUESTION INTAKE APPLY RESULT",
        "=====================================",
        f"Version: {result.version}",
        f"Applied: {result.applied}",
        f"Target: {result.target_node_label} [{result.target_node_id}]",
        f"Target agent: {result.target_agent_id}",
        f"Selected question id: {result.selected_question_id}",
        f"Answer context ready: {result.answer_context_ready}",
        f"Target state updated: {result.target_state_updated}",
        f"Node metadata refreshed: {result.node_metadata_refreshed}",
        f"Registry valid: {result.registry_valid}",
        f"Registry state count: {result.registry_state_count}",
        f"Applied at: {result.applied_at}",
    ]

    if result.message:
        lines.extend(["", "Message:", result.message])

    if result.warning_flags:
        lines.extend(["", "Warnings:"])
        lines.extend(f"- {flag}" for flag in result.warning_flags)

    if result.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in result.blocking_flags)

    return "\n".join(lines).strip()