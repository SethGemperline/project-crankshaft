from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any

from objective_agent_uphill_answer_consumption_executor_proof import (
    OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_EXECUTOR_PROOF_STATUS_PASSED,
    run_uphill_answer_consumption_executor_proof,
    validate_uphill_answer_consumption_executor_proof_report,
)


# ============================================================
# PROJECT CRANKSHAFT V5.38.6
# UPHILL ANSWER CONSUMPTION NON-COMPLETION PROOF
# ============================================================
#
# What this module does:
# - Uses the V5.38.5 one-step executor proof as its source proof.
# - Confirms the uphill answer consumption path can consume an uphill packet
#   at the immediate parent boundary.
# - Confirms the parent-consumption record is created.
# - Confirms parent/root completion remains deferred.
# - Confirms workflow-ready shortcut behavior remains deferred.
#
# Boundary:
# - Proof/report only.
# - May confirm immediate-parent uphill answer consumption happened.
# - May confirm parent-consumption record creation.
# - Does not mark parent/root complete.
# - Does not mark workflow ready by shortcut.
# - Does not build a new uphill answer.
# - Does not create a new uphill answer packet.
# - Does not consume child answers.
# - Does not complete child-question prerequisites.
# - Does not roll prerequisite readiness.
# - Does not scan runtime state.
# - Does not choose next step.
# - Does not run a runtime loop.
# - Does not mutate ObjectiveAgent registry/state.
# - Does not mutate workflow.
# - Does not mutate node metadata.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not mutate ObjectiveTree structure.
# - Does not recursively execute.
# - Does not call live Ollama/provider.
# - Does not route or control Artificial Judgment.
# - Does not enable organic growth.


OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_NON_COMPLETION_PROOF_VERSION = (
    "v5_38_6_uphill_answer_consumption_non_completion_proof"
)

OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_NON_COMPLETION_PROOF_KIND = (
    "objective_agent_uphill_answer_consumption_non_completion_proof"
)

OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_NON_COMPLETION_PROOF_STATUS_PASSED = (
    "uphill_answer_consumption_non_completion_proof_passed"
)
OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_NON_COMPLETION_PROOF_STATUS_BLOCKED = (
    "uphill_answer_consumption_non_completion_proof_blocked"
)


@dataclass(frozen=True)
class ObjectiveAgentUphillAnswerConsumptionNonCompletionProofReport:
    version: str
    passed: bool

    report_id: str
    report_kind: str
    status: str

    executor_proof_passed: bool = False
    executor_proof_status: str = ""

    execution_id: str = ""
    handler_id: str = ""
    result_ref: str = ""

    holder_has_consumption_result: bool = False
    holder_has_parent_consumption_record: bool = False
    consumption_result_valid: bool = False
    consumption_result_status: str = ""

    parent_consumption_record_id: str = ""
    parent_consumption_record_kind: str = ""

    source_packet_id: str = ""
    workflow_id: str = ""
    child_source_node_id: str = ""
    immediate_parent_node_id: str = ""
    parent_question_id: str = ""
    answer_direction: str = ""

    # Allowed by V5.38.
    consumes_uphill_answer_at_parent: bool = True
    creates_parent_consumption_record: bool = True
    immediate_parent_consumption_boundary: bool = True
    uses_runtime_executor: bool = True
    proves_consumption_without_parent_completion: bool = True

    # Explicit non-actions.
    marks_parent_or_root_complete: bool = False
    marks_workflow_ready: bool = False
    builds_uphill_answer: bool = False
    creates_uphill_answer_packet: bool = False
    consumes_child_answers: bool = False
    completes_child_question_prerequisites: bool = False
    rolls_prerequisite_readiness: bool = False

    # Runtime/protected boundaries.
    scans_runtime_state: bool = False
    chooses_next_step: bool = False
    runs_loop: bool = False
    mutates_agent_registry: bool = False
    mutates_workflow: bool = False
    mutates_node_metadata: bool = False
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
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentUphillAnswerConsumptionNonCompletionProofValidation:
    version: str
    is_valid: bool

    report_id: str = ""

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def run_uphill_answer_consumption_non_completion_proof(
    *,
    report_id: str = "v5_38_6_uphill_answer_consumption_non_completion_proof",
) -> ObjectiveAgentUphillAnswerConsumptionNonCompletionProofReport:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    executor_proof = run_uphill_answer_consumption_executor_proof()
    executor_validation = validate_uphill_answer_consumption_executor_proof_report(
        executor_proof
    )

    warning_flags.extend(
        f"executor_proof:{flag}"
        for flag in executor_validation.warning_flags
    )
    blocking_flags.extend(
        f"executor_proof:{flag}"
        for flag in executor_validation.blocking_flags
    )

    if executor_proof.status != (
        OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_EXECUTOR_PROOF_STATUS_PASSED
    ):
        blocking_flags.append("non_completion_proof_requires_passed_executor_proof")

    if not executor_proof.passed:
        blocking_flags.append("non_completion_proof_requires_executor_proof_passed")

    if not executor_proof.consumes_uphill_answer_at_parent:
        blocking_flags.append(
            "non_completion_proof_requires_uphill_answer_parent_consumption"
        )

    if not executor_proof.creates_parent_consumption_record:
        blocking_flags.append(
            "non_completion_proof_requires_parent_consumption_record"
        )

    if not executor_proof.immediate_parent_consumption_boundary:
        blocking_flags.append(
            "non_completion_proof_requires_immediate_parent_consumption_boundary"
        )

    if not executor_proof.holder_has_consumption_result:
        blocking_flags.append("non_completion_proof_requires_consumption_result")

    if not executor_proof.holder_has_parent_consumption_record:
        blocking_flags.append(
            "non_completion_proof_requires_parent_consumption_record_holder"
        )

    if not executor_proof.consumption_result_valid:
        blocking_flags.append("non_completion_proof_requires_valid_consumption_result")

    forbidden_flags = {
        "marks_parent_or_root_complete": executor_proof.marks_parent_or_root_complete,
        "marks_workflow_ready": executor_proof.marks_workflow_ready,
        "builds_uphill_answer": executor_proof.builds_uphill_answer,
        "creates_uphill_answer_packet": executor_proof.creates_uphill_answer_packet,
        "consumes_child_answers": executor_proof.consumes_child_answers,
        "completes_child_question_prerequisites": (
            executor_proof.completes_child_question_prerequisites
        ),
        "rolls_prerequisite_readiness": executor_proof.rolls_prerequisite_readiness,
        "scans_runtime_state": executor_proof.scans_runtime_state,
        "chooses_next_step": executor_proof.chooses_next_step,
        "runs_loop": executor_proof.runs_loop,
        "mutates_agent_registry": executor_proof.mutates_agent_registry,
        "mutates_workflow": executor_proof.mutates_workflow,
        "mutates_node_metadata": executor_proof.mutates_node_metadata,
        "creates_runtime_tasks": executor_proof.creates_runtime_tasks,
        "mutates_runtime_topology": executor_proof.mutates_runtime_topology,
        "mutates_objective_tree_structure": (
            executor_proof.mutates_objective_tree_structure
        ),
        "recursive_execution_started": executor_proof.recursive_execution_started,
        "calls_live_provider": executor_proof.calls_live_provider,
        "routes_or_controls_judgment": executor_proof.routes_or_controls_judgment,
        "organic_growth_enabled": executor_proof.organic_growth_enabled,
    }

    for flag_name, flag_value in forbidden_flags.items():
        if flag_value:
            blocking_flags.append(
                f"non_completion_proof_boundary_breach:{flag_name}"
            )

    passed = not blocking_flags

    return ObjectiveAgentUphillAnswerConsumptionNonCompletionProofReport(
        version=OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_NON_COMPLETION_PROOF_VERSION,
        passed=passed,
        report_id=_clean_text(report_id)
        or "uphill_answer_consumption_non_completion_proof",
        report_kind=OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_NON_COMPLETION_PROOF_KIND,
        status=(
            OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_NON_COMPLETION_PROOF_STATUS_PASSED
            if passed
            else OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_NON_COMPLETION_PROOF_STATUS_BLOCKED
        ),
        executor_proof_passed=executor_proof.passed,
        executor_proof_status=executor_proof.status,
        execution_id=executor_proof.execution_id,
        handler_id=executor_proof.handler_id,
        result_ref=executor_proof.result_ref,
        holder_has_consumption_result=executor_proof.holder_has_consumption_result,
        holder_has_parent_consumption_record=(
            executor_proof.holder_has_parent_consumption_record
        ),
        consumption_result_valid=executor_proof.consumption_result_valid,
        consumption_result_status=executor_proof.consumption_result_status,
        parent_consumption_record_id=executor_proof.parent_consumption_record_id,
        parent_consumption_record_kind=executor_proof.parent_consumption_record_kind,
        source_packet_id=executor_proof.source_packet_id,
        workflow_id=executor_proof.workflow_id,
        child_source_node_id=executor_proof.child_source_node_id,
        immediate_parent_node_id=executor_proof.immediate_parent_node_id,
        parent_question_id=executor_proof.parent_question_id,
        answer_direction=executor_proof.answer_direction,
        consumes_uphill_answer_at_parent=True,
        creates_parent_consumption_record=True,
        immediate_parent_consumption_boundary=True,
        uses_runtime_executor=True,
        proves_consumption_without_parent_completion=True,
        marks_parent_or_root_complete=False,
        marks_workflow_ready=False,
        builds_uphill_answer=False,
        creates_uphill_answer_packet=False,
        consumes_child_answers=False,
        completes_child_question_prerequisites=False,
        rolls_prerequisite_readiness=False,
        scans_runtime_state=False,
        chooses_next_step=False,
        runs_loop=False,
        mutates_agent_registry=False,
        mutates_workflow=False,
        mutates_node_metadata=False,
        creates_runtime_tasks=False,
        mutates_runtime_topology=False,
        mutates_objective_tree_structure=False,
        recursive_execution_started=False,
        calls_live_provider=False,
        routes_or_controls_judgment=False,
        organic_growth_enabled=False,
        message=(
            "Uphill answer was consumed at the immediate parent boundary without "
            "parent/root completion."
            if passed
            else "Uphill answer consumption non-completion proof was blocked."
        ),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
        metadata={
            "executor_proof_version": executor_proof.version,
            "parent_consumption_record_id": (
                executor_proof.parent_consumption_record_id
            ),
            "v5_38_boundary": (
                "uphill answer consumption may create a parent-consumption "
                "record; parent/root completion remains deferred"
            ),
            "next_milestone": "V5.38.7 uphill answer consumption trace matrix",
        },
    )


def validate_uphill_answer_consumption_non_completion_proof_report(
    report: ObjectiveAgentUphillAnswerConsumptionNonCompletionProofReport | None,
) -> ObjectiveAgentUphillAnswerConsumptionNonCompletionProofValidation:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    if report is None:
        return ObjectiveAgentUphillAnswerConsumptionNonCompletionProofValidation(
            version=(
                OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_NON_COMPLETION_PROOF_VERSION
            ),
            is_valid=False,
            blocking_flags=[
                "missing_uphill_answer_consumption_non_completion_proof_report"
            ],
        )

    if (
        report.version
        != OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_NON_COMPLETION_PROOF_VERSION
    ):
        blocking_flags.append(
            "invalid_uphill_answer_consumption_non_completion_proof_version"
        )

    if not _clean_text(report.report_id):
        blocking_flags.append(
            "missing_uphill_answer_consumption_non_completion_proof_report_id"
        )

    if (
        report.report_kind
        != OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_NON_COMPLETION_PROOF_KIND
    ):
        blocking_flags.append(
            "invalid_uphill_answer_consumption_non_completion_proof_kind"
        )

    if report.passed:
        if (
            report.status
            != OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_NON_COMPLETION_PROOF_STATUS_PASSED
        ):
            blocking_flags.append(
                "passed_non_completion_proof_must_have_passed_status"
            )

        if not report.executor_proof_passed:
            blocking_flags.append(
                "passed_non_completion_proof_requires_executor_proof"
            )

        if not report.holder_has_consumption_result:
            blocking_flags.append(
                "passed_non_completion_proof_requires_consumption_result"
            )

        if not report.holder_has_parent_consumption_record:
            blocking_flags.append(
                "passed_non_completion_proof_requires_parent_consumption_record"
            )

        if not report.consumption_result_valid:
            blocking_flags.append(
                "passed_non_completion_proof_requires_valid_consumption_result"
            )

        if not _clean_text(report.parent_consumption_record_id):
            blocking_flags.append(
                "passed_non_completion_proof_requires_parent_consumption_record_id"
            )

    if not report.passed:
        if (
            report.status
            != OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_NON_COMPLETION_PROOF_STATUS_BLOCKED
        ):
            blocking_flags.append(
                "blocked_non_completion_proof_must_have_blocked_status"
            )

    required_true_flags = {
        "consumes_uphill_answer_at_parent": report.consumes_uphill_answer_at_parent,
        "creates_parent_consumption_record": report.creates_parent_consumption_record,
        "immediate_parent_consumption_boundary": (
            report.immediate_parent_consumption_boundary
        ),
        "uses_runtime_executor": report.uses_runtime_executor,
        "proves_consumption_without_parent_completion": (
            report.proves_consumption_without_parent_completion
        ),
    }

    for flag_name, flag_value in required_true_flags.items():
        if flag_value is not True:
            blocking_flags.append(
                f"non_completion_proof_requires_{flag_name}"
            )

    forbidden_true_flags = {
        "marks_parent_or_root_complete": report.marks_parent_or_root_complete,
        "marks_workflow_ready": report.marks_workflow_ready,
        "builds_uphill_answer": report.builds_uphill_answer,
        "creates_uphill_answer_packet": report.creates_uphill_answer_packet,
        "consumes_child_answers": report.consumes_child_answers,
        "completes_child_question_prerequisites": (
            report.completes_child_question_prerequisites
        ),
        "rolls_prerequisite_readiness": report.rolls_prerequisite_readiness,
        "scans_runtime_state": report.scans_runtime_state,
        "chooses_next_step": report.chooses_next_step,
        "runs_loop": report.runs_loop,
        "mutates_agent_registry": report.mutates_agent_registry,
        "mutates_workflow": report.mutates_workflow,
        "mutates_node_metadata": report.mutates_node_metadata,
        "creates_runtime_tasks": report.creates_runtime_tasks,
        "mutates_runtime_topology": report.mutates_runtime_topology,
        "mutates_objective_tree_structure": report.mutates_objective_tree_structure,
        "recursive_execution_started": report.recursive_execution_started,
        "calls_live_provider": report.calls_live_provider,
        "routes_or_controls_judgment": report.routes_or_controls_judgment,
        "organic_growth_enabled": report.organic_growth_enabled,
    }

    for flag_name, flag_value in forbidden_true_flags.items():
        if flag_value is True:
            blocking_flags.append(f"non_completion_proof_may_not_{flag_name}")

    blocking_flags.extend(report.blocking_flags)
    warning_flags.extend(report.warning_flags)

    return ObjectiveAgentUphillAnswerConsumptionNonCompletionProofValidation(
        version=OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_NON_COMPLETION_PROOF_VERSION,
        is_valid=not blocking_flags,
        report_id=report.report_id,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )