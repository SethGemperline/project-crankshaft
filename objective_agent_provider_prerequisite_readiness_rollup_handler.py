from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from objective_agent_prerequisite_runtime import (
    OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_PENDING,
    OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_READY,
    ObjectiveAgentBidirectionalGrowthWorkflowUnit,
    validate_bidirectional_growth_workflow_unit,
)
from objective_agent_provider_prerequisite_readiness_rollup_contract import (
    OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_CONTRACT_STATUS_PENDING,
    OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_CONTRACT_STATUS_READY,
    OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_CONTRACT_VERSION,
    ObjectiveAgentProviderPrerequisiteReadinessRollupContract,
    validate_provider_prerequisite_readiness_rollup_contract,
)
from objective_agent_runtime_executor import (
    ObjectiveAgentRuntimeStepHandler,
    make_runtime_step_handler_result,
)


# ============================================================
# PROJECT CRANKSHAFT V5.36.2
# PROVIDER PREREQUISITE READINESS ROLLUP HANDLER
# ============================================================
#
# What this module does:
# - Reads a V5.36.1 provider prerequisite readiness rollup contract.
# - Stores the contract's rolled workflow into safe holder keys.
# - Returns an executor-compatible runtime handler result.
# - Allows workflow readiness rollup mutation only.
#
# Boundary:
# - Readiness rollup handler only.
# - May mutate/store workflow readiness state.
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


OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_HANDLER_VERSION = (
    "v5_36_2_provider_prerequisite_readiness_rollup_handler"
)

OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_HANDLER_ID = (
    "v5_36_2_provider_prerequisite_readiness_rollup_handler"
)

OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_RESULT_KIND = (
    "objective_agent_provider_prerequisite_readiness_rollup_result"
)

OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_STATUS_ROLLED_UP = (
    "provider_prerequisite_readiness_rolled_up"
)
OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_STATUS_BLOCKED = (
    "provider_prerequisite_readiness_rollup_blocked"
)

DEFAULT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_CONTRACT_HOLDER_KEY = (
    "provider_prerequisite_readiness_rollup_contract"
)
DEFAULT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_RESULT_HOLDER_KEY = (
    "provider_prerequisite_readiness_rollup_result"
)
DEFAULT_PROVIDER_UPDATED_WORKFLOW_HOLDER_KEY = "provider_updated_workflow"
DEFAULT_BIDIRECTIONAL_WORKFLOW_HOLDER_KEY = "bidirectional_workflow"


@dataclass(frozen=True)
class ObjectiveAgentProviderPrerequisiteReadinessRollupHandlerResult:
    version: str
    rolled_up: bool

    result_id: str
    result_kind: str
    status: str

    handler_id: str = OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_HANDLER_ID

    source_contract_id: str = ""
    source_contract_status: str = ""

    workflow_id: str = ""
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
    complete_prerequisite_count_after_rollup: int = 0
    pending_prerequisite_count_after_rollup: int = 0
    blocked_prerequisite_count_after_rollup: int = 0

    ready_to_answer_uphill_after_rollup: bool = False
    all_required_prerequisites_complete_after_rollup: bool = False

    updated_workflow: Optional[ObjectiveAgentBidirectionalGrowthWorkflowUnit] = None

    # V5.36.2 intended mutation.
    rolls_prerequisite_readiness: bool = True
    stores_updated_workflow_in_holder: bool = True
    uses_v5_36_1_rollup_contract: bool = True
    readiness_rollup_only: bool = True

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
class ObjectiveAgentProviderPrerequisiteReadinessRollupHandlerValidation:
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
    contract: Optional[ObjectiveAgentProviderPrerequisiteReadinessRollupContract] = None,
    message: str,
    warning_flags: Optional[list[str]] = None,
    blocking_flags: Optional[list[str]] = None,
) -> ObjectiveAgentProviderPrerequisiteReadinessRollupHandlerResult:
    return ObjectiveAgentProviderPrerequisiteReadinessRollupHandlerResult(
        version=OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_HANDLER_VERSION,
        rolled_up=False,
        result_id=_clean_text(result_id)
        or "provider_prerequisite_readiness_rollup_result",
        result_kind=OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_RESULT_KIND,
        status=OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_STATUS_BLOCKED,
        source_contract_id=(
            _clean_text(getattr(contract, "contract_id", ""))
            if contract is not None
            else ""
        ),
        source_contract_status=(
            _clean_text(getattr(contract, "status", ""))
            if contract is not None
            else ""
        ),
        workflow_id=(
            _clean_text(getattr(contract, "workflow_id", ""))
            if contract is not None
            else ""
        ),
        workflow_status_before_rollup=(
            _clean_text(getattr(contract, "workflow_status_before_rollup", ""))
            if contract is not None
            else ""
        ),
        workflow_status_after_rollup=(
            _clean_text(getattr(contract, "workflow_status_after_rollup", ""))
            if contract is not None
            else ""
        ),
        packet_id=(
            _clean_text(getattr(contract, "packet_id", ""))
            if contract is not None
            else ""
        ),
        question_id=(
            _clean_text(getattr(contract, "question_id", ""))
            if contract is not None
            else ""
        ),
        question_ref=(
            _clean_text(getattr(contract, "question_ref", ""))
            if contract is not None
            else ""
        ),
        prerequisite_ref=(
            _clean_text(getattr(contract, "prerequisite_ref", ""))
            if contract is not None
            else ""
        ),
        prerequisite_completion_target_ref=(
            _clean_text(getattr(contract, "prerequisite_completion_target_ref", ""))
            if contract is not None
            else ""
        ),
        completed_prerequisite_ids=(
            list(getattr(contract, "completed_prerequisite_ids", []) or [])
            if contract is not None
            else []
        ),
        rolls_prerequisite_readiness=False,
        stores_updated_workflow_in_holder=False,
        uses_v5_36_1_rollup_contract=False,
        readiness_rollup_only=False,
        message=message,
        warning_flags=list(warning_flags or []),
        blocking_flags=list(blocking_flags or []),
    )


def roll_provider_prerequisite_readiness_from_contract(
    *,
    contract: Optional[ObjectiveAgentProviderPrerequisiteReadinessRollupContract],
    result_id: str = "v5_36_2_provider_prerequisite_readiness_rollup_result",
) -> ObjectiveAgentProviderPrerequisiteReadinessRollupHandlerResult:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    contract_validation = validate_provider_prerequisite_readiness_rollup_contract(
        contract
    )

    warning_flags.extend(
        f"provider_readiness_rollup_contract:{flag}"
        for flag in contract_validation.warning_flags
    )
    blocking_flags.extend(
        f"provider_readiness_rollup_contract:{flag}"
        for flag in contract_validation.blocking_flags
    )

    if contract is None:
        blocking_flags.append("missing_provider_prerequisite_readiness_rollup_contract")
        return _blocked_result(
            result_id=result_id,
            contract=contract,
            message="Provider prerequisite readiness rollup was blocked before workflow update.",
            warning_flags=warning_flags,
            blocking_flags=blocking_flags,
        )

    if contract.version != OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_CONTRACT_VERSION:
        blocking_flags.append(
            "provider_readiness_rollup_handler_requires_v5_36_1_contract"
        )

    if contract.status not in {
        OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_CONTRACT_STATUS_PENDING,
        OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_CONTRACT_STATUS_READY,
    }:
        blocking_flags.append(
            "provider_readiness_rollup_handler_requires_pending_or_ready_contract"
        )

    if not contract.built:
        blocking_flags.append("provider_readiness_rollup_handler_requires_built_contract")

    if contract.updated_workflow is None:
        blocking_flags.append("provider_readiness_rollup_handler_requires_updated_workflow")

    if contract.builds_uphill_answers:
        blocking_flags.append("provider_readiness_rollup_handler_may_not_build_uphill")

    if contract.consumes_uphill_answers:
        blocking_flags.append("provider_readiness_rollup_handler_may_not_consume_uphill")

    if contract.marks_workflow_ready:
        blocking_flags.append("provider_readiness_rollup_handler_may_not_mark_workflow_ready")

    if blocking_flags:
        return _blocked_result(
            result_id=result_id,
            contract=contract,
            message="Provider prerequisite readiness rollup was blocked before workflow update.",
            warning_flags=warning_flags,
            blocking_flags=blocking_flags,
        )

    assert contract.updated_workflow is not None

    workflow_validation = validate_bidirectional_growth_workflow_unit(
        contract.updated_workflow
    )
    warning_flags.extend(
        f"updated_workflow:{flag}"
        for flag in workflow_validation.warning_flags
    )
    blocking_flags.extend(
        f"updated_workflow:{flag}"
        for flag in workflow_validation.blocking_flags
    )

    workflow_status_after = contract.updated_workflow.status

    if workflow_status_after not in {
        OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_PENDING,
        OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_READY,
    }:
        blocking_flags.append(
            "provider_readiness_rollup_handler_invalid_workflow_status_after"
        )

    rolled_up = bool(not blocking_flags and workflow_validation.is_valid)

    return ObjectiveAgentProviderPrerequisiteReadinessRollupHandlerResult(
        version=OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_HANDLER_VERSION,
        rolled_up=rolled_up,
        result_id=_clean_text(result_id)
        or "provider_prerequisite_readiness_rollup_result",
        result_kind=OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_RESULT_KIND,
        status=(
            OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_STATUS_ROLLED_UP
            if rolled_up
            else OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_STATUS_BLOCKED
        ),
        source_contract_id=contract.contract_id,
        source_contract_status=contract.status,
        workflow_id=contract.workflow_id,
        workflow_status_before_rollup=contract.workflow_status_before_rollup,
        workflow_status_after_rollup=contract.workflow_status_after_rollup,
        source_node_id=contract.source_node_id,
        source_node_label=contract.source_node_label,
        packet_id=contract.packet_id,
        question_id=contract.question_id,
        question_ref=contract.question_ref,
        prerequisite_ref=contract.prerequisite_ref,
        prerequisite_completion_target_ref=contract.prerequisite_completion_target_ref,
        completed_prerequisite_ids=list(contract.completed_prerequisite_ids),
        required_prerequisite_count=contract.required_prerequisite_count,
        complete_prerequisite_count_after_rollup=(
            contract.complete_prerequisite_count_after_rollup
        ),
        pending_prerequisite_count_after_rollup=(
            contract.pending_prerequisite_count_after_rollup
        ),
        blocked_prerequisite_count_after_rollup=(
            contract.blocked_prerequisite_count_after_rollup
        ),
        ready_to_answer_uphill_after_rollup=(
            contract.ready_to_answer_uphill_after_rollup
        ),
        all_required_prerequisites_complete_after_rollup=(
            contract.all_required_prerequisites_complete_after_rollup
        ),
        updated_workflow=contract.updated_workflow,
        rolls_prerequisite_readiness=True,
        stores_updated_workflow_in_holder=True,
        uses_v5_36_1_rollup_contract=True,
        readiness_rollup_only=True,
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
            "Provider prerequisite readiness was rolled up without building uphill answers."
            if rolled_up
            else "Provider prerequisite readiness rollup did not complete."
        ),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
        metadata={
            "source_contract_id": contract.contract_id,
            "workflow_id": contract.workflow_id,
            "workflow_status_after_rollup": contract.workflow_status_after_rollup,
            "ready_to_answer_uphill_after_rollup": (
                contract.ready_to_answer_uphill_after_rollup
            ),
            "rolls_prerequisite_readiness": True,
            "consumes_child_answers": False,
            "completes_child_question_prerequisites": False,
            "builds_uphill_answers": False,
            "consumes_uphill_answers": False,
            "marks_workflow_ready": False,
            "next_milestone": "V5.36.3 provider readiness rollup registry adapter",
        },
    )


def validate_provider_prerequisite_readiness_rollup_handler_result(
    result: Optional[ObjectiveAgentProviderPrerequisiteReadinessRollupHandlerResult],
) -> ObjectiveAgentProviderPrerequisiteReadinessRollupHandlerValidation:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    if result is None:
        return ObjectiveAgentProviderPrerequisiteReadinessRollupHandlerValidation(
            version=OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_HANDLER_VERSION,
            is_valid=False,
            blocking_flags=[
                "missing_provider_prerequisite_readiness_rollup_handler_result"
            ],
        )

    if result.version != OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_HANDLER_VERSION:
        blocking_flags.append(
            "invalid_provider_prerequisite_readiness_rollup_handler_result_version"
        )

    if not _clean_text(result.result_id):
        blocking_flags.append(
            "missing_provider_prerequisite_readiness_rollup_handler_result_id"
        )

    if result.result_kind != OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_RESULT_KIND:
        blocking_flags.append(
            "invalid_provider_prerequisite_readiness_rollup_handler_result_kind"
        )

    if result.rolled_up:
        if result.status != OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_STATUS_ROLLED_UP:
            blocking_flags.append("rolled_up_provider_readiness_must_have_rolled_up_status")

        required_fields = {
            "source_contract_id": result.source_contract_id,
            "workflow_id": result.workflow_id,
            "workflow_status_after_rollup": result.workflow_status_after_rollup,
            "source_node_id": result.source_node_id,
            "prerequisite_ref": result.prerequisite_ref,
            "prerequisite_completion_target_ref": (
                result.prerequisite_completion_target_ref
            ),
        }

        for field_name, field_value in required_fields.items():
            if not _clean_text(field_value):
                blocking_flags.append(
                    f"rolled_up_provider_readiness_missing_{field_name}"
                )

        if result.updated_workflow is None:
            blocking_flags.append("rolled_up_provider_readiness_requires_updated_workflow")

        if result.workflow_status_after_rollup not in {
            OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_PENDING,
            OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_READY,
        }:
            blocking_flags.append("rolled_up_provider_readiness_invalid_workflow_status")

    if not result.rolled_up:
        if result.status != OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_STATUS_BLOCKED:
            blocking_flags.append("blocked_provider_readiness_rollup_must_have_blocked_status")

    required_true_flags = {
        "readiness_rollup_only": result.readiness_rollup_only,
    }

    if result.rolled_up:
        required_true_flags["rolls_prerequisite_readiness"] = (
            result.rolls_prerequisite_readiness
        )
        required_true_flags["stores_updated_workflow_in_holder"] = (
            result.stores_updated_workflow_in_holder
        )
        required_true_flags["uses_v5_36_1_rollup_contract"] = (
            result.uses_v5_36_1_rollup_contract
        )

    for flag_name, flag_value in required_true_flags.items():
        if flag_value is not True:
            blocking_flags.append(
                f"provider_readiness_rollup_handler_requires_{flag_name}"
            )

    forbidden_true_flags = {
        "consumes_child_answers": result.consumes_child_answers,
        "completes_child_question_prerequisites": (
            result.completes_child_question_prerequisites
        ),
        "builds_uphill_answers": result.builds_uphill_answers,
        "consumes_uphill_answers": result.consumes_uphill_answers,
        "marks_workflow_ready": result.marks_workflow_ready,
        "creates_runtime_tasks": result.creates_runtime_tasks,
        "mutates_runtime_topology": result.mutates_runtime_topology,
        "mutates_objective_tree_structure": result.mutates_objective_tree_structure,
        "recursive_execution_started": result.recursive_execution_started,
        "calls_live_provider": result.calls_live_provider,
        "routes_or_controls_judgment": result.routes_or_controls_judgment,
        "organic_growth_enabled": result.organic_growth_enabled,
    }

    for flag_name, flag_value in forbidden_true_flags.items():
        if flag_value is True:
            blocking_flags.append(
                f"provider_readiness_rollup_handler_may_not_{flag_name}"
            )

    blocking_flags.extend(result.blocking_flags)
    warning_flags.extend(result.warning_flags)

    return ObjectiveAgentProviderPrerequisiteReadinessRollupHandlerValidation(
        version=OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_HANDLER_VERSION,
        is_valid=not blocking_flags,
        result_id=result.result_id,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )


def make_provider_prerequisite_readiness_rollup_handler(
    *,
    holder: dict[str, Any],
    handler_id: str = OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_HANDLER_ID,
    contract_holder_key: str = (
        DEFAULT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_CONTRACT_HOLDER_KEY
    ),
    result_holder_key: str = (
        DEFAULT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_RESULT_HOLDER_KEY
    ),
    updated_workflow_holder_key: str = DEFAULT_PROVIDER_UPDATED_WORKFLOW_HOLDER_KEY,
    workflow_holder_key: str = DEFAULT_BIDIRECTIONAL_WORKFLOW_HOLDER_KEY,
) -> ObjectiveAgentRuntimeStepHandler:
    def _handler(step):
        contract = holder.get(contract_holder_key)

        result = roll_provider_prerequisite_readiness_from_contract(
            contract=contract,
            result_id=f"provider_readiness_rollup_{getattr(step, 'step_id', '')}",
        )

        holder[result_holder_key] = result

        if result.updated_workflow is not None:
            holder[updated_workflow_holder_key] = result.updated_workflow
            holder[workflow_holder_key] = result.updated_workflow

        validation = validate_provider_prerequisite_readiness_rollup_handler_result(
            result
        )

        return make_runtime_step_handler_result(
            handler_id=handler_id,
            succeeded=validation.is_valid,
            result_ref=result.result_id,
            result_summary=result.message,
            mutated_agent_registry=False,
            mutated_workflow=result.rolled_up,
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
                "handler_version": (
                    OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_HANDLER_VERSION
                ),
                "rolls_prerequisite_readiness": (
                    result.rolls_prerequisite_readiness
                ),
                "consumes_child_answers": result.consumes_child_answers,
                "completes_child_question_prerequisites": (
                    result.completes_child_question_prerequisites
                ),
                "builds_uphill_answers": result.builds_uphill_answers,
                "consumes_uphill_answers": result.consumes_uphill_answers,
                "marks_workflow_ready": result.marks_workflow_ready,
                "workflow_status_after_rollup": result.workflow_status_after_rollup,
                "ready_to_answer_uphill_after_rollup": (
                    result.ready_to_answer_uphill_after_rollup
                ),
            },
        )

    return _handler