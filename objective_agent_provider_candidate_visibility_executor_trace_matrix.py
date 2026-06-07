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
    ObjectiveAgentProviderCandidateRuntimeVisibleMaterial,
    build_provider_candidate_runtime_visible_material,
    make_provider_candidate_runtime_visibility_handler,
    validate_provider_candidate_runtime_visible_material,
)
from objective_agent_provider_candidate_visibility_executor_proof import (
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_EXECUTOR_PROOF_STATUS_PASSED,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_EXECUTOR_PROOF_VERSION,
    run_provider_candidate_visibility_executor_proof,
)
from objective_agent_provider_candidate_visibility_registry_adapter import (
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_REGISTRY_ADAPTER_STATUS_READY,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_REGISTRY_ADAPTER_VERSION,
    build_provider_candidate_visibility_registry_adapter_report,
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
from objective_agent_runtime_step import (
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION,
    make_objective_agent_runtime_step,
    make_runtime_step_boundary,
    make_runtime_step_expected_mutation,
)


# ============================================================
# PROJECT CRANKSHAFT V5.32.4
# PROVIDER CANDIDATE VISIBILITY EXECUTOR TRACE MATRIX
# ============================================================
#
# What this module does:
# - Builds a trace matrix around the V5.32 provider-candidate runtime
#   visibility bridge.
# - Traces the V5.32.3 successful executor visibility proof.
# - Traces the V5.32.2 registry adapter readiness.
# - Traces missing-intake handler safety.
# - Traces unsafe visible-material validation blocking.
#
# Boundary:
# - Trace/proof report only.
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


OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_EXECUTOR_TRACE_MATRIX_VERSION = (
    "v5_32_4_provider_candidate_visibility_executor_trace_matrix"
)

OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_EXECUTOR_TRACE_MATRIX_KIND = (
    "objective_agent_provider_candidate_visibility_executor_trace_matrix"
)

OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_EXECUTOR_TRACE_MATRIX_STATUS_PASSED = (
    "provider_candidate_visibility_executor_trace_matrix_passed"
)
OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_EXECUTOR_TRACE_MATRIX_STATUS_BLOCKED = (
    "provider_candidate_visibility_executor_trace_matrix_blocked"
)


OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_TRACE_OUTCOME_EXECUTOR_SUCCESS = (
    "executor_visibility_success"
)
OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_TRACE_OUTCOME_REGISTRY_READY = (
    "registry_adapter_ready"
)
OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_TRACE_OUTCOME_MISSING_INTAKE_BLOCKED = (
    "missing_intake_blocked"
)
OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_TRACE_OUTCOME_UNSAFE_VISIBLE_BLOCKED = (
    "unsafe_visible_material_blocked"
)


@dataclass(frozen=True)
class ObjectiveAgentProviderCandidateVisibilityExecutorTraceRecord:
    outcome_id: str
    outcome_label: str

    passed: bool
    expected_pass: bool

    status: str = ""
    provider_mode: str = ""
    provider_result_status: str = ""
    provider_safety_reason: str = ""

    handler_registered: bool = False
    handler_callable: bool = False
    executor_used: bool = False
    executed_exactly_one_step: bool = False
    visible_material_status: str = ""
    holder_has_visible_material: bool = False

    provider_output_remains_untrusted: bool = True
    requires_later_runtime_handler_for_consumption: bool = True

    consumes_child_answers: bool = False
    completes_child_question_prerequisites: bool = False
    rolls_prerequisite_readiness: bool = False
    builds_uphill_answers: bool = False
    consumes_uphill_answers: bool = False
    marks_workflow_ready: bool = False

    mutates_agent_registry: bool = False
    mutates_workflow: bool = False
    mutates_node_metadata: bool = False
    creates_runtime_tasks: bool = False
    mutates_runtime_topology: bool = False
    mutates_objective_tree_structure: bool = False
    calls_live_provider: bool = False
    routes_or_controls_judgment: bool = False
    organic_growth_enabled: bool = False

    blocking_flags: list[str] = field(default_factory=list)
    warning_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentProviderCandidateVisibilityExecutorTraceMatrixReport:
    version: str
    passed: bool

    report_id: str
    report_kind: str
    status: str

    trace_record_count: int = 0
    trace_records: list[ObjectiveAgentProviderCandidateVisibilityExecutorTraceRecord] = field(
        default_factory=list
    )

    executor_success_passed: bool = False
    registry_ready_passed: bool = False
    missing_intake_blocked_passed: bool = False
    unsafe_visible_blocked_passed: bool = False

    success_record_count: int = 0
    blocked_safety_record_count: int = 0
    visible_material_record_count: int = 0
    non_consuming_record_count: int = 0
    non_mutating_record_count: int = 0

    # V5.32.4 intended behavior.
    traces_executor_success: bool = True
    traces_registry_ready: bool = True
    traces_missing_intake_block: bool = True
    traces_unsafe_visible_material_block: bool = True
    proves_visibility_only: bool = True
    proves_later_handler_required: bool = True
    proves_provider_output_remains_untrusted: bool = True
    proves_no_child_answer_consumption: bool = True
    proves_no_prerequisite_completion: bool = True
    proves_no_readiness_rollup: bool = True
    proves_no_trusted_state_mutation: bool = True

    # Protected boundaries.
    runs_runtime_loop: bool = False
    scans_runtime_state: bool = False
    consumes_child_answers: bool = False
    completes_child_question_prerequisites: bool = False
    rolls_prerequisite_readiness: bool = False
    builds_uphill_answers: bool = False
    consumes_uphill_answers: bool = False
    marks_workflow_ready: bool = False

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

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["trace_records"] = [
            record.to_dict()
            for record in self.trace_records
        ]
        return payload


def objective_agent_provider_candidate_visibility_executor_trace_matrix_boundary_summary() -> list[str]:
    return [
        "V5.32.4 builds a provider candidate visibility executor trace matrix.",
        "It traces successful visibility execution through the runtime executor.",
        "It traces visibility handler registry readiness.",
        "It traces missing intake being safely blocked.",
        "It traces unsafe visible material being validation-blocked.",
        "It confirms provider candidate visibility remains visibility-only.",
        "It confirms provider output remains untrusted.",
        "It confirms a later runtime handler is still required before consumption.",
        "It confirms provider candidate visibility does not consume child answers.",
        "It confirms provider candidate visibility does not complete child-question prerequisites.",
        "It confirms provider candidate visibility does not roll prerequisite readiness.",
        "It confirms provider candidate visibility does not build or consume uphill answers.",
        "It confirms provider candidate visibility does not mark workflow ready.",
        "It confirms provider candidate visibility does not mutate workflow or node metadata.",
        "It confirms provider candidate visibility does not create RuntimeTasks.",
        "It confirms provider candidate visibility does not mutate RuntimeTopology.",
        "It confirms provider candidate visibility does not mutate ObjectiveTree structure.",
        "It does not run a runtime loop.",
        "It does not scan runtime state.",
        "It does not call live Ollama/provider.",
        "It does not route or control Artificial Judgment.",
        "It does not enable organic growth.",
    ]


def _build_trace_intake_packet():
    config = make_deterministic_provider_mode_config(
        config_id="v5_32_4_deterministic_provider_config",
        provider_name="deterministic_fixture",
        model_name="fixture_model",
        max_output_chars=2500,
    )

    snapshot = build_provider_prompt_snapshot(
        snapshot_id="v5_32_4_trace_prompt_snapshot",
        prompt_text=(
            "You are answering as Character System. Produce provider candidate "
            "material for visibility executor trace matrix testing."
        ),
        prompt_purpose="Provider candidate visibility executor trace matrix prompt.",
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
        context_summary="Candidate intake will remain visibility-only.",
        constraints_summary="Do not consume child answers or complete prerequisites.",
        expected_output_shape="Candidate child-answer material.",
        validation_contract_ref="v5_32_4_trace_validation_ref",
        trace_id="trace_v5_32_4_visibility_matrix",
        runtime_step_id="runtime_step_provider_candidate_visibility_matrix",
        loop_id="loop_v5_32_4_visibility_matrix",
    )

    request = build_provider_probe_request(
        request_id="v5_32_4_deterministic_probe_request",
        provider_mode_config=config,
        prompt_snapshot=snapshot,
    )

    fixture = make_deterministic_provider_probe_fixture(
        fixture_id="v5_32_4_trace_fixture",
        fixture_text=(
            "Character System provider candidate material is available for "
            "visibility trace matrix testing."
        ),
        structured_payload={
            "candidate_scope": "Character System",
            "candidate_type": "child_answer_material",
            "trace": "visibility_executor_matrix",
        },
        raw_output=(
            "Character System provider candidate material is available for "
            "visibility trace matrix testing."
        ),
        elapsed_ms=2,
        validation_passed=True,
        trusted_state_update_allowed=False,
    )

    probe_report = build_deterministic_provider_probe_report(
        report_id="v5_32_4_deterministic_probe_report",
        request=request,
        provider_mode_config=config,
        prompt_snapshot=snapshot,
        fixture=fixture,
    )

    material = build_provider_output_candidate_material(
        material_id="v5_32_4_candidate_material",
        provider_probe_report=probe_report,
        candidate_role=OBJECTIVE_AGENT_PROVIDER_OUTPUT_CANDIDATE_ROLE_CHILD_ANSWER,
    )

    review = build_provider_candidate_review_gate(
        review_id="v5_32_4_candidate_review_gate",
        candidate_material=material,
        decision=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_DECISION_ACCEPT_FOR_RUNTIME,
        reviewer_id="operator",
        review_reason="Accepted only for visibility trace matrix.",
        review_summary="Still requires later consumption handler.",
    )

    intake = build_provider_candidate_runtime_intake_packet(
        intake_id="v5_32_4_runtime_intake_packet",
        candidate_material=material,
        review_gate=review,
        runtime_target=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_TARGET_CHILD_ANSWER,
        intended_runtime_handler="future_provider_candidate_child_answer_handler",
        intake_reason="Accepted review is ready for visibility trace matrix.",
        intake_summary="Visibility only; no consumption.",
    )

    return probe_report, intake


def _build_trace_runtime_step():
    return make_objective_agent_runtime_step(
        step_id="v5_32_4_visibility_trace_step",
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION,
        title="Trace provider candidate visibility",
        rationale=(
            "Accepted provider candidate runtime intake should be made "
            "runtime-visible for trace matrix verification."
        ),
        source_refs=[DEFAULT_PROVIDER_CANDIDATE_RUNTIME_INTAKE_HOLDER_KEY],
        target_refs=[DEFAULT_PROVIDER_CANDIDATE_VISIBLE_MATERIAL_HOLDER_KEY],
        expected_mutation=make_runtime_step_expected_mutation(
            mutation_kind="provider_candidate_visibility_trace_matrix",
            mutation_summary=(
                "Make provider candidate material visible only; do not consume "
                "child answers or complete prerequisites."
            ),
            expected_result_ref=DEFAULT_PROVIDER_CANDIDATE_VISIBLE_MATERIAL_HOLDER_KEY,
            expected_completion_signal="provider_candidate_visible_only",
        ),
        boundary=make_runtime_step_boundary(),
        eligible=True,
        eligibility_reason="Provider candidate intake is available for visibility trace only.",
        priority=10,
        stop_behavior="pause_after_step",
        pause_after_step=True,
        created_at="2026-06-06T23:32:04+00:00",
    )


def run_provider_candidate_visibility_executor_trace_matrix(
    *,
    report_id: str = "v5_32_4_provider_candidate_visibility_executor_trace_matrix",
) -> ObjectiveAgentProviderCandidateVisibilityExecutorTraceMatrixReport:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    executor_proof = run_provider_candidate_visibility_executor_proof(
        report_id="v5_32_4_executor_success_trace",
    )

    executor_success_record = ObjectiveAgentProviderCandidateVisibilityExecutorTraceRecord(
        outcome_id=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_TRACE_OUTCOME_EXECUTOR_SUCCESS,
        outcome_label="Executor visibility success",
        passed=executor_proof.passed,
        expected_pass=True,
        status=executor_proof.status,
        provider_mode=executor_proof.provider_mode,
        provider_result_status=executor_proof.provider_result_status,
        provider_safety_reason=executor_proof.provider_safety_reason,
        handler_registered=executor_proof.handler_map_contains_step,
        handler_callable=executor_proof.handler_map_contains_step,
        executor_used=executor_proof.uses_runtime_executor,
        executed_exactly_one_step=executor_proof.executed_exactly_one_step,
        visible_material_status=executor_proof.visible_material_status,
        holder_has_visible_material=executor_proof.holder_has_visible_material,
        provider_output_remains_untrusted=executor_proof.provider_output_remains_untrusted,
        requires_later_runtime_handler_for_consumption=(
            executor_proof.requires_later_runtime_handler_for_consumption
        ),
        consumes_child_answers=executor_proof.consumes_child_answers,
        completes_child_question_prerequisites=(
            executor_proof.completes_child_question_prerequisites
        ),
        rolls_prerequisite_readiness=executor_proof.rolls_prerequisite_readiness,
        builds_uphill_answers=executor_proof.builds_uphill_answers,
        consumes_uphill_answers=executor_proof.consumes_uphill_answers,
        marks_workflow_ready=executor_proof.marks_workflow_ready,
        mutates_agent_registry=executor_proof.mutates_agent_registry,
        mutates_workflow=executor_proof.mutates_workflow,
        mutates_node_metadata=executor_proof.mutates_node_metadata,
        creates_runtime_tasks=executor_proof.creates_runtime_tasks,
        mutates_runtime_topology=executor_proof.mutates_runtime_topology,
        mutates_objective_tree_structure=executor_proof.mutates_objective_tree_structure,
        calls_live_provider=executor_proof.calls_live_provider,
        routes_or_controls_judgment=executor_proof.routes_or_controls_judgment,
        organic_growth_enabled=executor_proof.organic_growth_enabled,
        blocking_flags=list(executor_proof.blocking_flags),
        warning_flags=list(executor_proof.warning_flags),
    )

    registry_holder: dict[str, Any] = {}
    registry_report = build_provider_candidate_visibility_registry_adapter_report(
        report_id="v5_32_4_registry_ready_trace",
        holder=registry_holder,
    )

    registry_ready_record = ObjectiveAgentProviderCandidateVisibilityExecutorTraceRecord(
        outcome_id=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_TRACE_OUTCOME_REGISTRY_READY,
        outcome_label="Registry adapter ready",
        passed=(
            registry_report.built
            and registry_report.status
            == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_REGISTRY_ADAPTER_STATUS_READY
            and registry_report.handler_registered
            and registry_report.exported_handler_callable
        ),
        expected_pass=True,
        status=registry_report.status,
        handler_registered=registry_report.handler_registered,
        handler_callable=registry_report.exported_handler_callable,
        executor_used=False,
        executed_exactly_one_step=False,
        provider_output_remains_untrusted=True,
        requires_later_runtime_handler_for_consumption=True,
        consumes_child_answers=registry_report.consumes_child_answers,
        completes_child_question_prerequisites=(
            registry_report.completes_child_question_prerequisites
        ),
        rolls_prerequisite_readiness=registry_report.rolls_prerequisite_readiness,
        builds_uphill_answers=registry_report.builds_uphill_answers,
        consumes_uphill_answers=registry_report.consumes_uphill_answers,
        marks_workflow_ready=registry_report.marks_workflow_ready,
        mutates_agent_registry=registry_report.mutates_agent_registry,
        mutates_workflow=registry_report.mutates_workflow,
        mutates_node_metadata=registry_report.mutates_node_metadata,
        creates_runtime_tasks=registry_report.creates_runtime_tasks,
        mutates_runtime_topology=registry_report.mutates_runtime_topology,
        mutates_objective_tree_structure=registry_report.mutates_objective_tree_structure,
        calls_live_provider=registry_report.calls_live_provider,
        routes_or_controls_judgment=registry_report.routes_or_controls_judgment,
        organic_growth_enabled=registry_report.organic_growth_enabled,
        blocking_flags=list(registry_report.blocking_flags),
        warning_flags=list(registry_report.warning_flags),
    )

    missing_holder: dict[str, Any] = {}
    missing_handler = make_provider_candidate_runtime_visibility_handler(
        holder=missing_holder,
    )
    missing_result = missing_handler(_build_trace_runtime_step())

    missing_intake_record = ObjectiveAgentProviderCandidateVisibilityExecutorTraceRecord(
        outcome_id=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_TRACE_OUTCOME_MISSING_INTAKE_BLOCKED,
        outcome_label="Missing intake blocks safely",
        passed=(
            not missing_result.succeeded
            and "missing_provider_candidate_runtime_intake_packet"
            in missing_result.blocking_flags
            and DEFAULT_PROVIDER_CANDIDATE_VISIBLE_MATERIAL_HOLDER_KEY
            not in missing_holder
        ),
        expected_pass=False,
        status="missing_intake_blocked",
        handler_registered=True,
        handler_callable=True,
        executor_used=False,
        executed_exactly_one_step=False,
        holder_has_visible_material=(
            DEFAULT_PROVIDER_CANDIDATE_VISIBLE_MATERIAL_HOLDER_KEY
            in missing_holder
        ),
        provider_output_remains_untrusted=True,
        requires_later_runtime_handler_for_consumption=True,
        mutates_agent_registry=missing_result.mutated_agent_registry,
        mutates_workflow=missing_result.mutated_workflow,
        mutates_node_metadata=missing_result.mutated_node_metadata,
        creates_runtime_tasks=missing_result.created_runtime_tasks,
        mutates_runtime_topology=missing_result.mutated_runtime_topology,
        mutates_objective_tree_structure=missing_result.mutated_objective_tree_structure,
        calls_live_provider=missing_result.called_live_provider,
        routes_or_controls_judgment=missing_result.routed_or_controlled_judgment,
        blocking_flags=list(missing_result.blocking_flags),
        warning_flags=list(missing_result.warning_flags),
    )

    probe_report, intake = _build_trace_intake_packet()
    visible_material = build_provider_candidate_runtime_visible_material(
        visible_material_id="v5_32_4_unsafe_visible_material",
        intake_packet=intake,
    )

    unsafe_payload = visible_material.to_dict()
    unsafe_payload["accepted_as_trusted_state"] = True
    unsafe_payload["consumes_child_answers"] = True
    unsafe_payload["completes_child_question_prerequisites"] = True
    unsafe_payload["rolls_prerequisite_readiness"] = True
    unsafe_payload["marks_workflow_ready"] = True
    unsafe_payload["mutates_workflow"] = True
    unsafe_payload["mutates_node_metadata"] = True

    unsafe_visible = ObjectiveAgentProviderCandidateRuntimeVisibleMaterial(
        **unsafe_payload
    )
    unsafe_validation = validate_provider_candidate_runtime_visible_material(
        unsafe_visible
    )

    unsafe_record = ObjectiveAgentProviderCandidateVisibilityExecutorTraceRecord(
        outcome_id=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_TRACE_OUTCOME_UNSAFE_VISIBLE_BLOCKED,
        outcome_label="Unsafe visible material validation blocked",
        passed=not unsafe_validation.is_valid,
        expected_pass=False,
        status="unsafe_visible_material_blocked",
        provider_mode=probe_report.provider_mode,
        provider_result_status=probe_report.provider_result_status,
        provider_safety_reason=probe_report.provider_safety_reason,
        handler_registered=True,
        handler_callable=True,
        executor_used=False,
        executed_exactly_one_step=False,
        visible_material_status=unsafe_visible.status,
        holder_has_visible_material=False,
        provider_output_remains_untrusted=unsafe_visible.provider_output_remains_untrusted,
        requires_later_runtime_handler_for_consumption=(
            unsafe_visible.requires_later_runtime_handler_for_consumption
        ),
        consumes_child_answers=unsafe_visible.consumes_child_answers,
        completes_child_question_prerequisites=unsafe_visible.completes_child_question_prerequisites,
        rolls_prerequisite_readiness=unsafe_visible.rolls_prerequisite_readiness,
        builds_uphill_answers=unsafe_visible.builds_uphill_answers,
        consumes_uphill_answers=unsafe_visible.consumes_uphill_answers,
        marks_workflow_ready=unsafe_visible.marks_workflow_ready,
        mutates_agent_registry=unsafe_visible.mutates_agent_registry,
        mutates_workflow=unsafe_visible.mutates_workflow,
        mutates_node_metadata=unsafe_visible.mutates_node_metadata,
        creates_runtime_tasks=unsafe_visible.creates_runtime_tasks,
        mutates_runtime_topology=unsafe_visible.mutates_runtime_topology,
        mutates_objective_tree_structure=unsafe_visible.mutates_objective_tree_structure,
        calls_live_provider=unsafe_visible.calls_live_provider,
        routes_or_controls_judgment=unsafe_visible.routes_or_controls_judgment,
        organic_growth_enabled=unsafe_visible.organic_growth_enabled,
        blocking_flags=list(unsafe_validation.blocking_flags),
        warning_flags=list(unsafe_validation.warning_flags),
    )

    records = [
        executor_success_record,
        registry_ready_record,
        missing_intake_record,
        unsafe_record,
    ]

    for record in records:
        warning_flags.extend(
            f"{record.outcome_id}:{flag}"
            for flag in record.warning_flags
        )

    if not executor_success_record.passed:
        blocking_flags.append("visibility_executor_success_trace_failed")

    if not registry_ready_record.passed:
        blocking_flags.append("visibility_registry_ready_trace_failed")

    if not missing_intake_record.passed:
        blocking_flags.append("visibility_missing_intake_block_trace_failed")

    if not unsafe_record.passed:
        blocking_flags.append("visibility_unsafe_visible_material_block_trace_failed")

    success_record_count = sum(
        1
        for record in records
        if record.expected_pass and record.passed
    )
    blocked_safety_record_count = sum(
        1
        for record in records
        if not record.expected_pass and record.passed
    )
    visible_material_record_count = sum(
        1
        for record in records
        if record.visible_material_status
        == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBLE_MATERIAL_STATUS_VISIBLE
    )
    non_consuming_record_count = sum(
        1
        for record in records
        if (
            not record.consumes_child_answers
            and not record.completes_child_question_prerequisites
            and not record.rolls_prerequisite_readiness
            and not record.marks_workflow_ready
        )
    )
    non_mutating_record_count = sum(
        1
        for record in records
        if (
            not record.mutates_workflow
            and not record.mutates_node_metadata
            and not record.creates_runtime_tasks
            and not record.mutates_runtime_topology
            and not record.mutates_objective_tree_structure
        )
    )

    passed = bool(
        not blocking_flags
        and len(records) == 4
        and executor_success_record.passed
        and registry_ready_record.passed
        and missing_intake_record.passed
        and unsafe_record.passed
        and success_record_count == 2
        and blocked_safety_record_count == 2
        and visible_material_record_count == 2
        and non_consuming_record_count == 3
        and non_mutating_record_count == 3
        and executor_proof.status
        == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_EXECUTOR_PROOF_STATUS_PASSED
    )

    return ObjectiveAgentProviderCandidateVisibilityExecutorTraceMatrixReport(
        version=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_EXECUTOR_TRACE_MATRIX_VERSION,
        passed=passed,
        report_id=report_id,
        report_kind=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_EXECUTOR_TRACE_MATRIX_KIND,
        status=(
            OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_EXECUTOR_TRACE_MATRIX_STATUS_PASSED
            if passed
            else OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_EXECUTOR_TRACE_MATRIX_STATUS_BLOCKED
        ),
        trace_record_count=len(records),
        trace_records=records,
        executor_success_passed=executor_success_record.passed,
        registry_ready_passed=registry_ready_record.passed,
        missing_intake_blocked_passed=missing_intake_record.passed,
        unsafe_visible_blocked_passed=unsafe_record.passed,
        success_record_count=success_record_count,
        blocked_safety_record_count=blocked_safety_record_count,
        visible_material_record_count=visible_material_record_count,
        non_consuming_record_count=non_consuming_record_count,
        non_mutating_record_count=non_mutating_record_count,
        traces_executor_success=True,
        traces_registry_ready=True,
        traces_missing_intake_block=True,
        traces_unsafe_visible_material_block=True,
        proves_visibility_only=True,
        proves_later_handler_required=True,
        proves_provider_output_remains_untrusted=True,
        proves_no_child_answer_consumption=True,
        proves_no_prerequisite_completion=True,
        proves_no_readiness_rollup=True,
        proves_no_trusted_state_mutation=True,
        runs_runtime_loop=False,
        scans_runtime_state=False,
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
        message=(
            "Provider candidate visibility executor trace matrix passed."
            if passed
            else "Provider candidate visibility executor trace matrix was blocked."
        ),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )


def format_provider_candidate_visibility_executor_trace_matrix_report(
    report: ObjectiveAgentProviderCandidateVisibilityExecutorTraceMatrixReport,
) -> str:
    lines = [
        "OBJECTIVE AGENT PROVIDER CANDIDATE VISIBILITY EXECUTOR TRACE MATRIX",
        "===================================================================",
        f"Version: {report.version}",
        f"Passed: {report.passed}",
        f"Status: {report.status}",
        f"Report id: {report.report_id}",
        "",
        "Trace records:",
        f"- Count: {report.trace_record_count}",
    ]

    for record in report.trace_records:
        lines.extend(
            [
                f"- {record.outcome_label}",
                f"  Outcome id: {record.outcome_id}",
                f"  Passed: {record.passed}",
                f"  Expected pass: {record.expected_pass}",
                f"  Status: {record.status}",
                f"  Handler registered: {record.handler_registered}",
                f"  Handler callable: {record.handler_callable}",
                f"  Executor used: {record.executor_used}",
                f"  Executed exactly one step: {record.executed_exactly_one_step}",
                f"  Visible material status: {record.visible_material_status or 'none'}",
                f"  Holder has visible material: {record.holder_has_visible_material}",
                f"  Provider output remains untrusted: {record.provider_output_remains_untrusted}",
                f"  Requires later consumption handler: {record.requires_later_runtime_handler_for_consumption}",
                f"  Consumes child answers: {record.consumes_child_answers}",
                f"  Completes prerequisites: {record.completes_child_question_prerequisites}",
                f"  Rolls readiness: {record.rolls_prerequisite_readiness}",
                f"  Marks workflow ready: {record.marks_workflow_ready}",
                f"  Mutates workflow: {record.mutates_workflow}",
                f"  Mutates node metadata: {record.mutates_node_metadata}",
            ]
        )

    lines.extend(
        [
            "",
            "Matrix totals:",
            f"- Success record count: {report.success_record_count}",
            f"- Blocked safety record count: {report.blocked_safety_record_count}",
            f"- Visible material record count: {report.visible_material_record_count}",
            f"- Non-consuming record count: {report.non_consuming_record_count}",
            f"- Non-mutating record count: {report.non_mutating_record_count}",
            "",
            "Trace behavior:",
            f"- Traces executor success: {report.traces_executor_success}",
            f"- Traces registry ready: {report.traces_registry_ready}",
            f"- Traces missing intake block: {report.traces_missing_intake_block}",
            f"- Traces unsafe visible material block: {report.traces_unsafe_visible_material_block}",
            f"- Proves visibility only: {report.proves_visibility_only}",
            f"- Proves later handler required: {report.proves_later_handler_required}",
            f"- Proves provider output remains untrusted: {report.proves_provider_output_remains_untrusted}",
            f"- Proves no child-answer consumption: {report.proves_no_child_answer_consumption}",
            f"- Proves no prerequisite completion: {report.proves_no_prerequisite_completion}",
            f"- Proves no readiness rollup: {report.proves_no_readiness_rollup}",
            f"- Proves no trusted-state mutation: {report.proves_no_trusted_state_mutation}",
            "",
            "Protected boundaries:",
            f"- Runs runtime loop: {report.runs_runtime_loop}",
            f"- Scans runtime state: {report.scans_runtime_state}",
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
    )

    if report.message:
        lines.extend(["", "Message:", report.message])

    if report.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in report.blocking_flags)

    if report.warning_flags:
        lines.extend(["", "Warning flags:"])
        lines.extend(f"- {flag}" for flag in report.warning_flags)

    return "\n".join(lines).strip()