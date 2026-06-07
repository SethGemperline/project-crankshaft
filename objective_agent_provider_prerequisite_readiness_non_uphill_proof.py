from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any

from objective_agent_provider_prerequisite_readiness_rollup_executor_proof import (
    OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_EXECUTOR_PROOF_STATUS_PASSED,
    run_provider_prerequisite_readiness_rollup_executor_proof,
    validate_provider_prerequisite_readiness_rollup_executor_proof_report,
)


# ============================================================
# PROJECT CRANKSHAFT V5.36.5
# PROVIDER READINESS ROLLUP NON-UPHILL PROOF
# ============================================================
#
# What this module does:
# - Uses the V5.36.4 one-step executor proof as its source proof.
# - Confirms provider prerequisite readiness can roll up through the runtime
#   executor path.
# - Confirms the rollup does not build uphill answers, consume uphill answers,
#   mark workflow ready by shortcut, create runtime tasks, mutate topology, or
#   mutate ObjectiveTree structure.
#
# Boundary:
# - Proof/report only.
# - May confirm prerequisite readiness rollup happened.
# - May confirm workflow mutation happened.
# - Does not consume child answers.
# - Does not complete child-question prerequisites.
# - Does not build uphill answers.
# - Does not consume uphill answers.
# - Does not mark workflow ready by shortcut.
# - Does not scan runtime state.
# - Does not choose next step.
# - Does not run a runtime loop.
# - Does not mutate ObjectiveAgent registry/state.
# - Does not mutate node metadata.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not mutate ObjectiveTree structure.
# - Does not recursively execute.
# - Does not call live Ollama/provider.
# - Does not route or control Artificial Judgment.
# - Does not enable organic growth.


OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_NON_UPHILL_PROOF_VERSION = (
    "v5_36_5_provider_prerequisite_readiness_non_uphill_proof"
)

OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_NON_UPHILL_PROOF_KIND = (
    "objective_agent_provider_prerequisite_readiness_non_uphill_proof"
)

OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_NON_UPHILL_PROOF_STATUS_PASSED = (
    "provider_prerequisite_readiness_non_uphill_proof_passed"
)
OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_NON_UPHILL_PROOF_STATUS_BLOCKED = (
    "provider_prerequisite_readiness_non_uphill_proof_blocked"
)


@dataclass(frozen=True)
class ObjectiveAgentProviderPrerequisiteReadinessNonUphillProofReport:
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

    holder_has_rollup_result: bool = False
    holder_has_updated_workflow: bool = False
    holder_has_bidirectional_workflow: bool = False

    workflow_status_after_rollup: str = ""
    ready_to_answer_uphill_after_rollup: bool = False
    complete_prerequisite_count_after_rollup: int = 0
    pending_prerequisite_count_after_rollup: int = 0

    # Allowed by V5.36.
    rolls_prerequisite_readiness: bool = True
    mutates_workflow: bool = True
    uses_runtime_executor: bool = True
    proves_readiness_rollup_without_uphill: bool = True

    # Explicit non-actions.
    consumes_child_answers: bool = False
    completes_child_question_prerequisites: bool = False
    builds_uphill_answers: bool = False
    consumes_uphill_answers: bool = False
    marks_workflow_ready: bool = False

    # Runtime/executor protected boundaries.
    scans_runtime_state: bool = False
    chooses_next_step: bool = False
    runs_loop: bool = False
    mutates_agent_registry: bool = False
    mutates_leaf_registry: bool = False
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
class ObjectiveAgentProviderPrerequisiteReadinessNonUphillProofValidation:
    version: str
    is_valid: bool

    report_id: str = ""

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def run_provider_prerequisite_readiness_non_uphill_proof(
    *,
    report_id: str = "v5_36_5_provider_prerequisite_readiness_non_uphill_proof",
) -> ObjectiveAgentProviderPrerequisiteReadinessNonUphillProofReport:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    executor_proof = run_provider_prerequisite_readiness_rollup_executor_proof()
    executor_validation = (
        validate_provider_prerequisite_readiness_rollup_executor_proof_report(
            executor_proof
        )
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
        OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_EXECUTOR_PROOF_STATUS_PASSED
    ):
        blocking_flags.append("non_uphill_proof_requires_passed_executor_proof")

    if not executor_proof.passed:
        blocking_flags.append("non_uphill_proof_requires_executor_proof_passed")

    if not executor_proof.rolls_prerequisite_readiness:
        blocking_flags.append("non_uphill_proof_requires_readiness_rollup")

    if not executor_proof.mutates_workflow:
        blocking_flags.append("non_uphill_proof_requires_workflow_mutation")

    if not executor_proof.holder_has_rollup_result:
        blocking_flags.append("non_uphill_proof_requires_rollup_result")

    if not executor_proof.holder_has_updated_workflow:
        blocking_flags.append("non_uphill_proof_requires_updated_workflow")

    if not executor_proof.holder_has_bidirectional_workflow:
        blocking_flags.append("non_uphill_proof_requires_bidirectional_workflow")

    forbidden_flags = {
        "consumes_child_answers": executor_proof.consumes_child_answers,
        "completes_child_question_prerequisites": (
            executor_proof.completes_child_question_prerequisites
        ),
        "builds_uphill_answers": executor_proof.builds_uphill_answers,
        "consumes_uphill_answers": executor_proof.consumes_uphill_answers,
        "marks_workflow_ready": executor_proof.marks_workflow_ready,
        "scans_runtime_state": executor_proof.scans_runtime_state,
        "chooses_next_step": executor_proof.chooses_next_step,
        "runs_loop": executor_proof.runs_loop,
        "mutates_agent_registry": executor_proof.mutates_agent_registry,
        "mutates_leaf_registry": executor_proof.mutates_leaf_registry,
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
            blocking_flags.append(f"non_uphill_proof_boundary_breach:{flag_name}")

    passed = not blocking_flags

    return ObjectiveAgentProviderPrerequisiteReadinessNonUphillProofReport(
        version=OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_NON_UPHILL_PROOF_VERSION,
        passed=passed,
        report_id=_clean_text(report_id)
        or "provider_prerequisite_readiness_non_uphill_proof",
        report_kind=OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_NON_UPHILL_PROOF_KIND,
        status=(
            OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_NON_UPHILL_PROOF_STATUS_PASSED
            if passed
            else OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_NON_UPHILL_PROOF_STATUS_BLOCKED
        ),
        executor_proof_passed=executor_proof.passed,
        executor_proof_status=executor_proof.status,
        execution_id=executor_proof.execution_id,
        handler_id=executor_proof.handler_id,
        result_ref=executor_proof.result_ref,
        holder_has_rollup_result=executor_proof.holder_has_rollup_result,
        holder_has_updated_workflow=executor_proof.holder_has_updated_workflow,
        holder_has_bidirectional_workflow=(
            executor_proof.holder_has_bidirectional_workflow
        ),
        workflow_status_after_rollup=executor_proof.workflow_status_after_rollup,
        ready_to_answer_uphill_after_rollup=(
            executor_proof.ready_to_answer_uphill_after_rollup
        ),
        complete_prerequisite_count_after_rollup=(
            executor_proof.complete_prerequisite_count_after_rollup
        ),
        pending_prerequisite_count_after_rollup=(
            executor_proof.pending_prerequisite_count_after_rollup
        ),
        rolls_prerequisite_readiness=True,
        mutates_workflow=True,
        uses_runtime_executor=True,
        proves_readiness_rollup_without_uphill=True,
        consumes_child_answers=False,
        completes_child_question_prerequisites=False,
        builds_uphill_answers=False,
        consumes_uphill_answers=False,
        marks_workflow_ready=False,
        scans_runtime_state=False,
        chooses_next_step=False,
        runs_loop=False,
        mutates_agent_registry=False,
        mutates_leaf_registry=False,
        mutates_node_metadata=False,
        creates_runtime_tasks=False,
        mutates_runtime_topology=False,
        mutates_objective_tree_structure=False,
        recursive_execution_started=False,
        calls_live_provider=False,
        routes_or_controls_judgment=False,
        organic_growth_enabled=False,
        message=(
            "Provider prerequisite readiness rolled up without uphill answer work."
            if passed
            else "Provider prerequisite readiness non-uphill proof was blocked."
        ),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
        metadata={
            "executor_proof_version": executor_proof.version,
            "readiness_rollup_result_ref": executor_proof.result_ref,
            "next_milestone": "V5.36.6 provider readiness rollup trace matrix",
        },
    )


def validate_provider_prerequisite_readiness_non_uphill_proof_report(
    report: ObjectiveAgentProviderPrerequisiteReadinessNonUphillProofReport | None,
) -> ObjectiveAgentProviderPrerequisiteReadinessNonUphillProofValidation:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    if report is None:
        return ObjectiveAgentProviderPrerequisiteReadinessNonUphillProofValidation(
            version=OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_NON_UPHILL_PROOF_VERSION,
            is_valid=False,
            blocking_flags=[
                "missing_provider_prerequisite_readiness_non_uphill_proof_report"
            ],
        )

    if report.version != OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_NON_UPHILL_PROOF_VERSION:
        blocking_flags.append(
            "invalid_provider_prerequisite_readiness_non_uphill_proof_version"
        )

    if not _clean_text(report.report_id):
        blocking_flags.append(
            "missing_provider_prerequisite_readiness_non_uphill_proof_report_id"
        )

    if report.report_kind != OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_NON_UPHILL_PROOF_KIND:
        blocking_flags.append(
            "invalid_provider_prerequisite_readiness_non_uphill_proof_kind"
        )

    if report.passed:
        if report.status != OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_NON_UPHILL_PROOF_STATUS_PASSED:
            blocking_flags.append(
                "passed_non_uphill_proof_must_have_passed_status"
            )

        if not report.executor_proof_passed:
            blocking_flags.append("passed_non_uphill_proof_requires_executor_proof")

        if not report.holder_has_rollup_result:
            blocking_flags.append("passed_non_uphill_proof_requires_rollup_result")

        if not report.holder_has_updated_workflow:
            blocking_flags.append("passed_non_uphill_proof_requires_updated_workflow")

        if not report.holder_has_bidirectional_workflow:
            blocking_flags.append(
                "passed_non_uphill_proof_requires_bidirectional_workflow"
            )

    if not report.passed:
        if report.status != OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_NON_UPHILL_PROOF_STATUS_BLOCKED:
            blocking_flags.append(
                "blocked_non_uphill_proof_must_have_blocked_status"
            )

    required_true_flags = {
        "rolls_prerequisite_readiness": report.rolls_prerequisite_readiness,
        "mutates_workflow": report.mutates_workflow,
        "uses_runtime_executor": report.uses_runtime_executor,
        "proves_readiness_rollup_without_uphill": (
            report.proves_readiness_rollup_without_uphill
        ),
    }

    for flag_name, flag_value in required_true_flags.items():
        if flag_value is not True:
            blocking_flags.append(f"non_uphill_proof_requires_{flag_name}")

    forbidden_true_flags = {
        "consumes_child_answers": report.consumes_child_answers,
        "completes_child_question_prerequisites": (
            report.completes_child_question_prerequisites
        ),
        "builds_uphill_answers": report.builds_uphill_answers,
        "consumes_uphill_answers": report.consumes_uphill_answers,
        "marks_workflow_ready": report.marks_workflow_ready,
        "scans_runtime_state": report.scans_runtime_state,
        "chooses_next_step": report.chooses_next_step,
        "runs_loop": report.runs_loop,
        "mutates_agent_registry": report.mutates_agent_registry,
        "mutates_leaf_registry": report.mutates_leaf_registry,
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
            blocking_flags.append(f"non_uphill_proof_may_not_{flag_name}")

    blocking_flags.extend(report.blocking_flags)
    warning_flags.extend(report.warning_flags)

    return ObjectiveAgentProviderPrerequisiteReadinessNonUphillProofValidation(
        version=OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_NON_UPHILL_PROOF_VERSION,
        is_valid=not blocking_flags,
        report_id=report.report_id,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )