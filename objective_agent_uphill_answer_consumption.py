from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from objective_agent_runtime_executor import (
    ObjectiveAgentRuntimeStepHandler,
    make_runtime_step_handler_result,
)
from objective_agent_uphill_answer_consumption_contract import (
    OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_CONTRACT_STATUS_READY,
    OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_CONTRACT_VERSION,
    OBJECTIVE_AGENT_UPHILL_ANSWER_PARENT_CONSUMPTION_RECORD_KIND,
    ObjectiveAgentUphillAnswerConsumptionContract,
    validate_uphill_answer_consumption_contract,
)


# ============================================================
# PROJECT CRANKSHAFT V5.38.3
# IMMEDIATE PARENT UPHILL ANSWER CONSUMPTION HANDLER
# ============================================================
#
# What this module does:
# - Consumes an already-built V5.37 uphill answer packet at the immediate
#   parent/root boundary by creating a parent-consumption record.
# - Produces an executor-compatible handler result.
# - Stores the consumption result in a holder when used as a runtime handler.
#
# Boundary:
# - Immediate parent/root uphill answer consumption only.
# - Consumes uphill answer at parent: YES.
# - Does not mark parent/root complete.
# - Does not mark workflow ready by shortcut.
# - Does not build a new uphill answer.
# - Does not create a new uphill answer packet.
# - Does not consume child answers.
# - Does not complete child-question prerequisites.
# - Does not roll prerequisite readiness.
# - Does not mutate ObjectiveAgent registry/state yet.
# - Does not mutate workflow.
# - Does not mutate node metadata.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not mutate ObjectiveTree structure.
# - Does not run a runtime loop.
# - Does not recursively execute.
# - Does not call live Ollama/provider.
# - Does not route or control Artificial Judgment.
# - Does not enable organic growth.


OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_HANDLER_VERSION = (
    "v5_38_3_uphill_answer_consumption_handler"
)

OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_HANDLER_ID = (
    "v5_38_3_uphill_answer_consumption_handler"
)

OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_RESULT_KIND = (
    "objective_agent_uphill_answer_consumption_result"
)

OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_STATUS_CONSUMED = (
    "uphill_answer_consumed_at_immediate_parent"
)
OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_STATUS_BLOCKED = (
    "uphill_answer_consumption_blocked"
)

DEFAULT_UPHILL_ANSWER_CONSUMPTION_CONTRACT_HOLDER_KEY = (
    "uphill_answer_consumption_contract"
)
DEFAULT_UPHILL_ANSWER_CONSUMPTION_RESULT_HOLDER_KEY = (
    "uphill_answer_consumption_result"
)
DEFAULT_UPHILL_ANSWER_PARENT_CONSUMPTION_RECORD_HOLDER_KEY = (
    "uphill_answer_parent_consumption_record"
)


@dataclass(frozen=True)
class ObjectiveAgentUphillAnswerParentConsumptionRecord:
    version: str
    record_id: str
    record_kind: str
    status: str

    source_contract_id: str
    source_readiness_contract_id: str

    source_packet_id: str
    source_packet_kind: str
    source_packet_build_status: str

    workflow_id: str
    tree_id: str

    child_source_node_id: str
    child_source_node_label: str
    child_source_agent_id: str

    immediate_parent_node_id: str
    immediate_parent_node_label: str
    parent_question_id: str

    answer_direction: str = "uphill"
    answer_summary: str = ""

    consumed_at_parent: bool = True
    parent_or_root_completed: bool = False
    workflow_ready_shortcut_used: bool = False

    provenance: dict[str, Any] = field(default_factory=dict)
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentUphillAnswerConsumptionResult:
    version: str
    consumed: bool

    result_id: str
    result_kind: str
    status: str

    handler_id: str = OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_HANDLER_ID

    source_contract_id: str = ""
    source_contract_status: str = ""

    source_packet_id: str = ""
    source_packet_kind: str = ""
    source_packet_build_status: str = ""

    workflow_id: str = ""
    tree_id: str = ""

    child_source_node_id: str = ""
    child_source_node_label: str = ""
    child_source_agent_id: str = ""

    immediate_parent_node_id: str = ""
    immediate_parent_node_label: str = ""
    parent_question_id: str = ""

    answer_direction: str = "uphill"
    answer_summary: str = ""

    parent_consumption_record_id: str = ""
    parent_consumption_record_kind: str = (
        OBJECTIVE_AGENT_UPHILL_ANSWER_PARENT_CONSUMPTION_RECORD_KIND
    )
    parent_consumption_record: Optional[
        ObjectiveAgentUphillAnswerParentConsumptionRecord
    ] = None

    # V5.38.3 intended behavior.
    uses_v5_38_2_consumption_contract: bool = True
    consumes_uphill_answer_at_parent: bool = True
    creates_parent_consumption_record: bool = True
    immediate_parent_consumption_boundary: bool = True
    parent_root_completion_requires_later_boundary: bool = True

    # Explicit non-actions.
    marks_parent_or_root_complete: bool = False
    marks_workflow_ready: bool = False
    builds_uphill_answer: bool = False
    creates_uphill_answer_packet: bool = False
    consumes_child_answers: bool = False
    completes_child_question_prerequisites: bool = False
    rolls_prerequisite_readiness: bool = False

    # Protected boundaries.
    mutates_agent_registry: bool = False
    mutates_workflow: bool = False
    mutates_node_metadata: bool = False
    creates_runtime_tasks: bool = False
    mutates_runtime_topology: bool = False
    mutates_objective_tree_structure: bool = False
    runs_runtime_loop: bool = False
    recursive_execution_started: bool = False
    calls_live_provider: bool = False
    routes_or_controls_judgment: bool = False
    organic_growth_enabled: bool = False

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)

        if self.parent_consumption_record is not None:
            payload["parent_consumption_record"] = (
                self.parent_consumption_record.to_dict()
            )

        return payload


@dataclass(frozen=True)
class ObjectiveAgentUphillAnswerConsumptionValidation:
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
    contract: Optional[ObjectiveAgentUphillAnswerConsumptionContract],
    message: str,
    warning_flags: Optional[list[str]] = None,
    blocking_flags: Optional[list[str]] = None,
) -> ObjectiveAgentUphillAnswerConsumptionResult:
    return ObjectiveAgentUphillAnswerConsumptionResult(
        version=OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_HANDLER_VERSION,
        consumed=False,
        result_id=_clean_text(result_id) or "uphill_answer_consumption_result",
        result_kind=OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_RESULT_KIND,
        status=OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_STATUS_BLOCKED,
        source_contract_id=_clean_text(getattr(contract, "contract_id", "")),
        source_contract_status=_clean_text(getattr(contract, "status", "")),
        source_packet_id=_clean_text(getattr(contract, "source_packet_id", "")),
        source_packet_kind=_clean_text(getattr(contract, "source_packet_kind", "")),
        source_packet_build_status=_clean_text(
            getattr(contract, "source_packet_build_status", "")
        ),
        workflow_id=_clean_text(getattr(contract, "workflow_id", "")),
        tree_id=_clean_text(getattr(contract, "tree_id", "")),
        child_source_node_id=_clean_text(
            getattr(contract, "child_source_node_id", "")
        ),
        child_source_node_label=_clean_text(
            getattr(contract, "child_source_node_label", "")
        ),
        child_source_agent_id=_clean_text(
            getattr(contract, "child_source_agent_id", "")
        ),
        immediate_parent_node_id=_clean_text(
            getattr(contract, "immediate_parent_node_id", "")
        ),
        immediate_parent_node_label=_clean_text(
            getattr(contract, "immediate_parent_node_label", "")
        ),
        parent_question_id=_clean_text(getattr(contract, "parent_question_id", "")),
        answer_direction=_clean_text(getattr(contract, "answer_direction", "uphill")),
        answer_summary=_clean_text(getattr(contract, "answer_summary", "")),
        uses_v5_38_2_consumption_contract=False,
        consumes_uphill_answer_at_parent=False,
        creates_parent_consumption_record=False,
        immediate_parent_consumption_boundary=False,
        message=message,
        warning_flags=list(warning_flags or []),
        blocking_flags=list(blocking_flags or []),
    )


def consume_uphill_answer_at_immediate_parent(
    *,
    contract: Optional[ObjectiveAgentUphillAnswerConsumptionContract],
    result_id: str = "v5_38_3_uphill_answer_consumption_result",
    record_id: str = "",
) -> ObjectiveAgentUphillAnswerConsumptionResult:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    contract_validation = validate_uphill_answer_consumption_contract(contract)

    warning_flags.extend(
        f"uphill_answer_consumption_contract:{flag}"
        for flag in contract_validation.warning_flags
    )
    blocking_flags.extend(
        f"uphill_answer_consumption_contract:{flag}"
        for flag in contract_validation.blocking_flags
    )

    if contract is None:
        blocking_flags.append("missing_uphill_answer_consumption_contract")
        return _blocked_result(
            result_id=result_id,
            contract=contract,
            message="Uphill answer consumption was blocked before parent record creation.",
            warning_flags=warning_flags,
            blocking_flags=blocking_flags,
        )

    if contract.version != OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_CONTRACT_VERSION:
        blocking_flags.append(
            "uphill_answer_consumption_handler_requires_v5_38_2_contract"
        )

    if not contract.ready:
        blocking_flags.append(
            "uphill_answer_consumption_handler_requires_ready_contract"
        )

    if contract.status != OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_CONTRACT_STATUS_READY:
        blocking_flags.append(
            "uphill_answer_consumption_handler_requires_ready_status"
        )

    if contract.consumes_uphill_answer_at_parent:
        blocking_flags.append(
            "source_contract_may_not_already_consume_uphill_answer"
        )

    if contract.marks_parent_or_root_complete:
        blocking_flags.append(
            "source_contract_may_not_already_complete_parent_or_root"
        )

    if contract.marks_workflow_ready:
        blocking_flags.append("source_contract_may_not_mark_workflow_ready")

    if contract.builds_uphill_answer:
        blocking_flags.append("source_contract_may_not_build_uphill_answer")

    if contract.creates_uphill_answer_packet:
        blocking_flags.append("source_contract_may_not_create_uphill_packet")

    if contract.mutates_workflow:
        blocking_flags.append("source_contract_may_not_mutate_workflow")

    if contract.executes_runtime_step:
        blocking_flags.append("source_contract_may_not_execute_runtime_step")

    required_refs = {
        "source_packet_id": contract.source_packet_id,
        "workflow_id": contract.workflow_id,
        "child_source_node_id": contract.child_source_node_id,
        "immediate_parent_node_id": contract.immediate_parent_node_id,
        "parent_question_id": contract.parent_question_id,
    }

    for field_name, field_value in required_refs.items():
        if not _clean_text(field_value):
            blocking_flags.append(
                f"uphill_answer_consumption_missing_{field_name}"
            )

    if blocking_flags:
        return _blocked_result(
            result_id=result_id,
            contract=contract,
            message="Uphill answer consumption was blocked before parent record creation.",
            warning_flags=warning_flags,
            blocking_flags=blocking_flags,
        )

    actual_record_id = (
        _clean_text(record_id)
        or f"v5_38_3_parent_consumption_record_{contract.source_packet_id}"
    )

    record = ObjectiveAgentUphillAnswerParentConsumptionRecord(
        version=OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_HANDLER_VERSION,
        record_id=actual_record_id,
        record_kind=OBJECTIVE_AGENT_UPHILL_ANSWER_PARENT_CONSUMPTION_RECORD_KIND,
        status=OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_STATUS_CONSUMED,
        source_contract_id=contract.contract_id,
        source_readiness_contract_id=contract.source_readiness_contract_id,
        source_packet_id=contract.source_packet_id,
        source_packet_kind=contract.source_packet_kind,
        source_packet_build_status=contract.source_packet_build_status,
        workflow_id=contract.workflow_id,
        tree_id=contract.tree_id,
        child_source_node_id=contract.child_source_node_id,
        child_source_node_label=contract.child_source_node_label,
        child_source_agent_id=contract.child_source_agent_id,
        immediate_parent_node_id=contract.immediate_parent_node_id,
        immediate_parent_node_label=contract.immediate_parent_node_label,
        parent_question_id=contract.parent_question_id,
        answer_direction=contract.answer_direction,
        answer_summary=contract.answer_summary,
        consumed_at_parent=True,
        parent_or_root_completed=False,
        workflow_ready_shortcut_used=False,
        provenance={
            "consumption_contract_version": contract.version,
            "consumption_contract_id": contract.contract_id,
            "source_readiness_contract_id": contract.source_readiness_contract_id,
            "source_packet_id": contract.source_packet_id,
            "immediate_parent_consumption_boundary": True,
            "parent_root_completion_deferred": True,
        },
    )

    return ObjectiveAgentUphillAnswerConsumptionResult(
        version=OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_HANDLER_VERSION,
        consumed=True,
        result_id=_clean_text(result_id) or "uphill_answer_consumption_result",
        result_kind=OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_RESULT_KIND,
        status=OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_STATUS_CONSUMED,
        source_contract_id=contract.contract_id,
        source_contract_status=contract.status,
        source_packet_id=contract.source_packet_id,
        source_packet_kind=contract.source_packet_kind,
        source_packet_build_status=contract.source_packet_build_status,
        workflow_id=contract.workflow_id,
        tree_id=contract.tree_id,
        child_source_node_id=contract.child_source_node_id,
        child_source_node_label=contract.child_source_node_label,
        child_source_agent_id=contract.child_source_agent_id,
        immediate_parent_node_id=contract.immediate_parent_node_id,
        immediate_parent_node_label=contract.immediate_parent_node_label,
        parent_question_id=contract.parent_question_id,
        answer_direction=contract.answer_direction,
        answer_summary=contract.answer_summary,
        parent_consumption_record_id=record.record_id,
        parent_consumption_record_kind=record.record_kind,
        parent_consumption_record=record,
        uses_v5_38_2_consumption_contract=True,
        consumes_uphill_answer_at_parent=True,
        creates_parent_consumption_record=True,
        immediate_parent_consumption_boundary=True,
        parent_root_completion_requires_later_boundary=True,
        marks_parent_or_root_complete=False,
        marks_workflow_ready=False,
        builds_uphill_answer=False,
        creates_uphill_answer_packet=False,
        consumes_child_answers=False,
        completes_child_question_prerequisites=False,
        rolls_prerequisite_readiness=False,
        mutates_agent_registry=False,
        mutates_workflow=False,
        mutates_node_metadata=False,
        creates_runtime_tasks=False,
        mutates_runtime_topology=False,
        mutates_objective_tree_structure=False,
        runs_runtime_loop=False,
        recursive_execution_started=False,
        calls_live_provider=False,
        routes_or_controls_judgment=False,
        organic_growth_enabled=False,
        message=(
            "Uphill answer packet was consumed at the immediate parent boundary "
            "without parent/root completion."
        ),
        warning_flags=warning_flags,
        blocking_flags=[],
        metadata={
            "next_milestone": "V5.38.4 uphill answer consumption registry adapter",
            "consumption_status": OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_STATUS_CONSUMED,
            "immediate_parent_consumption_boundary": True,
            "parent_root_completion_deferred": True,
        },
    )


def validate_uphill_answer_consumption_result(
    result: Optional[ObjectiveAgentUphillAnswerConsumptionResult],
) -> ObjectiveAgentUphillAnswerConsumptionValidation:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    if result is None:
        return ObjectiveAgentUphillAnswerConsumptionValidation(
            version=OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_HANDLER_VERSION,
            is_valid=False,
            blocking_flags=["missing_uphill_answer_consumption_result"],
        )

    if result.version != OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_HANDLER_VERSION:
        blocking_flags.append("invalid_uphill_answer_consumption_result_version")

    if not _clean_text(result.result_id):
        blocking_flags.append("missing_uphill_answer_consumption_result_id")

    if result.result_kind != OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_RESULT_KIND:
        blocking_flags.append("invalid_uphill_answer_consumption_result_kind")

    if result.consumed:
        if result.status != OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_STATUS_CONSUMED:
            blocking_flags.append(
                "consumed_uphill_answer_result_must_have_consumed_status"
            )

        if result.parent_consumption_record is None:
            blocking_flags.append(
                "consumed_uphill_answer_result_requires_parent_consumption_record"
            )

        if not _clean_text(result.parent_consumption_record_id):
            blocking_flags.append(
                "consumed_uphill_answer_result_requires_consumption_record_id"
            )

        if not result.consumes_uphill_answer_at_parent:
            blocking_flags.append(
                "consumed_uphill_answer_result_must_consume_at_parent"
            )

        if not result.creates_parent_consumption_record:
            blocking_flags.append(
                "consumed_uphill_answer_result_must_create_parent_record"
            )

        if not result.immediate_parent_consumption_boundary:
            blocking_flags.append(
                "consumed_uphill_answer_result_must_be_immediate_parent_boundary"
            )

    if not result.consumed:
        if result.status != OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_STATUS_BLOCKED:
            blocking_flags.append(
                "blocked_uphill_answer_result_must_have_blocked_status"
            )

    required_true_flags = {
        "parent_root_completion_requires_later_boundary": (
            result.parent_root_completion_requires_later_boundary
        ),
    }

    if result.consumed:
        required_true_flags["uses_v5_38_2_consumption_contract"] = (
            result.uses_v5_38_2_consumption_contract
        )
        required_true_flags["consumes_uphill_answer_at_parent"] = (
            result.consumes_uphill_answer_at_parent
        )
        required_true_flags["creates_parent_consumption_record"] = (
            result.creates_parent_consumption_record
        )
        required_true_flags["immediate_parent_consumption_boundary"] = (
            result.immediate_parent_consumption_boundary
        )

    for flag_name, flag_value in required_true_flags.items():
        if flag_value is not True:
            blocking_flags.append(f"uphill_answer_consumption_requires_{flag_name}")

    forbidden_true_flags = {
        "marks_parent_or_root_complete": result.marks_parent_or_root_complete,
        "marks_workflow_ready": result.marks_workflow_ready,
        "builds_uphill_answer": result.builds_uphill_answer,
        "creates_uphill_answer_packet": result.creates_uphill_answer_packet,
        "consumes_child_answers": result.consumes_child_answers,
        "completes_child_question_prerequisites": (
            result.completes_child_question_prerequisites
        ),
        "rolls_prerequisite_readiness": result.rolls_prerequisite_readiness,
        "mutates_agent_registry": result.mutates_agent_registry,
        "mutates_workflow": result.mutates_workflow,
        "mutates_node_metadata": result.mutates_node_metadata,
        "creates_runtime_tasks": result.creates_runtime_tasks,
        "mutates_runtime_topology": result.mutates_runtime_topology,
        "mutates_objective_tree_structure": result.mutates_objective_tree_structure,
        "runs_runtime_loop": result.runs_runtime_loop,
        "recursive_execution_started": result.recursive_execution_started,
        "calls_live_provider": result.calls_live_provider,
        "routes_or_controls_judgment": result.routes_or_controls_judgment,
        "organic_growth_enabled": result.organic_growth_enabled,
    }

    for flag_name, flag_value in forbidden_true_flags.items():
        if flag_value is True:
            blocking_flags.append(f"uphill_answer_consumption_may_not_{flag_name}")

    blocking_flags.extend(result.blocking_flags)
    warning_flags.extend(result.warning_flags)

    return ObjectiveAgentUphillAnswerConsumptionValidation(
        version=OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_HANDLER_VERSION,
        is_valid=not blocking_flags,
        result_id=result.result_id,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )


def make_uphill_answer_consumption_handler(
    *,
    holder: dict[str, Any],
    handler_id: str = OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_HANDLER_ID,
    contract_holder_key: str = DEFAULT_UPHILL_ANSWER_CONSUMPTION_CONTRACT_HOLDER_KEY,
    result_holder_key: str = DEFAULT_UPHILL_ANSWER_CONSUMPTION_RESULT_HOLDER_KEY,
    record_holder_key: str = DEFAULT_UPHILL_ANSWER_PARENT_CONSUMPTION_RECORD_HOLDER_KEY,
) -> ObjectiveAgentRuntimeStepHandler:
    def _handler(step):
        contract = holder.get(contract_holder_key)

        result = consume_uphill_answer_at_immediate_parent(
            contract=contract,
            result_id=f"uphill_answer_consumption_{getattr(step, 'step_id', '')}",
        )

        holder[result_holder_key] = result

        if result.parent_consumption_record is not None:
            holder[record_holder_key] = result.parent_consumption_record

        validation = validate_uphill_answer_consumption_result(result)

        return make_runtime_step_handler_result(
            handler_id=handler_id,
            succeeded=validation.is_valid,
            result_ref=result.result_id,
            result_summary=result.message,
            mutated_agent_registry=False,
            mutated_workflow=False,
            mutated_node_metadata=False,
            created_runtime_tasks=False,
            mutated_runtime_topology=False,
            mutated_objective_tree_structure=False,
            started_recursive_execution=False,
            called_live_provider=False,
            routed_or_controlled_judgment=False,
            warning_flags=validation.warning_flags,
            blocking_flags=validation.blocking_flags,
            metadata={
                "handler_version": OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_HANDLER_VERSION,
                "consumes_uphill_answer_at_parent": (
                    result.consumes_uphill_answer_at_parent
                ),
                "creates_parent_consumption_record": (
                    result.creates_parent_consumption_record
                ),
                "immediate_parent_consumption_boundary": (
                    result.immediate_parent_consumption_boundary
                ),
                "marks_parent_or_root_complete": (
                    result.marks_parent_or_root_complete
                ),
                "marks_workflow_ready": result.marks_workflow_ready,
                "mutates_workflow": result.mutates_workflow,
            },
        )

    return _handler