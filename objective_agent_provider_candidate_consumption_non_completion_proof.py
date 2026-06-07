from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any

from objective_agent_answer_shaped_artifact import (
    OBJECTIVE_AGENT_ANSWER_SHAPED_ARTIFACT_STATUS_NORMALIZED,
    validate_answer_shaped_artifact,
)
from objective_agent_provider_candidate_consumption import (
    DEFAULT_PROVIDER_CANDIDATE_ANSWER_SHAPED_ARTIFACT_HOLDER_KEY,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_HANDLER_ID,
)
from objective_agent_provider_candidate_consumption_registry_adapter import (
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_REGISTRY_ADAPTER_STATUS_READY,
    build_provider_candidate_consumption_registry_adapter_report,
    make_provider_candidate_consumption_handler_registry,
    validate_provider_candidate_consumption_registry_adapter_report,
)
from objective_agent_provider_candidate_runtime_intake import (
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_INTAKE_VERSION,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_TARGET_CHILD_ANSWER,
)
from objective_agent_provider_candidate_runtime_visibility_handler import (
    DEFAULT_PROVIDER_CANDIDATE_VISIBLE_MATERIAL_HOLDER_KEY,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBLE_MATERIAL_KIND,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBLE_MATERIAL_STATUS_VISIBLE,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBLE_MATERIAL_VERSION,
    ObjectiveAgentProviderCandidateRuntimeVisibleMaterial,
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
    OBJECTIVE_AGENT_RUNTIME_PLAN_KIND,
    OBJECTIVE_AGENT_RUNTIME_PLAN_STATUS_PLANNED,
    OBJECTIVE_AGENT_RUNTIME_PLANNER_VERSION,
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
# PROJECT CRANKSHAFT V5.33.5
# PROVIDER CANDIDATE CONSUMPTION NON-COMPLETION PROOF
# ============================================================
#
# What this module does:
# - Builds a smoke-safe runtime-visible provider candidate fixture.
# - Registers the V5.33 provider candidate consumption handler.
# - Executes exactly one planned runtime step through the one-step executor.
# - Confirms an answer-shaped artifact is stored.
# - Proves that artifact creation is not child-answer consumption,
#   prerequisite completion, readiness rollup, workflow-ready marking,
#   trusted-state mutation, ObjectiveTree mutation, RuntimeTask creation,
#   RuntimeTopology mutation, live provider use, Judgment control, or
#   organic growth.
#
# Boundary:
# - Proof/report only.
# - Does not create child-answer packets.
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


OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_NON_COMPLETION_PROOF_VERSION = (
    "v5_33_5_provider_candidate_consumption_non_completion_proof"
)

OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_NON_COMPLETION_PROOF_KIND = (
    "objective_agent_provider_candidate_consumption_non_completion_proof"
)

OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_NON_COMPLETION_PROOF_STATUS_PASSED = (
    "provider_candidate_consumption_non_completion_proof_passed"
)
OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_NON_COMPLETION_PROOF_STATUS_BLOCKED = (
    "provider_candidate_consumption_non_completion_proof_blocked"
)


@dataclass(frozen=True)
class ObjectiveAgentProviderCandidateConsumptionNonCompletionProofReport:
    version: str
    passed: bool

    report_id: str
    report_kind: str
    status: str

    registry_adapter_ready: bool = False
    registry_valid: bool = False
    handler_map_contains_step: bool = False
    handler_id: str = ""

    plan_valid: bool = False
    execution_valid: bool = False
    execution_status: str = ""
    executed_exactly_one_step: bool = False

    holder_has_answer_shaped_artifact: bool = False
    artifact_valid: bool = False
    artifact_status: str = ""
    artifact_id: str = ""
    artifact_source_visible_material_id: str = ""
    artifact_trust_level: str = ""

    # Confirmed allowed outcome.
    creates_answer_shaped_artifact: bool = True
    stores_artifact_in_safe_holder: bool = True

    # Explicit non-actions.
    creates_child_answer_packet: bool = False
    consumes_child_answers: bool = False
    completes_child_question_prerequisites: bool = False
    rolls_prerequisite_readiness: bool = False
    builds_uphill_answers: bool = False
    consumes_uphill_answers: bool = False
    marks_workflow_ready: bool = False

    # Protected boundaries.
    accepts_provider_output_as_trusted_state: bool = False
    mutates_trusted_state: bool = False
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
class ObjectiveAgentProviderCandidateConsumptionNonCompletionProofValidation:
    version: str
    is_valid: bool

    report_id: str = ""

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def make_provider_candidate_consumption_non_completion_visible_material_fixture(
    *,
    visible_material_id: str = "v5_33_5_visible_provider_candidate",
) -> ObjectiveAgentProviderCandidateRuntimeVisibleMaterial:
    return ObjectiveAgentProviderCandidateRuntimeVisibleMaterial(
        version=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBLE_MATERIAL_VERSION,
        visible=True,
        visible_material_id=visible_material_id,
        visible_material_kind=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBLE_MATERIAL_KIND,
        status=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBLE_MATERIAL_STATUS_VISIBLE,
        intake_id="v5_33_5_runtime_intake_packet",
        intake_version=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_INTAKE_VERSION,
        runtime_target=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_TARGET_CHILD_ANSWER,
        intended_runtime_handler="v5_33_provider_candidate_consumption_handler",
        candidate_material_id="v5_33_5_candidate_material",
        review_id="v5_33_5_review_gate",
        review_decision="accept_for_runtime_consideration",
        probe_report_id="v5_33_5_probe_report",
        provider_mode="deterministic",
        provider_name="deterministic_fixture",
        model_name="fixture_model",
        provider_result_id="v5_33_5_provider_result",
        provider_result_status="provider_result_success",
        provider_safety_reason="none",
        budget_trace_id="v5_33_5_budget_trace",
        provider_text_preview=(
            "Provider-derived visible material for V5.33.5 non-completion proof."
        ),
        structured_payload_keys=["answer", "summary"],
        prompt_token_estimate=133,
        provider_was_called=False,
        eligible_for_later_runtime_handler=True,
        runtime_handler_required_for_state_change=True,
        provider_output_remains_untrusted=True,
        runtime_visible_material_only=True,
        visibility_created_by_explicit_handler=True,
        preserves_intake_refs=True,
        preserves_review_refs=True,
        preserves_candidate_material_refs=True,
        preserves_provider_result_refs=True,
        preserves_provider_safety_refs=True,
        preserves_budget_trace_refs=True,
        requires_later_runtime_handler_for_consumption=True,
        accepted_as_trusted_state=False,
        consumes_child_answers=False,
        completes_child_question_prerequisites=False,
        rolls_prerequisite_readiness=False,
        builds_uphill_answers=False,
        consumes_uphill_answers=False,
        marks_workflow_ready=False,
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
        message="Runtime-visible provider candidate material fixture.",
    )


def _make_v5_33_5_runtime_step():
    return make_objective_agent_runtime_step(
        step_id="v5_33_5_provider_candidate_consumption_step",
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION,
        title="V5.33.5 provider candidate consumption non-completion proof",
        rationale=(
            "Run provider candidate consumption handler to create an "
            "answer-shaped artifact only."
        ),
        status=OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_PLANNED,
        source_refs=[DEFAULT_PROVIDER_CANDIDATE_VISIBLE_MATERIAL_HOLDER_KEY],
        target_refs=[DEFAULT_PROVIDER_CANDIDATE_ANSWER_SHAPED_ARTIFACT_HOLDER_KEY],
        expected_mutation=make_runtime_step_expected_mutation(
            mutation_kind="provider_candidate_consumption_non_completion_proof",
            mutation_summary=(
                "Create answer-shaped artifact only; do not create child-answer "
                "packets, consume child answers, complete prerequisites, or roll readiness."
            ),
            expected_result_ref=DEFAULT_PROVIDER_CANDIDATE_ANSWER_SHAPED_ARTIFACT_HOLDER_KEY,
            expected_completion_signal="answer_shaped_artifact_only",
        ),
        boundary=make_runtime_step_boundary(),
        eligible=True,
        eligibility_reason=(
            "Provider candidate visible material is available for answer-shaped "
            "artifact creation only."
        ),
        priority=10,
        stop_behavior="pause_after_step",
        pause_after_step=True,
        created_at="2026-06-07T00:00:00+00:00",
    )


def _make_v5_33_5_plan(step) -> ObjectiveAgentRuntimeStepPlan:
    return ObjectiveAgentRuntimeStepPlan(
        version=OBJECTIVE_AGENT_RUNTIME_PLANNER_VERSION,
        planned=True,
        plan_id="v5_33_5_provider_candidate_consumption_plan",
        plan_kind=OBJECTIVE_AGENT_RUNTIME_PLAN_KIND,
        status=OBJECTIVE_AGENT_RUNTIME_PLAN_STATUS_PLANNED,
        scan_id="v5_33_5_manual_consumption_scan",
        scanner_version="manual_v5_33_5_non_completion_proof",
        selected_step=step,
        selected_step_id=step.step_id,
        selected_step_type=step.step_type,
        selected_step_priority=step.priority,
        candidate_step_count=1,
        eligible_step_count=1,
        skipped_step_count=0,
        selection_rationale=(
            "Manual proof plan selects the provider candidate consumption step."
        ),
        message=(
            "Provider candidate consumption non-completion proof plan selected one step."
        ),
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


def run_provider_candidate_consumption_non_completion_proof(
    *,
    report_id: str = "v5_33_5_provider_candidate_consumption_non_completion_proof",
) -> ObjectiveAgentProviderCandidateConsumptionNonCompletionProofReport:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    holder: dict[str, Any] = {
        DEFAULT_PROVIDER_CANDIDATE_VISIBLE_MATERIAL_HOLDER_KEY: (
            make_provider_candidate_consumption_non_completion_visible_material_fixture()
        ),
    }

    registry_adapter_report = build_provider_candidate_consumption_registry_adapter_report(
        holder=holder,
    )
    registry_adapter_validation = validate_provider_candidate_consumption_registry_adapter_report(
        registry_adapter_report
    )

    if not registry_adapter_validation.is_valid:
        blocking_flags.extend(
            f"registry_adapter:{flag}"
            for flag in registry_adapter_validation.blocking_flags
        )

    registry = make_provider_candidate_consumption_handler_registry(holder=holder)
    registry_blockers = validate_runtime_handler_registry(registry)

    handler_map = export_executor_step_handler_map(registry=registry)
    step = _make_v5_33_5_runtime_step()
    plan = _make_v5_33_5_plan(step)

    plan_blockers = validate_runtime_step_plan(plan)

    execution = execute_planned_runtime_step(
        plan=plan,
        step_handlers=handler_map,
        execution_id="v5_33_5_provider_candidate_consumption_execution",
    )
    execution_blockers = validate_runtime_step_execution_result(execution)

    artifact = holder.get(DEFAULT_PROVIDER_CANDIDATE_ANSWER_SHAPED_ARTIFACT_HOLDER_KEY)
    artifact_validation = validate_answer_shaped_artifact(artifact)

    warning_flags.extend(
        f"answer_shaped_artifact:{flag}"
        for flag in artifact_validation.warning_flags
    )

    blocking_flags.extend(f"runtime_handler_registry:{flag}" for flag in registry_blockers)
    blocking_flags.extend(f"runtime_step_plan:{flag}" for flag in plan_blockers)
    blocking_flags.extend(
        f"runtime_step_execution:{flag}" for flag in execution_blockers
    )
    blocking_flags.extend(
        f"answer_shaped_artifact:{flag}"
        for flag in artifact_validation.blocking_flags
    )

    if OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION not in handler_map:
        blocking_flags.append("provider_candidate_consumption_handler_map_missing_step")

    if artifact is None:
        blocking_flags.append("missing_answer_shaped_artifact_after_execution")

    if execution.status != OBJECTIVE_AGENT_RUNTIME_EXECUTION_STATUS_EXECUTED:
        blocking_flags.append("provider_candidate_consumption_step_not_executed")

    if execution.handler_id != OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_HANDLER_ID:
        blocking_flags.append("unexpected_provider_candidate_consumption_handler_id")

    if not execution.executes_exactly_one_step:
        blocking_flags.append("provider_candidate_consumption_must_execute_exactly_one_step")

    if not execution.selected_step_executed:
        blocking_flags.append("provider_candidate_consumption_selected_step_not_executed")

    handler_result = execution.handler_result

    if handler_result is None:
        blocking_flags.append("missing_provider_candidate_consumption_handler_result")
    else:
        if handler_result.mutated_agent_registry:
            blocking_flags.append("handler_may_not_mutate_agent_registry")
        if handler_result.mutated_leaf_registry:
            blocking_flags.append("handler_may_not_mutate_leaf_registry")
        if handler_result.mutated_workflow:
            blocking_flags.append("handler_may_not_mutate_workflow")
        if handler_result.mutated_node_metadata:
            blocking_flags.append("handler_may_not_mutate_node_metadata")
        if handler_result.created_runtime_tasks:
            blocking_flags.append("handler_may_not_create_runtime_tasks")
        if handler_result.mutated_runtime_topology:
            blocking_flags.append("handler_may_not_mutate_runtime_topology")
        if handler_result.mutated_objective_tree_structure:
            blocking_flags.append("handler_may_not_mutate_objective_tree_structure")
        if handler_result.started_recursive_execution:
            blocking_flags.append("handler_may_not_start_recursive_execution")
        if handler_result.called_live_provider:
            blocking_flags.append("handler_may_not_call_live_provider")
        if handler_result.routed_or_controlled_judgment:
            blocking_flags.append("handler_may_not_route_or_control_judgment")

        metadata = dict(handler_result.metadata or {})

        if metadata.get("creates_child_answer_packet") is not False:
            blocking_flags.append("handler_metadata_must_not_create_child_answer_packet")
        if metadata.get("consumes_child_answers") is not False:
            blocking_flags.append("handler_metadata_must_not_consume_child_answers")
        if metadata.get("completes_child_question_prerequisites") is not False:
            blocking_flags.append("handler_metadata_must_not_complete_prerequisites")
        if metadata.get("rolls_prerequisite_readiness") is not False:
            blocking_flags.append("handler_metadata_must_not_roll_readiness")
        if metadata.get("marks_workflow_ready") is not False:
            blocking_flags.append("handler_metadata_must_not_mark_workflow_ready")

    if artifact is not None:
        if artifact.status != OBJECTIVE_AGENT_ANSWER_SHAPED_ARTIFACT_STATUS_NORMALIZED:
            blocking_flags.append("answer_shaped_artifact_must_be_normalized")

        if artifact.creates_child_answer_packet:
            blocking_flags.append("artifact_may_not_create_child_answer_packet")
        if artifact.consumes_child_answers:
            blocking_flags.append("artifact_may_not_consume_child_answers")
        if artifact.completes_child_question_prerequisites:
            blocking_flags.append("artifact_may_not_complete_prerequisites")
        if artifact.rolls_prerequisite_readiness:
            blocking_flags.append("artifact_may_not_roll_readiness")
        if artifact.builds_uphill_answers:
            blocking_flags.append("artifact_may_not_build_uphill_answers")
        if artifact.consumes_uphill_answers:
            blocking_flags.append("artifact_may_not_consume_uphill_answers")
        if artifact.marks_workflow_ready:
            blocking_flags.append("artifact_may_not_mark_workflow_ready")
        if artifact.accepted_as_trusted_state:
            blocking_flags.append("artifact_may_not_accept_provider_output_as_trusted_state")
        if artifact.mutates_trusted_state:
            blocking_flags.append("artifact_may_not_mutate_trusted_state")
        if artifact.mutates_agent_registry:
            blocking_flags.append("artifact_may_not_mutate_agent_registry")
        if artifact.mutates_workflow:
            blocking_flags.append("artifact_may_not_mutate_workflow")
        if artifact.mutates_node_metadata:
            blocking_flags.append("artifact_may_not_mutate_node_metadata")
        if artifact.creates_runtime_tasks:
            blocking_flags.append("artifact_may_not_create_runtime_tasks")
        if artifact.mutates_runtime_topology:
            blocking_flags.append("artifact_may_not_mutate_runtime_topology")
        if artifact.mutates_objective_tree_structure:
            blocking_flags.append("artifact_may_not_mutate_objective_tree_structure")
        if artifact.recursive_execution_started:
            blocking_flags.append("artifact_may_not_start_recursive_execution")
        if artifact.calls_live_provider:
            blocking_flags.append("artifact_may_not_call_live_provider")
        if artifact.routes_or_controls_judgment:
            blocking_flags.append("artifact_may_not_route_or_control_judgment")
        if artifact.organic_growth_enabled:
            blocking_flags.append("artifact_may_not_enable_organic_growth")

    passed = bool(
        not blocking_flags
        and registry_adapter_report.status
        == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_REGISTRY_ADAPTER_STATUS_READY
        and not registry_blockers
        and OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION in handler_map
        and not plan_blockers
        and not execution_blockers
        and execution.executed
        and execution.status == OBJECTIVE_AGENT_RUNTIME_EXECUTION_STATUS_EXECUTED
        and execution.executes_exactly_one_step
        and execution.selected_step_executed
        and execution.handler_result is not None
        and execution.handler_result.succeeded
        and artifact is not None
        and artifact_validation.is_valid
        and artifact.status == OBJECTIVE_AGENT_ANSWER_SHAPED_ARTIFACT_STATUS_NORMALIZED
    )

    return ObjectiveAgentProviderCandidateConsumptionNonCompletionProofReport(
        version=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_NON_COMPLETION_PROOF_VERSION,
        passed=passed,
        report_id=_clean_text(report_id)
        or "provider_candidate_consumption_non_completion_proof",
        report_kind=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_NON_COMPLETION_PROOF_KIND,
        status=(
            OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_NON_COMPLETION_PROOF_STATUS_PASSED
            if passed
            else OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_NON_COMPLETION_PROOF_STATUS_BLOCKED
        ),
        registry_adapter_ready=(
            registry_adapter_report.status
            == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_REGISTRY_ADAPTER_STATUS_READY
        ),
        registry_valid=not registry_blockers,
        handler_map_contains_step=(
            OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION in handler_map
        ),
        handler_id=execution.handler_id,
        plan_valid=not plan_blockers,
        execution_valid=not execution_blockers,
        execution_status=execution.status,
        executed_exactly_one_step=execution.executes_exactly_one_step,
        holder_has_answer_shaped_artifact=artifact is not None,
        artifact_valid=artifact_validation.is_valid,
        artifact_status=_clean_text(getattr(artifact, "status", "")),
        artifact_id=_clean_text(getattr(artifact, "artifact_id", "")),
        artifact_source_visible_material_id=_clean_text(
            getattr(artifact, "source_visible_material_id", "")
        ),
        artifact_trust_level=_clean_text(getattr(artifact, "trust_level", "")),
        creates_answer_shaped_artifact=True,
        stores_artifact_in_safe_holder=True,
        creates_child_answer_packet=False,
        consumes_child_answers=False,
        completes_child_question_prerequisites=False,
        rolls_prerequisite_readiness=False,
        builds_uphill_answers=False,
        consumes_uphill_answers=False,
        marks_workflow_ready=False,
        accepts_provider_output_as_trusted_state=False,
        mutates_trusted_state=False,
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
            "Provider candidate consumption produced an answer-shaped artifact without completing workflow state."
            if passed
            else "Provider candidate consumption non-completion proof was blocked."
        ),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
        metadata={
            "executor_version": OBJECTIVE_AGENT_RUNTIME_EXECUTOR_VERSION,
            "answer_shaped_artifact_holder_key": (
                DEFAULT_PROVIDER_CANDIDATE_ANSWER_SHAPED_ARTIFACT_HOLDER_KEY
            ),
        },
    )


def validate_provider_candidate_consumption_non_completion_proof_report(
    report: ObjectiveAgentProviderCandidateConsumptionNonCompletionProofReport | None,
) -> ObjectiveAgentProviderCandidateConsumptionNonCompletionProofValidation:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    if report is None:
        return ObjectiveAgentProviderCandidateConsumptionNonCompletionProofValidation(
            version=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_NON_COMPLETION_PROOF_VERSION,
            is_valid=False,
            blocking_flags=[
                "missing_provider_candidate_consumption_non_completion_proof_report"
            ],
        )

    if report.version != OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_NON_COMPLETION_PROOF_VERSION:
        blocking_flags.append(
            "invalid_provider_candidate_consumption_non_completion_proof_version"
        )

    if not _clean_text(report.report_id):
        blocking_flags.append(
            "missing_provider_candidate_consumption_non_completion_proof_report_id"
        )

    if report.report_kind != OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_NON_COMPLETION_PROOF_KIND:
        blocking_flags.append("invalid_provider_candidate_consumption_non_completion_proof_kind")

    if report.passed:
        if report.status != OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_NON_COMPLETION_PROOF_STATUS_PASSED:
            blocking_flags.append("passed_non_completion_proof_must_have_passed_status")

        if not report.registry_adapter_ready:
            blocking_flags.append("passed_non_completion_proof_requires_ready_registry_adapter")

        if not report.registry_valid:
            blocking_flags.append("passed_non_completion_proof_requires_valid_registry")

        if not report.handler_map_contains_step:
            blocking_flags.append("passed_non_completion_proof_requires_handler_map_step")

        if not report.plan_valid:
            blocking_flags.append("passed_non_completion_proof_requires_valid_plan")

        if not report.execution_valid:
            blocking_flags.append("passed_non_completion_proof_requires_valid_execution")

        if report.execution_status != OBJECTIVE_AGENT_RUNTIME_EXECUTION_STATUS_EXECUTED:
            blocking_flags.append("passed_non_completion_proof_requires_executed_status")

        if not report.executed_exactly_one_step:
            blocking_flags.append("passed_non_completion_proof_requires_exactly_one_step")

        if not report.holder_has_answer_shaped_artifact:
            blocking_flags.append("passed_non_completion_proof_requires_artifact_in_holder")

        if not report.artifact_valid:
            blocking_flags.append("passed_non_completion_proof_requires_valid_artifact")

        if report.artifact_status != OBJECTIVE_AGENT_ANSWER_SHAPED_ARTIFACT_STATUS_NORMALIZED:
            blocking_flags.append("passed_non_completion_proof_requires_normalized_artifact")

    if not report.passed:
        if report.status != OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_NON_COMPLETION_PROOF_STATUS_BLOCKED:
            blocking_flags.append("blocked_non_completion_proof_must_have_blocked_status")

    required_true_flags = {
        "creates_answer_shaped_artifact": report.creates_answer_shaped_artifact,
        "stores_artifact_in_safe_holder": report.stores_artifact_in_safe_holder,
    }

    for flag_name, flag_value in required_true_flags.items():
        if flag_value is not True:
            blocking_flags.append(f"non_completion_proof_requires_{flag_name}")

    forbidden_true_flags = {
        "creates_child_answer_packet": report.creates_child_answer_packet,
        "consumes_child_answers": report.consumes_child_answers,
        "completes_child_question_prerequisites": report.completes_child_question_prerequisites,
        "rolls_prerequisite_readiness": report.rolls_prerequisite_readiness,
        "builds_uphill_answers": report.builds_uphill_answers,
        "consumes_uphill_answers": report.consumes_uphill_answers,
        "marks_workflow_ready": report.marks_workflow_ready,
        "accepts_provider_output_as_trusted_state": (
            report.accepts_provider_output_as_trusted_state
        ),
        "mutates_trusted_state": report.mutates_trusted_state,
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
            blocking_flags.append(f"non_completion_proof_may_not_{flag_name}")

    blocking_flags.extend(report.blocking_flags)
    warning_flags.extend(report.warning_flags)

    return ObjectiveAgentProviderCandidateConsumptionNonCompletionProofValidation(
        version=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_NON_COMPLETION_PROOF_VERSION,
        is_valid=not blocking_flags,
        report_id=report.report_id,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )