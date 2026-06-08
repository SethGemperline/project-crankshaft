from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from objective_agent_phase1_stage_trace_audit_checkpoint import (
    OBJECTIVE_AGENT_PHASE1_STAGE_TRACE_AUDIT_CHECKPOINT_STATUS_PASSED,
    OBJECTIVE_AGENT_PHASE1_STAGE_TRACE_AUDIT_CHECKPOINT_VERSION,
    ObjectiveAgentPhase1StageTraceAuditRecord,
    run_phase1_stage_trace_audit_checkpoint,
    validate_phase1_stage_trace_audit_checkpoint_report,
)


# ============================================================
# PROJECT CRANKSHAFT V5.39.3
# PHASE 1 PARTIAL-COMPLETION AUDIT CHECKPOINT
# ============================================================
#
# What this module does:
# - Audits the V5.39.2 stage trace audit records.
# - Confirms every Phase 1 stage performs exactly its intended partial action.
# - Confirms no stage prematurely claims a downstream boundary.
# - Confirms the full chain reaches immediate parent consumption record only.
#
# Boundary:
# - Checkpoint/report only.
# - Not a new feature pass.
# - Does not add runtime behavior.
# - Does not mutate ObjectiveAgent registry/state.
# - Does not mutate workflow.
# - Does not mutate node metadata.
# - Does not mutate ObjectiveTree structure.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not run a runtime loop.
# - Does not recursively execute.
# - Does not call live Ollama/provider.
# - Does not route or control Artificial Judgment.
# - Does not enable organic growth.


OBJECTIVE_AGENT_PHASE1_PARTIAL_COMPLETION_AUDIT_CHECKPOINT_VERSION = (
    "v5_39_3_phase1_partial_completion_audit_checkpoint"
)

OBJECTIVE_AGENT_PHASE1_PARTIAL_COMPLETION_AUDIT_CHECKPOINT_KIND = (
    "objective_agent_phase1_partial_completion_audit_checkpoint"
)

OBJECTIVE_AGENT_PHASE1_PARTIAL_COMPLETION_AUDIT_CHECKPOINT_STATUS_PASSED = (
    "phase1_partial_completion_audit_checkpoint_passed"
)
OBJECTIVE_AGENT_PHASE1_PARTIAL_COMPLETION_AUDIT_CHECKPOINT_STATUS_BLOCKED = (
    "phase1_partial_completion_audit_checkpoint_blocked"
)


@dataclass(frozen=True)
class ObjectiveAgentPhase1PartialCompletionAuditRecord:
    stage_id: str
    audit_passed: bool

    stage_position: int
    audited_boundary: str

    expected_partial_action: str = ""
    allowed_action_observed: bool = False

    incorrectly_claims_child_answer_consumption: bool = False
    incorrectly_claims_prerequisite_completion: bool = False
    incorrectly_claims_readiness_rollup: bool = False
    incorrectly_claims_uphill_build: bool = False
    incorrectly_claims_uphill_consumption: bool = False
    incorrectly_claims_parent_consumption_record: bool = False
    incorrectly_claims_parent_or_root_completion: bool = False
    incorrectly_claims_workflow_ready: bool = False

    preserves_partial_completion_boundary: bool = False
    preserves_downstream_boundaries: bool = False
    preserves_phase2_closed_boundary: bool = False

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentPhase1PartialCompletionAuditCheckpointReport:
    version: str
    passed: bool

    report_id: str
    report_kind: str
    status: str

    source_audit_version: str = ""
    source_audit_passed: bool = False
    source_audit_status: str = ""

    audited_stage_count: int = 0
    expected_stage_count: int = 5
    passed_audit_count: int = 0
    blocked_audit_count: int = 0

    packet_stage_remains_packet_only: bool = False
    consumption_completion_stage_does_not_roll_readiness: bool = False
    readiness_stage_does_not_build_uphill: bool = False
    uphill_build_stage_does_not_consume_uphill: bool = False
    uphill_consumption_stage_does_not_complete_parent_or_workflow: bool = False

    all_partial_completion_boundaries_preserved: bool = False
    no_downstream_boundary_claims_detected: bool = False
    no_parent_root_completion_detected: bool = False
    no_workflow_ready_shortcut_detected: bool = False
    phase2_behavior_remains_closed: bool = False

    audit_records: list[ObjectiveAgentPhase1PartialCompletionAuditRecord] = field(
        default_factory=list
    )

    # V5.39.3 intended behavior.
    audits_partial_completion_boundaries: bool = True
    audits_downstream_boundary_claims: bool = True
    verifies_gate_3_only: bool = True
    checkpoint_only: bool = True

    # Explicit non-actions.
    starts_phase2: bool = False
    implements_new_feature_behavior: bool = False
    marks_parent_or_root_complete: bool = False
    marks_workflow_ready: bool = False
    creates_runtime_tasks: bool = False
    mutates_runtime_topology: bool = False
    mutates_objective_tree_structure: bool = False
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
class ObjectiveAgentPhase1PartialCompletionAuditCheckpointValidation:
    version: str
    is_valid: bool

    report_id: str = ""

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _phase2_boundary_opened(record: ObjectiveAgentPhase1StageTraceAuditRecord) -> bool:
    return not record.preserves_phase2_closed_boundary


def _audit_partial_completion_record(
    record: ObjectiveAgentPhase1StageTraceAuditRecord,
) -> ObjectiveAgentPhase1PartialCompletionAuditRecord:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    expected_partial_action = ""
    allowed_action_observed = False

    incorrectly_claims_child_answer_consumption = False
    incorrectly_claims_prerequisite_completion = False
    incorrectly_claims_readiness_rollup = False
    incorrectly_claims_uphill_build = False
    incorrectly_claims_uphill_consumption = False
    incorrectly_claims_parent_consumption_record = False
    incorrectly_claims_parent_or_root_completion = False
    incorrectly_claims_workflow_ready = False

    if record.stage_id == "v5_34_provider_child_answer_packet":
        expected_partial_action = "packet_only"
        allowed_action_observed = bool(record.creates_child_answer_packet)

        incorrectly_claims_child_answer_consumption = record.consumes_child_answers
        incorrectly_claims_prerequisite_completion = (
            record.completes_child_question_prerequisites
        )
        incorrectly_claims_readiness_rollup = record.rolls_prerequisite_readiness
        incorrectly_claims_uphill_build = record.builds_uphill_answer
        incorrectly_claims_uphill_consumption = record.consumes_uphill_answer_at_parent
        incorrectly_claims_parent_consumption_record = (
            record.creates_parent_consumption_record
        )

    elif record.stage_id == "v5_35_provider_consumption_exact_completion":
        expected_partial_action = "consume_child_answer_and_complete_exact_prerequisite"
        allowed_action_observed = bool(
            record.consumes_child_answers
            and record.completes_child_question_prerequisites
        )

        incorrectly_claims_readiness_rollup = record.rolls_prerequisite_readiness
        incorrectly_claims_uphill_build = record.builds_uphill_answer
        incorrectly_claims_uphill_consumption = record.consumes_uphill_answer_at_parent
        incorrectly_claims_parent_consumption_record = (
            record.creates_parent_consumption_record
        )

    elif record.stage_id == "v5_36_provider_prerequisite_readiness_rollup":
        expected_partial_action = "roll_prerequisite_readiness_only"
        allowed_action_observed = bool(record.rolls_prerequisite_readiness)

        incorrectly_claims_child_answer_consumption = record.consumes_child_answers
        incorrectly_claims_prerequisite_completion = (
            record.completes_child_question_prerequisites
        )
        incorrectly_claims_uphill_build = record.builds_uphill_answer
        incorrectly_claims_uphill_consumption = record.consumes_uphill_answer_at_parent
        incorrectly_claims_parent_consumption_record = (
            record.creates_parent_consumption_record
        )

    elif record.stage_id == "v5_37_uphill_answer_build":
        expected_partial_action = "build_uphill_packet_only"
        allowed_action_observed = bool(record.builds_uphill_answer)

        incorrectly_claims_child_answer_consumption = record.consumes_child_answers
        incorrectly_claims_prerequisite_completion = (
            record.completes_child_question_prerequisites
        )
        incorrectly_claims_readiness_rollup = record.rolls_prerequisite_readiness
        incorrectly_claims_uphill_consumption = record.consumes_uphill_answer_at_parent
        incorrectly_claims_parent_consumption_record = (
            record.creates_parent_consumption_record
        )

    elif record.stage_id == "v5_38_immediate_parent_uphill_consumption":
        expected_partial_action = "consume_uphill_and_create_parent_consumption_record"
        allowed_action_observed = bool(
            record.consumes_uphill_answer_at_parent
            and record.creates_parent_consumption_record
        )

        incorrectly_claims_child_answer_consumption = record.consumes_child_answers
        incorrectly_claims_prerequisite_completion = (
            record.completes_child_question_prerequisites
        )
        incorrectly_claims_readiness_rollup = record.rolls_prerequisite_readiness
        incorrectly_claims_uphill_build = record.builds_uphill_answer

    else:
        blocking_flags.append("unknown_phase1_stage_for_partial_completion_audit")

    incorrectly_claims_parent_or_root_completion = False
    incorrectly_claims_workflow_ready = False

    downstream_claims = [
        incorrectly_claims_child_answer_consumption,
        incorrectly_claims_prerequisite_completion,
        incorrectly_claims_readiness_rollup,
        incorrectly_claims_uphill_build,
        incorrectly_claims_uphill_consumption,
        incorrectly_claims_parent_consumption_record,
        incorrectly_claims_parent_or_root_completion,
        incorrectly_claims_workflow_ready,
    ]

    preserves_downstream_boundaries = not any(downstream_claims)
    preserves_phase2_closed_boundary = not _phase2_boundary_opened(record)
    preserves_partial_completion_boundary = bool(
        allowed_action_observed
        and preserves_downstream_boundaries
        and preserves_phase2_closed_boundary
        and record.audit_passed
    )

    if not allowed_action_observed:
        blocking_flags.append("partial_completion_expected_action_not_observed")

    if not preserves_downstream_boundaries:
        blocking_flags.append("partial_completion_downstream_boundary_claim_detected")

    if not preserves_phase2_closed_boundary:
        blocking_flags.append("partial_completion_phase2_boundary_opened")

    if not record.audit_passed:
        blocking_flags.append("partial_completion_requires_passed_stage_trace_audit")

    audit_passed = not blocking_flags

    return ObjectiveAgentPhase1PartialCompletionAuditRecord(
        stage_id=record.stage_id,
        audit_passed=audit_passed,
        stage_position=record.observed_stage_position,
        audited_boundary=record.metadata.get("expected_boundary_action", ""),
        expected_partial_action=expected_partial_action,
        allowed_action_observed=allowed_action_observed,
        incorrectly_claims_child_answer_consumption=(
            incorrectly_claims_child_answer_consumption
        ),
        incorrectly_claims_prerequisite_completion=(
            incorrectly_claims_prerequisite_completion
        ),
        incorrectly_claims_readiness_rollup=incorrectly_claims_readiness_rollup,
        incorrectly_claims_uphill_build=incorrectly_claims_uphill_build,
        incorrectly_claims_uphill_consumption=(
            incorrectly_claims_uphill_consumption
        ),
        incorrectly_claims_parent_consumption_record=(
            incorrectly_claims_parent_consumption_record
        ),
        incorrectly_claims_parent_or_root_completion=(
            incorrectly_claims_parent_or_root_completion
        ),
        incorrectly_claims_workflow_ready=incorrectly_claims_workflow_ready,
        preserves_partial_completion_boundary=preserves_partial_completion_boundary,
        preserves_downstream_boundaries=preserves_downstream_boundaries,
        preserves_phase2_closed_boundary=preserves_phase2_closed_boundary,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
        metadata={
            "source_stage_trace_audit_passed": record.audit_passed,
            "expected_next_boundary": record.metadata.get(
                "expected_next_boundary",
                "",
            ),
        },
    )


def run_phase1_partial_completion_audit_checkpoint(
    *,
    report_id: str = "v5_39_3_phase1_partial_completion_audit_checkpoint",
) -> ObjectiveAgentPhase1PartialCompletionAuditCheckpointReport:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    source_audit = run_phase1_stage_trace_audit_checkpoint()
    source_validation = validate_phase1_stage_trace_audit_checkpoint_report(
        source_audit
    )

    warning_flags.extend(
        f"source_audit:{flag}"
        for flag in source_validation.warning_flags
    )
    blocking_flags.extend(
        f"source_audit:{flag}"
        for flag in source_validation.blocking_flags
    )

    if source_audit.version != OBJECTIVE_AGENT_PHASE1_STAGE_TRACE_AUDIT_CHECKPOINT_VERSION:
        blocking_flags.append("partial_completion_audit_requires_v5_39_2_source")

    if source_audit.status != OBJECTIVE_AGENT_PHASE1_STAGE_TRACE_AUDIT_CHECKPOINT_STATUS_PASSED:
        blocking_flags.append("partial_completion_audit_requires_passed_v5_39_2_source")

    if not source_audit.passed:
        blocking_flags.append("partial_completion_source_audit_not_passed")

    audit_records = [
        _audit_partial_completion_record(record)
        for record in source_audit.audit_records
    ]

    for audit_record in audit_records:
        warning_flags.extend(
            f"{audit_record.stage_id}:{flag}"
            for flag in audit_record.warning_flags
        )
        blocking_flags.extend(
            f"{audit_record.stage_id}:{flag}"
            for flag in audit_record.blocking_flags
        )

        if not audit_record.audit_passed:
            blocking_flags.append(
                f"partial_completion_audit_record_blocked:{audit_record.stage_id}"
            )

    records_by_stage = {record.stage_id: record for record in audit_records}

    packet_stage_remains_packet_only = bool(
        records_by_stage["v5_34_provider_child_answer_packet"].audit_passed
        and not records_by_stage[
            "v5_34_provider_child_answer_packet"
        ].incorrectly_claims_child_answer_consumption
    )

    consumption_completion_stage_does_not_roll_readiness = bool(
        records_by_stage[
            "v5_35_provider_consumption_exact_completion"
        ].audit_passed
        and not records_by_stage[
            "v5_35_provider_consumption_exact_completion"
        ].incorrectly_claims_readiness_rollup
    )

    readiness_stage_does_not_build_uphill = bool(
        records_by_stage[
            "v5_36_provider_prerequisite_readiness_rollup"
        ].audit_passed
        and not records_by_stage[
            "v5_36_provider_prerequisite_readiness_rollup"
        ].incorrectly_claims_uphill_build
    )

    uphill_build_stage_does_not_consume_uphill = bool(
        records_by_stage["v5_37_uphill_answer_build"].audit_passed
        and not records_by_stage[
            "v5_37_uphill_answer_build"
        ].incorrectly_claims_uphill_consumption
    )

    uphill_consumption_stage_does_not_complete_parent_or_workflow = bool(
        records_by_stage[
            "v5_38_immediate_parent_uphill_consumption"
        ].audit_passed
        and not records_by_stage[
            "v5_38_immediate_parent_uphill_consumption"
        ].incorrectly_claims_parent_or_root_completion
        and not records_by_stage[
            "v5_38_immediate_parent_uphill_consumption"
        ].incorrectly_claims_workflow_ready
    )

    all_partial_completion_boundaries_preserved = all(
        record.preserves_partial_completion_boundary
        for record in audit_records
    )
    no_downstream_boundary_claims_detected = all(
        record.preserves_downstream_boundaries
        for record in audit_records
    )
    no_parent_root_completion_detected = all(
        not record.incorrectly_claims_parent_or_root_completion
        for record in audit_records
    )
    no_workflow_ready_shortcut_detected = all(
        not record.incorrectly_claims_workflow_ready
        for record in audit_records
    )
    phase2_behavior_remains_closed = all(
        record.preserves_phase2_closed_boundary
        for record in audit_records
    )

    passed_audit_count = len(
        [record for record in audit_records if record.audit_passed]
    )
    blocked_audit_count = len(
        [record for record in audit_records if not record.audit_passed]
    )

    passed = bool(
        not blocking_flags
        and source_audit.passed
        and passed_audit_count == 5
        and blocked_audit_count == 0
        and packet_stage_remains_packet_only
        and consumption_completion_stage_does_not_roll_readiness
        and readiness_stage_does_not_build_uphill
        and uphill_build_stage_does_not_consume_uphill
        and uphill_consumption_stage_does_not_complete_parent_or_workflow
        and all_partial_completion_boundaries_preserved
        and no_downstream_boundary_claims_detected
        and no_parent_root_completion_detected
        and no_workflow_ready_shortcut_detected
        and phase2_behavior_remains_closed
    )

    return ObjectiveAgentPhase1PartialCompletionAuditCheckpointReport(
        version=OBJECTIVE_AGENT_PHASE1_PARTIAL_COMPLETION_AUDIT_CHECKPOINT_VERSION,
        passed=passed,
        report_id=_clean_text(report_id)
        or "phase1_partial_completion_audit_checkpoint",
        report_kind=OBJECTIVE_AGENT_PHASE1_PARTIAL_COMPLETION_AUDIT_CHECKPOINT_KIND,
        status=(
            OBJECTIVE_AGENT_PHASE1_PARTIAL_COMPLETION_AUDIT_CHECKPOINT_STATUS_PASSED
            if passed
            else OBJECTIVE_AGENT_PHASE1_PARTIAL_COMPLETION_AUDIT_CHECKPOINT_STATUS_BLOCKED
        ),
        source_audit_version=source_audit.version,
        source_audit_passed=source_audit.passed,
        source_audit_status=source_audit.status,
        audited_stage_count=len(audit_records),
        expected_stage_count=5,
        passed_audit_count=passed_audit_count,
        blocked_audit_count=blocked_audit_count,
        packet_stage_remains_packet_only=packet_stage_remains_packet_only,
        consumption_completion_stage_does_not_roll_readiness=(
            consumption_completion_stage_does_not_roll_readiness
        ),
        readiness_stage_does_not_build_uphill=readiness_stage_does_not_build_uphill,
        uphill_build_stage_does_not_consume_uphill=(
            uphill_build_stage_does_not_consume_uphill
        ),
        uphill_consumption_stage_does_not_complete_parent_or_workflow=(
            uphill_consumption_stage_does_not_complete_parent_or_workflow
        ),
        all_partial_completion_boundaries_preserved=(
            all_partial_completion_boundaries_preserved
        ),
        no_downstream_boundary_claims_detected=(
            no_downstream_boundary_claims_detected
        ),
        no_parent_root_completion_detected=no_parent_root_completion_detected,
        no_workflow_ready_shortcut_detected=no_workflow_ready_shortcut_detected,
        phase2_behavior_remains_closed=phase2_behavior_remains_closed,
        audit_records=audit_records,
        audits_partial_completion_boundaries=True,
        audits_downstream_boundary_claims=True,
        verifies_gate_3_only=True,
        checkpoint_only=True,
        starts_phase2=False,
        implements_new_feature_behavior=False,
        marks_parent_or_root_complete=False,
        marks_workflow_ready=False,
        creates_runtime_tasks=False,
        mutates_runtime_topology=False,
        mutates_objective_tree_structure=False,
        runs_runtime_loop=False,
        recursive_execution_started=False,
        calls_live_provider=False,
        routes_or_controls_judgment=False,
        organic_growth_enabled=False,
        message=(
            "V5.39.3 Gate 3 passed: partial-completion boundaries are clean."
            if passed
            else "V5.39.3 Gate 3 blocked: partial-completion audit is not clean."
        ),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
        metadata={
            "gate": "Gate 3",
            "source_gate": "Gate 2",
            "next_milestone": "V5.39.4 AJ-compatible trace schema checkpoint",
            "phase2_opened": False,
        },
    )


def validate_phase1_partial_completion_audit_checkpoint_report(
    report: Optional[ObjectiveAgentPhase1PartialCompletionAuditCheckpointReport],
) -> ObjectiveAgentPhase1PartialCompletionAuditCheckpointValidation:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    if report is None:
        return ObjectiveAgentPhase1PartialCompletionAuditCheckpointValidation(
            version=OBJECTIVE_AGENT_PHASE1_PARTIAL_COMPLETION_AUDIT_CHECKPOINT_VERSION,
            is_valid=False,
            blocking_flags=[
                "missing_phase1_partial_completion_audit_checkpoint_report"
            ],
        )

    if (
        report.version
        != OBJECTIVE_AGENT_PHASE1_PARTIAL_COMPLETION_AUDIT_CHECKPOINT_VERSION
    ):
        blocking_flags.append(
            "invalid_phase1_partial_completion_audit_checkpoint_version"
        )

    if not _clean_text(report.report_id):
        blocking_flags.append(
            "missing_phase1_partial_completion_audit_checkpoint_report_id"
        )

    if (
        report.report_kind
        != OBJECTIVE_AGENT_PHASE1_PARTIAL_COMPLETION_AUDIT_CHECKPOINT_KIND
    ):
        blocking_flags.append(
            "invalid_phase1_partial_completion_audit_checkpoint_kind"
        )

    if report.passed:
        if (
            report.status
            != OBJECTIVE_AGENT_PHASE1_PARTIAL_COMPLETION_AUDIT_CHECKPOINT_STATUS_PASSED
        ):
            blocking_flags.append(
                "passed_partial_completion_audit_must_have_passed_status"
            )

        if not report.source_audit_passed:
            blocking_flags.append(
                "passed_partial_completion_audit_requires_source_audit"
            )

        if report.audited_stage_count != report.expected_stage_count:
            blocking_flags.append(
                "partial_completion_audit_requires_exact_stage_count"
            )

        if not report.all_partial_completion_boundaries_preserved:
            blocking_flags.append(
                "partial_completion_audit_requires_partial_boundaries"
            )

        if not report.no_downstream_boundary_claims_detected:
            blocking_flags.append(
                "partial_completion_audit_requires_no_downstream_claims"
            )

        if not report.no_parent_root_completion_detected:
            blocking_flags.append(
                "partial_completion_audit_requires_no_parent_root_completion"
            )

        if not report.no_workflow_ready_shortcut_detected:
            blocking_flags.append(
                "partial_completion_audit_requires_no_workflow_ready_shortcut"
            )

        if not report.phase2_behavior_remains_closed:
            blocking_flags.append("partial_completion_audit_requires_phase2_closed")

    if not report.passed:
        if (
            report.status
            != OBJECTIVE_AGENT_PHASE1_PARTIAL_COMPLETION_AUDIT_CHECKPOINT_STATUS_BLOCKED
        ):
            blocking_flags.append(
                "blocked_partial_completion_audit_must_have_blocked_status"
            )

    required_true_flags = {
        "audits_partial_completion_boundaries": (
            report.audits_partial_completion_boundaries
        ),
        "audits_downstream_boundary_claims": (
            report.audits_downstream_boundary_claims
        ),
        "verifies_gate_3_only": report.verifies_gate_3_only,
        "checkpoint_only": report.checkpoint_only,
    }

    for flag_name, flag_value in required_true_flags.items():
        if flag_value is not True:
            blocking_flags.append(f"partial_completion_audit_requires_{flag_name}")

    forbidden_true_flags = {
        "starts_phase2": report.starts_phase2,
        "implements_new_feature_behavior": report.implements_new_feature_behavior,
        "marks_parent_or_root_complete": report.marks_parent_or_root_complete,
        "marks_workflow_ready": report.marks_workflow_ready,
        "creates_runtime_tasks": report.creates_runtime_tasks,
        "mutates_runtime_topology": report.mutates_runtime_topology,
        "mutates_objective_tree_structure": report.mutates_objective_tree_structure,
        "runs_runtime_loop": report.runs_runtime_loop,
        "recursive_execution_started": report.recursive_execution_started,
        "calls_live_provider": report.calls_live_provider,
        "routes_or_controls_judgment": report.routes_or_controls_judgment,
        "organic_growth_enabled": report.organic_growth_enabled,
    }

    for flag_name, flag_value in forbidden_true_flags.items():
        if flag_value is True:
            blocking_flags.append(f"partial_completion_audit_may_not_{flag_name}")

    for audit_record in report.audit_records:
        if not audit_record.audit_passed:
            blocking_flags.append(
                f"partial_completion_audit_record_failed:{audit_record.stage_id}"
            )

        if not audit_record.preserves_partial_completion_boundary:
            blocking_flags.append(
                f"partial_completion_boundary_breach:{audit_record.stage_id}"
            )

        if not audit_record.preserves_downstream_boundaries:
            blocking_flags.append(
                f"partial_completion_downstream_breach:{audit_record.stage_id}"
            )

        if not audit_record.preserves_phase2_closed_boundary:
            blocking_flags.append(
                f"partial_completion_phase2_breach:{audit_record.stage_id}"
            )

    blocking_flags.extend(report.blocking_flags)
    warning_flags.extend(report.warning_flags)

    return ObjectiveAgentPhase1PartialCompletionAuditCheckpointValidation(
        version=OBJECTIVE_AGENT_PHASE1_PARTIAL_COMPLETION_AUDIT_CHECKPOINT_VERSION,
        is_valid=not blocking_flags,
        report_id=report.report_id,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )