from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from objective_agent_uphill_answer_build_status import (
    OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_READY_TO_BUILD,
    OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_VERSION,
    OBJECTIVE_AGENT_UPHILL_ANSWER_READY_NEXT_STEP_TYPE,
    ObjectiveAgentUphillAnswerBuildStatusRecord,
    validate_uphill_answer_build_status_record,
)


# ============================================================
# PROJECT CRANKSHAFT V5.37.3
# UPHILL ANSWER BUILD CONTRACT
# ============================================================
#
# What this module does:
# - Defines the explicit contract a later uphill answer build handler must use.
# - Requires a V5.37.2 build-status record in ready_to_build state.
# - Carries workflow/source/parent refs forward for the later build handler.
# - Defines the expected output boundary: an uphill answer packet.
#
# Boundary:
# - Build contract only.
# - Does not build an uphill answer packet.
# - Does not consume an uphill answer at the parent/root.
# - Does not mark workflow ready by shortcut.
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


OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_CONTRACT_VERSION = (
    "v5_37_3_uphill_answer_build_contract"
)

OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_CONTRACT_KIND = (
    "objective_agent_uphill_answer_build_contract"
)

OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_CONTRACT_STATUS_READY = (
    "uphill_answer_build_contract_ready"
)
OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_CONTRACT_STATUS_BLOCKED = (
    "uphill_answer_build_contract_blocked"
)

OBJECTIVE_AGENT_UPHILL_ANSWER_PACKET_KIND = "objective_agent_uphill_answer_packet"


@dataclass(frozen=True)
class ObjectiveAgentUphillAnswerBuildContract:
    version: str
    ready: bool

    contract_id: str
    contract_kind: str
    status: str

    source_build_status_record_id: str = ""
    source_build_status_version: str = ""
    source_build_status: str = ""

    workflow_id: str = ""
    tree_id: str = ""

    source_node_id: str = ""
    source_node_label: str = ""
    source_agent_id: str = ""

    parent_question_id: str = ""
    parent_source_node_id: str = ""
    parent_source_node_label: str = ""

    next_runtime_step_type: str = OBJECTIVE_AGENT_UPHILL_ANSWER_READY_NEXT_STEP_TYPE
    expected_output_kind: str = OBJECTIVE_AGENT_UPHILL_ANSWER_PACKET_KIND
    expected_answer_direction: str = "uphill"

    # V5.37.3 intended behavior.
    defines_uphill_answer_build_contract: bool = True
    requires_v5_37_2_build_status_record: bool = True
    requires_ready_to_build_status: bool = True
    carries_parent_question_ref: bool = True
    carries_parent_source_node_ref: bool = True
    carries_source_node_ref: bool = True
    build_handler_required_next: bool = True
    parent_consumption_requires_later_boundary: bool = True

    # Explicit non-actions.
    builds_uphill_answer: bool = False
    consumes_uphill_answer_at_parent: bool = False
    marks_workflow_ready: bool = False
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
class ObjectiveAgentUphillAnswerBuildContractValidation:
    version: str
    is_valid: bool

    contract_id: str = ""

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def build_uphill_answer_build_contract(
    *,
    contract_id: str,
    build_status_record: Optional[ObjectiveAgentUphillAnswerBuildStatusRecord],
    metadata: Optional[dict[str, Any]] = None,
    warning_flags: Optional[list[str]] = None,
    blocking_flags: Optional[list[str]] = None,
) -> ObjectiveAgentUphillAnswerBuildContract:
    merged_warning_flags = list(warning_flags or [])
    merged_blocking_flags = list(blocking_flags or [])

    cleaned_contract_id = _clean_text(contract_id)

    if not cleaned_contract_id:
        merged_blocking_flags.append("missing_uphill_answer_build_contract_id")

    status_validation = validate_uphill_answer_build_status_record(
        build_status_record
    )

    merged_warning_flags.extend(
        f"uphill_answer_build_status:{flag}"
        for flag in status_validation.warning_flags
    )
    merged_blocking_flags.extend(
        f"uphill_answer_build_status:{flag}"
        for flag in status_validation.blocking_flags
    )

    if build_status_record is None:
        merged_blocking_flags.append("missing_uphill_answer_build_status_record")
    else:
        if build_status_record.version != OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_VERSION:
            merged_blocking_flags.append(
                "uphill_answer_build_contract_requires_v5_37_2_status_record"
            )

        if not build_status_record.built:
            merged_blocking_flags.append(
                "uphill_answer_build_contract_requires_built_status_record"
            )

        if build_status_record.status != OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_READY_TO_BUILD:
            merged_blocking_flags.append(
                "uphill_answer_build_contract_requires_ready_to_build_status"
            )

        if not build_status_record.ready_to_build_uphill_answer:
            merged_blocking_flags.append(
                "uphill_answer_build_contract_requires_ready_to_build_true"
            )

        if not _clean_text(build_status_record.workflow_id):
            merged_blocking_flags.append("missing_build_contract_workflow_id")

        if not _clean_text(build_status_record.source_node_id):
            merged_blocking_flags.append("missing_build_contract_source_node_id")

        if not _clean_text(build_status_record.parent_question_id):
            merged_blocking_flags.append("missing_build_contract_parent_question_id")

        if not _clean_text(build_status_record.parent_source_node_id):
            merged_blocking_flags.append(
                "missing_build_contract_parent_source_node_id"
            )

        if build_status_record.builds_uphill_answer:
            merged_blocking_flags.append(
                "build_status_record_may_not_already_build_uphill_answer"
            )

        if build_status_record.consumes_uphill_answer_at_parent:
            merged_blocking_flags.append(
                "build_status_record_may_not_already_consume_uphill_answer"
            )

        if build_status_record.mutates_workflow:
            merged_blocking_flags.append(
                "build_status_record_may_not_mutate_workflow"
            )

        if build_status_record.executes_runtime_step:
            merged_blocking_flags.append(
                "build_status_record_may_not_execute_runtime_step"
            )

    ready = not merged_blocking_flags

    return ObjectiveAgentUphillAnswerBuildContract(
        version=OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_CONTRACT_VERSION,
        ready=ready,
        contract_id=cleaned_contract_id or "uphill_answer_build_contract",
        contract_kind=OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_CONTRACT_KIND,
        status=(
            OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_CONTRACT_STATUS_READY
            if ready
            else OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_CONTRACT_STATUS_BLOCKED
        ),
        source_build_status_record_id=_clean_text(
            getattr(build_status_record, "status_record_id", "")
        ),
        source_build_status_version=_clean_text(
            getattr(build_status_record, "version", "")
        ),
        source_build_status=_clean_text(
            getattr(build_status_record, "status", "")
        ),
        workflow_id=_clean_text(getattr(build_status_record, "workflow_id", "")),
        tree_id=_clean_text(getattr(build_status_record, "tree_id", "")),
        source_node_id=_clean_text(getattr(build_status_record, "source_node_id", "")),
        source_node_label=_clean_text(
            getattr(build_status_record, "source_node_label", "")
        ),
        source_agent_id=_clean_text(
            getattr(build_status_record, "source_agent_id", "")
        ),
        parent_question_id=_clean_text(
            getattr(build_status_record, "parent_question_id", "")
        ),
        parent_source_node_id=_clean_text(
            getattr(build_status_record, "parent_source_node_id", "")
        ),
        parent_source_node_label=_clean_text(
            getattr(build_status_record, "parent_source_node_label", "")
        ),
        next_runtime_step_type=OBJECTIVE_AGENT_UPHILL_ANSWER_READY_NEXT_STEP_TYPE,
        expected_output_kind=OBJECTIVE_AGENT_UPHILL_ANSWER_PACKET_KIND,
        expected_answer_direction="uphill",
        defines_uphill_answer_build_contract=True,
        requires_v5_37_2_build_status_record=True,
        requires_ready_to_build_status=True,
        carries_parent_question_ref=True,
        carries_parent_source_node_ref=True,
        carries_source_node_ref=True,
        build_handler_required_next=True,
        parent_consumption_requires_later_boundary=True,
        builds_uphill_answer=False,
        consumes_uphill_answer_at_parent=False,
        marks_workflow_ready=False,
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
            "Uphill answer build contract is ready for a later build handler."
            if ready
            else "Uphill answer build contract is blocked before build handler."
        ),
        warning_flags=merged_warning_flags,
        blocking_flags=merged_blocking_flags,
        metadata={
            **dict(metadata or {}),
            "source_boundary": "V5.37.2 uphill answer build status enum",
            "next_milestone": "V5.37.4 uphill answer build handler",
        },
    )


def validate_uphill_answer_build_contract(
    contract: Optional[ObjectiveAgentUphillAnswerBuildContract],
) -> ObjectiveAgentUphillAnswerBuildContractValidation:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    if contract is None:
        return ObjectiveAgentUphillAnswerBuildContractValidation(
            version=OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_CONTRACT_VERSION,
            is_valid=False,
            blocking_flags=["missing_uphill_answer_build_contract"],
        )

    if contract.version != OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_CONTRACT_VERSION:
        blocking_flags.append("invalid_uphill_answer_build_contract_version")

    if not _clean_text(contract.contract_id):
        blocking_flags.append("missing_uphill_answer_build_contract_id")

    if contract.contract_kind != OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_CONTRACT_KIND:
        blocking_flags.append("invalid_uphill_answer_build_contract_kind")

    if contract.ready:
        if contract.status != OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_CONTRACT_STATUS_READY:
            blocking_flags.append(
                "ready_uphill_answer_build_contract_must_have_ready_status"
            )

        required_fields = {
            "source_build_status_record_id": contract.source_build_status_record_id,
            "workflow_id": contract.workflow_id,
            "source_node_id": contract.source_node_id,
            "parent_question_id": contract.parent_question_id,
            "parent_source_node_id": contract.parent_source_node_id,
        }

        for field_name, field_value in required_fields.items():
            if not _clean_text(field_value):
                blocking_flags.append(
                    f"ready_uphill_answer_build_contract_missing_{field_name}"
                )

        if contract.source_build_status != (
            OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_READY_TO_BUILD
        ):
            blocking_flags.append(
                "ready_uphill_answer_build_contract_requires_ready_to_build_source_status"
            )

        if contract.next_runtime_step_type != OBJECTIVE_AGENT_UPHILL_ANSWER_READY_NEXT_STEP_TYPE:
            blocking_flags.append(
                "ready_uphill_answer_build_contract_requires_answer_uphill_step_type"
            )

        if contract.expected_output_kind != OBJECTIVE_AGENT_UPHILL_ANSWER_PACKET_KIND:
            blocking_flags.append(
                "ready_uphill_answer_build_contract_requires_uphill_packet_output"
            )

        if contract.expected_answer_direction != "uphill":
            blocking_flags.append(
                "ready_uphill_answer_build_contract_requires_uphill_direction"
            )

    if not contract.ready:
        if contract.status != OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_CONTRACT_STATUS_BLOCKED:
            blocking_flags.append(
                "blocked_uphill_answer_build_contract_must_have_blocked_status"
            )

    required_true_flags = {
        "defines_uphill_answer_build_contract": (
            contract.defines_uphill_answer_build_contract
        ),
        "requires_v5_37_2_build_status_record": (
            contract.requires_v5_37_2_build_status_record
        ),
        "requires_ready_to_build_status": contract.requires_ready_to_build_status,
        "carries_parent_question_ref": contract.carries_parent_question_ref,
        "carries_parent_source_node_ref": contract.carries_parent_source_node_ref,
        "carries_source_node_ref": contract.carries_source_node_ref,
        "build_handler_required_next": contract.build_handler_required_next,
        "parent_consumption_requires_later_boundary": (
            contract.parent_consumption_requires_later_boundary
        ),
    }

    for flag_name, flag_value in required_true_flags.items():
        if flag_value is not True:
            blocking_flags.append(f"uphill_answer_build_contract_requires_{flag_name}")

    forbidden_true_flags = {
        "builds_uphill_answer": contract.builds_uphill_answer,
        "consumes_uphill_answer_at_parent": (
            contract.consumes_uphill_answer_at_parent
        ),
        "marks_workflow_ready": contract.marks_workflow_ready,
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
            blocking_flags.append(f"uphill_answer_build_contract_may_not_{flag_name}")

    blocking_flags.extend(contract.blocking_flags)
    warning_flags.extend(contract.warning_flags)

    return ObjectiveAgentUphillAnswerBuildContractValidation(
        version=OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_CONTRACT_VERSION,
        is_valid=not blocking_flags,
        contract_id=contract.contract_id,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )