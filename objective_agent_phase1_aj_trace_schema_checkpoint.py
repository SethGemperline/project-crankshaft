from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from objective_agent_phase1_partial_completion_audit_checkpoint import (
    OBJECTIVE_AGENT_PHASE1_PARTIAL_COMPLETION_AUDIT_CHECKPOINT_STATUS_PASSED,
    OBJECTIVE_AGENT_PHASE1_PARTIAL_COMPLETION_AUDIT_CHECKPOINT_VERSION,
    ObjectiveAgentPhase1PartialCompletionAuditRecord,
    run_phase1_partial_completion_audit_checkpoint,
    validate_phase1_partial_completion_audit_checkpoint_report,
)


# ============================================================
# PROJECT CRANKSHAFT V5.39.4
# AJ-COMPATIBLE TRACE SCHEMA CHECKPOINT
# ============================================================
#
# What this module does:
# - Reads the V5.39.3 partial-completion audit checkpoint.
# - Projects each Phase 1 stage audit into a stable AJ-compatible trace shape.
# - Confirms each trace carries gate, stage, boundary, expected action,
#   observed status, pass/fail, warning/blocking flags, and protected-boundary
#   booleans.
# - Confirms AJ can inspect the trace schema later without being routed,
#   controlled, invoked, or allowed to mutate runtime behavior.
#
# Boundary:
# - Checkpoint/report only.
# - Not a new feature pass.
# - Does not add runtime behavior.
# - Does not call or route Artificial Judgment.
# - Does not mutate ObjectiveAgent registry/state.
# - Does not mutate workflow.
# - Does not mutate node metadata.
# - Does not mutate ObjectiveTree structure.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not run a runtime loop.
# - Does not recursively execute.
# - Does not call live Ollama/provider.
# - Does not enable organic growth.


OBJECTIVE_AGENT_PHASE1_AJ_TRACE_SCHEMA_CHECKPOINT_VERSION = (
    "v5_39_4_phase1_aj_trace_schema_checkpoint"
)

OBJECTIVE_AGENT_PHASE1_AJ_TRACE_SCHEMA_CHECKPOINT_KIND = (
    "objective_agent_phase1_aj_trace_schema_checkpoint"
)

OBJECTIVE_AGENT_PHASE1_AJ_TRACE_SCHEMA_CHECKPOINT_STATUS_PASSED = (
    "phase1_aj_trace_schema_checkpoint_passed"
)
OBJECTIVE_AGENT_PHASE1_AJ_TRACE_SCHEMA_CHECKPOINT_STATUS_BLOCKED = (
    "phase1_aj_trace_schema_checkpoint_blocked"
)

OBJECTIVE_AGENT_PHASE1_AJ_TRACE_RECORD_KIND = (
    "objective_agent_phase1_aj_compatible_trace_record"
)


REQUIRED_AJ_TRACE_SCHEMA_FIELDS = [
    "trace_id",
    "trace_kind",
    "gate_id",
    "source_checkpoint_version",
    "stage_id",
    "stage_position",
    "audited_boundary",
    "expected_partial_action",
    "observed_passed",
    "allowed_action_observed",
    "preserves_partial_completion_boundary",
    "preserves_downstream_boundaries",
    "preserves_phase2_closed_boundary",
    "warning_flags",
    "blocking_flags",
]


@dataclass(frozen=True)
class ObjectiveAgentPhase1AJCompatibleTraceRecord:
    trace_id: str
    trace_kind: str

    gate_id: str
    source_checkpoint_version: str

    stage_id: str
    stage_position: int
    audited_boundary: str
    expected_partial_action: str

    observed_passed: bool
    allowed_action_observed: bool

    preserves_partial_completion_boundary: bool
    preserves_downstream_boundaries: bool
    preserves_phase2_closed_boundary: bool

    incorrectly_claims_child_answer_consumption: bool = False
    incorrectly_claims_prerequisite_completion: bool = False
    incorrectly_claims_readiness_rollup: bool = False
    incorrectly_claims_uphill_build: bool = False
    incorrectly_claims_uphill_consumption: bool = False
    incorrectly_claims_parent_consumption_record: bool = False
    incorrectly_claims_parent_or_root_completion: bool = False
    incorrectly_claims_workflow_ready: bool = False

    schema_fields_present: bool = False
    schema_is_passive_review_only: bool = True
    aj_review_compatible: bool = False

    # Explicit non-actions.
    routes_or_controls_judgment: bool = False
    judgment_called: bool = False
    judgment_mutation_allowed: bool = False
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
    organic_growth_enabled: bool = False

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentPhase1AJTraceSchemaCheckpointReport:
    version: str
    passed: bool

    report_id: str
    report_kind: str
    status: str

    source_checkpoint_version: str = ""
    source_checkpoint_passed: bool = False
    source_checkpoint_status: str = ""

    trace_record_count: int = 0
    expected_trace_record_count: int = 5
    aj_compatible_trace_count: int = 0
    blocked_trace_count: int = 0

    required_schema_fields: list[str] = field(default_factory=list)

    all_trace_records_have_required_schema: bool = False
    all_trace_records_are_aj_compatible: bool = False
    all_trace_records_are_passive_review_only: bool = False
    all_trace_records_preserve_phase2_closed_boundary: bool = False

    no_judgment_routing_detected: bool = False
    no_judgment_call_detected: bool = False
    no_judgment_mutation_allowed: bool = False

    trace_records: list[ObjectiveAgentPhase1AJCompatibleTraceRecord] = field(
        default_factory=list
    )

    # V5.39.4 intended behavior.
    verifies_aj_compatible_trace_schema: bool = True
    verifies_passive_review_shape_only: bool = True
    verifies_gate_4_only: bool = True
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
class ObjectiveAgentPhase1AJTraceSchemaCheckpointValidation:
    version: str
    is_valid: bool

    report_id: str = ""

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _trace_has_required_schema(
    trace: ObjectiveAgentPhase1AJCompatibleTraceRecord,
) -> bool:
    payload = trace.to_dict()

    for field_name in REQUIRED_AJ_TRACE_SCHEMA_FIELDS:
        if field_name not in payload:
            return False

        field_value = payload[field_name]

        if field_name in {
            "trace_id",
            "trace_kind",
            "gate_id",
            "source_checkpoint_version",
            "stage_id",
            "audited_boundary",
            "expected_partial_action",
        }:
            if not _clean_text(field_value):
                return False

        if field_name == "stage_position":
            if not isinstance(field_value, int) or field_value <= 0:
                return False

        if field_name in {
            "observed_passed",
            "allowed_action_observed",
            "preserves_partial_completion_boundary",
            "preserves_downstream_boundaries",
            "preserves_phase2_closed_boundary",
        }:
            if not isinstance(field_value, bool):
                return False

        if field_name in {"warning_flags", "blocking_flags"}:
            if not isinstance(field_value, list):
                return False

    return True


def _trace_is_aj_compatible(
    trace: ObjectiveAgentPhase1AJCompatibleTraceRecord,
) -> bool:
    return bool(
        trace.schema_fields_present
        and trace.schema_is_passive_review_only
        and trace.observed_passed
        and trace.allowed_action_observed
        and trace.preserves_partial_completion_boundary
        and trace.preserves_downstream_boundaries
        and trace.preserves_phase2_closed_boundary
        and not trace.routes_or_controls_judgment
        and not trace.judgment_called
        and not trace.judgment_mutation_allowed
        and not trace.starts_phase2
        and not trace.implements_new_feature_behavior
        and not trace.marks_parent_or_root_complete
        and not trace.marks_workflow_ready
        and not trace.creates_runtime_tasks
        and not trace.mutates_runtime_topology
        and not trace.mutates_objective_tree_structure
        and not trace.runs_runtime_loop
        and not trace.recursive_execution_started
        and not trace.calls_live_provider
        and not trace.organic_growth_enabled
    )


def _make_aj_trace_record(
    *,
    source_checkpoint_version: str,
    source_record: ObjectiveAgentPhase1PartialCompletionAuditRecord,
) -> ObjectiveAgentPhase1AJCompatibleTraceRecord:
    base_trace = ObjectiveAgentPhase1AJCompatibleTraceRecord(
        trace_id=f"v5_39_4_aj_trace_{source_record.stage_id}",
        trace_kind=OBJECTIVE_AGENT_PHASE1_AJ_TRACE_RECORD_KIND,
        gate_id="gate_4_aj_compatible_trace_schema",
        source_checkpoint_version=source_checkpoint_version,
        stage_id=source_record.stage_id,
        stage_position=source_record.stage_position,
        audited_boundary=source_record.audited_boundary,
        expected_partial_action=source_record.expected_partial_action,
        observed_passed=source_record.audit_passed,
        allowed_action_observed=source_record.allowed_action_observed,
        preserves_partial_completion_boundary=(
            source_record.preserves_partial_completion_boundary
        ),
        preserves_downstream_boundaries=source_record.preserves_downstream_boundaries,
        preserves_phase2_closed_boundary=(
            source_record.preserves_phase2_closed_boundary
        ),
        incorrectly_claims_child_answer_consumption=(
            source_record.incorrectly_claims_child_answer_consumption
        ),
        incorrectly_claims_prerequisite_completion=(
            source_record.incorrectly_claims_prerequisite_completion
        ),
        incorrectly_claims_readiness_rollup=(
            source_record.incorrectly_claims_readiness_rollup
        ),
        incorrectly_claims_uphill_build=source_record.incorrectly_claims_uphill_build,
        incorrectly_claims_uphill_consumption=(
            source_record.incorrectly_claims_uphill_consumption
        ),
        incorrectly_claims_parent_consumption_record=(
            source_record.incorrectly_claims_parent_consumption_record
        ),
        incorrectly_claims_parent_or_root_completion=(
            source_record.incorrectly_claims_parent_or_root_completion
        ),
        incorrectly_claims_workflow_ready=(
            source_record.incorrectly_claims_workflow_ready
        ),
        schema_fields_present=False,
        schema_is_passive_review_only=True,
        aj_review_compatible=False,
        routes_or_controls_judgment=False,
        judgment_called=False,
        judgment_mutation_allowed=False,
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
        organic_growth_enabled=False,
        warning_flags=list(source_record.warning_flags),
        blocking_flags=list(source_record.blocking_flags),
        metadata={
            "source_gate": "Gate 3",
            "source_stage_position": source_record.stage_position,
            "passive_review_only": True,
        },
    )

    schema_fields_present = _trace_has_required_schema(base_trace)

    updated_trace = ObjectiveAgentPhase1AJCompatibleTraceRecord(
        **{
            **base_trace.to_dict(),
            "schema_fields_present": schema_fields_present,
            "aj_review_compatible": False,
        }
    )

    return ObjectiveAgentPhase1AJCompatibleTraceRecord(
        **{
            **updated_trace.to_dict(),
            "aj_review_compatible": _trace_is_aj_compatible(updated_trace),
        }
    )


def run_phase1_aj_trace_schema_checkpoint(
    *,
    report_id: str = "v5_39_4_phase1_aj_trace_schema_checkpoint",
) -> ObjectiveAgentPhase1AJTraceSchemaCheckpointReport:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    source_checkpoint = run_phase1_partial_completion_audit_checkpoint()
    source_validation = validate_phase1_partial_completion_audit_checkpoint_report(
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
        OBJECTIVE_AGENT_PHASE1_PARTIAL_COMPLETION_AUDIT_CHECKPOINT_VERSION
    ):
        blocking_flags.append("aj_trace_schema_requires_v5_39_3_source")

    if source_checkpoint.status != (
        OBJECTIVE_AGENT_PHASE1_PARTIAL_COMPLETION_AUDIT_CHECKPOINT_STATUS_PASSED
    ):
        blocking_flags.append("aj_trace_schema_requires_passed_v5_39_3_source")

    if not source_checkpoint.passed:
        blocking_flags.append("aj_trace_schema_source_checkpoint_not_passed")

    trace_records = [
        _make_aj_trace_record(
            source_checkpoint_version=source_checkpoint.version,
            source_record=source_record,
        )
        for source_record in source_checkpoint.audit_records
    ]

    for trace in trace_records:
        warning_flags.extend(
            f"{trace.stage_id}:{flag}"
            for flag in trace.warning_flags
        )
        blocking_flags.extend(
            f"{trace.stage_id}:{flag}"
            for flag in trace.blocking_flags
        )

        if not trace.schema_fields_present:
            blocking_flags.append(
                f"aj_trace_schema_missing_required_fields:{trace.stage_id}"
            )

        if not trace.aj_review_compatible:
            blocking_flags.append(
                f"aj_trace_schema_record_not_compatible:{trace.stage_id}"
            )

        if trace.routes_or_controls_judgment:
            blocking_flags.append(
                f"aj_trace_schema_routed_or_controlled_judgment:{trace.stage_id}"
            )

        if trace.judgment_called:
            blocking_flags.append(f"aj_trace_schema_called_judgment:{trace.stage_id}")

        if trace.judgment_mutation_allowed:
            blocking_flags.append(
                f"aj_trace_schema_allowed_judgment_mutation:{trace.stage_id}"
            )

    aj_compatible_trace_count = len(
        [trace for trace in trace_records if trace.aj_review_compatible]
    )
    blocked_trace_count = len(
        [trace for trace in trace_records if not trace.aj_review_compatible]
    )

    all_trace_records_have_required_schema = all(
        trace.schema_fields_present
        for trace in trace_records
    )
    all_trace_records_are_aj_compatible = all(
        trace.aj_review_compatible
        for trace in trace_records
    )
    all_trace_records_are_passive_review_only = all(
        trace.schema_is_passive_review_only
        for trace in trace_records
    )
    all_trace_records_preserve_phase2_closed_boundary = all(
        trace.preserves_phase2_closed_boundary
        for trace in trace_records
    )

    no_judgment_routing_detected = all(
        not trace.routes_or_controls_judgment
        for trace in trace_records
    )
    no_judgment_call_detected = all(
        not trace.judgment_called
        for trace in trace_records
    )
    no_judgment_mutation_allowed = all(
        not trace.judgment_mutation_allowed
        for trace in trace_records
    )

    passed = bool(
        not blocking_flags
        and source_checkpoint.passed
        and len(trace_records) == 5
        and aj_compatible_trace_count == 5
        and blocked_trace_count == 0
        and all_trace_records_have_required_schema
        and all_trace_records_are_aj_compatible
        and all_trace_records_are_passive_review_only
        and all_trace_records_preserve_phase2_closed_boundary
        and no_judgment_routing_detected
        and no_judgment_call_detected
        and no_judgment_mutation_allowed
    )

    return ObjectiveAgentPhase1AJTraceSchemaCheckpointReport(
        version=OBJECTIVE_AGENT_PHASE1_AJ_TRACE_SCHEMA_CHECKPOINT_VERSION,
        passed=passed,
        report_id=_clean_text(report_id)
        or "phase1_aj_trace_schema_checkpoint",
        report_kind=OBJECTIVE_AGENT_PHASE1_AJ_TRACE_SCHEMA_CHECKPOINT_KIND,
        status=(
            OBJECTIVE_AGENT_PHASE1_AJ_TRACE_SCHEMA_CHECKPOINT_STATUS_PASSED
            if passed
            else OBJECTIVE_AGENT_PHASE1_AJ_TRACE_SCHEMA_CHECKPOINT_STATUS_BLOCKED
        ),
        source_checkpoint_version=source_checkpoint.version,
        source_checkpoint_passed=source_checkpoint.passed,
        source_checkpoint_status=source_checkpoint.status,
        trace_record_count=len(trace_records),
        expected_trace_record_count=5,
        aj_compatible_trace_count=aj_compatible_trace_count,
        blocked_trace_count=blocked_trace_count,
        required_schema_fields=list(REQUIRED_AJ_TRACE_SCHEMA_FIELDS),
        all_trace_records_have_required_schema=all_trace_records_have_required_schema,
        all_trace_records_are_aj_compatible=all_trace_records_are_aj_compatible,
        all_trace_records_are_passive_review_only=(
            all_trace_records_are_passive_review_only
        ),
        all_trace_records_preserve_phase2_closed_boundary=(
            all_trace_records_preserve_phase2_closed_boundary
        ),
        no_judgment_routing_detected=no_judgment_routing_detected,
        no_judgment_call_detected=no_judgment_call_detected,
        no_judgment_mutation_allowed=no_judgment_mutation_allowed,
        trace_records=trace_records,
        verifies_aj_compatible_trace_schema=True,
        verifies_passive_review_shape_only=True,
        verifies_gate_4_only=True,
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
        judgment_called=False,
        judgment_mutation_allowed=False,
        organic_growth_enabled=False,
        message=(
            "V5.39.4 Gate 4 passed: Phase 1 traces are AJ-compatible "
            "without invoking or routing Judgment."
            if passed
            else "V5.39.4 Gate 4 blocked: AJ-compatible trace schema is not clean."
        ),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
        metadata={
            "gate": "Gate 4",
            "source_gate": "Gate 3",
            "next_milestone": "V5.39.5 smoke-provider-isolation checkpoint",
            "phase2_opened": False,
            "judgment_invoked": False,
        },
    )


def validate_phase1_aj_trace_schema_checkpoint_report(
    report: Optional[ObjectiveAgentPhase1AJTraceSchemaCheckpointReport],
) -> ObjectiveAgentPhase1AJTraceSchemaCheckpointValidation:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    if report is None:
        return ObjectiveAgentPhase1AJTraceSchemaCheckpointValidation(
            version=OBJECTIVE_AGENT_PHASE1_AJ_TRACE_SCHEMA_CHECKPOINT_VERSION,
            is_valid=False,
            blocking_flags=["missing_phase1_aj_trace_schema_checkpoint_report"],
        )

    if report.version != OBJECTIVE_AGENT_PHASE1_AJ_TRACE_SCHEMA_CHECKPOINT_VERSION:
        blocking_flags.append("invalid_phase1_aj_trace_schema_checkpoint_version")

    if not _clean_text(report.report_id):
        blocking_flags.append("missing_phase1_aj_trace_schema_checkpoint_report_id")

    if report.report_kind != OBJECTIVE_AGENT_PHASE1_AJ_TRACE_SCHEMA_CHECKPOINT_KIND:
        blocking_flags.append("invalid_phase1_aj_trace_schema_checkpoint_kind")

    if report.passed:
        if report.status != OBJECTIVE_AGENT_PHASE1_AJ_TRACE_SCHEMA_CHECKPOINT_STATUS_PASSED:
            blocking_flags.append(
                "passed_aj_trace_schema_checkpoint_must_have_passed_status"
            )

        if not report.source_checkpoint_passed:
            blocking_flags.append("passed_aj_trace_schema_requires_source_checkpoint")

        if report.trace_record_count != report.expected_trace_record_count:
            blocking_flags.append("aj_trace_schema_requires_exact_trace_record_count")

        if not report.all_trace_records_have_required_schema:
            blocking_flags.append("aj_trace_schema_requires_all_required_schema_fields")

        if not report.all_trace_records_are_aj_compatible:
            blocking_flags.append("aj_trace_schema_requires_all_records_compatible")

        if not report.all_trace_records_are_passive_review_only:
            blocking_flags.append("aj_trace_schema_requires_passive_review_only")

        if not report.no_judgment_routing_detected:
            blocking_flags.append("aj_trace_schema_requires_no_judgment_routing")

        if not report.no_judgment_call_detected:
            blocking_flags.append("aj_trace_schema_requires_no_judgment_call")

        if not report.no_judgment_mutation_allowed:
            blocking_flags.append("aj_trace_schema_requires_no_judgment_mutation")

    if not report.passed:
        if report.status != OBJECTIVE_AGENT_PHASE1_AJ_TRACE_SCHEMA_CHECKPOINT_STATUS_BLOCKED:
            blocking_flags.append(
                "blocked_aj_trace_schema_checkpoint_must_have_blocked_status"
            )

    required_true_flags = {
        "verifies_aj_compatible_trace_schema": (
            report.verifies_aj_compatible_trace_schema
        ),
        "verifies_passive_review_shape_only": (
            report.verifies_passive_review_shape_only
        ),
        "verifies_gate_4_only": report.verifies_gate_4_only,
        "checkpoint_only": report.checkpoint_only,
    }

    for flag_name, flag_value in required_true_flags.items():
        if flag_value is not True:
            blocking_flags.append(f"aj_trace_schema_requires_{flag_name}")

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
            blocking_flags.append(f"aj_trace_schema_may_not_{flag_name}")

    for trace in report.trace_records:
        if not trace.schema_fields_present:
            blocking_flags.append(f"aj_trace_missing_schema:{trace.stage_id}")

        if not trace.aj_review_compatible:
            blocking_flags.append(f"aj_trace_not_compatible:{trace.stage_id}")

        if trace.routes_or_controls_judgment:
            blocking_flags.append(f"aj_trace_routed_judgment:{trace.stage_id}")

        if trace.judgment_called:
            blocking_flags.append(f"aj_trace_called_judgment:{trace.stage_id}")

        if trace.judgment_mutation_allowed:
            blocking_flags.append(f"aj_trace_allowed_mutation:{trace.stage_id}")

    blocking_flags.extend(report.blocking_flags)
    warning_flags.extend(report.warning_flags)

    return ObjectiveAgentPhase1AJTraceSchemaCheckpointValidation(
        version=OBJECTIVE_AGENT_PHASE1_AJ_TRACE_SCHEMA_CHECKPOINT_VERSION,
        is_valid=not blocking_flags,
        report_id=report.report_id,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )