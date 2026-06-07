from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any

from objective_agent_provider_prerequisite_readiness_trace_matrix import (
    OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_TRACE_MATRIX_STATUS_PASSED,
    build_provider_prerequisite_readiness_trace_matrix,
    validate_provider_prerequisite_readiness_trace_matrix,
)


# ============================================================
# PROJECT CRANKSHAFT V5.36.7
# PROVIDER PREREQUISITE READINESS ROLLUP BOUNDARY FREEZE
# ============================================================
#
# What this module does:
# - Freezes the V5.36 provider prerequisite readiness rollup boundary.
# - Proves provider-completed prerequisites may be rolled into workflow
#   readiness state.
# - Proves V5.36 still does not build/consume uphill answers, mark workflow
#   ready by shortcut, create runtime tasks, mutate topology, mutate
#   ObjectiveTree structure, route Judgment, call providers, or enable
#   organic growth.
#
# Boundary:
# - Freeze/report only.
# - Confirms prerequisite readiness rollup is allowed.
# - Confirms workflow mutation for readiness state is allowed.
# - Does not consume child answers.
# - Does not complete child-question prerequisites.
# - Does not build uphill answers.
# - Does not consume uphill answers.
# - Does not mark workflow ready by shortcut.
# - Does not scan runtime state.
# - Does not choose next step.
# - Does not run a runtime loop.
# - Does not mutate ObjectiveAgent registry/state.
# - Does not mutate node metadata.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not mutate ObjectiveTree structure.
# - Does not recursively execute.
# - Does not call live Ollama/provider.
# - Does not route or control Artificial Judgment.
# - Does not enable organic growth.


OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_BOUNDARY_FREEZE_VERSION = (
    "v5_36_7_provider_prerequisite_readiness_boundary_freeze"
)

OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_BOUNDARY_FREEZE_KIND = (
    "objective_agent_provider_prerequisite_readiness_boundary_freeze"
)

OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_BOUNDARY_FREEZE_STATUS_PASSED = (
    "provider_prerequisite_readiness_boundary_freeze_passed"
)
OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_BOUNDARY_FREEZE_STATUS_BLOCKED = (
    "provider_prerequisite_readiness_boundary_freeze_blocked"
)


@dataclass(frozen=True)
class ObjectiveAgentProviderPrerequisiteReadinessBoundaryFreezeReport:
    version: str
    passed: bool

    report_id: str
    report_kind: str
    status: str

    trace_matrix_passed: bool = False
    trace_matrix_record_count: int = 0

    provider_readiness_rollup_contract_frozen: bool = True
    provider_readiness_rollup_handler_frozen: bool = True
    provider_readiness_rollup_registry_adapter_frozen: bool = True
    provider_readiness_rollup_executor_proof_frozen: bool = True
    provider_readiness_rollup_non_uphill_proof_frozen: bool = True
    provider_readiness_rollup_trace_matrix_frozen: bool = True

    readiness_rollup_allowed: bool = True
    workflow_readiness_state_mutation_allowed: bool = True

    child_answer_consumption_deferred_to_prior_v5_35_boundary: bool = True
    prerequisite_completion_deferred_to_prior_v5_35_boundary: bool = True
    uphill_answer_build_deferred_to_later_boundary: bool = True
    workflow_ready_shortcut_deferred_to_later_boundary: bool = True

    # Allowed by V5.36.
    rolls_prerequisite_readiness: bool = True
    mutates_workflow: bool = True

    # Explicit non-actions.
    consumes_child_answers: bool = False
    completes_child_question_prerequisites: bool = False
    builds_uphill_answers: bool = False
    consumes_uphill_answers: bool = False
    marks_workflow_ready: bool = False

    # Runtime/protected boundaries.
    scans_runtime_state: bool = False
    chooses_next_step: bool = False
    runs_loop: bool = False
    mutates_agent_registry: bool = False
    mutates_leaf_registry: bool = False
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
class ObjectiveAgentProviderPrerequisiteReadinessBoundaryFreezeValidation:
    version: str
    is_valid: bool

    report_id: str = ""

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def run_provider_prerequisite_readiness_boundary_freeze(
    *,
    report_id: str = "v5_36_7_provider_prerequisite_readiness_boundary_freeze",
) -> ObjectiveAgentProviderPrerequisiteReadinessBoundaryFreezeReport:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    trace_matrix = build_provider_prerequisite_readiness_trace_matrix()
    trace_matrix_validation = validate_provider_prerequisite_readiness_trace_matrix(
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
        OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_TRACE_MATRIX_STATUS_PASSED
    ):
        blocking_flags.append("v5_36_7_requires_passed_readiness_trace_matrix")

    if not trace_matrix.passed:
        blocking_flags.append("v5_36_7_trace_matrix_must_pass")

    if trace_matrix.total_trace_records < 5:
        blocking_flags.append("v5_36_7_requires_full_trace_matrix_record_set")

    if not trace_matrix.all_expected_outcomes_observed:
        blocking_flags.append("v5_36_7_requires_all_expected_trace_outcomes")

    if not trace_matrix.all_records_preserve_no_uphill_boundary:
        blocking_flags.append("v5_36_7_requires_no_uphill_boundary")

    if not trace_matrix.all_records_preserve_runtime_boundaries:
        blocking_flags.append("v5_36_7_requires_runtime_boundaries")

    registry_adapter_seen = False
    executor_success_seen = False
    non_uphill_success_seen = False

    for record in trace_matrix.trace_records:
        if record.outcome_id == "provider_readiness_rollup_registry_adapter_success":
            registry_adapter_seen = bool(
                record.passed
                and record.registry_adapter_ready
                and not record.rolls_prerequisite_readiness
                and not record.mutates_workflow
            )

        if record.outcome_id == "provider_readiness_rollup_executor_success":
            executor_success_seen = bool(
                record.passed
                and record.executor_proof_passed
                and record.rolls_prerequisite_readiness
                and record.mutates_workflow
                and not record.builds_uphill_answers
                and not record.marks_workflow_ready
            )

        if record.outcome_id == "provider_readiness_rollup_non_uphill_success":
            non_uphill_success_seen = bool(
                record.passed
                and record.non_uphill_proof_passed
                and record.rolls_prerequisite_readiness
                and record.mutates_workflow
                and not record.builds_uphill_answers
                and not record.consumes_uphill_answers
                and not record.marks_workflow_ready
            )

        if record.consumes_child_answers:
            blocking_flags.append(
                f"v5_36_7_trace_record_consumed_child_answer:{record.outcome_id}"
            )

        if record.completes_child_question_prerequisites:
            blocking_flags.append(
                f"v5_36_7_trace_record_completed_prerequisite:{record.outcome_id}"
            )

        if record.builds_uphill_answers:
            blocking_flags.append(
                f"v5_36_7_trace_record_built_uphill_answer:{record.outcome_id}"
            )

        if record.consumes_uphill_answers:
            blocking_flags.append(
                f"v5_36_7_trace_record_consumed_uphill_answer:{record.outcome_id}"
            )

        if record.marks_workflow_ready:
            blocking_flags.append(
                f"v5_36_7_trace_record_marked_workflow_ready:{record.outcome_id}"
            )

        if record.scans_runtime_state:
            blocking_flags.append(
                f"v5_36_7_trace_record_scanned_runtime_state:{record.outcome_id}"
            )

        if record.chooses_next_step:
            blocking_flags.append(
                f"v5_36_7_trace_record_chose_next_step:{record.outcome_id}"
            )

        if record.runs_loop:
            blocking_flags.append(
                f"v5_36_7_trace_record_ran_loop:{record.outcome_id}"
            )

        if record.mutates_agent_registry:
            blocking_flags.append(
                f"v5_36_7_trace_record_mutated_agent_registry:{record.outcome_id}"
            )

        if record.mutates_leaf_registry:
            blocking_flags.append(
                f"v5_36_7_trace_record_mutated_leaf_registry:{record.outcome_id}"
            )

        if record.mutates_node_metadata:
            blocking_flags.append(
                f"v5_36_7_trace_record_mutated_node_metadata:{record.outcome_id}"
            )

        if record.creates_runtime_tasks:
            blocking_flags.append(
                f"v5_36_7_trace_record_created_runtime_task:{record.outcome_id}"
            )

        if record.mutates_runtime_topology:
            blocking_flags.append(
                f"v5_36_7_trace_record_mutated_runtime_topology:{record.outcome_id}"
            )

        if record.mutates_objective_tree_structure:
            blocking_flags.append(
                f"v5_36_7_trace_record_mutated_objective_tree:{record.outcome_id}"
            )

        if record.recursive_execution_started:
            blocking_flags.append(
                f"v5_36_7_trace_record_started_recursive_execution:{record.outcome_id}"
            )

        if record.calls_live_provider:
            blocking_flags.append(
                f"v5_36_7_trace_record_called_live_provider:{record.outcome_id}"
            )

        if record.routes_or_controls_judgment:
            blocking_flags.append(
                f"v5_36_7_trace_record_routed_judgment:{record.outcome_id}"
            )

        if record.organic_growth_enabled:
            blocking_flags.append(
                f"v5_36_7_trace_record_enabled_organic_growth:{record.outcome_id}"
            )

    if not registry_adapter_seen:
        blocking_flags.append("v5_36_7_requires_registry_adapter_success_trace")

    if not executor_success_seen:
        blocking_flags.append("v5_36_7_requires_executor_success_trace")

    if not non_uphill_success_seen:
        blocking_flags.append("v5_36_7_requires_non_uphill_success_trace")

    passed = not blocking_flags

    return ObjectiveAgentProviderPrerequisiteReadinessBoundaryFreezeReport(
        version=OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_BOUNDARY_FREEZE_VERSION,
        passed=passed,
        report_id=_clean_text(report_id)
        or "provider_prerequisite_readiness_boundary_freeze",
        report_kind=OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_BOUNDARY_FREEZE_KIND,
        status=(
            OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_BOUNDARY_FREEZE_STATUS_PASSED
            if passed
            else OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_BOUNDARY_FREEZE_STATUS_BLOCKED
        ),
        trace_matrix_passed=trace_matrix.passed,
        trace_matrix_record_count=trace_matrix.total_trace_records,
        provider_readiness_rollup_contract_frozen=True,
        provider_readiness_rollup_handler_frozen=True,
        provider_readiness_rollup_registry_adapter_frozen=True,
        provider_readiness_rollup_executor_proof_frozen=True,
        provider_readiness_rollup_non_uphill_proof_frozen=True,
        provider_readiness_rollup_trace_matrix_frozen=True,
        readiness_rollup_allowed=True,
        workflow_readiness_state_mutation_allowed=True,
        child_answer_consumption_deferred_to_prior_v5_35_boundary=True,
        prerequisite_completion_deferred_to_prior_v5_35_boundary=True,
        uphill_answer_build_deferred_to_later_boundary=True,
        workflow_ready_shortcut_deferred_to_later_boundary=True,
        rolls_prerequisite_readiness=True,
        mutates_workflow=True,
        consumes_child_answers=False,
        completes_child_question_prerequisites=False,
        builds_uphill_answers=False,
        consumes_uphill_answers=False,
        marks_workflow_ready=False,
        scans_runtime_state=False,
        chooses_next_step=False,
        runs_loop=False,
        mutates_agent_registry=False,
        mutates_leaf_registry=False,
        mutates_node_metadata=False,
        creates_runtime_tasks=False,
        mutates_runtime_topology=False,
        mutates_objective_tree_structure=False,
        recursive_execution_started=False,
        calls_live_provider=False,
        routes_or_controls_judgment=False,
        organic_growth_enabled=False,
        message=(
            "V5.36 provider prerequisite readiness rollup boundary freeze passed."
            if passed
            else "V5.36 provider prerequisite readiness rollup boundary freeze was blocked."
        ),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
        metadata={
            "v5_36_success_path": (
                "provider exact prerequisite completion -> readiness rollup contract -> "
                "handler -> registry adapter -> executor proof -> non-uphill proof"
            ),
            "v5_36_boundary": (
                "readiness rollup and workflow readiness mutation are allowed; "
                "uphill synthesis and workflow-ready shortcut remain deferred"
            ),
            "next_milestone": "V5.37 uphill answer readiness boundary",
        },
    )


def validate_provider_prerequisite_readiness_boundary_freeze_report(
    report: ObjectiveAgentProviderPrerequisiteReadinessBoundaryFreezeReport | None,
) -> ObjectiveAgentProviderPrerequisiteReadinessBoundaryFreezeValidation:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    if report is None:
        return ObjectiveAgentProviderPrerequisiteReadinessBoundaryFreezeValidation(
            version=OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_BOUNDARY_FREEZE_VERSION,
            is_valid=False,
            blocking_flags=[
                "missing_provider_prerequisite_readiness_boundary_freeze_report"
            ],
        )

    if report.version != OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_BOUNDARY_FREEZE_VERSION:
        blocking_flags.append(
            "invalid_provider_prerequisite_readiness_boundary_freeze_version"
        )

    if not _clean_text(report.report_id):
        blocking_flags.append(
            "missing_provider_prerequisite_readiness_boundary_freeze_report_id"
        )

    if report.report_kind != OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_BOUNDARY_FREEZE_KIND:
        blocking_flags.append(
            "invalid_provider_prerequisite_readiness_boundary_freeze_kind"
        )

    if report.passed:
        if report.status != OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_BOUNDARY_FREEZE_STATUS_PASSED:
            blocking_flags.append(
                "passed_provider_readiness_boundary_freeze_must_have_passed_status"
            )

        if not report.trace_matrix_passed:
            blocking_flags.append(
                "passed_provider_readiness_boundary_freeze_requires_trace_matrix"
            )

        if report.trace_matrix_record_count < 5:
            blocking_flags.append(
                "passed_provider_readiness_boundary_freeze_requires_trace_records"
            )

    if not report.passed:
        if report.status != OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_BOUNDARY_FREEZE_STATUS_BLOCKED:
            blocking_flags.append(
                "blocked_provider_readiness_boundary_freeze_must_have_blocked_status"
            )

    required_true_flags = {
        "provider_readiness_rollup_contract_frozen": (
            report.provider_readiness_rollup_contract_frozen
        ),
        "provider_readiness_rollup_handler_frozen": (
            report.provider_readiness_rollup_handler_frozen
        ),
        "provider_readiness_rollup_registry_adapter_frozen": (
            report.provider_readiness_rollup_registry_adapter_frozen
        ),
        "provider_readiness_rollup_executor_proof_frozen": (
            report.provider_readiness_rollup_executor_proof_frozen
        ),
        "provider_readiness_rollup_non_uphill_proof_frozen": (
            report.provider_readiness_rollup_non_uphill_proof_frozen
        ),
        "provider_readiness_rollup_trace_matrix_frozen": (
            report.provider_readiness_rollup_trace_matrix_frozen
        ),
        "readiness_rollup_allowed": report.readiness_rollup_allowed,
        "workflow_readiness_state_mutation_allowed": (
            report.workflow_readiness_state_mutation_allowed
        ),
        "child_answer_consumption_deferred_to_prior_v5_35_boundary": (
            report.child_answer_consumption_deferred_to_prior_v5_35_boundary
        ),
        "prerequisite_completion_deferred_to_prior_v5_35_boundary": (
            report.prerequisite_completion_deferred_to_prior_v5_35_boundary
        ),
        "uphill_answer_build_deferred_to_later_boundary": (
            report.uphill_answer_build_deferred_to_later_boundary
        ),
        "workflow_ready_shortcut_deferred_to_later_boundary": (
            report.workflow_ready_shortcut_deferred_to_later_boundary
        ),
        "rolls_prerequisite_readiness": report.rolls_prerequisite_readiness,
        "mutates_workflow": report.mutates_workflow,
    }

    for flag_name, flag_value in required_true_flags.items():
        if flag_value is not True:
            blocking_flags.append(
                f"provider_readiness_boundary_freeze_requires_{flag_name}"
            )

    forbidden_true_flags = {
        "consumes_child_answers": report.consumes_child_answers,
        "completes_child_question_prerequisites": (
            report.completes_child_question_prerequisites
        ),
        "builds_uphill_answers": report.builds_uphill_answers,
        "consumes_uphill_answers": report.consumes_uphill_answers,
        "marks_workflow_ready": report.marks_workflow_ready,
        "scans_runtime_state": report.scans_runtime_state,
        "chooses_next_step": report.chooses_next_step,
        "runs_loop": report.runs_loop,
        "mutates_agent_registry": report.mutates_agent_registry,
        "mutates_leaf_registry": report.mutates_leaf_registry,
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
            blocking_flags.append(
                f"provider_readiness_boundary_freeze_may_not_{flag_name}"
            )

    blocking_flags.extend(report.blocking_flags)
    warning_flags.extend(report.warning_flags)

    return ObjectiveAgentProviderPrerequisiteReadinessBoundaryFreezeValidation(
        version=OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_BOUNDARY_FREEZE_VERSION,
        is_valid=not blocking_flags,
        report_id=report.report_id,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )