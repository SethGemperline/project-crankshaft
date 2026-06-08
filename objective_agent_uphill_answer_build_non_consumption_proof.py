from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any

from objective_agent_uphill_answer_build_executor_proof import (
    OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_EXECUTOR_PROOF_STATUS_PASSED,
    run_uphill_answer_build_executor_proof,
    validate_uphill_answer_build_executor_proof_report,
)


# ============================================================
# PROJECT CRANKSHAFT V5.37.7
# UPHILL ANSWER BUILD NON-CONSUMPTION PROOF
# ============================================================
#
# What this module does:
# - Uses the V5.37.6 one-step executor proof as its source proof.
# - Confirms the uphill answer build path can build an uphill packet.
# - Confirms the built packet is not consumed at the parent/root.
# - Confirms parent/root completion remains deferred to V5.38.
#
# Boundary:
# - Proof/report only.
# - May confirm uphill answer packet build happened.
# - Does not consume the uphill answer at the parent/root.
# - Does not mark parent/root complete.
# - Does not mark workflow ready by shortcut.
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


OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_NON_CONSUMPTION_PROOF_VERSION = (
    "v5_37_7_uphill_answer_build_non_consumption_proof"
)

OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_NON_CONSUMPTION_PROOF_KIND = (
    "objective_agent_uphill_answer_build_non_consumption_proof"
)

OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_NON_CONSUMPTION_PROOF_STATUS_PASSED = (
    "uphill_answer_build_non_consumption_proof_passed"
)
OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_NON_CONSUMPTION_PROOF_STATUS_BLOCKED = (
    "uphill_answer_build_non_consumption_proof_blocked"
)


@dataclass(frozen=True)
class ObjectiveAgentUphillAnswerBuildNonConsumptionProofReport:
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

    holder_has_build_result: bool = False
    holder_has_uphill_answer_packet: bool = False
    build_result_valid: bool = False
    build_result_status: str = ""

    answer_packet_id: str = ""
    answer_packet_kind: str = ""
    answer_direction: str = ""

    source_node_id: str = ""
    parent_source_node_id: str = ""
    parent_question_id: str = ""

    # Allowed by V5.37.
    builds_uphill_answer: bool = True
    creates_uphill_answer_packet: bool = True
    packet_only_boundary: bool = True
    uses_runtime_executor: bool = True
    proves_uphill_build_without_parent_consumption: bool = True

    # Explicit non-actions.
    consumes_uphill_answer_at_parent: bool = False
    marks_parent_or_root_complete: bool = False
    marks_workflow_ready: bool = False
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
class ObjectiveAgentUphillAnswerBuildNonConsumptionProofValidation:
    version: str
    is_valid: bool

    report_id: str = ""

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def run_uphill_answer_build_non_consumption_proof(
    *,
    report_id: str = "v5_37_7_uphill_answer_build_non_consumption_proof",
) -> ObjectiveAgentUphillAnswerBuildNonConsumptionProofReport:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    executor_proof = run_uphill_answer_build_executor_proof()
    executor_validation = validate_uphill_answer_build_executor_proof_report(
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
        OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_EXECUTOR_PROOF_STATUS_PASSED
    ):
        blocking_flags.append("non_consumption_proof_requires_passed_executor_proof")

    if not executor_proof.passed:
        blocking_flags.append("non_consumption_proof_requires_executor_proof_passed")

    if not executor_proof.builds_uphill_answer:
        blocking_flags.append("non_consumption_proof_requires_uphill_answer_build")

    if not executor_proof.creates_uphill_answer_packet:
        blocking_flags.append("non_consumption_proof_requires_uphill_answer_packet")

    if not executor_proof.packet_only_boundary:
        blocking_flags.append("non_consumption_proof_requires_packet_only_boundary")

    if not executor_proof.holder_has_build_result:
        blocking_flags.append("non_consumption_proof_requires_build_result")

    if not executor_proof.holder_has_uphill_answer_packet:
        blocking_flags.append("non_consumption_proof_requires_uphill_answer_packet_holder")

    if not executor_proof.build_result_valid:
        blocking_flags.append("non_consumption_proof_requires_valid_build_result")

    forbidden_flags = {
        "consumes_uphill_answer_at_parent": (
            executor_proof.consumes_uphill_answer_at_parent
        ),
        "marks_parent_or_root_complete": executor_proof.marks_parent_or_root_complete,
        "marks_workflow_ready": executor_proof.marks_workflow_ready,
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
                f"non_consumption_proof_boundary_breach:{flag_name}"
            )

    passed = not blocking_flags

    return ObjectiveAgentUphillAnswerBuildNonConsumptionProofReport(
        version=OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_NON_CONSUMPTION_PROOF_VERSION,
        passed=passed,
        report_id=_clean_text(report_id)
        or "uphill_answer_build_non_consumption_proof",
        report_kind=OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_NON_CONSUMPTION_PROOF_KIND,
        status=(
            OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_NON_CONSUMPTION_PROOF_STATUS_PASSED
            if passed
            else OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_NON_CONSUMPTION_PROOF_STATUS_BLOCKED
        ),
        executor_proof_passed=executor_proof.passed,
        executor_proof_status=executor_proof.status,
        execution_id=executor_proof.execution_id,
        handler_id=executor_proof.handler_id,
        result_ref=executor_proof.result_ref,
        holder_has_build_result=executor_proof.holder_has_build_result,
        holder_has_uphill_answer_packet=(
            executor_proof.holder_has_uphill_answer_packet
        ),
        build_result_valid=executor_proof.build_result_valid,
        build_result_status=executor_proof.build_result_status,
        answer_packet_id=executor_proof.answer_packet_id,
        answer_packet_kind=executor_proof.answer_packet_kind,
        answer_direction=executor_proof.answer_direction,
        source_node_id=executor_proof.source_node_id,
        parent_source_node_id=executor_proof.parent_source_node_id,
        parent_question_id=executor_proof.parent_question_id,
        builds_uphill_answer=True,
        creates_uphill_answer_packet=True,
        packet_only_boundary=True,
        uses_runtime_executor=True,
        proves_uphill_build_without_parent_consumption=True,
        consumes_uphill_answer_at_parent=False,
        marks_parent_or_root_complete=False,
        marks_workflow_ready=False,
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
            "Uphill answer packet was built without parent/root consumption."
            if passed
            else "Uphill answer build non-consumption proof was blocked."
        ),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
        metadata={
            "executor_proof_version": executor_proof.version,
            "uphill_answer_packet_id": executor_proof.answer_packet_id,
            "v5_37_boundary": (
                "uphill answer build may create a packet; parent/root "
                "consumption remains deferred"
            ),
            "next_milestone": "V5.37.8 uphill answer build trace matrix",
        },
    )


def validate_uphill_answer_build_non_consumption_proof_report(
    report: ObjectiveAgentUphillAnswerBuildNonConsumptionProofReport | None,
) -> ObjectiveAgentUphillAnswerBuildNonConsumptionProofValidation:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    if report is None:
        return ObjectiveAgentUphillAnswerBuildNonConsumptionProofValidation(
            version=(
                OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_NON_CONSUMPTION_PROOF_VERSION
            ),
            is_valid=False,
            blocking_flags=[
                "missing_uphill_answer_build_non_consumption_proof_report"
            ],
        )

    if (
        report.version
        != OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_NON_CONSUMPTION_PROOF_VERSION
    ):
        blocking_flags.append(
            "invalid_uphill_answer_build_non_consumption_proof_version"
        )

    if not _clean_text(report.report_id):
        blocking_flags.append(
            "missing_uphill_answer_build_non_consumption_proof_report_id"
        )

    if (
        report.report_kind
        != OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_NON_CONSUMPTION_PROOF_KIND
    ):
        blocking_flags.append(
            "invalid_uphill_answer_build_non_consumption_proof_kind"
        )

    if report.passed:
        if (
            report.status
            != OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_NON_CONSUMPTION_PROOF_STATUS_PASSED
        ):
            blocking_flags.append(
                "passed_non_consumption_proof_must_have_passed_status"
            )

        if not report.executor_proof_passed:
            blocking_flags.append(
                "passed_non_consumption_proof_requires_executor_proof"
            )

        if not report.holder_has_build_result:
            blocking_flags.append(
                "passed_non_consumption_proof_requires_build_result"
            )

        if not report.holder_has_uphill_answer_packet:
            blocking_flags.append(
                "passed_non_consumption_proof_requires_uphill_answer_packet"
            )

        if not report.build_result_valid:
            blocking_flags.append(
                "passed_non_consumption_proof_requires_valid_build_result"
            )

        if not _clean_text(report.answer_packet_id):
            blocking_flags.append(
                "passed_non_consumption_proof_requires_answer_packet_id"
            )

    if not report.passed:
        if (
            report.status
            != OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_NON_CONSUMPTION_PROOF_STATUS_BLOCKED
        ):
            blocking_flags.append(
                "blocked_non_consumption_proof_must_have_blocked_status"
            )

    required_true_flags = {
        "builds_uphill_answer": report.builds_uphill_answer,
        "creates_uphill_answer_packet": report.creates_uphill_answer_packet,
        "packet_only_boundary": report.packet_only_boundary,
        "uses_runtime_executor": report.uses_runtime_executor,
        "proves_uphill_build_without_parent_consumption": (
            report.proves_uphill_build_without_parent_consumption
        ),
    }

    for flag_name, flag_value in required_true_flags.items():
        if flag_value is not True:
            blocking_flags.append(
                f"non_consumption_proof_requires_{flag_name}"
            )

    forbidden_true_flags = {
        "consumes_uphill_answer_at_parent": report.consumes_uphill_answer_at_parent,
        "marks_parent_or_root_complete": report.marks_parent_or_root_complete,
        "marks_workflow_ready": report.marks_workflow_ready,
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
            blocking_flags.append(f"non_consumption_proof_may_not_{flag_name}")

    blocking_flags.extend(report.blocking_flags)
    warning_flags.extend(report.warning_flags)

    return ObjectiveAgentUphillAnswerBuildNonConsumptionProofValidation(
        version=OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_NON_CONSUMPTION_PROOF_VERSION,
        is_valid=not blocking_flags,
        report_id=report.report_id,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )