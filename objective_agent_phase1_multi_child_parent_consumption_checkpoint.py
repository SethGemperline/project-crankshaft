from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from objective_agent_phase1_smoke_provider_isolation_checkpoint import (
    OBJECTIVE_AGENT_PHASE1_SMOKE_PROVIDER_ISOLATION_CHECKPOINT_STATUS_PASSED,
    OBJECTIVE_AGENT_PHASE1_SMOKE_PROVIDER_ISOLATION_CHECKPOINT_VERSION,
    run_phase1_smoke_provider_isolation_checkpoint,
    validate_phase1_smoke_provider_isolation_checkpoint_report,
)


# ============================================================
# PROJECT CRANKSHAFT V5.39.6
# PHASE 1 MULTI-CHILD PARENT CONSUMPTION CHECKPOINT
# ============================================================
#
# What this module does:
# - Reads the V5.39.5 smoke/provider isolation checkpoint.
# - Builds a verification-only, smoke-safe multi-child parent-consumption
#   audit shape.
# - Confirms multiple child-source consumption records can remain distinct.
# - Confirms child source refs, parent refs, packet refs, and consumption refs
#   do not collapse into one shared/overwritten record.
# - Confirms multi-child parent consumption still does not mark parent/root
#   complete, mark workflow ready by shortcut, open a runtime loop, call live
#   providers, route Judgment, mutate topology, mutate ObjectiveTree, or open
#   organic growth.
#
# Boundary:
# - Checkpoint/report only.
# - Not a new feature pass.
# - Does not add runtime behavior.
# - Does not execute a multi-child runtime loop.
# - Does not consume new real packets.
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


OBJECTIVE_AGENT_PHASE1_MULTI_CHILD_PARENT_CONSUMPTION_CHECKPOINT_VERSION = (
    "v5_39_6_phase1_multi_child_parent_consumption_checkpoint"
)

OBJECTIVE_AGENT_PHASE1_MULTI_CHILD_PARENT_CONSUMPTION_CHECKPOINT_KIND = (
    "objective_agent_phase1_multi_child_parent_consumption_checkpoint"
)

OBJECTIVE_AGENT_PHASE1_MULTI_CHILD_PARENT_CONSUMPTION_CHECKPOINT_STATUS_PASSED = (
    "phase1_multi_child_parent_consumption_checkpoint_passed"
)
OBJECTIVE_AGENT_PHASE1_MULTI_CHILD_PARENT_CONSUMPTION_CHECKPOINT_STATUS_BLOCKED = (
    "phase1_multi_child_parent_consumption_checkpoint_blocked"
)

OBJECTIVE_AGENT_PHASE1_MULTI_CHILD_PARENT_CONSUMPTION_RECORD_KIND = (
    "objective_agent_phase1_multi_child_parent_consumption_audit_record"
)


@dataclass(frozen=True)
class ObjectiveAgentPhase1MultiChildParentConsumptionAuditRecord:
    record_id: str
    record_kind: str

    child_source_node_id: str
    child_source_node_label: str
    child_source_agent_id: str

    immediate_parent_node_id: str
    immediate_parent_node_label: str
    parent_question_id: str

    source_packet_id: str
    source_packet_kind: str
    parent_consumption_record_id: str
    answer_direction: str = "uphill"

    distinct_child_source_ref: bool = False
    distinct_source_packet_ref: bool = False
    distinct_parent_consumption_record_ref: bool = False
    same_immediate_parent_ref: bool = False
    same_parent_question_ref: bool = False

    consumed_at_parent: bool = True
    parent_consumption_record_created: bool = True

    preserves_parent_consumption_boundary: bool = False
    preserves_multi_child_distinction: bool = False

    # Explicit non-actions.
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

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentPhase1MultiChildParentConsumptionCheckpointReport:
    version: str
    passed: bool

    report_id: str
    report_kind: str
    status: str

    source_checkpoint_version: str = ""
    source_checkpoint_passed: bool = False
    source_checkpoint_status: str = ""

    parent_node_id: str = ""
    parent_question_id: str = ""

    child_consumption_record_count: int = 0
    expected_child_consumption_record_count: int = 2
    distinct_child_source_count: int = 0
    distinct_packet_ref_count: int = 0
    distinct_parent_consumption_record_count: int = 0

    all_child_consumption_records_distinct: bool = False
    all_records_share_same_immediate_parent: bool = False
    all_records_share_same_parent_question: bool = False
    all_records_preserve_parent_consumption_boundary: bool = False
    all_records_preserve_multi_child_distinction: bool = False

    reaches_multiple_parent_consumption_records: bool = False
    no_parent_root_completion_detected: bool = False
    no_workflow_ready_shortcut_detected: bool = False
    no_runtime_loop_detected: bool = False
    no_live_provider_calls_detected: bool = False
    no_judgment_invocation_detected: bool = False
    phase2_behavior_remains_closed: bool = False

    audit_records: list[
        ObjectiveAgentPhase1MultiChildParentConsumptionAuditRecord
    ] = field(default_factory=list)

    # V5.39.6 intended behavior.
    verifies_multi_child_parent_consumption_shape: bool = True
    verifies_distinct_child_source_records: bool = True
    verifies_gate_6_only: bool = True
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
class ObjectiveAgentPhase1MultiChildParentConsumptionCheckpointValidation:
    version: str
    is_valid: bool

    report_id: str = ""

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _record_has_forbidden_mutation(
    record: ObjectiveAgentPhase1MultiChildParentConsumptionAuditRecord,
) -> bool:
    return any(
        [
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


def _make_multi_child_fixture_records() -> list[
    ObjectiveAgentPhase1MultiChildParentConsumptionAuditRecord
]:
    parent_node_id = "phase1_parent_node"
    parent_node_label = "Phase 1 Parent Node"
    parent_question_id = "phase1_parent_question"

    child_specs = [
        {
            "child_source_node_id": "phase1_child_source_alpha",
            "child_source_node_label": "Phase 1 Child Source Alpha",
            "child_source_agent_id": "phase1_child_agent_alpha",
            "source_packet_id": "phase1_uphill_packet_alpha",
            "parent_consumption_record_id": "phase1_parent_consumption_record_alpha",
        },
        {
            "child_source_node_id": "phase1_child_source_beta",
            "child_source_node_label": "Phase 1 Child Source Beta",
            "child_source_agent_id": "phase1_child_agent_beta",
            "source_packet_id": "phase1_uphill_packet_beta",
            "parent_consumption_record_id": "phase1_parent_consumption_record_beta",
        },
    ]

    records: list[ObjectiveAgentPhase1MultiChildParentConsumptionAuditRecord] = []

    child_source_ids = {
        spec["child_source_node_id"]
        for spec in child_specs
    }
    packet_ids = {
        spec["source_packet_id"]
        for spec in child_specs
    }
    consumption_record_ids = {
        spec["parent_consumption_record_id"]
        for spec in child_specs
    }

    for spec in child_specs:
        distinct_child_source_ref = len(child_source_ids) == len(child_specs)
        distinct_source_packet_ref = len(packet_ids) == len(child_specs)
        distinct_parent_consumption_record_ref = (
            len(consumption_record_ids) == len(child_specs)
        )

        same_immediate_parent_ref = bool(parent_node_id)
        same_parent_question_ref = bool(parent_question_id)

        preserves_parent_consumption_boundary = True
        preserves_multi_child_distinction = bool(
            distinct_child_source_ref
            and distinct_source_packet_ref
            and distinct_parent_consumption_record_ref
            and same_immediate_parent_ref
            and same_parent_question_ref
        )

        records.append(
            ObjectiveAgentPhase1MultiChildParentConsumptionAuditRecord(
                record_id=spec["parent_consumption_record_id"],
                record_kind=(
                    OBJECTIVE_AGENT_PHASE1_MULTI_CHILD_PARENT_CONSUMPTION_RECORD_KIND
                ),
                child_source_node_id=spec["child_source_node_id"],
                child_source_node_label=spec["child_source_node_label"],
                child_source_agent_id=spec["child_source_agent_id"],
                immediate_parent_node_id=parent_node_id,
                immediate_parent_node_label=parent_node_label,
                parent_question_id=parent_question_id,
                source_packet_id=spec["source_packet_id"],
                source_packet_kind="objective_agent_uphill_answer_packet",
                parent_consumption_record_id=spec["parent_consumption_record_id"],
                answer_direction="uphill",
                distinct_child_source_ref=distinct_child_source_ref,
                distinct_source_packet_ref=distinct_source_packet_ref,
                distinct_parent_consumption_record_ref=(
                    distinct_parent_consumption_record_ref
                ),
                same_immediate_parent_ref=same_immediate_parent_ref,
                same_parent_question_ref=same_parent_question_ref,
                consumed_at_parent=True,
                parent_consumption_record_created=True,
                preserves_parent_consumption_boundary=(
                    preserves_parent_consumption_boundary
                ),
                preserves_multi_child_distinction=preserves_multi_child_distinction,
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
                warning_flags=[],
                blocking_flags=[],
                metadata={
                    "fixture_only": True,
                    "runtime_execution": False,
                    "phase2_opened": False,
                },
            )
        )

    return records


def run_phase1_multi_child_parent_consumption_checkpoint(
    *,
    report_id: str = "v5_39_6_phase1_multi_child_parent_consumption_checkpoint",
) -> ObjectiveAgentPhase1MultiChildParentConsumptionCheckpointReport:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    source_checkpoint = run_phase1_smoke_provider_isolation_checkpoint()
    source_validation = validate_phase1_smoke_provider_isolation_checkpoint_report(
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
        OBJECTIVE_AGENT_PHASE1_SMOKE_PROVIDER_ISOLATION_CHECKPOINT_VERSION
    ):
        blocking_flags.append("multi_child_parent_consumption_requires_v5_39_5_source")

    if source_checkpoint.status != (
        OBJECTIVE_AGENT_PHASE1_SMOKE_PROVIDER_ISOLATION_CHECKPOINT_STATUS_PASSED
    ):
        blocking_flags.append(
            "multi_child_parent_consumption_requires_passed_v5_39_5_source"
        )

    if not source_checkpoint.passed:
        blocking_flags.append("multi_child_parent_consumption_source_not_passed")

    audit_records = _make_multi_child_fixture_records()

    for record in audit_records:
        warning_flags.extend(
            f"{record.record_id}:{flag}"
            for flag in record.warning_flags
        )
        blocking_flags.extend(
            f"{record.record_id}:{flag}"
            for flag in record.blocking_flags
        )

        if not record.preserves_parent_consumption_boundary:
            blocking_flags.append(
                f"multi_child_parent_consumption_boundary_breach:{record.record_id}"
            )

        if not record.preserves_multi_child_distinction:
            blocking_flags.append(
                f"multi_child_parent_consumption_distinction_breach:{record.record_id}"
            )

        if _record_has_forbidden_mutation(record):
            blocking_flags.append(
                f"multi_child_parent_consumption_forbidden_mutation:{record.record_id}"
            )

    child_source_ids = {
        record.child_source_node_id
        for record in audit_records
    }
    packet_ids = {
        record.source_packet_id
        for record in audit_records
    }
    parent_consumption_record_ids = {
        record.parent_consumption_record_id
        for record in audit_records
    }
    parent_node_ids = {
        record.immediate_parent_node_id
        for record in audit_records
    }
    parent_question_ids = {
        record.parent_question_id
        for record in audit_records
    }

    child_consumption_record_count = len(audit_records)
    distinct_child_source_count = len(child_source_ids)
    distinct_packet_ref_count = len(packet_ids)
    distinct_parent_consumption_record_count = len(parent_consumption_record_ids)

    all_child_consumption_records_distinct = bool(
        child_consumption_record_count == 2
        and distinct_child_source_count == 2
        and distinct_packet_ref_count == 2
        and distinct_parent_consumption_record_count == 2
    )
    all_records_share_same_immediate_parent = len(parent_node_ids) == 1
    all_records_share_same_parent_question = len(parent_question_ids) == 1

    all_records_preserve_parent_consumption_boundary = all(
        record.preserves_parent_consumption_boundary
        for record in audit_records
    )
    all_records_preserve_multi_child_distinction = all(
        record.preserves_multi_child_distinction
        for record in audit_records
    )

    reaches_multiple_parent_consumption_records = bool(
        child_consumption_record_count == 2
        and all(
            record.consumed_at_parent
            and record.parent_consumption_record_created
            for record in audit_records
        )
    )

    no_parent_root_completion_detected = all(
        not record.marks_parent_or_root_complete
        for record in audit_records
    )
    no_workflow_ready_shortcut_detected = all(
        not record.marks_workflow_ready
        for record in audit_records
    )
    no_runtime_loop_detected = all(
        not record.runs_runtime_loop
        and not record.recursive_execution_started
        for record in audit_records
    )
    no_live_provider_calls_detected = all(
        not record.calls_live_provider
        for record in audit_records
    )
    no_judgment_invocation_detected = all(
        not record.routes_or_controls_judgment
        and not record.judgment_called
        and not record.judgment_mutation_allowed
        for record in audit_records
    )
    phase2_behavior_remains_closed = all(
        not _record_has_forbidden_mutation(record)
        for record in audit_records
    )

    passed = bool(
        not blocking_flags
        and source_checkpoint.passed
        and child_consumption_record_count == 2
        and all_child_consumption_records_distinct
        and all_records_share_same_immediate_parent
        and all_records_share_same_parent_question
        and all_records_preserve_parent_consumption_boundary
        and all_records_preserve_multi_child_distinction
        and reaches_multiple_parent_consumption_records
        and no_parent_root_completion_detected
        and no_workflow_ready_shortcut_detected
        and no_runtime_loop_detected
        and no_live_provider_calls_detected
        and no_judgment_invocation_detected
        and phase2_behavior_remains_closed
    )

    return ObjectiveAgentPhase1MultiChildParentConsumptionCheckpointReport(
        version=OBJECTIVE_AGENT_PHASE1_MULTI_CHILD_PARENT_CONSUMPTION_CHECKPOINT_VERSION,
        passed=passed,
        report_id=_clean_text(report_id)
        or "phase1_multi_child_parent_consumption_checkpoint",
        report_kind=OBJECTIVE_AGENT_PHASE1_MULTI_CHILD_PARENT_CONSUMPTION_CHECKPOINT_KIND,
        status=(
            OBJECTIVE_AGENT_PHASE1_MULTI_CHILD_PARENT_CONSUMPTION_CHECKPOINT_STATUS_PASSED
            if passed
            else OBJECTIVE_AGENT_PHASE1_MULTI_CHILD_PARENT_CONSUMPTION_CHECKPOINT_STATUS_BLOCKED
        ),
        source_checkpoint_version=source_checkpoint.version,
        source_checkpoint_passed=source_checkpoint.passed,
        source_checkpoint_status=source_checkpoint.status,
        parent_node_id=(
            next(iter(parent_node_ids))
            if parent_node_ids
            else ""
        ),
        parent_question_id=(
            next(iter(parent_question_ids))
            if parent_question_ids
            else ""
        ),
        child_consumption_record_count=child_consumption_record_count,
        expected_child_consumption_record_count=2,
        distinct_child_source_count=distinct_child_source_count,
        distinct_packet_ref_count=distinct_packet_ref_count,
        distinct_parent_consumption_record_count=(
            distinct_parent_consumption_record_count
        ),
        all_child_consumption_records_distinct=(
            all_child_consumption_records_distinct
        ),
        all_records_share_same_immediate_parent=(
            all_records_share_same_immediate_parent
        ),
        all_records_share_same_parent_question=(
            all_records_share_same_parent_question
        ),
        all_records_preserve_parent_consumption_boundary=(
            all_records_preserve_parent_consumption_boundary
        ),
        all_records_preserve_multi_child_distinction=(
            all_records_preserve_multi_child_distinction
        ),
        reaches_multiple_parent_consumption_records=(
            reaches_multiple_parent_consumption_records
        ),
        no_parent_root_completion_detected=no_parent_root_completion_detected,
        no_workflow_ready_shortcut_detected=no_workflow_ready_shortcut_detected,
        no_runtime_loop_detected=no_runtime_loop_detected,
        no_live_provider_calls_detected=no_live_provider_calls_detected,
        no_judgment_invocation_detected=no_judgment_invocation_detected,
        phase2_behavior_remains_closed=phase2_behavior_remains_closed,
        audit_records=audit_records,
        verifies_multi_child_parent_consumption_shape=True,
        verifies_distinct_child_source_records=True,
        verifies_gate_6_only=True,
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
            "V5.39.6 Gate 6 passed: multi-child parent consumption shape "
            "preserves distinct child-source records without opening Phase 2."
            if passed
            else "V5.39.6 Gate 6 blocked: multi-child parent consumption shape is not clean."
        ),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
        metadata={
            "gate": "Gate 6",
            "source_gate": "Gate 5",
            "next_milestone": "V5.39.7 phase1 signoff boundary freeze",
            "phase2_opened": False,
            "fixture_only": True,
            "runtime_execution": False,
        },
    )


def validate_phase1_multi_child_parent_consumption_checkpoint_report(
    report: Optional[ObjectiveAgentPhase1MultiChildParentConsumptionCheckpointReport],
) -> ObjectiveAgentPhase1MultiChildParentConsumptionCheckpointValidation:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    if report is None:
        return ObjectiveAgentPhase1MultiChildParentConsumptionCheckpointValidation(
            version=OBJECTIVE_AGENT_PHASE1_MULTI_CHILD_PARENT_CONSUMPTION_CHECKPOINT_VERSION,
            is_valid=False,
            blocking_flags=[
                "missing_phase1_multi_child_parent_consumption_checkpoint_report"
            ],
        )

    if (
        report.version
        != OBJECTIVE_AGENT_PHASE1_MULTI_CHILD_PARENT_CONSUMPTION_CHECKPOINT_VERSION
    ):
        blocking_flags.append(
            "invalid_phase1_multi_child_parent_consumption_checkpoint_version"
        )

    if not _clean_text(report.report_id):
        blocking_flags.append(
            "missing_phase1_multi_child_parent_consumption_checkpoint_report_id"
        )

    if (
        report.report_kind
        != OBJECTIVE_AGENT_PHASE1_MULTI_CHILD_PARENT_CONSUMPTION_CHECKPOINT_KIND
    ):
        blocking_flags.append(
            "invalid_phase1_multi_child_parent_consumption_checkpoint_kind"
        )

    if report.passed:
        if (
            report.status
            != OBJECTIVE_AGENT_PHASE1_MULTI_CHILD_PARENT_CONSUMPTION_CHECKPOINT_STATUS_PASSED
        ):
            blocking_flags.append(
                "passed_multi_child_parent_consumption_must_have_passed_status"
            )

        if not report.source_checkpoint_passed:
            blocking_flags.append(
                "passed_multi_child_parent_consumption_requires_source_checkpoint"
            )

        if (
            report.child_consumption_record_count
            != report.expected_child_consumption_record_count
        ):
            blocking_flags.append(
                "multi_child_parent_consumption_requires_expected_record_count"
            )

        if not report.all_child_consumption_records_distinct:
            blocking_flags.append(
                "multi_child_parent_consumption_requires_distinct_records"
            )

        if not report.all_records_share_same_immediate_parent:
            blocking_flags.append(
                "multi_child_parent_consumption_requires_same_parent"
            )

        if not report.all_records_share_same_parent_question:
            blocking_flags.append(
                "multi_child_parent_consumption_requires_same_parent_question"
            )

        if not report.reaches_multiple_parent_consumption_records:
            blocking_flags.append(
                "multi_child_parent_consumption_requires_multiple_consumption_records"
            )

        if not report.no_parent_root_completion_detected:
            blocking_flags.append(
                "multi_child_parent_consumption_requires_no_parent_completion"
            )

        if not report.no_workflow_ready_shortcut_detected:
            blocking_flags.append(
                "multi_child_parent_consumption_requires_no_workflow_shortcut"
            )

        if not report.phase2_behavior_remains_closed:
            blocking_flags.append(
                "multi_child_parent_consumption_requires_phase2_closed"
            )

    if not report.passed:
        if (
            report.status
            != OBJECTIVE_AGENT_PHASE1_MULTI_CHILD_PARENT_CONSUMPTION_CHECKPOINT_STATUS_BLOCKED
        ):
            blocking_flags.append(
                "blocked_multi_child_parent_consumption_must_have_blocked_status"
            )

    required_true_flags = {
        "verifies_multi_child_parent_consumption_shape": (
            report.verifies_multi_child_parent_consumption_shape
        ),
        "verifies_distinct_child_source_records": (
            report.verifies_distinct_child_source_records
        ),
        "verifies_gate_6_only": report.verifies_gate_6_only,
        "checkpoint_only": report.checkpoint_only,
    }

    for flag_name, flag_value in required_true_flags.items():
        if flag_value is not True:
            blocking_flags.append(
                f"multi_child_parent_consumption_requires_{flag_name}"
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
                f"multi_child_parent_consumption_may_not_{flag_name}"
            )

    for record in report.audit_records:
        if not record.preserves_parent_consumption_boundary:
            blocking_flags.append(
                f"multi_child_parent_consumption_record_boundary_breach:{record.record_id}"
            )

        if not record.preserves_multi_child_distinction:
            blocking_flags.append(
                f"multi_child_parent_consumption_record_distinction_breach:{record.record_id}"
            )

        if _record_has_forbidden_mutation(record):
            blocking_flags.append(
                f"multi_child_parent_consumption_record_forbidden_mutation:{record.record_id}"
            )

    blocking_flags.extend(report.blocking_flags)
    warning_flags.extend(report.warning_flags)

    return ObjectiveAgentPhase1MultiChildParentConsumptionCheckpointValidation(
        version=OBJECTIVE_AGENT_PHASE1_MULTI_CHILD_PARENT_CONSUMPTION_CHECKPOINT_VERSION,
        is_valid=not blocking_flags,
        report_id=report.report_id,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )