from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from objective_agent_runtime_step import (
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_UPHILL_ANSWER,
)
from objective_agent_uphill_answer_build_contract import (
    OBJECTIVE_AGENT_UPHILL_ANSWER_PACKET_KIND,
)
from objective_agent_uphill_answer_consumption_readiness import (
    OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_READINESS_STATUS_READY,
    OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_READINESS_VERSION,
    ObjectiveAgentUphillAnswerConsumptionReadinessContract,
    validate_uphill_answer_consumption_readiness_contract,
)


# ============================================================
# PROJECT CRANKSHAFT V5.38.2
# IMMEDIATE PARENT UPHILL ANSWER CONSUMPTION CONTRACT
# ============================================================
#
# What this module does:
# - Defines the explicit contract a later immediate-parent uphill answer
#   consumption handler must use.
# - Requires a V5.38.1 consumption-readiness contract in ready state.
# - Carries the built uphill packet refs, child source refs, immediate parent
#   refs, and parent question ref forward for later consumption.
#
# Boundary:
# - Consumption contract only.
# - Does not consume the uphill answer at the parent/root.
# - Does not mark parent/root complete.
# - Does not mark workflow ready by shortcut.
# - Does not build a new uphill answer.
# - Does not create a new uphill answer packet.
# - Does not consume child answers.
# - Does not complete child-question prerequisites.
# - Does not roll prerequisite readiness.
# - Does not mutate ObjectiveAgent registry/state.
# - Does not mutate workflow.
# - Does not mutate node metadata.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not mutate ObjectiveTree structure.
# - Does not execute a runtime step.
# - Does not run a runtime loop.
# - Does not recursively execute.
# - Does not call live Ollama/provider.
# - Does not route or control Artificial Judgment.
# - Does not enable organic growth.


OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_CONTRACT_VERSION = (
    "v5_38_2_uphill_answer_consumption_contract"
)

OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_CONTRACT_KIND = (
    "objective_agent_uphill_answer_consumption_contract"
)

OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_CONTRACT_STATUS_READY = (
    "uphill_answer_consumption_contract_ready"
)
OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_CONTRACT_STATUS_BLOCKED = (
    "uphill_answer_consumption_contract_blocked"
)

OBJECTIVE_AGENT_UPHILL_ANSWER_PARENT_CONSUMPTION_RECORD_KIND = (
    "objective_agent_uphill_answer_parent_consumption_record"
)


@dataclass(frozen=True)
class ObjectiveAgentUphillAnswerConsumptionContract:
    version: str
    ready: bool

    contract_id: str
    contract_kind: str
    status: str

    source_readiness_contract_id: str = ""
    source_readiness_contract_version: str = ""
    source_readiness_status: str = ""

    source_packet_id: str = ""
    source_packet_version: str = ""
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

    answer_direction: str = ""
    answer_summary: str = ""
    answer_body_present: bool = False

    source_build_contract_id: str = ""
    source_build_status_record_id: str = ""

    next_runtime_step_type: str = OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_UPHILL_ANSWER
    expected_output_kind: str = OBJECTIVE_AGENT_UPHILL_ANSWER_PARENT_CONSUMPTION_RECORD_KIND
    expected_consumption_boundary: str = "immediate_parent_uphill_answer_consumption"

    # V5.38.2 intended behavior.
    defines_uphill_answer_consumption_contract: bool = True
    requires_v5_38_1_readiness_contract: bool = True
    requires_ready_consumption_readiness: bool = True
    requires_built_uphill_packet_ref: bool = True
    carries_child_source_ref: bool = True
    carries_immediate_parent_ref: bool = True
    carries_parent_question_ref: bool = True
    consumption_handler_required_next: bool = True
    parent_root_completion_requires_later_boundary: bool = True

    # Explicit non-actions.
    consumes_uphill_answer_at_parent: bool = False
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
    executes_runtime_step: bool = False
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
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentUphillAnswerConsumptionContractValidation:
    version: str
    is_valid: bool

    contract_id: str = ""

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def build_uphill_answer_consumption_contract(
    *,
    contract_id: str,
    readiness_contract: Optional[
        ObjectiveAgentUphillAnswerConsumptionReadinessContract
    ],
    metadata: Optional[dict[str, Any]] = None,
    warning_flags: Optional[list[str]] = None,
    blocking_flags: Optional[list[str]] = None,
) -> ObjectiveAgentUphillAnswerConsumptionContract:
    merged_warning_flags = list(warning_flags or [])
    merged_blocking_flags = list(blocking_flags or [])

    cleaned_contract_id = _clean_text(contract_id)

    if not cleaned_contract_id:
        merged_blocking_flags.append("missing_uphill_answer_consumption_contract_id")

    readiness_validation = validate_uphill_answer_consumption_readiness_contract(
        readiness_contract
    )

    merged_warning_flags.extend(
        f"uphill_answer_consumption_readiness:{flag}"
        for flag in readiness_validation.warning_flags
    )
    merged_blocking_flags.extend(
        f"uphill_answer_consumption_readiness:{flag}"
        for flag in readiness_validation.blocking_flags
    )

    if readiness_contract is None:
        merged_blocking_flags.append(
            "missing_uphill_answer_consumption_readiness_contract"
        )
    else:
        if (
            readiness_contract.version
            != OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_READINESS_VERSION
        ):
            merged_blocking_flags.append(
                "uphill_answer_consumption_contract_requires_v5_38_1_readiness"
            )

        if not readiness_contract.ready:
            merged_blocking_flags.append(
                "uphill_answer_consumption_contract_requires_ready_readiness"
            )

        if (
            readiness_contract.status
            != OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_READINESS_STATUS_READY
        ):
            merged_blocking_flags.append(
                "uphill_answer_consumption_contract_requires_ready_status"
            )

        if readiness_contract.source_packet_kind != OBJECTIVE_AGENT_UPHILL_ANSWER_PACKET_KIND:
            merged_blocking_flags.append(
                "uphill_answer_consumption_contract_requires_uphill_packet_kind"
            )

        if readiness_contract.answer_direction != "uphill":
            merged_blocking_flags.append(
                "uphill_answer_consumption_contract_requires_uphill_direction"
            )

        if readiness_contract.next_runtime_step_type != (
            OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_UPHILL_ANSWER
        ):
            merged_blocking_flags.append(
                "uphill_answer_consumption_contract_requires_consume_uphill_step"
            )

        required_refs = {
            "source_packet_id": readiness_contract.source_packet_id,
            "workflow_id": readiness_contract.workflow_id,
            "child_source_node_id": readiness_contract.child_source_node_id,
            "immediate_parent_node_id": readiness_contract.immediate_parent_node_id,
            "parent_question_id": readiness_contract.parent_question_id,
        }

        for field_name, field_value in required_refs.items():
            if not _clean_text(field_value):
                merged_blocking_flags.append(
                    f"missing_uphill_answer_consumption_contract_{field_name}"
                )

        if readiness_contract.consumes_uphill_answer_at_parent:
            merged_blocking_flags.append(
                "readiness_contract_may_not_already_consume_uphill_answer"
            )

        if readiness_contract.marks_parent_or_root_complete:
            merged_blocking_flags.append(
                "readiness_contract_may_not_already_complete_parent_or_root"
            )

        if readiness_contract.marks_workflow_ready:
            merged_blocking_flags.append(
                "readiness_contract_may_not_mark_workflow_ready"
            )

        if readiness_contract.builds_uphill_answer:
            merged_blocking_flags.append(
                "readiness_contract_may_not_build_uphill_answer"
            )

        if readiness_contract.creates_uphill_answer_packet:
            merged_blocking_flags.append(
                "readiness_contract_may_not_create_uphill_answer_packet"
            )

        if readiness_contract.mutates_workflow:
            merged_blocking_flags.append(
                "readiness_contract_may_not_mutate_workflow"
            )

        if readiness_contract.executes_runtime_step:
            merged_blocking_flags.append(
                "readiness_contract_may_not_execute_runtime_step"
            )

    ready = not merged_blocking_flags

    return ObjectiveAgentUphillAnswerConsumptionContract(
        version=OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_CONTRACT_VERSION,
        ready=ready,
        contract_id=cleaned_contract_id or "uphill_answer_consumption_contract",
        contract_kind=OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_CONTRACT_KIND,
        status=(
            OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_CONTRACT_STATUS_READY
            if ready
            else OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_CONTRACT_STATUS_BLOCKED
        ),
        source_readiness_contract_id=_clean_text(
            getattr(readiness_contract, "contract_id", "")
        ),
        source_readiness_contract_version=_clean_text(
            getattr(readiness_contract, "version", "")
        ),
        source_readiness_status=_clean_text(
            getattr(readiness_contract, "status", "")
        ),
        source_packet_id=_clean_text(
            getattr(readiness_contract, "source_packet_id", "")
        ),
        source_packet_version=_clean_text(
            getattr(readiness_contract, "source_packet_version", "")
        ),
        source_packet_kind=_clean_text(
            getattr(readiness_contract, "source_packet_kind", "")
        ),
        source_packet_build_status=_clean_text(
            getattr(readiness_contract, "source_packet_build_status", "")
        ),
        workflow_id=_clean_text(getattr(readiness_contract, "workflow_id", "")),
        tree_id=_clean_text(getattr(readiness_contract, "tree_id", "")),
        child_source_node_id=_clean_text(
            getattr(readiness_contract, "child_source_node_id", "")
        ),
        child_source_node_label=_clean_text(
            getattr(readiness_contract, "child_source_node_label", "")
        ),
        child_source_agent_id=_clean_text(
            getattr(readiness_contract, "child_source_agent_id", "")
        ),
        immediate_parent_node_id=_clean_text(
            getattr(readiness_contract, "immediate_parent_node_id", "")
        ),
        immediate_parent_node_label=_clean_text(
            getattr(readiness_contract, "immediate_parent_node_label", "")
        ),
        parent_question_id=_clean_text(
            getattr(readiness_contract, "parent_question_id", "")
        ),
        answer_direction=_clean_text(
            getattr(readiness_contract, "answer_direction", "")
        ),
        answer_summary=_clean_text(
            getattr(readiness_contract, "answer_summary", "")
        ),
        answer_body_present=bool(
            getattr(readiness_contract, "answer_body_present", False)
        ),
        source_build_contract_id=_clean_text(
            getattr(readiness_contract, "source_contract_id", "")
        ),
        source_build_status_record_id=_clean_text(
            getattr(readiness_contract, "source_build_status_record_id", "")
        ),
        next_runtime_step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_UPHILL_ANSWER,
        expected_output_kind=OBJECTIVE_AGENT_UPHILL_ANSWER_PARENT_CONSUMPTION_RECORD_KIND,
        expected_consumption_boundary="immediate_parent_uphill_answer_consumption",
        defines_uphill_answer_consumption_contract=True,
        requires_v5_38_1_readiness_contract=True,
        requires_ready_consumption_readiness=True,
        requires_built_uphill_packet_ref=True,
        carries_child_source_ref=True,
        carries_immediate_parent_ref=True,
        carries_parent_question_ref=True,
        consumption_handler_required_next=True,
        parent_root_completion_requires_later_boundary=True,
        consumes_uphill_answer_at_parent=False,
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
        executes_runtime_step=False,
        runs_runtime_loop=False,
        recursive_execution_started=False,
        calls_live_provider=False,
        routes_or_controls_judgment=False,
        organic_growth_enabled=False,
        message=(
            "Uphill answer consumption contract is ready for a later parent consumption handler."
            if ready
            else "Uphill answer consumption contract is blocked before parent consumption."
        ),
        warning_flags=merged_warning_flags,
        blocking_flags=merged_blocking_flags,
        metadata={
            **dict(metadata or {}),
            "source_boundary": "V5.38.1 uphill answer consumption readiness",
            "next_milestone": "V5.38.3 immediate parent uphill answer consumption handler",
        },
    )


def validate_uphill_answer_consumption_contract(
    contract: Optional[ObjectiveAgentUphillAnswerConsumptionContract],
) -> ObjectiveAgentUphillAnswerConsumptionContractValidation:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    if contract is None:
        return ObjectiveAgentUphillAnswerConsumptionContractValidation(
            version=OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_CONTRACT_VERSION,
            is_valid=False,
            blocking_flags=["missing_uphill_answer_consumption_contract"],
        )

    if contract.version != OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_CONTRACT_VERSION:
        blocking_flags.append("invalid_uphill_answer_consumption_contract_version")

    if not _clean_text(contract.contract_id):
        blocking_flags.append("missing_uphill_answer_consumption_contract_id")

    if contract.contract_kind != OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_CONTRACT_KIND:
        blocking_flags.append("invalid_uphill_answer_consumption_contract_kind")

    if contract.ready:
        if contract.status != OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_CONTRACT_STATUS_READY:
            blocking_flags.append(
                "ready_uphill_answer_consumption_contract_must_have_ready_status"
            )

        required_fields = {
            "source_readiness_contract_id": contract.source_readiness_contract_id,
            "source_packet_id": contract.source_packet_id,
            "workflow_id": contract.workflow_id,
            "child_source_node_id": contract.child_source_node_id,
            "immediate_parent_node_id": contract.immediate_parent_node_id,
            "parent_question_id": contract.parent_question_id,
        }

        for field_name, field_value in required_fields.items():
            if not _clean_text(field_value):
                blocking_flags.append(
                    f"ready_uphill_answer_consumption_contract_missing_{field_name}"
                )

        if contract.source_packet_kind != OBJECTIVE_AGENT_UPHILL_ANSWER_PACKET_KIND:
            blocking_flags.append(
                "ready_uphill_answer_consumption_contract_requires_packet_kind"
            )

        if contract.answer_direction != "uphill":
            blocking_flags.append(
                "ready_uphill_answer_consumption_contract_requires_uphill_direction"
            )

        if contract.next_runtime_step_type != (
            OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_UPHILL_ANSWER
        ):
            blocking_flags.append(
                "ready_uphill_answer_consumption_contract_requires_consume_uphill_step"
            )

        if contract.expected_output_kind != (
            OBJECTIVE_AGENT_UPHILL_ANSWER_PARENT_CONSUMPTION_RECORD_KIND
        ):
            blocking_flags.append(
                "ready_uphill_answer_consumption_contract_requires_consumption_record_output"
            )

    if not contract.ready:
        if contract.status != OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_CONTRACT_STATUS_BLOCKED:
            blocking_flags.append(
                "blocked_uphill_answer_consumption_contract_must_have_blocked_status"
            )

    required_true_flags = {
        "defines_uphill_answer_consumption_contract": (
            contract.defines_uphill_answer_consumption_contract
        ),
        "requires_v5_38_1_readiness_contract": (
            contract.requires_v5_38_1_readiness_contract
        ),
        "requires_ready_consumption_readiness": (
            contract.requires_ready_consumption_readiness
        ),
        "requires_built_uphill_packet_ref": contract.requires_built_uphill_packet_ref,
        "carries_child_source_ref": contract.carries_child_source_ref,
        "carries_immediate_parent_ref": contract.carries_immediate_parent_ref,
        "carries_parent_question_ref": contract.carries_parent_question_ref,
        "consumption_handler_required_next": contract.consumption_handler_required_next,
        "parent_root_completion_requires_later_boundary": (
            contract.parent_root_completion_requires_later_boundary
        ),
    }

    for flag_name, flag_value in required_true_flags.items():
        if flag_value is not True:
            blocking_flags.append(
                f"uphill_answer_consumption_contract_requires_{flag_name}"
            )

    forbidden_true_flags = {
        "consumes_uphill_answer_at_parent": contract.consumes_uphill_answer_at_parent,
        "marks_parent_or_root_complete": contract.marks_parent_or_root_complete,
        "marks_workflow_ready": contract.marks_workflow_ready,
        "builds_uphill_answer": contract.builds_uphill_answer,
        "creates_uphill_answer_packet": contract.creates_uphill_answer_packet,
        "consumes_child_answers": contract.consumes_child_answers,
        "completes_child_question_prerequisites": (
            contract.completes_child_question_prerequisites
        ),
        "rolls_prerequisite_readiness": contract.rolls_prerequisite_readiness,
        "mutates_agent_registry": contract.mutates_agent_registry,
        "mutates_workflow": contract.mutates_workflow,
        "mutates_node_metadata": contract.mutates_node_metadata,
        "creates_runtime_tasks": contract.creates_runtime_tasks,
        "mutates_runtime_topology": contract.mutates_runtime_topology,
        "mutates_objective_tree_structure": (
            contract.mutates_objective_tree_structure
        ),
        "executes_runtime_step": contract.executes_runtime_step,
        "runs_runtime_loop": contract.runs_runtime_loop,
        "recursive_execution_started": contract.recursive_execution_started,
        "calls_live_provider": contract.calls_live_provider,
        "routes_or_controls_judgment": contract.routes_or_controls_judgment,
        "organic_growth_enabled": contract.organic_growth_enabled,
    }

    for flag_name, flag_value in forbidden_true_flags.items():
        if flag_value is True:
            blocking_flags.append(
                f"uphill_answer_consumption_contract_may_not_{flag_name}"
            )

    blocking_flags.extend(contract.blocking_flags)
    warning_flags.extend(contract.warning_flags)

    return ObjectiveAgentUphillAnswerConsumptionContractValidation(
        version=OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_CONTRACT_VERSION,
        is_valid=not blocking_flags,
        contract_id=contract.contract_id,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )