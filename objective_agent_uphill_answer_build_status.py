from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from objective_agent_uphill_answer_readiness import (
    OBJECTIVE_AGENT_UPHILL_ANSWER_READINESS_STATUS_READY,
    OBJECTIVE_AGENT_UPHILL_ANSWER_READINESS_VERSION,
    ObjectiveAgentUphillAnswerReadinessContract,
    validate_uphill_answer_readiness_contract,
)


# ============================================================
# PROJECT CRANKSHAFT V5.37.2
# UPHILL ANSWER BUILD STATUS ENUM
# ============================================================
#
# What this module does:
# - Defines the explicit uphill answer build status vocabulary.
# - Converts a V5.37.1 uphill answer readiness contract into a build-status
#   pre-build record.
# - Proves a ready workflow may enter "ready_to_build" status, but still does
#   not build the uphill answer packet.
#
# Boundary:
# - Status/enum/pre-build record only.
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


OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_VERSION = (
    "v5_37_2_uphill_answer_build_status_enum"
)

OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_KIND = (
    "objective_agent_uphill_answer_build_status"
)

OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_NOT_READY = (
    "uphill_answer_build_not_ready"
)
OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_READY_TO_BUILD = (
    "uphill_answer_build_ready_to_build"
)
OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_BLOCKED = (
    "uphill_answer_build_blocked"
)
OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_BUILT = (
    "uphill_answer_built"
)
OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_CONSUMED_AT_PARENT = (
    "uphill_answer_consumed_at_parent"
)

OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUSES = [
    OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_NOT_READY,
    OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_READY_TO_BUILD,
    OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_BLOCKED,
    OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_BUILT,
    OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_CONSUMED_AT_PARENT,
]

OBJECTIVE_AGENT_UPHILL_ANSWER_PRE_BUILD_STATUSES = [
    OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_NOT_READY,
    OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_READY_TO_BUILD,
    OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_BLOCKED,
]

OBJECTIVE_AGENT_UPHILL_ANSWER_READY_NEXT_STEP_TYPE = "answer_uphill"


@dataclass(frozen=True)
class ObjectiveAgentUphillAnswerBuildStatusRecord:
    version: str
    built: bool

    status_record_id: str
    status_kind: str
    status: str

    source_readiness_contract_id: str = ""
    source_readiness_contract_version: str = ""
    source_readiness_status: str = ""

    workflow_id: str = ""
    tree_id: str = ""

    source_node_id: str = ""
    source_node_label: str = ""
    source_agent_id: str = ""

    parent_question_id: str = ""
    parent_source_node_id: str = ""
    parent_source_node_label: str = ""

    ready_to_build_uphill_answer: bool = False
    next_runtime_step_type: str = OBJECTIVE_AGENT_UPHILL_ANSWER_READY_NEXT_STEP_TYPE

    allowed_statuses: list[str] = field(default_factory=list)
    pre_build_statuses: list[str] = field(default_factory=list)

    # V5.37.2 intended behavior.
    defines_uphill_answer_build_status_enum: bool = True
    uses_v5_37_1_readiness_contract: bool = True
    records_pre_build_status_only: bool = True
    build_requires_later_handler: bool = True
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
class ObjectiveAgentUphillAnswerBuildStatusValidation:
    version: str
    is_valid: bool

    status_record_id: str = ""

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def normalize_uphill_answer_build_status(status: Any) -> str:
    cleaned = _clean_text(status)

    if cleaned in OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUSES:
        return cleaned

    return OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_BLOCKED


def is_valid_uphill_answer_build_status(status: Any) -> bool:
    return _clean_text(status) in OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUSES


def is_pre_build_uphill_answer_status(status: Any) -> bool:
    return _clean_text(status) in OBJECTIVE_AGENT_UPHILL_ANSWER_PRE_BUILD_STATUSES


def build_uphill_answer_build_status_record(
    *,
    status_record_id: str,
    readiness_contract: Optional[ObjectiveAgentUphillAnswerReadinessContract],
    metadata: Optional[dict[str, Any]] = None,
    warning_flags: Optional[list[str]] = None,
    blocking_flags: Optional[list[str]] = None,
) -> ObjectiveAgentUphillAnswerBuildStatusRecord:
    merged_warning_flags = list(warning_flags or [])
    merged_blocking_flags = list(blocking_flags or [])

    cleaned_status_record_id = _clean_text(status_record_id)

    if not cleaned_status_record_id:
        merged_blocking_flags.append("missing_uphill_answer_build_status_record_id")

    readiness_validation = validate_uphill_answer_readiness_contract(
        readiness_contract
    )

    merged_warning_flags.extend(
        f"uphill_answer_readiness:{flag}"
        for flag in readiness_validation.warning_flags
    )
    merged_blocking_flags.extend(
        f"uphill_answer_readiness:{flag}"
        for flag in readiness_validation.blocking_flags
    )

    if readiness_contract is None:
        merged_blocking_flags.append("missing_uphill_answer_readiness_contract")
    else:
        if readiness_contract.version != OBJECTIVE_AGENT_UPHILL_ANSWER_READINESS_VERSION:
            merged_blocking_flags.append(
                "uphill_answer_build_status_requires_v5_37_1_readiness_contract"
            )

        if not readiness_contract.ready:
            merged_blocking_flags.append(
                "uphill_answer_build_status_requires_ready_readiness_contract"
            )

        if readiness_contract.status != OBJECTIVE_AGENT_UPHILL_ANSWER_READINESS_STATUS_READY:
            merged_blocking_flags.append(
                "uphill_answer_build_status_requires_ready_status"
            )

        if readiness_contract.builds_uphill_answer:
            merged_blocking_flags.append(
                "readiness_contract_may_not_already_build_uphill_answer"
            )

        if readiness_contract.consumes_uphill_answer_at_parent:
            merged_blocking_flags.append(
                "readiness_contract_may_not_already_consume_uphill_answer"
            )

        if readiness_contract.mutates_workflow:
            merged_blocking_flags.append(
                "readiness_contract_may_not_mutate_workflow"
            )

        if readiness_contract.executes_runtime_step:
            merged_blocking_flags.append(
                "readiness_contract_may_not_execute_runtime_step"
            )

    ready_to_build = not merged_blocking_flags

    status = (
        OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_READY_TO_BUILD
        if ready_to_build
        else OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_BLOCKED
    )

    return ObjectiveAgentUphillAnswerBuildStatusRecord(
        version=OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_VERSION,
        built=ready_to_build,
        status_record_id=cleaned_status_record_id
        or "uphill_answer_build_status_record",
        status_kind=OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_KIND,
        status=status,
        source_readiness_contract_id=_clean_text(
            getattr(readiness_contract, "contract_id", "")
        ),
        source_readiness_contract_version=_clean_text(
            getattr(readiness_contract, "version", "")
        ),
        source_readiness_status=_clean_text(
            getattr(readiness_contract, "status", "")
        ),
        workflow_id=_clean_text(getattr(readiness_contract, "workflow_id", "")),
        tree_id=_clean_text(getattr(readiness_contract, "tree_id", "")),
        source_node_id=_clean_text(getattr(readiness_contract, "source_node_id", "")),
        source_node_label=_clean_text(
            getattr(readiness_contract, "source_node_label", "")
        ),
        source_agent_id=_clean_text(
            getattr(readiness_contract, "source_agent_id", "")
        ),
        parent_question_id=_clean_text(
            getattr(readiness_contract, "parent_question_id", "")
        ),
        parent_source_node_id=_clean_text(
            getattr(readiness_contract, "parent_source_node_id", "")
        ),
        parent_source_node_label=_clean_text(
            getattr(readiness_contract, "parent_source_node_label", "")
        ),
        ready_to_build_uphill_answer=ready_to_build,
        next_runtime_step_type=OBJECTIVE_AGENT_UPHILL_ANSWER_READY_NEXT_STEP_TYPE,
        allowed_statuses=list(OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUSES),
        pre_build_statuses=list(OBJECTIVE_AGENT_UPHILL_ANSWER_PRE_BUILD_STATUSES),
        defines_uphill_answer_build_status_enum=True,
        uses_v5_37_1_readiness_contract=True,
        records_pre_build_status_only=True,
        build_requires_later_handler=True,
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
            "Uphill answer build status is ready for a later build handler."
            if ready_to_build
            else "Uphill answer build status is blocked before build handler."
        ),
        warning_flags=merged_warning_flags,
        blocking_flags=merged_blocking_flags,
        metadata={
            **dict(metadata or {}),
            "source_boundary": "V5.37.1 uphill answer readiness contract",
            "next_milestone": "V5.37.3 uphill answer build contract",
        },
    )


def validate_uphill_answer_build_status_record(
    record: Optional[ObjectiveAgentUphillAnswerBuildStatusRecord],
) -> ObjectiveAgentUphillAnswerBuildStatusValidation:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    if record is None:
        return ObjectiveAgentUphillAnswerBuildStatusValidation(
            version=OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_VERSION,
            is_valid=False,
            blocking_flags=["missing_uphill_answer_build_status_record"],
        )

    if record.version != OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_VERSION:
        blocking_flags.append("invalid_uphill_answer_build_status_version")

    if not _clean_text(record.status_record_id):
        blocking_flags.append("missing_uphill_answer_build_status_record_id")

    if record.status_kind != OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_KIND:
        blocking_flags.append("invalid_uphill_answer_build_status_kind")

    if record.status not in OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUSES:
        blocking_flags.append("invalid_uphill_answer_build_status")

    if record.status not in OBJECTIVE_AGENT_UPHILL_ANSWER_PRE_BUILD_STATUSES:
        blocking_flags.append("v5_37_2_status_record_must_remain_pre_build")

    if record.built:
        if record.status != OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_READY_TO_BUILD:
            blocking_flags.append(
                "built_uphill_answer_build_status_record_must_be_ready_to_build"
            )

        required_fields = {
            "source_readiness_contract_id": record.source_readiness_contract_id,
            "workflow_id": record.workflow_id,
            "source_node_id": record.source_node_id,
            "parent_question_id": record.parent_question_id,
            "parent_source_node_id": record.parent_source_node_id,
        }

        for field_name, field_value in required_fields.items():
            if not _clean_text(field_value):
                blocking_flags.append(
                    f"ready_uphill_answer_build_status_missing_{field_name}"
                )

        if not record.ready_to_build_uphill_answer:
            blocking_flags.append(
                "ready_uphill_answer_build_status_requires_ready_to_build_true"
            )

    if not record.built:
        if record.status != OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_BLOCKED:
            blocking_flags.append(
                "blocked_uphill_answer_build_status_record_must_be_blocked"
            )

    required_true_flags = {
        "defines_uphill_answer_build_status_enum": (
            record.defines_uphill_answer_build_status_enum
        ),
        "uses_v5_37_1_readiness_contract": record.uses_v5_37_1_readiness_contract,
        "records_pre_build_status_only": record.records_pre_build_status_only,
        "build_requires_later_handler": record.build_requires_later_handler,
        "parent_consumption_requires_later_boundary": (
            record.parent_consumption_requires_later_boundary
        ),
    }

    for flag_name, flag_value in required_true_flags.items():
        if flag_value is not True:
            blocking_flags.append(f"uphill_answer_build_status_requires_{flag_name}")

    forbidden_true_flags = {
        "builds_uphill_answer": record.builds_uphill_answer,
        "consumes_uphill_answer_at_parent": (
            record.consumes_uphill_answer_at_parent
        ),
        "marks_workflow_ready": record.marks_workflow_ready,
        "consumes_child_answers": record.consumes_child_answers,
        "completes_child_question_prerequisites": (
            record.completes_child_question_prerequisites
        ),
        "rolls_prerequisite_readiness": record.rolls_prerequisite_readiness,
        "mutates_agent_registry": record.mutates_agent_registry,
        "mutates_workflow": record.mutates_workflow,
        "mutates_node_metadata": record.mutates_node_metadata,
        "creates_runtime_tasks": record.creates_runtime_tasks,
        "mutates_runtime_topology": record.mutates_runtime_topology,
        "mutates_objective_tree_structure": (
            record.mutates_objective_tree_structure
        ),
        "executes_runtime_step": record.executes_runtime_step,
        "runs_runtime_loop": record.runs_runtime_loop,
        "recursive_execution_started": record.recursive_execution_started,
        "calls_live_provider": record.calls_live_provider,
        "routes_or_controls_judgment": record.routes_or_controls_judgment,
        "organic_growth_enabled": record.organic_growth_enabled,
    }

    for flag_name, flag_value in forbidden_true_flags.items():
        if flag_value is True:
            blocking_flags.append(f"uphill_answer_build_status_may_not_{flag_name}")

    blocking_flags.extend(record.blocking_flags)
    warning_flags.extend(record.warning_flags)

    return ObjectiveAgentUphillAnswerBuildStatusValidation(
        version=OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_VERSION,
        is_valid=not blocking_flags,
        status_record_id=record.status_record_id,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )