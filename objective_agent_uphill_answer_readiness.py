from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from objective_agent_prerequisite_runtime import (
    OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_READY,
    OBJECTIVE_AGENT_PREREQUISITE_RUNTIME_VERSION,
    ObjectiveAgentBidirectionalGrowthWorkflowUnit,
    validate_bidirectional_growth_workflow_unit,
)


# ============================================================
# PROJECT CRANKSHAFT V5.37.1
# UPHILL ANSWER READINESS CONTRACT
# ============================================================
#
# What this module does:
# - Defines the readiness/pre-check contract for building an uphill answer.
# - Starts from a V5.23.1 bidirectional workflow that has already reached
#   ready_to_answer_uphill through prerequisite readiness rollup.
# - Confirms the workflow has the parent/source refs needed by a later
#   uphill answer build handler.
# - Enumerates the next intended runtime step type: answer_uphill.
#
# Boundary:
# - Readiness/pre-check contract only.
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


OBJECTIVE_AGENT_UPHILL_ANSWER_READINESS_VERSION = (
    "v5_37_1_uphill_answer_readiness_contract"
)

OBJECTIVE_AGENT_UPHILL_ANSWER_READINESS_KIND = (
    "objective_agent_uphill_answer_readiness_contract"
)

OBJECTIVE_AGENT_UPHILL_ANSWER_READINESS_STATUS_READY = (
    "uphill_answer_readiness_ready"
)
OBJECTIVE_AGENT_UPHILL_ANSWER_READINESS_STATUS_BLOCKED = (
    "uphill_answer_readiness_blocked"
)

OBJECTIVE_AGENT_UPHILL_ANSWER_READY_NEXT_STEP_TYPE = "answer_uphill"


@dataclass(frozen=True)
class ObjectiveAgentUphillAnswerReadinessContract:
    version: str
    ready: bool

    contract_id: str
    contract_kind: str
    status: str

    workflow_id: str = ""
    workflow_version: str = ""
    workflow_status: str = ""

    tree_id: str = ""

    source_node_id: str = ""
    source_node_label: str = ""
    source_agent_id: str = ""

    parent_question_id: str = ""
    parent_source_node_id: str = ""
    parent_source_node_label: str = ""
    parent_question_text: str = ""

    required_prerequisite_count: int = 0
    complete_prerequisite_count: int = 0
    pending_prerequisite_count: int = 0
    blocked_prerequisite_count: int = 0

    all_required_prerequisites_complete: bool = False
    ready_to_answer_uphill: bool = False

    next_runtime_step_type: str = OBJECTIVE_AGENT_UPHILL_ANSWER_READY_NEXT_STEP_TYPE
    next_expected_handler_boundary: str = "uphill_answer_build"

    # V5.37.1 intended behavior.
    defines_uphill_answer_readiness_contract: bool = True
    requires_ready_workflow: bool = True
    requires_all_required_prerequisites_complete: bool = True
    requires_parent_question_ref: bool = True
    requires_parent_source_node_ref: bool = True
    requires_source_node_ref: bool = True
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
class ObjectiveAgentUphillAnswerReadinessValidation:
    version: str
    is_valid: bool

    contract_id: str = ""

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def build_uphill_answer_readiness_contract(
    *,
    contract_id: str,
    workflow: Optional[ObjectiveAgentBidirectionalGrowthWorkflowUnit],
    metadata: Optional[dict[str, Any]] = None,
    warning_flags: Optional[list[str]] = None,
    blocking_flags: Optional[list[str]] = None,
) -> ObjectiveAgentUphillAnswerReadinessContract:
    merged_warning_flags = list(warning_flags or [])
    merged_blocking_flags = list(blocking_flags or [])

    cleaned_contract_id = _clean_text(contract_id)

    if not cleaned_contract_id:
        merged_blocking_flags.append("missing_uphill_answer_readiness_contract_id")

    if workflow is None:
        merged_blocking_flags.append("missing_bidirectional_workflow")
    else:
        workflow_validation = validate_bidirectional_growth_workflow_unit(workflow)

        merged_warning_flags.extend(
            f"workflow:{flag}"
            for flag in workflow_validation.warning_flags
        )
        merged_blocking_flags.extend(
            f"workflow:{flag}"
            for flag in workflow_validation.blocking_flags
        )

        if workflow.version != OBJECTIVE_AGENT_PREREQUISITE_RUNTIME_VERSION:
            merged_blocking_flags.append(
                "uphill_answer_readiness_requires_prerequisite_runtime_workflow"
            )

        if workflow.status != OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_READY:
            merged_blocking_flags.append("workflow_not_ready_to_answer_uphill")

        if not workflow.ready_to_answer_uphill:
            merged_blocking_flags.append("workflow_ready_to_answer_uphill_false")

        if not workflow.all_required_prerequisites_complete:
            merged_blocking_flags.append(
                "workflow_required_prerequisites_not_complete"
            )

        if workflow.pending_prerequisite_count != 0:
            merged_blocking_flags.append("workflow_has_pending_prerequisites")

        if workflow.blocked_prerequisite_count != 0:
            merged_blocking_flags.append("workflow_has_blocked_prerequisites")

        if not _clean_text(workflow.source_node_id):
            merged_blocking_flags.append("missing_workflow_source_node_id")

        if not _clean_text(workflow.source_node_label):
            merged_warning_flags.append("missing_workflow_source_node_label")

        if not _clean_text(workflow.source_agent_id):
            merged_warning_flags.append("missing_workflow_source_agent_id")

        if not _clean_text(workflow.parent_question_id):
            merged_blocking_flags.append("missing_parent_question_id")

        if not _clean_text(workflow.parent_source_node_id):
            merged_blocking_flags.append("missing_parent_source_node_id")

        if not _clean_text(workflow.parent_source_node_label):
            merged_warning_flags.append("missing_parent_source_node_label")

        if workflow.builds_uphill_answer:
            merged_blocking_flags.append(
                "source_workflow_may_not_already_build_uphill_answer"
            )

        if workflow.consumes_uphill_answer_at_parent:
            merged_blocking_flags.append(
                "source_workflow_may_not_already_consume_uphill_answer"
            )

        if workflow.mutates_runtime_topology:
            merged_blocking_flags.append(
                "source_workflow_may_not_mutate_runtime_topology"
            )

        if workflow.mutates_objective_tree:
            merged_blocking_flags.append(
                "source_workflow_may_not_mutate_objective_tree"
            )

        if workflow.creates_runtime_tasks:
            merged_blocking_flags.append("source_workflow_may_not_create_runtime_tasks")

    ready = not merged_blocking_flags

    return ObjectiveAgentUphillAnswerReadinessContract(
        version=OBJECTIVE_AGENT_UPHILL_ANSWER_READINESS_VERSION,
        ready=ready,
        contract_id=cleaned_contract_id or "uphill_answer_readiness_contract",
        contract_kind=OBJECTIVE_AGENT_UPHILL_ANSWER_READINESS_KIND,
        status=(
            OBJECTIVE_AGENT_UPHILL_ANSWER_READINESS_STATUS_READY
            if ready
            else OBJECTIVE_AGENT_UPHILL_ANSWER_READINESS_STATUS_BLOCKED
        ),
        workflow_id=_clean_text(getattr(workflow, "workflow_id", "")),
        workflow_version=_clean_text(getattr(workflow, "version", "")),
        workflow_status=_clean_text(getattr(workflow, "status", "")),
        tree_id=_clean_text(getattr(workflow, "tree_id", "")),
        source_node_id=_clean_text(getattr(workflow, "source_node_id", "")),
        source_node_label=_clean_text(getattr(workflow, "source_node_label", "")),
        source_agent_id=_clean_text(getattr(workflow, "source_agent_id", "")),
        parent_question_id=_clean_text(getattr(workflow, "parent_question_id", "")),
        parent_source_node_id=_clean_text(
            getattr(workflow, "parent_source_node_id", "")
        ),
        parent_source_node_label=_clean_text(
            getattr(workflow, "parent_source_node_label", "")
        ),
        parent_question_text=_clean_text(
            getattr(workflow, "parent_question_text", "")
        ),
        required_prerequisite_count=int(
            getattr(workflow, "required_prerequisite_count", 0) or 0
        ),
        complete_prerequisite_count=int(
            getattr(workflow, "complete_prerequisite_count", 0) or 0
        ),
        pending_prerequisite_count=int(
            getattr(workflow, "pending_prerequisite_count", 0) or 0
        ),
        blocked_prerequisite_count=int(
            getattr(workflow, "blocked_prerequisite_count", 0) or 0
        ),
        all_required_prerequisites_complete=bool(
            getattr(workflow, "all_required_prerequisites_complete", False)
        ),
        ready_to_answer_uphill=bool(
            getattr(workflow, "ready_to_answer_uphill", False)
        ),
        next_runtime_step_type=OBJECTIVE_AGENT_UPHILL_ANSWER_READY_NEXT_STEP_TYPE,
        next_expected_handler_boundary="uphill_answer_build",
        defines_uphill_answer_readiness_contract=True,
        requires_ready_workflow=True,
        requires_all_required_prerequisites_complete=True,
        requires_parent_question_ref=True,
        requires_parent_source_node_ref=True,
        requires_source_node_ref=True,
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
            "Workflow is ready for a later uphill answer build handler."
            if ready
            else "Workflow is not ready for uphill answer build."
        ),
        warning_flags=merged_warning_flags,
        blocking_flags=merged_blocking_flags,
        metadata={
            **dict(metadata or {}),
            "source_boundary": "V5.36 provider prerequisite readiness rollup",
            "next_milestone": "V5.37.2 uphill answer build status enum",
        },
    )


def validate_uphill_answer_readiness_contract(
    contract: Optional[ObjectiveAgentUphillAnswerReadinessContract],
) -> ObjectiveAgentUphillAnswerReadinessValidation:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    if contract is None:
        return ObjectiveAgentUphillAnswerReadinessValidation(
            version=OBJECTIVE_AGENT_UPHILL_ANSWER_READINESS_VERSION,
            is_valid=False,
            blocking_flags=["missing_uphill_answer_readiness_contract"],
        )

    if contract.version != OBJECTIVE_AGENT_UPHILL_ANSWER_READINESS_VERSION:
        blocking_flags.append("invalid_uphill_answer_readiness_contract_version")

    if not _clean_text(contract.contract_id):
        blocking_flags.append("missing_uphill_answer_readiness_contract_id")

    if contract.contract_kind != OBJECTIVE_AGENT_UPHILL_ANSWER_READINESS_KIND:
        blocking_flags.append("invalid_uphill_answer_readiness_contract_kind")

    if contract.ready:
        if contract.status != OBJECTIVE_AGENT_UPHILL_ANSWER_READINESS_STATUS_READY:
            blocking_flags.append(
                "ready_uphill_answer_readiness_contract_must_have_ready_status"
            )

        required_fields = {
            "workflow_id": contract.workflow_id,
            "workflow_version": contract.workflow_version,
            "source_node_id": contract.source_node_id,
            "parent_question_id": contract.parent_question_id,
            "parent_source_node_id": contract.parent_source_node_id,
        }

        for field_name, field_value in required_fields.items():
            if not _clean_text(field_value):
                blocking_flags.append(
                    f"ready_uphill_answer_readiness_missing_{field_name}"
                )

        if contract.workflow_status != OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_READY:
            blocking_flags.append(
                "ready_uphill_answer_readiness_requires_ready_workflow_status"
            )

        if not contract.ready_to_answer_uphill:
            blocking_flags.append(
                "ready_uphill_answer_readiness_requires_ready_to_answer_uphill"
            )

        if not contract.all_required_prerequisites_complete:
            blocking_flags.append(
                "ready_uphill_answer_readiness_requires_complete_prerequisites"
            )

        if contract.pending_prerequisite_count != 0:
            blocking_flags.append(
                "ready_uphill_answer_readiness_requires_no_pending_prerequisites"
            )

        if contract.blocked_prerequisite_count != 0:
            blocking_flags.append(
                "ready_uphill_answer_readiness_requires_no_blocked_prerequisites"
            )

    if not contract.ready:
        if contract.status != OBJECTIVE_AGENT_UPHILL_ANSWER_READINESS_STATUS_BLOCKED:
            blocking_flags.append(
                "blocked_uphill_answer_readiness_contract_must_have_blocked_status"
            )

    required_true_flags = {
        "defines_uphill_answer_readiness_contract": (
            contract.defines_uphill_answer_readiness_contract
        ),
        "requires_ready_workflow": contract.requires_ready_workflow,
        "requires_all_required_prerequisites_complete": (
            contract.requires_all_required_prerequisites_complete
        ),
        "requires_parent_question_ref": contract.requires_parent_question_ref,
        "requires_parent_source_node_ref": (
            contract.requires_parent_source_node_ref
        ),
        "requires_source_node_ref": contract.requires_source_node_ref,
        "build_requires_later_handler": contract.build_requires_later_handler,
        "parent_consumption_requires_later_boundary": (
            contract.parent_consumption_requires_later_boundary
        ),
    }

    for flag_name, flag_value in required_true_flags.items():
        if flag_value is not True:
            blocking_flags.append(
                f"uphill_answer_readiness_requires_{flag_name}"
            )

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
            blocking_flags.append(f"uphill_answer_readiness_may_not_{flag_name}")

    blocking_flags.extend(contract.blocking_flags)
    warning_flags.extend(contract.warning_flags)

    return ObjectiveAgentUphillAnswerReadinessValidation(
        version=OBJECTIVE_AGENT_UPHILL_ANSWER_READINESS_VERSION,
        is_valid=not blocking_flags,
        contract_id=contract.contract_id,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )