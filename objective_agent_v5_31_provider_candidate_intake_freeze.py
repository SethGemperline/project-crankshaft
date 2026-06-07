from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any

from objective_agent_deterministic_provider_probe import (
    build_deterministic_provider_probe_report,
    make_deterministic_provider_probe_fixture,
)
from objective_agent_provider_candidate_intake_non_consumption_proof import (
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_INTAKE_NON_CONSUMPTION_PROOF_STATUS_PASSED,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_INTAKE_NON_CONSUMPTION_PROOF_VERSION,
    run_provider_candidate_intake_non_consumption_proof,
)
from objective_agent_provider_candidate_intake_trace_matrix import (
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_INTAKE_TRACE_MATRIX_STATUS_PASSED,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_INTAKE_TRACE_MATRIX_VERSION,
    run_provider_candidate_intake_trace_matrix,
)
from objective_agent_provider_candidate_review_gate import (
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_DECISION_ACCEPT_FOR_RUNTIME,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_GATE_VERSION,
    build_provider_candidate_review_gate,
    validate_provider_candidate_review_gate,
)
from objective_agent_provider_candidate_runtime_intake import (
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_INTAKE_STATUS_BUILT,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_INTAKE_VERSION,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_TARGET_CHILD_ANSWER,
    build_provider_candidate_runtime_intake_packet,
    validate_provider_candidate_runtime_intake_packet,
)
from objective_agent_provider_modes import (
    make_deterministic_provider_mode_config,
)
from objective_agent_provider_output_candidate_material import (
    OBJECTIVE_AGENT_PROVIDER_OUTPUT_CANDIDATE_MATERIAL_STATUS_BUILT,
    OBJECTIVE_AGENT_PROVIDER_OUTPUT_CANDIDATE_MATERIAL_VERSION,
    OBJECTIVE_AGENT_PROVIDER_OUTPUT_CANDIDATE_ROLE_CHILD_ANSWER,
    build_provider_output_candidate_material,
    validate_provider_output_candidate_material,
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


# ============================================================
# PROJECT CRANKSHAFT V5.31.6
# PROVIDER CANDIDATE INTAKE BOUNDARY FREEZE
# ============================================================
#
# What this module does:
# - Freezes the V5.31 provider candidate intake boundary.
# - Confirms provider probe output can become untrusted candidate material.
# - Confirms candidate material can pass through a review gate.
# - Confirms accepted review can become a runtime-intake packet.
# - Confirms runtime intake remains packet-only and later-handler-only.
# - Confirms non-consumption and trace matrix proofs pass.
#
# Boundary:
# - Freeze/report validation only.
# - Does not execute runtime steps.
# - Does not scan, plan, or run the runtime loop.
# - Does not consume child answers.
# - Does not complete child-question prerequisites.
# - Does not roll prerequisite readiness.
# - Does not build or consume uphill answers.
# - Does not mutate ObjectiveAgent state.
# - Does not mutate workflow or node metadata.
# - Does not mutate ObjectiveTree structure.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not call live Ollama/provider.
# - Does not route or control Artificial Judgment.
# - Does not enable organic growth.
# - Does not make provider output trusted state.


OBJECTIVE_AGENT_V5_31_PROVIDER_CANDIDATE_INTAKE_FREEZE_VERSION = (
    "v5_31_6_provider_candidate_intake_boundary_freeze"
)

OBJECTIVE_AGENT_V5_31_PROVIDER_CANDIDATE_INTAKE_FREEZE_KIND = (
    "objective_agent_v5_31_provider_candidate_intake_boundary_freeze"
)

OBJECTIVE_AGENT_V5_31_PROVIDER_CANDIDATE_INTAKE_FREEZE_STATUS_PASSED = (
    "v5_31_provider_candidate_intake_freeze_passed"
)
OBJECTIVE_AGENT_V5_31_PROVIDER_CANDIDATE_INTAKE_FREEZE_STATUS_BLOCKED = (
    "v5_31_provider_candidate_intake_freeze_blocked"
)


@dataclass(frozen=True)
class ObjectiveAgentV531ProviderCandidateIntakeFreezeModuleRecord:
    slice_label: str
    module_name: str
    version: str
    purpose: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentV531ProviderCandidateIntakeFreezeReport:
    version: str
    passed: bool

    report_id: str
    report_kind: str
    status: str

    module_inventory_count: int = 0
    module_records: list[ObjectiveAgentV531ProviderCandidateIntakeFreezeModuleRecord] = field(
        default_factory=list
    )

    provider_mode: str = ""
    provider_result_status: str = ""
    provider_safety_reason: str = ""

    candidate_material_valid: bool = False
    candidate_material_status: str = ""
    candidate_material_version: str = ""
    candidate_material_untrusted: bool = True

    review_gate_valid: bool = False
    review_gate_version: str = ""
    review_decision: str = ""
    accepted_for_runtime_consideration: bool = False
    review_accepted_as_trusted_state: bool = False

    runtime_intake_valid: bool = False
    runtime_intake_status: str = ""
    runtime_intake_version: str = ""
    runtime_target: str = ""
    eligible_for_later_runtime_handler: bool = False
    runtime_handler_required_for_state_change: bool = True
    provider_output_remains_untrusted: bool = True

    non_consumption_proof_passed: bool = False
    trace_matrix_passed: bool = False
    trace_matrix_record_count: int = 0
    trace_matrix_built_intake_count: int = 0
    trace_matrix_blocked_intake_count: int = 0
    trace_matrix_unsafe_block_count: int = 0
    trace_matrix_non_consuming_record_count: int = 0

    # V5.31 intended behavior.
    freezes_candidate_material_contract: bool = True
    freezes_candidate_review_gate: bool = True
    freezes_runtime_intake_packet: bool = True
    freezes_non_consumption_proof: bool = True
    freezes_intake_trace_matrix: bool = True

    provider_output_can_become_candidate_material: bool = True
    candidate_material_can_be_reviewed: bool = True
    accepted_review_can_become_runtime_intake: bool = True
    runtime_intake_is_packet_only: bool = True
    later_runtime_handler_required: bool = True
    provider_output_untrusted_until_runtime_handler: bool = True

    proves_no_child_answer_consumption: bool = True
    proves_no_prerequisite_completion: bool = True
    proves_no_readiness_rollup: bool = True
    proves_no_workflow_ready_mark: bool = True
    proves_no_trusted_state_mutation: bool = True

    # Protected boundaries.
    consumes_child_answers: bool = False
    completes_child_question_prerequisites: bool = False
    rolls_prerequisite_readiness: bool = False
    builds_uphill_answers: bool = False
    consumes_uphill_answers: bool = False
    marks_workflow_ready: bool = False

    executes_runtime_step: bool = False
    scans_runtime_state: bool = False
    plans_runtime_step: bool = False
    runs_runtime_loop: bool = False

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

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["module_records"] = [
            record.to_dict()
            for record in self.module_records
        ]
        return payload


def build_objective_agent_v5_31_provider_candidate_intake_module_inventory() -> list[
    ObjectiveAgentV531ProviderCandidateIntakeFreezeModuleRecord
]:
    return [
        ObjectiveAgentV531ProviderCandidateIntakeFreezeModuleRecord(
            slice_label="V5.31.1",
            module_name="objective_agent_provider_output_candidate_material.py",
            version=OBJECTIVE_AGENT_PROVIDER_OUTPUT_CANDIDATE_MATERIAL_VERSION,
            purpose="Converts successful provider probe output into untrusted candidate material.",
        ),
        ObjectiveAgentV531ProviderCandidateIntakeFreezeModuleRecord(
            slice_label="V5.31.2",
            module_name="objective_agent_provider_candidate_review_gate.py",
            version=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_GATE_VERSION,
            purpose="Reviews candidate material without making it trusted state.",
        ),
        ObjectiveAgentV531ProviderCandidateIntakeFreezeModuleRecord(
            slice_label="V5.31.3",
            module_name="objective_agent_provider_candidate_runtime_intake.py",
            version=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_INTAKE_VERSION,
            purpose="Converts accepted review into packet-only runtime intake.",
        ),
        ObjectiveAgentV531ProviderCandidateIntakeFreezeModuleRecord(
            slice_label="V5.31.4",
            module_name="objective_agent_provider_candidate_intake_non_consumption_proof.py",
            version=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_INTAKE_NON_CONSUMPTION_PROOF_VERSION,
            purpose="Proves provider candidate runtime intake is non-consuming.",
        ),
        ObjectiveAgentV531ProviderCandidateIntakeFreezeModuleRecord(
            slice_label="V5.31.5",
            module_name="objective_agent_provider_candidate_intake_trace_matrix.py",
            version=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_INTAKE_TRACE_MATRIX_VERSION,
            purpose="Traces accepted, pending, unsafe, and non-consumption intake outcomes.",
        ),
    ]


def objective_agent_v5_31_provider_candidate_intake_freeze_boundary_summary() -> list[str]:
    return [
        "V5.31.6 freezes the provider candidate intake boundary.",
        "It confirms provider output can become untrusted candidate material.",
        "It confirms candidate material can be reviewed without becoming trusted state.",
        "It confirms accepted review can become packet-only runtime intake.",
        "It confirms runtime intake is eligible only for a later runtime handler.",
        "It confirms provider output remains untrusted until a later runtime handler.",
        "It confirms non-consumption proof passes.",
        "It confirms intake trace matrix passes.",
        "It confirms provider candidate intake does not consume child answers.",
        "It confirms provider candidate intake does not complete child-question prerequisites.",
        "It confirms provider candidate intake does not roll prerequisite readiness.",
        "It confirms provider candidate intake does not build or consume uphill answers.",
        "It confirms provider candidate intake does not mark workflow ready.",
        "It confirms provider candidate intake does not mutate trusted state.",
        "It confirms provider candidate intake does not mutate workflow or node metadata.",
        "It confirms provider candidate intake does not create RuntimeTasks.",
        "It confirms provider candidate intake does not mutate RuntimeTopology.",
        "It confirms provider candidate intake does not mutate ObjectiveTree structure.",
        "It does not execute runtime steps.",
        "It does not scan, plan, or run the runtime loop.",
        "It does not call live Ollama/provider.",
        "It does not route or control Artificial Judgment.",
        "It does not enable organic growth.",
        "It does not make provider output trusted state.",
    ]


def _build_freeze_candidate_chain():
    config = make_deterministic_provider_mode_config(
        config_id="v5_31_6_deterministic_provider_config",
        provider_name="deterministic_fixture",
        model_name="fixture_model",
        max_output_chars=2500,
    )

    snapshot = build_provider_prompt_snapshot(
        snapshot_id="v5_31_6_candidate_freeze_prompt_snapshot",
        prompt_text=(
            "You are answering as Character System. Produce candidate material "
            "for the V5.31 boundary freeze."
        ),
        prompt_purpose="V5.31.6 provider candidate intake freeze prompt.",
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
        context_summary="Candidate material remains untrusted until a later runtime handler.",
        constraints_summary="Do not complete prerequisites or mutate state.",
        expected_output_shape="Candidate child-answer material.",
        validation_contract_ref="v5_31_6_candidate_freeze_validation_ref",
        trace_id="trace_v5_31_6_candidate_freeze",
        runtime_step_id="runtime_step_provider_candidate_freeze",
        loop_id="loop_v5_31_6_candidate_freeze",
    )

    request = build_provider_probe_request(
        request_id="v5_31_6_deterministic_probe_request",
        provider_mode_config=config,
        prompt_snapshot=snapshot,
    )

    fixture = make_deterministic_provider_probe_fixture(
        fixture_id="v5_31_6_candidate_freeze_fixture",
        fixture_text=(
            "Character System freeze candidate material is available for review, "
            "but still requires a later runtime handler for state change."
        ),
        structured_payload={
            "candidate_scope": "Character System",
            "candidate_type": "child_answer_material",
            "freeze": "v5_31_6",
        },
        raw_output=(
            "Character System freeze candidate material is available for review, "
            "but still requires a later runtime handler for state change."
        ),
        elapsed_ms=2,
        validation_passed=True,
        trusted_state_update_allowed=False,
    )

    probe_report = build_deterministic_provider_probe_report(
        report_id="v5_31_6_deterministic_probe_report",
        request=request,
        provider_mode_config=config,
        prompt_snapshot=snapshot,
        fixture=fixture,
    )

    material = build_provider_output_candidate_material(
        material_id="v5_31_6_candidate_material",
        provider_probe_report=probe_report,
        candidate_role=OBJECTIVE_AGENT_PROVIDER_OUTPUT_CANDIDATE_ROLE_CHILD_ANSWER,
    )

    review = build_provider_candidate_review_gate(
        review_id="v5_31_6_candidate_review_gate",
        candidate_material=material,
        decision=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_DECISION_ACCEPT_FOR_RUNTIME,
        reviewer_id="operator",
        review_reason="Accepted only for later runtime consideration.",
        review_summary="Still untrusted and non-consuming.",
    )

    intake = build_provider_candidate_runtime_intake_packet(
        intake_id="v5_31_6_runtime_intake_packet",
        candidate_material=material,
        review_gate=review,
        runtime_target=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_TARGET_CHILD_ANSWER,
        intended_runtime_handler="future_provider_candidate_child_answer_handler",
        intake_reason="Accepted review becomes packet-only runtime intake.",
        intake_summary="No runtime state change occurs in freeze validation.",
    )

    return probe_report, material, review, intake


def run_objective_agent_v5_31_provider_candidate_intake_freeze_validation(
    *,
    report_id: str = "v5_31_6_provider_candidate_intake_boundary_freeze",
) -> ObjectiveAgentV531ProviderCandidateIntakeFreezeReport:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    inventory = build_objective_agent_v5_31_provider_candidate_intake_module_inventory()

    expected_labels = [
        "V5.31.1",
        "V5.31.2",
        "V5.31.3",
        "V5.31.4",
        "V5.31.5",
    ]

    observed_labels = [record.slice_label for record in inventory]

    if observed_labels != expected_labels:
        blocking_flags.append("v5_31_provider_candidate_intake_inventory_order_mismatch")

    probe_report, material, review, intake = _build_freeze_candidate_chain()

    material_validation = validate_provider_output_candidate_material(material)
    review_validation = validate_provider_candidate_review_gate(review)
    intake_validation = validate_provider_candidate_runtime_intake_packet(intake)

    warning_flags.extend(f"material:{flag}" for flag in material_validation.warning_flags)
    warning_flags.extend(f"review:{flag}" for flag in review_validation.warning_flags)
    warning_flags.extend(f"intake:{flag}" for flag in intake_validation.warning_flags)

    blocking_flags.extend(f"material:{flag}" for flag in material_validation.blocking_flags)
    blocking_flags.extend(f"review:{flag}" for flag in review_validation.blocking_flags)
    blocking_flags.extend(f"intake:{flag}" for flag in intake_validation.blocking_flags)

    non_consumption_proof = run_provider_candidate_intake_non_consumption_proof(
        report_id="v5_31_6_non_consumption_proof",
    )

    trace_matrix = run_provider_candidate_intake_trace_matrix(
        report_id="v5_31_6_candidate_intake_trace_matrix",
    )

    warning_flags.extend(f"non_consumption:{flag}" for flag in non_consumption_proof.warning_flags)
    warning_flags.extend(f"trace_matrix:{flag}" for flag in trace_matrix.warning_flags)

    blocking_flags.extend(f"non_consumption:{flag}" for flag in non_consumption_proof.blocking_flags)
    blocking_flags.extend(f"trace_matrix:{flag}" for flag in trace_matrix.blocking_flags)

    non_action_ok = all(
        [
            not material.consumes_child_answers,
            not material.completes_child_question_prerequisites,
            not material.rolls_prerequisite_readiness,
            not material.builds_uphill_answers,
            not material.consumes_uphill_answers,
            not material.marks_workflow_ready,
            not review.consumes_child_answers,
            not review.completes_child_question_prerequisites,
            not review.rolls_prerequisite_readiness,
            not review.builds_uphill_answers,
            not review.consumes_uphill_answers,
            not review.marks_workflow_ready,
            not intake.consumes_child_answers,
            not intake.completes_child_question_prerequisites,
            not intake.rolls_prerequisite_readiness,
            not intake.builds_uphill_answers,
            not intake.consumes_uphill_answers,
            not intake.marks_workflow_ready,
        ]
    )

    mutation_ok = all(
        [
            not material.mutates_trusted_state,
            not material.mutates_agent_registry,
            not material.mutates_workflow,
            not material.mutates_node_metadata,
            not material.creates_runtime_tasks,
            not material.mutates_runtime_topology,
            not material.mutates_objective_tree_structure,
            not review.mutates_trusted_state,
            not review.mutates_agent_registry,
            not review.mutates_workflow,
            not review.mutates_node_metadata,
            not review.creates_runtime_tasks,
            not review.mutates_runtime_topology,
            not review.mutates_objective_tree_structure,
            not intake.mutates_trusted_state,
            not intake.mutates_agent_registry,
            not intake.mutates_workflow,
            not intake.mutates_node_metadata,
            not intake.creates_runtime_tasks,
            not intake.mutates_runtime_topology,
            not intake.mutates_objective_tree_structure,
        ]
    )

    runtime_boundary_ok = all(
        [
            not material.executes_runtime_step,
            not material.scans_runtime_state,
            not material.plans_runtime_step,
            not material.runs_runtime_loop,
            not material.recursive_execution_started,
            not material.calls_live_provider,
            not material.routes_or_controls_judgment,
            not material.organic_growth_enabled,
            not review.executes_runtime_step,
            not review.scans_runtime_state,
            not review.plans_runtime_step,
            not review.runs_runtime_loop,
            not review.recursive_execution_started,
            not review.calls_live_provider,
            not review.routes_or_controls_judgment,
            not review.organic_growth_enabled,
            not intake.executes_runtime_step,
            not intake.scans_runtime_state,
            not intake.plans_runtime_step,
            not intake.runs_runtime_loop,
            not intake.recursive_execution_started,
            not intake.calls_live_provider,
            not intake.routes_or_controls_judgment,
            not intake.organic_growth_enabled,
            not trace_matrix.executes_runtime_step,
            not trace_matrix.runs_runtime_loop,
            not trace_matrix.mutates_trusted_state,
            not trace_matrix.creates_runtime_tasks,
            not trace_matrix.mutates_runtime_topology,
            not trace_matrix.mutates_objective_tree_structure,
            not trace_matrix.organic_growth_enabled,
        ]
    )

    if not non_action_ok:
        blocking_flags.append("v5_31_freeze_non_action_boundary_failed")

    if not mutation_ok:
        blocking_flags.append("v5_31_freeze_mutation_boundary_failed")

    if not runtime_boundary_ok:
        blocking_flags.append("v5_31_freeze_runtime_boundary_failed")

    passed = bool(
        not blocking_flags
        and len(inventory) == 5
        and probe_report.provider_mode == OBJECTIVE_AGENT_PROVIDER_MODE_DETERMINISTIC
        and probe_report.provider_result_status == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS
        and probe_report.provider_safety_reason == OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_NONE
        and material_validation.is_valid
        and material.built
        and material.status == OBJECTIVE_AGENT_PROVIDER_OUTPUT_CANDIDATE_MATERIAL_STATUS_BUILT
        and material.provider_output_untrusted_by_default
        and review_validation.is_valid
        and review.accepted_for_runtime_consideration
        and not review.accepted_as_trusted_state
        and intake_validation.is_valid
        and intake.built
        and intake.status == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_INTAKE_STATUS_BUILT
        and intake.runtime_target == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_TARGET_CHILD_ANSWER
        and intake.eligible_for_later_runtime_handler
        and intake.runtime_handler_required_for_state_change
        and intake.provider_output_remains_untrusted
        and non_consumption_proof.passed
        and non_consumption_proof.status
        == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_INTAKE_NON_CONSUMPTION_PROOF_STATUS_PASSED
        and trace_matrix.passed
        and trace_matrix.status == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_INTAKE_TRACE_MATRIX_STATUS_PASSED
        and trace_matrix.trace_record_count == 4
        and trace_matrix.built_intake_count == 3
        and trace_matrix.blocked_intake_count == 1
        and trace_matrix.unsafe_block_count == 1
        and trace_matrix.non_consuming_record_count == 3
        and non_action_ok
        and mutation_ok
        and runtime_boundary_ok
    )

    return ObjectiveAgentV531ProviderCandidateIntakeFreezeReport(
        version=OBJECTIVE_AGENT_V5_31_PROVIDER_CANDIDATE_INTAKE_FREEZE_VERSION,
        passed=passed,
        report_id=report_id,
        report_kind=OBJECTIVE_AGENT_V5_31_PROVIDER_CANDIDATE_INTAKE_FREEZE_KIND,
        status=(
            OBJECTIVE_AGENT_V5_31_PROVIDER_CANDIDATE_INTAKE_FREEZE_STATUS_PASSED
            if passed
            else OBJECTIVE_AGENT_V5_31_PROVIDER_CANDIDATE_INTAKE_FREEZE_STATUS_BLOCKED
        ),
        module_inventory_count=len(inventory),
        module_records=inventory,
        provider_mode=probe_report.provider_mode,
        provider_result_status=probe_report.provider_result_status,
        provider_safety_reason=probe_report.provider_safety_reason,
        candidate_material_valid=material_validation.is_valid,
        candidate_material_status=material.status,
        candidate_material_version=material.version,
        candidate_material_untrusted=material.provider_output_untrusted_by_default,
        review_gate_valid=review_validation.is_valid,
        review_gate_version=review.version,
        review_decision=review.decision,
        accepted_for_runtime_consideration=review.accepted_for_runtime_consideration,
        review_accepted_as_trusted_state=review.accepted_as_trusted_state,
        runtime_intake_valid=intake_validation.is_valid,
        runtime_intake_status=intake.status,
        runtime_intake_version=intake.version,
        runtime_target=intake.runtime_target,
        eligible_for_later_runtime_handler=intake.eligible_for_later_runtime_handler,
        runtime_handler_required_for_state_change=intake.runtime_handler_required_for_state_change,
        provider_output_remains_untrusted=intake.provider_output_remains_untrusted,
        non_consumption_proof_passed=non_consumption_proof.passed,
        trace_matrix_passed=trace_matrix.passed,
        trace_matrix_record_count=trace_matrix.trace_record_count,
        trace_matrix_built_intake_count=trace_matrix.built_intake_count,
        trace_matrix_blocked_intake_count=trace_matrix.blocked_intake_count,
        trace_matrix_unsafe_block_count=trace_matrix.unsafe_block_count,
        trace_matrix_non_consuming_record_count=trace_matrix.non_consuming_record_count,
        freezes_candidate_material_contract=True,
        freezes_candidate_review_gate=True,
        freezes_runtime_intake_packet=True,
        freezes_non_consumption_proof=True,
        freezes_intake_trace_matrix=True,
        provider_output_can_become_candidate_material=True,
        candidate_material_can_be_reviewed=True,
        accepted_review_can_become_runtime_intake=True,
        runtime_intake_is_packet_only=True,
        later_runtime_handler_required=True,
        provider_output_untrusted_until_runtime_handler=True,
        proves_no_child_answer_consumption=True,
        proves_no_prerequisite_completion=True,
        proves_no_readiness_rollup=True,
        proves_no_workflow_ready_mark=True,
        proves_no_trusted_state_mutation=True,
        consumes_child_answers=False,
        completes_child_question_prerequisites=False,
        rolls_prerequisite_readiness=False,
        builds_uphill_answers=False,
        consumes_uphill_answers=False,
        marks_workflow_ready=False,
        executes_runtime_step=False,
        scans_runtime_state=False,
        plans_runtime_step=False,
        runs_runtime_loop=False,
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
            "V5.31 provider candidate intake boundary freeze passed: provider output can reach packet-only runtime intake while remaining untrusted and non-consuming."
            if passed
            else "V5.31 provider candidate intake boundary freeze was blocked."
        ),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )


def format_objective_agent_v5_31_provider_candidate_intake_freeze_report(
    report: ObjectiveAgentV531ProviderCandidateIntakeFreezeReport,
) -> str:
    lines = [
        "OBJECTIVE AGENT V5.31 PROVIDER CANDIDATE INTAKE BOUNDARY FREEZE",
        "================================================================",
        f"Version: {report.version}",
        f"Passed: {report.passed}",
        f"Status: {report.status}",
        f"Report id: {report.report_id}",
        "",
        "Module inventory:",
        f"- Count: {report.module_inventory_count}",
    ]

    for record in report.module_records:
        lines.append(
            f"- {record.slice_label}: {record.module_name} "
            f"({record.version})"
        )

    lines.extend(
        [
            "",
            "Candidate chain:",
            f"- Provider mode: {report.provider_mode}",
            f"- Provider result status: {report.provider_result_status}",
            f"- Provider safety reason: {report.provider_safety_reason}",
            f"- Candidate material valid: {report.candidate_material_valid}",
            f"- Candidate material status: {report.candidate_material_status}",
            f"- Candidate material untrusted: {report.candidate_material_untrusted}",
            f"- Review gate valid: {report.review_gate_valid}",
            f"- Review decision: {report.review_decision}",
            f"- Accepted for runtime consideration: {report.accepted_for_runtime_consideration}",
            f"- Review accepted as trusted state: {report.review_accepted_as_trusted_state}",
            f"- Runtime intake valid: {report.runtime_intake_valid}",
            f"- Runtime intake status: {report.runtime_intake_status}",
            f"- Runtime target: {report.runtime_target}",
            f"- Eligible for later runtime handler: {report.eligible_for_later_runtime_handler}",
            f"- Runtime handler required for state change: {report.runtime_handler_required_for_state_change}",
            f"- Provider output remains untrusted: {report.provider_output_remains_untrusted}",
            "",
            "Proofs:",
            f"- Non-consumption proof passed: {report.non_consumption_proof_passed}",
            f"- Trace matrix passed: {report.trace_matrix_passed}",
            f"- Trace matrix record count: {report.trace_matrix_record_count}",
            f"- Trace matrix built intake count: {report.trace_matrix_built_intake_count}",
            f"- Trace matrix blocked intake count: {report.trace_matrix_blocked_intake_count}",
            f"- Trace matrix unsafe block count: {report.trace_matrix_unsafe_block_count}",
            f"- Trace matrix non-consuming record count: {report.trace_matrix_non_consuming_record_count}",
            "",
            "Freeze behavior:",
            f"- Freezes candidate material contract: {report.freezes_candidate_material_contract}",
            f"- Freezes candidate review gate: {report.freezes_candidate_review_gate}",
            f"- Freezes runtime intake packet: {report.freezes_runtime_intake_packet}",
            f"- Freezes non-consumption proof: {report.freezes_non_consumption_proof}",
            f"- Freezes intake trace matrix: {report.freezes_intake_trace_matrix}",
            f"- Provider output can become candidate material: {report.provider_output_can_become_candidate_material}",
            f"- Candidate material can be reviewed: {report.candidate_material_can_be_reviewed}",
            f"- Accepted review can become runtime intake: {report.accepted_review_can_become_runtime_intake}",
            f"- Runtime intake is packet-only: {report.runtime_intake_is_packet_only}",
            f"- Later runtime handler required: {report.later_runtime_handler_required}",
            f"- Provider output untrusted until runtime handler: {report.provider_output_untrusted_until_runtime_handler}",
            "",
            "Non-consumption guarantees:",
            f"- Consumes child answers: {report.consumes_child_answers}",
            f"- Completes child-question prerequisites: {report.completes_child_question_prerequisites}",
            f"- Rolls prerequisite readiness: {report.rolls_prerequisite_readiness}",
            f"- Builds uphill answers: {report.builds_uphill_answers}",
            f"- Consumes uphill answers: {report.consumes_uphill_answers}",
            f"- Marks workflow ready: {report.marks_workflow_ready}",
            "",
            "Protected boundaries:",
            f"- Executes runtime step: {report.executes_runtime_step}",
            f"- Runs runtime loop: {report.runs_runtime_loop}",
            f"- Mutates trusted state: {report.mutates_trusted_state}",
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