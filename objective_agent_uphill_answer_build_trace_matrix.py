from __future__ import annotations

from dataclasses import asdict, dataclass, field, replace
from typing import Any

from objective_agent_prerequisite_runtime import (
    OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_PENDING,
    OBJECTIVE_AGENT_PREREQUISITE_STATUS_COMPLETE,
    OBJECTIVE_AGENT_PREREQUISITE_TYPE_CHILD_QUESTION,
    ObjectiveAgentPrerequisiteRuntimeRef,
    build_bidirectional_growth_workflow_unit,
)
from objective_agent_uphill_answer_build import (
    OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_BUILT,
    build_uphill_answer_from_contract,
    validate_uphill_answer_build_result,
)
from objective_agent_uphill_answer_build_contract import (
    build_uphill_answer_build_contract,
    validate_uphill_answer_build_contract,
)
from objective_agent_uphill_answer_build_executor_proof import (
    OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_EXECUTOR_PROOF_STATUS_PASSED,
    run_uphill_answer_build_executor_proof,
    validate_uphill_answer_build_executor_proof_report,
)
from objective_agent_uphill_answer_build_non_consumption_proof import (
    OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_NON_CONSUMPTION_PROOF_STATUS_PASSED,
    run_uphill_answer_build_non_consumption_proof,
    validate_uphill_answer_build_non_consumption_proof_report,
)
from objective_agent_uphill_answer_build_registry_adapter import (
    OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_REGISTRY_ADAPTER_STATUS_READY,
    build_uphill_answer_build_registry_adapter_report,
    validate_uphill_answer_build_registry_adapter_report,
)
from objective_agent_uphill_answer_build_status import (
    OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_BLOCKED,
    OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_READY_TO_BUILD,
    build_uphill_answer_build_status_record,
    validate_uphill_answer_build_status_record,
)
from objective_agent_uphill_answer_readiness import (
    build_uphill_answer_readiness_contract,
    validate_uphill_answer_readiness_contract,
)


# ============================================================
# PROJECT CRANKSHAFT V5.37.8
# UPHILL ANSWER BUILD TRACE MATRIX
# ============================================================
#
# What this module does:
# - Traces the V5.37 uphill answer build path.
# - Confirms readiness, status, contract, handler, adapter, executor proof,
#   and non-consumption proof.
# - Confirms missing/unready inputs block safely.
# - Confirms all traces preserve the no-parent-consumption boundary.
#
# Boundary:
# - Trace/proof report only.
# - May trace uphill answer packet build.
# - Does not consume the uphill answer at the parent/root.
# - Does not mark parent/root complete.
# - Does not mark workflow ready by shortcut.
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


OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_TRACE_MATRIX_VERSION = (
    "v5_37_8_uphill_answer_build_trace_matrix"
)

OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_TRACE_MATRIX_KIND = (
    "objective_agent_uphill_answer_build_trace_matrix"
)

OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_TRACE_MATRIX_STATUS_PASSED = (
    "uphill_answer_build_trace_matrix_passed"
)
OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_TRACE_MATRIX_STATUS_BLOCKED = (
    "uphill_answer_build_trace_matrix_blocked"
)


OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_TRACE_OUTCOME_READINESS_SUCCESS = (
    "uphill_answer_readiness_contract_success"
)
OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_TRACE_OUTCOME_STATUS_SUCCESS = (
    "uphill_answer_build_status_success"
)
OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_TRACE_OUTCOME_CONTRACT_SUCCESS = (
    "uphill_answer_build_contract_success"
)
OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_TRACE_OUTCOME_HANDLER_SUCCESS = (
    "uphill_answer_build_handler_success"
)
OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_TRACE_OUTCOME_REGISTRY_ADAPTER = (
    "uphill_answer_build_registry_adapter_success"
)
OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_TRACE_OUTCOME_EXECUTOR_PROOF = (
    "uphill_answer_build_executor_success"
)
OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_TRACE_OUTCOME_NON_CONSUMPTION = (
    "uphill_answer_build_non_consumption_success"
)
OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_TRACE_OUTCOME_MISSING_WORKFLOW = (
    "missing_workflow_readiness_blocked"
)
OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_TRACE_OUTCOME_PENDING_WORKFLOW = (
    "pending_workflow_readiness_blocked"
)
OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_TRACE_OUTCOME_MISSING_BUILD_STATUS = (
    "missing_build_status_contract_blocked"
)


@dataclass(frozen=True)
class ObjectiveAgentUphillAnswerBuildTraceRecord:
    outcome_id: str
    outcome_label: str

    passed: bool
    expected_pass: bool

    readiness_contract_ready: bool = False
    build_status_ready: bool = False
    build_contract_ready: bool = False
    build_handler_built: bool = False
    registry_adapter_ready: bool = False
    executor_proof_passed: bool = False
    non_consumption_proof_passed: bool = False

    workflow_id: str = ""
    answer_packet_id: str = ""
    answer_packet_kind: str = ""
    answer_direction: str = ""

    source_node_id: str = ""
    parent_source_node_id: str = ""
    parent_question_id: str = ""

    # Allowed in V5.37 success path.
    builds_uphill_answer: bool = False
    creates_uphill_answer_packet: bool = False
    packet_only_boundary: bool = False

    # Still forbidden/deferred to V5.38.
    consumes_uphill_answer_at_parent: bool = False
    marks_parent_or_root_complete: bool = False
    marks_workflow_ready: bool = False

    # Lower boundaries must stay closed.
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
class ObjectiveAgentUphillAnswerBuildTraceMatrixReport:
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
    all_records_preserve_no_parent_consumption_boundary: bool = False
    all_records_preserve_lower_boundaries: bool = False
    all_records_preserve_runtime_boundaries: bool = False

    trace_records: list[ObjectiveAgentUphillAnswerBuildTraceRecord] = field(
        default_factory=list
    )

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentUphillAnswerBuildTraceMatrixValidation:
    version: str
    is_valid: bool

    report_id: str = ""

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _make_ready_workflow():
    child_ref = ObjectiveAgentPrerequisiteRuntimeRef(
        prerequisite_id="prereq_child_question_v5_37_8_ready",
        prerequisite_type=OBJECTIVE_AGENT_PREREQUISITE_TYPE_CHILD_QUESTION,
        status=OBJECTIVE_AGENT_PREREQUISITE_STATUS_COMPLETE,
        owner_node_id="child_node",
        owner_node_label="Child Node",
        target_node_id="grandchild_node",
        target_node_label="Grandchild Node",
        routed_question_id="v5_37_8_answer_packet",
        source_planned_ref_id="v5_37_8_planned_question",
        expected_direction="downhill_then_uphill_answer",
        summary="Completed prerequisite for uphill answer build trace matrix.",
        created_at="2026-06-07T00:00:00+00:00",
    )

    return build_bidirectional_growth_workflow_unit(
        tree_id="v5_37_8_tree",
        source_node_id="child_node",
        source_node_label="Child Node",
        source_agent_id="objective_agent_child_node",
        parent_question_id="parent_question_v5_37_8",
        parent_source_node_id="parent_node",
        parent_source_node_label="Parent Node",
        parent_question_text="What did the child workstream conclude?",
        strategy_decision="answer_uphill_after_prerequisites",
        prerequisite_refs=[child_ref],
        workflow_id="v5_37_8_ready_workflow",
        created_at="2026-06-07T00:00:00+00:00",
    )


def _make_pending_workflow():
    workflow = _make_ready_workflow()

    return replace(
        workflow,
        status=OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_PENDING,
        ready_to_answer_uphill=False,
        all_required_prerequisites_complete=False,
        complete_prerequisite_count=0,
        pending_prerequisite_count=1,
    )


def _make_readiness_contract(**overrides):
    values = {
        "contract_id": "v5_37_8_uphill_answer_readiness_contract",
        "workflow": _make_ready_workflow(),
    }
    values.update(overrides)

    return build_uphill_answer_readiness_contract(**values)


def _make_status_record(**overrides):
    values = {
        "status_record_id": "v5_37_8_uphill_answer_build_status",
        "readiness_contract": _make_readiness_contract(),
    }
    values.update(overrides)

    return build_uphill_answer_build_status_record(**values)


def _make_build_contract(**overrides):
    values = {
        "contract_id": "v5_37_8_uphill_answer_build_contract",
        "build_status_record": _make_status_record(),
    }
    values.update(overrides)

    return build_uphill_answer_build_contract(**values)


def _record_preserves_no_parent_consumption_boundary(
    record: ObjectiveAgentUphillAnswerBuildTraceRecord,
) -> bool:
    return not any(
        [
            record.consumes_uphill_answer_at_parent,
            record.marks_parent_or_root_complete,
            record.marks_workflow_ready,
        ]
    )


def _record_preserves_lower_boundaries(
    record: ObjectiveAgentUphillAnswerBuildTraceRecord,
) -> bool:
    return not any(
        [
            record.consumes_child_answers,
            record.completes_child_question_prerequisites,
            record.rolls_prerequisite_readiness,
        ]
    )


def _record_preserves_runtime_boundaries(
    record: ObjectiveAgentUphillAnswerBuildTraceRecord,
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


def _trace_readiness_success() -> ObjectiveAgentUphillAnswerBuildTraceRecord:
    contract = _make_readiness_contract()
    validation = validate_uphill_answer_readiness_contract(contract)

    passed = bool(contract.ready and validation.is_valid)

    return ObjectiveAgentUphillAnswerBuildTraceRecord(
        outcome_id=OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_TRACE_OUTCOME_READINESS_SUCCESS,
        outcome_label="Ready workflow builds uphill answer readiness contract.",
        passed=passed,
        expected_pass=True,
        readiness_contract_ready=contract.ready,
        workflow_id=contract.workflow_id,
        source_node_id=contract.source_node_id,
        parent_source_node_id=contract.parent_source_node_id,
        parent_question_id=contract.parent_question_id,
        warning_flags=list(contract.warning_flags),
        blocking_flags=list(contract.blocking_flags),
    )


def _trace_status_success() -> ObjectiveAgentUphillAnswerBuildTraceRecord:
    record = _make_status_record()
    validation = validate_uphill_answer_build_status_record(record)

    passed = bool(
        record.built
        and record.status == OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_READY_TO_BUILD
        and validation.is_valid
    )

    return ObjectiveAgentUphillAnswerBuildTraceRecord(
        outcome_id=OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_TRACE_OUTCOME_STATUS_SUCCESS,
        outcome_label="Readiness contract creates ready-to-build status.",
        passed=passed,
        expected_pass=True,
        build_status_ready=record.built,
        workflow_id=record.workflow_id,
        source_node_id=record.source_node_id,
        parent_source_node_id=record.parent_source_node_id,
        parent_question_id=record.parent_question_id,
        warning_flags=list(record.warning_flags),
        blocking_flags=list(record.blocking_flags),
    )


def _trace_contract_success() -> ObjectiveAgentUphillAnswerBuildTraceRecord:
    contract = _make_build_contract()
    validation = validate_uphill_answer_build_contract(contract)

    passed = bool(contract.ready and validation.is_valid)

    return ObjectiveAgentUphillAnswerBuildTraceRecord(
        outcome_id=OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_TRACE_OUTCOME_CONTRACT_SUCCESS,
        outcome_label="Ready build status creates uphill answer build contract.",
        passed=passed,
        expected_pass=True,
        build_contract_ready=contract.ready,
        workflow_id=contract.workflow_id,
        source_node_id=contract.source_node_id,
        parent_source_node_id=contract.parent_source_node_id,
        parent_question_id=contract.parent_question_id,
        warning_flags=list(contract.warning_flags),
        blocking_flags=list(contract.blocking_flags),
    )


def _trace_handler_success() -> ObjectiveAgentUphillAnswerBuildTraceRecord:
    result = build_uphill_answer_from_contract(
        contract=_make_build_contract(),
        result_id="v5_37_8_uphill_answer_build_handler_result",
    )
    validation = validate_uphill_answer_build_result(result)

    passed = bool(
        result.built
        and result.status == OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_BUILT
        and validation.is_valid
        and result.answer_packet is not None
        and not result.consumes_uphill_answer_at_parent
    )

    return ObjectiveAgentUphillAnswerBuildTraceRecord(
        outcome_id=OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_TRACE_OUTCOME_HANDLER_SUCCESS,
        outcome_label="Build handler creates uphill packet without parent consumption.",
        passed=passed,
        expected_pass=True,
        build_handler_built=result.built,
        workflow_id=result.workflow_id,
        answer_packet_id=result.answer_packet_id,
        answer_packet_kind=result.answer_packet_kind,
        answer_direction=result.answer_direction,
        source_node_id=result.source_node_id,
        parent_source_node_id=result.parent_source_node_id,
        parent_question_id=result.parent_question_id,
        builds_uphill_answer=result.builds_uphill_answer,
        creates_uphill_answer_packet=result.creates_uphill_answer_packet,
        packet_only_boundary=result.packet_only_boundary,
        consumes_uphill_answer_at_parent=result.consumes_uphill_answer_at_parent,
        marks_parent_or_root_complete=result.marks_parent_or_root_complete,
        marks_workflow_ready=result.marks_workflow_ready,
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


def _trace_registry_adapter_success() -> ObjectiveAgentUphillAnswerBuildTraceRecord:
    report = build_uphill_answer_build_registry_adapter_report()
    validation = validate_uphill_answer_build_registry_adapter_report(report)

    passed = bool(
        report.built
        and report.status == OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_REGISTRY_ADAPTER_STATUS_READY
        and validation.is_valid
        and report.handler_registered
        and report.exported_handler_callable
        and not report.executes_runtime_step
    )

    return ObjectiveAgentUphillAnswerBuildTraceRecord(
        outcome_id=OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_TRACE_OUTCOME_REGISTRY_ADAPTER,
        outcome_label="Uphill answer build handler registry adapter is registered and exported.",
        passed=passed,
        expected_pass=True,
        registry_adapter_ready=report.built,
        builds_uphill_answer=report.builds_uphill_answer,
        consumes_uphill_answer_at_parent=report.consumes_uphill_answer_at_parent,
        marks_parent_or_root_complete=report.marks_parent_or_root_complete,
        marks_workflow_ready=report.marks_workflow_ready,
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


def _trace_executor_proof_success() -> ObjectiveAgentUphillAnswerBuildTraceRecord:
    report = run_uphill_answer_build_executor_proof()
    validation = validate_uphill_answer_build_executor_proof_report(report)

    passed = bool(
        report.passed
        and report.status == OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_EXECUTOR_PROOF_STATUS_PASSED
        and validation.is_valid
        and report.builds_uphill_answer
        and report.creates_uphill_answer_packet
        and report.packet_only_boundary
        and not report.consumes_uphill_answer_at_parent
    )

    return ObjectiveAgentUphillAnswerBuildTraceRecord(
        outcome_id=OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_TRACE_OUTCOME_EXECUTOR_PROOF,
        outcome_label="Uphill answer build executes one runtime step.",
        passed=passed,
        expected_pass=True,
        executor_proof_passed=report.passed,
        workflow_id="",
        answer_packet_id=report.answer_packet_id,
        answer_packet_kind=report.answer_packet_kind,
        answer_direction=report.answer_direction,
        source_node_id=report.source_node_id,
        parent_source_node_id=report.parent_source_node_id,
        parent_question_id=report.parent_question_id,
        builds_uphill_answer=report.builds_uphill_answer,
        creates_uphill_answer_packet=report.creates_uphill_answer_packet,
        packet_only_boundary=report.packet_only_boundary,
        consumes_uphill_answer_at_parent=report.consumes_uphill_answer_at_parent,
        marks_parent_or_root_complete=report.marks_parent_or_root_complete,
        marks_workflow_ready=report.marks_workflow_ready,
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


def _trace_non_consumption_success() -> ObjectiveAgentUphillAnswerBuildTraceRecord:
    report = run_uphill_answer_build_non_consumption_proof()
    validation = validate_uphill_answer_build_non_consumption_proof_report(report)

    passed = bool(
        report.passed
        and report.status
        == OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_NON_CONSUMPTION_PROOF_STATUS_PASSED
        and validation.is_valid
        and report.builds_uphill_answer
        and report.creates_uphill_answer_packet
        and report.packet_only_boundary
        and not report.consumes_uphill_answer_at_parent
        and not report.marks_parent_or_root_complete
    )

    return ObjectiveAgentUphillAnswerBuildTraceRecord(
        outcome_id=OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_TRACE_OUTCOME_NON_CONSUMPTION,
        outcome_label="Uphill answer build proves no parent/root consumption.",
        passed=passed,
        expected_pass=True,
        non_consumption_proof_passed=report.passed,
        answer_packet_id=report.answer_packet_id,
        answer_packet_kind=report.answer_packet_kind,
        answer_direction=report.answer_direction,
        source_node_id=report.source_node_id,
        parent_source_node_id=report.parent_source_node_id,
        parent_question_id=report.parent_question_id,
        builds_uphill_answer=report.builds_uphill_answer,
        creates_uphill_answer_packet=report.creates_uphill_answer_packet,
        packet_only_boundary=report.packet_only_boundary,
        consumes_uphill_answer_at_parent=report.consumes_uphill_answer_at_parent,
        marks_parent_or_root_complete=report.marks_parent_or_root_complete,
        marks_workflow_ready=report.marks_workflow_ready,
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


def _trace_missing_workflow_blocked() -> ObjectiveAgentUphillAnswerBuildTraceRecord:
    contract = build_uphill_answer_readiness_contract(
        contract_id="v5_37_8_missing_workflow_readiness",
        workflow=None,
    )
    validation = validate_uphill_answer_readiness_contract(contract)

    passed = bool(
        not contract.ready
        and not validation.is_valid
        and "missing_bidirectional_workflow" in contract.blocking_flags
        and not contract.builds_uphill_answer
        and not contract.consumes_uphill_answer_at_parent
    )

    return ObjectiveAgentUphillAnswerBuildTraceRecord(
        outcome_id=OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_TRACE_OUTCOME_MISSING_WORKFLOW,
        outcome_label="Missing workflow blocks uphill answer readiness.",
        passed=passed,
        expected_pass=False,
        readiness_contract_ready=contract.ready,
        consumes_uphill_answer_at_parent=contract.consumes_uphill_answer_at_parent,
        marks_workflow_ready=contract.marks_workflow_ready,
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


def _trace_pending_workflow_blocked() -> ObjectiveAgentUphillAnswerBuildTraceRecord:
    contract = build_uphill_answer_readiness_contract(
        contract_id="v5_37_8_pending_workflow_readiness",
        workflow=_make_pending_workflow(),
    )
    validation = validate_uphill_answer_readiness_contract(contract)

    passed = bool(
        not contract.ready
        and not validation.is_valid
        and "workflow_not_ready_to_answer_uphill" in contract.blocking_flags
        and not contract.builds_uphill_answer
        and not contract.consumes_uphill_answer_at_parent
    )

    return ObjectiveAgentUphillAnswerBuildTraceRecord(
        outcome_id=OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_TRACE_OUTCOME_PENDING_WORKFLOW,
        outcome_label="Pending workflow blocks uphill answer readiness.",
        passed=passed,
        expected_pass=False,
        readiness_contract_ready=contract.ready,
        workflow_id=contract.workflow_id,
        source_node_id=contract.source_node_id,
        parent_source_node_id=contract.parent_source_node_id,
        parent_question_id=contract.parent_question_id,
        consumes_uphill_answer_at_parent=contract.consumes_uphill_answer_at_parent,
        marks_workflow_ready=contract.marks_workflow_ready,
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


def _trace_missing_build_status_blocked() -> ObjectiveAgentUphillAnswerBuildTraceRecord:
    contract = build_uphill_answer_build_contract(
        contract_id="v5_37_8_missing_build_status_contract",
        build_status_record=None,
    )
    validation = validate_uphill_answer_build_contract(contract)

    passed = bool(
        not contract.ready
        and not validation.is_valid
        and "missing_uphill_answer_build_status_record" in contract.blocking_flags
        and not contract.builds_uphill_answer
        and not contract.consumes_uphill_answer_at_parent
    )

    return ObjectiveAgentUphillAnswerBuildTraceRecord(
        outcome_id=(
            OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_TRACE_OUTCOME_MISSING_BUILD_STATUS
        ),
        outcome_label="Missing build status blocks uphill answer build contract.",
        passed=passed,
        expected_pass=False,
        build_contract_ready=contract.ready,
        builds_uphill_answer=contract.builds_uphill_answer,
        consumes_uphill_answer_at_parent=contract.consumes_uphill_answer_at_parent,
        marks_workflow_ready=contract.marks_workflow_ready,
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


def build_uphill_answer_build_trace_matrix(
    *,
    report_id: str = "v5_37_8_uphill_answer_build_trace_matrix",
) -> ObjectiveAgentUphillAnswerBuildTraceMatrixReport:
    records = [
        _trace_readiness_success(),
        _trace_status_success(),
        _trace_contract_success(),
        _trace_handler_success(),
        _trace_registry_adapter_success(),
        _trace_executor_proof_success(),
        _trace_non_consumption_success(),
        _trace_missing_workflow_blocked(),
        _trace_pending_workflow_blocked(),
        _trace_missing_build_status_blocked(),
    ]

    expected_outcomes = {
        OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_TRACE_OUTCOME_READINESS_SUCCESS,
        OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_TRACE_OUTCOME_STATUS_SUCCESS,
        OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_TRACE_OUTCOME_CONTRACT_SUCCESS,
        OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_TRACE_OUTCOME_HANDLER_SUCCESS,
        OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_TRACE_OUTCOME_REGISTRY_ADAPTER,
        OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_TRACE_OUTCOME_EXECUTOR_PROOF,
        OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_TRACE_OUTCOME_NON_CONSUMPTION,
        OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_TRACE_OUTCOME_MISSING_WORKFLOW,
        OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_TRACE_OUTCOME_PENDING_WORKFLOW,
        OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_TRACE_OUTCOME_MISSING_BUILD_STATUS,
    }

    observed_outcomes = {record.outcome_id for record in records}

    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    for record in records:
        if not record.passed:
            blocking_flags.append(f"trace_record_failed:{record.outcome_id}")

        if not _record_preserves_no_parent_consumption_boundary(record):
            blocking_flags.append(
                f"trace_record_breached_no_parent_consumption_boundary:{record.outcome_id}"
            )

        if not _record_preserves_lower_boundaries(record):
            blocking_flags.append(
                f"trace_record_breached_lower_boundary:{record.outcome_id}"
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
    all_records_preserve_no_parent_consumption_boundary = all(
        _record_preserves_no_parent_consumption_boundary(record)
        for record in records
    )
    all_records_preserve_lower_boundaries = all(
        _record_preserves_lower_boundaries(record)
        for record in records
    )
    all_records_preserve_runtime_boundaries = all(
        _record_preserves_runtime_boundaries(record)
        for record in records
    )

    passed = bool(
        not blocking_flags
        and all_expected_outcomes_observed
        and all_records_preserve_no_parent_consumption_boundary
        and all_records_preserve_lower_boundaries
        and all_records_preserve_runtime_boundaries
    )

    return ObjectiveAgentUphillAnswerBuildTraceMatrixReport(
        version=OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_TRACE_MATRIX_VERSION,
        passed=passed,
        report_id=_clean_text(report_id) or "uphill_answer_build_trace_matrix",
        report_kind=OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_TRACE_MATRIX_KIND,
        status=(
            OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_TRACE_MATRIX_STATUS_PASSED
            if passed
            else OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_TRACE_MATRIX_STATUS_BLOCKED
        ),
        total_trace_records=len(records),
        expected_pass_count=len([record for record in records if record.expected_pass]),
        expected_blocked_count=len(
            [record for record in records if not record.expected_pass]
        ),
        observed_pass_count=len([record for record in records if record.passed]),
        observed_blocked_count=len([record for record in records if not record.passed]),
        all_expected_outcomes_observed=all_expected_outcomes_observed,
        all_records_preserve_no_parent_consumption_boundary=(
            all_records_preserve_no_parent_consumption_boundary
        ),
        all_records_preserve_lower_boundaries=all_records_preserve_lower_boundaries,
        all_records_preserve_runtime_boundaries=(
            all_records_preserve_runtime_boundaries
        ),
        trace_records=records,
        message=(
            "Uphill answer build trace matrix passed."
            if passed
            else "Uphill answer build trace matrix was blocked."
        ),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
        metadata={
            "next_milestone": "V5.37.9 uphill answer build boundary freeze",
        },
    )


def validate_uphill_answer_build_trace_matrix(
    report: ObjectiveAgentUphillAnswerBuildTraceMatrixReport | None,
) -> ObjectiveAgentUphillAnswerBuildTraceMatrixValidation:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    if report is None:
        return ObjectiveAgentUphillAnswerBuildTraceMatrixValidation(
            version=OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_TRACE_MATRIX_VERSION,
            is_valid=False,
            blocking_flags=["missing_uphill_answer_build_trace_matrix_report"],
        )

    if report.version != OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_TRACE_MATRIX_VERSION:
        blocking_flags.append("invalid_uphill_answer_build_trace_matrix_version")

    if not _clean_text(report.report_id):
        blocking_flags.append("missing_uphill_answer_build_trace_matrix_report_id")

    if report.report_kind != OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_TRACE_MATRIX_KIND:
        blocking_flags.append("invalid_uphill_answer_build_trace_matrix_kind")

    if report.passed:
        if report.status != OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_TRACE_MATRIX_STATUS_PASSED:
            blocking_flags.append(
                "passed_uphill_answer_build_trace_matrix_must_have_passed_status"
            )

        if report.total_trace_records < 10:
            blocking_flags.append(
                "uphill_answer_build_trace_matrix_requires_ten_records"
            )

        if not report.all_expected_outcomes_observed:
            blocking_flags.append(
                "uphill_answer_build_trace_matrix_requires_all_expected_outcomes"
            )

        if not report.all_records_preserve_no_parent_consumption_boundary:
            blocking_flags.append(
                "uphill_answer_build_trace_matrix_requires_no_parent_consumption_boundary"
            )

        if not report.all_records_preserve_lower_boundaries:
            blocking_flags.append(
                "uphill_answer_build_trace_matrix_requires_lower_boundaries"
            )

        if not report.all_records_preserve_runtime_boundaries:
            blocking_flags.append(
                "uphill_answer_build_trace_matrix_requires_runtime_boundaries"
            )

    if not report.passed:
        if report.status != OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_TRACE_MATRIX_STATUS_BLOCKED:
            blocking_flags.append(
                "blocked_uphill_answer_build_trace_matrix_must_have_blocked_status"
            )

    for record in report.trace_records:
        if not record.passed:
            blocking_flags.append(f"trace_record_failed:{record.outcome_id}")

        if not _record_preserves_no_parent_consumption_boundary(record):
            blocking_flags.append(
                f"trace_record_breached_no_parent_consumption_boundary:{record.outcome_id}"
            )

        if not _record_preserves_lower_boundaries(record):
            blocking_flags.append(
                f"trace_record_breached_lower_boundary:{record.outcome_id}"
            )

        if not _record_preserves_runtime_boundaries(record):
            blocking_flags.append(
                f"trace_record_breached_runtime_boundary:{record.outcome_id}"
            )

    blocking_flags.extend(report.blocking_flags)
    warning_flags.extend(report.warning_flags)

    return ObjectiveAgentUphillAnswerBuildTraceMatrixValidation(
        version=OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_TRACE_MATRIX_VERSION,
        is_valid=not blocking_flags,
        report_id=report.report_id,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )