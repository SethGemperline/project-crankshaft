from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any

from objective_agent_provider_prerequisite_readiness_non_uphill_proof import (
    OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_NON_UPHILL_PROOF_STATUS_PASSED,
    run_provider_prerequisite_readiness_non_uphill_proof,
    validate_provider_prerequisite_readiness_non_uphill_proof_report,
)
from objective_agent_provider_prerequisite_readiness_rollup_contract import (
    build_provider_prerequisite_readiness_rollup_contract,
    validate_provider_prerequisite_readiness_rollup_contract,
)
from objective_agent_provider_prerequisite_readiness_rollup_executor_proof import (
    OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_EXECUTOR_PROOF_STATUS_PASSED,
    run_provider_prerequisite_readiness_rollup_executor_proof,
    validate_provider_prerequisite_readiness_rollup_executor_proof_report,
)
from objective_agent_provider_prerequisite_readiness_rollup_handler import (
    OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_STATUS_BLOCKED,
    roll_provider_prerequisite_readiness_from_contract,
    validate_provider_prerequisite_readiness_rollup_handler_result,
)
from objective_agent_provider_prerequisite_readiness_rollup_registry_adapter import (
    OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_REGISTRY_ADAPTER_STATUS_READY,
    build_provider_prerequisite_readiness_rollup_registry_adapter_report,
    validate_provider_prerequisite_readiness_rollup_registry_adapter_report,
)


# ============================================================
# PROJECT CRANKSHAFT V5.36.6
# PROVIDER READINESS ROLLUP TRACE MATRIX
# ============================================================
#
# What this module does:
# - Traces the V5.36 provider prerequisite readiness rollup path.
# - Confirms the registry adapter, executor proof, and non-uphill proof.
# - Confirms missing completion / missing contract blocked cases.
# - Confirms all traces preserve the no-uphill/no-topology boundary.
#
# Boundary:
# - Trace/proof report only.
# - May trace readiness rollup and workflow mutation.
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


OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_TRACE_MATRIX_VERSION = (
    "v5_36_6_provider_prerequisite_readiness_trace_matrix"
)

OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_TRACE_MATRIX_KIND = (
    "objective_agent_provider_prerequisite_readiness_trace_matrix"
)

OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_TRACE_MATRIX_STATUS_PASSED = (
    "provider_prerequisite_readiness_trace_matrix_passed"
)
OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_TRACE_MATRIX_STATUS_BLOCKED = (
    "provider_prerequisite_readiness_trace_matrix_blocked"
)


OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_TRACE_OUTCOME_REGISTRY_ADAPTER = (
    "provider_readiness_rollup_registry_adapter_success"
)
OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_TRACE_OUTCOME_EXECUTOR_PROOF = (
    "provider_readiness_rollup_executor_success"
)
OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_TRACE_OUTCOME_NON_UPHILL = (
    "provider_readiness_rollup_non_uphill_success"
)
OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_TRACE_OUTCOME_MISSING_COMPLETION = (
    "missing_completion_result_rollup_contract_blocked"
)
OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_TRACE_OUTCOME_MISSING_CONTRACT = (
    "missing_rollup_contract_handler_blocked"
)


@dataclass(frozen=True)
class ObjectiveAgentProviderPrerequisiteReadinessTraceRecord:
    outcome_id: str
    outcome_label: str

    passed: bool
    expected_pass: bool

    registry_adapter_ready: bool = False
    executor_proof_passed: bool = False
    non_uphill_proof_passed: bool = False

    contract_built: bool = False
    handler_rolled_up: bool = False

    execution_id: str = ""
    handler_id: str = ""
    result_ref: str = ""

    workflow_status_after_rollup: str = ""
    ready_to_answer_uphill_after_rollup: bool = False
    complete_prerequisite_count_after_rollup: int = 0
    pending_prerequisite_count_after_rollup: int = 0

    # Allowed in V5.36 success path.
    rolls_prerequisite_readiness: bool = False
    mutates_workflow: bool = False

    # Still forbidden/deferred.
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

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentProviderPrerequisiteReadinessTraceMatrixReport:
    version: str
    passed: bool

    report_id: str
    report_kind: str
    status: str

    total_trace_records: int = 0
    expected_pass_count: int = 0
    expected_blocked_count: int = 0
    observed_pass_count: int = 0
    observed_blocked_count: int = 0

    all_expected_outcomes_observed: bool = False
    all_records_preserve_no_uphill_boundary: bool = False
    all_records_preserve_runtime_boundaries: bool = False

    trace_records: list[ObjectiveAgentProviderPrerequisiteReadinessTraceRecord] = (
        field(default_factory=list)
    )

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentProviderPrerequisiteReadinessTraceMatrixValidation:
    version: str
    is_valid: bool

    report_id: str = ""

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _record_preserves_no_uphill_boundary(
    record: ObjectiveAgentProviderPrerequisiteReadinessTraceRecord,
) -> bool:
    return not any(
        [
            record.consumes_child_answers,
            record.completes_child_question_prerequisites,
            record.builds_uphill_answers,
            record.consumes_uphill_answers,
            record.marks_workflow_ready,
        ]
    )


def _record_preserves_runtime_boundaries(
    record: ObjectiveAgentProviderPrerequisiteReadinessTraceRecord,
) -> bool:
    return not any(
        [
            record.scans_runtime_state,
            record.chooses_next_step,
            record.runs_loop,
            record.mutates_agent_registry,
            record.mutates_leaf_registry,
            record.mutates_node_metadata,
            record.creates_runtime_tasks,
            record.mutates_runtime_topology,
            record.mutates_objective_tree_structure,
            record.recursive_execution_started,
            record.calls_live_provider,
            record.routes_or_controls_judgment,
            record.organic_growth_enabled,
        ]
    )


def _trace_registry_adapter_success() -> ObjectiveAgentProviderPrerequisiteReadinessTraceRecord:
    report = build_provider_prerequisite_readiness_rollup_registry_adapter_report()
    validation = validate_provider_prerequisite_readiness_rollup_registry_adapter_report(
        report
    )

    passed = bool(
        report.built
        and report.status
        == OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_REGISTRY_ADAPTER_STATUS_READY
        and validation.is_valid
        and report.handler_registered
        and report.exported_handler_callable
        and report.may_mutate_workflow
        and not report.executes_runtime_step
        and not report.rolls_prerequisite_readiness
    )

    return ObjectiveAgentProviderPrerequisiteReadinessTraceRecord(
        outcome_id=OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_TRACE_OUTCOME_REGISTRY_ADAPTER,
        outcome_label="Provider readiness rollup handler registry adapter is registered and exported.",
        passed=passed,
        expected_pass=True,
        registry_adapter_ready=report.built,
        rolls_prerequisite_readiness=False,
        mutates_workflow=False,
        consumes_child_answers=report.consumes_child_answers,
        completes_child_question_prerequisites=(
            report.completes_child_question_prerequisites
        ),
        builds_uphill_answers=report.builds_uphill_answers,
        consumes_uphill_answers=report.consumes_uphill_answers,
        marks_workflow_ready=report.marks_workflow_ready,
        scans_runtime_state=False,
        chooses_next_step=False,
        runs_loop=report.runs_runtime_loop,
        mutates_agent_registry=report.mutates_agent_registry,
        mutates_leaf_registry=False,
        mutates_node_metadata=report.mutates_node_metadata,
        creates_runtime_tasks=report.creates_runtime_tasks,
        mutates_runtime_topology=report.mutates_runtime_topology,
        mutates_objective_tree_structure=report.mutates_objective_tree_structure,
        recursive_execution_started=report.recursive_execution_started,
        calls_live_provider=report.calls_live_provider,
        routes_or_controls_judgment=report.routes_or_controls_judgment,
        organic_growth_enabled=report.organic_growth_enabled,
        warning_flags=list(report.warning_flags),
        blocking_flags=list(report.blocking_flags),
    )


def _trace_executor_proof_success() -> ObjectiveAgentProviderPrerequisiteReadinessTraceRecord:
    report = run_provider_prerequisite_readiness_rollup_executor_proof()
    validation = validate_provider_prerequisite_readiness_rollup_executor_proof_report(
        report
    )

    passed = bool(
        report.passed
        and report.status
        == OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_EXECUTOR_PROOF_STATUS_PASSED
        and validation.is_valid
        and report.executed_exactly_one_step
        and report.rolls_prerequisite_readiness
        and report.mutates_workflow
        and not report.builds_uphill_answers
        and not report.marks_workflow_ready
    )

    return ObjectiveAgentProviderPrerequisiteReadinessTraceRecord(
        outcome_id=OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_TRACE_OUTCOME_EXECUTOR_PROOF,
        outcome_label="Provider readiness rollup executes one runtime step.",
        passed=passed,
        expected_pass=True,
        executor_proof_passed=report.passed,
        execution_id=report.execution_id,
        handler_id=report.handler_id,
        result_ref=report.result_ref,
        workflow_status_after_rollup=report.workflow_status_after_rollup,
        ready_to_answer_uphill_after_rollup=(
            report.ready_to_answer_uphill_after_rollup
        ),
        complete_prerequisite_count_after_rollup=(
            report.complete_prerequisite_count_after_rollup
        ),
        pending_prerequisite_count_after_rollup=(
            report.pending_prerequisite_count_after_rollup
        ),
        rolls_prerequisite_readiness=report.rolls_prerequisite_readiness,
        mutates_workflow=report.mutates_workflow,
        consumes_child_answers=report.consumes_child_answers,
        completes_child_question_prerequisites=(
            report.completes_child_question_prerequisites
        ),
        builds_uphill_answers=report.builds_uphill_answers,
        consumes_uphill_answers=report.consumes_uphill_answers,
        marks_workflow_ready=report.marks_workflow_ready,
        scans_runtime_state=report.scans_runtime_state,
        chooses_next_step=report.chooses_next_step,
        runs_loop=report.runs_loop,
        mutates_agent_registry=report.mutates_agent_registry,
        mutates_leaf_registry=report.mutates_leaf_registry,
        mutates_node_metadata=report.mutates_node_metadata,
        creates_runtime_tasks=report.creates_runtime_tasks,
        mutates_runtime_topology=report.mutates_runtime_topology,
        mutates_objective_tree_structure=report.mutates_objective_tree_structure,
        recursive_execution_started=report.recursive_execution_started,
        calls_live_provider=report.calls_live_provider,
        routes_or_controls_judgment=report.routes_or_controls_judgment,
        organic_growth_enabled=report.organic_growth_enabled,
        warning_flags=list(report.warning_flags),
        blocking_flags=list(report.blocking_flags),
    )


def _trace_non_uphill_success() -> ObjectiveAgentProviderPrerequisiteReadinessTraceRecord:
    report = run_provider_prerequisite_readiness_non_uphill_proof()
    validation = validate_provider_prerequisite_readiness_non_uphill_proof_report(
        report
    )

    passed = bool(
        report.passed
        and report.status
        == OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_NON_UPHILL_PROOF_STATUS_PASSED
        and validation.is_valid
        and report.rolls_prerequisite_readiness
        and report.mutates_workflow
        and not report.builds_uphill_answers
        and not report.consumes_uphill_answers
        and not report.marks_workflow_ready
    )

    return ObjectiveAgentProviderPrerequisiteReadinessTraceRecord(
        outcome_id=OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_TRACE_OUTCOME_NON_UPHILL,
        outcome_label="Provider readiness rollup proves no uphill answer work.",
        passed=passed,
        expected_pass=True,
        non_uphill_proof_passed=report.passed,
        execution_id=report.execution_id,
        handler_id=report.handler_id,
        result_ref=report.result_ref,
        workflow_status_after_rollup=report.workflow_status_after_rollup,
        ready_to_answer_uphill_after_rollup=(
            report.ready_to_answer_uphill_after_rollup
        ),
        complete_prerequisite_count_after_rollup=(
            report.complete_prerequisite_count_after_rollup
        ),
        pending_prerequisite_count_after_rollup=(
            report.pending_prerequisite_count_after_rollup
        ),
        rolls_prerequisite_readiness=report.rolls_prerequisite_readiness,
        mutates_workflow=report.mutates_workflow,
        consumes_child_answers=report.consumes_child_answers,
        completes_child_question_prerequisites=(
            report.completes_child_question_prerequisites
        ),
        builds_uphill_answers=report.builds_uphill_answers,
        consumes_uphill_answers=report.consumes_uphill_answers,
        marks_workflow_ready=report.marks_workflow_ready,
        scans_runtime_state=report.scans_runtime_state,
        chooses_next_step=report.chooses_next_step,
        runs_loop=report.runs_loop,
        mutates_agent_registry=report.mutates_agent_registry,
        mutates_leaf_registry=report.mutates_leaf_registry,
        mutates_node_metadata=report.mutates_node_metadata,
        creates_runtime_tasks=report.creates_runtime_tasks,
        mutates_runtime_topology=report.mutates_runtime_topology,
        mutates_objective_tree_structure=report.mutates_objective_tree_structure,
        recursive_execution_started=report.recursive_execution_started,
        calls_live_provider=report.calls_live_provider,
        routes_or_controls_judgment=report.routes_or_controls_judgment,
        organic_growth_enabled=report.organic_growth_enabled,
        warning_flags=list(report.warning_flags),
        blocking_flags=list(report.blocking_flags),
    )


def _trace_missing_completion_contract_blocked() -> ObjectiveAgentProviderPrerequisiteReadinessTraceRecord:
    contract = build_provider_prerequisite_readiness_rollup_contract(
        contract_id="v5_36_6_missing_completion_rollup_contract",
        completion_result=None,
    )
    validation = validate_provider_prerequisite_readiness_rollup_contract(contract)

    passed = bool(
        not contract.built
        and not validation.is_valid
        and "missing_provider_prerequisite_completion_result"
        in contract.blocking_flags
        and not contract.builds_uphill_answers
        and not contract.marks_workflow_ready
    )

    return ObjectiveAgentProviderPrerequisiteReadinessTraceRecord(
        outcome_id=OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_TRACE_OUTCOME_MISSING_COMPLETION,
        outcome_label="Missing provider completion result blocks readiness rollup contract.",
        passed=passed,
        expected_pass=False,
        contract_built=contract.built,
        rolls_prerequisite_readiness=contract.rolls_prerequisite_readiness,
        mutates_workflow=False,
        consumes_child_answers=contract.consumes_child_answers,
        completes_child_question_prerequisites=(
            contract.completes_child_question_prerequisites
        ),
        builds_uphill_answers=contract.builds_uphill_answers,
        consumes_uphill_answers=contract.consumes_uphill_answers,
        marks_workflow_ready=contract.marks_workflow_ready,
        creates_runtime_tasks=contract.creates_runtime_tasks,
        mutates_runtime_topology=contract.mutates_runtime_topology,
        mutates_objective_tree_structure=contract.mutates_objective_tree_structure,
        recursive_execution_started=contract.recursive_execution_started,
        calls_live_provider=contract.calls_live_provider,
        routes_or_controls_judgment=contract.routes_or_controls_judgment,
        organic_growth_enabled=contract.organic_growth_enabled,
        warning_flags=list(contract.warning_flags),
        blocking_flags=list(contract.blocking_flags),
    )


def _trace_missing_contract_handler_blocked() -> ObjectiveAgentProviderPrerequisiteReadinessTraceRecord:
    result = roll_provider_prerequisite_readiness_from_contract(
        contract=None,
        result_id="v5_36_6_missing_contract_rollup_handler",
    )
    validation = validate_provider_prerequisite_readiness_rollup_handler_result(
        result
    )

    passed = bool(
        not result.rolled_up
        and not validation.is_valid
        and result.status
        == OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_STATUS_BLOCKED
        and "missing_provider_prerequisite_readiness_rollup_contract"
        in result.blocking_flags
        and not result.builds_uphill_answers
        and not result.marks_workflow_ready
    )

    return ObjectiveAgentProviderPrerequisiteReadinessTraceRecord(
        outcome_id=OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_TRACE_OUTCOME_MISSING_CONTRACT,
        outcome_label="Missing readiness rollup contract blocks handler rollup.",
        passed=passed,
        expected_pass=False,
        handler_rolled_up=result.rolled_up,
        rolls_prerequisite_readiness=result.rolls_prerequisite_readiness,
        mutates_workflow=False,
        consumes_child_answers=result.consumes_child_answers,
        completes_child_question_prerequisites=(
            result.completes_child_question_prerequisites
        ),
        builds_uphill_answers=result.builds_uphill_answers,
        consumes_uphill_answers=result.consumes_uphill_answers,
        marks_workflow_ready=result.marks_workflow_ready,
        creates_runtime_tasks=result.creates_runtime_tasks,
        mutates_runtime_topology=result.mutates_runtime_topology,
        mutates_objective_tree_structure=result.mutates_objective_tree_structure,
        recursive_execution_started=result.recursive_execution_started,
        calls_live_provider=result.calls_live_provider,
        routes_or_controls_judgment=result.routes_or_controls_judgment,
        organic_growth_enabled=result.organic_growth_enabled,
        warning_flags=list(result.warning_flags),
        blocking_flags=list(result.blocking_flags),
    )


def build_provider_prerequisite_readiness_trace_matrix(
    *,
    report_id: str = "v5_36_6_provider_prerequisite_readiness_trace_matrix",
) -> ObjectiveAgentProviderPrerequisiteReadinessTraceMatrixReport:
    records = [
        _trace_registry_adapter_success(),
        _trace_executor_proof_success(),
        _trace_non_uphill_success(),
        _trace_missing_completion_contract_blocked(),
        _trace_missing_contract_handler_blocked(),
    ]

    expected_outcomes = {
        OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_TRACE_OUTCOME_REGISTRY_ADAPTER,
        OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_TRACE_OUTCOME_EXECUTOR_PROOF,
        OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_TRACE_OUTCOME_NON_UPHILL,
        OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_TRACE_OUTCOME_MISSING_COMPLETION,
        OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_TRACE_OUTCOME_MISSING_CONTRACT,
    }

    observed_outcomes = {record.outcome_id for record in records}

    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    for record in records:
        if not record.passed:
            blocking_flags.append(f"trace_record_failed:{record.outcome_id}")

        if not _record_preserves_no_uphill_boundary(record):
            blocking_flags.append(
                f"trace_record_breached_no_uphill_boundary:{record.outcome_id}"
            )

        if not _record_preserves_runtime_boundaries(record):
            blocking_flags.append(
                f"trace_record_breached_runtime_boundary:{record.outcome_id}"
            )

        warning_flags.extend(
            f"{record.outcome_id}:{flag}"
            for flag in record.warning_flags
        )

    missing_outcomes = sorted(expected_outcomes - observed_outcomes)
    blocking_flags.extend(
        f"missing_trace_outcome:{outcome_id}"
        for outcome_id in missing_outcomes
    )

    all_expected_outcomes_observed = not missing_outcomes
    all_records_preserve_no_uphill_boundary = all(
        _record_preserves_no_uphill_boundary(record)
        for record in records
    )
    all_records_preserve_runtime_boundaries = all(
        _record_preserves_runtime_boundaries(record)
        for record in records
    )

    passed = bool(
        not blocking_flags
        and all_expected_outcomes_observed
        and all_records_preserve_no_uphill_boundary
        and all_records_preserve_runtime_boundaries
    )

    return ObjectiveAgentProviderPrerequisiteReadinessTraceMatrixReport(
        version=OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_TRACE_MATRIX_VERSION,
        passed=passed,
        report_id=_clean_text(report_id)
        or "provider_prerequisite_readiness_trace_matrix",
        report_kind=OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_TRACE_MATRIX_KIND,
        status=(
            OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_TRACE_MATRIX_STATUS_PASSED
            if passed
            else OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_TRACE_MATRIX_STATUS_BLOCKED
        ),
        total_trace_records=len(records),
        expected_pass_count=len([record for record in records if record.expected_pass]),
        expected_blocked_count=len(
            [record for record in records if not record.expected_pass]
        ),
        observed_pass_count=len([record for record in records if record.passed]),
        observed_blocked_count=len([record for record in records if not record.passed]),
        all_expected_outcomes_observed=all_expected_outcomes_observed,
        all_records_preserve_no_uphill_boundary=(
            all_records_preserve_no_uphill_boundary
        ),
        all_records_preserve_runtime_boundaries=(
            all_records_preserve_runtime_boundaries
        ),
        trace_records=records,
        message=(
            "Provider prerequisite readiness trace matrix passed."
            if passed
            else "Provider prerequisite readiness trace matrix was blocked."
        ),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
        metadata={
            "next_milestone": "V5.36.7 provider readiness rollup boundary freeze",
        },
    )


def validate_provider_prerequisite_readiness_trace_matrix(
    report: ObjectiveAgentProviderPrerequisiteReadinessTraceMatrixReport | None,
) -> ObjectiveAgentProviderPrerequisiteReadinessTraceMatrixValidation:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    if report is None:
        return ObjectiveAgentProviderPrerequisiteReadinessTraceMatrixValidation(
            version=OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_TRACE_MATRIX_VERSION,
            is_valid=False,
            blocking_flags=[
                "missing_provider_prerequisite_readiness_trace_matrix_report"
            ],
        )

    if report.version != OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_TRACE_MATRIX_VERSION:
        blocking_flags.append(
            "invalid_provider_prerequisite_readiness_trace_matrix_version"
        )

    if not _clean_text(report.report_id):
        blocking_flags.append(
            "missing_provider_prerequisite_readiness_trace_matrix_report_id"
        )

    if report.report_kind != OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_TRACE_MATRIX_KIND:
        blocking_flags.append(
            "invalid_provider_prerequisite_readiness_trace_matrix_kind"
        )

    if report.passed:
        if report.status != OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_TRACE_MATRIX_STATUS_PASSED:
            blocking_flags.append(
                "passed_provider_readiness_trace_matrix_must_have_passed_status"
            )

        if report.total_trace_records < 5:
            blocking_flags.append(
                "provider_readiness_trace_matrix_requires_at_least_five_records"
            )

        if not report.all_expected_outcomes_observed:
            blocking_flags.append(
                "provider_readiness_trace_matrix_requires_all_expected_outcomes"
            )

        if not report.all_records_preserve_no_uphill_boundary:
            blocking_flags.append(
                "provider_readiness_trace_matrix_requires_no_uphill_boundary"
            )

        if not report.all_records_preserve_runtime_boundaries:
            blocking_flags.append(
                "provider_readiness_trace_matrix_requires_runtime_boundaries"
            )

    if not report.passed:
        if report.status != OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_TRACE_MATRIX_STATUS_BLOCKED:
            blocking_flags.append(
                "blocked_provider_readiness_trace_matrix_must_have_blocked_status"
            )

    for record in report.trace_records:
        if not record.passed:
            blocking_flags.append(f"trace_record_failed:{record.outcome_id}")

        if not _record_preserves_no_uphill_boundary(record):
            blocking_flags.append(
                f"trace_record_breached_no_uphill_boundary:{record.outcome_id}"
            )

        if not _record_preserves_runtime_boundaries(record):
            blocking_flags.append(
                f"trace_record_breached_runtime_boundary:{record.outcome_id}"
            )

    blocking_flags.extend(report.blocking_flags)
    warning_flags.extend(report.warning_flags)

    return ObjectiveAgentProviderPrerequisiteReadinessTraceMatrixValidation(
        version=OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_TRACE_MATRIX_VERSION,
        is_valid=not blocking_flags,
        report_id=report.report_id,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )