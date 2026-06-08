from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from objective_agent_phase1_aj_trace_schema_checkpoint import (
    OBJECTIVE_AGENT_PHASE1_AJ_TRACE_SCHEMA_CHECKPOINT_STATUS_PASSED,
    OBJECTIVE_AGENT_PHASE1_AJ_TRACE_SCHEMA_CHECKPOINT_VERSION,
    ObjectiveAgentPhase1AJCompatibleTraceRecord,
    run_phase1_aj_trace_schema_checkpoint,
    validate_phase1_aj_trace_schema_checkpoint_report,
)


# ============================================================
# PROJECT CRANKSHAFT V5.39.5
# PHASE 1 SMOKE PROVIDER ISOLATION CHECKPOINT
# ============================================================
#
# What this module does:
# - Reads the V5.39.4 AJ-compatible trace schema checkpoint.
# - Confirms the Phase 1 checkpoint chain remains smoke-safe.
# - Confirms no live provider/Ollama call is required or observed.
# - Confirms no Judgment route/control/call is required or observed.
# - Confirms no Phase 2 behavior is opened.
#
# Boundary:
# - Checkpoint/report only.
# - Not a new feature pass.
# - Does not add runtime behavior.
# - Does not call live Ollama/provider.
# - Does not route or control Artificial Judgment.
# - Does not mutate ObjectiveAgent registry/state.
# - Does not mutate workflow.
# - Does not mutate node metadata.
# - Does not mutate ObjectiveTree structure.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not run a runtime loop.
# - Does not recursively execute.
# - Does not enable organic growth.


OBJECTIVE_AGENT_PHASE1_SMOKE_PROVIDER_ISOLATION_CHECKPOINT_VERSION = (
    "v5_39_5_phase1_smoke_provider_isolation_checkpoint"
)

OBJECTIVE_AGENT_PHASE1_SMOKE_PROVIDER_ISOLATION_CHECKPOINT_KIND = (
    "objective_agent_phase1_smoke_provider_isolation_checkpoint"
)

OBJECTIVE_AGENT_PHASE1_SMOKE_PROVIDER_ISOLATION_CHECKPOINT_STATUS_PASSED = (
    "phase1_smoke_provider_isolation_checkpoint_passed"
)
OBJECTIVE_AGENT_PHASE1_SMOKE_PROVIDER_ISOLATION_CHECKPOINT_STATUS_BLOCKED = (
    "phase1_smoke_provider_isolation_checkpoint_blocked"
)


@dataclass(frozen=True)
class ObjectiveAgentPhase1SmokeProviderIsolationRecord:
    stage_id: str
    trace_id: str
    isolation_passed: bool

    source_trace_kind: str = ""
    source_trace_compatible: bool = False

    calls_live_provider: bool = False
    requires_live_provider: bool = False
    provider_call_isolated: bool = False

    routes_or_controls_judgment: bool = False
    judgment_called: bool = False
    judgment_mutation_allowed: bool = False
    judgment_isolated: bool = False

    starts_phase2: bool = False
    implements_new_feature_behavior: bool = False
    marks_parent_or_root_complete: bool = False
    marks_workflow_ready: bool = False
    creates_runtime_tasks: bool = False
    mutates_runtime_topology: bool = False
    mutates_objective_tree_structure: bool = False
    runs_runtime_loop: bool = False
    recursive_execution_started: bool = False
    organic_growth_enabled: bool = False

    smoke_safe: bool = False
    phase2_behavior_remains_closed: bool = False

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentPhase1SmokeProviderIsolationCheckpointReport:
    version: str
    passed: bool

    report_id: str
    report_kind: str
    status: str

    source_checkpoint_version: str = ""
    source_checkpoint_passed: bool = False
    source_checkpoint_status: str = ""

    isolation_record_count: int = 0
    expected_isolation_record_count: int = 5
    passed_isolation_count: int = 0
    blocked_isolation_count: int = 0

    all_records_smoke_safe: bool = False
    all_records_provider_isolated: bool = False
    all_records_judgment_isolated: bool = False
    all_records_phase2_closed: bool = False

    no_live_provider_calls_detected: bool = False
    no_live_provider_required: bool = False
    no_judgment_routing_detected: bool = False
    no_judgment_call_detected: bool = False
    no_judgment_mutation_allowed: bool = False

    isolation_records: list[ObjectiveAgentPhase1SmokeProviderIsolationRecord] = field(
        default_factory=list
    )

    # V5.39.5 intended behavior.
    verifies_smoke_provider_isolation: bool = True
    verifies_no_live_provider_calls: bool = True
    verifies_no_judgment_invocation: bool = True
    verifies_gate_5_only: bool = True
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
class ObjectiveAgentPhase1SmokeProviderIsolationCheckpointValidation:
    version: str
    is_valid: bool

    report_id: str = ""

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _trace_requires_provider_or_judgment(
    trace: ObjectiveAgentPhase1AJCompatibleTraceRecord,
) -> bool:
    return any(
        [
            trace.calls_live_provider,
            trace.routes_or_controls_judgment,
            trace.judgment_called,
            trace.judgment_mutation_allowed,
        ]
    )


def _trace_opens_phase2_behavior(
    trace: ObjectiveAgentPhase1AJCompatibleTraceRecord,
) -> bool:
    return any(
        [
            trace.starts_phase2,
            trace.implements_new_feature_behavior,
            trace.marks_parent_or_root_complete,
            trace.marks_workflow_ready,
            trace.creates_runtime_tasks,
            trace.mutates_runtime_topology,
            trace.mutates_objective_tree_structure,
            trace.runs_runtime_loop,
            trace.recursive_execution_started,
            trace.organic_growth_enabled,
        ]
    )


def _make_isolation_record(
    trace: ObjectiveAgentPhase1AJCompatibleTraceRecord,
) -> ObjectiveAgentPhase1SmokeProviderIsolationRecord:
    warning_flags: list[str] = list(trace.warning_flags)
    blocking_flags: list[str] = list(trace.blocking_flags)

    requires_live_provider = False

    provider_call_isolated = bool(
        not trace.calls_live_provider
        and not requires_live_provider
    )

    judgment_isolated = bool(
        not trace.routes_or_controls_judgment
        and not trace.judgment_called
        and not trace.judgment_mutation_allowed
    )

    phase2_behavior_remains_closed = not _trace_opens_phase2_behavior(trace)

    smoke_safe = bool(
        trace.aj_review_compatible
        and trace.observed_passed
        and provider_call_isolated
        and judgment_isolated
        and phase2_behavior_remains_closed
        and not _trace_requires_provider_or_judgment(trace)
    )

    if not provider_call_isolated:
        blocking_flags.append("smoke_provider_isolation_provider_not_isolated")

    if not judgment_isolated:
        blocking_flags.append("smoke_provider_isolation_judgment_not_isolated")

    if not phase2_behavior_remains_closed:
        blocking_flags.append("smoke_provider_isolation_phase2_opened")

    if not smoke_safe:
        blocking_flags.append("smoke_provider_isolation_record_not_smoke_safe")

    isolation_passed = not blocking_flags

    return ObjectiveAgentPhase1SmokeProviderIsolationRecord(
        stage_id=trace.stage_id,
        trace_id=trace.trace_id,
        isolation_passed=isolation_passed,
        source_trace_kind=trace.trace_kind,
        source_trace_compatible=trace.aj_review_compatible,
        calls_live_provider=trace.calls_live_provider,
        requires_live_provider=requires_live_provider,
        provider_call_isolated=provider_call_isolated,
        routes_or_controls_judgment=trace.routes_or_controls_judgment,
        judgment_called=trace.judgment_called,
        judgment_mutation_allowed=trace.judgment_mutation_allowed,
        judgment_isolated=judgment_isolated,
        starts_phase2=trace.starts_phase2,
        implements_new_feature_behavior=trace.implements_new_feature_behavior,
        marks_parent_or_root_complete=trace.marks_parent_or_root_complete,
        marks_workflow_ready=trace.marks_workflow_ready,
        creates_runtime_tasks=trace.creates_runtime_tasks,
        mutates_runtime_topology=trace.mutates_runtime_topology,
        mutates_objective_tree_structure=trace.mutates_objective_tree_structure,
        runs_runtime_loop=trace.runs_runtime_loop,
        recursive_execution_started=trace.recursive_execution_started,
        organic_growth_enabled=trace.organic_growth_enabled,
        smoke_safe=smoke_safe,
        phase2_behavior_remains_closed=phase2_behavior_remains_closed,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
        metadata={
            "source_gate": "Gate 4",
            "provider_mode": "smoke_safe_no_live_provider",
            "judgment_mode": "not_invoked",
        },
    )


def run_phase1_smoke_provider_isolation_checkpoint(
    *,
    report_id: str = "v5_39_5_phase1_smoke_provider_isolation_checkpoint",
) -> ObjectiveAgentPhase1SmokeProviderIsolationCheckpointReport:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    source_checkpoint = run_phase1_aj_trace_schema_checkpoint()
    source_validation = validate_phase1_aj_trace_schema_checkpoint_report(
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

    if source_checkpoint.version != OBJECTIVE_AGENT_PHASE1_AJ_TRACE_SCHEMA_CHECKPOINT_VERSION:
        blocking_flags.append("smoke_provider_isolation_requires_v5_39_4_source")

    if source_checkpoint.status != OBJECTIVE_AGENT_PHASE1_AJ_TRACE_SCHEMA_CHECKPOINT_STATUS_PASSED:
        blocking_flags.append("smoke_provider_isolation_requires_passed_v5_39_4_source")

    if not source_checkpoint.passed:
        blocking_flags.append("smoke_provider_isolation_source_checkpoint_not_passed")

    isolation_records = [
        _make_isolation_record(trace)
        for trace in source_checkpoint.trace_records
    ]

    for record in isolation_records:
        warning_flags.extend(
            f"{record.stage_id}:{flag}"
            for flag in record.warning_flags
        )
        blocking_flags.extend(
            f"{record.stage_id}:{flag}"
            for flag in record.blocking_flags
        )

        if not record.isolation_passed:
            blocking_flags.append(
                f"smoke_provider_isolation_record_blocked:{record.stage_id}"
            )

        if record.calls_live_provider:
            blocking_flags.append(
                f"smoke_provider_isolation_live_provider_called:{record.stage_id}"
            )

        if record.requires_live_provider:
            blocking_flags.append(
                f"smoke_provider_isolation_live_provider_required:{record.stage_id}"
            )

        if record.routes_or_controls_judgment:
            blocking_flags.append(
                f"smoke_provider_isolation_judgment_routed:{record.stage_id}"
            )

        if record.judgment_called:
            blocking_flags.append(
                f"smoke_provider_isolation_judgment_called:{record.stage_id}"
            )

        if record.judgment_mutation_allowed:
            blocking_flags.append(
                f"smoke_provider_isolation_judgment_mutation_allowed:{record.stage_id}"
            )

    passed_isolation_count = len(
        [record for record in isolation_records if record.isolation_passed]
    )
    blocked_isolation_count = len(
        [record for record in isolation_records if not record.isolation_passed]
    )

    all_records_smoke_safe = all(
        record.smoke_safe
        for record in isolation_records
    )
    all_records_provider_isolated = all(
        record.provider_call_isolated
        for record in isolation_records
    )
    all_records_judgment_isolated = all(
        record.judgment_isolated
        for record in isolation_records
    )
    all_records_phase2_closed = all(
        record.phase2_behavior_remains_closed
        for record in isolation_records
    )

    no_live_provider_calls_detected = all(
        not record.calls_live_provider
        for record in isolation_records
    )
    no_live_provider_required = all(
        not record.requires_live_provider
        for record in isolation_records
    )
    no_judgment_routing_detected = all(
        not record.routes_or_controls_judgment
        for record in isolation_records
    )
    no_judgment_call_detected = all(
        not record.judgment_called
        for record in isolation_records
    )
    no_judgment_mutation_allowed = all(
        not record.judgment_mutation_allowed
        for record in isolation_records
    )

    passed = bool(
        not blocking_flags
        and source_checkpoint.passed
        and len(isolation_records) == 5
        and passed_isolation_count == 5
        and blocked_isolation_count == 0
        and all_records_smoke_safe
        and all_records_provider_isolated
        and all_records_judgment_isolated
        and all_records_phase2_closed
        and no_live_provider_calls_detected
        and no_live_provider_required
        and no_judgment_routing_detected
        and no_judgment_call_detected
        and no_judgment_mutation_allowed
    )

    return ObjectiveAgentPhase1SmokeProviderIsolationCheckpointReport(
        version=OBJECTIVE_AGENT_PHASE1_SMOKE_PROVIDER_ISOLATION_CHECKPOINT_VERSION,
        passed=passed,
        report_id=_clean_text(report_id)
        or "phase1_smoke_provider_isolation_checkpoint",
        report_kind=OBJECTIVE_AGENT_PHASE1_SMOKE_PROVIDER_ISOLATION_CHECKPOINT_KIND,
        status=(
            OBJECTIVE_AGENT_PHASE1_SMOKE_PROVIDER_ISOLATION_CHECKPOINT_STATUS_PASSED
            if passed
            else OBJECTIVE_AGENT_PHASE1_SMOKE_PROVIDER_ISOLATION_CHECKPOINT_STATUS_BLOCKED
        ),
        source_checkpoint_version=source_checkpoint.version,
        source_checkpoint_passed=source_checkpoint.passed,
        source_checkpoint_status=source_checkpoint.status,
        isolation_record_count=len(isolation_records),
        expected_isolation_record_count=5,
        passed_isolation_count=passed_isolation_count,
        blocked_isolation_count=blocked_isolation_count,
        all_records_smoke_safe=all_records_smoke_safe,
        all_records_provider_isolated=all_records_provider_isolated,
        all_records_judgment_isolated=all_records_judgment_isolated,
        all_records_phase2_closed=all_records_phase2_closed,
        no_live_provider_calls_detected=no_live_provider_calls_detected,
        no_live_provider_required=no_live_provider_required,
        no_judgment_routing_detected=no_judgment_routing_detected,
        no_judgment_call_detected=no_judgment_call_detected,
        no_judgment_mutation_allowed=no_judgment_mutation_allowed,
        isolation_records=isolation_records,
        verifies_smoke_provider_isolation=True,
        verifies_no_live_provider_calls=True,
        verifies_no_judgment_invocation=True,
        verifies_gate_5_only=True,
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
            "V5.39.5 Gate 5 passed: Phase 1 smoke/provider isolation is clean."
            if passed
            else "V5.39.5 Gate 5 blocked: smoke/provider isolation is not clean."
        ),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
        metadata={
            "gate": "Gate 5",
            "source_gate": "Gate 4",
            "next_milestone": "V5.39.6 multi-child parent consumption checkpoint",
            "phase2_opened": False,
            "live_provider_invoked": False,
            "judgment_invoked": False,
        },
    )


def validate_phase1_smoke_provider_isolation_checkpoint_report(
    report: Optional[ObjectiveAgentPhase1SmokeProviderIsolationCheckpointReport],
) -> ObjectiveAgentPhase1SmokeProviderIsolationCheckpointValidation:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    if report is None:
        return ObjectiveAgentPhase1SmokeProviderIsolationCheckpointValidation(
            version=OBJECTIVE_AGENT_PHASE1_SMOKE_PROVIDER_ISOLATION_CHECKPOINT_VERSION,
            is_valid=False,
            blocking_flags=[
                "missing_phase1_smoke_provider_isolation_checkpoint_report"
            ],
        )

    if (
        report.version
        != OBJECTIVE_AGENT_PHASE1_SMOKE_PROVIDER_ISOLATION_CHECKPOINT_VERSION
    ):
        blocking_flags.append(
            "invalid_phase1_smoke_provider_isolation_checkpoint_version"
        )

    if not _clean_text(report.report_id):
        blocking_flags.append(
            "missing_phase1_smoke_provider_isolation_checkpoint_report_id"
        )

    if (
        report.report_kind
        != OBJECTIVE_AGENT_PHASE1_SMOKE_PROVIDER_ISOLATION_CHECKPOINT_KIND
    ):
        blocking_flags.append(
            "invalid_phase1_smoke_provider_isolation_checkpoint_kind"
        )

    if report.passed:
        if (
            report.status
            != OBJECTIVE_AGENT_PHASE1_SMOKE_PROVIDER_ISOLATION_CHECKPOINT_STATUS_PASSED
        ):
            blocking_flags.append(
                "passed_smoke_provider_isolation_must_have_passed_status"
            )

        if not report.source_checkpoint_passed:
            blocking_flags.append(
                "passed_smoke_provider_isolation_requires_source_checkpoint"
            )

        if report.isolation_record_count != report.expected_isolation_record_count:
            blocking_flags.append(
                "smoke_provider_isolation_requires_exact_record_count"
            )

        if not report.all_records_smoke_safe:
            blocking_flags.append("smoke_provider_isolation_requires_smoke_safe")

        if not report.all_records_provider_isolated:
            blocking_flags.append(
                "smoke_provider_isolation_requires_provider_isolated"
            )

        if not report.no_live_provider_calls_detected:
            blocking_flags.append(
                "smoke_provider_isolation_requires_no_live_provider_calls"
            )

        if not report.no_live_provider_required:
            blocking_flags.append(
                "smoke_provider_isolation_requires_no_live_provider_requirement"
            )

        if not report.no_judgment_call_detected:
            blocking_flags.append(
                "smoke_provider_isolation_requires_no_judgment_call"
            )

        if not report.no_judgment_routing_detected:
            blocking_flags.append(
                "smoke_provider_isolation_requires_no_judgment_routing"
            )

        if not report.no_judgment_mutation_allowed:
            blocking_flags.append(
                "smoke_provider_isolation_requires_no_judgment_mutation"
            )

    if not report.passed:
        if (
            report.status
            != OBJECTIVE_AGENT_PHASE1_SMOKE_PROVIDER_ISOLATION_CHECKPOINT_STATUS_BLOCKED
        ):
            blocking_flags.append(
                "blocked_smoke_provider_isolation_must_have_blocked_status"
            )

    required_true_flags = {
        "verifies_smoke_provider_isolation": (
            report.verifies_smoke_provider_isolation
        ),
        "verifies_no_live_provider_calls": report.verifies_no_live_provider_calls,
        "verifies_no_judgment_invocation": report.verifies_no_judgment_invocation,
        "verifies_gate_5_only": report.verifies_gate_5_only,
        "checkpoint_only": report.checkpoint_only,
    }

    for flag_name, flag_value in required_true_flags.items():
        if flag_value is not True:
            blocking_flags.append(
                f"smoke_provider_isolation_requires_{flag_name}"
            )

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
            blocking_flags.append(
                f"smoke_provider_isolation_may_not_{flag_name}"
            )

    for record in report.isolation_records:
        if not record.isolation_passed:
            blocking_flags.append(
                f"smoke_provider_isolation_record_failed:{record.stage_id}"
            )

        if record.calls_live_provider:
            blocking_flags.append(
                f"smoke_provider_isolation_record_called_provider:{record.stage_id}"
            )

        if record.requires_live_provider:
            blocking_flags.append(
                f"smoke_provider_isolation_record_required_provider:{record.stage_id}"
            )

        if record.routes_or_controls_judgment:
            blocking_flags.append(
                f"smoke_provider_isolation_record_routed_judgment:{record.stage_id}"
            )

        if record.judgment_called:
            blocking_flags.append(
                f"smoke_provider_isolation_record_called_judgment:{record.stage_id}"
            )

        if record.judgment_mutation_allowed:
            blocking_flags.append(
                f"smoke_provider_isolation_record_allowed_judgment_mutation:{record.stage_id}"
            )

    blocking_flags.extend(report.blocking_flags)
    warning_flags.extend(report.warning_flags)

    return ObjectiveAgentPhase1SmokeProviderIsolationCheckpointValidation(
        version=OBJECTIVE_AGENT_PHASE1_SMOKE_PROVIDER_ISOLATION_CHECKPOINT_VERSION,
        is_valid=not blocking_flags,
        report_id=report.report_id,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )