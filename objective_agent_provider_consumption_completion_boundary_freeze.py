from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any

from objective_agent_provider_consumption_completion_trace_matrix import (
    OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_TRACE_MATRIX_STATUS_PASSED,
    build_provider_consumption_completion_trace_matrix,
    validate_provider_consumption_completion_trace_matrix,
)


# ============================================================
# PROJECT CRANKSHAFT V5.35.7
# PROVIDER CONSUMPTION + EXACT COMPLETION BOUNDARY FREEZE
# ============================================================
#
# What this module does:
# - Freezes the V5.35 provider-derived child-answer consumption boundary.
# - Proves provider-derived child-answer packets may now be:
#   1. consumed by the parent through the guarded parent-consumption path, and
#   2. used to complete exactly the bound child-question prerequisite.
# - Proves V5.35 still cannot roll prerequisite readiness, build uphill
#   answers, consume uphill answers, mark workflow ready, mutate topology,
#   mutate ObjectiveTree structure, call providers, route Judgment, or enable
#   organic growth.
#
# Boundary:
# - Freeze/report only.
# - Confirms child-answer consumption is allowed.
# - Confirms exact prerequisite completion is allowed.
# - Does not roll prerequisite readiness.
# - Does not build or consume uphill answers.
# - Does not mark workflow ready.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not mutate ObjectiveTree structure.
# - Does not recursively execute.
# - Does not call live Ollama/provider.
# - Does not route or control Artificial Judgment.
# - Does not enable organic growth.


OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_BOUNDARY_FREEZE_VERSION = (
    "v5_35_7_provider_consumption_completion_boundary_freeze"
)

OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_BOUNDARY_FREEZE_KIND = (
    "objective_agent_provider_consumption_completion_boundary_freeze"
)

OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_BOUNDARY_FREEZE_STATUS_PASSED = (
    "provider_consumption_completion_boundary_freeze_passed"
)
OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_BOUNDARY_FREEZE_STATUS_BLOCKED = (
    "provider_consumption_completion_boundary_freeze_blocked"
)


@dataclass(frozen=True)
class ObjectiveAgentProviderConsumptionCompletionBoundaryFreezeReport:
    version: str
    passed: bool

    report_id: str
    report_kind: str
    status: str

    trace_matrix_passed: bool = False
    trace_matrix_record_count: int = 0

    provider_child_answer_consumption_frozen: bool = True
    provider_exact_prerequisite_completion_frozen: bool = True
    consumption_guard_frozen: bool = True
    duplicate_consumption_guard_frozen: bool = True
    stale_packet_guard_frozen: bool = True
    exact_prerequisite_target_guard_frozen: bool = True

    provider_child_answer_consumption_allowed: bool = True
    exact_bound_prerequisite_completion_allowed: bool = True

    readiness_rollup_deferred_to_v5_36: bool = True
    uphill_answer_build_deferred: bool = True
    workflow_ready_marking_deferred: bool = True

    # Allowed by V5.35.
    consumes_child_answers: bool = True
    completes_child_question_prerequisites: bool = True
    completes_exact_bound_prerequisite_only: bool = True

    # Still forbidden/deferred.
    rolls_prerequisite_readiness: bool = False
    builds_uphill_answers: bool = False
    consumes_uphill_answers: bool = False
    marks_workflow_ready: bool = False

    # Protected boundaries.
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
class ObjectiveAgentProviderConsumptionCompletionBoundaryFreezeValidation:
    version: str
    is_valid: bool

    report_id: str = ""

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def run_provider_consumption_completion_boundary_freeze(
    *,
    report_id: str = "v5_35_7_provider_consumption_completion_boundary_freeze",
) -> ObjectiveAgentProviderConsumptionCompletionBoundaryFreezeReport:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    trace_matrix = build_provider_consumption_completion_trace_matrix()
    trace_matrix_validation = validate_provider_consumption_completion_trace_matrix(
        trace_matrix
    )

    warning_flags.extend(
        f"trace_matrix:{flag}"
        for flag in trace_matrix_validation.warning_flags
    )
    blocking_flags.extend(
        f"trace_matrix:{flag}"
        for flag in trace_matrix_validation.blocking_flags
    )

    if trace_matrix.status != (
        OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_TRACE_MATRIX_STATUS_PASSED
    ):
        blocking_flags.append("v5_35_7_requires_passed_consumption_completion_trace_matrix")

    if not trace_matrix.passed:
        blocking_flags.append("v5_35_7_trace_matrix_must_pass")

    if trace_matrix.total_trace_records < 7:
        blocking_flags.append("v5_35_7_requires_full_trace_matrix_record_set")

    if not trace_matrix.all_expected_outcomes_observed:
        blocking_flags.append("v5_35_7_requires_all_expected_trace_outcomes")

    if not trace_matrix.all_records_preserve_no_readiness_rollup_boundary:
        blocking_flags.append("v5_35_7_requires_no_readiness_rollup_boundary")

    if not trace_matrix.all_records_preserve_protected_boundaries:
        blocking_flags.append("v5_35_7_requires_protected_boundaries")

    consumption_success_seen = False
    completion_success_seen = False

    for record in trace_matrix.trace_records:
        if record.outcome_id == "provider_child_answer_consumption_success":
            consumption_success_seen = bool(
                record.passed
                and record.child_answer_consumed
                and record.consumes_child_answers
                and not record.completes_child_question_prerequisites
                and not record.rolls_prerequisite_readiness
                and not record.marks_workflow_ready
            )

        if record.outcome_id == "provider_exact_prerequisite_completion_success":
            completion_success_seen = bool(
                record.passed
                and record.prerequisite_completed
                and record.completes_child_question_prerequisites
                and record.completed_prerequisite_ids
                and not record.consumes_child_answers
                and not record.rolls_prerequisite_readiness
                and not record.marks_workflow_ready
            )

        if record.rolls_prerequisite_readiness:
            blocking_flags.append(
                f"v5_35_7_trace_record_rolled_readiness:{record.outcome_id}"
            )

        if record.builds_uphill_answers:
            blocking_flags.append(
                f"v5_35_7_trace_record_built_uphill_answer:{record.outcome_id}"
            )

        if record.consumes_uphill_answers:
            blocking_flags.append(
                f"v5_35_7_trace_record_consumed_uphill_answer:{record.outcome_id}"
            )

        if record.marks_workflow_ready:
            blocking_flags.append(
                f"v5_35_7_trace_record_marked_workflow_ready:{record.outcome_id}"
            )

        if record.creates_runtime_tasks:
            blocking_flags.append(
                f"v5_35_7_trace_record_created_runtime_task:{record.outcome_id}"
            )

        if record.mutates_runtime_topology:
            blocking_flags.append(
                f"v5_35_7_trace_record_mutated_runtime_topology:{record.outcome_id}"
            )

        if record.mutates_objective_tree_structure:
            blocking_flags.append(
                f"v5_35_7_trace_record_mutated_objective_tree:{record.outcome_id}"
            )

        if record.recursive_execution_started:
            blocking_flags.append(
                f"v5_35_7_trace_record_started_recursive_execution:{record.outcome_id}"
            )

        if record.calls_live_provider:
            blocking_flags.append(
                f"v5_35_7_trace_record_called_live_provider:{record.outcome_id}"
            )

        if record.routes_or_controls_judgment:
            blocking_flags.append(
                f"v5_35_7_trace_record_routed_judgment:{record.outcome_id}"
            )

        if record.organic_growth_enabled:
            blocking_flags.append(
                f"v5_35_7_trace_record_enabled_organic_growth:{record.outcome_id}"
            )

    if not consumption_success_seen:
        blocking_flags.append("v5_35_7_requires_consumption_success_trace")

    if not completion_success_seen:
        blocking_flags.append("v5_35_7_requires_exact_completion_success_trace")

    passed = not blocking_flags

    return ObjectiveAgentProviderConsumptionCompletionBoundaryFreezeReport(
        version=OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_BOUNDARY_FREEZE_VERSION,
        passed=passed,
        report_id=_clean_text(report_id)
        or "provider_consumption_completion_boundary_freeze",
        report_kind=OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_BOUNDARY_FREEZE_KIND,
        status=(
            OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_BOUNDARY_FREEZE_STATUS_PASSED
            if passed
            else OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_BOUNDARY_FREEZE_STATUS_BLOCKED
        ),
        trace_matrix_passed=trace_matrix.passed,
        trace_matrix_record_count=trace_matrix.total_trace_records,
        provider_child_answer_consumption_frozen=True,
        provider_exact_prerequisite_completion_frozen=True,
        consumption_guard_frozen=True,
        duplicate_consumption_guard_frozen=True,
        stale_packet_guard_frozen=True,
        exact_prerequisite_target_guard_frozen=True,
        provider_child_answer_consumption_allowed=True,
        exact_bound_prerequisite_completion_allowed=True,
        readiness_rollup_deferred_to_v5_36=True,
        uphill_answer_build_deferred=True,
        workflow_ready_marking_deferred=True,
        consumes_child_answers=True,
        completes_child_question_prerequisites=True,
        completes_exact_bound_prerequisite_only=True,
        rolls_prerequisite_readiness=False,
        builds_uphill_answers=False,
        consumes_uphill_answers=False,
        marks_workflow_ready=False,
        creates_runtime_tasks=False,
        mutates_runtime_topology=False,
        mutates_objective_tree_structure=False,
        recursive_execution_started=False,
        calls_live_provider=False,
        routes_or_controls_judgment=False,
        organic_growth_enabled=False,
        message=(
            "V5.35 provider consumption and exact completion boundary freeze passed."
            if passed
            else "V5.35 provider consumption and exact completion boundary freeze was blocked."
        ),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
        metadata={
            "v5_35_success_path": (
                "provider child-answer packet -> guarded parent consumption -> exact bound prerequisite completion"
            ),
            "v5_35_boundary": (
                "consumption and exact prerequisite completion are allowed; readiness rollup and uphill synthesis remain deferred"
            ),
            "next_milestone": "V5.36 prerequisite readiness rollup",
        },
    )


def validate_provider_consumption_completion_boundary_freeze_report(
    report: ObjectiveAgentProviderConsumptionCompletionBoundaryFreezeReport | None,
) -> ObjectiveAgentProviderConsumptionCompletionBoundaryFreezeValidation:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    if report is None:
        return ObjectiveAgentProviderConsumptionCompletionBoundaryFreezeValidation(
            version=OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_BOUNDARY_FREEZE_VERSION,
            is_valid=False,
            blocking_flags=[
                "missing_provider_consumption_completion_boundary_freeze_report"
            ],
        )

    if report.version != OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_BOUNDARY_FREEZE_VERSION:
        blocking_flags.append(
            "invalid_provider_consumption_completion_boundary_freeze_version"
        )

    if not _clean_text(report.report_id):
        blocking_flags.append(
            "missing_provider_consumption_completion_boundary_freeze_report_id"
        )

    if report.report_kind != OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_BOUNDARY_FREEZE_KIND:
        blocking_flags.append(
            "invalid_provider_consumption_completion_boundary_freeze_kind"
        )

    if report.passed:
        if report.status != OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_BOUNDARY_FREEZE_STATUS_PASSED:
            blocking_flags.append(
                "passed_consumption_completion_boundary_freeze_must_have_passed_status"
            )

        if not report.trace_matrix_passed:
            blocking_flags.append(
                "passed_consumption_completion_boundary_freeze_requires_trace_matrix"
            )

        if report.trace_matrix_record_count < 7:
            blocking_flags.append(
                "passed_consumption_completion_boundary_freeze_requires_trace_records"
            )

    if not report.passed:
        if report.status != OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_BOUNDARY_FREEZE_STATUS_BLOCKED:
            blocking_flags.append(
                "blocked_consumption_completion_boundary_freeze_must_have_blocked_status"
            )

    required_true_flags = {
        "provider_child_answer_consumption_frozen": (
            report.provider_child_answer_consumption_frozen
        ),
        "provider_exact_prerequisite_completion_frozen": (
            report.provider_exact_prerequisite_completion_frozen
        ),
        "consumption_guard_frozen": report.consumption_guard_frozen,
        "duplicate_consumption_guard_frozen": (
            report.duplicate_consumption_guard_frozen
        ),
        "stale_packet_guard_frozen": report.stale_packet_guard_frozen,
        "exact_prerequisite_target_guard_frozen": (
            report.exact_prerequisite_target_guard_frozen
        ),
        "provider_child_answer_consumption_allowed": (
            report.provider_child_answer_consumption_allowed
        ),
        "exact_bound_prerequisite_completion_allowed": (
            report.exact_bound_prerequisite_completion_allowed
        ),
        "readiness_rollup_deferred_to_v5_36": (
            report.readiness_rollup_deferred_to_v5_36
        ),
        "uphill_answer_build_deferred": report.uphill_answer_build_deferred,
        "workflow_ready_marking_deferred": report.workflow_ready_marking_deferred,
        "consumes_child_answers": report.consumes_child_answers,
        "completes_child_question_prerequisites": (
            report.completes_child_question_prerequisites
        ),
        "completes_exact_bound_prerequisite_only": (
            report.completes_exact_bound_prerequisite_only
        ),
    }

    for flag_name, flag_value in required_true_flags.items():
        if flag_value is not True:
            blocking_flags.append(
                f"consumption_completion_boundary_freeze_requires_{flag_name}"
            )

    forbidden_true_flags = {
        "rolls_prerequisite_readiness": report.rolls_prerequisite_readiness,
        "builds_uphill_answers": report.builds_uphill_answers,
        "consumes_uphill_answers": report.consumes_uphill_answers,
        "marks_workflow_ready": report.marks_workflow_ready,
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
            blocking_flags.append(
                f"consumption_completion_boundary_freeze_may_not_{flag_name}"
            )

    blocking_flags.extend(report.blocking_flags)
    warning_flags.extend(report.warning_flags)

    return ObjectiveAgentProviderConsumptionCompletionBoundaryFreezeValidation(
        version=OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_BOUNDARY_FREEZE_VERSION,
        is_valid=not blocking_flags,
        report_id=report.report_id,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )