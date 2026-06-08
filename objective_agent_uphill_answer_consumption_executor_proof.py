from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any

from objective_agent_runtime_executor import (
    OBJECTIVE_AGENT_RUNTIME_EXECUTION_STATUS_EXECUTED,
    execute_planned_runtime_step,
    validate_runtime_step_execution_result,
)
from objective_agent_runtime_handler_registry import (
    export_executor_step_handler_map,
    validate_runtime_handler_registry,
)
from objective_agent_runtime_planner import (
    OBJECTIVE_AGENT_RUNTIME_PLAN_KIND,
    OBJECTIVE_AGENT_RUNTIME_PLAN_STATUS_PLANNED,
    OBJECTIVE_AGENT_RUNTIME_PLANNER_VERSION,
    ObjectiveAgentRuntimeStepPlan,
    validate_runtime_step_plan,
)
from objective_agent_runtime_step import (
    OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_PLANNED,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_UPHILL_ANSWER,
    make_objective_agent_runtime_step,
    make_runtime_step_boundary,
    make_runtime_step_expected_mutation,
)
from objective_agent_uphill_answer_build import (
    OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_HANDLER_VERSION,
    OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_BUILT,
    ObjectiveAgentUphillAnswerPacket,
)
from objective_agent_uphill_answer_build_contract import (
    OBJECTIVE_AGENT_UPHILL_ANSWER_PACKET_KIND,
)
from objective_agent_uphill_answer_consumption import (
    DEFAULT_UPHILL_ANSWER_CONSUMPTION_CONTRACT_HOLDER_KEY,
    DEFAULT_UPHILL_ANSWER_CONSUMPTION_RESULT_HOLDER_KEY,
    DEFAULT_UPHILL_ANSWER_PARENT_CONSUMPTION_RECORD_HOLDER_KEY,
    OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_HANDLER_ID,
    OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_STATUS_CONSUMED,
    validate_uphill_answer_consumption_result,
)
from objective_agent_uphill_answer_consumption_contract import (
    build_uphill_answer_consumption_contract,
)
from objective_agent_uphill_answer_consumption_readiness import (
    build_uphill_answer_consumption_readiness_contract,
)
from objective_agent_uphill_answer_consumption_registry_adapter import (
    OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_REGISTRY_ADAPTER_VERSION,
    make_uphill_answer_consumption_handler_registry,
)


# ============================================================
# PROJECT CRANKSHAFT V5.38.5
# UPHILL ANSWER CONSUMPTION EXECUTOR PROOF
# ============================================================
#
# What this module does:
# - Builds a smoke-safe V5.37 uphill answer packet fixture.
# - Builds V5.38.1 readiness and V5.38.2 consumption contract.
# - Registers the V5.38.3 consumption handler through V5.38.4.
# - Executes exactly one consume_uphill_answer runtime step through the executor.
# - Confirms a parent-consumption record is stored in the holder.
#
# Boundary:
# - One-step executor proof only.
# - May consume an uphill answer at the immediate parent boundary.
# - May create a parent-consumption record.
# - Does not mark parent/root complete.
# - Does not mark workflow ready by shortcut.
# - Does not build a new uphill answer.
# - Does not create a new uphill answer packet.
# - Does not consume child answers.
# - Does not complete child-question prerequisites.
# - Does not roll prerequisite readiness.
# - Does not mutate ObjectiveAgent registry/state.
# - Does not mutate workflow.
# - Does not mutate node metadata.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not mutate ObjectiveTree structure.
# - Does not scan runtime state.
# - Does not choose next step.
# - Does not run a runtime loop.
# - Does not recursively execute.
# - Does not call live Ollama/provider.
# - Does not route or control Artificial Judgment.
# - Does not enable organic growth.


OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_EXECUTOR_PROOF_VERSION = (
    "v5_38_5_uphill_answer_consumption_executor_proof"
)

OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_EXECUTOR_PROOF_KIND = (
    "objective_agent_uphill_answer_consumption_executor_proof"
)

OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_EXECUTOR_PROOF_STATUS_PASSED = (
    "uphill_answer_consumption_executor_proof_passed"
)
OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_EXECUTOR_PROOF_STATUS_BLOCKED = (
    "uphill_answer_consumption_executor_proof_blocked"
)


@dataclass(frozen=True)
class ObjectiveAgentUphillAnswerConsumptionExecutorProofReport:
    version: str
    passed: bool

    report_id: str
    report_kind: str
    status: str

    registry_valid: bool = False
    registry_adapter_version: str = ""
    handler_map_count: int = 0
    handler_map_contains_step: bool = False

    plan_valid: bool = False
    plan_id: str = ""
    selected_step_id: str = ""
    selected_step_type: str = ""

    execution_valid: bool = False
    execution_id: str = ""
    execution_status: str = ""
    executed_exactly_one_step: bool = False
    selected_step_executed: bool = False
    handler_id: str = ""
    result_ref: str = ""

    holder_has_consumption_contract: bool = False
    holder_has_consumption_result: bool = False
    holder_has_parent_consumption_record: bool = False

    consumption_result_valid: bool = False
    consumption_result_status: str = ""
    parent_consumption_record_id: str = ""
    parent_consumption_record_kind: str = ""

    source_packet_id: str = ""
    workflow_id: str = ""
    child_source_node_id: str = ""
    immediate_parent_node_id: str = ""
    parent_question_id: str = ""
    answer_direction: str = ""

    # V5.38.5 intended behavior.
    uses_runtime_executor: bool = True
    uses_registered_uphill_answer_consumption_handler: bool = True
    uses_exported_handler_map: bool = True
    proves_one_step_uphill_answer_consumption_execution: bool = True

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
class ObjectiveAgentUphillAnswerConsumptionExecutorProofValidation:
    version: str
    is_valid: bool

    report_id: str = ""

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _make_uphill_packet() -> ObjectiveAgentUphillAnswerPacket:
    return ObjectiveAgentUphillAnswerPacket(
        version=OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_HANDLER_VERSION,
        packet_id="v5_38_5_uphill_answer_packet",
        packet_kind=OBJECTIVE_AGENT_UPHILL_ANSWER_PACKET_KIND,
        build_status=OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_BUILT,
        workflow_id="v5_38_5_ready_workflow",
        tree_id="v5_38_5_tree",
        source_node_id="child_node",
        source_node_label="Child Node",
        source_agent_id="objective_agent_child_node",
        parent_question_id="parent_question_v5_38_5",
        parent_source_node_id="parent_node",
        parent_source_node_label="Parent Node",
        answer_direction="uphill",
        answer_summary="Child Node built an uphill answer for Parent Node.",
        answer_body="This is the V5.38.5 uphill answer packet body.",
        source_contract_id="v5_37_3_uphill_answer_build_contract",
        source_build_status_record_id="v5_37_2_uphill_answer_build_status",
        provenance={
            "packet_only_boundary": True,
            "parent_consumption_deferred": True,
        },
        is_packet_only=True,
        ready_for_parent_consumption=True,
        consumed_at_parent=False,
        parent_or_root_completed=False,
        workflow_ready_shortcut_used=False,
    )


def _make_consumption_contract():
    readiness = build_uphill_answer_consumption_readiness_contract(
        contract_id="v5_38_5_uphill_answer_consumption_readiness",
        uphill_answer_packet=_make_uphill_packet(),
    )

    return build_uphill_answer_consumption_contract(
        contract_id="v5_38_5_uphill_answer_consumption_contract",
        readiness_contract=readiness,
    )


def _make_runtime_step():
    return make_objective_agent_runtime_step(
        step_id="v5_38_5_uphill_answer_consumption_step",
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_UPHILL_ANSWER,
        title="Consume uphill answer at immediate parent",
        rationale=(
            "Execute the registered uphill answer consumption handler through "
            "the one-step runtime executor."
        ),
        status=OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_PLANNED,
        expected_mutation=make_runtime_step_expected_mutation(
            mutation_kind="uphill_answer_consumption_executor_proof",
            mutation_summary=(
                "Consume an uphill answer at the immediate parent boundary and "
                "store the parent-consumption record only."
            ),
            expected_workflow_change="no workflow mutation",
            expected_result_ref=DEFAULT_UPHILL_ANSWER_CONSUMPTION_RESULT_HOLDER_KEY,
            expected_completion_signal="uphill_answer_consumed_at_immediate_parent",
        ),
        boundary=make_runtime_step_boundary(),
        eligible=True,
        eligibility_reason="Uphill answer consumption contract is available.",
        priority=10,
        stop_behavior="pause_after_step",
        pause_after_step=True,
        created_at="2026-06-07T00:00:00+00:00",
    )


def _make_runtime_plan(step):
    return ObjectiveAgentRuntimeStepPlan(
        version=OBJECTIVE_AGENT_RUNTIME_PLANNER_VERSION,
        planned=True,
        plan_id="v5_38_5_uphill_answer_consumption_plan",
        plan_kind=OBJECTIVE_AGENT_RUNTIME_PLAN_KIND,
        status=OBJECTIVE_AGENT_RUNTIME_PLAN_STATUS_PLANNED,
        scan_id="v5_38_5_manual_uphill_answer_consumption_scan",
        scanner_version="manual_v5_38_5_executor_proof",
        selected_step=step,
        selected_step_id=step.step_id,
        selected_step_type=step.step_type,
        selected_step_priority=step.priority,
        candidate_step_count=1,
        eligible_step_count=1,
        skipped_step_count=0,
        selection_rationale=(
            "Manual proof plan selects exactly one uphill answer consumption step."
        ),
        message="Uphill answer consumption executor proof plan selected one step.",
        scans_runtime_state=False,
        chooses_next_step=True,
        executes_step=False,
        runs_loop=False,
        consumes_child_answers=False,
        completes_child_question_prerequisites=False,
        rolls_prerequisite_readiness=False,
        builds_uphill_answers=False,
        consumes_uphill_answers=False,
        creates_runtime_tasks=False,
        mutates_runtime_topology=False,
        mutates_objective_tree_structure=False,
        recursive_execution_started=False,
        calls_live_provider=False,
        judgment_control_enabled=False,
    )


def run_uphill_answer_consumption_executor_proof(
    *,
    report_id: str = "v5_38_5_uphill_answer_consumption_executor_proof",
) -> ObjectiveAgentUphillAnswerConsumptionExecutorProofReport:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    holder: dict[str, Any] = {
        DEFAULT_UPHILL_ANSWER_CONSUMPTION_CONTRACT_HOLDER_KEY: (
            _make_consumption_contract()
        ),
    }

    registry = make_uphill_answer_consumption_handler_registry(holder=holder)
    registry_blockers = validate_runtime_handler_registry(registry)

    blocking_flags.extend(
        f"runtime_handler_registry:{flag}"
        for flag in registry_blockers
    )

    handler_map = export_executor_step_handler_map(registry=registry)

    step = _make_runtime_step()
    plan = _make_runtime_plan(step)

    plan_blockers = validate_runtime_step_plan(plan)
    blocking_flags.extend(
        f"runtime_step_plan:{flag}"
        for flag in plan_blockers
    )

    execution = execute_planned_runtime_step(
        plan=plan,
        step_handlers=handler_map,
        execution_id="v5_38_5_uphill_answer_consumption_execution",
    )

    execution_blockers = validate_runtime_step_execution_result(execution)
    blocking_flags.extend(
        f"runtime_step_execution:{flag}"
        for flag in execution_blockers
    )

    result = holder.get(DEFAULT_UPHILL_ANSWER_CONSUMPTION_RESULT_HOLDER_KEY)
    record = holder.get(DEFAULT_UPHILL_ANSWER_PARENT_CONSUMPTION_RECORD_HOLDER_KEY)

    result_validation = validate_uphill_answer_consumption_result(result)

    warning_flags.extend(
        f"uphill_answer_consumption_result:{flag}"
        for flag in result_validation.warning_flags
    )
    blocking_flags.extend(
        f"uphill_answer_consumption_result:{flag}"
        for flag in result_validation.blocking_flags
    )

    if result is None:
        blocking_flags.append("missing_uphill_answer_consumption_result_after_execution")

    if record is None:
        blocking_flags.append(
            "missing_uphill_answer_parent_consumption_record_after_execution"
        )

    handler_result = execution.handler_result

    if execution.status != OBJECTIVE_AGENT_RUNTIME_EXECUTION_STATUS_EXECUTED:
        blocking_flags.append("uphill_answer_consumption_step_not_executed")

    if not execution.executes_exactly_one_step:
        blocking_flags.append(
            "uphill_answer_consumption_must_execute_exactly_one_step"
        )

    if not execution.selected_step_executed:
        blocking_flags.append("uphill_answer_consumption_selected_step_not_executed")

    if execution.handler_id != OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_HANDLER_ID:
        blocking_flags.append("unexpected_uphill_answer_consumption_handler_id")

    if handler_result is None:
        blocking_flags.append("missing_handler_result_after_execution")
    else:
        if not handler_result.succeeded:
            blocking_flags.append(
                "uphill_answer_consumption_handler_result_not_succeeded"
            )

        if handler_result.mutated_agent_registry:
            blocking_flags.append(
                "uphill_answer_consumption_may_not_mutate_agent_registry"
            )

        if handler_result.mutated_workflow:
            blocking_flags.append("uphill_answer_consumption_may_not_mutate_workflow")

        if handler_result.mutated_node_metadata:
            blocking_flags.append(
                "uphill_answer_consumption_may_not_mutate_node_metadata"
            )

        if handler_result.created_runtime_tasks:
            blocking_flags.append(
                "uphill_answer_consumption_may_not_create_runtime_tasks"
            )

        if handler_result.mutated_runtime_topology:
            blocking_flags.append(
                "uphill_answer_consumption_may_not_mutate_runtime_topology"
            )

        if handler_result.mutated_objective_tree_structure:
            blocking_flags.append(
                "uphill_answer_consumption_may_not_mutate_objective_tree"
            )

        if handler_result.called_live_provider:
            blocking_flags.append("uphill_answer_consumption_may_not_call_provider")

        if handler_result.routed_or_controlled_judgment:
            blocking_flags.append("uphill_answer_consumption_may_not_route_judgment")

    if result is not None:
        if result.status != OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_STATUS_CONSUMED:
            blocking_flags.append("uphill_answer_consumption_result_not_consumed")

        if not result.consumed:
            blocking_flags.append("uphill_answer_consumption_result_consumed_false")

        if not result.consumes_uphill_answer_at_parent:
            blocking_flags.append(
                "uphill_answer_consumption_result_must_consume_at_parent"
            )

        if not result.creates_parent_consumption_record:
            blocking_flags.append(
                "uphill_answer_consumption_result_must_create_parent_record"
            )

        if not result.immediate_parent_consumption_boundary:
            blocking_flags.append(
                "uphill_answer_consumption_result_must_be_immediate_parent_boundary"
            )

        if result.marks_parent_or_root_complete:
            blocking_flags.append(
                "uphill_answer_consumption_may_not_complete_parent_or_root"
            )

        if result.marks_workflow_ready:
            blocking_flags.append("uphill_answer_consumption_may_not_mark_workflow_ready")

        if result.builds_uphill_answer:
            blocking_flags.append("uphill_answer_consumption_may_not_build_uphill")

        if result.creates_uphill_answer_packet:
            blocking_flags.append(
                "uphill_answer_consumption_may_not_create_uphill_packet"
            )

        if result.mutates_workflow:
            blocking_flags.append(
                "uphill_answer_consumption_result_may_not_mutate_workflow"
            )

    passed = bool(
        not blocking_flags
        and not registry_blockers
        and not plan_blockers
        and not execution_blockers
        and execution.executed
        and execution.status == OBJECTIVE_AGENT_RUNTIME_EXECUTION_STATUS_EXECUTED
        and execution.executes_exactly_one_step
        and execution.selected_step_executed
        and result_validation.is_valid
        and result is not None
        and result.consumed
        and record is not None
    )

    return ObjectiveAgentUphillAnswerConsumptionExecutorProofReport(
        version=OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_EXECUTOR_PROOF_VERSION,
        passed=passed,
        report_id=report_id,
        report_kind=OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_EXECUTOR_PROOF_KIND,
        status=(
            OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_EXECUTOR_PROOF_STATUS_PASSED
            if passed
            else OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_EXECUTOR_PROOF_STATUS_BLOCKED
        ),
        registry_valid=not registry_blockers,
        registry_adapter_version=OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_REGISTRY_ADAPTER_VERSION,
        handler_map_count=len(handler_map),
        handler_map_contains_step=(
            OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_UPHILL_ANSWER in handler_map
        ),
        plan_valid=not plan_blockers,
        plan_id=plan.plan_id,
        selected_step_id=plan.selected_step_id,
        selected_step_type=plan.selected_step_type,
        execution_valid=not execution_blockers,
        execution_id=execution.execution_id,
        execution_status=execution.status,
        executed_exactly_one_step=execution.executes_exactly_one_step,
        selected_step_executed=execution.selected_step_executed,
        handler_id=execution.handler_id,
        result_ref=execution.result_ref,
        holder_has_consumption_contract=(
            DEFAULT_UPHILL_ANSWER_CONSUMPTION_CONTRACT_HOLDER_KEY in holder
        ),
        holder_has_consumption_result=(
            DEFAULT_UPHILL_ANSWER_CONSUMPTION_RESULT_HOLDER_KEY in holder
        ),
        holder_has_parent_consumption_record=(
            DEFAULT_UPHILL_ANSWER_PARENT_CONSUMPTION_RECORD_HOLDER_KEY in holder
        ),
        consumption_result_valid=result_validation.is_valid,
        consumption_result_status=(
            getattr(result, "status", "") if result is not None else ""
        ),
        parent_consumption_record_id=(
            getattr(result, "parent_consumption_record_id", "")
            if result is not None
            else ""
        ),
        parent_consumption_record_kind=(
            getattr(result, "parent_consumption_record_kind", "")
            if result is not None
            else ""
        ),
        source_packet_id=getattr(result, "source_packet_id", "") if result else "",
        workflow_id=getattr(result, "workflow_id", "") if result else "",
        child_source_node_id=(
            getattr(result, "child_source_node_id", "") if result else ""
        ),
        immediate_parent_node_id=(
            getattr(result, "immediate_parent_node_id", "") if result else ""
        ),
        parent_question_id=getattr(result, "parent_question_id", "") if result else "",
        answer_direction=getattr(result, "answer_direction", "") if result else "",
        uses_runtime_executor=True,
        uses_registered_uphill_answer_consumption_handler=True,
        uses_exported_handler_map=True,
        proves_one_step_uphill_answer_consumption_execution=True,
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
            "Uphill answer consumption executed exactly one runtime step and "
            "created a parent-consumption record."
            if passed
            else "Uphill answer consumption executor proof was blocked."
        ),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
        metadata={
            "next_milestone": (
                "V5.38.6 uphill answer consumption non-completion proof"
            ),
        },
    )


def validate_uphill_answer_consumption_executor_proof_report(
    report: ObjectiveAgentUphillAnswerConsumptionExecutorProofReport | None,
) -> ObjectiveAgentUphillAnswerConsumptionExecutorProofValidation:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    if report is None:
        return ObjectiveAgentUphillAnswerConsumptionExecutorProofValidation(
            version=OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_EXECUTOR_PROOF_VERSION,
            is_valid=False,
            blocking_flags=["missing_uphill_answer_consumption_executor_proof_report"],
        )

    if report.version != OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_EXECUTOR_PROOF_VERSION:
        blocking_flags.append(
            "invalid_uphill_answer_consumption_executor_proof_version"
        )

    if not report.report_id:
        blocking_flags.append(
            "missing_uphill_answer_consumption_executor_proof_report_id"
        )

    if report.report_kind != OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_EXECUTOR_PROOF_KIND:
        blocking_flags.append("invalid_uphill_answer_consumption_executor_proof_kind")

    if report.passed:
        if report.status != OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_EXECUTOR_PROOF_STATUS_PASSED:
            blocking_flags.append(
                "passed_uphill_answer_consumption_executor_proof_must_have_passed_status"
            )

        if not report.registry_valid:
            blocking_flags.append(
                "passed_uphill_answer_consumption_executor_requires_registry"
            )

        if not report.plan_valid:
            blocking_flags.append(
                "passed_uphill_answer_consumption_executor_requires_plan"
            )

        if not report.execution_valid:
            blocking_flags.append(
                "passed_uphill_answer_consumption_executor_requires_execution"
            )

        if not report.executed_exactly_one_step:
            blocking_flags.append(
                "passed_uphill_answer_consumption_executor_requires_one_step"
            )

        if not report.holder_has_consumption_result:
            blocking_flags.append(
                "passed_uphill_answer_consumption_executor_requires_result"
            )

        if not report.holder_has_parent_consumption_record:
            blocking_flags.append(
                "passed_uphill_answer_consumption_executor_requires_record"
            )

        if not report.consumption_result_valid:
            blocking_flags.append(
                "passed_uphill_answer_consumption_executor_requires_valid_result"
            )

    if not report.passed:
        if report.status != OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_EXECUTOR_PROOF_STATUS_BLOCKED:
            blocking_flags.append(
                "blocked_uphill_answer_consumption_executor_proof_must_have_blocked_status"
            )

    required_true_flags = {
        "uses_runtime_executor": report.uses_runtime_executor,
        "uses_registered_uphill_answer_consumption_handler": (
            report.uses_registered_uphill_answer_consumption_handler
        ),
        "uses_exported_handler_map": report.uses_exported_handler_map,
        "proves_one_step_uphill_answer_consumption_execution": (
            report.proves_one_step_uphill_answer_consumption_execution
        ),
        "consumes_uphill_answer_at_parent": (
            report.consumes_uphill_answer_at_parent
        ),
        "creates_parent_consumption_record": report.creates_parent_consumption_record,
        "immediate_parent_consumption_boundary": (
            report.immediate_parent_consumption_boundary
        ),
    }

    for flag_name, flag_value in required_true_flags.items():
        if flag_value is not True:
            blocking_flags.append(
                f"uphill_answer_consumption_executor_proof_requires_{flag_name}"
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
        "mutates_objective_tree_structure": report.mutates_objective_tree_structure,
        "recursive_execution_started": report.recursive_execution_started,
        "calls_live_provider": report.calls_live_provider,
        "routes_or_controls_judgment": report.routes_or_controls_judgment,
        "organic_growth_enabled": report.organic_growth_enabled,
    }

    for flag_name, flag_value in forbidden_true_flags.items():
        if flag_value is True:
            blocking_flags.append(
                f"uphill_answer_consumption_executor_proof_may_not_{flag_name}"
            )

    blocking_flags.extend(report.blocking_flags)
    warning_flags.extend(report.warning_flags)

    return ObjectiveAgentUphillAnswerConsumptionExecutorProofValidation(
        version=OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_EXECUTOR_PROOF_VERSION,
        is_valid=not blocking_flags,
        report_id=report.report_id,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )