from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from objective_agent_prerequisite_runtime import (
    OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_PENDING,
    OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_READY,
    OBJECTIVE_AGENT_PREREQUISITE_RUNTIME_VERSION,
    OBJECTIVE_AGENT_PREREQUISITE_STATUS_COMPLETE,
    ObjectiveAgentBidirectionalGrowthWorkflowUnit,
    rebuild_bidirectional_growth_workflow_readiness,
    validate_bidirectional_growth_workflow_unit,
)
from objective_agent_provider_prerequisite_completion_handler import (
    OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_STATUS_COMPLETE,
    OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_HANDLER_VERSION,
    ObjectiveAgentProviderPrerequisiteCompletionResult,
    validate_provider_prerequisite_completion_result,
)


# ============================================================
# PROJECT CRANKSHAFT V5.36.1
# PROVIDER PREREQUISITE READINESS ROLLUP CONTRACT
# ============================================================
#
# What this module does:
# - Defines the contract for rolling provider-completed prerequisites into
#   workflow prerequisite readiness.
# - Requires a V5.35.5 exact prerequisite completion result.
# - Requires the completed workflow from that result.
# - Rebuilds prerequisite readiness from the completed workflow.
# - Reports whether the workflow remains pending or is ready to answer uphill.
#
# Boundary:
# - Readiness rollup contract/report only.
# - May roll prerequisite readiness.
# - Does not consume child answers.
# - Does not complete child-question prerequisites.
# - Does not build uphill answers.
# - Does not consume uphill answers.
# - Does not mark workflow ready by shortcut outside prerequisite readiness.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not mutate ObjectiveTree structure.
# - Does not recursively execute.
# - Does not call live Ollama/provider.
# - Does not route or control Artificial Judgment.
# - Does not enable organic growth.


OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_CONTRACT_VERSION = (
    "v5_36_1_provider_prerequisite_readiness_rollup_contract"
)

OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_CONTRACT_KIND = (
    "objective_agent_provider_prerequisite_readiness_rollup_contract"
)

OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_CONTRACT_STATUS_READY = (
    "provider_prerequisite_readiness_rollup_contract_ready"
)
OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_CONTRACT_STATUS_PENDING = (
    "provider_prerequisite_readiness_rollup_contract_pending"
)
OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_CONTRACT_STATUS_BLOCKED = (
    "provider_prerequisite_readiness_rollup_contract_blocked"
)


@dataclass(frozen=True)
class ObjectiveAgentProviderPrerequisiteReadinessRollupContract:
    version: str
    built: bool

    contract_id: str
    contract_kind: str
    status: str

    source_completion_result_id: str = ""
    source_completion_result_version: str = ""
    source_completion_status: str = ""

    workflow_id: str = ""
    workflow_version: str = ""
    workflow_status_before_rollup: str = ""
    workflow_status_after_rollup: str = ""

    source_node_id: str = ""
    source_node_label: str = ""

    packet_id: str = ""
    question_id: str = ""
    question_ref: str = ""
    prerequisite_ref: str = ""
    prerequisite_completion_target_ref: str = ""

    completed_prerequisite_ids: list[str] = field(default_factory=list)

    required_prerequisite_count: int = 0
    complete_prerequisite_count_before_rollup: int = 0
    complete_prerequisite_count_after_rollup: int = 0
    pending_prerequisite_count_before_rollup: int = 0
    pending_prerequisite_count_after_rollup: int = 0
    blocked_prerequisite_count_after_rollup: int = 0

    ready_to_answer_uphill_before_rollup: bool = False
    ready_to_answer_uphill_after_rollup: bool = False
    all_required_prerequisites_complete_after_rollup: bool = False

    updated_workflow: Optional[ObjectiveAgentBidirectionalGrowthWorkflowUnit] = None

    # V5.36.1 intended behavior.
    defines_provider_readiness_rollup_contract: bool = True
    requires_prior_exact_prerequisite_completion: bool = True
    requires_completed_provider_prerequisite_result: bool = True
    requires_updated_workflow_from_completion: bool = True
    rolls_prerequisite_readiness: bool = True
    readiness_rollup_only: bool = True
    ready_state_may_be_reached_by_prerequisite_counts: bool = True
    uphill_answer_build_requires_later_handler: bool = True
    workflow_ready_marking_requires_later_handler: bool = True

    # Explicit non-actions.
    consumes_child_answers: bool = False
    completes_child_question_prerequisites: bool = False
    builds_uphill_answers: bool = False
    consumes_uphill_answers: bool = False
    marks_workflow_ready: bool = False

    # Protected boundaries.
    creates_runtime_tasks: bool = False
    mutates_runtime_topology: bool = False
    mutates_objective_tree_structure: bool = False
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

        if self.updated_workflow is not None:
            payload["updated_workflow"] = self.updated_workflow.to_dict()

        return payload


@dataclass(frozen=True)
class ObjectiveAgentProviderPrerequisiteReadinessRollupContractValidation:
    version: str
    is_valid: bool

    contract_id: str = ""

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def build_provider_prerequisite_readiness_rollup_contract(
    *,
    contract_id: str,
    completion_result: Optional[ObjectiveAgentProviderPrerequisiteCompletionResult],
    metadata: Optional[dict[str, Any]] = None,
    warning_flags: Optional[list[str]] = None,
    blocking_flags: Optional[list[str]] = None,
) -> ObjectiveAgentProviderPrerequisiteReadinessRollupContract:
    merged_warning_flags = list(warning_flags or [])
    merged_blocking_flags = list(blocking_flags or [])

    cleaned_contract_id = _clean_text(contract_id)

    if not cleaned_contract_id:
        merged_blocking_flags.append(
            "missing_provider_prerequisite_readiness_rollup_contract_id"
        )

    completion_validation = validate_provider_prerequisite_completion_result(
        completion_result
    )
    merged_warning_flags.extend(
        f"provider_prerequisite_completion:{flag}"
        for flag in completion_validation.warning_flags
    )
    merged_blocking_flags.extend(
        f"provider_prerequisite_completion:{flag}"
        for flag in completion_validation.blocking_flags
    )

    if completion_result is None:
        merged_blocking_flags.append("missing_provider_prerequisite_completion_result")
        source_workflow = None
    else:
        source_workflow = completion_result.updated_workflow

        if completion_result.version != OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_HANDLER_VERSION:
            merged_blocking_flags.append(
                "readiness_rollup_requires_v5_35_5_completion_result"
            )

        if not completion_result.completed:
            merged_blocking_flags.append(
                "readiness_rollup_requires_completed_provider_prerequisite"
            )

        if completion_result.status != OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_STATUS_COMPLETE:
            merged_blocking_flags.append(
                "readiness_rollup_requires_complete_provider_prerequisite_status"
            )

        if not completion_result.completed_prerequisite_ids:
            merged_blocking_flags.append(
                "readiness_rollup_requires_completed_prerequisite_ids"
            )

        if completion_result.rolls_prerequisite_readiness:
            merged_blocking_flags.append(
                "source_completion_result_may_not_already_roll_readiness"
            )

        if completion_result.builds_uphill_answers:
            merged_blocking_flags.append(
                "source_completion_result_may_not_build_uphill_answers"
            )

        if completion_result.consumes_uphill_answers:
            merged_blocking_flags.append(
                "source_completion_result_may_not_consume_uphill_answers"
            )

        if completion_result.marks_workflow_ready:
            merged_blocking_flags.append(
                "source_completion_result_may_not_mark_workflow_ready"
            )

    if source_workflow is None:
        merged_blocking_flags.append(
            "missing_completed_provider_workflow_for_readiness_rollup"
        )
        rolled_workflow = None
    else:
        if source_workflow.version != OBJECTIVE_AGENT_PREREQUISITE_RUNTIME_VERSION:
            merged_blocking_flags.append(
                "readiness_rollup_requires_prerequisite_runtime_workflow"
            )

        workflow_validation = validate_bidirectional_growth_workflow_unit(
            source_workflow
        )
        merged_warning_flags.extend(
            f"completed_workflow:{flag}"
            for flag in workflow_validation.warning_flags
        )
        merged_blocking_flags.extend(
            f"completed_workflow:{flag}"
            for flag in workflow_validation.blocking_flags
        )

        rolled_workflow = rebuild_bidirectional_growth_workflow_readiness(
            source_workflow
        )

    if rolled_workflow is not None:
        if rolled_workflow.status not in {
            OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_PENDING,
            OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_READY,
        }:
            merged_blocking_flags.append(
                "provider_readiness_rollup_requires_pending_or_ready_workflow_status"
            )

        if rolled_workflow.blocked_prerequisite_count > 0:
            merged_blocking_flags.append(
                "provider_readiness_rollup_blocked_prerequisites_present"
            )

    built = not merged_blocking_flags

    workflow_before_status = (
        _clean_text(getattr(source_workflow, "status", ""))
        if source_workflow is not None
        else ""
    )
    workflow_after_status = (
        _clean_text(getattr(rolled_workflow, "status", ""))
        if rolled_workflow is not None
        else ""
    )

    ready_after = bool(
        getattr(rolled_workflow, "ready_to_answer_uphill", False)
        if rolled_workflow is not None
        else False
    )

    return ObjectiveAgentProviderPrerequisiteReadinessRollupContract(
        version=OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_CONTRACT_VERSION,
        built=built,
        contract_id=cleaned_contract_id
        or "provider_prerequisite_readiness_rollup_contract",
        contract_kind=OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_CONTRACT_KIND,
        status=(
            OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_CONTRACT_STATUS_READY
            if built and ready_after
            else OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_CONTRACT_STATUS_PENDING
            if built
            else OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_CONTRACT_STATUS_BLOCKED
        ),
        source_completion_result_id=(
            _clean_text(getattr(completion_result, "result_id", ""))
            if completion_result is not None
            else ""
        ),
        source_completion_result_version=(
            _clean_text(getattr(completion_result, "version", ""))
            if completion_result is not None
            else ""
        ),
        source_completion_status=(
            _clean_text(getattr(completion_result, "status", ""))
            if completion_result is not None
            else ""
        ),
        workflow_id=(
            _clean_text(getattr(rolled_workflow, "workflow_id", ""))
            if rolled_workflow is not None
            else ""
        ),
        workflow_version=(
            _clean_text(getattr(rolled_workflow, "version", ""))
            if rolled_workflow is not None
            else ""
        ),
        workflow_status_before_rollup=workflow_before_status,
        workflow_status_after_rollup=workflow_after_status,
        source_node_id=(
            _clean_text(getattr(rolled_workflow, "source_node_id", ""))
            if rolled_workflow is not None
            else ""
        ),
        source_node_label=(
            _clean_text(getattr(rolled_workflow, "source_node_label", ""))
            if rolled_workflow is not None
            else ""
        ),
        packet_id=(
            _clean_text(getattr(completion_result, "packet_id", ""))
            if completion_result is not None
            else ""
        ),
        question_id=(
            _clean_text(getattr(completion_result, "question_id", ""))
            if completion_result is not None
            else ""
        ),
        question_ref=(
            _clean_text(getattr(completion_result, "question_ref", ""))
            if completion_result is not None
            else ""
        ),
        prerequisite_ref=(
            _clean_text(getattr(completion_result, "prerequisite_ref", ""))
            if completion_result is not None
            else ""
        ),
        prerequisite_completion_target_ref=(
            _clean_text(
                getattr(completion_result, "prerequisite_completion_target_ref", "")
            )
            if completion_result is not None
            else ""
        ),
        completed_prerequisite_ids=(
            list(getattr(completion_result, "completed_prerequisite_ids", []) or [])
            if completion_result is not None
            else []
        ),
        required_prerequisite_count=int(
            getattr(rolled_workflow, "required_prerequisite_count", 0) or 0
        )
        if rolled_workflow is not None
        else 0,
        complete_prerequisite_count_before_rollup=int(
            getattr(source_workflow, "complete_prerequisite_count", 0) or 0
        )
        if source_workflow is not None
        else 0,
        complete_prerequisite_count_after_rollup=int(
            getattr(rolled_workflow, "complete_prerequisite_count", 0) or 0
        )
        if rolled_workflow is not None
        else 0,
        pending_prerequisite_count_before_rollup=int(
            getattr(source_workflow, "pending_prerequisite_count", 0) or 0
        )
        if source_workflow is not None
        else 0,
        pending_prerequisite_count_after_rollup=int(
            getattr(rolled_workflow, "pending_prerequisite_count", 0) or 0
        )
        if rolled_workflow is not None
        else 0,
        blocked_prerequisite_count_after_rollup=int(
            getattr(rolled_workflow, "blocked_prerequisite_count", 0) or 0
        )
        if rolled_workflow is not None
        else 0,
        ready_to_answer_uphill_before_rollup=bool(
            getattr(source_workflow, "ready_to_answer_uphill", False)
        )
        if source_workflow is not None
        else False,
        ready_to_answer_uphill_after_rollup=ready_after,
        all_required_prerequisites_complete_after_rollup=bool(
            getattr(rolled_workflow, "all_required_prerequisites_complete", False)
        )
        if rolled_workflow is not None
        else False,
        updated_workflow=rolled_workflow,
        defines_provider_readiness_rollup_contract=True,
        requires_prior_exact_prerequisite_completion=True,
        requires_completed_provider_prerequisite_result=True,
        requires_updated_workflow_from_completion=True,
        rolls_prerequisite_readiness=True,
        readiness_rollup_only=True,
        ready_state_may_be_reached_by_prerequisite_counts=True,
        uphill_answer_build_requires_later_handler=True,
        workflow_ready_marking_requires_later_handler=True,
        consumes_child_answers=False,
        completes_child_question_prerequisites=False,
        builds_uphill_answers=False,
        consumes_uphill_answers=False,
        marks_workflow_ready=False,
        creates_runtime_tasks=False,
        mutates_runtime_topology=False,
        mutates_objective_tree_structure=False,
        recursive_execution_started=False,
        calls_live_provider=False,
        routes_or_controls_judgment=False,
        organic_growth_enabled=False,
        message=(
            "Provider-completed prerequisites rolled into ready-to-answer readiness."
            if built and ready_after
            else "Provider-completed prerequisites rolled into pending readiness."
            if built
            else "Provider prerequisite readiness rollup contract was blocked."
        ),
        warning_flags=merged_warning_flags,
        blocking_flags=merged_blocking_flags,
        metadata={
            **dict(metadata or {}),
            "source_completion_result_id": (
                _clean_text(getattr(completion_result, "result_id", ""))
                if completion_result is not None
                else ""
            ),
            "readiness_status_after_rollup": workflow_after_status,
            "next_milestone": "V5.36.2 provider readiness rollup handler",
        },
    )


def validate_provider_prerequisite_readiness_rollup_contract(
    contract: Optional[ObjectiveAgentProviderPrerequisiteReadinessRollupContract],
) -> ObjectiveAgentProviderPrerequisiteReadinessRollupContractValidation:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    if contract is None:
        return ObjectiveAgentProviderPrerequisiteReadinessRollupContractValidation(
            version=OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_CONTRACT_VERSION,
            is_valid=False,
            blocking_flags=[
                "missing_provider_prerequisite_readiness_rollup_contract"
            ],
        )

    if contract.version != OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_CONTRACT_VERSION:
        blocking_flags.append(
            "invalid_provider_prerequisite_readiness_rollup_contract_version"
        )

    if not _clean_text(contract.contract_id):
        blocking_flags.append(
            "missing_provider_prerequisite_readiness_rollup_contract_id"
        )

    if contract.contract_kind != OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_CONTRACT_KIND:
        blocking_flags.append(
            "invalid_provider_prerequisite_readiness_rollup_contract_kind"
        )

    if contract.built:
        if contract.status not in {
            OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_CONTRACT_STATUS_PENDING,
            OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_CONTRACT_STATUS_READY,
        }:
            blocking_flags.append(
                "built_provider_readiness_rollup_contract_must_be_pending_or_ready"
            )

        required_fields = {
            "source_completion_result_id": contract.source_completion_result_id,
            "workflow_id": contract.workflow_id,
            "workflow_version": contract.workflow_version,
            "workflow_status_after_rollup": contract.workflow_status_after_rollup,
            "source_node_id": contract.source_node_id,
            "prerequisite_ref": contract.prerequisite_ref,
            "prerequisite_completion_target_ref": (
                contract.prerequisite_completion_target_ref
            ),
        }

        for field_name, field_value in required_fields.items():
            if not _clean_text(field_value):
                blocking_flags.append(
                    f"built_provider_readiness_rollup_contract_missing_{field_name}"
                )

        if contract.updated_workflow is None:
            blocking_flags.append(
                "built_provider_readiness_rollup_contract_requires_updated_workflow"
            )

        if not contract.completed_prerequisite_ids:
            blocking_flags.append(
                "built_provider_readiness_rollup_contract_requires_completed_prerequisite_ids"
            )

        if contract.workflow_status_after_rollup not in {
            OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_PENDING,
            OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_READY,
        }:
            blocking_flags.append(
                "built_provider_readiness_rollup_contract_invalid_workflow_status"
            )

    if not contract.built:
        if contract.status != OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_CONTRACT_STATUS_BLOCKED:
            blocking_flags.append(
                "blocked_provider_readiness_rollup_contract_must_have_blocked_status"
            )

    required_true_flags = {
        "defines_provider_readiness_rollup_contract": (
            contract.defines_provider_readiness_rollup_contract
        ),
        "requires_prior_exact_prerequisite_completion": (
            contract.requires_prior_exact_prerequisite_completion
        ),
        "requires_completed_provider_prerequisite_result": (
            contract.requires_completed_provider_prerequisite_result
        ),
        "requires_updated_workflow_from_completion": (
            contract.requires_updated_workflow_from_completion
        ),
        "rolls_prerequisite_readiness": contract.rolls_prerequisite_readiness,
        "readiness_rollup_only": contract.readiness_rollup_only,
        "ready_state_may_be_reached_by_prerequisite_counts": (
            contract.ready_state_may_be_reached_by_prerequisite_counts
        ),
        "uphill_answer_build_requires_later_handler": (
            contract.uphill_answer_build_requires_later_handler
        ),
        "workflow_ready_marking_requires_later_handler": (
            contract.workflow_ready_marking_requires_later_handler
        ),
    }

    for flag_name, flag_value in required_true_flags.items():
        if flag_value is not True:
            blocking_flags.append(
                f"provider_readiness_rollup_contract_requires_{flag_name}"
            )

    forbidden_true_flags = {
        "consumes_child_answers": contract.consumes_child_answers,
        "completes_child_question_prerequisites": (
            contract.completes_child_question_prerequisites
        ),
        "builds_uphill_answers": contract.builds_uphill_answers,
        "consumes_uphill_answers": contract.consumes_uphill_answers,
        "marks_workflow_ready": contract.marks_workflow_ready,
        "creates_runtime_tasks": contract.creates_runtime_tasks,
        "mutates_runtime_topology": contract.mutates_runtime_topology,
        "mutates_objective_tree_structure": contract.mutates_objective_tree_structure,
        "recursive_execution_started": contract.recursive_execution_started,
        "calls_live_provider": contract.calls_live_provider,
        "routes_or_controls_judgment": contract.routes_or_controls_judgment,
        "organic_growth_enabled": contract.organic_growth_enabled,
    }

    for flag_name, flag_value in forbidden_true_flags.items():
        if flag_value is True:
            blocking_flags.append(
                f"provider_readiness_rollup_contract_may_not_{flag_name}"
            )

    blocking_flags.extend(contract.blocking_flags)
    warning_flags.extend(contract.warning_flags)

    return ObjectiveAgentProviderPrerequisiteReadinessRollupContractValidation(
        version=OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_CONTRACT_VERSION,
        is_valid=not blocking_flags,
        contract_id=contract.contract_id,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )