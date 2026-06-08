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
    make_objective_agent_runtime_step,
    make_runtime_step_boundary,
    make_runtime_step_expected_mutation,
)
from objective_agent_uphill_answer_build import (
    DEFAULT_UPHILL_ANSWER_BUILD_CONTRACT_HOLDER_KEY,
    DEFAULT_UPHILL_ANSWER_BUILD_RESULT_HOLDER_KEY,
    DEFAULT_UPHILL_ANSWER_PACKET_HOLDER_KEY,
    OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_HANDLER_ID,
    OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_BUILT,
    validate_uphill_answer_build_result,
)
from objective_agent_uphill_answer_build_contract import (
    build_uphill_answer_build_contract,
)
from objective_agent_uphill_answer_build_registry_adapter import (
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_UPHILL,
    OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_REGISTRY_ADAPTER_VERSION,
    make_uphill_answer_build_handler_registry,
)
from objective_agent_uphill_answer_build_status import (
    build_uphill_answer_build_status_record,
)
from objective_agent_uphill_answer_readiness import (
    build_uphill_answer_readiness_contract,
)


# ============================================================
# PROJECT CRANKSHAFT V5.37.6
# UPHILL ANSWER BUILD EXECUTOR PROOF
# ============================================================
#
# What this module does:
# - Builds a smoke-safe ready workflow.
# - Builds V5.37.1 readiness, V5.37.2 status, and V5.37.3 build contract.
# - Registers the V5.37.4 uphill answer build handler through V5.37.5.
# - Executes exactly one answer_uphill runtime step through the executor.
# - Confirms an uphill answer packet is stored in the holder.
#
# Boundary:
# - One-step executor proof only.
# - May build an uphill answer packet.
# - Does not consume the uphill answer at the parent/root.
# - Does not mark parent/root complete.
# - Does not mark workflow ready by shortcut.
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


OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_EXECUTOR_PROOF_VERSION = (
    "v5_37_6_uphill_answer_build_executor_proof"
)

OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_EXECUTOR_PROOF_KIND = (
    "objective_agent_uphill_answer_build_executor_proof"
)

OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_EXECUTOR_PROOF_STATUS_PASSED = (
    "uphill_answer_build_executor_proof_passed"
)
OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_EXECUTOR_PROOF_STATUS_BLOCKED = (
    "uphill_answer_build_executor_proof_blocked"
)


@dataclass(frozen=True)
class ObjectiveAgentUphillAnswerBuildExecutorProofReport:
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

    holder_has_build_contract: bool = False
    holder_has_build_result: bool = False
    holder_has_uphill_answer_packet: bool = False

    build_result_valid: bool = False
    build_result_status: str = ""
    answer_packet_id: str = ""
    answer_packet_kind: str = ""
    answer_direction: str = ""

    source_node_id: str = ""
    parent_source_node_id: str = ""
    parent_question_id: str = ""

    # V5.37.6 intended behavior.
    uses_runtime_executor: bool = True
    uses_registered_uphill_answer_build_handler: bool = True
    uses_exported_handler_map: bool = True
    proves_one_step_uphill_answer_build_execution: bool = True

    builds_uphill_answer: bool = True
    creates_uphill_answer_packet: bool = True
    packet_only_boundary: bool = True

    # Explicit non-actions.
    consumes_uphill_answer_at_parent: bool = False
    marks_parent_or_root_complete: bool = False
    marks_workflow_ready: bool = False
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
class ObjectiveAgentUphillAnswerBuildExecutorProofValidation:
    version: str
    is_valid: bool

    report_id: str = ""

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _make_ready_workflow():
    child_ref = ObjectiveAgentPrerequisiteRuntimeRef(
        prerequisite_id="prereq_child_question_v5_37_6_ready",
        prerequisite_type=OBJECTIVE_AGENT_PREREQUISITE_TYPE_CHILD_QUESTION,
        status=OBJECTIVE_AGENT_PREREQUISITE_STATUS_COMPLETE,
        owner_node_id="child_node",
        owner_node_label="Child Node",
        target_node_id="grandchild_node",
        target_node_label="Grandchild Node",
        routed_question_id="v5_37_6_answer_packet",
        source_planned_ref_id="v5_37_6_planned_question",
        expected_direction="downhill_then_uphill_answer",
        summary="Completed prerequisite for uphill answer build executor proof.",
        created_at="2026-06-07T00:00:00+00:00",
    )

    return build_bidirectional_growth_workflow_unit(
        tree_id="v5_37_6_tree",
        source_node_id="child_node",
        source_node_label="Child Node",
        source_agent_id="objective_agent_child_node",
        parent_question_id="parent_question_v5_37_6",
        parent_source_node_id="parent_node",
        parent_source_node_label="Parent Node",
        parent_question_text="What did the child workstream conclude?",
        strategy_decision="answer_uphill_after_prerequisites",
        prerequisite_refs=[child_ref],
        workflow_id="v5_37_6_ready_workflow",
        created_at="2026-06-07T00:00:00+00:00",
    )


def _make_build_contract():
    readiness = build_uphill_answer_readiness_contract(
        contract_id="v5_37_6_uphill_answer_readiness_contract",
        workflow=_make_ready_workflow(),
    )

    status_record = build_uphill_answer_build_status_record(
        status_record_id="v5_37_6_uphill_answer_build_status",
        readiness_contract=readiness,
    )

    return build_uphill_answer_build_contract(
        contract_id="v5_37_6_uphill_answer_build_contract",
        build_status_record=status_record,
    )


def _make_runtime_step():
    return make_objective_agent_runtime_step(
        step_id="v5_37_6_uphill_answer_build_step",
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_UPHILL,
        title="Build uphill answer packet",
        rationale=(
            "Execute the registered uphill answer build handler through the "
            "one-step runtime executor."
        ),
        status=OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_PLANNED,
        expected_mutation=make_runtime_step_expected_mutation(
            mutation_kind="uphill_answer_build_executor_proof",
            mutation_summary=(
                "Build an uphill answer packet and store the build result only."
            ),
            expected_workflow_change="no workflow mutation",
            expected_result_ref=DEFAULT_UPHILL_ANSWER_BUILD_RESULT_HOLDER_KEY,
            expected_completion_signal="uphill_answer_packet_built",
        ),
        boundary=make_runtime_step_boundary(),
        eligible=True,
        eligibility_reason="Uphill answer build contract is available.",
        priority=10,
        stop_behavior="pause_after_step",
        pause_after_step=True,
        created_at="2026-06-07T00:00:00+00:00",
    )


def _make_runtime_plan(step):
    return ObjectiveAgentRuntimeStepPlan(
        version=OBJECTIVE_AGENT_RUNTIME_PLANNER_VERSION,
        planned=True,
        plan_id="v5_37_6_uphill_answer_build_plan",
        plan_kind=OBJECTIVE_AGENT_RUNTIME_PLAN_KIND,
        status=OBJECTIVE_AGENT_RUNTIME_PLAN_STATUS_PLANNED,
        scan_id="v5_37_6_manual_uphill_answer_build_scan",
        scanner_version="manual_v5_37_6_executor_proof",
        selected_step=step,
        selected_step_id=step.step_id,
        selected_step_type=step.step_type,
        selected_step_priority=step.priority,
        candidate_step_count=1,
        eligible_step_count=1,
        skipped_step_count=0,
        selection_rationale=(
            "Manual proof plan selects exactly one uphill answer build step."
        ),
        message="Uphill answer build executor proof plan selected one step.",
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


def run_uphill_answer_build_executor_proof(
    *,
    report_id: str = "v5_37_6_uphill_answer_build_executor_proof",
) -> ObjectiveAgentUphillAnswerBuildExecutorProofReport:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    holder: dict[str, Any] = {
        DEFAULT_UPHILL_ANSWER_BUILD_CONTRACT_HOLDER_KEY: _make_build_contract(),
    }

    registry = make_uphill_answer_build_handler_registry(holder=holder)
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
        execution_id="v5_37_6_uphill_answer_build_execution",
    )

    execution_blockers = validate_runtime_step_execution_result(execution)
    blocking_flags.extend(
        f"runtime_step_execution:{flag}"
        for flag in execution_blockers
    )

    result = holder.get(DEFAULT_UPHILL_ANSWER_BUILD_RESULT_HOLDER_KEY)
    packet = holder.get(DEFAULT_UPHILL_ANSWER_PACKET_HOLDER_KEY)

    result_validation = validate_uphill_answer_build_result(result)

    warning_flags.extend(
        f"uphill_answer_build_result:{flag}"
        for flag in result_validation.warning_flags
    )
    blocking_flags.extend(
        f"uphill_answer_build_result:{flag}"
        for flag in result_validation.blocking_flags
    )

    if result is None:
        blocking_flags.append("missing_uphill_answer_build_result_after_execution")

    if packet is None:
        blocking_flags.append("missing_uphill_answer_packet_after_execution")

    handler_result = execution.handler_result

    if execution.status != OBJECTIVE_AGENT_RUNTIME_EXECUTION_STATUS_EXECUTED:
        blocking_flags.append("uphill_answer_build_step_not_executed")

    if not execution.executes_exactly_one_step:
        blocking_flags.append("uphill_answer_build_must_execute_exactly_one_step")

    if not execution.selected_step_executed:
        blocking_flags.append("uphill_answer_build_selected_step_not_executed")

    if execution.handler_id != OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_HANDLER_ID:
        blocking_flags.append("unexpected_uphill_answer_build_handler_id")

    if handler_result is None:
        blocking_flags.append("missing_handler_result_after_execution")
    else:
        if not handler_result.succeeded:
            blocking_flags.append("uphill_answer_build_handler_result_not_succeeded")

        if handler_result.mutated_agent_registry:
            blocking_flags.append("uphill_answer_build_may_not_mutate_agent_registry")

        if handler_result.mutated_workflow:
            blocking_flags.append("uphill_answer_build_may_not_mutate_workflow")

        if handler_result.mutated_node_metadata:
            blocking_flags.append("uphill_answer_build_may_not_mutate_node_metadata")

        if handler_result.created_runtime_tasks:
            blocking_flags.append("uphill_answer_build_may_not_create_runtime_tasks")

        if handler_result.mutated_runtime_topology:
            blocking_flags.append("uphill_answer_build_may_not_mutate_runtime_topology")

        if handler_result.mutated_objective_tree_structure:
            blocking_flags.append("uphill_answer_build_may_not_mutate_objective_tree")

        if handler_result.called_live_provider:
            blocking_flags.append("uphill_answer_build_may_not_call_provider")

        if handler_result.routed_or_controlled_judgment:
            blocking_flags.append("uphill_answer_build_may_not_route_judgment")

    if result is not None:
        if result.status != OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_BUILT:
            blocking_flags.append("uphill_answer_build_result_not_built")

        if not result.built:
            blocking_flags.append("uphill_answer_build_result_built_false")

        if not result.builds_uphill_answer:
            blocking_flags.append("uphill_answer_build_result_must_build_uphill")

        if not result.creates_uphill_answer_packet:
            blocking_flags.append("uphill_answer_build_result_must_create_packet")

        if not result.packet_only_boundary:
            blocking_flags.append("uphill_answer_build_result_must_remain_packet_only")

        if result.consumes_uphill_answer_at_parent:
            blocking_flags.append("uphill_answer_build_may_not_consume_at_parent")

        if result.marks_parent_or_root_complete:
            blocking_flags.append("uphill_answer_build_may_not_complete_parent_or_root")

        if result.marks_workflow_ready:
            blocking_flags.append("uphill_answer_build_may_not_mark_workflow_ready")

        if result.mutates_workflow:
            blocking_flags.append("uphill_answer_build_result_may_not_mutate_workflow")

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
        and result.built
        and packet is not None
    )

    return ObjectiveAgentUphillAnswerBuildExecutorProofReport(
        version=OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_EXECUTOR_PROOF_VERSION,
        passed=passed,
        report_id=report_id,
        report_kind=OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_EXECUTOR_PROOF_KIND,
        status=(
            OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_EXECUTOR_PROOF_STATUS_PASSED
            if passed
            else OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_EXECUTOR_PROOF_STATUS_BLOCKED
        ),
        registry_valid=not registry_blockers,
        registry_adapter_version=OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_REGISTRY_ADAPTER_VERSION,
        handler_map_count=len(handler_map),
        handler_map_contains_step=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_UPHILL
        in handler_map,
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
        holder_has_build_contract=DEFAULT_UPHILL_ANSWER_BUILD_CONTRACT_HOLDER_KEY
        in holder,
        holder_has_build_result=DEFAULT_UPHILL_ANSWER_BUILD_RESULT_HOLDER_KEY
        in holder,
        holder_has_uphill_answer_packet=DEFAULT_UPHILL_ANSWER_PACKET_HOLDER_KEY
        in holder,
        build_result_valid=result_validation.is_valid,
        build_result_status=getattr(result, "status", "") if result is not None else "",
        answer_packet_id=getattr(result, "answer_packet_id", "") if result is not None else "",
        answer_packet_kind=getattr(result, "answer_packet_kind", "") if result is not None else "",
        answer_direction=getattr(result, "answer_direction", "") if result is not None else "",
        source_node_id=getattr(result, "source_node_id", "") if result is not None else "",
        parent_source_node_id=getattr(result, "parent_source_node_id", "")
        if result is not None
        else "",
        parent_question_id=getattr(result, "parent_question_id", "")
        if result is not None
        else "",
        uses_runtime_executor=True,
        uses_registered_uphill_answer_build_handler=True,
        uses_exported_handler_map=True,
        proves_one_step_uphill_answer_build_execution=True,
        builds_uphill_answer=True,
        creates_uphill_answer_packet=True,
        packet_only_boundary=True,
        consumes_uphill_answer_at_parent=False,
        marks_parent_or_root_complete=False,
        marks_workflow_ready=False,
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
            "Uphill answer build executed exactly one runtime step and built a packet."
            if passed
            else "Uphill answer build executor proof was blocked."
        ),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
        metadata={
            "next_milestone": "V5.37.7 uphill answer build non-consumption proof",
        },
    )


def validate_uphill_answer_build_executor_proof_report(
    report: ObjectiveAgentUphillAnswerBuildExecutorProofReport | None,
) -> ObjectiveAgentUphillAnswerBuildExecutorProofValidation:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    if report is None:
        return ObjectiveAgentUphillAnswerBuildExecutorProofValidation(
            version=OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_EXECUTOR_PROOF_VERSION,
            is_valid=False,
            blocking_flags=["missing_uphill_answer_build_executor_proof_report"],
        )

    if report.version != OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_EXECUTOR_PROOF_VERSION:
        blocking_flags.append("invalid_uphill_answer_build_executor_proof_version")

    if not report.report_id:
        blocking_flags.append("missing_uphill_answer_build_executor_proof_report_id")

    if report.report_kind != OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_EXECUTOR_PROOF_KIND:
        blocking_flags.append("invalid_uphill_answer_build_executor_proof_kind")

    if report.passed:
        if report.status != OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_EXECUTOR_PROOF_STATUS_PASSED:
            blocking_flags.append(
                "passed_uphill_answer_build_executor_proof_must_have_passed_status"
            )

        if not report.registry_valid:
            blocking_flags.append("passed_uphill_answer_build_executor_requires_registry")

        if not report.plan_valid:
            blocking_flags.append("passed_uphill_answer_build_executor_requires_plan")

        if not report.execution_valid:
            blocking_flags.append(
                "passed_uphill_answer_build_executor_requires_execution"
            )

        if not report.executed_exactly_one_step:
            blocking_flags.append(
                "passed_uphill_answer_build_executor_requires_one_step"
            )

        if not report.holder_has_build_result:
            blocking_flags.append("passed_uphill_answer_build_executor_requires_result")

        if not report.holder_has_uphill_answer_packet:
            blocking_flags.append("passed_uphill_answer_build_executor_requires_packet")

        if not report.build_result_valid:
            blocking_flags.append(
                "passed_uphill_answer_build_executor_requires_valid_result"
            )

    if not report.passed:
        if report.status != OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_EXECUTOR_PROOF_STATUS_BLOCKED:
            blocking_flags.append(
                "blocked_uphill_answer_build_executor_proof_must_have_blocked_status"
            )

    required_true_flags = {
        "uses_runtime_executor": report.uses_runtime_executor,
        "uses_registered_uphill_answer_build_handler": (
            report.uses_registered_uphill_answer_build_handler
        ),
        "uses_exported_handler_map": report.uses_exported_handler_map,
        "proves_one_step_uphill_answer_build_execution": (
            report.proves_one_step_uphill_answer_build_execution
        ),
        "builds_uphill_answer": report.builds_uphill_answer,
        "creates_uphill_answer_packet": report.creates_uphill_answer_packet,
        "packet_only_boundary": report.packet_only_boundary,
    }

    for flag_name, flag_value in required_true_flags.items():
        if flag_value is not True:
            blocking_flags.append(
                f"uphill_answer_build_executor_proof_requires_{flag_name}"
            )

    forbidden_true_flags = {
        "consumes_uphill_answer_at_parent": report.consumes_uphill_answer_at_parent,
        "marks_parent_or_root_complete": report.marks_parent_or_root_complete,
        "marks_workflow_ready": report.marks_workflow_ready,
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
                f"uphill_answer_build_executor_proof_may_not_{flag_name}"
            )

    blocking_flags.extend(report.blocking_flags)
    warning_flags.extend(report.warning_flags)

    return ObjectiveAgentUphillAnswerBuildExecutorProofValidation(
        version=OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_EXECUTOR_PROOF_VERSION,
        is_valid=not blocking_flags,
        report_id=report.report_id,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )