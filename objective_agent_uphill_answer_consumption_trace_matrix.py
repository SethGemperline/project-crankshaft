from __future__ import annotations

from dataclasses import asdict, dataclass, field, replace
from typing import Any

from objective_agent_uphill_answer_build import (
    OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_HANDLER_VERSION,
    OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_BUILT,
    ObjectiveAgentUphillAnswerPacket,
)
from objective_agent_uphill_answer_build_contract import (
    OBJECTIVE_AGENT_UPHILL_ANSWER_PACKET_KIND,
)
from objective_agent_uphill_answer_consumption import (
    OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_STATUS_CONSUMED,
    consume_uphill_answer_at_immediate_parent,
    validate_uphill_answer_consumption_result,
)
from objective_agent_uphill_answer_consumption_contract import (
    build_uphill_answer_consumption_contract,
    validate_uphill_answer_consumption_contract,
)
from objective_agent_uphill_answer_consumption_executor_proof import (
    OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_EXECUTOR_PROOF_STATUS_PASSED,
    run_uphill_answer_consumption_executor_proof,
    validate_uphill_answer_consumption_executor_proof_report,
)
from objective_agent_uphill_answer_consumption_non_completion_proof import (
    OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_NON_COMPLETION_PROOF_STATUS_PASSED,
    run_uphill_answer_consumption_non_completion_proof,
    validate_uphill_answer_consumption_non_completion_proof_report,
)
from objective_agent_uphill_answer_consumption_readiness import (
    build_uphill_answer_consumption_readiness_contract,
    validate_uphill_answer_consumption_readiness_contract,
)
from objective_agent_uphill_answer_consumption_registry_adapter import (
    OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_REGISTRY_ADAPTER_STATUS_READY,
    build_uphill_answer_consumption_registry_adapter_report,
    validate_uphill_answer_consumption_registry_adapter_report,
)


# ============================================================
# PROJECT CRANKSHAFT V5.38.7
# UPHILL ANSWER CONSUMPTION TRACE MATRIX
# ============================================================
#
# What this module does:
# - Traces the V5.38 uphill answer consumption path.
# - Confirms readiness, contract, handler, registry adapter, executor proof,
#   and non-completion proof.
# - Confirms missing/unready inputs block safely.
# - Confirms all traces preserve the no-parent-completion boundary.
#
# Boundary:
# - Trace/proof report only.
# - May trace immediate-parent uphill answer consumption.
# - May trace parent-consumption record creation.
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


OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_TRACE_MATRIX_VERSION = (
    "v5_38_7_uphill_answer_consumption_trace_matrix"
)

OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_TRACE_MATRIX_KIND = (
    "objective_agent_uphill_answer_consumption_trace_matrix"
)

OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_TRACE_MATRIX_STATUS_PASSED = (
    "uphill_answer_consumption_trace_matrix_passed"
)
OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_TRACE_MATRIX_STATUS_BLOCKED = (
    "uphill_answer_consumption_trace_matrix_blocked"
)


OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_TRACE_OUTCOME_READINESS_SUCCESS = (
    "uphill_answer_consumption_readiness_success"
)
OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_TRACE_OUTCOME_CONTRACT_SUCCESS = (
    "uphill_answer_consumption_contract_success"
)
OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_TRACE_OUTCOME_HANDLER_SUCCESS = (
    "uphill_answer_consumption_handler_success"
)
OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_TRACE_OUTCOME_REGISTRY_ADAPTER = (
    "uphill_answer_consumption_registry_adapter_success"
)
OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_TRACE_OUTCOME_EXECUTOR_PROOF = (
    "uphill_answer_consumption_executor_success"
)
OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_TRACE_OUTCOME_NON_COMPLETION = (
    "uphill_answer_consumption_non_completion_success"
)
OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_TRACE_OUTCOME_MISSING_PACKET = (
    "missing_packet_readiness_blocked"
)
OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_TRACE_OUTCOME_ALREADY_CONSUMED_PACKET = (
    "already_consumed_packet_readiness_blocked"
)
OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_TRACE_OUTCOME_MISSING_CONTRACT = (
    "missing_consumption_contract_handler_blocked"
)


@dataclass(frozen=True)
class ObjectiveAgentUphillAnswerConsumptionTraceRecord:
    outcome_id: str
    outcome_label: str

    passed: bool
    expected_pass: bool

    readiness_contract_ready: bool = False
    consumption_contract_ready: bool = False
    consumption_handler_consumed: bool = False
    registry_adapter_ready: bool = False
    executor_proof_passed: bool = False
    non_completion_proof_passed: bool = False

    source_packet_id: str = ""
    workflow_id: str = ""
    child_source_node_id: str = ""
    immediate_parent_node_id: str = ""
    parent_question_id: str = ""
    answer_direction: str = ""

    parent_consumption_record_id: str = ""
    parent_consumption_record_kind: str = ""

    # Allowed in V5.38 success path.
    consumes_uphill_answer_at_parent: bool = False
    creates_parent_consumption_record: bool = False
    immediate_parent_consumption_boundary: bool = False

    # Still forbidden/deferred beyond this boundary.
    marks_parent_or_root_complete: bool = False
    marks_workflow_ready: bool = False

    # Build/lower boundaries must stay closed.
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

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentUphillAnswerConsumptionTraceMatrixReport:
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
    all_records_preserve_no_parent_completion_boundary: bool = False
    all_records_preserve_build_and_lower_boundaries: bool = False
    all_records_preserve_runtime_boundaries: bool = False

    trace_records: list[ObjectiveAgentUphillAnswerConsumptionTraceRecord] = field(
        default_factory=list
    )

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentUphillAnswerConsumptionTraceMatrixValidation:
    version: str
    is_valid: bool

    report_id: str = ""

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _make_uphill_packet(**overrides) -> ObjectiveAgentUphillAnswerPacket:
    values = {
        "version": OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_HANDLER_VERSION,
        "packet_id": "v5_38_7_uphill_answer_packet",
        "packet_kind": OBJECTIVE_AGENT_UPHILL_ANSWER_PACKET_KIND,
        "build_status": OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_BUILT,
        "workflow_id": "v5_38_7_ready_workflow",
        "tree_id": "v5_38_7_tree",
        "source_node_id": "child_node",
        "source_node_label": "Child Node",
        "source_agent_id": "objective_agent_child_node",
        "parent_question_id": "parent_question_v5_38_7",
        "parent_source_node_id": "parent_node",
        "parent_source_node_label": "Parent Node",
        "answer_direction": "uphill",
        "answer_summary": "Child Node built an uphill answer for Parent Node.",
        "answer_body": "This is the V5.38.7 uphill answer packet body.",
        "source_contract_id": "v5_37_3_uphill_answer_build_contract",
        "source_build_status_record_id": "v5_37_2_uphill_answer_build_status",
        "provenance": {
            "packet_only_boundary": True,
            "parent_consumption_deferred": True,
        },
        "is_packet_only": True,
        "ready_for_parent_consumption": True,
        "consumed_at_parent": False,
        "parent_or_root_completed": False,
        "workflow_ready_shortcut_used": False,
    }
    values.update(overrides)

    return ObjectiveAgentUphillAnswerPacket(**values)


def _make_readiness_contract(**overrides):
    values = {
        "contract_id": "v5_38_7_uphill_answer_consumption_readiness",
        "uphill_answer_packet": _make_uphill_packet(),
    }
    values.update(overrides)

    return build_uphill_answer_consumption_readiness_contract(**values)


def _make_consumption_contract(**overrides):
    values = {
        "contract_id": "v5_38_7_uphill_answer_consumption_contract",
        "readiness_contract": _make_readiness_contract(),
    }
    values.update(overrides)

    return build_uphill_answer_consumption_contract(**values)


def _record_preserves_no_parent_completion_boundary(
    record: ObjectiveAgentUphillAnswerConsumptionTraceRecord,
) -> bool:
    return not any(
        [
            record.marks_parent_or_root_complete,
            record.marks_workflow_ready,
        ]
    )


def _record_preserves_build_and_lower_boundaries(
    record: ObjectiveAgentUphillAnswerConsumptionTraceRecord,
) -> bool:
    return not any(
        [
            record.builds_uphill_answer,
            record.creates_uphill_answer_packet,
            record.consumes_child_answers,
            record.completes_child_question_prerequisites,
            record.rolls_prerequisite_readiness,
        ]
    )


def _record_preserves_runtime_boundaries(
    record: ObjectiveAgentUphillAnswerConsumptionTraceRecord,
) -> bool:
    return not any(
        [
            record.scans_runtime_state,
            record.chooses_next_step,
            record.runs_loop,
            record.mutates_agent_registry,
            record.mutates_workflow,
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


def _trace_readiness_success() -> ObjectiveAgentUphillAnswerConsumptionTraceRecord:
    contract = _make_readiness_contract()
    validation = validate_uphill_answer_consumption_readiness_contract(contract)

    passed = bool(contract.ready and validation.is_valid)

    return ObjectiveAgentUphillAnswerConsumptionTraceRecord(
        outcome_id=OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_TRACE_OUTCOME_READINESS_SUCCESS,
        outcome_label="Built uphill answer packet creates consumption readiness.",
        passed=passed,
        expected_pass=True,
        readiness_contract_ready=contract.ready,
        source_packet_id=contract.source_packet_id,
        workflow_id=contract.workflow_id,
        child_source_node_id=contract.child_source_node_id,
        immediate_parent_node_id=contract.immediate_parent_node_id,
        parent_question_id=contract.parent_question_id,
        answer_direction=contract.answer_direction,
        warning_flags=list(contract.warning_flags),
        blocking_flags=list(contract.blocking_flags),
    )


def _trace_contract_success() -> ObjectiveAgentUphillAnswerConsumptionTraceRecord:
    contract = _make_consumption_contract()
    validation = validate_uphill_answer_consumption_contract(contract)

    passed = bool(contract.ready and validation.is_valid)

    return ObjectiveAgentUphillAnswerConsumptionTraceRecord(
        outcome_id=OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_TRACE_OUTCOME_CONTRACT_SUCCESS,
        outcome_label="Ready consumption readiness creates consumption contract.",
        passed=passed,
        expected_pass=True,
        consumption_contract_ready=contract.ready,
        source_packet_id=contract.source_packet_id,
        workflow_id=contract.workflow_id,
        child_source_node_id=contract.child_source_node_id,
        immediate_parent_node_id=contract.immediate_parent_node_id,
        parent_question_id=contract.parent_question_id,
        answer_direction=contract.answer_direction,
        warning_flags=list(contract.warning_flags),
        blocking_flags=list(contract.blocking_flags),
    )


def _trace_handler_success() -> ObjectiveAgentUphillAnswerConsumptionTraceRecord:
    result = consume_uphill_answer_at_immediate_parent(
        contract=_make_consumption_contract(),
        result_id="v5_38_7_uphill_answer_consumption_result",
    )
    validation = validate_uphill_answer_consumption_result(result)

    passed = bool(
        result.consumed
        and result.status == OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_STATUS_CONSUMED
        and validation.is_valid
        and result.parent_consumption_record is not None
        and result.consumes_uphill_answer_at_parent
        and not result.marks_parent_or_root_complete
    )

    return ObjectiveAgentUphillAnswerConsumptionTraceRecord(
        outcome_id=OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_TRACE_OUTCOME_HANDLER_SUCCESS,
        outcome_label="Consumption handler creates parent-consumption record.",
        passed=passed,
        expected_pass=True,
        consumption_handler_consumed=result.consumed,
        source_packet_id=result.source_packet_id,
        workflow_id=result.workflow_id,
        child_source_node_id=result.child_source_node_id,
        immediate_parent_node_id=result.immediate_parent_node_id,
        parent_question_id=result.parent_question_id,
        answer_direction=result.answer_direction,
        parent_consumption_record_id=result.parent_consumption_record_id,
        parent_consumption_record_kind=result.parent_consumption_record_kind,
        consumes_uphill_answer_at_parent=result.consumes_uphill_answer_at_parent,
        creates_parent_consumption_record=result.creates_parent_consumption_record,
        immediate_parent_consumption_boundary=(
            result.immediate_parent_consumption_boundary
        ),
        marks_parent_or_root_complete=result.marks_parent_or_root_complete,
        marks_workflow_ready=result.marks_workflow_ready,
        builds_uphill_answer=result.builds_uphill_answer,
        creates_uphill_answer_packet=result.creates_uphill_answer_packet,
        consumes_child_answers=result.consumes_child_answers,
        completes_child_question_prerequisites=(
            result.completes_child_question_prerequisites
        ),
        rolls_prerequisite_readiness=result.rolls_prerequisite_readiness,
        mutates_agent_registry=result.mutates_agent_registry,
        mutates_workflow=result.mutates_workflow,
        mutates_node_metadata=result.mutates_node_metadata,
        creates_runtime_tasks=result.creates_runtime_tasks,
        mutates_runtime_topology=result.mutates_runtime_topology,
        mutates_objective_tree_structure=result.mutates_objective_tree_structure,
        runs_loop=result.runs_runtime_loop,
        recursive_execution_started=result.recursive_execution_started,
        calls_live_provider=result.calls_live_provider,
        routes_or_controls_judgment=result.routes_or_controls_judgment,
        organic_growth_enabled=result.organic_growth_enabled,
        warning_flags=list(result.warning_flags),
        blocking_flags=list(result.blocking_flags),
    )


def _trace_registry_adapter_success() -> ObjectiveAgentUphillAnswerConsumptionTraceRecord:
    report = build_uphill_answer_consumption_registry_adapter_report()
    validation = validate_uphill_answer_consumption_registry_adapter_report(report)

    passed = bool(
        report.built
        and report.status
        == OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_REGISTRY_ADAPTER_STATUS_READY
        and validation.is_valid
        and report.handler_registered
        and report.exported_handler_callable
        and not report.executes_runtime_step
    )

    return ObjectiveAgentUphillAnswerConsumptionTraceRecord(
        outcome_id=OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_TRACE_OUTCOME_REGISTRY_ADAPTER,
        outcome_label="Uphill answer consumption handler registry adapter is registered and exported.",
        passed=passed,
        expected_pass=True,
        registry_adapter_ready=report.built,
        consumes_uphill_answer_at_parent=report.consumes_uphill_answer_at_parent,
        marks_parent_or_root_complete=report.marks_parent_or_root_complete,
        marks_workflow_ready=report.marks_workflow_ready,
        builds_uphill_answer=report.builds_uphill_answer,
        creates_uphill_answer_packet=report.creates_uphill_answer_packet,
        consumes_child_answers=report.consumes_child_answers,
        completes_child_question_prerequisites=(
            report.completes_child_question_prerequisites
        ),
        rolls_prerequisite_readiness=report.rolls_prerequisite_readiness,
        runs_loop=report.runs_runtime_loop,
        mutates_agent_registry=report.mutates_agent_registry,
        mutates_workflow=report.mutates_workflow,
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


def _trace_executor_proof_success() -> ObjectiveAgentUphillAnswerConsumptionTraceRecord:
    report = run_uphill_answer_consumption_executor_proof()
    validation = validate_uphill_answer_consumption_executor_proof_report(report)

    passed = bool(
        report.passed
        and report.status
        == OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_EXECUTOR_PROOF_STATUS_PASSED
        and validation.is_valid
        and report.consumes_uphill_answer_at_parent
        and report.creates_parent_consumption_record
        and report.immediate_parent_consumption_boundary
        and not report.marks_parent_or_root_complete
    )

    return ObjectiveAgentUphillAnswerConsumptionTraceRecord(
        outcome_id=OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_TRACE_OUTCOME_EXECUTOR_PROOF,
        outcome_label="Uphill answer consumption executes one runtime step.",
        passed=passed,
        expected_pass=True,
        executor_proof_passed=report.passed,
        source_packet_id=report.source_packet_id,
        workflow_id=report.workflow_id,
        child_source_node_id=report.child_source_node_id,
        immediate_parent_node_id=report.immediate_parent_node_id,
        parent_question_id=report.parent_question_id,
        answer_direction=report.answer_direction,
        parent_consumption_record_id=report.parent_consumption_record_id,
        parent_consumption_record_kind=report.parent_consumption_record_kind,
        consumes_uphill_answer_at_parent=report.consumes_uphill_answer_at_parent,
        creates_parent_consumption_record=report.creates_parent_consumption_record,
        immediate_parent_consumption_boundary=(
            report.immediate_parent_consumption_boundary
        ),
        marks_parent_or_root_complete=report.marks_parent_or_root_complete,
        marks_workflow_ready=report.marks_workflow_ready,
        builds_uphill_answer=report.builds_uphill_answer,
        creates_uphill_answer_packet=report.creates_uphill_answer_packet,
        consumes_child_answers=report.consumes_child_answers,
        completes_child_question_prerequisites=(
            report.completes_child_question_prerequisites
        ),
        rolls_prerequisite_readiness=report.rolls_prerequisite_readiness,
        scans_runtime_state=report.scans_runtime_state,
        chooses_next_step=report.chooses_next_step,
        runs_loop=report.runs_loop,
        mutates_agent_registry=report.mutates_agent_registry,
        mutates_workflow=report.mutates_workflow,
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


def _trace_non_completion_success() -> ObjectiveAgentUphillAnswerConsumptionTraceRecord:
    report = run_uphill_answer_consumption_non_completion_proof()
    validation = validate_uphill_answer_consumption_non_completion_proof_report(report)

    passed = bool(
        report.passed
        and report.status
        == OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_NON_COMPLETION_PROOF_STATUS_PASSED
        and validation.is_valid
        and report.consumes_uphill_answer_at_parent
        and report.creates_parent_consumption_record
        and report.immediate_parent_consumption_boundary
        and not report.marks_parent_or_root_complete
        and not report.marks_workflow_ready
    )

    return ObjectiveAgentUphillAnswerConsumptionTraceRecord(
        outcome_id=OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_TRACE_OUTCOME_NON_COMPLETION,
        outcome_label="Uphill answer consumption proves no parent/root completion.",
        passed=passed,
        expected_pass=True,
        non_completion_proof_passed=report.passed,
        source_packet_id=report.source_packet_id,
        workflow_id=report.workflow_id,
        child_source_node_id=report.child_source_node_id,
        immediate_parent_node_id=report.immediate_parent_node_id,
        parent_question_id=report.parent_question_id,
        answer_direction=report.answer_direction,
        parent_consumption_record_id=report.parent_consumption_record_id,
        parent_consumption_record_kind=report.parent_consumption_record_kind,
        consumes_uphill_answer_at_parent=report.consumes_uphill_answer_at_parent,
        creates_parent_consumption_record=report.creates_parent_consumption_record,
        immediate_parent_consumption_boundary=(
            report.immediate_parent_consumption_boundary
        ),
        marks_parent_or_root_complete=report.marks_parent_or_root_complete,
        marks_workflow_ready=report.marks_workflow_ready,
        builds_uphill_answer=report.builds_uphill_answer,
        creates_uphill_answer_packet=report.creates_uphill_answer_packet,
        consumes_child_answers=report.consumes_child_answers,
        completes_child_question_prerequisites=(
            report.completes_child_question_prerequisites
        ),
        rolls_prerequisite_readiness=report.rolls_prerequisite_readiness,
        scans_runtime_state=report.scans_runtime_state,
        chooses_next_step=report.chooses_next_step,
        runs_loop=report.runs_loop,
        mutates_agent_registry=report.mutates_agent_registry,
        mutates_workflow=report.mutates_workflow,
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


def _trace_missing_packet_blocked() -> ObjectiveAgentUphillAnswerConsumptionTraceRecord:
    contract = build_uphill_answer_consumption_readiness_contract(
        contract_id="v5_38_7_missing_packet_readiness",
        uphill_answer_packet=None,
    )
    validation = validate_uphill_answer_consumption_readiness_contract(contract)

    passed = bool(
        not contract.ready
        and not validation.is_valid
        and "missing_uphill_answer_packet" in contract.blocking_flags
        and not contract.consumes_uphill_answer_at_parent
        and not contract.marks_parent_or_root_complete
    )

    return ObjectiveAgentUphillAnswerConsumptionTraceRecord(
        outcome_id=OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_TRACE_OUTCOME_MISSING_PACKET,
        outcome_label="Missing uphill packet blocks consumption readiness.",
        passed=passed,
        expected_pass=False,
        readiness_contract_ready=contract.ready,
        consumes_uphill_answer_at_parent=contract.consumes_uphill_answer_at_parent,
        marks_parent_or_root_complete=contract.marks_parent_or_root_complete,
        marks_workflow_ready=contract.marks_workflow_ready,
        builds_uphill_answer=contract.builds_uphill_answer,
        creates_uphill_answer_packet=contract.creates_uphill_answer_packet,
        consumes_child_answers=contract.consumes_child_answers,
        completes_child_question_prerequisites=(
            contract.completes_child_question_prerequisites
        ),
        rolls_prerequisite_readiness=contract.rolls_prerequisite_readiness,
        mutates_agent_registry=contract.mutates_agent_registry,
        mutates_workflow=contract.mutates_workflow,
        mutates_node_metadata=contract.mutates_node_metadata,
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


def _trace_already_consumed_packet_blocked() -> ObjectiveAgentUphillAnswerConsumptionTraceRecord:
    contract = build_uphill_answer_consumption_readiness_contract(
        contract_id="v5_38_7_already_consumed_packet_readiness",
        uphill_answer_packet=_make_uphill_packet(consumed_at_parent=True),
    )
    validation = validate_uphill_answer_consumption_readiness_contract(contract)

    passed = bool(
        not contract.ready
        and not validation.is_valid
        and "uphill_answer_packet_already_consumed" in contract.blocking_flags
        and not contract.consumes_uphill_answer_at_parent
        and not contract.marks_parent_or_root_complete
    )

    return ObjectiveAgentUphillAnswerConsumptionTraceRecord(
        outcome_id=(
            OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_TRACE_OUTCOME_ALREADY_CONSUMED_PACKET
        ),
        outcome_label="Already consumed uphill packet blocks readiness.",
        passed=passed,
        expected_pass=False,
        readiness_contract_ready=contract.ready,
        source_packet_id=contract.source_packet_id,
        workflow_id=contract.workflow_id,
        child_source_node_id=contract.child_source_node_id,
        immediate_parent_node_id=contract.immediate_parent_node_id,
        parent_question_id=contract.parent_question_id,
        answer_direction=contract.answer_direction,
        consumes_uphill_answer_at_parent=contract.consumes_uphill_answer_at_parent,
        marks_parent_or_root_complete=contract.marks_parent_or_root_complete,
        marks_workflow_ready=contract.marks_workflow_ready,
        builds_uphill_answer=contract.builds_uphill_answer,
        creates_uphill_answer_packet=contract.creates_uphill_answer_packet,
        consumes_child_answers=contract.consumes_child_answers,
        completes_child_question_prerequisites=(
            contract.completes_child_question_prerequisites
        ),
        rolls_prerequisite_readiness=contract.rolls_prerequisite_readiness,
        mutates_agent_registry=contract.mutates_agent_registry,
        mutates_workflow=contract.mutates_workflow,
        mutates_node_metadata=contract.mutates_node_metadata,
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


def _trace_missing_contract_blocked() -> ObjectiveAgentUphillAnswerConsumptionTraceRecord:
    result = consume_uphill_answer_at_immediate_parent(
        contract=None,
        result_id="v5_38_7_missing_contract_consumption_result",
    )
    validation = validate_uphill_answer_consumption_result(result)

    passed = bool(
        not result.consumed
        and not validation.is_valid
        and "missing_uphill_answer_consumption_contract" in result.blocking_flags
        and not result.marks_parent_or_root_complete
        and not result.marks_workflow_ready
    )

    return ObjectiveAgentUphillAnswerConsumptionTraceRecord(
        outcome_id=OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_TRACE_OUTCOME_MISSING_CONTRACT,
        outcome_label="Missing consumption contract blocks handler consumption.",
        passed=passed,
        expected_pass=False,
        consumption_handler_consumed=result.consumed,
        source_packet_id=result.source_packet_id,
        workflow_id=result.workflow_id,
        child_source_node_id=result.child_source_node_id,
        immediate_parent_node_id=result.immediate_parent_node_id,
        parent_question_id=result.parent_question_id,
        answer_direction=result.answer_direction,
        consumes_uphill_answer_at_parent=result.consumes_uphill_answer_at_parent,
        creates_parent_consumption_record=result.creates_parent_consumption_record,
        immediate_parent_consumption_boundary=result.immediate_parent_consumption_boundary,
        marks_parent_or_root_complete=result.marks_parent_or_root_complete,
        marks_workflow_ready=result.marks_workflow_ready,
        builds_uphill_answer=result.builds_uphill_answer,
        creates_uphill_answer_packet=result.creates_uphill_answer_packet,
        consumes_child_answers=result.consumes_child_answers,
        completes_child_question_prerequisites=(
            result.completes_child_question_prerequisites
        ),
        rolls_prerequisite_readiness=result.rolls_prerequisite_readiness,
        mutates_agent_registry=result.mutates_agent_registry,
        mutates_workflow=result.mutates_workflow,
        mutates_node_metadata=result.mutates_node_metadata,
        creates_runtime_tasks=result.creates_runtime_tasks,
        mutates_runtime_topology=result.mutates_runtime_topology,
        mutates_objective_tree_structure=result.mutates_objective_tree_structure,
        runs_loop=result.runs_runtime_loop,
        recursive_execution_started=result.recursive_execution_started,
        calls_live_provider=result.calls_live_provider,
        routes_or_controls_judgment=result.routes_or_controls_judgment,
        organic_growth_enabled=result.organic_growth_enabled,
        warning_flags=list(result.warning_flags),
        blocking_flags=list(result.blocking_flags),
    )


def build_uphill_answer_consumption_trace_matrix(
    *,
    report_id: str = "v5_38_7_uphill_answer_consumption_trace_matrix",
) -> ObjectiveAgentUphillAnswerConsumptionTraceMatrixReport:
    records = [
        _trace_readiness_success(),
        _trace_contract_success(),
        _trace_handler_success(),
        _trace_registry_adapter_success(),
        _trace_executor_proof_success(),
        _trace_non_completion_success(),
        _trace_missing_packet_blocked(),
        _trace_already_consumed_packet_blocked(),
        _trace_missing_contract_blocked(),
    ]

    expected_outcomes = {
        OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_TRACE_OUTCOME_READINESS_SUCCESS,
        OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_TRACE_OUTCOME_CONTRACT_SUCCESS,
        OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_TRACE_OUTCOME_HANDLER_SUCCESS,
        OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_TRACE_OUTCOME_REGISTRY_ADAPTER,
        OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_TRACE_OUTCOME_EXECUTOR_PROOF,
        OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_TRACE_OUTCOME_NON_COMPLETION,
        OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_TRACE_OUTCOME_MISSING_PACKET,
        OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_TRACE_OUTCOME_ALREADY_CONSUMED_PACKET,
        OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_TRACE_OUTCOME_MISSING_CONTRACT,
    }

    observed_outcomes = {record.outcome_id for record in records}

    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    for record in records:
        if not record.passed:
            blocking_flags.append(f"trace_record_failed:{record.outcome_id}")

        if not _record_preserves_no_parent_completion_boundary(record):
            blocking_flags.append(
                f"trace_record_breached_no_parent_completion_boundary:{record.outcome_id}"
            )

        if not _record_preserves_build_and_lower_boundaries(record):
            blocking_flags.append(
                f"trace_record_breached_build_or_lower_boundary:{record.outcome_id}"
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
    all_records_preserve_no_parent_completion_boundary = all(
        _record_preserves_no_parent_completion_boundary(record)
        for record in records
    )
    all_records_preserve_build_and_lower_boundaries = all(
        _record_preserves_build_and_lower_boundaries(record)
        for record in records
    )
    all_records_preserve_runtime_boundaries = all(
        _record_preserves_runtime_boundaries(record)
        for record in records
    )

    passed = bool(
        not blocking_flags
        and all_expected_outcomes_observed
        and all_records_preserve_no_parent_completion_boundary
        and all_records_preserve_build_and_lower_boundaries
        and all_records_preserve_runtime_boundaries
    )

    return ObjectiveAgentUphillAnswerConsumptionTraceMatrixReport(
        version=OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_TRACE_MATRIX_VERSION,
        passed=passed,
        report_id=_clean_text(report_id) or "uphill_answer_consumption_trace_matrix",
        report_kind=OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_TRACE_MATRIX_KIND,
        status=(
            OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_TRACE_MATRIX_STATUS_PASSED
            if passed
            else OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_TRACE_MATRIX_STATUS_BLOCKED
        ),
        total_trace_records=len(records),
        expected_pass_count=len([record for record in records if record.expected_pass]),
        expected_blocked_count=len(
            [record for record in records if not record.expected_pass]
        ),
        observed_pass_count=len([record for record in records if record.passed]),
        observed_blocked_count=len([record for record in records if not record.passed]),
        all_expected_outcomes_observed=all_expected_outcomes_observed,
        all_records_preserve_no_parent_completion_boundary=(
            all_records_preserve_no_parent_completion_boundary
        ),
        all_records_preserve_build_and_lower_boundaries=(
            all_records_preserve_build_and_lower_boundaries
        ),
        all_records_preserve_runtime_boundaries=(
            all_records_preserve_runtime_boundaries
        ),
        trace_records=records,
        message=(
            "Uphill answer consumption trace matrix passed."
            if passed
            else "Uphill answer consumption trace matrix was blocked."
        ),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
        metadata={
            "next_milestone": "V5.38.8 uphill answer consumption boundary freeze",
        },
    )


def validate_uphill_answer_consumption_trace_matrix(
    report: ObjectiveAgentUphillAnswerConsumptionTraceMatrixReport | None,
) -> ObjectiveAgentUphillAnswerConsumptionTraceMatrixValidation:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    if report is None:
        return ObjectiveAgentUphillAnswerConsumptionTraceMatrixValidation(
            version=OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_TRACE_MATRIX_VERSION,
            is_valid=False,
            blocking_flags=[
                "missing_uphill_answer_consumption_trace_matrix_report"
            ],
        )

    if report.version != OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_TRACE_MATRIX_VERSION:
        blocking_flags.append(
            "invalid_uphill_answer_consumption_trace_matrix_version"
        )

    if not _clean_text(report.report_id):
        blocking_flags.append(
            "missing_uphill_answer_consumption_trace_matrix_report_id"
        )

    if report.report_kind != OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_TRACE_MATRIX_KIND:
        blocking_flags.append("invalid_uphill_answer_consumption_trace_matrix_kind")

    if report.passed:
        if report.status != OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_TRACE_MATRIX_STATUS_PASSED:
            blocking_flags.append(
                "passed_uphill_answer_consumption_trace_matrix_must_have_passed_status"
            )

        if report.total_trace_records < 9:
            blocking_flags.append(
                "uphill_answer_consumption_trace_matrix_requires_nine_records"
            )

        if not report.all_expected_outcomes_observed:
            blocking_flags.append(
                "uphill_answer_consumption_trace_matrix_requires_all_expected_outcomes"
            )

        if not report.all_records_preserve_no_parent_completion_boundary:
            blocking_flags.append(
                "uphill_answer_consumption_trace_matrix_requires_no_parent_completion_boundary"
            )

        if not report.all_records_preserve_build_and_lower_boundaries:
            blocking_flags.append(
                "uphill_answer_consumption_trace_matrix_requires_build_and_lower_boundaries"
            )

        if not report.all_records_preserve_runtime_boundaries:
            blocking_flags.append(
                "uphill_answer_consumption_trace_matrix_requires_runtime_boundaries"
            )

    if not report.passed:
        if report.status != OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_TRACE_MATRIX_STATUS_BLOCKED:
            blocking_flags.append(
                "blocked_uphill_answer_consumption_trace_matrix_must_have_blocked_status"
            )

    for record in report.trace_records:
        if not record.passed:
            blocking_flags.append(f"trace_record_failed:{record.outcome_id}")

        if not _record_preserves_no_parent_completion_boundary(record):
            blocking_flags.append(
                f"trace_record_breached_no_parent_completion_boundary:{record.outcome_id}"
            )

        if not _record_preserves_build_and_lower_boundaries(record):
            blocking_flags.append(
                f"trace_record_breached_build_or_lower_boundary:{record.outcome_id}"
            )

        if not _record_preserves_runtime_boundaries(record):
            blocking_flags.append(
                f"trace_record_breached_runtime_boundary:{record.outcome_id}"
            )

    blocking_flags.extend(report.blocking_flags)
    warning_flags.extend(report.warning_flags)

    return ObjectiveAgentUphillAnswerConsumptionTraceMatrixValidation(
        version=OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_TRACE_MATRIX_VERSION,
        is_valid=not blocking_flags,
        report_id=report.report_id,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )