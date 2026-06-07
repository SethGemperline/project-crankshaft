from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any

from objective_agent_downhill_answer import (
    OBJECTIVE_AGENT_DOWNHILL_ANSWER_STATUS_BUILT,
)
from objective_agent_provider_answer_packet_non_consumption_proof import (
    OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_NON_CONSUMPTION_PROOF_STATUS_PASSED,
    run_provider_child_answer_packet_non_consumption_proof,
    validate_provider_child_answer_packet_non_consumption_proof_report,
)
from objective_agent_provider_answer_packet_trace_matrix import (
    OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_TRACE_MATRIX_STATUS_PASSED,
    build_provider_child_answer_packet_trace_matrix,
    validate_provider_child_answer_packet_trace_matrix,
)


# ============================================================
# PROJECT CRANKSHAFT V5.34.7
# PROVIDER-DERIVED CHILD-ANSWER PACKET BOUNDARY FREEZE
# ============================================================
#
# What this module does:
# - Freezes the V5.34 provider-derived child-answer packet boundary.
# - Proves provider-derived answer-shaped artifacts may become valid
#   child-answer packets through explicit packet contract, question/prereq
#   binding, packet builder handler, and packet shape validation.
# - Proves V5.34 still cannot consume child answers, complete prerequisites,
#   roll readiness, mark workflow ready, mutate trusted runtime state, or
#   perform organic growth.
#
# Boundary:
# - Freeze/report only.
# - May confirm child-answer packet creation.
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


OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_BOUNDARY_FREEZE_VERSION = (
    "v5_34_7_child_answer_packet_boundary_freeze"
)

OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_BOUNDARY_FREEZE_KIND = (
    "objective_agent_provider_child_answer_packet_boundary_freeze"
)

OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_BOUNDARY_FREEZE_STATUS_PASSED = (
    "provider_child_answer_packet_boundary_freeze_passed"
)
OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_BOUNDARY_FREEZE_STATUS_BLOCKED = (
    "provider_child_answer_packet_boundary_freeze_blocked"
)


@dataclass(frozen=True)
class ObjectiveAgentProviderChildAnswerPacketBoundaryFreezeReport:
    version: str
    passed: bool

    report_id: str
    report_kind: str
    status: str

    non_consumption_proof_passed: bool = False
    trace_matrix_passed: bool = False

    child_answer_packet_created: bool = False
    child_answer_packet_status: str = ""
    child_answer_packet_shape_valid: bool = False

    artifact_to_packet_contract_frozen: bool = True
    question_prerequisite_binding_frozen: bool = True
    packet_builder_handler_frozen: bool = True
    packet_shape_validation_frozen: bool = True
    packet_creation_allowed: bool = True
    packet_consumption_deferred_to_v5_35: bool = True
    prerequisite_completion_deferred_to_v5_35_or_later: bool = True
    readiness_rollup_deferred_to_v5_36_or_later: bool = True

    # Allowed outcome in V5.34.
    creates_child_answer_packet: bool = True
    stores_child_answer_packet_in_safe_holder: bool = True

    # Explicit non-actions.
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
class ObjectiveAgentProviderChildAnswerPacketBoundaryFreezeValidation:
    version: str
    is_valid: bool

    report_id: str = ""

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def run_provider_child_answer_packet_boundary_freeze(
    *,
    report_id: str = "v5_34_7_child_answer_packet_boundary_freeze",
) -> ObjectiveAgentProviderChildAnswerPacketBoundaryFreezeReport:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    non_consumption_proof = run_provider_child_answer_packet_non_consumption_proof()
    non_consumption_validation = (
        validate_provider_child_answer_packet_non_consumption_proof_report(
            non_consumption_proof
        )
    )

    trace_matrix = build_provider_child_answer_packet_trace_matrix()
    trace_matrix_validation = validate_provider_child_answer_packet_trace_matrix(
        trace_matrix
    )

    warning_flags.extend(
        f"non_consumption_proof:{flag}"
        for flag in non_consumption_validation.warning_flags
    )
    warning_flags.extend(
        f"trace_matrix:{flag}"
        for flag in trace_matrix_validation.warning_flags
    )

    blocking_flags.extend(
        f"non_consumption_proof:{flag}"
        for flag in non_consumption_validation.blocking_flags
    )
    blocking_flags.extend(
        f"trace_matrix:{flag}"
        for flag in trace_matrix_validation.blocking_flags
    )

    if non_consumption_proof.status != (
        OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_NON_CONSUMPTION_PROOF_STATUS_PASSED
    ):
        blocking_flags.append("v5_34_7_requires_passed_non_consumption_proof")

    if trace_matrix.status != OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_TRACE_MATRIX_STATUS_PASSED:
        blocking_flags.append("v5_34_7_requires_passed_packet_trace_matrix")

    if not non_consumption_proof.holder_has_child_answer_packet:
        blocking_flags.append("v5_34_7_requires_child_answer_packet_created")

    if non_consumption_proof.packet_status != OBJECTIVE_AGENT_DOWNHILL_ANSWER_STATUS_BUILT:
        blocking_flags.append("v5_34_7_requires_built_child_answer_packet")

    if not non_consumption_proof.packet_shape_valid:
        blocking_flags.append("v5_34_7_requires_valid_packet_shape")

    forbidden_boundary_flags = {
        "consumes_child_answers": (
            non_consumption_proof.consumes_child_answers
            or trace_matrix.all_records_preserve_non_consumption_boundary is not True
        ),
        "completes_child_question_prerequisites": (
            non_consumption_proof.completes_child_question_prerequisites
        ),
        "rolls_prerequisite_readiness": (
            non_consumption_proof.rolls_prerequisite_readiness
        ),
        "marks_workflow_ready": non_consumption_proof.marks_workflow_ready,
        "mutates_trusted_state": non_consumption_proof.mutates_trusted_state,
        "mutates_agent_registry": non_consumption_proof.mutates_agent_registry,
        "mutates_workflow": non_consumption_proof.mutates_workflow,
        "mutates_node_metadata": non_consumption_proof.mutates_node_metadata,
        "mutates_objective_tree_structure": (
            non_consumption_proof.mutates_objective_tree_structure
        ),
        "creates_runtime_tasks": non_consumption_proof.creates_runtime_tasks,
        "mutates_runtime_topology": non_consumption_proof.mutates_runtime_topology,
        "calls_live_provider": non_consumption_proof.calls_live_provider,
        "routes_or_controls_judgment": (
            non_consumption_proof.routes_or_controls_judgment
        ),
        "organic_growth_enabled": non_consumption_proof.organic_growth_enabled,
    }

    for flag_name, flag_value in forbidden_boundary_flags.items():
        if flag_value:
            blocking_flags.append(f"v5_34_7_boundary_breach:{flag_name}")

    passed = not blocking_flags

    return ObjectiveAgentProviderChildAnswerPacketBoundaryFreezeReport(
        version=OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_BOUNDARY_FREEZE_VERSION,
        passed=passed,
        report_id=_clean_text(report_id)
        or "provider_child_answer_packet_boundary_freeze",
        report_kind=OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_BOUNDARY_FREEZE_KIND,
        status=(
            OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_BOUNDARY_FREEZE_STATUS_PASSED
            if passed
            else OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_BOUNDARY_FREEZE_STATUS_BLOCKED
        ),
        non_consumption_proof_passed=non_consumption_proof.passed,
        trace_matrix_passed=trace_matrix.passed,
        child_answer_packet_created=non_consumption_proof.holder_has_child_answer_packet,
        child_answer_packet_status=non_consumption_proof.packet_status,
        child_answer_packet_shape_valid=non_consumption_proof.packet_shape_valid,
        artifact_to_packet_contract_frozen=True,
        question_prerequisite_binding_frozen=True,
        packet_builder_handler_frozen=True,
        packet_shape_validation_frozen=True,
        packet_creation_allowed=True,
        packet_consumption_deferred_to_v5_35=True,
        prerequisite_completion_deferred_to_v5_35_or_later=True,
        readiness_rollup_deferred_to_v5_36_or_later=True,
        creates_child_answer_packet=True,
        stores_child_answer_packet_in_safe_holder=True,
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
            "V5.34 provider-derived child-answer packet boundary freeze passed."
            if passed
            else "V5.34 provider-derived child-answer packet boundary freeze was blocked."
        ),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
        metadata={
            "v5_34_success_path": (
                "answer-shaped artifact -> packet contract -> question/prereq binding -> child-answer packet"
            ),
            "v5_34_boundary": (
                "packet creation is allowed; packet consumption and prerequisite completion remain deferred"
            ),
            "next_milestone": "V5.35 child-answer packet consumption",
        },
    )


def validate_provider_child_answer_packet_boundary_freeze_report(
    report: ObjectiveAgentProviderChildAnswerPacketBoundaryFreezeReport | None,
) -> ObjectiveAgentProviderChildAnswerPacketBoundaryFreezeValidation:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    if report is None:
        return ObjectiveAgentProviderChildAnswerPacketBoundaryFreezeValidation(
            version=OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_BOUNDARY_FREEZE_VERSION,
            is_valid=False,
            blocking_flags=[
                "missing_provider_child_answer_packet_boundary_freeze_report"
            ],
        )

    if report.version != OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_BOUNDARY_FREEZE_VERSION:
        blocking_flags.append(
            "invalid_provider_child_answer_packet_boundary_freeze_version"
        )

    if not _clean_text(report.report_id):
        blocking_flags.append(
            "missing_provider_child_answer_packet_boundary_freeze_report_id"
        )

    if report.report_kind != OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_BOUNDARY_FREEZE_KIND:
        blocking_flags.append(
            "invalid_provider_child_answer_packet_boundary_freeze_kind"
        )

    if report.passed:
        if report.status != OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_BOUNDARY_FREEZE_STATUS_PASSED:
            blocking_flags.append("passed_packet_boundary_freeze_must_have_passed_status")

        if not report.non_consumption_proof_passed:
            blocking_flags.append("passed_packet_boundary_freeze_requires_non_consumption_proof")

        if not report.trace_matrix_passed:
            blocking_flags.append("passed_packet_boundary_freeze_requires_trace_matrix")

        if not report.child_answer_packet_created:
            blocking_flags.append("passed_packet_boundary_freeze_requires_created_packet")

        if report.child_answer_packet_status != OBJECTIVE_AGENT_DOWNHILL_ANSWER_STATUS_BUILT:
            blocking_flags.append("passed_packet_boundary_freeze_requires_built_packet")

        if not report.child_answer_packet_shape_valid:
            blocking_flags.append("passed_packet_boundary_freeze_requires_valid_packet_shape")

    if not report.passed:
        if report.status != OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_BOUNDARY_FREEZE_STATUS_BLOCKED:
            blocking_flags.append("blocked_packet_boundary_freeze_must_have_blocked_status")

    required_true_flags = {
        "artifact_to_packet_contract_frozen": report.artifact_to_packet_contract_frozen,
        "question_prerequisite_binding_frozen": report.question_prerequisite_binding_frozen,
        "packet_builder_handler_frozen": report.packet_builder_handler_frozen,
        "packet_shape_validation_frozen": report.packet_shape_validation_frozen,
        "packet_creation_allowed": report.packet_creation_allowed,
        "packet_consumption_deferred_to_v5_35": (
            report.packet_consumption_deferred_to_v5_35
        ),
        "prerequisite_completion_deferred_to_v5_35_or_later": (
            report.prerequisite_completion_deferred_to_v5_35_or_later
        ),
        "readiness_rollup_deferred_to_v5_36_or_later": (
            report.readiness_rollup_deferred_to_v5_36_or_later
        ),
        "creates_child_answer_packet": report.creates_child_answer_packet,
        "stores_child_answer_packet_in_safe_holder": (
            report.stores_child_answer_packet_in_safe_holder
        ),
    }

    for flag_name, flag_value in required_true_flags.items():
        if flag_value is not True:
            blocking_flags.append(f"packet_boundary_freeze_requires_{flag_name}")

    forbidden_true_flags = {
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
            blocking_flags.append(f"packet_boundary_freeze_may_not_{flag_name}")

    blocking_flags.extend(report.blocking_flags)
    warning_flags.extend(report.warning_flags)

    return ObjectiveAgentProviderChildAnswerPacketBoundaryFreezeValidation(
        version=OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_BOUNDARY_FREEZE_VERSION,
        is_valid=not blocking_flags,
        report_id=report.report_id,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )