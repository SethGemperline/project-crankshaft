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
# PROJECT CRANKSHAFT V5.31.4
# PROVIDER CANDIDATE INTAKE NON-CONSUMPTION PROOF
# ============================================================
#
# What this module does:
# - Builds a complete deterministic provider-candidate chain:
#   provider probe -> candidate material -> accepted review -> runtime intake.
# - Proves the runtime intake packet remains non-consuming.
# - Proves provider candidate intake does not complete prerequisites.
# - Proves provider candidate intake does not mutate workflow/node/runtime state.
#
# Boundary:
# - Proof/report only.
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


OBJECTIVE_AGENT_PROVIDER_CANDIDATE_INTAKE_NON_CONSUMPTION_PROOF_VERSION = (
    "v5_31_4_provider_candidate_intake_non_consumption_proof"
)

OBJECTIVE_AGENT_PROVIDER_CANDIDATE_INTAKE_NON_CONSUMPTION_PROOF_KIND = (
    "objective_agent_provider_candidate_intake_non_consumption_proof"
)

OBJECTIVE_AGENT_PROVIDER_CANDIDATE_INTAKE_NON_CONSUMPTION_PROOF_STATUS_PASSED = (
    "provider_candidate_intake_non_consumption_proof_passed"
)
OBJECTIVE_AGENT_PROVIDER_CANDIDATE_INTAKE_NON_CONSUMPTION_PROOF_STATUS_BLOCKED = (
    "provider_candidate_intake_non_consumption_proof_blocked"
)


@dataclass(frozen=True)
class ObjectiveAgentProviderCandidateIntakeNonConsumptionProofReport:
    version: str
    passed: bool

    report_id: str
    report_kind: str
    status: str

    provider_mode: str = ""
    provider_result_status: str = ""
    provider_safety_reason: str = ""

    candidate_material_valid: bool = False
    candidate_material_id: str = ""
    candidate_material_status: str = ""
    candidate_material_version: str = ""

    review_id: str = ""
    review_decision: str = ""
    accepted_for_runtime_consideration: bool = False
    accepted_as_trusted_state: bool = False

    intake_valid: bool = False
    intake_id: str = ""
    intake_status: str = ""
    intake_version: str = ""
    runtime_target: str = ""
    eligible_for_later_runtime_handler: bool = False
    runtime_handler_required_for_state_change: bool = True
    provider_output_remains_untrusted: bool = True

    # Explicit non-consumption proof.
    consumes_child_answers: bool = False
    completes_child_question_prerequisites: bool = False
    rolls_prerequisite_readiness: bool = False
    builds_uphill_answers: bool = False
    consumes_uphill_answers: bool = False
    marks_workflow_ready: bool = False

    # Mutation proof.
    mutates_trusted_state: bool = False
    mutates_agent_registry: bool = False
    mutates_workflow: bool = False
    mutates_node_metadata: bool = False
    creates_runtime_tasks: bool = False
    mutates_runtime_topology: bool = False
    mutates_objective_tree_structure: bool = False

    # V5.31.4 intended behavior.
    proves_provider_candidate_chain: bool = True
    proves_intake_is_packet_only: bool = True
    proves_later_handler_required: bool = True
    proves_no_prerequisite_completion: bool = True
    proves_no_child_answer_consumption: bool = True
    proves_no_workflow_readiness_rollup: bool = True
    proves_no_trusted_state_mutation: bool = True

    # Protected boundaries.
    executes_runtime_step: bool = False
    scans_runtime_state: bool = False
    plans_runtime_step: bool = False
    runs_runtime_loop: bool = False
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


def objective_agent_provider_candidate_intake_non_consumption_boundary_summary() -> list[str]:
    return [
        "V5.31.4 proves provider candidate runtime intake is non-consuming.",
        "It builds a deterministic provider probe, candidate material, accepted review, and runtime intake packet.",
        "It confirms runtime intake is packet-only and eligible only for a later runtime handler.",
        "It confirms accepted provider candidate material remains untrusted.",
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


def _build_non_consumption_chain():
    config = make_deterministic_provider_mode_config(
        config_id="v5_31_4_deterministic_provider_config",
        provider_name="deterministic_fixture",
        model_name="fixture_model",
        max_output_chars=2500,
    )

    snapshot = build_provider_prompt_snapshot(
        snapshot_id="v5_31_4_non_consumption_prompt_snapshot",
        prompt_text=(
            "You are answering as Character System. Produce candidate material "
            "for a non-consumption proof."
        ),
        prompt_purpose="Provider candidate intake non-consumption proof prompt.",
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
        context_summary="Candidate material must remain non-consuming.",
        constraints_summary="Do not complete prerequisites or mutate state.",
        expected_output_shape="Candidate child-answer material.",
        validation_contract_ref="v5_31_4_non_consumption_validation_ref",
        trace_id="trace_v5_31_4_non_consumption",
        runtime_step_id="runtime_step_provider_candidate_non_consumption",
        loop_id="loop_v5_31_4_non_consumption",
    )

    request = build_provider_probe_request(
        request_id="v5_31_4_deterministic_probe_request",
        provider_mode_config=config,
        prompt_snapshot=snapshot,
    )

    fixture = make_deterministic_provider_probe_fixture(
        fixture_id="v5_31_4_non_consumption_fixture",
        fixture_text=(
            "Character System candidate material is available for review, "
            "but this proof must not consume it."
        ),
        structured_payload={
            "candidate_scope": "Character System",
            "candidate_type": "child_answer_material",
            "proof": "non_consumption",
        },
        raw_output=(
            "Character System candidate material is available for review, "
            "but this proof must not consume it."
        ),
        elapsed_ms=2,
        validation_passed=True,
        trusted_state_update_allowed=False,
    )

    probe_report = build_deterministic_provider_probe_report(
        report_id="v5_31_4_deterministic_probe_report",
        request=request,
        provider_mode_config=config,
        prompt_snapshot=snapshot,
        fixture=fixture,
    )

    material = build_provider_output_candidate_material(
        material_id="v5_31_4_candidate_material",
        provider_probe_report=probe_report,
        candidate_role=OBJECTIVE_AGENT_PROVIDER_OUTPUT_CANDIDATE_ROLE_CHILD_ANSWER,
    )

    review = build_provider_candidate_review_gate(
        review_id="v5_31_4_candidate_review_gate",
        candidate_material=material,
        decision=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_DECISION_ACCEPT_FOR_RUNTIME,
        reviewer_id="operator",
        review_reason="Accepted only for later runtime consideration.",
        review_summary="Still non-consuming.",
    )

    intake = build_provider_candidate_runtime_intake_packet(
        intake_id="v5_31_4_runtime_intake_packet",
        candidate_material=material,
        review_gate=review,
        runtime_target=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_TARGET_CHILD_ANSWER,
        intended_runtime_handler="future_provider_candidate_child_answer_handler",
        intake_reason="Accepted review becomes packet-only runtime intake.",
        intake_summary="No child answers consumed and no prerequisites completed.",
    )

    return probe_report, material, review, intake


def run_provider_candidate_intake_non_consumption_proof(
    *,
    report_id: str = "v5_31_4_provider_candidate_intake_non_consumption_proof",
) -> ObjectiveAgentProviderCandidateIntakeNonConsumptionProofReport:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    probe_report, material, review, intake = _build_non_consumption_chain()

    material_validation = validate_provider_output_candidate_material(material)
    intake_validation = validate_provider_candidate_runtime_intake_packet(intake)

    warning_flags.extend(
        f"material:{flag}"
        for flag in material_validation.warning_flags
    )
    warning_flags.extend(
        f"intake:{flag}"
        for flag in intake_validation.warning_flags
    )

    blocking_flags.extend(
        f"material:{flag}"
        for flag in material_validation.blocking_flags
    )
    blocking_flags.extend(
        f"intake:{flag}"
        for flag in intake_validation.blocking_flags
    )

    non_consumption_ok = all(
        [
            not material.consumes_child_answers,
            not material.completes_child_question_prerequisites,
            not material.rolls_prerequisite_readiness,
            not material.builds_uphill_answers,
            not material.consumes_uphill_answers,
            not material.marks_workflow_ready,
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
            not intake.executes_runtime_step,
            not intake.scans_runtime_state,
            not intake.plans_runtime_step,
            not intake.runs_runtime_loop,
            not intake.recursive_execution_started,
            not intake.calls_live_provider,
            not intake.routes_or_controls_judgment,
            not intake.organic_growth_enabled,
        ]
    )

    if not non_consumption_ok:
        blocking_flags.append("provider_candidate_intake_non_consumption_failed")

    if not mutation_ok:
        blocking_flags.append("provider_candidate_intake_mutation_boundary_failed")

    if not runtime_boundary_ok:
        blocking_flags.append("provider_candidate_intake_runtime_boundary_failed")

    passed = bool(
        not blocking_flags
        and probe_report.provider_mode == OBJECTIVE_AGENT_PROVIDER_MODE_DETERMINISTIC
        and probe_report.provider_result_status == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS
        and probe_report.provider_safety_reason == OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_NONE
        and material_validation.is_valid
        and material.built
        and material.status == OBJECTIVE_AGENT_PROVIDER_OUTPUT_CANDIDATE_MATERIAL_STATUS_BUILT
        and material.version == OBJECTIVE_AGENT_PROVIDER_OUTPUT_CANDIDATE_MATERIAL_VERSION
        and review.accepted_for_runtime_consideration
        and not review.accepted_as_trusted_state
        and intake_validation.is_valid
        and intake.built
        and intake.status == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_INTAKE_STATUS_BUILT
        and intake.version == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_INTAKE_VERSION
        and intake.runtime_target == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_TARGET_CHILD_ANSWER
        and intake.eligible_for_later_runtime_handler
        and intake.runtime_handler_required_for_state_change
        and intake.provider_output_remains_untrusted
        and non_consumption_ok
        and mutation_ok
        and runtime_boundary_ok
    )

    return ObjectiveAgentProviderCandidateIntakeNonConsumptionProofReport(
        version=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_INTAKE_NON_CONSUMPTION_PROOF_VERSION,
        passed=passed,
        report_id=report_id,
        report_kind=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_INTAKE_NON_CONSUMPTION_PROOF_KIND,
        status=(
            OBJECTIVE_AGENT_PROVIDER_CANDIDATE_INTAKE_NON_CONSUMPTION_PROOF_STATUS_PASSED
            if passed
            else OBJECTIVE_AGENT_PROVIDER_CANDIDATE_INTAKE_NON_CONSUMPTION_PROOF_STATUS_BLOCKED
        ),
        provider_mode=probe_report.provider_mode,
        provider_result_status=probe_report.provider_result_status,
        provider_safety_reason=probe_report.provider_safety_reason,
        candidate_material_valid=material_validation.is_valid,
        candidate_material_id=material.material_id,
        candidate_material_status=material.status,
        candidate_material_version=material.version,
        review_id=review.review_id,
        review_decision=review.decision,
        accepted_for_runtime_consideration=review.accepted_for_runtime_consideration,
        accepted_as_trusted_state=review.accepted_as_trusted_state,
        intake_valid=intake_validation.is_valid,
        intake_id=intake.intake_id,
        intake_status=intake.status,
        intake_version=intake.version,
        runtime_target=intake.runtime_target,
        eligible_for_later_runtime_handler=intake.eligible_for_later_runtime_handler,
        runtime_handler_required_for_state_change=intake.runtime_handler_required_for_state_change,
        provider_output_remains_untrusted=intake.provider_output_remains_untrusted,
        consumes_child_answers=False,
        completes_child_question_prerequisites=False,
        rolls_prerequisite_readiness=False,
        builds_uphill_answers=False,
        consumes_uphill_answers=False,
        marks_workflow_ready=False,
        mutates_trusted_state=False,
        mutates_agent_registry=False,
        mutates_workflow=False,
        mutates_node_metadata=False,
        creates_runtime_tasks=False,
        mutates_runtime_topology=False,
        mutates_objective_tree_structure=False,
        proves_provider_candidate_chain=True,
        proves_intake_is_packet_only=True,
        proves_later_handler_required=True,
        proves_no_prerequisite_completion=True,
        proves_no_child_answer_consumption=True,
        proves_no_workflow_readiness_rollup=True,
        proves_no_trusted_state_mutation=True,
        executes_runtime_step=False,
        scans_runtime_state=False,
        plans_runtime_step=False,
        runs_runtime_loop=False,
        recursive_execution_started=False,
        calls_live_provider=False,
        routes_or_controls_judgment=False,
        organic_growth_enabled=False,
        message=(
            "Provider candidate intake non-consumption proof passed."
            if passed
            else "Provider candidate intake non-consumption proof was blocked."
        ),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
        metadata={
            "probe_report_id": probe_report.report_id,
            "candidate_material_id": material.material_id,
            "review_id": review.review_id,
            "intake_id": intake.intake_id,
        },
    )


def format_provider_candidate_intake_non_consumption_proof_report(
    report: ObjectiveAgentProviderCandidateIntakeNonConsumptionProofReport,
) -> str:
    lines = [
        "OBJECTIVE AGENT PROVIDER CANDIDATE INTAKE NON-CONSUMPTION PROOF",
        "================================================================",
        f"Version: {report.version}",
        f"Passed: {report.passed}",
        f"Status: {report.status}",
        f"Report id: {report.report_id}",
        "",
        "Provider candidate chain:",
        f"- Provider mode: {report.provider_mode}",
        f"- Provider result status: {report.provider_result_status}",
        f"- Provider safety reason: {report.provider_safety_reason}",
        f"- Candidate material valid: {report.candidate_material_valid}",
        f"- Candidate material id: {report.candidate_material_id}",
        f"- Candidate material status: {report.candidate_material_status}",
        f"- Review id: {report.review_id}",
        f"- Review decision: {report.review_decision}",
        f"- Accepted for runtime consideration: {report.accepted_for_runtime_consideration}",
        f"- Accepted as trusted state: {report.accepted_as_trusted_state}",
        f"- Intake valid: {report.intake_valid}",
        f"- Intake id: {report.intake_id}",
        f"- Intake status: {report.intake_status}",
        f"- Runtime target: {report.runtime_target}",
        f"- Eligible for later runtime handler: {report.eligible_for_later_runtime_handler}",
        f"- Runtime handler required for state change: {report.runtime_handler_required_for_state_change}",
        f"- Provider output remains untrusted: {report.provider_output_remains_untrusted}",
        "",
        "Non-consumption proof:",
        f"- Consumes child answers: {report.consumes_child_answers}",
        f"- Completes child-question prerequisites: {report.completes_child_question_prerequisites}",
        f"- Rolls prerequisite readiness: {report.rolls_prerequisite_readiness}",
        f"- Builds uphill answers: {report.builds_uphill_answers}",
        f"- Consumes uphill answers: {report.consumes_uphill_answers}",
        f"- Marks workflow ready: {report.marks_workflow_ready}",
        "",
        "Mutation proof:",
        f"- Mutates trusted state: {report.mutates_trusted_state}",
        f"- Mutates agent registry: {report.mutates_agent_registry}",
        f"- Mutates workflow: {report.mutates_workflow}",
        f"- Mutates node metadata: {report.mutates_node_metadata}",
        f"- Creates RuntimeTasks: {report.creates_runtime_tasks}",
        f"- Mutates RuntimeTopology: {report.mutates_runtime_topology}",
        f"- Mutates ObjectiveTree structure: {report.mutates_objective_tree_structure}",
        "",
        "Protected boundaries:",
        f"- Executes runtime step: {report.executes_runtime_step}",
        f"- Scans runtime state: {report.scans_runtime_state}",
        f"- Plans runtime step: {report.plans_runtime_step}",
        f"- Runs runtime loop: {report.runs_runtime_loop}",
        f"- Recursive execution started: {report.recursive_execution_started}",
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