from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any

from objective_agent_deterministic_provider_probe import (
    build_deterministic_provider_probe_report,
    make_deterministic_provider_probe_fixture,
)
from objective_agent_provider_candidate_review_gate import (
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_DECISION_ACCEPT_FOR_RUNTIME,
    build_provider_candidate_review_gate,
)
from objective_agent_provider_candidate_runtime_intake import (
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_TARGET_CHILD_ANSWER,
    build_provider_candidate_runtime_intake_packet,
)
from objective_agent_provider_candidate_runtime_visibility_handler import (
    DEFAULT_PROVIDER_CANDIDATE_RUNTIME_INTAKE_HOLDER_KEY,
    DEFAULT_PROVIDER_CANDIDATE_VISIBLE_MATERIAL_HOLDER_KEY,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBLE_MATERIAL_STATUS_VISIBLE,
    validate_provider_candidate_runtime_visible_material,
)
from objective_agent_provider_candidate_visibility_registry_adapter import (
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_REGISTRY_ADAPTER_VERSION,
    make_provider_candidate_visibility_handler_registry,
)
from objective_agent_provider_modes import (
    make_deterministic_provider_mode_config,
)
from objective_agent_provider_output_candidate_material import (
    OBJECTIVE_AGENT_PROVIDER_OUTPUT_CANDIDATE_ROLE_CHILD_ANSWER,
    build_provider_output_candidate_material,
)
from objective_agent_provider_probe import (
    build_provider_probe_request,
)
from objective_agent_provider_prompt_snapshot import (
    build_provider_prompt_snapshot,
)
from objective_agent_provider_result import (
    OBJECTIVE_AGENT_PROVIDER_MODE_DETERMINISTIC,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS,
)
from objective_agent_provider_safety import (
    OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_NONE,
)
from objective_agent_runtime_executor import (
    OBJECTIVE_AGENT_RUNTIME_EXECUTION_STATUS_EXECUTED,
    OBJECTIVE_AGENT_RUNTIME_EXECUTOR_VERSION,
    execute_planned_runtime_step,
    validate_runtime_step_execution_result,
)
from objective_agent_runtime_handler_registry import (
    export_executor_step_handler_map,
    validate_runtime_handler_registry,
)
from objective_agent_runtime_planner import (
    OBJECTIVE_AGENT_RUNTIME_PLANNER_VERSION,
    OBJECTIVE_AGENT_RUNTIME_PLAN_KIND,
    OBJECTIVE_AGENT_RUNTIME_PLAN_STATUS_PLANNED,
    ObjectiveAgentRuntimeStepPlan,
    validate_runtime_step_plan,
)
from objective_agent_runtime_step import (
    OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_PLANNED,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION,
    make_objective_agent_runtime_step,
    make_runtime_step_boundary,
    make_runtime_step_expected_mutation,
)


# ============================================================
# PROJECT CRANKSHAFT V5.32.3
# PROVIDER CANDIDATE VISIBILITY EXECUTOR PROOF
# ============================================================
#
# What this module does:
# - Builds a deterministic provider candidate runtime intake packet.
# - Registers the V5.32.1 visibility handler through the V5.32.2 registry adapter.
# - Exports the executor handler map.
# - Builds one planned runtime step.
# - Executes exactly one step through the V5.25 executor.
# - Confirms runtime-visible provider candidate material is stored in holder.
#
# Boundary:
# - One-step executor proof only.
# - Does not run a runtime loop.
# - Does not scan runtime state.
# - Does not plan from scanner output.
# - Does not consume child answers.
# - Does not complete child-question prerequisites.
# - Does not roll prerequisite readiness.
# - Does not build or consume uphill answers.
# - Does not mark workflow ready.
# - Does not mutate ObjectiveAgent registry/state.
# - Does not mutate workflow or node metadata.
# - Does not mutate ObjectiveTree structure.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not recursively execute.
# - Does not call live Ollama/provider.
# - Does not route or control Artificial Judgment.
# - Does not enable organic growth.


OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_EXECUTOR_PROOF_VERSION = (
    "v5_32_3_provider_candidate_visibility_executor_proof"
)

OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_EXECUTOR_PROOF_KIND = (
    "objective_agent_provider_candidate_visibility_executor_proof"
)

OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_EXECUTOR_PROOF_STATUS_PASSED = (
    "provider_candidate_visibility_executor_proof_passed"
)
OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_EXECUTOR_PROOF_STATUS_BLOCKED = (
    "provider_candidate_visibility_executor_proof_blocked"
)


@dataclass(frozen=True)
class ObjectiveAgentProviderCandidateVisibilityExecutorProofReport:
    version: str
    passed: bool

    report_id: str
    report_kind: str
    status: str

    provider_mode: str = ""
    provider_result_status: str = ""
    provider_safety_reason: str = ""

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

    visible_material_valid: bool = False
    visible_material_status: str = ""
    visible_material_holder_key: str = ""
    holder_has_visible_material: bool = False

    provider_output_remains_untrusted: bool = True
    requires_later_runtime_handler_for_consumption: bool = True

    # V5.32.3 intended behavior.
    uses_runtime_executor: bool = True
    uses_registered_visibility_handler: bool = True
    uses_exported_handler_map: bool = True
    proves_one_step_visibility_execution: bool = True
    proves_visibility_only: bool = True

    # Protected boundaries.
    scans_runtime_state: bool = False
    chooses_next_step: bool = False
    runs_loop: bool = False

    consumes_child_answers: bool = False
    completes_child_question_prerequisites: bool = False
    rolls_prerequisite_readiness: bool = False
    builds_uphill_answers: bool = False
    consumes_uphill_answers: bool = False
    marks_workflow_ready: bool = False

    mutates_agent_registry: bool = False
    mutates_leaf_registry: bool = False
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


def objective_agent_provider_candidate_visibility_executor_proof_boundary_summary() -> list[str]:
    return [
        "V5.32.3 proves provider candidate visibility through the runtime executor.",
        "It builds a deterministic provider candidate runtime intake packet.",
        "It registers the visibility handler through the V5.32.2 registry adapter.",
        "It exports an executor-compatible handler map.",
        "It builds one planned runtime step.",
        "It executes exactly one step through the V5.25 runtime executor.",
        "It confirms runtime-visible provider candidate material is stored in the holder.",
        "It keeps provider output untrusted.",
        "It requires a later runtime handler before child-answer consumption or state mutation.",
        "It does not scan runtime state.",
        "It does not choose the next step from scanner output.",
        "It does not run a runtime loop.",
        "It does not consume child answers.",
        "It does not complete child-question prerequisites.",
        "It does not roll prerequisite readiness.",
        "It does not build or consume uphill answers.",
        "It does not mark workflow ready.",
        "It does not mutate ObjectiveAgent registry/state.",
        "It does not mutate workflow or node metadata.",
        "It does not create RuntimeTasks.",
        "It does not mutate RuntimeTopology.",
        "It does not mutate ObjectiveTree structure.",
        "It does not call live Ollama/provider.",
        "It does not route or control Artificial Judgment.",
        "It does not enable organic growth.",
    ]


def _build_executor_proof_intake_packet():
    config = make_deterministic_provider_mode_config(
        config_id="v5_32_3_deterministic_provider_config",
        provider_name="deterministic_fixture",
        model_name="fixture_model",
        max_output_chars=2500,
    )

    snapshot = build_provider_prompt_snapshot(
        snapshot_id="v5_32_3_executor_prompt_snapshot",
        prompt_text=(
            "You are answering as Character System. Produce provider candidate "
            "material for executor proof testing."
        ),
        prompt_purpose="Provider candidate visibility executor proof prompt.",
        provider_mode_config=config,
        objective_tree_id="objective_tree_novel_demo",
        node_id="character_system_node",
        node_label="Character System",
        node_depth=2,
        node_path=[
            "root_novel",
            "story_outline_node",
            "character_system_node",
        ],
        node_path_labels=[
            "Novel Project",
            "Story Outline",
            "Character System",
        ],
        context_summary="Candidate intake will be made visible through executor path only.",
        constraints_summary="Do not consume child answers or complete prerequisites.",
        expected_output_shape="Candidate child-answer material.",
        validation_contract_ref="v5_32_3_executor_validation_ref",
        trace_id="trace_v5_32_3_executor_proof",
        runtime_step_id="runtime_step_provider_candidate_executor_proof",
        loop_id="loop_v5_32_3_executor_proof",
    )

    request = build_provider_probe_request(
        request_id="v5_32_3_deterministic_probe_request",
        provider_mode_config=config,
        prompt_snapshot=snapshot,
    )

    fixture = make_deterministic_provider_probe_fixture(
        fixture_id="v5_32_3_executor_fixture",
        fixture_text=(
            "Character System provider candidate material is available to the "
            "runtime executor through a registered visibility handler."
        ),
        structured_payload={
            "candidate_scope": "Character System",
            "candidate_type": "child_answer_material",
            "executor": "visibility_only",
        },
        raw_output=(
            "Character System provider candidate material is available to the "
            "runtime executor through a registered visibility handler."
        ),
        elapsed_ms=2,
        validation_passed=True,
        trusted_state_update_allowed=False,
    )

    probe_report = build_deterministic_provider_probe_report(
        report_id="v5_32_3_deterministic_probe_report",
        request=request,
        provider_mode_config=config,
        prompt_snapshot=snapshot,
        fixture=fixture,
    )

    material = build_provider_output_candidate_material(
        material_id="v5_32_3_candidate_material",
        provider_probe_report=probe_report,
        candidate_role=OBJECTIVE_AGENT_PROVIDER_OUTPUT_CANDIDATE_ROLE_CHILD_ANSWER,
    )

    review = build_provider_candidate_review_gate(
        review_id="v5_32_3_candidate_review_gate",
        candidate_material=material,
        decision=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_DECISION_ACCEPT_FOR_RUNTIME,
        reviewer_id="operator",
        review_reason="Accepted only for executor visibility proof.",
        review_summary="Still requires later consumption handler.",
    )

    intake = build_provider_candidate_runtime_intake_packet(
        intake_id="v5_32_3_runtime_intake_packet",
        candidate_material=material,
        review_gate=review,
        runtime_target=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_TARGET_CHILD_ANSWER,
        intended_runtime_handler="future_provider_candidate_child_answer_handler",
        intake_reason="Accepted review is ready for executor visibility.",
        intake_summary="Executor visibility only; no consumption.",
    )

    return probe_report, intake


def _build_visibility_runtime_step():
    return make_objective_agent_runtime_step(
        step_id="v5_32_3_visibility_executor_step",
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION,
        title="Make provider candidate visible through executor",
        rationale=(
            "Accepted provider candidate runtime intake should be made "
            "runtime-visible through the registered visibility handler."
        ),
        status=OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_PLANNED,
        source_refs=[DEFAULT_PROVIDER_CANDIDATE_RUNTIME_INTAKE_HOLDER_KEY],
        target_refs=[DEFAULT_PROVIDER_CANDIDATE_VISIBLE_MATERIAL_HOLDER_KEY],
        expected_mutation=make_runtime_step_expected_mutation(
            mutation_kind="provider_candidate_visibility_executor_proof",
            mutation_summary=(
                "Make provider candidate material visible to runtime only; "
                "do not consume child answers or complete prerequisites."
            ),
            expected_result_ref=DEFAULT_PROVIDER_CANDIDATE_VISIBLE_MATERIAL_HOLDER_KEY,
            expected_completion_signal="provider_candidate_visible_only",
        ),
        boundary=make_runtime_step_boundary(),
        eligible=True,
        eligibility_reason="Provider candidate intake is available for executor visibility only.",
        priority=10,
        stop_behavior="pause_after_step",
        pause_after_step=True,
        created_at="2026-06-06T23:32:03+00:00",
    )


def _build_visibility_runtime_plan():
    step = _build_visibility_runtime_step()

    return ObjectiveAgentRuntimeStepPlan(
        version=OBJECTIVE_AGENT_RUNTIME_PLANNER_VERSION,
        planned=True,
        plan_id="v5_32_3_visibility_executor_plan",
        plan_kind=OBJECTIVE_AGENT_RUNTIME_PLAN_KIND,
        status=OBJECTIVE_AGENT_RUNTIME_PLAN_STATUS_PLANNED,
        scan_id="v5_32_3_manual_visibility_scan",
        scanner_version="manual_v5_32_3_executor_proof",
        selected_step=step,
        selected_step_id=step.step_id,
        selected_step_type=step.step_type,
        selected_step_priority=step.priority,
        candidate_step_count=1,
        eligible_step_count=1,
        skipped_step_count=0,
        selection_rationale="Manual proof plan selects the provider candidate visibility step.",
        message="Provider candidate visibility executor proof plan selected one step.",
        scans_runtime_state=False,
        chooses_next_step=True,
        executes_step=False,
        runs_loop=False,
        routes_child_questions=False,
        answers_child_questions=False,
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


def run_provider_candidate_visibility_executor_proof(
    *,
    report_id: str = "v5_32_3_provider_candidate_visibility_executor_proof",
) -> ObjectiveAgentProviderCandidateVisibilityExecutorProofReport:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    probe_report, intake = _build_executor_proof_intake_packet()

    holder: dict[str, Any] = {
        DEFAULT_PROVIDER_CANDIDATE_RUNTIME_INTAKE_HOLDER_KEY: intake,
    }

    registry = make_provider_candidate_visibility_handler_registry(
        holder=holder,
        registry_id="v5_32_3_visibility_executor_registry",
    )

    registry_blockers = validate_runtime_handler_registry(registry)
    handler_map = export_executor_step_handler_map(registry=registry)

    plan = _build_visibility_runtime_plan()
    plan_blockers = validate_runtime_step_plan(plan)

    execution = execute_planned_runtime_step(
        plan=plan,
        step_handlers=handler_map,
        execution_id="v5_32_3_visibility_executor_execution",
    )
    execution_blockers = validate_runtime_step_execution_result(execution)

    visible_material = holder.get(DEFAULT_PROVIDER_CANDIDATE_VISIBLE_MATERIAL_HOLDER_KEY)
    visible_validation = validate_provider_candidate_runtime_visible_material(
        visible_material
    )

    warning_flags.extend(f"visible_material:{flag}" for flag in visible_validation.warning_flags)

    blocking_flags.extend(f"registry:{flag}" for flag in registry_blockers)
    blocking_flags.extend(f"plan:{flag}" for flag in plan_blockers)
    blocking_flags.extend(f"execution:{flag}" for flag in execution_blockers)
    blocking_flags.extend(f"visible_material:{flag}" for flag in visible_validation.blocking_flags)

    if OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION not in handler_map:
        blocking_flags.append("visibility_executor_handler_map_missing_step")

    non_consumption_ok = all(
        [
            visible_material is not None,
            not getattr(visible_material, "consumes_child_answers", True),
            not getattr(visible_material, "completes_child_question_prerequisites", True),
            not getattr(visible_material, "rolls_prerequisite_readiness", True),
            not getattr(visible_material, "builds_uphill_answers", True),
            not getattr(visible_material, "consumes_uphill_answers", True),
            not getattr(visible_material, "marks_workflow_ready", True),
            not execution.mutated_workflow,
            not execution.mutated_node_metadata,
            not execution.creates_runtime_tasks,
            not execution.mutates_runtime_topology,
            not execution.mutates_objective_tree_structure,
            not execution.recursive_execution_started,
            not execution.calls_live_provider,
            not execution.judgment_control_enabled,
        ]
    )

    if not non_consumption_ok:
        blocking_flags.append("provider_candidate_visibility_executor_non_consumption_failed")

    passed = bool(
        not blocking_flags
        and probe_report.provider_mode == OBJECTIVE_AGENT_PROVIDER_MODE_DETERMINISTIC
        and probe_report.provider_result_status == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS
        and probe_report.provider_safety_reason == OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_NONE
        and not registry_blockers
        and OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION in handler_map
        and not plan_blockers
        and execution.executed
        and execution.status == OBJECTIVE_AGENT_RUNTIME_EXECUTION_STATUS_EXECUTED
        and execution.executes_exactly_one_step
        and execution.selected_step_executed
        and execution.handler_result is not None
        and execution.handler_result.succeeded
        and DEFAULT_PROVIDER_CANDIDATE_VISIBLE_MATERIAL_HOLDER_KEY in holder
        and visible_validation.is_valid
        and visible_material is not None
        and visible_material.status
        == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBLE_MATERIAL_STATUS_VISIBLE
        and visible_material.provider_output_remains_untrusted
        and visible_material.requires_later_runtime_handler_for_consumption
        and non_consumption_ok
    )

    return ObjectiveAgentProviderCandidateVisibilityExecutorProofReport(
        version=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_EXECUTOR_PROOF_VERSION,
        passed=passed,
        report_id=report_id,
        report_kind=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_EXECUTOR_PROOF_KIND,
        status=(
            OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_EXECUTOR_PROOF_STATUS_PASSED
            if passed
            else OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_EXECUTOR_PROOF_STATUS_BLOCKED
        ),
        provider_mode=probe_report.provider_mode,
        provider_result_status=probe_report.provider_result_status,
        provider_safety_reason=probe_report.provider_safety_reason,
        registry_valid=not registry_blockers,
        registry_adapter_version=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_REGISTRY_ADAPTER_VERSION,
        handler_map_count=len(handler_map),
        handler_map_contains_step=(
            OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION in handler_map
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
        visible_material_valid=visible_validation.is_valid,
        visible_material_status=(
            getattr(visible_material, "status", "")
            if visible_material is not None
            else ""
        ),
        visible_material_holder_key=DEFAULT_PROVIDER_CANDIDATE_VISIBLE_MATERIAL_HOLDER_KEY,
        holder_has_visible_material=(
            DEFAULT_PROVIDER_CANDIDATE_VISIBLE_MATERIAL_HOLDER_KEY in holder
        ),
        provider_output_remains_untrusted=(
            bool(getattr(visible_material, "provider_output_remains_untrusted", False))
            if visible_material is not None
            else False
        ),
        requires_later_runtime_handler_for_consumption=(
            bool(getattr(visible_material, "requires_later_runtime_handler_for_consumption", False))
            if visible_material is not None
            else False
        ),
        uses_runtime_executor=True,
        uses_registered_visibility_handler=True,
        uses_exported_handler_map=True,
        proves_one_step_visibility_execution=True,
        proves_visibility_only=True,
        scans_runtime_state=False,
        chooses_next_step=False,
        runs_loop=False,
        consumes_child_answers=False,
        completes_child_question_prerequisites=False,
        rolls_prerequisite_readiness=False,
        builds_uphill_answers=False,
        consumes_uphill_answers=False,
        marks_workflow_ready=False,
        mutates_agent_registry=execution.mutated_agent_registry,
        mutates_leaf_registry=execution.mutated_leaf_registry,
        mutates_workflow=execution.mutated_workflow,
        mutates_node_metadata=execution.mutated_node_metadata,
        creates_runtime_tasks=execution.creates_runtime_tasks,
        mutates_runtime_topology=execution.mutates_runtime_topology,
        mutates_objective_tree_structure=execution.mutates_objective_tree_structure,
        recursive_execution_started=execution.recursive_execution_started,
        calls_live_provider=execution.calls_live_provider,
        routes_or_controls_judgment=execution.judgment_control_enabled,
        organic_growth_enabled=False,
        message=(
            "Provider candidate visibility executor proof passed: one executor step made candidate material runtime-visible without consumption."
            if passed
            else "Provider candidate visibility executor proof was blocked."
        ),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
        metadata={
            "executor_version": OBJECTIVE_AGENT_RUNTIME_EXECUTOR_VERSION,
            "visible_holder_key": DEFAULT_PROVIDER_CANDIDATE_VISIBLE_MATERIAL_HOLDER_KEY,
        },
    )


def format_provider_candidate_visibility_executor_proof_report(
    report: ObjectiveAgentProviderCandidateVisibilityExecutorProofReport,
) -> str:
    lines = [
        "OBJECTIVE AGENT PROVIDER CANDIDATE VISIBILITY EXECUTOR PROOF",
        "============================================================",
        f"Version: {report.version}",
        f"Passed: {report.passed}",
        f"Status: {report.status}",
        f"Report id: {report.report_id}",
        "",
        "Provider candidate:",
        f"- Provider mode: {report.provider_mode}",
        f"- Provider result status: {report.provider_result_status}",
        f"- Provider safety reason: {report.provider_safety_reason}",
        "",
        "Registry / handler map:",
        f"- Registry valid: {report.registry_valid}",
        f"- Registry adapter version: {report.registry_adapter_version}",
        f"- Handler map count: {report.handler_map_count}",
        f"- Handler map contains step: {report.handler_map_contains_step}",
        "",
        "Plan:",
        f"- Plan valid: {report.plan_valid}",
        f"- Plan id: {report.plan_id}",
        f"- Selected step id: {report.selected_step_id}",
        f"- Selected step type: {report.selected_step_type}",
        "",
        "Execution:",
        f"- Execution valid: {report.execution_valid}",
        f"- Execution id: {report.execution_id}",
        f"- Execution status: {report.execution_status}",
        f"- Executed exactly one step: {report.executed_exactly_one_step}",
        f"- Selected step executed: {report.selected_step_executed}",
        f"- Handler id: {report.handler_id}",
        f"- Result ref: {report.result_ref}",
        "",
        "Visible material:",
        f"- Valid: {report.visible_material_valid}",
        f"- Status: {report.visible_material_status}",
        f"- Holder key: {report.visible_material_holder_key}",
        f"- Holder has visible material: {report.holder_has_visible_material}",
        f"- Provider output remains untrusted: {report.provider_output_remains_untrusted}",
        f"- Requires later consumption handler: {report.requires_later_runtime_handler_for_consumption}",
        "",
        "Protected boundaries:",
        f"- Scans runtime state: {report.scans_runtime_state}",
        f"- Chooses next step: {report.chooses_next_step}",
        f"- Runs loop: {report.runs_loop}",
        f"- Consumes child answers: {report.consumes_child_answers}",
        f"- Completes child-question prerequisites: {report.completes_child_question_prerequisites}",
        f"- Rolls prerequisite readiness: {report.rolls_prerequisite_readiness}",
        f"- Marks workflow ready: {report.marks_workflow_ready}",
        f"- Mutates workflow: {report.mutates_workflow}",
        f"- Mutates node metadata: {report.mutates_node_metadata}",
        f"- Creates RuntimeTasks: {report.creates_runtime_tasks}",
        f"- Mutates RuntimeTopology: {report.mutates_runtime_topology}",
        f"- Mutates ObjectiveTree structure: {report.mutates_objective_tree_structure}",
        f"- Calls live provider: {report.calls_live_provider}",
        f"- Routes/controls Judgment: {report.routes_or_controls_judgment}",
        f"- Organic growth enabled: {report.organic_growth_enabled}",
    ]

    if report.message:
        lines.extend(["", "Message:", report.message])

    if report.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in report.blocking_flags)

    if report.warning_flags:
        lines.extend(["", "Warning flags:"])
        lines.extend(f"- {flag}" for flag in report.warning_flags)

    return "\n".join(lines).strip()