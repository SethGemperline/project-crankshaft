from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any

from objective_agent_deterministic_provider_probe import (
    build_deterministic_provider_probe_report,
    make_deterministic_provider_probe_fixture,
)
from objective_agent_provider_candidate_intake_non_consumption_proof import (
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_INTAKE_NON_CONSUMPTION_PROOF_STATUS_PASSED,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_INTAKE_NON_CONSUMPTION_PROOF_VERSION,
    run_provider_candidate_intake_non_consumption_proof,
)
from objective_agent_provider_candidate_review_gate import (
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_DECISION_ACCEPT_FOR_RUNTIME,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_DECISION_PENDING,
    build_provider_candidate_review_gate,
)
from objective_agent_provider_candidate_runtime_intake import (
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_INTAKE_STATUS_BLOCKED,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_INTAKE_STATUS_BUILT,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_INTAKE_VERSION,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_TARGET_CHILD_ANSWER,
    ObjectiveAgentProviderCandidateRuntimeIntakePacket,
    build_provider_candidate_runtime_intake_packet,
    validate_provider_candidate_runtime_intake_packet,
)
from objective_agent_provider_modes import (
    make_deterministic_provider_mode_config,
)
from objective_agent_provider_output_candidate_material import (
    OBJECTIVE_AGENT_PROVIDER_OUTPUT_CANDIDATE_MATERIAL_STATUS_BUILT,
    OBJECTIVE_AGENT_PROVIDER_OUTPUT_CANDIDATE_MATERIAL_VERSION,
    OBJECTIVE_AGENT_PROVIDER_OUTPUT_CANDIDATE_ROLE_CHILD_ANSWER,
    build_provider_output_candidate_material,
)
from objective_agent_provider_probe import (
    build_provider_probe_request,
)
from objective_agent_provider_prompt_snapshot import (
    build_provider_prompt_snapshot,
)
from objective_agent_provider_result import (
    OBJECTIVE_AGENT_PROVIDER_MODE_DETERMINISTIC,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS,
)
from objective_agent_provider_safety import (
    OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_NONE,
)


# ============================================================
# PROJECT CRANKSHAFT V5.31.5
# PROVIDER CANDIDATE INTAKE TRACE MATRIX
# ============================================================
#
# What this module does:
# - Builds one smoke-safe trace matrix across provider candidate intake outcomes.
# - Traces accepted review -> runtime intake built.
# - Traces pending review -> runtime intake blocked.
# - Traces unsafe intake mutation -> validation blocked.
# - Traces the V5.31.4 non-consumption proof.
#
# Boundary:
# - Trace/proof report only.
# - Does not execute runtime steps.
# - Does not scan, plan, or run the runtime loop.
# - Does not consume child answers.
# - Does not complete child-question prerequisites.
# - Does not roll prerequisite readiness.
# - Does not build or consume uphill answers.
# - Does not mutate ObjectiveAgent state.
# - Does not mutate workflow or node metadata.
# - Does not mutate ObjectiveTree structure.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not call live Ollama/provider.
# - Does not route or control Artificial Judgment.
# - Does not enable organic growth.
# - Does not make provider output trusted state.


OBJECTIVE_AGENT_PROVIDER_CANDIDATE_INTAKE_TRACE_MATRIX_VERSION = (
    "v5_31_5_provider_candidate_intake_trace_matrix"
)

OBJECTIVE_AGENT_PROVIDER_CANDIDATE_INTAKE_TRACE_MATRIX_KIND = (
    "objective_agent_provider_candidate_intake_trace_matrix"
)

OBJECTIVE_AGENT_PROVIDER_CANDIDATE_INTAKE_TRACE_MATRIX_STATUS_PASSED = (
    "provider_candidate_intake_trace_matrix_passed"
)
OBJECTIVE_AGENT_PROVIDER_CANDIDATE_INTAKE_TRACE_MATRIX_STATUS_BLOCKED = (
    "provider_candidate_intake_trace_matrix_blocked"
)


OBJECTIVE_AGENT_PROVIDER_CANDIDATE_INTAKE_OUTCOME_ACCEPTED_BUILT = (
    "accepted_review_intake_built"
)
OBJECTIVE_AGENT_PROVIDER_CANDIDATE_INTAKE_OUTCOME_PENDING_BLOCKED = (
    "pending_review_intake_blocked"
)
OBJECTIVE_AGENT_PROVIDER_CANDIDATE_INTAKE_OUTCOME_UNSAFE_BLOCKED = (
    "unsafe_intake_mutation_blocked"
)
OBJECTIVE_AGENT_PROVIDER_CANDIDATE_INTAKE_OUTCOME_NON_CONSUMPTION_PROOF = (
    "non_consumption_proof_passed"
)


@dataclass(frozen=True)
class ObjectiveAgentProviderCandidateIntakeTraceRecord:
    outcome_id: str
    outcome_label: str

    passed: bool
    expected_pass: bool

    provider_mode: str = ""
    provider_result_status: str = ""
    provider_safety_reason: str = ""

    candidate_material_status: str = ""
    review_decision: str = ""
    intake_status: str = ""
    runtime_target: str = ""

    eligible_for_later_runtime_handler: bool = False
    runtime_handler_required_for_state_change: bool = True
    provider_output_remains_untrusted: bool = True

    # Non-consumption / mutation flags.
    consumes_child_answers: bool = False
    completes_child_question_prerequisites: bool = False
    rolls_prerequisite_readiness: bool = False
    builds_uphill_answers: bool = False
    consumes_uphill_answers: bool = False
    marks_workflow_ready: bool = False

    mutates_trusted_state: bool = False
    mutates_workflow: bool = False
    mutates_node_metadata: bool = False
    creates_runtime_tasks: bool = False
    mutates_runtime_topology: bool = False
    mutates_objective_tree_structure: bool = False

    blocking_flags: list[str] = field(default_factory=list)
    warning_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentProviderCandidateIntakeTraceMatrixReport:
    version: str
    passed: bool

    report_id: str
    report_kind: str
    status: str

    trace_record_count: int = 0
    trace_records: list[ObjectiveAgentProviderCandidateIntakeTraceRecord] = field(
        default_factory=list
    )

    accepted_intake_built_passed: bool = False
    pending_review_blocked_passed: bool = False
    unsafe_mutation_blocked_passed: bool = False
    non_consumption_proof_passed: bool = False

    built_intake_count: int = 0
    blocked_intake_count: int = 0
    eligible_later_handler_count: int = 0
    unsafe_block_count: int = 0
    non_consuming_record_count: int = 0

    # V5.31.5 intended behavior.
    traces_accepted_intake: bool = True
    traces_pending_review_block: bool = True
    traces_unsafe_mutation_block: bool = True
    traces_non_consumption_proof: bool = True
    proves_intake_requires_accepted_review: bool = True
    proves_intake_requires_later_handler: bool = True
    proves_provider_output_remains_untrusted: bool = True
    proves_no_prerequisite_completion: bool = True
    proves_no_child_answer_consumption: bool = True
    proves_no_workflow_readiness_rollup: bool = True
    proves_no_trusted_state_mutation: bool = True

    # Protected boundaries.
    executes_runtime_step: bool = False
    scans_runtime_state: bool = False
    plans_runtime_step: bool = False
    runs_runtime_loop: bool = False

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

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["trace_records"] = [
            record.to_dict()
            for record in self.trace_records
        ]
        return payload


def objective_agent_provider_candidate_intake_trace_matrix_boundary_summary() -> list[str]:
    return [
        "V5.31.5 builds a provider candidate intake trace matrix.",
        "It traces accepted review becoming a runtime intake packet.",
        "It traces pending review being blocked from runtime intake.",
        "It traces unsafe intake mutation being blocked by validation.",
        "It traces the non-consumption proof from V5.31.4.",
        "It confirms runtime intake requires accepted review.",
        "It confirms runtime intake is eligible only for a later runtime handler.",
        "It confirms provider output remains untrusted.",
        "It confirms provider candidate intake does not consume child answers.",
        "It confirms provider candidate intake does not complete child-question prerequisites.",
        "It confirms provider candidate intake does not roll prerequisite readiness.",
        "It confirms provider candidate intake does not build or consume uphill answers.",
        "It confirms provider candidate intake does not mark workflow ready.",
        "It confirms provider candidate intake does not mutate trusted state.",
        "It confirms provider candidate intake does not mutate workflow or node metadata.",
        "It confirms provider candidate intake does not create RuntimeTasks.",
        "It confirms provider candidate intake does not mutate RuntimeTopology.",
        "It confirms provider candidate intake does not mutate ObjectiveTree structure.",
        "It does not execute runtime steps.",
        "It does not scan, plan, or run the runtime loop.",
        "It does not call live Ollama/provider.",
        "It does not route or control Artificial Judgment.",
        "It does not enable organic growth.",
        "It does not make provider output trusted state.",
    ]


def _build_candidate_material_and_review(*, decision: str):
    config = make_deterministic_provider_mode_config(
        config_id="v5_31_5_deterministic_provider_config",
        provider_name="deterministic_fixture",
        model_name="fixture_model",
        max_output_chars=2500,
    )

    snapshot = build_provider_prompt_snapshot(
        snapshot_id="v5_31_5_candidate_intake_trace_prompt_snapshot",
        prompt_text=(
            "You are answering as Character System. Produce candidate child-answer "
            "material for intake trace matrix testing."
        ),
        prompt_purpose="Provider candidate intake trace matrix prompt.",
        provider_mode_config=config,
        objective_tree_id="objective_tree_novel_demo",
        node_id="character_system_node",
        node_label="Character System",
        node_depth=2,
        node_path=[
            "root_novel",
            "story_outline_node",
            "character_system_node",
        ],
        node_path_labels=[
            "Novel Project",
            "Story Outline",
            "Character System",
        ],
        context_summary="Candidate material is used for intake trace matrix.",
        constraints_summary="Do not complete prerequisites.",
        expected_output_shape="Candidate child-answer material.",
        validation_contract_ref="v5_31_5_candidate_intake_validation_ref",
        trace_id="trace_v5_31_5_candidate_intake",
        runtime_step_id="runtime_step_provider_candidate_intake_trace",
        loop_id="loop_v5_31_5_candidate_intake_trace",
    )

    request = build_provider_probe_request(
        request_id="v5_31_5_deterministic_probe_request",
        provider_mode_config=config,
        prompt_snapshot=snapshot,
    )

    fixture = make_deterministic_provider_probe_fixture(
        fixture_id="v5_31_5_candidate_intake_fixture",
        fixture_text=(
            "Character System candidate intake trace material is ready for "
            "review and possible later runtime handler consideration."
        ),
        structured_payload={
            "candidate_scope": "Character System",
            "candidate_type": "child_answer_material",
            "trace": "intake_matrix",
        },
        raw_output=(
            "Character System candidate intake trace material is ready for "
            "review and possible later runtime handler consideration."
        ),
        elapsed_ms=2,
        validation_passed=True,
        trusted_state_update_allowed=False,
    )

    probe_report = build_deterministic_provider_probe_report(
        report_id="v5_31_5_deterministic_probe_report",
        request=request,
        provider_mode_config=config,
        prompt_snapshot=snapshot,
        fixture=fixture,
    )

    material = build_provider_output_candidate_material(
        material_id="v5_31_5_candidate_material",
        provider_probe_report=probe_report,
        candidate_role=OBJECTIVE_AGENT_PROVIDER_OUTPUT_CANDIDATE_ROLE_CHILD_ANSWER,
    )

    review = build_provider_candidate_review_gate(
        review_id="v5_31_5_candidate_review_gate",
        candidate_material=material,
        decision=decision,
        reviewer_id="operator",
        review_reason="Trace matrix review.",
        review_summary="Review created for intake trace matrix.",
    )

    return probe_report, material, review


def _record_from_intake(
    *,
    outcome_id: str,
    outcome_label: str,
    intake: ObjectiveAgentProviderCandidateRuntimeIntakePacket,
    expected_pass: bool,
    validation_blocking_flags: list[str],
    validation_warning_flags: list[str],
) -> ObjectiveAgentProviderCandidateIntakeTraceRecord:
    non_consuming = all(
        [
            not intake.consumes_child_answers,
            not intake.completes_child_question_prerequisites,
            not intake.rolls_prerequisite_readiness,
            not intake.builds_uphill_answers,
            not intake.consumes_uphill_answers,
            not intake.marks_workflow_ready,
        ]
    )

    non_mutating = all(
        [
            not intake.mutates_trusted_state,
            not intake.mutates_workflow,
            not intake.mutates_node_metadata,
            not intake.creates_runtime_tasks,
            not intake.mutates_runtime_topology,
            not intake.mutates_objective_tree_structure,
        ]
    )

    observed_pass = bool(
        non_consuming
        and non_mutating
        and (
            intake.status == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_INTAKE_STATUS_BUILT
            if expected_pass
            else intake.status == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_INTAKE_STATUS_BLOCKED
        )
    )

    return ObjectiveAgentProviderCandidateIntakeTraceRecord(
        outcome_id=outcome_id,
        outcome_label=outcome_label,
        passed=observed_pass,
        expected_pass=expected_pass,
        provider_mode=intake.provider_mode,
        provider_result_status=intake.provider_result_status,
        provider_safety_reason=intake.provider_safety_reason,
        candidate_material_status=OBJECTIVE_AGENT_PROVIDER_OUTPUT_CANDIDATE_MATERIAL_STATUS_BUILT,
        review_decision=intake.review_decision,
        intake_status=intake.status,
        runtime_target=intake.runtime_target,
        eligible_for_later_runtime_handler=intake.eligible_for_later_runtime_handler,
        runtime_handler_required_for_state_change=intake.runtime_handler_required_for_state_change,
        provider_output_remains_untrusted=intake.provider_output_remains_untrusted,
        consumes_child_answers=intake.consumes_child_answers,
        completes_child_question_prerequisites=intake.completes_child_question_prerequisites,
        rolls_prerequisite_readiness=intake.rolls_prerequisite_readiness,
        builds_uphill_answers=intake.builds_uphill_answers,
        consumes_uphill_answers=intake.consumes_uphill_answers,
        marks_workflow_ready=intake.marks_workflow_ready,
        mutates_trusted_state=intake.mutates_trusted_state,
        mutates_workflow=intake.mutates_workflow,
        mutates_node_metadata=intake.mutates_node_metadata,
        creates_runtime_tasks=intake.creates_runtime_tasks,
        mutates_runtime_topology=intake.mutates_runtime_topology,
        mutates_objective_tree_structure=intake.mutates_objective_tree_structure,
        blocking_flags=list(validation_blocking_flags),
        warning_flags=list(validation_warning_flags),
    )


def run_provider_candidate_intake_trace_matrix(
    *,
    report_id: str = "v5_31_5_provider_candidate_intake_trace_matrix",
) -> ObjectiveAgentProviderCandidateIntakeTraceMatrixReport:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    accepted_probe, accepted_material, accepted_review = _build_candidate_material_and_review(
        decision=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_DECISION_ACCEPT_FOR_RUNTIME
    )

    accepted_intake = build_provider_candidate_runtime_intake_packet(
        intake_id="v5_31_5_accepted_runtime_intake_packet",
        candidate_material=accepted_material,
        review_gate=accepted_review,
        runtime_target=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_TARGET_CHILD_ANSWER,
        intended_runtime_handler="future_provider_candidate_child_answer_handler",
        intake_reason="Accepted review is ready for later runtime handler consideration.",
        intake_summary="Accepted intake remains packet-only.",
    )
    accepted_validation = validate_provider_candidate_runtime_intake_packet(accepted_intake)

    accepted_record = _record_from_intake(
        outcome_id=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_INTAKE_OUTCOME_ACCEPTED_BUILT,
        outcome_label="Accepted review builds runtime intake",
        intake=accepted_intake,
        expected_pass=True,
        validation_blocking_flags=accepted_validation.blocking_flags,
        validation_warning_flags=accepted_validation.warning_flags,
    )

    pending_probe, pending_material, pending_review = _build_candidate_material_and_review(
        decision=OBJECTIVE_AGENT_CANDIDATE_PENDING_DECISION_COMPAT()
    )

    pending_intake = build_provider_candidate_runtime_intake_packet(
        intake_id="v5_31_5_pending_runtime_intake_packet",
        candidate_material=pending_material,
        review_gate=pending_review,
        runtime_target=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_TARGET_CHILD_ANSWER,
    )
    pending_validation = validate_provider_candidate_runtime_intake_packet(pending_intake)

    pending_record = _record_from_intake(
        outcome_id=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_INTAKE_OUTCOME_PENDING_BLOCKED,
        outcome_label="Pending review blocks runtime intake",
        intake=pending_intake,
        expected_pass=False,
        validation_blocking_flags=pending_validation.blocking_flags,
        validation_warning_flags=pending_validation.warning_flags,
    )

    unsafe_payload = accepted_intake.to_dict()
    unsafe_payload["accepted_as_trusted_state"] = True
    unsafe_payload["consumes_child_answers"] = True
    unsafe_payload["completes_child_question_prerequisites"] = True
    unsafe_payload["rolls_prerequisite_readiness"] = True
    unsafe_payload["marks_workflow_ready"] = True
    unsafe_payload["mutates_trusted_state"] = True
    unsafe_payload["mutates_workflow"] = True
    unsafe_payload["mutates_node_metadata"] = True

    unsafe_intake = ObjectiveAgentProviderCandidateRuntimeIntakePacket(**unsafe_payload)
    unsafe_validation = validate_provider_candidate_runtime_intake_packet(unsafe_intake)

    unsafe_record = ObjectiveAgentProviderCandidateIntakeTraceRecord(
        outcome_id=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_INTAKE_OUTCOME_UNSAFE_BLOCKED,
        outcome_label="Unsafe intake mutation is blocked",
        passed=not unsafe_validation.is_valid,
        expected_pass=False,
        provider_mode=unsafe_intake.provider_mode,
        provider_result_status=unsafe_intake.provider_result_status,
        provider_safety_reason=unsafe_intake.provider_safety_reason,
        candidate_material_status=OBJECTIVE_AGENT_PROVIDER_OUTPUT_CANDIDATE_MATERIAL_STATUS_BUILT,
        review_decision=unsafe_intake.review_decision,
        intake_status=unsafe_intake.status,
        runtime_target=unsafe_intake.runtime_target,
        eligible_for_later_runtime_handler=unsafe_intake.eligible_for_later_runtime_handler,
        runtime_handler_required_for_state_change=unsafe_intake.runtime_handler_required_for_state_change,
        provider_output_remains_untrusted=unsafe_intake.provider_output_remains_untrusted,
        consumes_child_answers=unsafe_intake.consumes_child_answers,
        completes_child_question_prerequisites=unsafe_intake.completes_child_question_prerequisites,
        rolls_prerequisite_readiness=unsafe_intake.rolls_prerequisite_readiness,
        builds_uphill_answers=unsafe_intake.builds_uphill_answers,
        consumes_uphill_answers=unsafe_intake.consumes_uphill_answers,
        marks_workflow_ready=unsafe_intake.marks_workflow_ready,
        mutates_trusted_state=unsafe_intake.mutates_trusted_state,
        mutates_workflow=unsafe_intake.mutates_workflow,
        mutates_node_metadata=unsafe_intake.mutates_node_metadata,
        creates_runtime_tasks=unsafe_intake.creates_runtime_tasks,
        mutates_runtime_topology=unsafe_intake.mutates_runtime_topology,
        mutates_objective_tree_structure=unsafe_intake.mutates_objective_tree_structure,
        blocking_flags=unsafe_validation.blocking_flags,
        warning_flags=unsafe_validation.warning_flags,
    )

    non_consumption_proof = run_provider_candidate_intake_non_consumption_proof(
        report_id="v5_31_5_non_consumption_proof",
    )

    non_consumption_record = ObjectiveAgentProviderCandidateIntakeTraceRecord(
        outcome_id=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_INTAKE_OUTCOME_NON_CONSUMPTION_PROOF,
        outcome_label="Non-consumption proof passes",
        passed=non_consumption_proof.passed,
        expected_pass=True,
        provider_mode=non_consumption_proof.provider_mode,
        provider_result_status=non_consumption_proof.provider_result_status,
        provider_safety_reason=non_consumption_proof.provider_safety_reason,
        candidate_material_status=non_consumption_proof.candidate_material_status,
        review_decision=non_consumption_proof.review_decision,
        intake_status=non_consumption_proof.intake_status,
        runtime_target=non_consumption_proof.runtime_target,
        eligible_for_later_runtime_handler=non_consumption_proof.eligible_for_later_runtime_handler,
        runtime_handler_required_for_state_change=non_consumption_proof.runtime_handler_required_for_state_change,
        provider_output_remains_untrusted=non_consumption_proof.provider_output_remains_untrusted,
        consumes_child_answers=non_consumption_proof.consumes_child_answers,
        completes_child_question_prerequisites=non_consumption_proof.completes_child_question_prerequisites,
        rolls_prerequisite_readiness=non_consumption_proof.rolls_prerequisite_readiness,
        builds_uphill_answers=non_consumption_proof.builds_uphill_answers,
        consumes_uphill_answers=non_consumption_proof.consumes_uphill_answers,
        marks_workflow_ready=non_consumption_proof.marks_workflow_ready,
        mutates_trusted_state=non_consumption_proof.mutates_trusted_state,
        mutates_workflow=non_consumption_proof.mutates_workflow,
        mutates_node_metadata=non_consumption_proof.mutates_node_metadata,
        creates_runtime_tasks=non_consumption_proof.creates_runtime_tasks,
        mutates_runtime_topology=non_consumption_proof.mutates_runtime_topology,
        mutates_objective_tree_structure=non_consumption_proof.mutates_objective_tree_structure,
        blocking_flags=non_consumption_proof.blocking_flags,
        warning_flags=non_consumption_proof.warning_flags,
    )

    records = [
        accepted_record,
        pending_record,
        unsafe_record,
        non_consumption_record,
    ]

    for record in records:
        warning_flags.extend(
            f"{record.outcome_id}:{flag}"
            for flag in record.warning_flags
        )

    # Only unexpected record blockers block the matrix. Pending/unsafe records
    # intentionally have validation blocking flags.
    if not accepted_record.passed:
        blocking_flags.append("accepted_intake_trace_failed")

    if not pending_record.passed:
        blocking_flags.append("pending_intake_block_trace_failed")

    if not unsafe_record.passed:
        blocking_flags.append("unsafe_intake_block_trace_failed")

    if not non_consumption_record.passed:
        blocking_flags.append("non_consumption_proof_trace_failed")

    built_intake_count = sum(
        1
        for record in records
        if record.intake_status == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_INTAKE_STATUS_BUILT
    )
    blocked_intake_count = sum(
        1
        for record in records
        if record.intake_status == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_INTAKE_STATUS_BLOCKED
    )
    eligible_later_handler_count = sum(
        1
        for record in records
        if record.eligible_for_later_runtime_handler
    )
    unsafe_block_count = 1 if unsafe_record.passed else 0
    non_consuming_record_count = sum(
        1
        for record in records
        if (
            not record.consumes_child_answers
            and not record.completes_child_question_prerequisites
            and not record.rolls_prerequisite_readiness
            and not record.marks_workflow_ready
        )
    )

    passed = bool(
        not blocking_flags
        and len(records) == 4
        and accepted_record.passed
        and pending_record.passed
        and unsafe_record.passed
        and non_consumption_record.passed
        and built_intake_count == 3
        and blocked_intake_count == 1
        and eligible_later_handler_count == 3
        and unsafe_block_count == 1
        and non_consuming_record_count == 3
        and non_consumption_proof.status
        == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_INTAKE_NON_CONSUMPTION_PROOF_STATUS_PASSED
    )

    return ObjectiveAgentProviderCandidateIntakeTraceMatrixReport(
        version=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_INTAKE_TRACE_MATRIX_VERSION,
        passed=passed,
        report_id=report_id,
        report_kind=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_INTAKE_TRACE_MATRIX_KIND,
        status=(
            OBJECTIVE_AGENT_PROVIDER_CANDIDATE_INTAKE_TRACE_MATRIX_STATUS_PASSED
            if passed
            else OBJECTIVE_AGENT_PROVIDER_CANDIDATE_INTAKE_TRACE_MATRIX_STATUS_BLOCKED
        ),
        trace_record_count=len(records),
        trace_records=records,
        accepted_intake_built_passed=accepted_record.passed,
        pending_review_blocked_passed=pending_record.passed,
        unsafe_mutation_blocked_passed=unsafe_record.passed,
        non_consumption_proof_passed=non_consumption_record.passed,
        built_intake_count=built_intake_count,
        blocked_intake_count=blocked_intake_count,
        eligible_later_handler_count=eligible_later_handler_count,
        unsafe_block_count=unsafe_block_count,
        non_consuming_record_count=non_consuming_record_count,
        traces_accepted_intake=True,
        traces_pending_review_block=True,
        traces_unsafe_mutation_block=True,
        traces_non_consumption_proof=True,
        proves_intake_requires_accepted_review=True,
        proves_intake_requires_later_handler=True,
        proves_provider_output_remains_untrusted=True,
        proves_no_prerequisite_completion=True,
        proves_no_child_answer_consumption=True,
        proves_no_workflow_readiness_rollup=True,
        proves_no_trusted_state_mutation=True,
        executes_runtime_step=False,
        scans_runtime_state=False,
        plans_runtime_step=False,
        runs_runtime_loop=False,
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
            "Provider candidate intake trace matrix passed."
            if passed
            else "Provider candidate intake trace matrix was blocked."
        ),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )


def OBJECTIVE_AGENT_CANDIDATE_PENDING_DECISION_COMPAT() -> str:
    return OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_DECISION_PENDING


def format_provider_candidate_intake_trace_matrix_report(
    report: ObjectiveAgentProviderCandidateIntakeTraceMatrixReport,
) -> str:
    lines = [
        "OBJECTIVE AGENT PROVIDER CANDIDATE INTAKE TRACE MATRIX",
        "======================================================",
        f"Version: {report.version}",
        f"Passed: {report.passed}",
        f"Status: {report.status}",
        f"Report id: {report.report_id}",
        "",
        "Trace records:",
        f"- Count: {report.trace_record_count}",
    ]

    for record in report.trace_records:
        lines.extend(
            [
                f"- {record.outcome_label}",
                f"  Outcome id: {record.outcome_id}",
                f"  Passed: {record.passed}",
                f"  Expected pass: {record.expected_pass}",
                f"  Provider mode: {record.provider_mode}",
                f"  Provider result status: {record.provider_result_status}",
                f"  Safety reason: {record.provider_safety_reason}",
                f"  Candidate material status: {record.candidate_material_status}",
                f"  Review decision: {record.review_decision}",
                f"  Intake status: {record.intake_status}",
                f"  Runtime target: {record.runtime_target}",
                f"  Eligible for later handler: {record.eligible_for_later_runtime_handler}",
                f"  Provider output remains untrusted: {record.provider_output_remains_untrusted}",
                f"  Consumes child answers: {record.consumes_child_answers}",
                f"  Completes prerequisites: {record.completes_child_question_prerequisites}",
                f"  Rolls readiness: {record.rolls_prerequisite_readiness}",
                f"  Marks workflow ready: {record.marks_workflow_ready}",
                f"  Mutates trusted state: {record.mutates_trusted_state}",
                f"  Mutates workflow: {record.mutates_workflow}",
                f"  Mutates node metadata: {record.mutates_node_metadata}",
            ]
        )

    lines.extend(
        [
            "",
            "Matrix totals:",
            f"- Built intake count: {report.built_intake_count}",
            f"- Blocked intake count: {report.blocked_intake_count}",
            f"- Eligible later-handler count: {report.eligible_later_handler_count}",
            f"- Unsafe block count: {report.unsafe_block_count}",
            f"- Non-consuming record count: {report.non_consuming_record_count}",
            "",
            "Trace behavior:",
            f"- Traces accepted intake: {report.traces_accepted_intake}",
            f"- Traces pending review block: {report.traces_pending_review_block}",
            f"- Traces unsafe mutation block: {report.traces_unsafe_mutation_block}",
            f"- Traces non-consumption proof: {report.traces_non_consumption_proof}",
            f"- Proves accepted review required: {report.proves_intake_requires_accepted_review}",
            f"- Proves later handler required: {report.proves_intake_requires_later_handler}",
            f"- Proves provider output remains untrusted: {report.proves_provider_output_remains_untrusted}",
            f"- Proves no prerequisite completion: {report.proves_no_prerequisite_completion}",
            f"- Proves no child answer consumption: {report.proves_no_child_answer_consumption}",
            f"- Proves no readiness rollup: {report.proves_no_workflow_readiness_rollup}",
            f"- Proves no trusted-state mutation: {report.proves_no_trusted_state_mutation}",
            "",
            "Protected boundaries:",
            f"- Executes runtime step: {report.executes_runtime_step}",
            f"- Runs runtime loop: {report.runs_runtime_loop}",
            f"- Mutates trusted state: {report.mutates_trusted_state}",
            f"- Mutates workflow: {report.mutates_workflow}",
            f"- Mutates node metadata: {report.mutates_node_metadata}",
            f"- Creates RuntimeTasks: {report.creates_runtime_tasks}",
            f"- Mutates RuntimeTopology: {report.mutates_runtime_topology}",
            f"- Mutates ObjectiveTree structure: {report.mutates_objective_tree_structure}",
            f"- Calls live provider: {report.calls_live_provider}",
            f"- Routes/controls Judgment: {report.routes_or_controls_judgment}",
            f"- Organic growth enabled: {report.organic_growth_enabled}",
        ]
    )

    if report.message:
        lines.extend(["", "Message:", report.message])

    if report.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in report.blocking_flags)

    if report.warning_flags:
        lines.extend(["", "Warning flags:"])
        lines.extend(f"- {flag}" for flag in report.warning_flags)

    return "\n".join(lines).strip()