from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any

from objective_agent_uphill_answer_consumption_trace_matrix import (
    OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_TRACE_MATRIX_STATUS_PASSED,
    build_uphill_answer_consumption_trace_matrix,
    validate_uphill_answer_consumption_trace_matrix,
)


# ============================================================
# PROJECT CRANKSHAFT V5.38.8
# UPHILL ANSWER CONSUMPTION BOUNDARY FREEZE
# ============================================================
#
# What this module does:
# - Freezes the V5.38 uphill answer consumption boundary.
# - Confirms built uphill packets may be consumed at the immediate parent.
# - Confirms a parent-consumption record may be created.
# - Confirms parent/root completion remains deferred.
# - Confirms workflow-ready shortcut behavior remains deferred.
#
# Boundary:
# - Freeze/report only.
# - Confirms immediate-parent uphill answer consumption is allowed.
# - Confirms parent-consumption record creation is allowed.
# - Does not mark parent/root complete.
# - Does not mark workflow ready by shortcut.
# - Does not build a new uphill answer.
# - Does not create a new uphill answer packet.
# - Does not consume child answers.
# - Does not complete child-question prerequisites.
# - Does not roll prerequisite readiness.
# - Does not scan runtime state.
# - Does not choose next step.
# - Does not run a runtime loop.
# - Does not mutate ObjectiveAgent registry/state.
# - Does not mutate workflow.
# - Does not mutate node metadata.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not mutate ObjectiveTree structure.
# - Does not recursively execute.
# - Does not call live Ollama/provider.
# - Does not route or control Artificial Judgment.
# - Does not enable organic growth.


OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_BOUNDARY_FREEZE_VERSION = (
    "v5_38_8_uphill_answer_consumption_boundary_freeze"
)

OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_BOUNDARY_FREEZE_KIND = (
    "objective_agent_uphill_answer_consumption_boundary_freeze"
)

OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_BOUNDARY_FREEZE_STATUS_PASSED = (
    "uphill_answer_consumption_boundary_freeze_passed"
)
OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_BOUNDARY_FREEZE_STATUS_BLOCKED = (
    "uphill_answer_consumption_boundary_freeze_blocked"
)


@dataclass(frozen=True)
class ObjectiveAgentUphillAnswerConsumptionBoundaryFreezeReport:
    version: str
    passed: bool

    report_id: str
    report_kind: str
    status: str

    trace_matrix_passed: bool = False
    trace_matrix_record_count: int = 0

    uphill_answer_consumption_readiness_frozen: bool = True
    uphill_answer_consumption_contract_frozen: bool = True
    uphill_answer_consumption_handler_frozen: bool = True
    uphill_answer_consumption_registry_adapter_frozen: bool = True
    uphill_answer_consumption_executor_proof_frozen: bool = True
    uphill_answer_consumption_non_completion_proof_frozen: bool = True
    uphill_answer_consumption_trace_matrix_frozen: bool = True

    immediate_parent_consumption_allowed: bool = True
    parent_consumption_record_creation_allowed: bool = True
    parent_root_completion_deferred: bool = True
    workflow_ready_shortcut_deferred: bool = True

    build_boundaries_remain_closed: bool = True
    lower_boundaries_remain_closed: bool = True
    runtime_topology_boundaries_remain_closed: bool = True

    # Allowed by V5.38.
    consumes_uphill_answer_at_parent: bool = True
    creates_parent_consumption_record: bool = True
    immediate_parent_consumption_boundary: bool = True

    # Explicit non-actions.
    marks_parent_or_root_complete: bool = False
    marks_workflow_ready: bool = False
    builds_uphill_answer: bool = False
    creates_uphill_answer_packet: bool = False
    consumes_child_answers: bool = False
    completes_child_question_prerequisites: bool = False
    rolls_prerequisite_readiness: bool = False

    # Runtime/protected boundaries.
    scans_runtime_state: bool = False
    chooses_next_step: bool = False
    runs_loop: bool = False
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
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentUphillAnswerConsumptionBoundaryFreezeValidation:
    version: str
    is_valid: bool

    report_id: str = ""

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def run_uphill_answer_consumption_boundary_freeze(
    *,
    report_id: str = "v5_38_8_uphill_answer_consumption_boundary_freeze",
) -> ObjectiveAgentUphillAnswerConsumptionBoundaryFreezeReport:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    trace_matrix = build_uphill_answer_consumption_trace_matrix()
    trace_matrix_validation = validate_uphill_answer_consumption_trace_matrix(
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
        OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_TRACE_MATRIX_STATUS_PASSED
    ):
        blocking_flags.append(
            "v5_38_8_requires_passed_uphill_answer_consumption_trace_matrix"
        )

    if not trace_matrix.passed:
        blocking_flags.append("v5_38_8_trace_matrix_must_pass")

    if trace_matrix.total_trace_records < 9:
        blocking_flags.append("v5_38_8_requires_full_trace_matrix_record_set")

    if not trace_matrix.all_expected_outcomes_observed:
        blocking_flags.append("v5_38_8_requires_all_expected_trace_outcomes")

    if not trace_matrix.all_records_preserve_no_parent_completion_boundary:
        blocking_flags.append("v5_38_8_requires_no_parent_completion_boundary")

    if not trace_matrix.all_records_preserve_build_and_lower_boundaries:
        blocking_flags.append("v5_38_8_requires_build_and_lower_boundaries_closed")

    if not trace_matrix.all_records_preserve_runtime_boundaries:
        blocking_flags.append("v5_38_8_requires_runtime_boundaries")

    readiness_seen = False
    contract_seen = False
    handler_seen = False
    adapter_seen = False
    executor_seen = False
    non_completion_seen = False

    for record in trace_matrix.trace_records:
        if record.outcome_id == "uphill_answer_consumption_readiness_success":
            readiness_seen = bool(
                record.passed
                and record.readiness_contract_ready
            )

        if record.outcome_id == "uphill_answer_consumption_contract_success":
            contract_seen = bool(
                record.passed
                and record.consumption_contract_ready
            )

        if record.outcome_id == "uphill_answer_consumption_handler_success":
            handler_seen = bool(
                record.passed
                and record.consumption_handler_consumed
                and record.consumes_uphill_answer_at_parent
                and record.creates_parent_consumption_record
                and record.immediate_parent_consumption_boundary
                and not record.marks_parent_or_root_complete
                and not record.marks_workflow_ready
            )

        if record.outcome_id == "uphill_answer_consumption_registry_adapter_success":
            adapter_seen = bool(
                record.passed
                and record.registry_adapter_ready
                and not record.consumes_uphill_answer_at_parent
                and not record.marks_parent_or_root_complete
            )

        if record.outcome_id == "uphill_answer_consumption_executor_success":
            executor_seen = bool(
                record.passed
                and record.executor_proof_passed
                and record.consumes_uphill_answer_at_parent
                and record.creates_parent_consumption_record
                and record.immediate_parent_consumption_boundary
                and not record.marks_parent_or_root_complete
                and not record.marks_workflow_ready
            )

        if record.outcome_id == "uphill_answer_consumption_non_completion_success":
            non_completion_seen = bool(
                record.passed
                and record.non_completion_proof_passed
                and record.consumes_uphill_answer_at_parent
                and record.creates_parent_consumption_record
                and record.immediate_parent_consumption_boundary
                and not record.marks_parent_or_root_complete
                and not record.marks_workflow_ready
            )

        if record.marks_parent_or_root_complete:
            blocking_flags.append(
                f"v5_38_8_trace_record_completed_parent_or_root:{record.outcome_id}"
            )

        if record.marks_workflow_ready:
            blocking_flags.append(
                f"v5_38_8_trace_record_marked_workflow_ready:{record.outcome_id}"
            )

        if record.builds_uphill_answer:
            blocking_flags.append(
                f"v5_38_8_trace_record_built_new_uphill_answer:{record.outcome_id}"
            )

        if record.creates_uphill_answer_packet:
            blocking_flags.append(
                f"v5_38_8_trace_record_created_new_uphill_packet:{record.outcome_id}"
            )

        if record.consumes_child_answers:
            blocking_flags.append(
                f"v5_38_8_trace_record_consumed_child_answer:{record.outcome_id}"
            )

        if record.completes_child_question_prerequisites:
            blocking_flags.append(
                f"v5_38_8_trace_record_completed_child_prerequisite:{record.outcome_id}"
            )

        if record.rolls_prerequisite_readiness:
            blocking_flags.append(
                f"v5_38_8_trace_record_rolled_prerequisite_readiness:{record.outcome_id}"
            )

        if record.scans_runtime_state:
            blocking_flags.append(
                f"v5_38_8_trace_record_scanned_runtime_state:{record.outcome_id}"
            )

        if record.chooses_next_step:
            blocking_flags.append(
                f"v5_38_8_trace_record_chose_next_step:{record.outcome_id}"
            )

        if record.runs_loop:
            blocking_flags.append(
                f"v5_38_8_trace_record_ran_loop:{record.outcome_id}"
            )

        if record.mutates_agent_registry:
            blocking_flags.append(
                f"v5_38_8_trace_record_mutated_agent_registry:{record.outcome_id}"
            )

        if record.mutates_workflow:
            blocking_flags.append(
                f"v5_38_8_trace_record_mutated_workflow:{record.outcome_id}"
            )

        if record.mutates_node_metadata:
            blocking_flags.append(
                f"v5_38_8_trace_record_mutated_node_metadata:{record.outcome_id}"
            )

        if record.creates_runtime_tasks:
            blocking_flags.append(
                f"v5_38_8_trace_record_created_runtime_task:{record.outcome_id}"
            )

        if record.mutates_runtime_topology:
            blocking_flags.append(
                f"v5_38_8_trace_record_mutated_runtime_topology:{record.outcome_id}"
            )

        if record.mutates_objective_tree_structure:
            blocking_flags.append(
                f"v5_38_8_trace_record_mutated_objective_tree:{record.outcome_id}"
            )

        if record.recursive_execution_started:
            blocking_flags.append(
                f"v5_38_8_trace_record_started_recursive_execution:{record.outcome_id}"
            )

        if record.calls_live_provider:
            blocking_flags.append(
                f"v5_38_8_trace_record_called_live_provider:{record.outcome_id}"
            )

        if record.routes_or_controls_judgment:
            blocking_flags.append(
                f"v5_38_8_trace_record_routed_judgment:{record.outcome_id}"
            )

        if record.organic_growth_enabled:
            blocking_flags.append(
                f"v5_38_8_trace_record_enabled_organic_growth:{record.outcome_id}"
            )

    if not readiness_seen:
        blocking_flags.append("v5_38_8_requires_consumption_readiness_success_trace")

    if not contract_seen:
        blocking_flags.append("v5_38_8_requires_consumption_contract_success_trace")

    if not handler_seen:
        blocking_flags.append("v5_38_8_requires_consumption_handler_success_trace")

    if not adapter_seen:
        blocking_flags.append("v5_38_8_requires_registry_adapter_success_trace")

    if not executor_seen:
        blocking_flags.append("v5_38_8_requires_executor_success_trace")

    if not non_completion_seen:
        blocking_flags.append("v5_38_8_requires_non_completion_success_trace")

    passed = not blocking_flags

    return ObjectiveAgentUphillAnswerConsumptionBoundaryFreezeReport(
        version=OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_BOUNDARY_FREEZE_VERSION,
        passed=passed,
        report_id=_clean_text(report_id)
        or "uphill_answer_consumption_boundary_freeze",
        report_kind=OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_BOUNDARY_FREEZE_KIND,
        status=(
            OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_BOUNDARY_FREEZE_STATUS_PASSED
            if passed
            else OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_BOUNDARY_FREEZE_STATUS_BLOCKED
        ),
        trace_matrix_passed=trace_matrix.passed,
        trace_matrix_record_count=trace_matrix.total_trace_records,
        uphill_answer_consumption_readiness_frozen=True,
        uphill_answer_consumption_contract_frozen=True,
        uphill_answer_consumption_handler_frozen=True,
        uphill_answer_consumption_registry_adapter_frozen=True,
        uphill_answer_consumption_executor_proof_frozen=True,
        uphill_answer_consumption_non_completion_proof_frozen=True,
        uphill_answer_consumption_trace_matrix_frozen=True,
        immediate_parent_consumption_allowed=True,
        parent_consumption_record_creation_allowed=True,
        parent_root_completion_deferred=True,
        workflow_ready_shortcut_deferred=True,
        build_boundaries_remain_closed=True,
        lower_boundaries_remain_closed=True,
        runtime_topology_boundaries_remain_closed=True,
        consumes_uphill_answer_at_parent=True,
        creates_parent_consumption_record=True,
        immediate_parent_consumption_boundary=True,
        marks_parent_or_root_complete=False,
        marks_workflow_ready=False,
        builds_uphill_answer=False,
        creates_uphill_answer_packet=False,
        consumes_child_answers=False,
        completes_child_question_prerequisites=False,
        rolls_prerequisite_readiness=False,
        scans_runtime_state=False,
        chooses_next_step=False,
        runs_loop=False,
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
            "V5.38 uphill answer consumption boundary freeze passed."
            if passed
            else "V5.38 uphill answer consumption boundary freeze was blocked."
        ),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
        metadata={
            "v5_38_success_path": (
                "V5.37 packet -> consumption readiness -> consumption contract -> "
                "handler -> registry adapter -> executor proof -> non-completion proof"
            ),
            "v5_38_boundary": (
                "immediate parent uphill answer consumption and parent-consumption "
                "record creation are allowed; parent/root completion and workflow-ready "
                "shortcut remain deferred"
            ),
            "next_milestone": "V5.39 parent/root completion boundary",
        },
    )


def validate_uphill_answer_consumption_boundary_freeze_report(
    report: ObjectiveAgentUphillAnswerConsumptionBoundaryFreezeReport | None,
) -> ObjectiveAgentUphillAnswerConsumptionBoundaryFreezeValidation:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    if report is None:
        return ObjectiveAgentUphillAnswerConsumptionBoundaryFreezeValidation(
            version=(
                OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_BOUNDARY_FREEZE_VERSION
            ),
            is_valid=False,
            blocking_flags=[
                "missing_uphill_answer_consumption_boundary_freeze_report"
            ],
        )

    if (
        report.version
        != OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_BOUNDARY_FREEZE_VERSION
    ):
        blocking_flags.append(
            "invalid_uphill_answer_consumption_boundary_freeze_version"
        )

    if not _clean_text(report.report_id):
        blocking_flags.append(
            "missing_uphill_answer_consumption_boundary_freeze_report_id"
        )

    if (
        report.report_kind
        != OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_BOUNDARY_FREEZE_KIND
    ):
        blocking_flags.append(
            "invalid_uphill_answer_consumption_boundary_freeze_kind"
        )

    if report.passed:
        if (
            report.status
            != OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_BOUNDARY_FREEZE_STATUS_PASSED
        ):
            blocking_flags.append(
                "passed_uphill_answer_consumption_boundary_freeze_must_have_passed_status"
            )

        if not report.trace_matrix_passed:
            blocking_flags.append(
                "passed_uphill_answer_consumption_boundary_freeze_requires_trace_matrix"
            )

        if report.trace_matrix_record_count < 9:
            blocking_flags.append(
                "passed_uphill_answer_consumption_boundary_freeze_requires_trace_records"
            )

    if not report.passed:
        if (
            report.status
            != OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_BOUNDARY_FREEZE_STATUS_BLOCKED
        ):
            blocking_flags.append(
                "blocked_uphill_answer_consumption_boundary_freeze_must_have_blocked_status"
            )

    required_true_flags = {
        "uphill_answer_consumption_readiness_frozen": (
            report.uphill_answer_consumption_readiness_frozen
        ),
        "uphill_answer_consumption_contract_frozen": (
            report.uphill_answer_consumption_contract_frozen
        ),
        "uphill_answer_consumption_handler_frozen": (
            report.uphill_answer_consumption_handler_frozen
        ),
        "uphill_answer_consumption_registry_adapter_frozen": (
            report.uphill_answer_consumption_registry_adapter_frozen
        ),
        "uphill_answer_consumption_executor_proof_frozen": (
            report.uphill_answer_consumption_executor_proof_frozen
        ),
        "uphill_answer_consumption_non_completion_proof_frozen": (
            report.uphill_answer_consumption_non_completion_proof_frozen
        ),
        "uphill_answer_consumption_trace_matrix_frozen": (
            report.uphill_answer_consumption_trace_matrix_frozen
        ),
        "immediate_parent_consumption_allowed": (
            report.immediate_parent_consumption_allowed
        ),
        "parent_consumption_record_creation_allowed": (
            report.parent_consumption_record_creation_allowed
        ),
        "parent_root_completion_deferred": report.parent_root_completion_deferred,
        "workflow_ready_shortcut_deferred": report.workflow_ready_shortcut_deferred,
        "build_boundaries_remain_closed": report.build_boundaries_remain_closed,
        "lower_boundaries_remain_closed": report.lower_boundaries_remain_closed,
        "runtime_topology_boundaries_remain_closed": (
            report.runtime_topology_boundaries_remain_closed
        ),
        "consumes_uphill_answer_at_parent": report.consumes_uphill_answer_at_parent,
        "creates_parent_consumption_record": (
            report.creates_parent_consumption_record
        ),
        "immediate_parent_consumption_boundary": (
            report.immediate_parent_consumption_boundary
        ),
    }

    for flag_name, flag_value in required_true_flags.items():
        if flag_value is not True:
            blocking_flags.append(
                f"uphill_answer_consumption_boundary_freeze_requires_{flag_name}"
            )

    forbidden_true_flags = {
        "marks_parent_or_root_complete": report.marks_parent_or_root_complete,
        "marks_workflow_ready": report.marks_workflow_ready,
        "builds_uphill_answer": report.builds_uphill_answer,
        "creates_uphill_answer_packet": report.creates_uphill_answer_packet,
        "consumes_child_answers": report.consumes_child_answers,
        "completes_child_question_prerequisites": (
            report.completes_child_question_prerequisites
        ),
        "rolls_prerequisite_readiness": report.rolls_prerequisite_readiness,
        "scans_runtime_state": report.scans_runtime_state,
        "chooses_next_step": report.chooses_next_step,
        "runs_loop": report.runs_loop,
        "mutates_agent_registry": report.mutates_agent_registry,
        "mutates_workflow": report.mutates_workflow,
        "mutates_node_metadata": report.mutates_node_metadata,
        "creates_runtime_tasks": report.creates_runtime_tasks,
        "mutates_runtime_topology": report.mutates_runtime_topology,
        "mutates_objective_tree_structure": (
            report.mutates_objective_tree_structure
        ),
        "recursive_execution_started": report.recursive_execution_started,
        "calls_live_provider": report.calls_live_provider,
        "routes_or_controls_judgment": report.routes_or_controls_judgment,
        "organic_growth_enabled": report.organic_growth_enabled,
    }

    for flag_name, flag_value in forbidden_true_flags.items():
        if flag_value is True:
            blocking_flags.append(
                f"uphill_answer_consumption_boundary_freeze_may_not_{flag_name}"
            )

    blocking_flags.extend(report.blocking_flags)
    warning_flags.extend(report.warning_flags)

    return ObjectiveAgentUphillAnswerConsumptionBoundaryFreezeValidation(
        version=OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_BOUNDARY_FREEZE_VERSION,
        is_valid=not blocking_flags,
        report_id=report.report_id,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )