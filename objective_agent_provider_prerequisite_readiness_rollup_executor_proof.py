from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any

from objective_agent_prerequisite_runtime import (
    OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_PENDING,
    OBJECTIVE_AGENT_PREREQUISITE_STATUS_COMPLETE,
    OBJECTIVE_AGENT_PREREQUISITE_STATUS_PENDING,
    OBJECTIVE_AGENT_PREREQUISITE_TYPE_CHILD_QUESTION,
    OBJECTIVE_AGENT_PREREQUISITE_TYPE_LEAF_NEED,
    ObjectiveAgentPrerequisiteRuntimeRef,
    build_bidirectional_growth_workflow_unit,
)
from objective_agent_provider_prerequisite_completion_handler import (
    OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_STATUS_COMPLETE,
    OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_HANDLER_VERSION,
    OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_RESULT_KIND,
    ObjectiveAgentProviderPrerequisiteCompletionRecord,
    ObjectiveAgentProviderPrerequisiteCompletionResult,
)
from objective_agent_provider_prerequisite_readiness_rollup_contract import (
    build_provider_prerequisite_readiness_rollup_contract,
)
from objective_agent_provider_prerequisite_readiness_rollup_handler import (
    DEFAULT_BIDIRECTIONAL_WORKFLOW_HOLDER_KEY,
    DEFAULT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_CONTRACT_HOLDER_KEY,
    DEFAULT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_RESULT_HOLDER_KEY,
    DEFAULT_PROVIDER_UPDATED_WORKFLOW_HOLDER_KEY,
    OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_HANDLER_ID,
    OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_STATUS_ROLLED_UP,
    validate_provider_prerequisite_readiness_rollup_handler_result,
)
from objective_agent_provider_prerequisite_readiness_rollup_registry_adapter import (
    OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_REGISTRY_ADAPTER_VERSION,
    make_provider_prerequisite_readiness_rollup_handler_registry,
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
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COMPLETE_CHILD_QUESTION_PREREQUISITE,
    make_objective_agent_runtime_step,
    make_runtime_step_boundary,
    make_runtime_step_expected_mutation,
)


# ============================================================
# PROJECT CRANKSHAFT V5.36.4
# PROVIDER READINESS ROLLUP EXECUTOR PROOF
# ============================================================
#
# What this module does:
# - Builds a smoke-safe provider prerequisite completion result.
# - Builds a V5.36.1 readiness rollup contract.
# - Registers the V5.36.2 readiness rollup handler through the V5.36.3 adapter.
# - Executes exactly one planned runtime step through the V5.25 executor.
# - Confirms the rolled workflow is stored in the holder.
#
# Boundary:
# - One-step executor proof only.
# - May roll prerequisite readiness.
# - May mutate workflow state through the registered handler.
# - Does not consume child answers.
# - Does not complete child-question prerequisites.
# - Does not build uphill answers.
# - Does not consume uphill answers.
# - Does not mark workflow ready by shortcut.
# - Does not mutate ObjectiveAgent registry/state.
# - Does not mutate node metadata.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not mutate ObjectiveTree structure.
# - Does not recursively execute.
# - Does not call live Ollama/provider.
# - Does not route or control Artificial Judgment.
# - Does not enable organic growth.


OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_EXECUTOR_PROOF_VERSION = (
    "v5_36_4_provider_prerequisite_readiness_rollup_executor_proof"
)

OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_EXECUTOR_PROOF_KIND = (
    "objective_agent_provider_prerequisite_readiness_rollup_executor_proof"
)

OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_EXECUTOR_PROOF_STATUS_PASSED = (
    "provider_prerequisite_readiness_rollup_executor_proof_passed"
)
OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_EXECUTOR_PROOF_STATUS_BLOCKED = (
    "provider_prerequisite_readiness_rollup_executor_proof_blocked"
)


@dataclass(frozen=True)
class ObjectiveAgentProviderPrerequisiteReadinessRollupExecutorProofReport:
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

    holder_has_rollup_result: bool = False
    holder_has_updated_workflow: bool = False
    holder_has_bidirectional_workflow: bool = False

    rollup_result_valid: bool = False
    rollup_result_status: str = ""
    workflow_status_after_rollup: str = ""
    ready_to_answer_uphill_after_rollup: bool = False
    complete_prerequisite_count_after_rollup: int = 0
    pending_prerequisite_count_after_rollup: int = 0

    # V5.36.4 intended behavior.
    uses_runtime_executor: bool = True
    uses_registered_readiness_rollup_handler: bool = True
    uses_exported_handler_map: bool = True
    proves_one_step_readiness_rollup_execution: bool = True

    rolls_prerequisite_readiness: bool = True
    mutates_workflow: bool = True

    # Explicit non-actions.
    consumes_child_answers: bool = False
    completes_child_question_prerequisites: bool = False
    builds_uphill_answers: bool = False
    consumes_uphill_answers: bool = False
    marks_workflow_ready: bool = False

    # Protected boundaries.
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
class ObjectiveAgentProviderPrerequisiteReadinessRollupExecutorProofValidation:
    version: str
    is_valid: bool

    report_id: str = ""

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _make_workflow():
    child_ref = ObjectiveAgentPrerequisiteRuntimeRef(
        prerequisite_id="prereq_child_question_v5_36_4_planned_question",
        prerequisite_type=OBJECTIVE_AGENT_PREREQUISITE_TYPE_CHILD_QUESTION,
        status=OBJECTIVE_AGENT_PREREQUISITE_STATUS_COMPLETE,
        owner_node_id="parent_node",
        owner_node_label="Parent Node",
        target_node_id="child_node",
        target_node_label="Child Node",
        routed_question_id="v5_36_4_child_answer_packet",
        source_planned_ref_id="v5_36_4_planned_question",
        expected_direction="downhill_then_uphill_answer",
        summary="Provider child-answer prerequisite.",
        created_at="2026-06-07T00:00:00+00:00",
    )
    leaf_ref = ObjectiveAgentPrerequisiteRuntimeRef(
        prerequisite_id="prereq_leaf_need_v5_36_4_other_need",
        prerequisite_type=OBJECTIVE_AGENT_PREREQUISITE_TYPE_LEAF_NEED,
        status=OBJECTIVE_AGENT_PREREQUISITE_STATUS_PENDING,
        owner_node_id="parent_node",
        owner_node_label="Parent Node",
        summary="Keep workflow pending so executor proof cannot imply uphill build.",
        required_before_uphill_answer=True,
        created_at="2026-06-07T00:00:00+00:00",
    )

    return build_bidirectional_growth_workflow_unit(
        tree_id="v5_36_4_tree",
        source_node_id="parent_node",
        source_node_label="Parent Node",
        source_agent_id="objective_agent_parent_node",
        parent_question_id="root_question",
        parent_source_node_id="root_node",
        parent_source_node_label="Root Node",
        parent_question_text="Original parent question.",
        strategy_decision="ask_child_question",
        prerequisite_refs=[child_ref, leaf_ref],
        workflow_id="v5_36_4_workflow",
        created_at="2026-06-07T00:00:00+00:00",
    )


def _make_completion_result():
    workflow = _make_workflow()

    record = ObjectiveAgentProviderPrerequisiteCompletionRecord(
        prerequisite_id="prereq_child_question_v5_36_4_planned_question",
        prerequisite_type=OBJECTIVE_AGENT_PREREQUISITE_TYPE_CHILD_QUESTION,
        completion_attempted=True,
        completed=True,
        status_before=OBJECTIVE_AGENT_PREREQUISITE_STATUS_PENDING,
        status_after=OBJECTIVE_AGENT_PREREQUISITE_STATUS_COMPLETE,
        packet_id="v5_36_4_child_answer_packet",
        question_id="question_036_004",
        question_ref="routed_question_ref_036_004",
        prerequisite_ref="prereq_child_question_v5_36_4_planned_question",
        parent_node_id="parent_node",
        child_node_id="child_node",
        result_ref="v5_36_4_child_answer_packet",
        source_consumption_result_id="v5_36_4_provider_child_answer_consumption",
    )

    return ObjectiveAgentProviderPrerequisiteCompletionResult(
        version=OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_HANDLER_VERSION,
        completed=True,
        result_id="v5_36_4_provider_prerequisite_completion",
        result_kind=OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_RESULT_KIND,
        status=OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_STATUS_COMPLETE,
        workflow_id=workflow.workflow_id,
        workflow_version=workflow.version,
        workflow_status_before=OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_PENDING,
        workflow_status_after=workflow.status,
        source_node_id=workflow.source_node_id,
        source_node_label=workflow.source_node_label,
        binding_id="v5_36_4_specific_prerequisite_completion_binding",
        source_consumption_result_id="v5_36_4_provider_child_answer_consumption",
        packet_id="v5_36_4_child_answer_packet",
        question_id="question_036_004",
        question_ref="routed_question_ref_036_004",
        prerequisite_ref="prereq_child_question_v5_36_4_planned_question",
        prerequisite_completion_target_ref=(
            "prereq_child_question_v5_36_4_planned_question"
        ),
        complete_prerequisite_count_before=0,
        complete_prerequisite_count_after=workflow.complete_prerequisite_count,
        pending_prerequisite_count_before=2,
        pending_prerequisite_count_after=workflow.pending_prerequisite_count,
        completed_prerequisite_count=1,
        completed_prerequisite_ids=[
            "prereq_child_question_v5_36_4_planned_question"
        ],
        completion_record=record,
        updated_workflow=workflow,
        completes_child_question_prerequisites=True,
        completes_exact_bound_prerequisite_only=True,
        requires_prior_provider_child_answer_consumption=True,
        uses_prerequisite_runtime_completion_helper=True,
        stores_updated_workflow_in_holder=True,
        consumes_child_answers=False,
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
    )


def _make_rollup_contract():
    return build_provider_prerequisite_readiness_rollup_contract(
        contract_id="v5_36_4_provider_readiness_rollup_contract",
        completion_result=_make_completion_result(),
    )


def _make_runtime_step():
    return make_objective_agent_runtime_step(
        step_id="v5_36_4_provider_readiness_rollup_step",
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COMPLETE_CHILD_QUESTION_PREREQUISITE,
        title="Roll provider prerequisite readiness",
        rationale=(
            "Execute the registered provider prerequisite readiness rollup handler "
            "through the one-step runtime executor."
        ),
        status=OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_PLANNED,
        expected_mutation=make_runtime_step_expected_mutation(
            mutation_kind="provider_prerequisite_readiness_rollup_executor_proof",
            mutation_summary=(
                "Roll prerequisite readiness and store the updated workflow only."
            ),
            expected_workflow_change="provider prerequisite readiness rolled up",
            expected_result_ref=DEFAULT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_RESULT_HOLDER_KEY,
            expected_completion_signal="provider_prerequisite_readiness_rolled_up",
        ),
        boundary=make_runtime_step_boundary(
            may_mutate_workflow=True,
        ),
        eligible=True,
        eligibility_reason="Provider readiness rollup contract is available.",
        priority=10,
        stop_behavior="pause_after_step",
        pause_after_step=True,
        created_at="2026-06-07T00:00:00+00:00",
    )


def _make_runtime_plan(step):
    return ObjectiveAgentRuntimeStepPlan(
        version=OBJECTIVE_AGENT_RUNTIME_PLANNER_VERSION,
        planned=True,
        plan_id="v5_36_4_provider_readiness_rollup_plan",
        plan_kind=OBJECTIVE_AGENT_RUNTIME_PLAN_KIND,
        status=OBJECTIVE_AGENT_RUNTIME_PLAN_STATUS_PLANNED,
        scan_id="v5_36_4_manual_readiness_rollup_scan",
        scanner_version="manual_v5_36_4_executor_proof",
        selected_step=step,
        selected_step_id=step.step_id,
        selected_step_type=step.step_type,
        selected_step_priority=step.priority,
        candidate_step_count=1,
        eligible_step_count=1,
        skipped_step_count=0,
        selection_rationale=(
            "Manual proof plan selects exactly one provider readiness rollup step."
        ),
        message=(
            "Provider prerequisite readiness rollup executor proof plan selected one step."
        ),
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


def run_provider_prerequisite_readiness_rollup_executor_proof(
    *,
    report_id: str = "v5_36_4_provider_readiness_rollup_executor_proof",
) -> ObjectiveAgentProviderPrerequisiteReadinessRollupExecutorProofReport:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    holder: dict[str, Any] = {
        DEFAULT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_CONTRACT_HOLDER_KEY: (
            _make_rollup_contract()
        ),
    }

    registry = make_provider_prerequisite_readiness_rollup_handler_registry(
        holder=holder
    )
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
        execution_id="v5_36_4_provider_readiness_rollup_execution",
    )
    execution_blockers = validate_runtime_step_execution_result(execution)
    blocking_flags.extend(
        f"runtime_step_execution:{flag}"
        for flag in execution_blockers
    )

    result = holder.get(DEFAULT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_RESULT_HOLDER_KEY)
    result_validation = validate_provider_prerequisite_readiness_rollup_handler_result(
        result
    )
    warning_flags.extend(
        f"provider_readiness_rollup_result:{flag}"
        for flag in result_validation.warning_flags
    )
    blocking_flags.extend(
        f"provider_readiness_rollup_result:{flag}"
        for flag in result_validation.blocking_flags
    )

    if result is None:
        blocking_flags.append("missing_provider_readiness_rollup_result_after_execution")

    holder_has_updated_workflow = DEFAULT_PROVIDER_UPDATED_WORKFLOW_HOLDER_KEY in holder
    holder_has_bidirectional_workflow = DEFAULT_BIDIRECTIONAL_WORKFLOW_HOLDER_KEY in holder

    if not holder_has_updated_workflow:
        blocking_flags.append("missing_updated_workflow_after_executor_rollup")

    if not holder_has_bidirectional_workflow:
        blocking_flags.append("missing_bidirectional_workflow_after_executor_rollup")

    handler_result = execution.handler_result

    if execution.status != OBJECTIVE_AGENT_RUNTIME_EXECUTION_STATUS_EXECUTED:
        blocking_flags.append("provider_readiness_rollup_step_not_executed")

    if not execution.executes_exactly_one_step:
        blocking_flags.append("provider_readiness_rollup_must_execute_exactly_one_step")

    if not execution.selected_step_executed:
        blocking_flags.append("provider_readiness_rollup_selected_step_not_executed")

    if execution.handler_id != OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_HANDLER_ID:
        blocking_flags.append("unexpected_provider_readiness_rollup_handler_id")

    if handler_result is None:
        blocking_flags.append("missing_handler_result_after_execution")
    else:
        if not handler_result.succeeded:
            blocking_flags.append("provider_readiness_rollup_handler_result_not_succeeded")

        if not handler_result.mutated_workflow:
            blocking_flags.append("provider_readiness_rollup_handler_must_mutate_workflow")

        if handler_result.mutated_agent_registry:
            blocking_flags.append("provider_readiness_rollup_may_not_mutate_agent_registry")

        if handler_result.mutated_node_metadata:
            blocking_flags.append("provider_readiness_rollup_may_not_mutate_node_metadata")

        if handler_result.created_runtime_tasks:
            blocking_flags.append("provider_readiness_rollup_may_not_create_runtime_tasks")

        if handler_result.mutated_runtime_topology:
            blocking_flags.append("provider_readiness_rollup_may_not_mutate_runtime_topology")

        if handler_result.mutated_objective_tree_structure:
            blocking_flags.append("provider_readiness_rollup_may_not_mutate_objective_tree")

        if handler_result.called_live_provider:
            blocking_flags.append("provider_readiness_rollup_may_not_call_provider")

        if handler_result.routed_or_controlled_judgment:
            blocking_flags.append("provider_readiness_rollup_may_not_route_judgment")

    if result is not None:
        if result.status != OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_STATUS_ROLLED_UP:
            blocking_flags.append("provider_readiness_rollup_result_not_rolled_up")

        if not result.rolled_up:
            blocking_flags.append("provider_readiness_rollup_result_not_marked_rolled_up")

        if not result.rolls_prerequisite_readiness:
            blocking_flags.append("provider_readiness_rollup_result_must_roll_readiness")

        if result.consumes_child_answers:
            blocking_flags.append("provider_readiness_rollup_result_may_not_consume_child_answers")

        if result.completes_child_question_prerequisites:
            blocking_flags.append("provider_readiness_rollup_result_may_not_complete_prerequisites")

        if result.builds_uphill_answers:
            blocking_flags.append("provider_readiness_rollup_result_may_not_build_uphill")

        if result.consumes_uphill_answers:
            blocking_flags.append("provider_readiness_rollup_result_may_not_consume_uphill")

        if result.marks_workflow_ready:
            blocking_flags.append("provider_readiness_rollup_result_may_not_mark_workflow_ready")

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
        and result.rolled_up
        and holder_has_updated_workflow
        and holder_has_bidirectional_workflow
    )

    return ObjectiveAgentProviderPrerequisiteReadinessRollupExecutorProofReport(
        version=OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_EXECUTOR_PROOF_VERSION,
        passed=passed,
        report_id=report_id,
        report_kind=OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_EXECUTOR_PROOF_KIND,
        status=(
            OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_EXECUTOR_PROOF_STATUS_PASSED
            if passed
            else OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_EXECUTOR_PROOF_STATUS_BLOCKED
        ),
        registry_valid=not registry_blockers,
        registry_adapter_version=(
            OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_REGISTRY_ADAPTER_VERSION
        ),
        handler_map_count=len(handler_map),
        handler_map_contains_step=(
            OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COMPLETE_CHILD_QUESTION_PREREQUISITE
            in handler_map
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
        holder_has_rollup_result=(
            DEFAULT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_RESULT_HOLDER_KEY
            in holder
        ),
        holder_has_updated_workflow=holder_has_updated_workflow,
        holder_has_bidirectional_workflow=holder_has_bidirectional_workflow,
        rollup_result_valid=result_validation.is_valid,
        rollup_result_status=(
            getattr(result, "status", "")
            if result is not None
            else ""
        ),
        workflow_status_after_rollup=(
            getattr(result, "workflow_status_after_rollup", "")
            if result is not None
            else ""
        ),
        ready_to_answer_uphill_after_rollup=(
            bool(getattr(result, "ready_to_answer_uphill_after_rollup", False))
            if result is not None
            else False
        ),
        complete_prerequisite_count_after_rollup=(
            int(getattr(result, "complete_prerequisite_count_after_rollup", 0) or 0)
            if result is not None
            else 0
        ),
        pending_prerequisite_count_after_rollup=(
            int(getattr(result, "pending_prerequisite_count_after_rollup", 0) or 0)
            if result is not None
            else 0
        ),
        uses_runtime_executor=True,
        uses_registered_readiness_rollup_handler=True,
        uses_exported_handler_map=True,
        proves_one_step_readiness_rollup_execution=True,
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
            "Provider prerequisite readiness rollup executed exactly one runtime step."
            if passed
            else "Provider prerequisite readiness rollup executor proof was blocked."
        ),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
        metadata={
            "next_milestone": "V5.36.5 provider readiness rollup non-uphill proof",
        },
    )


def validate_provider_prerequisite_readiness_rollup_executor_proof_report(
    report: ObjectiveAgentProviderPrerequisiteReadinessRollupExecutorProofReport | None,
) -> ObjectiveAgentProviderPrerequisiteReadinessRollupExecutorProofValidation:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    if report is None:
        return ObjectiveAgentProviderPrerequisiteReadinessRollupExecutorProofValidation(
            version=OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_EXECUTOR_PROOF_VERSION,
            is_valid=False,
            blocking_flags=[
                "missing_provider_readiness_rollup_executor_proof_report"
            ],
        )

    if report.version != OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_EXECUTOR_PROOF_VERSION:
        blocking_flags.append(
            "invalid_provider_readiness_rollup_executor_proof_version"
        )

    if not report.report_id:
        blocking_flags.append("missing_provider_readiness_rollup_executor_proof_report_id")

    if report.report_kind != OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_EXECUTOR_PROOF_KIND:
        blocking_flags.append("invalid_provider_readiness_rollup_executor_proof_kind")

    if report.passed:
        if report.status != OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_EXECUTOR_PROOF_STATUS_PASSED:
            blocking_flags.append("passed_readiness_rollup_executor_proof_must_have_passed_status")

        if not report.registry_valid:
            blocking_flags.append("passed_readiness_rollup_executor_proof_requires_registry")

        if not report.plan_valid:
            blocking_flags.append("passed_readiness_rollup_executor_proof_requires_plan")

        if not report.execution_valid:
            blocking_flags.append("passed_readiness_rollup_executor_proof_requires_execution")

        if not report.executed_exactly_one_step:
            blocking_flags.append("passed_readiness_rollup_executor_proof_requires_one_step")

        if not report.holder_has_rollup_result:
            blocking_flags.append("passed_readiness_rollup_executor_proof_requires_result")

        if not report.holder_has_updated_workflow:
            blocking_flags.append("passed_readiness_rollup_executor_proof_requires_updated_workflow")

        if not report.rollup_result_valid:
            blocking_flags.append("passed_readiness_rollup_executor_proof_requires_valid_rollup")

    if not report.passed:
        if report.status != OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_EXECUTOR_PROOF_STATUS_BLOCKED:
            blocking_flags.append("blocked_readiness_rollup_executor_proof_must_have_blocked_status")

    required_true_flags = {
        "uses_runtime_executor": report.uses_runtime_executor,
        "uses_registered_readiness_rollup_handler": (
            report.uses_registered_readiness_rollup_handler
        ),
        "uses_exported_handler_map": report.uses_exported_handler_map,
        "proves_one_step_readiness_rollup_execution": (
            report.proves_one_step_readiness_rollup_execution
        ),
        "rolls_prerequisite_readiness": report.rolls_prerequisite_readiness,
        "mutates_workflow": report.mutates_workflow,
    }

    for flag_name, flag_value in required_true_flags.items():
        if flag_value is not True:
            blocking_flags.append(
                f"readiness_rollup_executor_proof_requires_{flag_name}"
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
                f"readiness_rollup_executor_proof_may_not_{flag_name}"
            )

    blocking_flags.extend(report.blocking_flags)
    warning_flags.extend(report.warning_flags)

    return ObjectiveAgentProviderPrerequisiteReadinessRollupExecutorProofValidation(
        version=OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_EXECUTOR_PROOF_VERSION,
        is_valid=not blocking_flags,
        report_id=report.report_id,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )