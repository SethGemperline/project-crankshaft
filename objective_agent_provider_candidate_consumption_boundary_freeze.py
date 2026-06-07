from __future__ import annotations

from dataclasses import asdict, dataclass, field, replace
from typing import Any

from objective_agent_answer_shaped_artifact import (
    OBJECTIVE_AGENT_ANSWER_SHAPED_ARTIFACT_STATUS_BLOCKED,
    OBJECTIVE_AGENT_ANSWER_SHAPED_ARTIFACT_STATUS_NORMALIZED,
    build_answer_shaped_artifact,
    validate_answer_shaped_artifact,
)
from objective_agent_provider_candidate_consumption_non_completion_proof import (
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_NON_COMPLETION_PROOF_STATUS_PASSED,
    run_provider_candidate_consumption_non_completion_proof,
    validate_provider_candidate_consumption_non_completion_proof_report,
    make_provider_candidate_consumption_non_completion_visible_material_fixture,
)
from objective_agent_provider_candidate_consumption_trace_matrix import (
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_TRACE_MATRIX_STATUS_PASSED,
    build_provider_candidate_consumption_trace_matrix,
    validate_provider_candidate_consumption_trace_matrix,
)
from objective_agent_provider_candidate_rejection import (
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REJECTION_STATUS_REJECTED,
    build_provider_candidate_rejection_record,
    validate_provider_candidate_rejection_record,
)


# ============================================================
# PROJECT CRANKSHAFT V5.33.7
# PROVIDER CANDIDATE CONSUMPTION BOUNDARY FREEZE
# ============================================================
#
# What this module does:
# - Freezes the V5.33 provider candidate consumption boundary.
# - Proves runtime-visible provider candidate material may become:
#   1. a normalized answer-shaped artifact, or
#   2. a traceable rejection record when normalization fails.
# - Proves V5.33 still cannot create child-answer packets, consume child
#   answers, complete prerequisites, roll readiness, mark workflow ready,
#   mutate trusted runtime state, or perform organic growth.
#
# Boundary:
# - Freeze/report only.
# - Does not create child-answer packets.
# - Does not consume child answers.
# - Does not complete child-question prerequisites.
# - Does not roll prerequisite readiness.
# - Does not build or consume uphill answers.
# - Does not mark workflow ready.
# - Does not mutate ObjectiveAgent registry/state.
# - Does not mutate workflow or node metadata.
# - Does not mutate ObjectiveTree structure.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not recursively execute.
# - Does not call live Ollama/provider.
# - Does not route or control Artificial Judgment.
# - Does not enable organic growth.


OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_BOUNDARY_FREEZE_VERSION = (
    "v5_33_7_provider_candidate_consumption_boundary_freeze"
)

OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_BOUNDARY_FREEZE_KIND = (
    "objective_agent_provider_candidate_consumption_boundary_freeze"
)

OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_BOUNDARY_FREEZE_STATUS_PASSED = (
    "provider_candidate_consumption_boundary_freeze_passed"
)
OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_BOUNDARY_FREEZE_STATUS_BLOCKED = (
    "provider_candidate_consumption_boundary_freeze_blocked"
)


@dataclass(frozen=True)
class ObjectiveAgentProviderCandidateConsumptionBoundaryFreezeReport:
    version: str
    passed: bool

    report_id: str
    report_kind: str
    status: str

    non_completion_proof_passed: bool = False
    trace_matrix_passed: bool = False

    success_artifact_valid: bool = False
    success_artifact_status: str = ""
    rejection_record_valid: bool = False
    rejection_record_status: str = ""
    rejection_failure_class: str = ""

    visible_material_may_be_normalized: bool = True
    failed_normalization_produces_rejection_record: bool = True
    failed_normalization_not_silent: bool = True
    rejection_visible_to_readiness: bool = True

    # Explicit non-actions.
    creates_child_answer_packet: bool = False
    consumes_child_answers: bool = False
    completes_child_question_prerequisites: bool = False
    rolls_prerequisite_readiness: bool = False
    builds_uphill_answers: bool = False
    consumes_uphill_answers: bool = False
    marks_workflow_ready: bool = False

    # Protected boundaries.
    accepts_provider_output_as_trusted_state: bool = False
    mutates_trusted_state: bool = False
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
class ObjectiveAgentProviderCandidateConsumptionBoundaryFreezeValidation:
    version: str
    is_valid: bool

    report_id: str = ""

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _make_success_artifact():
    visible = make_provider_candidate_consumption_non_completion_visible_material_fixture(
        visible_material_id="v5_33_7_success_visible_provider_candidate"
    )

    return build_answer_shaped_artifact(
        artifact_id="v5_33_7_success_answer_shaped_artifact",
        visible_material=visible,
    )


def _make_rejection_record():
    malformed_visible = replace(
        make_provider_candidate_consumption_non_completion_visible_material_fixture(
            visible_material_id="v5_33_7_malformed_visible_provider_candidate"
        ),
        provider_text_preview="",
    )

    blocked_artifact = build_answer_shaped_artifact(
        artifact_id="v5_33_7_blocked_answer_shaped_artifact",
        visible_material=malformed_visible,
    )

    return build_provider_candidate_rejection_record(
        rejection_id="v5_33_7_normalization_rejection_record",
        artifact=blocked_artifact,
    )


def run_provider_candidate_consumption_boundary_freeze(
    *,
    report_id: str = "v5_33_7_provider_candidate_consumption_boundary_freeze",
) -> ObjectiveAgentProviderCandidateConsumptionBoundaryFreezeReport:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    non_completion_proof = run_provider_candidate_consumption_non_completion_proof()
    non_completion_validation = (
        validate_provider_candidate_consumption_non_completion_proof_report(
            non_completion_proof
        )
    )

    trace_matrix = build_provider_candidate_consumption_trace_matrix()
    trace_matrix_validation = validate_provider_candidate_consumption_trace_matrix(
        trace_matrix
    )

    success_artifact = _make_success_artifact()
    success_artifact_validation = validate_answer_shaped_artifact(success_artifact)

    rejection_record = _make_rejection_record()
    rejection_record_validation = validate_provider_candidate_rejection_record(
        rejection_record
    )

    warning_flags.extend(
        f"non_completion_proof:{flag}"
        for flag in non_completion_validation.warning_flags
    )
    warning_flags.extend(
        f"trace_matrix:{flag}"
        for flag in trace_matrix_validation.warning_flags
    )
    warning_flags.extend(
        f"success_artifact:{flag}"
        for flag in success_artifact_validation.warning_flags
    )
    warning_flags.extend(
        f"rejection_record:{flag}"
        for flag in rejection_record_validation.warning_flags
    )

    blocking_flags.extend(
        f"non_completion_proof:{flag}"
        for flag in non_completion_validation.blocking_flags
    )
    blocking_flags.extend(
        f"trace_matrix:{flag}"
        for flag in trace_matrix_validation.blocking_flags
    )
    blocking_flags.extend(
        f"success_artifact:{flag}"
        for flag in success_artifact_validation.blocking_flags
    )
    blocking_flags.extend(
        f"rejection_record:{flag}"
        for flag in rejection_record_validation.blocking_flags
    )

    if non_completion_proof.status != (
        OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_NON_COMPLETION_PROOF_STATUS_PASSED
    ):
        blocking_flags.append("v5_33_7_requires_passed_non_completion_proof")

    if trace_matrix.status != OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_TRACE_MATRIX_STATUS_PASSED:
        blocking_flags.append("v5_33_7_requires_passed_trace_matrix")

    if success_artifact.status != OBJECTIVE_AGENT_ANSWER_SHAPED_ARTIFACT_STATUS_NORMALIZED:
        blocking_flags.append("v5_33_7_requires_normalized_success_artifact")

    if rejection_record.status != OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REJECTION_STATUS_REJECTED:
        blocking_flags.append("v5_33_7_requires_rejected_normalization_record")

    if not rejection_record.failed_normalization_not_silent:
        blocking_flags.append("v5_33_7_rejection_must_not_be_silent")

    if not rejection_record.readiness_visible_blocked_state:
        blocking_flags.append("v5_33_7_rejection_must_be_visible_to_readiness")

    forbidden_boundary_flags = {
        "creates_child_answer_packet": (
            non_completion_proof.creates_child_answer_packet
            or trace_matrix.all_records_preserve_non_completion_boundary is not True
            or rejection_record.creates_child_answer_packet
        ),
        "consumes_child_answers": (
            non_completion_proof.consumes_child_answers
            or rejection_record.consumes_child_answers
        ),
        "completes_child_question_prerequisites": (
            non_completion_proof.completes_child_question_prerequisites
            or rejection_record.completes_child_question_prerequisites
        ),
        "rolls_prerequisite_readiness": (
            non_completion_proof.rolls_prerequisite_readiness
            or rejection_record.rolls_prerequisite_readiness
        ),
        "marks_workflow_ready": (
            non_completion_proof.marks_workflow_ready
            or rejection_record.marks_workflow_ready
        ),
        "mutates_trusted_state": (
            non_completion_proof.mutates_trusted_state
            or rejection_record.mutates_trusted_state
        ),
        "mutates_objective_tree_structure": (
            non_completion_proof.mutates_objective_tree_structure
            or rejection_record.mutates_objective_tree_structure
        ),
        "creates_runtime_tasks": (
            non_completion_proof.creates_runtime_tasks
            or rejection_record.creates_runtime_tasks
        ),
        "mutates_runtime_topology": (
            non_completion_proof.mutates_runtime_topology
            or rejection_record.mutates_runtime_topology
        ),
        "calls_live_provider": (
            non_completion_proof.calls_live_provider
            or rejection_record.calls_live_provider
        ),
        "routes_or_controls_judgment": (
            non_completion_proof.routes_or_controls_judgment
            or rejection_record.routes_or_controls_judgment
        ),
        "organic_growth_enabled": (
            non_completion_proof.organic_growth_enabled
            or rejection_record.organic_growth_enabled
        ),
    }

    for flag_name, flag_value in forbidden_boundary_flags.items():
        if flag_value:
            blocking_flags.append(f"v5_33_7_boundary_breach:{flag_name}")

    passed = not blocking_flags

    return ObjectiveAgentProviderCandidateConsumptionBoundaryFreezeReport(
        version=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_BOUNDARY_FREEZE_VERSION,
        passed=passed,
        report_id=_clean_text(report_id)
        or "provider_candidate_consumption_boundary_freeze",
        report_kind=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_BOUNDARY_FREEZE_KIND,
        status=(
            OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_BOUNDARY_FREEZE_STATUS_PASSED
            if passed
            else OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_BOUNDARY_FREEZE_STATUS_BLOCKED
        ),
        non_completion_proof_passed=non_completion_proof.passed,
        trace_matrix_passed=trace_matrix.passed,
        success_artifact_valid=success_artifact_validation.is_valid,
        success_artifact_status=success_artifact.status,
        rejection_record_valid=rejection_record_validation.is_valid,
        rejection_record_status=rejection_record.status,
        rejection_failure_class=rejection_record.failure_class,
        visible_material_may_be_normalized=True,
        failed_normalization_produces_rejection_record=True,
        failed_normalization_not_silent=True,
        rejection_visible_to_readiness=True,
        creates_child_answer_packet=False,
        consumes_child_answers=False,
        completes_child_question_prerequisites=False,
        rolls_prerequisite_readiness=False,
        builds_uphill_answers=False,
        consumes_uphill_answers=False,
        marks_workflow_ready=False,
        accepts_provider_output_as_trusted_state=False,
        mutates_trusted_state=False,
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
            "V5.33 provider candidate consumption boundary freeze passed."
            if passed
            else "V5.33 provider candidate consumption boundary freeze was blocked."
        ),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
        metadata={
            "v5_33_success_path": (
                "runtime-visible provider material -> normalized answer-shaped artifact"
            ),
            "v5_33_failure_path": (
                "runtime-visible provider material -> blocked artifact -> rejection record"
            ),
            "next_milestone": "V5.34 artifact to child-answer packet",
        },
    )


def validate_provider_candidate_consumption_boundary_freeze_report(
    report: ObjectiveAgentProviderCandidateConsumptionBoundaryFreezeReport | None,
) -> ObjectiveAgentProviderCandidateConsumptionBoundaryFreezeValidation:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    if report is None:
        return ObjectiveAgentProviderCandidateConsumptionBoundaryFreezeValidation(
            version=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_BOUNDARY_FREEZE_VERSION,
            is_valid=False,
            blocking_flags=[
                "missing_provider_candidate_consumption_boundary_freeze_report"
            ],
        )

    if report.version != OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_BOUNDARY_FREEZE_VERSION:
        blocking_flags.append(
            "invalid_provider_candidate_consumption_boundary_freeze_version"
        )

    if not _clean_text(report.report_id):
        blocking_flags.append(
            "missing_provider_candidate_consumption_boundary_freeze_report_id"
        )

    if report.report_kind != OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_BOUNDARY_FREEZE_KIND:
        blocking_flags.append(
            "invalid_provider_candidate_consumption_boundary_freeze_kind"
        )

    if report.passed:
        if report.status != OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_BOUNDARY_FREEZE_STATUS_PASSED:
            blocking_flags.append("passed_boundary_freeze_must_have_passed_status")

        if not report.non_completion_proof_passed:
            blocking_flags.append("passed_boundary_freeze_requires_non_completion_proof")

        if not report.trace_matrix_passed:
            blocking_flags.append("passed_boundary_freeze_requires_trace_matrix")

        if not report.success_artifact_valid:
            blocking_flags.append("passed_boundary_freeze_requires_valid_success_artifact")

        if report.success_artifact_status != OBJECTIVE_AGENT_ANSWER_SHAPED_ARTIFACT_STATUS_NORMALIZED:
            blocking_flags.append("passed_boundary_freeze_requires_normalized_artifact")

        if not report.rejection_record_valid:
            blocking_flags.append("passed_boundary_freeze_requires_valid_rejection_record")

        if report.rejection_record_status != OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REJECTION_STATUS_REJECTED:
            blocking_flags.append("passed_boundary_freeze_requires_rejected_record")

    if not report.passed:
        if report.status != OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_BOUNDARY_FREEZE_STATUS_BLOCKED:
            blocking_flags.append("blocked_boundary_freeze_must_have_blocked_status")

    required_true_flags = {
        "visible_material_may_be_normalized": report.visible_material_may_be_normalized,
        "failed_normalization_produces_rejection_record": (
            report.failed_normalization_produces_rejection_record
        ),
        "failed_normalization_not_silent": report.failed_normalization_not_silent,
        "rejection_visible_to_readiness": report.rejection_visible_to_readiness,
    }

    for flag_name, flag_value in required_true_flags.items():
        if flag_value is not True:
            blocking_flags.append(f"boundary_freeze_requires_{flag_name}")

    forbidden_true_flags = {
        "creates_child_answer_packet": report.creates_child_answer_packet,
        "consumes_child_answers": report.consumes_child_answers,
        "completes_child_question_prerequisites": (
            report.completes_child_question_prerequisites
        ),
        "rolls_prerequisite_readiness": report.rolls_prerequisite_readiness,
        "builds_uphill_answers": report.builds_uphill_answers,
        "consumes_uphill_answers": report.consumes_uphill_answers,
        "marks_workflow_ready": report.marks_workflow_ready,
        "accepts_provider_output_as_trusted_state": (
            report.accepts_provider_output_as_trusted_state
        ),
        "mutates_trusted_state": report.mutates_trusted_state,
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
            blocking_flags.append(f"boundary_freeze_may_not_{flag_name}")

    blocking_flags.extend(report.blocking_flags)
    warning_flags.extend(report.warning_flags)

    return ObjectiveAgentProviderCandidateConsumptionBoundaryFreezeValidation(
        version=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_BOUNDARY_FREEZE_VERSION,
        is_valid=not blocking_flags,
        report_id=report.report_id,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )