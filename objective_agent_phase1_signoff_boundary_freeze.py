from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from objective_agent_phase1_backbone_integration_checkpoint import (
    OBJECTIVE_AGENT_PHASE1_BACKBONE_INTEGRATION_CHECKPOINT_STATUS_PASSED,
    OBJECTIVE_AGENT_PHASE1_BACKBONE_INTEGRATION_CHECKPOINT_VERSION,
    run_phase1_backbone_integration_checkpoint,
    validate_phase1_backbone_integration_checkpoint_report,
)
from objective_agent_phase1_stage_trace_audit_checkpoint import (
    OBJECTIVE_AGENT_PHASE1_STAGE_TRACE_AUDIT_CHECKPOINT_STATUS_PASSED,
    OBJECTIVE_AGENT_PHASE1_STAGE_TRACE_AUDIT_CHECKPOINT_VERSION,
    run_phase1_stage_trace_audit_checkpoint,
    validate_phase1_stage_trace_audit_checkpoint_report,
)
from objective_agent_phase1_partial_completion_audit_checkpoint import (
    OBJECTIVE_AGENT_PHASE1_PARTIAL_COMPLETION_AUDIT_CHECKPOINT_STATUS_PASSED,
    OBJECTIVE_AGENT_PHASE1_PARTIAL_COMPLETION_AUDIT_CHECKPOINT_VERSION,
    run_phase1_partial_completion_audit_checkpoint,
    validate_phase1_partial_completion_audit_checkpoint_report,
)
from objective_agent_phase1_aj_trace_schema_checkpoint import (
    OBJECTIVE_AGENT_PHASE1_AJ_TRACE_SCHEMA_CHECKPOINT_STATUS_PASSED,
    OBJECTIVE_AGENT_PHASE1_AJ_TRACE_SCHEMA_CHECKPOINT_VERSION,
    run_phase1_aj_trace_schema_checkpoint,
    validate_phase1_aj_trace_schema_checkpoint_report,
)
from objective_agent_phase1_smoke_provider_isolation_checkpoint import (
    OBJECTIVE_AGENT_PHASE1_SMOKE_PROVIDER_ISOLATION_CHECKPOINT_STATUS_PASSED,
    OBJECTIVE_AGENT_PHASE1_SMOKE_PROVIDER_ISOLATION_CHECKPOINT_VERSION,
    run_phase1_smoke_provider_isolation_checkpoint,
    validate_phase1_smoke_provider_isolation_checkpoint_report,
)
from objective_agent_phase1_multi_child_parent_consumption_checkpoint import (
    OBJECTIVE_AGENT_PHASE1_MULTI_CHILD_PARENT_CONSUMPTION_CHECKPOINT_STATUS_PASSED,
    OBJECTIVE_AGENT_PHASE1_MULTI_CHILD_PARENT_CONSUMPTION_CHECKPOINT_VERSION,
    run_phase1_multi_child_parent_consumption_checkpoint,
    validate_phase1_multi_child_parent_consumption_checkpoint_report,
)


# ============================================================
# PROJECT CRANKSHAFT V5.39.7
# PHASE 1 SIGNOFF BOUNDARY FREEZE
# ============================================================
#
# What this module does:
# - Freezes the V5.39 Phase 1 readiness checkpoint boundary.
# - Aggregates V5.39.1 through V5.39.6 verification gates.
# - Confirms the full Phase 1 provider-derived backbone is verified through
#   immediate parent consumption record.
# - Confirms trace audit, partial-completion audit, AJ-compatible trace shape,
#   smoke/provider isolation, and multi-child parent-consumption shape passed.
# - Confirms Phase 2 remains closed.
#
# Boundary:
# - Freeze/report only.
# - Not a feature pass.
# - Does not start Phase 2.
# - Does not mark parent/root complete.
# - Does not mark workflow ready by shortcut.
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


OBJECTIVE_AGENT_PHASE1_SIGNOFF_BOUNDARY_FREEZE_VERSION = (
    "v5_39_7_phase1_signoff_boundary_freeze"
)

OBJECTIVE_AGENT_PHASE1_SIGNOFF_BOUNDARY_FREEZE_KIND = (
    "objective_agent_phase1_signoff_boundary_freeze"
)

OBJECTIVE_AGENT_PHASE1_SIGNOFF_BOUNDARY_FREEZE_STATUS_PASSED = (
    "phase1_signoff_boundary_freeze_passed"
)
OBJECTIVE_AGENT_PHASE1_SIGNOFF_BOUNDARY_FREEZE_STATUS_BLOCKED = (
    "phase1_signoff_boundary_freeze_blocked"
)

OBJECTIVE_AGENT_PHASE1_SIGNOFF_GATE_RECORD_KIND = (
    "objective_agent_phase1_signoff_gate_record"
)


@dataclass(frozen=True)
class ObjectiveAgentPhase1SignoffGateRecord:
    gate_id: str
    gate_label: str
    source_version: str
    source_status: str
    passed: bool
    validation_passed: bool

    expected_gate_position: int
    evidence_summary: str = ""

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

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
    judgment_called: bool = False
    judgment_mutation_allowed: bool = False
    organic_growth_enabled: bool = False

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentPhase1SignoffBoundaryFreezeReport:
    version: str
    passed: bool

    report_id: str
    report_kind: str
    status: str

    gate_count: int = 0
    expected_gate_count: int = 6
    passed_gate_count: int = 0
    blocked_gate_count: int = 0

    gate_1_backbone_integration_passed: bool = False
    gate_2_stage_trace_audit_passed: bool = False
    gate_3_partial_completion_audit_passed: bool = False
    gate_4_aj_trace_schema_passed: bool = False
    gate_5_smoke_provider_isolation_passed: bool = False
    gate_6_multi_child_parent_consumption_passed: bool = False

    all_readiness_gates_passed: bool = False
    phase1_backbone_signoff_ready: bool = False
    architecture_review_ready: bool = False
    phase2_decision_ready: bool = False
    phase2_behavior_remains_closed: bool = False

    gate_records: list[ObjectiveAgentPhase1SignoffGateRecord] = field(
        default_factory=list
    )

    # V5.39.7 intended behavior.
    freezes_phase1_readiness_checkpoint: bool = True
    verifies_all_v5_39_gates: bool = True
    verifies_gate_7_only: bool = True
    checkpoint_only: bool = True
    signoff_boundary_only: bool = True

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
    judgment_called: bool = False
    judgment_mutation_allowed: bool = False
    organic_growth_enabled: bool = False

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentPhase1SignoffBoundaryFreezeValidation:
    version: str
    is_valid: bool

    report_id: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _gate_has_forbidden_behavior(record: ObjectiveAgentPhase1SignoffGateRecord) -> bool:
    return any(
        [
            record.starts_phase2,
            record.implements_new_feature_behavior,
            record.marks_parent_or_root_complete,
            record.marks_workflow_ready,
            record.creates_runtime_tasks,
            record.mutates_runtime_topology,
            record.mutates_objective_tree_structure,
            record.runs_runtime_loop,
            record.recursive_execution_started,
            record.calls_live_provider,
            record.routes_or_controls_judgment,
            record.judgment_called,
            record.judgment_mutation_allowed,
            record.organic_growth_enabled,
        ]
    )


def _make_gate_records() -> list[ObjectiveAgentPhase1SignoffGateRecord]:
    gate_1 = run_phase1_backbone_integration_checkpoint()
    gate_1_validation = validate_phase1_backbone_integration_checkpoint_report(
        gate_1
    )

    gate_2 = run_phase1_stage_trace_audit_checkpoint()
    gate_2_validation = validate_phase1_stage_trace_audit_checkpoint_report(gate_2)

    gate_3 = run_phase1_partial_completion_audit_checkpoint()
    gate_3_validation = validate_phase1_partial_completion_audit_checkpoint_report(
        gate_3
    )

    gate_4 = run_phase1_aj_trace_schema_checkpoint()
    gate_4_validation = validate_phase1_aj_trace_schema_checkpoint_report(gate_4)

    gate_5 = run_phase1_smoke_provider_isolation_checkpoint()
    gate_5_validation = validate_phase1_smoke_provider_isolation_checkpoint_report(
        gate_5
    )

    gate_6 = run_phase1_multi_child_parent_consumption_checkpoint()
    gate_6_validation = (
        validate_phase1_multi_child_parent_consumption_checkpoint_report(gate_6)
    )

    return [
        ObjectiveAgentPhase1SignoffGateRecord(
            gate_id="gate_1_full_backbone_chain",
            gate_label="Full backbone chain reaches parent consumption record.",
            source_version=gate_1.version,
            source_status=gate_1.status,
            passed=bool(
                gate_1.passed
                and gate_1.status
                == OBJECTIVE_AGENT_PHASE1_BACKBONE_INTEGRATION_CHECKPOINT_STATUS_PASSED
            ),
            validation_passed=gate_1_validation.is_valid,
            expected_gate_position=1,
            evidence_summary=(
                "Provider-derived backbone observed through immediate parent "
                "consumption record without shortcut mutations."
            ),
            warning_flags=list(gate_1_validation.warning_flags),
            blocking_flags=list(gate_1_validation.blocking_flags),
            metadata={
                "expected_version": (
                    OBJECTIVE_AGENT_PHASE1_BACKBONE_INTEGRATION_CHECKPOINT_VERSION
                ),
                "full_backbone_chain_observed": gate_1.full_backbone_chain_observed,
                "reaches_parent_consumption_record": (
                    gate_1.reaches_parent_consumption_record
                ),
            },
        ),
        ObjectiveAgentPhase1SignoffGateRecord(
            gate_id="gate_2_stage_trace_audit",
            gate_label="Stage trace audit is clean.",
            source_version=gate_2.version,
            source_status=gate_2.status,
            passed=bool(
                gate_2.passed
                and gate_2.status
                == OBJECTIVE_AGENT_PHASE1_STAGE_TRACE_AUDIT_CHECKPOINT_STATUS_PASSED
            ),
            validation_passed=gate_2_validation.is_valid,
            expected_gate_position=2,
            evidence_summary=(
                "Stage ids, order, actions, handoffs, and boundary flags are clean."
            ),
            warning_flags=list(gate_2_validation.warning_flags),
            blocking_flags=list(gate_2_validation.blocking_flags),
            metadata={
                "expected_version": (
                    OBJECTIVE_AGENT_PHASE1_STAGE_TRACE_AUDIT_CHECKPOINT_VERSION
                ),
                "stage_order_valid": gate_2.stage_order_valid,
                "all_stage_action_flags_match_expected": (
                    gate_2.all_stage_action_flags_match_expected
                ),
            },
        ),
        ObjectiveAgentPhase1SignoffGateRecord(
            gate_id="gate_3_partial_completion_audit",
            gate_label="Partial-completion boundaries are clean.",
            source_version=gate_3.version,
            source_status=gate_3.status,
            passed=bool(
                gate_3.passed
                and gate_3.status
                == OBJECTIVE_AGENT_PHASE1_PARTIAL_COMPLETION_AUDIT_CHECKPOINT_STATUS_PASSED
            ),
            validation_passed=gate_3_validation.is_valid,
            expected_gate_position=3,
            evidence_summary=(
                "Each stage performs only its own partial action and does not "
                "claim downstream boundaries."
            ),
            warning_flags=list(gate_3_validation.warning_flags),
            blocking_flags=list(gate_3_validation.blocking_flags),
            metadata={
                "expected_version": (
                    OBJECTIVE_AGENT_PHASE1_PARTIAL_COMPLETION_AUDIT_CHECKPOINT_VERSION
                ),
                "all_partial_completion_boundaries_preserved": (
                    gate_3.all_partial_completion_boundaries_preserved
                ),
                "no_downstream_boundary_claims_detected": (
                    gate_3.no_downstream_boundary_claims_detected
                ),
            },
        ),
        ObjectiveAgentPhase1SignoffGateRecord(
            gate_id="gate_4_aj_trace_schema",
            gate_label="AJ-compatible trace schema is passive-review only.",
            source_version=gate_4.version,
            source_status=gate_4.status,
            passed=bool(
                gate_4.passed
                and gate_4.status
                == OBJECTIVE_AGENT_PHASE1_AJ_TRACE_SCHEMA_CHECKPOINT_STATUS_PASSED
            ),
            validation_passed=gate_4_validation.is_valid,
            expected_gate_position=4,
            evidence_summary=(
                "Trace records are AJ-compatible without invoking, routing, "
                "or allowing Judgment mutation."
            ),
            warning_flags=list(gate_4_validation.warning_flags),
            blocking_flags=list(gate_4_validation.blocking_flags),
            metadata={
                "expected_version": (
                    OBJECTIVE_AGENT_PHASE1_AJ_TRACE_SCHEMA_CHECKPOINT_VERSION
                ),
                "all_trace_records_are_aj_compatible": (
                    gate_4.all_trace_records_are_aj_compatible
                ),
                "no_judgment_call_detected": gate_4.no_judgment_call_detected,
            },
        ),
        ObjectiveAgentPhase1SignoffGateRecord(
            gate_id="gate_5_smoke_provider_isolation",
            gate_label="Smoke/provider isolation is clean.",
            source_version=gate_5.version,
            source_status=gate_5.status,
            passed=bool(
                gate_5.passed
                and gate_5.status
                == OBJECTIVE_AGENT_PHASE1_SMOKE_PROVIDER_ISOLATION_CHECKPOINT_STATUS_PASSED
            ),
            validation_passed=gate_5_validation.is_valid,
            expected_gate_position=5,
            evidence_summary=(
                "Checkpoint chain is smoke-safe and requires no live provider "
                "or Judgment invocation."
            ),
            warning_flags=list(gate_5_validation.warning_flags),
            blocking_flags=list(gate_5_validation.blocking_flags),
            metadata={
                "expected_version": (
                    OBJECTIVE_AGENT_PHASE1_SMOKE_PROVIDER_ISOLATION_CHECKPOINT_VERSION
                ),
                "no_live_provider_calls_detected": (
                    gate_5.no_live_provider_calls_detected
                ),
                "no_live_provider_required": gate_5.no_live_provider_required,
            },
        ),
        ObjectiveAgentPhase1SignoffGateRecord(
            gate_id="gate_6_multi_child_parent_consumption",
            gate_label="Multi-child parent consumption shape is clean.",
            source_version=gate_6.version,
            source_status=gate_6.status,
            passed=bool(
                gate_6.passed
                and gate_6.status
                == OBJECTIVE_AGENT_PHASE1_MULTI_CHILD_PARENT_CONSUMPTION_CHECKPOINT_STATUS_PASSED
            ),
            validation_passed=gate_6_validation.is_valid,
            expected_gate_position=6,
            evidence_summary=(
                "Multiple child-source parent consumption records remain distinct "
                "without parent/root completion or Phase 2 behavior."
            ),
            warning_flags=list(gate_6_validation.warning_flags),
            blocking_flags=list(gate_6_validation.blocking_flags),
            metadata={
                "expected_version": (
                    OBJECTIVE_AGENT_PHASE1_MULTI_CHILD_PARENT_CONSUMPTION_CHECKPOINT_VERSION
                ),
                "all_child_consumption_records_distinct": (
                    gate_6.all_child_consumption_records_distinct
                ),
                "reaches_multiple_parent_consumption_records": (
                    gate_6.reaches_multiple_parent_consumption_records
                ),
            },
        ),
    ]


def run_phase1_signoff_boundary_freeze(
    *,
    report_id: str = "v5_39_7_phase1_signoff_boundary_freeze",
) -> ObjectiveAgentPhase1SignoffBoundaryFreezeReport:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    gate_records = _make_gate_records()

    for record in gate_records:
        warning_flags.extend(
            f"{record.gate_id}:{flag}"
            for flag in record.warning_flags
        )
        blocking_flags.extend(
            f"{record.gate_id}:{flag}"
            for flag in record.blocking_flags
        )

        if not record.passed:
            blocking_flags.append(f"phase1_signoff_gate_failed:{record.gate_id}")

        if not record.validation_passed:
            blocking_flags.append(
                f"phase1_signoff_gate_validation_failed:{record.gate_id}"
            )

        if _gate_has_forbidden_behavior(record):
            blocking_flags.append(
                f"phase1_signoff_gate_forbidden_behavior:{record.gate_id}"
            )

    expected_gate_ids = [
        "gate_1_full_backbone_chain",
        "gate_2_stage_trace_audit",
        "gate_3_partial_completion_audit",
        "gate_4_aj_trace_schema",
        "gate_5_smoke_provider_isolation",
        "gate_6_multi_child_parent_consumption",
    ]

    observed_gate_ids = [record.gate_id for record in gate_records]

    if observed_gate_ids != expected_gate_ids:
        blocking_flags.append("phase1_signoff_gate_order_invalid")

    passed_gate_count = len([record for record in gate_records if record.passed])
    blocked_gate_count = len([record for record in gate_records if not record.passed])

    gate_1_passed = any(
        record.gate_id == "gate_1_full_backbone_chain" and record.passed
        for record in gate_records
    )
    gate_2_passed = any(
        record.gate_id == "gate_2_stage_trace_audit" and record.passed
        for record in gate_records
    )
    gate_3_passed = any(
        record.gate_id == "gate_3_partial_completion_audit" and record.passed
        for record in gate_records
    )
    gate_4_passed = any(
        record.gate_id == "gate_4_aj_trace_schema" and record.passed
        for record in gate_records
    )
    gate_5_passed = any(
        record.gate_id == "gate_5_smoke_provider_isolation" and record.passed
        for record in gate_records
    )
    gate_6_passed = any(
        record.gate_id == "gate_6_multi_child_parent_consumption" and record.passed
        for record in gate_records
    )

    all_readiness_gates_passed = bool(
        gate_1_passed
        and gate_2_passed
        and gate_3_passed
        and gate_4_passed
        and gate_5_passed
        and gate_6_passed
        and passed_gate_count == 6
        and blocked_gate_count == 0
    )

    phase2_behavior_remains_closed = not any(
        _gate_has_forbidden_behavior(record)
        for record in gate_records
    )

    phase1_backbone_signoff_ready = bool(
        all_readiness_gates_passed
        and phase2_behavior_remains_closed
    )
    architecture_review_ready = phase1_backbone_signoff_ready
    phase2_decision_ready = phase1_backbone_signoff_ready

    passed = bool(
        not blocking_flags
        and all_readiness_gates_passed
        and phase1_backbone_signoff_ready
        and architecture_review_ready
        and phase2_decision_ready
        and phase2_behavior_remains_closed
    )

    return ObjectiveAgentPhase1SignoffBoundaryFreezeReport(
        version=OBJECTIVE_AGENT_PHASE1_SIGNOFF_BOUNDARY_FREEZE_VERSION,
        passed=passed,
        report_id=_clean_text(report_id) or "phase1_signoff_boundary_freeze",
        report_kind=OBJECTIVE_AGENT_PHASE1_SIGNOFF_BOUNDARY_FREEZE_KIND,
        status=(
            OBJECTIVE_AGENT_PHASE1_SIGNOFF_BOUNDARY_FREEZE_STATUS_PASSED
            if passed
            else OBJECTIVE_AGENT_PHASE1_SIGNOFF_BOUNDARY_FREEZE_STATUS_BLOCKED
        ),
        gate_count=len(gate_records),
        expected_gate_count=6,
        passed_gate_count=passed_gate_count,
        blocked_gate_count=blocked_gate_count,
        gate_1_backbone_integration_passed=gate_1_passed,
        gate_2_stage_trace_audit_passed=gate_2_passed,
        gate_3_partial_completion_audit_passed=gate_3_passed,
        gate_4_aj_trace_schema_passed=gate_4_passed,
        gate_5_smoke_provider_isolation_passed=gate_5_passed,
        gate_6_multi_child_parent_consumption_passed=gate_6_passed,
        all_readiness_gates_passed=all_readiness_gates_passed,
        phase1_backbone_signoff_ready=phase1_backbone_signoff_ready,
        architecture_review_ready=architecture_review_ready,
        phase2_decision_ready=phase2_decision_ready,
        phase2_behavior_remains_closed=phase2_behavior_remains_closed,
        gate_records=gate_records,
        freezes_phase1_readiness_checkpoint=True,
        verifies_all_v5_39_gates=True,
        verifies_gate_7_only=True,
        checkpoint_only=True,
        signoff_boundary_only=True,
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
        judgment_called=False,
        judgment_mutation_allowed=False,
        organic_growth_enabled=False,
        message=(
            "V5.39.7 Gate 7 passed: Phase 1 readiness checkpoint is frozen "
            "and ready for architecture review / Phase 2 decision."
            if passed
            else "V5.39.7 Gate 7 blocked: Phase 1 signoff boundary is not clean."
        ),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
        metadata={
            "gate": "Gate 7",
            "phase1_signoff_ready": phase1_backbone_signoff_ready,
            "architecture_review_ready": architecture_review_ready,
            "phase2_decision_ready": phase2_decision_ready,
            "phase2_opened": False,
            "recommended_next_step": "architecture_review_before_phase2",
        },
    )


def validate_phase1_signoff_boundary_freeze_report(
    report: Optional[ObjectiveAgentPhase1SignoffBoundaryFreezeReport],
) -> ObjectiveAgentPhase1SignoffBoundaryFreezeValidation:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    if report is None:
        return ObjectiveAgentPhase1SignoffBoundaryFreezeValidation(
            version=OBJECTIVE_AGENT_PHASE1_SIGNOFF_BOUNDARY_FREEZE_VERSION,
            is_valid=False,
            blocking_flags=["missing_phase1_signoff_boundary_freeze_report"],
        )

    if report.version != OBJECTIVE_AGENT_PHASE1_SIGNOFF_BOUNDARY_FREEZE_VERSION:
        blocking_flags.append("invalid_phase1_signoff_boundary_freeze_version")

    if not _clean_text(report.report_id):
        blocking_flags.append("missing_phase1_signoff_boundary_freeze_report_id")

    if report.report_kind != OBJECTIVE_AGENT_PHASE1_SIGNOFF_BOUNDARY_FREEZE_KIND:
        blocking_flags.append("invalid_phase1_signoff_boundary_freeze_kind")

    if report.passed:
        if report.status != OBJECTIVE_AGENT_PHASE1_SIGNOFF_BOUNDARY_FREEZE_STATUS_PASSED:
            blocking_flags.append(
                "passed_phase1_signoff_freeze_must_have_passed_status"
            )

        if report.gate_count != report.expected_gate_count:
            blocking_flags.append("phase1_signoff_requires_expected_gate_count")

        if not report.all_readiness_gates_passed:
            blocking_flags.append("phase1_signoff_requires_all_gates_passed")

        if not report.phase1_backbone_signoff_ready:
            blocking_flags.append("phase1_signoff_requires_backbone_ready")

        if not report.architecture_review_ready:
            blocking_flags.append("phase1_signoff_requires_architecture_review_ready")

        if not report.phase2_decision_ready:
            blocking_flags.append("phase1_signoff_requires_phase2_decision_ready")

        if not report.phase2_behavior_remains_closed:
            blocking_flags.append("phase1_signoff_requires_phase2_closed")

    if not report.passed:
        if report.status != OBJECTIVE_AGENT_PHASE1_SIGNOFF_BOUNDARY_FREEZE_STATUS_BLOCKED:
            blocking_flags.append(
                "blocked_phase1_signoff_freeze_must_have_blocked_status"
            )

    required_true_flags = {
        "freezes_phase1_readiness_checkpoint": (
            report.freezes_phase1_readiness_checkpoint
        ),
        "verifies_all_v5_39_gates": report.verifies_all_v5_39_gates,
        "verifies_gate_7_only": report.verifies_gate_7_only,
        "checkpoint_only": report.checkpoint_only,
        "signoff_boundary_only": report.signoff_boundary_only,
    }

    for flag_name, flag_value in required_true_flags.items():
        if flag_value is not True:
            blocking_flags.append(f"phase1_signoff_requires_{flag_name}")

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
        "judgment_called": report.judgment_called,
        "judgment_mutation_allowed": report.judgment_mutation_allowed,
        "organic_growth_enabled": report.organic_growth_enabled,
    }

    for flag_name, flag_value in forbidden_true_flags.items():
        if flag_value is True:
            blocking_flags.append(f"phase1_signoff_may_not_{flag_name}")

    for record in report.gate_records:
        if not record.passed:
            blocking_flags.append(f"phase1_signoff_gate_failed:{record.gate_id}")

        if not record.validation_passed:
            blocking_flags.append(
                f"phase1_signoff_gate_validation_failed:{record.gate_id}"
            )

        if _gate_has_forbidden_behavior(record):
            blocking_flags.append(
                f"phase1_signoff_gate_forbidden_behavior:{record.gate_id}"
            )

    blocking_flags.extend(report.blocking_flags)
    warning_flags.extend(report.warning_flags)

    return ObjectiveAgentPhase1SignoffBoundaryFreezeValidation(
        version=OBJECTIVE_AGENT_PHASE1_SIGNOFF_BOUNDARY_FREEZE_VERSION,
        is_valid=not blocking_flags,
        report_id=report.report_id,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )