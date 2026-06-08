from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from objective_agent_phase1_backbone_integration_checkpoint import (
    OBJECTIVE_AGENT_PHASE1_BACKBONE_INTEGRATION_CHECKPOINT_STATUS_PASSED,
    OBJECTIVE_AGENT_PHASE1_BACKBONE_INTEGRATION_CHECKPOINT_VERSION,
    ObjectiveAgentPhase1BackboneIntegrationStageRecord,
    run_phase1_backbone_integration_checkpoint,
    validate_phase1_backbone_integration_checkpoint_report,
)


# ============================================================
# PROJECT CRANKSHAFT V5.39.2
# PHASE 1 STAGE TRACE AUDIT CHECKPOINT
# ============================================================
#
# What this module does:
# - Audits the V5.39.1 full backbone checkpoint stage records.
# - Confirms every Phase 1 backbone stage has an explicit stage id,
#   stage label, boundary version, boundary status, expected position,
#   boundary action, and next-boundary handoff.
# - Confirms the stages are ordered and distinct.
# - Confirms boundary action flags match the intended stage.
# - Confirms no stage opens shortcut completion, Phase 2 behavior, runtime
#   topology mutation, ObjectiveTree mutation, live provider calls, Judgment
#   routing, or organic growth.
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


OBJECTIVE_AGENT_PHASE1_STAGE_TRACE_AUDIT_CHECKPOINT_VERSION = (
    "v5_39_2_phase1_stage_trace_audit_checkpoint"
)

OBJECTIVE_AGENT_PHASE1_STAGE_TRACE_AUDIT_CHECKPOINT_KIND = (
    "objective_agent_phase1_stage_trace_audit_checkpoint"
)

OBJECTIVE_AGENT_PHASE1_STAGE_TRACE_AUDIT_CHECKPOINT_STATUS_PASSED = (
    "phase1_stage_trace_audit_checkpoint_passed"
)
OBJECTIVE_AGENT_PHASE1_STAGE_TRACE_AUDIT_CHECKPOINT_STATUS_BLOCKED = (
    "phase1_stage_trace_audit_checkpoint_blocked"
)


EXPECTED_PHASE1_STAGE_TRACE_ORDER = [
    "v5_34_provider_child_answer_packet",
    "v5_35_provider_consumption_exact_completion",
    "v5_36_provider_prerequisite_readiness_rollup",
    "v5_37_uphill_answer_build",
    "v5_38_immediate_parent_uphill_consumption",
]

EXPECTED_PHASE1_STAGE_BOUNDARY_ACTIONS = {
    "v5_34_provider_child_answer_packet": "create_child_answer_packet",
    "v5_35_provider_consumption_exact_completion": (
        "consume_child_answer_and_complete_exact_prerequisite"
    ),
    "v5_36_provider_prerequisite_readiness_rollup": (
        "roll_prerequisite_readiness"
    ),
    "v5_37_uphill_answer_build": "build_uphill_answer_packet",
    "v5_38_immediate_parent_uphill_consumption": (
        "consume_uphill_answer_at_parent"
    ),
}

EXPECTED_PHASE1_STAGE_NEXT_BOUNDARIES = {
    "v5_34_provider_child_answer_packet": "provider_child_answer_consumption",
    "v5_35_provider_consumption_exact_completion": (
        "provider_prerequisite_readiness_rollup"
    ),
    "v5_36_provider_prerequisite_readiness_rollup": "uphill_answer_build",
    "v5_37_uphill_answer_build": (
        "immediate_parent_uphill_answer_consumption"
    ),
    "v5_38_immediate_parent_uphill_consumption": "phase1_signoff_gate",
}


@dataclass(frozen=True)
class ObjectiveAgentPhase1StageTraceAuditRecord:
    stage_id: str
    audit_passed: bool

    expected_stage_position: int
    observed_stage_position: int

    has_stage_label: bool = False
    has_boundary_version: bool = False
    has_boundary_status: bool = False
    has_expected_boundary_action: bool = False
    has_expected_next_boundary: bool = False

    boundary_action_matches_expected: bool = False
    next_boundary_matches_expected: bool = False
    stage_passed_source_checkpoint: bool = False

    creates_child_answer_packet: bool = False
    consumes_child_answers: bool = False
    completes_child_question_prerequisites: bool = False
    rolls_prerequisite_readiness: bool = False
    builds_uphill_answer: bool = False
    consumes_uphill_answer_at_parent: bool = False
    creates_parent_consumption_record: bool = False

    action_flags_match_stage: bool = False
    preserves_no_shortcut_boundary: bool = False
    preserves_phase2_closed_boundary: bool = False

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentPhase1StageTraceAuditCheckpointReport:
    version: str
    passed: bool

    report_id: str
    report_kind: str
    status: str

    source_checkpoint_version: str = ""
    source_checkpoint_passed: bool = False
    source_checkpoint_status: str = ""

    audited_stage_count: int = 0
    expected_stage_count: int = 5
    passed_audit_count: int = 0
    blocked_audit_count: int = 0

    stage_order_valid: bool = False
    stage_ids_distinct: bool = False
    all_stage_trace_fields_present: bool = False
    all_boundary_actions_match_expected: bool = False
    all_next_boundaries_match_expected: bool = False
    all_stage_action_flags_match_expected: bool = False

    no_shortcut_mutations_detected: bool = False
    phase2_behavior_remains_closed: bool = False

    audit_records: list[ObjectiveAgentPhase1StageTraceAuditRecord] = field(
        default_factory=list
    )

    # V5.39.2 intended behavior.
    audits_stage_trace_schema: bool = True
    audits_stage_order: bool = True
    audits_stage_boundaries: bool = True
    verifies_gate_2_only: bool = True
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
class ObjectiveAgentPhase1StageTraceAuditCheckpointValidation:
    version: str
    is_valid: bool

    report_id: str = ""

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _stage_has_shortcut_or_phase2_mutation(
    stage: ObjectiveAgentPhase1BackboneIntegrationStageRecord,
) -> bool:
    return any(
        [
            stage.marks_parent_or_root_complete,
            stage.marks_workflow_ready,
            stage.creates_runtime_tasks,
            stage.mutates_runtime_topology,
            stage.mutates_objective_tree_structure,
            stage.recursive_execution_started,
            stage.calls_live_provider,
            stage.routes_or_controls_judgment,
            stage.organic_growth_enabled,
        ]
    )


def _stage_action_flags_match_expected(
    stage: ObjectiveAgentPhase1BackboneIntegrationStageRecord,
) -> bool:
    if stage.stage_id == "v5_34_provider_child_answer_packet":
        return bool(
            stage.creates_child_answer_packet
            and not stage.consumes_child_answers
            and not stage.completes_child_question_prerequisites
            and not stage.rolls_prerequisite_readiness
            and not stage.builds_uphill_answer
            and not stage.consumes_uphill_answer_at_parent
        )

    if stage.stage_id == "v5_35_provider_consumption_exact_completion":
        return bool(
            not stage.creates_child_answer_packet
            and stage.consumes_child_answers
            and stage.completes_child_question_prerequisites
            and not stage.rolls_prerequisite_readiness
            and not stage.builds_uphill_answer
            and not stage.consumes_uphill_answer_at_parent
        )

    if stage.stage_id == "v5_36_provider_prerequisite_readiness_rollup":
        return bool(
            not stage.creates_child_answer_packet
            and not stage.consumes_child_answers
            and not stage.completes_child_question_prerequisites
            and stage.rolls_prerequisite_readiness
            and not stage.builds_uphill_answer
            and not stage.consumes_uphill_answer_at_parent
        )

    if stage.stage_id == "v5_37_uphill_answer_build":
        return bool(
            not stage.creates_child_answer_packet
            and not stage.consumes_child_answers
            and not stage.completes_child_question_prerequisites
            and not stage.rolls_prerequisite_readiness
            and stage.builds_uphill_answer
            and not stage.consumes_uphill_answer_at_parent
        )

    if stage.stage_id == "v5_38_immediate_parent_uphill_consumption":
        return bool(
            not stage.creates_child_answer_packet
            and not stage.consumes_child_answers
            and not stage.completes_child_question_prerequisites
            and not stage.rolls_prerequisite_readiness
            and not stage.builds_uphill_answer
            and stage.consumes_uphill_answer_at_parent
            and stage.creates_parent_consumption_record
        )

    return False


def _audit_stage_record(
    stage: ObjectiveAgentPhase1BackboneIntegrationStageRecord,
) -> ObjectiveAgentPhase1StageTraceAuditRecord:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    expected_position = (
        EXPECTED_PHASE1_STAGE_TRACE_ORDER.index(stage.stage_id) + 1
        if stage.stage_id in EXPECTED_PHASE1_STAGE_TRACE_ORDER
        else 0
    )

    has_stage_label = bool(_clean_text(stage.stage_label))
    has_boundary_version = bool(_clean_text(stage.boundary_version))
    has_boundary_status = bool(_clean_text(stage.boundary_status))
    has_expected_boundary_action = bool(_clean_text(stage.expected_boundary_action))
    has_expected_next_boundary = bool(_clean_text(stage.expected_next_boundary))

    expected_action = EXPECTED_PHASE1_STAGE_BOUNDARY_ACTIONS.get(stage.stage_id, "")
    expected_next = EXPECTED_PHASE1_STAGE_NEXT_BOUNDARIES.get(stage.stage_id, "")

    boundary_action_matches_expected = bool(
        expected_action
        and stage.expected_boundary_action == expected_action
    )
    next_boundary_matches_expected = bool(
        expected_next
        and stage.expected_next_boundary == expected_next
    )

    action_flags_match_stage = _stage_action_flags_match_expected(stage)
    preserves_no_shortcut_boundary = not any(
        [
            stage.marks_parent_or_root_complete,
            stage.marks_workflow_ready,
        ]
    )
    preserves_phase2_closed_boundary = not _stage_has_shortcut_or_phase2_mutation(
        stage
    )

    required_booleans = {
        "has_stage_label": has_stage_label,
        "has_boundary_version": has_boundary_version,
        "has_boundary_status": has_boundary_status,
        "has_expected_boundary_action": has_expected_boundary_action,
        "has_expected_next_boundary": has_expected_next_boundary,
        "boundary_action_matches_expected": boundary_action_matches_expected,
        "next_boundary_matches_expected": next_boundary_matches_expected,
        "stage_passed_source_checkpoint": stage.passed,
        "action_flags_match_stage": action_flags_match_stage,
        "preserves_no_shortcut_boundary": preserves_no_shortcut_boundary,
        "preserves_phase2_closed_boundary": preserves_phase2_closed_boundary,
    }

    for flag_name, flag_value in required_booleans.items():
        if not flag_value:
            blocking_flags.append(f"stage_trace_audit_failed:{flag_name}")

    audit_passed = not blocking_flags

    return ObjectiveAgentPhase1StageTraceAuditRecord(
        stage_id=stage.stage_id,
        audit_passed=audit_passed,
        expected_stage_position=expected_position,
        observed_stage_position=stage.expected_stage_position,
        has_stage_label=has_stage_label,
        has_boundary_version=has_boundary_version,
        has_boundary_status=has_boundary_status,
        has_expected_boundary_action=has_expected_boundary_action,
        has_expected_next_boundary=has_expected_next_boundary,
        boundary_action_matches_expected=boundary_action_matches_expected,
        next_boundary_matches_expected=next_boundary_matches_expected,
        stage_passed_source_checkpoint=stage.passed,
        creates_child_answer_packet=stage.creates_child_answer_packet,
        consumes_child_answers=stage.consumes_child_answers,
        completes_child_question_prerequisites=(
            stage.completes_child_question_prerequisites
        ),
        rolls_prerequisite_readiness=stage.rolls_prerequisite_readiness,
        builds_uphill_answer=stage.builds_uphill_answer,
        consumes_uphill_answer_at_parent=stage.consumes_uphill_answer_at_parent,
        creates_parent_consumption_record=stage.creates_parent_consumption_record,
        action_flags_match_stage=action_flags_match_stage,
        preserves_no_shortcut_boundary=preserves_no_shortcut_boundary,
        preserves_phase2_closed_boundary=preserves_phase2_closed_boundary,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
        metadata={
            "expected_boundary_action": expected_action,
            "expected_next_boundary": expected_next,
        },
    )


def run_phase1_stage_trace_audit_checkpoint(
    *,
    report_id: str = "v5_39_2_phase1_stage_trace_audit_checkpoint",
) -> ObjectiveAgentPhase1StageTraceAuditCheckpointReport:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    source_checkpoint = run_phase1_backbone_integration_checkpoint()
    source_validation = validate_phase1_backbone_integration_checkpoint_report(
        source_checkpoint
    )

    warning_flags.extend(
        f"source_checkpoint:{flag}"
        for flag in source_validation.warning_flags
    )
    blocking_flags.extend(
        f"source_checkpoint:{flag}"
        for flag in source_validation.blocking_flags
    )

    if source_checkpoint.version != (
        OBJECTIVE_AGENT_PHASE1_BACKBONE_INTEGRATION_CHECKPOINT_VERSION
    ):
        blocking_flags.append("stage_trace_audit_requires_v5_39_1_source")

    if source_checkpoint.status != (
        OBJECTIVE_AGENT_PHASE1_BACKBONE_INTEGRATION_CHECKPOINT_STATUS_PASSED
    ):
        blocking_flags.append("stage_trace_audit_requires_passed_v5_39_1_source")

    if not source_checkpoint.passed:
        blocking_flags.append("stage_trace_audit_source_checkpoint_not_passed")

    stage_records = list(source_checkpoint.stage_records)
    audit_records = [_audit_stage_record(stage) for stage in stage_records]

    observed_order = [stage.stage_id for stage in stage_records]
    stage_order_valid = observed_order == EXPECTED_PHASE1_STAGE_TRACE_ORDER
    stage_ids_distinct = len(observed_order) == len(set(observed_order))

    if not stage_order_valid:
        blocking_flags.append("stage_trace_audit_stage_order_invalid")

    if not stage_ids_distinct:
        blocking_flags.append("stage_trace_audit_stage_ids_not_distinct")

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
                f"stage_trace_audit_record_blocked:{audit_record.stage_id}"
            )

    passed_audit_count = len(
        [audit_record for audit_record in audit_records if audit_record.audit_passed]
    )
    blocked_audit_count = len(
        [audit_record for audit_record in audit_records if not audit_record.audit_passed]
    )

    all_stage_trace_fields_present = all(
        [
            audit_record.has_stage_label
            and audit_record.has_boundary_version
            and audit_record.has_boundary_status
            and audit_record.has_expected_boundary_action
            and audit_record.has_expected_next_boundary
            for audit_record in audit_records
        ]
    )

    all_boundary_actions_match_expected = all(
        audit_record.boundary_action_matches_expected
        for audit_record in audit_records
    )
    all_next_boundaries_match_expected = all(
        audit_record.next_boundary_matches_expected
        for audit_record in audit_records
    )
    all_stage_action_flags_match_expected = all(
        audit_record.action_flags_match_stage
        for audit_record in audit_records
    )

    no_shortcut_mutations_detected = all(
        audit_record.preserves_no_shortcut_boundary
        for audit_record in audit_records
    )
    phase2_behavior_remains_closed = all(
        audit_record.preserves_phase2_closed_boundary
        for audit_record in audit_records
    )

    passed = bool(
        not blocking_flags
        and source_checkpoint.passed
        and stage_order_valid
        and stage_ids_distinct
        and passed_audit_count == len(EXPECTED_PHASE1_STAGE_TRACE_ORDER)
        and blocked_audit_count == 0
        and all_stage_trace_fields_present
        and all_boundary_actions_match_expected
        and all_next_boundaries_match_expected
        and all_stage_action_flags_match_expected
        and no_shortcut_mutations_detected
        and phase2_behavior_remains_closed
    )

    return ObjectiveAgentPhase1StageTraceAuditCheckpointReport(
        version=OBJECTIVE_AGENT_PHASE1_STAGE_TRACE_AUDIT_CHECKPOINT_VERSION,
        passed=passed,
        report_id=_clean_text(report_id)
        or "phase1_stage_trace_audit_checkpoint",
        report_kind=OBJECTIVE_AGENT_PHASE1_STAGE_TRACE_AUDIT_CHECKPOINT_KIND,
        status=(
            OBJECTIVE_AGENT_PHASE1_STAGE_TRACE_AUDIT_CHECKPOINT_STATUS_PASSED
            if passed
            else OBJECTIVE_AGENT_PHASE1_STAGE_TRACE_AUDIT_CHECKPOINT_STATUS_BLOCKED
        ),
        source_checkpoint_version=source_checkpoint.version,
        source_checkpoint_passed=source_checkpoint.passed,
        source_checkpoint_status=source_checkpoint.status,
        audited_stage_count=len(audit_records),
        expected_stage_count=len(EXPECTED_PHASE1_STAGE_TRACE_ORDER),
        passed_audit_count=passed_audit_count,
        blocked_audit_count=blocked_audit_count,
        stage_order_valid=stage_order_valid,
        stage_ids_distinct=stage_ids_distinct,
        all_stage_trace_fields_present=all_stage_trace_fields_present,
        all_boundary_actions_match_expected=all_boundary_actions_match_expected,
        all_next_boundaries_match_expected=all_next_boundaries_match_expected,
        all_stage_action_flags_match_expected=all_stage_action_flags_match_expected,
        no_shortcut_mutations_detected=no_shortcut_mutations_detected,
        phase2_behavior_remains_closed=phase2_behavior_remains_closed,
        audit_records=audit_records,
        audits_stage_trace_schema=True,
        audits_stage_order=True,
        audits_stage_boundaries=True,
        verifies_gate_2_only=True,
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
            "V5.39.2 Gate 2 passed: Phase 1 stage trace audit is complete."
            if passed
            else "V5.39.2 Gate 2 blocked: Phase 1 stage trace audit is not clean."
        ),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
        metadata={
            "gate": "Gate 2",
            "source_gate": "Gate 1",
            "next_milestone": "V5.39.3 partial-completion audit checkpoint",
            "phase2_opened": False,
        },
    )


def validate_phase1_stage_trace_audit_checkpoint_report(
    report: Optional[ObjectiveAgentPhase1StageTraceAuditCheckpointReport],
) -> ObjectiveAgentPhase1StageTraceAuditCheckpointValidation:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    if report is None:
        return ObjectiveAgentPhase1StageTraceAuditCheckpointValidation(
            version=OBJECTIVE_AGENT_PHASE1_STAGE_TRACE_AUDIT_CHECKPOINT_VERSION,
            is_valid=False,
            blocking_flags=["missing_phase1_stage_trace_audit_checkpoint_report"],
        )

    if report.version != OBJECTIVE_AGENT_PHASE1_STAGE_TRACE_AUDIT_CHECKPOINT_VERSION:
        blocking_flags.append("invalid_phase1_stage_trace_audit_checkpoint_version")

    if not _clean_text(report.report_id):
        blocking_flags.append("missing_phase1_stage_trace_audit_checkpoint_report_id")

    if report.report_kind != OBJECTIVE_AGENT_PHASE1_STAGE_TRACE_AUDIT_CHECKPOINT_KIND:
        blocking_flags.append("invalid_phase1_stage_trace_audit_checkpoint_kind")

    if report.passed:
        if report.status != OBJECTIVE_AGENT_PHASE1_STAGE_TRACE_AUDIT_CHECKPOINT_STATUS_PASSED:
            blocking_flags.append(
                "passed_phase1_stage_trace_audit_must_have_passed_status"
            )

        if not report.source_checkpoint_passed:
            blocking_flags.append("passed_stage_trace_audit_requires_source_checkpoint")

        if report.audited_stage_count != report.expected_stage_count:
            blocking_flags.append("stage_trace_audit_requires_exact_stage_count")

        if not report.stage_order_valid:
            blocking_flags.append("stage_trace_audit_requires_valid_stage_order")

        if not report.stage_ids_distinct:
            blocking_flags.append("stage_trace_audit_requires_distinct_stage_ids")

        if not report.all_stage_trace_fields_present:
            blocking_flags.append("stage_trace_audit_requires_all_trace_fields")

        if not report.all_boundary_actions_match_expected:
            blocking_flags.append("stage_trace_audit_requires_boundary_actions")

        if not report.all_next_boundaries_match_expected:
            blocking_flags.append("stage_trace_audit_requires_next_boundaries")

        if not report.all_stage_action_flags_match_expected:
            blocking_flags.append("stage_trace_audit_requires_stage_action_flags")

        if not report.no_shortcut_mutations_detected:
            blocking_flags.append("stage_trace_audit_requires_no_shortcut_mutations")

        if not report.phase2_behavior_remains_closed:
            blocking_flags.append("stage_trace_audit_requires_phase2_closed")

    if not report.passed:
        if report.status != OBJECTIVE_AGENT_PHASE1_STAGE_TRACE_AUDIT_CHECKPOINT_STATUS_BLOCKED:
            blocking_flags.append(
                "blocked_phase1_stage_trace_audit_must_have_blocked_status"
            )

    required_true_flags = {
        "audits_stage_trace_schema": report.audits_stage_trace_schema,
        "audits_stage_order": report.audits_stage_order,
        "audits_stage_boundaries": report.audits_stage_boundaries,
        "verifies_gate_2_only": report.verifies_gate_2_only,
        "checkpoint_only": report.checkpoint_only,
    }

    for flag_name, flag_value in required_true_flags.items():
        if flag_value is not True:
            blocking_flags.append(f"stage_trace_audit_requires_{flag_name}")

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
            blocking_flags.append(f"stage_trace_audit_may_not_{flag_name}")

    for audit_record in report.audit_records:
        if not audit_record.audit_passed:
            blocking_flags.append(
                f"stage_trace_audit_record_failed:{audit_record.stage_id}"
            )

        if not audit_record.preserves_no_shortcut_boundary:
            blocking_flags.append(
                f"stage_trace_audit_record_shortcut_breach:{audit_record.stage_id}"
            )

        if not audit_record.preserves_phase2_closed_boundary:
            blocking_flags.append(
                f"stage_trace_audit_record_phase2_breach:{audit_record.stage_id}"
            )

    blocking_flags.extend(report.blocking_flags)
    warning_flags.extend(report.warning_flags)

    return ObjectiveAgentPhase1StageTraceAuditCheckpointValidation(
        version=OBJECTIVE_AGENT_PHASE1_STAGE_TRACE_AUDIT_CHECKPOINT_VERSION,
        is_valid=not blocking_flags,
        report_id=report.report_id,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )