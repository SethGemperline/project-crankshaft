from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from objective_agent_runtime_step import (
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_UPHILL_ANSWER,
)
from objective_agent_uphill_answer_build import (
    OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_HANDLER_VERSION,
    OBJECTIVE_AGENT_UPHILL_ANSWER_PACKET_KIND,
    ObjectiveAgentUphillAnswerPacket,
)


# ============================================================
# PROJECT CRANKSHAFT V5.38.1
# IMMEDIATE PARENT UPHILL ANSWER CONSUMPTION READINESS CONTRACT
# ============================================================
#
# What this module does:
# - Defines the readiness/pre-check contract for consuming a V5.37 uphill
#   answer packet at the immediate parent/root.
# - Confirms the packet is built, uphill-directed, not already consumed, and
#   carries source/parent refs.
# - Enumerates the next intended runtime step type: consume_uphill_answer.
#
# Boundary:
# - Readiness/pre-check contract only.
# - Does not consume the uphill answer at the parent/root.
# - Does not mark parent/root complete.
# - Does not mark workflow ready by shortcut.
# - Does not build a new uphill answer.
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


OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_READINESS_VERSION = (
    "v5_38_1_uphill_answer_consumption_readiness_contract"
)

OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_READINESS_KIND = (
    "objective_agent_uphill_answer_consumption_readiness_contract"
)

OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_READINESS_STATUS_READY = (
    "uphill_answer_consumption_readiness_ready"
)
OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_READINESS_STATUS_BLOCKED = (
    "uphill_answer_consumption_readiness_blocked"
)


@dataclass(frozen=True)
class ObjectiveAgentUphillAnswerConsumptionReadinessContract:
    version: str
    ready: bool

    contract_id: str
    contract_kind: str
    status: str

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

    source_contract_id: str = ""
    source_build_status_record_id: str = ""

    next_runtime_step_type: str = OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_UPHILL_ANSWER
    next_expected_handler_boundary: str = "uphill_answer_parent_consumption"

    # V5.38.1 intended behavior.
    defines_uphill_answer_consumption_readiness_contract: bool = True
    uses_v5_37_uphill_answer_packet: bool = True
    requires_built_uphill_packet: bool = True
    requires_unconsumed_packet: bool = True
    requires_ready_for_parent_consumption: bool = True
    requires_child_source_ref: bool = True
    requires_immediate_parent_ref: bool = True
    requires_parent_question_ref: bool = True
    parent_consumption_handler_required_next: bool = True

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
class ObjectiveAgentUphillAnswerConsumptionReadinessValidation:
    version: str
    is_valid: bool

    contract_id: str = ""

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def build_uphill_answer_consumption_readiness_contract(
    *,
    contract_id: str,
    uphill_answer_packet: Optional[ObjectiveAgentUphillAnswerPacket],
    metadata: Optional[dict[str, Any]] = None,
    warning_flags: Optional[list[str]] = None,
    blocking_flags: Optional[list[str]] = None,
) -> ObjectiveAgentUphillAnswerConsumptionReadinessContract:
    merged_warning_flags = list(warning_flags or [])
    merged_blocking_flags = list(blocking_flags or [])

    cleaned_contract_id = _clean_text(contract_id)

    if not cleaned_contract_id:
        merged_blocking_flags.append(
            "missing_uphill_answer_consumption_readiness_contract_id"
        )

    if uphill_answer_packet is None:
        merged_blocking_flags.append("missing_uphill_answer_packet")
    else:
        if uphill_answer_packet.version != OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_HANDLER_VERSION:
            merged_blocking_flags.append(
                "uphill_answer_consumption_requires_v5_37_packet_version"
            )

        if uphill_answer_packet.packet_kind != OBJECTIVE_AGENT_UPHILL_ANSWER_PACKET_KIND:
            merged_blocking_flags.append(
                "uphill_answer_consumption_requires_uphill_answer_packet_kind"
            )

        if uphill_answer_packet.answer_direction != "uphill":
            merged_blocking_flags.append(
                "uphill_answer_consumption_requires_uphill_direction"
            )

        if not uphill_answer_packet.ready_for_parent_consumption:
            merged_blocking_flags.append(
                "uphill_answer_packet_not_ready_for_parent_consumption"
            )

        if uphill_answer_packet.consumed_at_parent:
            merged_blocking_flags.append("uphill_answer_packet_already_consumed")

        if uphill_answer_packet.parent_or_root_completed:
            merged_blocking_flags.append(
                "uphill_answer_packet_already_completed_parent_or_root"
            )

        if uphill_answer_packet.workflow_ready_shortcut_used:
            merged_blocking_flags.append(
                "uphill_answer_packet_used_workflow_ready_shortcut"
            )

        if not _clean_text(uphill_answer_packet.packet_id):
            merged_blocking_flags.append("missing_uphill_answer_packet_id")

        if not _clean_text(uphill_answer_packet.workflow_id):
            merged_blocking_flags.append("missing_uphill_answer_workflow_id")

        if not _clean_text(uphill_answer_packet.source_node_id):
            merged_blocking_flags.append("missing_uphill_answer_child_source_node_id")

        if not _clean_text(uphill_answer_packet.parent_source_node_id):
            merged_blocking_flags.append("missing_uphill_answer_immediate_parent_node_id")

        if not _clean_text(uphill_answer_packet.parent_question_id):
            merged_blocking_flags.append("missing_uphill_answer_parent_question_id")

        if not _clean_text(uphill_answer_packet.answer_body):
            merged_warning_flags.append("missing_uphill_answer_body")

        if not _clean_text(uphill_answer_packet.answer_summary):
            merged_warning_flags.append("missing_uphill_answer_summary")

    ready = not merged_blocking_flags

    return ObjectiveAgentUphillAnswerConsumptionReadinessContract(
        version=OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_READINESS_VERSION,
        ready=ready,
        contract_id=cleaned_contract_id
        or "uphill_answer_consumption_readiness_contract",
        contract_kind=OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_READINESS_KIND,
        status=(
            OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_READINESS_STATUS_READY
            if ready
            else OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_READINESS_STATUS_BLOCKED
        ),
        source_packet_id=_clean_text(getattr(uphill_answer_packet, "packet_id", "")),
        source_packet_version=_clean_text(
            getattr(uphill_answer_packet, "version", "")
        ),
        source_packet_kind=_clean_text(
            getattr(uphill_answer_packet, "packet_kind", "")
        ),
        source_packet_build_status=_clean_text(
            getattr(uphill_answer_packet, "build_status", "")
        ),
        workflow_id=_clean_text(getattr(uphill_answer_packet, "workflow_id", "")),
        tree_id=_clean_text(getattr(uphill_answer_packet, "tree_id", "")),
        child_source_node_id=_clean_text(
            getattr(uphill_answer_packet, "source_node_id", "")
        ),
        child_source_node_label=_clean_text(
            getattr(uphill_answer_packet, "source_node_label", "")
        ),
        child_source_agent_id=_clean_text(
            getattr(uphill_answer_packet, "source_agent_id", "")
        ),
        immediate_parent_node_id=_clean_text(
            getattr(uphill_answer_packet, "parent_source_node_id", "")
        ),
        immediate_parent_node_label=_clean_text(
            getattr(uphill_answer_packet, "parent_source_node_label", "")
        ),
        parent_question_id=_clean_text(
            getattr(uphill_answer_packet, "parent_question_id", "")
        ),
        answer_direction=_clean_text(
            getattr(uphill_answer_packet, "answer_direction", "")
        ),
        answer_summary=_clean_text(
            getattr(uphill_answer_packet, "answer_summary", "")
        ),
        answer_body_present=bool(
            _clean_text(getattr(uphill_answer_packet, "answer_body", ""))
        ),
        source_contract_id=_clean_text(
            getattr(uphill_answer_packet, "source_contract_id", "")
        ),
        source_build_status_record_id=_clean_text(
            getattr(uphill_answer_packet, "source_build_status_record_id", "")
        ),
        next_runtime_step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_UPHILL_ANSWER,
        next_expected_handler_boundary="uphill_answer_parent_consumption",
        defines_uphill_answer_consumption_readiness_contract=True,
        uses_v5_37_uphill_answer_packet=True,
        requires_built_uphill_packet=True,
        requires_unconsumed_packet=True,
        requires_ready_for_parent_consumption=True,
        requires_child_source_ref=True,
        requires_immediate_parent_ref=True,
        requires_parent_question_ref=True,
        parent_consumption_handler_required_next=True,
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
            "Uphill answer packet is ready for immediate parent consumption."
            if ready
            else "Uphill answer packet is not ready for immediate parent consumption."
        ),
        warning_flags=merged_warning_flags,
        blocking_flags=merged_blocking_flags,
        metadata={
            **dict(metadata or {}),
            "source_boundary": "V5.37 uphill answer build boundary freeze",
            "next_milestone": "V5.38.2 immediate parent uphill answer consumption contract",
        },
    )


def validate_uphill_answer_consumption_readiness_contract(
    contract: Optional[ObjectiveAgentUphillAnswerConsumptionReadinessContract],
) -> ObjectiveAgentUphillAnswerConsumptionReadinessValidation:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    if contract is None:
        return ObjectiveAgentUphillAnswerConsumptionReadinessValidation(
            version=OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_READINESS_VERSION,
            is_valid=False,
            blocking_flags=[
                "missing_uphill_answer_consumption_readiness_contract"
            ],
        )

    if contract.version != OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_READINESS_VERSION:
        blocking_flags.append(
            "invalid_uphill_answer_consumption_readiness_contract_version"
        )

    if not _clean_text(contract.contract_id):
        blocking_flags.append(
            "missing_uphill_answer_consumption_readiness_contract_id"
        )

    if (
        contract.contract_kind
        != OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_READINESS_KIND
    ):
        blocking_flags.append(
            "invalid_uphill_answer_consumption_readiness_contract_kind"
        )

    if contract.ready:
        if contract.status != OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_READINESS_STATUS_READY:
            blocking_flags.append(
                "ready_uphill_answer_consumption_readiness_must_have_ready_status"
            )

        required_fields = {
            "source_packet_id": contract.source_packet_id,
            "workflow_id": contract.workflow_id,
            "child_source_node_id": contract.child_source_node_id,
            "immediate_parent_node_id": contract.immediate_parent_node_id,
            "parent_question_id": contract.parent_question_id,
        }

        for field_name, field_value in required_fields.items():
            if not _clean_text(field_value):
                blocking_flags.append(
                    f"ready_uphill_answer_consumption_readiness_missing_{field_name}"
                )

        if contract.source_packet_kind != OBJECTIVE_AGENT_UPHILL_ANSWER_PACKET_KIND:
            blocking_flags.append(
                "ready_uphill_answer_consumption_readiness_requires_packet_kind"
            )

        if contract.answer_direction != "uphill":
            blocking_flags.append(
                "ready_uphill_answer_consumption_readiness_requires_uphill_direction"
            )

        if contract.next_runtime_step_type != OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_UPHILL_ANSWER:
            blocking_flags.append(
                "ready_uphill_answer_consumption_readiness_requires_consume_uphill_step"
            )

    if not contract.ready:
        if contract.status != OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_READINESS_STATUS_BLOCKED:
            blocking_flags.append(
                "blocked_uphill_answer_consumption_readiness_must_have_blocked_status"
            )

    required_true_flags = {
        "defines_uphill_answer_consumption_readiness_contract": (
            contract.defines_uphill_answer_consumption_readiness_contract
        ),
        "uses_v5_37_uphill_answer_packet": contract.uses_v5_37_uphill_answer_packet,
        "requires_built_uphill_packet": contract.requires_built_uphill_packet,
        "requires_unconsumed_packet": contract.requires_unconsumed_packet,
        "requires_ready_for_parent_consumption": (
            contract.requires_ready_for_parent_consumption
        ),
        "requires_child_source_ref": contract.requires_child_source_ref,
        "requires_immediate_parent_ref": contract.requires_immediate_parent_ref,
        "requires_parent_question_ref": contract.requires_parent_question_ref,
        "parent_consumption_handler_required_next": (
            contract.parent_consumption_handler_required_next
        ),
    }

    for flag_name, flag_value in required_true_flags.items():
        if flag_value is not True:
            blocking_flags.append(
                f"uphill_answer_consumption_readiness_requires_{flag_name}"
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
                f"uphill_answer_consumption_readiness_may_not_{flag_name}"
            )

    blocking_flags.extend(contract.blocking_flags)
    warning_flags.extend(contract.warning_flags)

    return ObjectiveAgentUphillAnswerConsumptionReadinessValidation(
        version=OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_READINESS_VERSION,
        is_valid=not blocking_flags,
        contract_id=contract.contract_id,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )