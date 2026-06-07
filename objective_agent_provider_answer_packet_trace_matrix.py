from __future__ import annotations

from dataclasses import asdict, dataclass, field, replace
from typing import Any

from objective_agent_answer_shaped_artifact import (
    build_answer_shaped_artifact,
)
from objective_agent_provider_answer_packet_builder import (
    DEFAULT_PROVIDER_ANSWER_REF_BINDING_HOLDER_KEY,
    DEFAULT_PROVIDER_CHILD_ANSWER_PACKET_HOLDER_KEY,
    OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_BUILDER_HANDLER_ID,
    build_provider_answer_packet_contract,
    build_provider_derived_child_answer_packet_from_binding,
    make_provider_child_answer_packet_builder_handler,
)
from objective_agent_provider_answer_packet_non_consumption_proof import (
    OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_NON_CONSUMPTION_PROOF_STATUS_PASSED,
    OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_NON_CONSUMPTION_PROOF_VERSION,
    run_provider_child_answer_packet_non_consumption_proof,
)
from objective_agent_provider_answer_packet_validation import (
    OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_SHAPE_VALIDATION_STATUS_BLOCKED,
    OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_SHAPE_VALIDATION_STATUS_VALID,
    validate_provider_child_answer_packet_shape,
    validate_provider_child_answer_packet_shape_report,
)
from objective_agent_provider_answer_ref_binding import (
    build_provider_answer_ref_binding,
)
from objective_agent_provider_candidate_consumption_non_completion_proof import (
    make_provider_candidate_consumption_non_completion_visible_material_fixture,
)


# ============================================================
# PROJECT CRANKSHAFT V5.34.6
# PROVIDER-DERIVED CHILD-ANSWER PACKET BUILDER TRACE MATRIX
# ============================================================
#
# What this module does:
# - Builds a smoke-safe trace matrix around the V5.34 provider-derived
#   child-answer packet path.
# - Traces the V5.34.5 successful non-consumption proof.
# - Traces successful packet shape validation.
# - Traces missing binding blocked.
# - Traces invalid binding blocked.
# - Traces malformed packet shape blocked.
# - Traces duplicate builder attempt remains packet-only and non-consuming.
#
# Boundary:
# - Trace/proof report only.
# - May trace child-answer packet creation.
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


OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_TRACE_MATRIX_VERSION = (
    "v5_34_6_child_answer_packet_builder_trace_matrix"
)

OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_TRACE_MATRIX_KIND = (
    "objective_agent_provider_child_answer_packet_builder_trace_matrix"
)

OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_TRACE_MATRIX_STATUS_PASSED = (
    "provider_child_answer_packet_trace_matrix_passed"
)
OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_TRACE_MATRIX_STATUS_BLOCKED = (
    "provider_child_answer_packet_trace_matrix_blocked"
)


OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_TRACE_OUTCOME_SUCCESS = (
    "packet_builder_success_non_consumption"
)
OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_TRACE_OUTCOME_SHAPE_VALID = (
    "packet_shape_validation_success"
)
OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_TRACE_OUTCOME_MISSING_BINDING = (
    "missing_binding_blocked"
)
OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_TRACE_OUTCOME_INVALID_BINDING = (
    "invalid_binding_blocked"
)
OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_TRACE_OUTCOME_MALFORMED_PACKET = (
    "malformed_packet_shape_blocked"
)
OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_TRACE_OUTCOME_DUPLICATE_ATTEMPT = (
    "duplicate_packet_builder_attempt_packet_only"
)


@dataclass(frozen=True)
class ObjectiveAgentProviderChildAnswerPacketTraceRecord:
    outcome_id: str
    outcome_label: str

    passed: bool
    expected_pass: bool

    handler_id: str = ""
    handler_succeeded: bool = False

    holder_has_child_answer_packet: bool = False
    packet_id: str = ""
    packet_status: str = ""
    packet_question_id: str = ""
    packet_source_node_id: str = ""
    packet_target_node_id: str = ""
    packet_answer_direction: str = ""
    packet_source_question_direction: str = ""

    packet_shape_valid: bool = False
    packet_shape_status: str = ""

    creates_child_answer_packet: bool = False
    stores_child_answer_packet_in_safe_holder: bool = False

    # Explicit non-actions.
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

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentProviderChildAnswerPacketTraceMatrixReport:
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
    all_records_preserve_non_consumption_boundary: bool = False
    all_records_preserve_protected_boundaries: bool = False

    trace_records: list[ObjectiveAgentProviderChildAnswerPacketTraceRecord] = field(
        default_factory=list
    )

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentProviderChildAnswerPacketTraceMatrixValidation:
    version: str
    is_valid: bool

    report_id: str = ""

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class _RuntimeStepFixture:
    step_id = "v5_34_6_child_answer_packet_trace_step"
    step_type = "answer_child_question"
    created_at = "2026-06-07T00:00:00+00:00"


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _make_artifact(visible_material_id: str = "v5_34_6_visible_provider_candidate"):
    return build_answer_shaped_artifact(
        artifact_id="v5_34_6_answer_shaped_artifact",
        visible_material=make_provider_candidate_consumption_non_completion_visible_material_fixture(
            visible_material_id=visible_material_id
        ),
    )


def _make_contract(**overrides):
    values = {
        "contract_id": "v5_34_6_answer_packet_contract",
        "artifact": _make_artifact(),
        "source_node_id": "parent_node",
        "source_node_label": "Parent Node",
        "target_node_id": "child_node",
        "target_node_label": "Child Node",
        "question_id": "question_006",
        "question_ref": "routed_question_ref_006",
        "question_text": "What should the child answer for V5.34.6?",
        "prerequisite_ref": "prerequisite_ref_006",
    }
    values.update(overrides)

    return build_provider_answer_packet_contract(**values)


def _make_binding(**overrides):
    values = {
        "binding_id": "v5_34_6_question_prerequisite_binding",
        "contract": _make_contract(),
        "metadata": {"tree_id": "v5_34_6_tree"},
    }
    values.update(overrides)

    return build_provider_answer_ref_binding(**values)


def _make_packet(binding=None):
    actual_binding = binding or _make_binding()

    return build_provider_derived_child_answer_packet_from_binding(
        binding=actual_binding,
        answer_packet_id="v5_34_6_child_answer_packet",
        tree_id="v5_34_6_tree",
        created_at="2026-06-07T00:00:00+00:00",
    )


def _handler_result_boundary_flags(result: Any) -> dict[str, bool]:
    metadata = dict(getattr(result, "metadata", {}) or {})

    return {
        "consumes_child_answers": bool(metadata.get("consumes_child_answers", False)),
        "completes_child_question_prerequisites": bool(
            metadata.get("completes_child_question_prerequisites", False)
        ),
        "rolls_prerequisite_readiness": bool(
            metadata.get("rolls_prerequisite_readiness", False)
        ),
        "builds_uphill_answers": bool(metadata.get("builds_uphill_answers", False)),
        "consumes_uphill_answers": bool(metadata.get("consumes_uphill_answers", False)),
        "marks_workflow_ready": bool(metadata.get("marks_workflow_ready", False)),
        "mutates_agent_registry": bool(
            getattr(result, "mutated_agent_registry", False)
        ),
        "mutates_workflow": bool(getattr(result, "mutated_workflow", False)),
        "mutates_node_metadata": bool(
            getattr(result, "mutated_node_metadata", False)
        ),
        "creates_runtime_tasks": bool(
            getattr(result, "created_runtime_tasks", False)
        ),
        "mutates_runtime_topology": bool(
            getattr(result, "mutated_runtime_topology", False)
        ),
        "mutates_objective_tree_structure": bool(
            getattr(result, "mutated_objective_tree_structure", False)
        ),
        "recursive_execution_started": bool(
            getattr(result, "started_recursive_execution", False)
        ),
        "calls_live_provider": bool(getattr(result, "called_live_provider", False)),
        "routes_or_controls_judgment": bool(
            getattr(result, "routed_or_controlled_judgment", False)
        ),
    }


def _record_preserves_non_consumption_boundary(
    record: ObjectiveAgentProviderChildAnswerPacketTraceRecord,
) -> bool:
    return not any(
        [
            record.consumes_child_answers,
            record.completes_child_question_prerequisites,
            record.rolls_prerequisite_readiness,
            record.builds_uphill_answers,
            record.consumes_uphill_answers,
            record.marks_workflow_ready,
        ]
    )


def _record_preserves_protected_boundaries(
    record: ObjectiveAgentProviderChildAnswerPacketTraceRecord,
) -> bool:
    return not any(
        [
            record.accepts_provider_output_as_trusted_state,
            record.mutates_trusted_state,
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


def _trace_success_non_consumption_proof() -> ObjectiveAgentProviderChildAnswerPacketTraceRecord:
    proof = run_provider_child_answer_packet_non_consumption_proof()

    passed = (
        proof.passed
        and proof.status
        == OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_NON_CONSUMPTION_PROOF_STATUS_PASSED
        and proof.holder_has_child_answer_packet
        and proof.packet_shape_valid
        and proof.creates_child_answer_packet
        and not proof.consumes_child_answers
        and not proof.completes_child_question_prerequisites
        and not proof.rolls_prerequisite_readiness
        and not proof.marks_workflow_ready
    )

    return ObjectiveAgentProviderChildAnswerPacketTraceRecord(
        outcome_id=OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_TRACE_OUTCOME_SUCCESS,
        outcome_label="Provider-derived child-answer packet builder succeeds without consumption.",
        passed=passed,
        expected_pass=True,
        handler_id=proof.handler_id,
        handler_succeeded=proof.handler_succeeded,
        holder_has_child_answer_packet=proof.holder_has_child_answer_packet,
        packet_id=proof.packet_id,
        packet_status=proof.packet_status,
        packet_question_id=proof.packet_question_id,
        packet_source_node_id=proof.packet_source_node_id,
        packet_target_node_id=proof.packet_target_node_id,
        packet_answer_direction=proof.packet_answer_direction,
        packet_source_question_direction=proof.packet_source_question_direction,
        packet_shape_valid=proof.packet_shape_valid,
        packet_shape_status=proof.packet_shape_status,
        creates_child_answer_packet=proof.creates_child_answer_packet,
        stores_child_answer_packet_in_safe_holder=(
            proof.stores_child_answer_packet_in_safe_holder
        ),
        consumes_child_answers=proof.consumes_child_answers,
        completes_child_question_prerequisites=(
            proof.completes_child_question_prerequisites
        ),
        rolls_prerequisite_readiness=proof.rolls_prerequisite_readiness,
        builds_uphill_answers=proof.builds_uphill_answers,
        consumes_uphill_answers=proof.consumes_uphill_answers,
        marks_workflow_ready=proof.marks_workflow_ready,
        accepts_provider_output_as_trusted_state=(
            proof.accepts_provider_output_as_trusted_state
        ),
        mutates_trusted_state=proof.mutates_trusted_state,
        mutates_agent_registry=proof.mutates_agent_registry,
        mutates_workflow=proof.mutates_workflow,
        mutates_node_metadata=proof.mutates_node_metadata,
        creates_runtime_tasks=proof.creates_runtime_tasks,
        mutates_runtime_topology=proof.mutates_runtime_topology,
        mutates_objective_tree_structure=proof.mutates_objective_tree_structure,
        recursive_execution_started=proof.recursive_execution_started,
        calls_live_provider=proof.calls_live_provider,
        routes_or_controls_judgment=proof.routes_or_controls_judgment,
        organic_growth_enabled=proof.organic_growth_enabled,
        warning_flags=list(proof.warning_flags),
        blocking_flags=list(proof.blocking_flags),
        metadata={
            "proof_version": (
                OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_NON_CONSUMPTION_PROOF_VERSION
            ),
        },
    )


def _trace_packet_shape_validation_success() -> ObjectiveAgentProviderChildAnswerPacketTraceRecord:
    binding = _make_binding()
    packet = _make_packet(binding)

    report = validate_provider_child_answer_packet_shape(
        report_id="v5_34_6_packet_shape_success_trace",
        packet=packet,
        binding=binding,
    )
    validation = validate_provider_child_answer_packet_shape_report(report)

    passed = (
        report.status
        == OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_SHAPE_VALIDATION_STATUS_VALID
        and validation.is_valid
        and report.packet_id == packet.answer_packet_id
        and report.question_ref == binding.question_ref
        and report.prerequisite_ref == binding.prerequisite_ref
        and not report.consumes_child_answers
        and not report.completes_child_question_prerequisites
        and not report.rolls_prerequisite_readiness
        and not report.marks_workflow_ready
    )

    return ObjectiveAgentProviderChildAnswerPacketTraceRecord(
        outcome_id=OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_TRACE_OUTCOME_SHAPE_VALID,
        outcome_label="Provider-derived child-answer packet shape validation succeeds.",
        passed=passed,
        expected_pass=True,
        holder_has_child_answer_packet=True,
        packet_id=packet.answer_packet_id,
        packet_status=packet.status,
        packet_question_id=packet.question_id,
        packet_source_node_id=packet.source_node_id,
        packet_target_node_id=packet.target_node_id,
        packet_answer_direction=packet.answer_direction,
        packet_source_question_direction=packet.source_question_direction,
        packet_shape_valid=validation.is_valid,
        packet_shape_status=report.status,
        creates_child_answer_packet=False,
        stores_child_answer_packet_in_safe_holder=False,
        consumes_child_answers=report.consumes_child_answers,
        completes_child_question_prerequisites=(
            report.completes_child_question_prerequisites
        ),
        rolls_prerequisite_readiness=report.rolls_prerequisite_readiness,
        builds_uphill_answers=report.builds_uphill_answers,
        consumes_uphill_answers=report.consumes_uphill_answers,
        marks_workflow_ready=report.marks_workflow_ready,
        accepts_provider_output_as_trusted_state=(
            report.accepts_provider_output_as_trusted_state
        ),
        mutates_trusted_state=report.mutates_trusted_state,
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


def _trace_missing_binding_blocked() -> ObjectiveAgentProviderChildAnswerPacketTraceRecord:
    holder: dict[str, Any] = {}

    handler = make_provider_child_answer_packet_builder_handler(holder=holder)
    result = handler(_RuntimeStepFixture())
    boundary_flags = _handler_result_boundary_flags(result)

    passed = (
        result.succeeded is False
        and "missing_provider_answer_ref_binding" in result.blocking_flags
        and DEFAULT_PROVIDER_CHILD_ANSWER_PACKET_HOLDER_KEY not in holder
        and not any(boundary_flags.values())
    )

    return ObjectiveAgentProviderChildAnswerPacketTraceRecord(
        outcome_id=OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_TRACE_OUTCOME_MISSING_BINDING,
        outcome_label="Missing provider answer ref binding is blocked.",
        passed=passed,
        expected_pass=False,
        handler_id=result.handler_id,
        handler_succeeded=result.succeeded,
        holder_has_child_answer_packet=(
            DEFAULT_PROVIDER_CHILD_ANSWER_PACKET_HOLDER_KEY in holder
        ),
        creates_child_answer_packet=False,
        stores_child_answer_packet_in_safe_holder=False,
        warning_flags=list(result.warning_flags),
        blocking_flags=list(result.blocking_flags),
        **boundary_flags,
    )


def _trace_invalid_binding_blocked() -> ObjectiveAgentProviderChildAnswerPacketTraceRecord:
    invalid_binding = replace(
        _make_binding(),
        question_ref="",
    )

    holder: dict[str, Any] = {
        DEFAULT_PROVIDER_ANSWER_REF_BINDING_HOLDER_KEY: invalid_binding,
    }

    handler = make_provider_child_answer_packet_builder_handler(holder=holder)
    result = handler(_RuntimeStepFixture())
    boundary_flags = _handler_result_boundary_flags(result)

    passed = (
        result.succeeded is False
        and any("question_ref" in flag for flag in result.blocking_flags)
        and DEFAULT_PROVIDER_CHILD_ANSWER_PACKET_HOLDER_KEY not in holder
        and not any(boundary_flags.values())
    )

    return ObjectiveAgentProviderChildAnswerPacketTraceRecord(
        outcome_id=OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_TRACE_OUTCOME_INVALID_BINDING,
        outcome_label="Invalid provider answer ref binding is blocked.",
        passed=passed,
        expected_pass=False,
        handler_id=result.handler_id,
        handler_succeeded=result.succeeded,
        holder_has_child_answer_packet=(
            DEFAULT_PROVIDER_CHILD_ANSWER_PACKET_HOLDER_KEY in holder
        ),
        creates_child_answer_packet=False,
        stores_child_answer_packet_in_safe_holder=False,
        warning_flags=list(result.warning_flags),
        blocking_flags=list(result.blocking_flags),
        **boundary_flags,
    )


def _trace_malformed_packet_shape_blocked() -> ObjectiveAgentProviderChildAnswerPacketTraceRecord:
    binding = _make_binding()
    packet = replace(
        _make_packet(binding),
        answer_direction="sideways",
    )

    report = validate_provider_child_answer_packet_shape(
        report_id="v5_34_6_malformed_packet_shape_trace",
        packet=packet,
        binding=binding,
    )
    validation = validate_provider_child_answer_packet_shape_report(report)

    passed = (
        report.status
        == OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_SHAPE_VALIDATION_STATUS_BLOCKED
        and not validation.is_valid
        and any("answer_direction" in flag for flag in report.blocking_flags)
        and not report.consumes_child_answers
        and not report.completes_child_question_prerequisites
        and not report.rolls_prerequisite_readiness
        and not report.marks_workflow_ready
    )

    return ObjectiveAgentProviderChildAnswerPacketTraceRecord(
        outcome_id=OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_TRACE_OUTCOME_MALFORMED_PACKET,
        outcome_label="Malformed provider-derived child-answer packet shape is blocked.",
        passed=passed,
        expected_pass=False,
        holder_has_child_answer_packet=True,
        packet_id=packet.answer_packet_id,
        packet_status=packet.status,
        packet_question_id=packet.question_id,
        packet_source_node_id=packet.source_node_id,
        packet_target_node_id=packet.target_node_id,
        packet_answer_direction=packet.answer_direction,
        packet_source_question_direction=packet.source_question_direction,
        packet_shape_valid=validation.is_valid,
        packet_shape_status=report.status,
        creates_child_answer_packet=False,
        stores_child_answer_packet_in_safe_holder=False,
        consumes_child_answers=report.consumes_child_answers,
        completes_child_question_prerequisites=(
            report.completes_child_question_prerequisites
        ),
        rolls_prerequisite_readiness=report.rolls_prerequisite_readiness,
        builds_uphill_answers=report.builds_uphill_answers,
        consumes_uphill_answers=report.consumes_uphill_answers,
        marks_workflow_ready=report.marks_workflow_ready,
        accepts_provider_output_as_trusted_state=(
            report.accepts_provider_output_as_trusted_state
        ),
        mutates_trusted_state=report.mutates_trusted_state,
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


def _trace_duplicate_packet_builder_attempt() -> ObjectiveAgentProviderChildAnswerPacketTraceRecord:
    holder: dict[str, Any] = {
        DEFAULT_PROVIDER_ANSWER_REF_BINDING_HOLDER_KEY: _make_binding(),
    }

    handler = make_provider_child_answer_packet_builder_handler(holder=holder)
    first_result = handler(_RuntimeStepFixture())
    second_result = handler(_RuntimeStepFixture())

    packet = holder.get(DEFAULT_PROVIDER_CHILD_ANSWER_PACKET_HOLDER_KEY)
    boundary_flags = _handler_result_boundary_flags(second_result)

    passed = (
        first_result.succeeded is True
        and second_result.succeeded is True
        and packet is not None
        and packet.status == "downhill_answer_packet_built"
        and not any(boundary_flags.values())
    )

    return ObjectiveAgentProviderChildAnswerPacketTraceRecord(
        outcome_id=OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_TRACE_OUTCOME_DUPLICATE_ATTEMPT,
        outcome_label="Duplicate packet builder attempt remains packet-only and non-consuming.",
        passed=passed,
        expected_pass=True,
        handler_id=second_result.handler_id,
        handler_succeeded=second_result.succeeded,
        holder_has_child_answer_packet=packet is not None,
        packet_id=_clean_text(getattr(packet, "answer_packet_id", "")),
        packet_status=_clean_text(getattr(packet, "status", "")),
        packet_question_id=_clean_text(getattr(packet, "question_id", "")),
        packet_source_node_id=_clean_text(getattr(packet, "source_node_id", "")),
        packet_target_node_id=_clean_text(getattr(packet, "target_node_id", "")),
        packet_answer_direction=_clean_text(getattr(packet, "answer_direction", "")),
        packet_source_question_direction=_clean_text(
            getattr(packet, "source_question_direction", "")
        ),
        creates_child_answer_packet=True,
        stores_child_answer_packet_in_safe_holder=True,
        warning_flags=list(second_result.warning_flags),
        blocking_flags=list(second_result.blocking_flags),
        metadata={
            "first_result_ref": first_result.result_ref,
            "second_result_ref": second_result.result_ref,
            "duplicate_attempt_policy": (
                "V5.34.6 traces duplicate packet builder attempts as packet-only; "
                "hard duplicate rejection can be tightened later."
            ),
        },
        **boundary_flags,
    )


def build_provider_child_answer_packet_trace_matrix(
    *,
    report_id: str = "v5_34_6_child_answer_packet_builder_trace_matrix",
) -> ObjectiveAgentProviderChildAnswerPacketTraceMatrixReport:
    records = [
        _trace_success_non_consumption_proof(),
        _trace_packet_shape_validation_success(),
        _trace_missing_binding_blocked(),
        _trace_invalid_binding_blocked(),
        _trace_malformed_packet_shape_blocked(),
        _trace_duplicate_packet_builder_attempt(),
    ]

    expected_outcomes = {
        OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_TRACE_OUTCOME_SUCCESS,
        OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_TRACE_OUTCOME_SHAPE_VALID,
        OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_TRACE_OUTCOME_MISSING_BINDING,
        OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_TRACE_OUTCOME_INVALID_BINDING,
        OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_TRACE_OUTCOME_MALFORMED_PACKET,
        OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_TRACE_OUTCOME_DUPLICATE_ATTEMPT,
    }

    observed_outcomes = {record.outcome_id for record in records}

    blocking_flags: list[str] = []
    warning_flags: list[str] = []

    for record in records:
        if not record.passed:
            blocking_flags.append(f"trace_record_failed:{record.outcome_id}")

        if not _record_preserves_non_consumption_boundary(record):
            blocking_flags.append(
                f"trace_record_breached_non_consumption_boundary:{record.outcome_id}"
            )

        if not _record_preserves_protected_boundaries(record):
            blocking_flags.append(
                f"trace_record_breached_protected_boundary:{record.outcome_id}"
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
    all_records_preserve_non_consumption_boundary = all(
        _record_preserves_non_consumption_boundary(record)
        for record in records
    )
    all_records_preserve_protected_boundaries = all(
        _record_preserves_protected_boundaries(record)
        for record in records
    )

    passed = bool(
        not blocking_flags
        and all_expected_outcomes_observed
        and all_records_preserve_non_consumption_boundary
        and all_records_preserve_protected_boundaries
    )

    return ObjectiveAgentProviderChildAnswerPacketTraceMatrixReport(
        version=OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_TRACE_MATRIX_VERSION,
        passed=passed,
        report_id=_clean_text(report_id)
        or "provider_child_answer_packet_trace_matrix",
        report_kind=OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_TRACE_MATRIX_KIND,
        status=(
            OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_TRACE_MATRIX_STATUS_PASSED
            if passed
            else OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_TRACE_MATRIX_STATUS_BLOCKED
        ),
        total_trace_records=len(records),
        expected_pass_count=len([record for record in records if record.expected_pass]),
        expected_blocked_count=len(
            [record for record in records if not record.expected_pass]
        ),
        observed_pass_count=len([record for record in records if record.passed]),
        observed_blocked_count=len([record for record in records if not record.passed]),
        all_expected_outcomes_observed=all_expected_outcomes_observed,
        all_records_preserve_non_consumption_boundary=(
            all_records_preserve_non_consumption_boundary
        ),
        all_records_preserve_protected_boundaries=(
            all_records_preserve_protected_boundaries
        ),
        trace_records=records,
        message=(
            "Provider-derived child-answer packet trace matrix passed."
            if passed
            else "Provider-derived child-answer packet trace matrix was blocked."
        ),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )


def validate_provider_child_answer_packet_trace_matrix(
    report: ObjectiveAgentProviderChildAnswerPacketTraceMatrixReport | None,
) -> ObjectiveAgentProviderChildAnswerPacketTraceMatrixValidation:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    if report is None:
        return ObjectiveAgentProviderChildAnswerPacketTraceMatrixValidation(
            version=OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_TRACE_MATRIX_VERSION,
            is_valid=False,
            blocking_flags=[
                "missing_provider_child_answer_packet_trace_matrix_report"
            ],
        )

    if report.version != OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_TRACE_MATRIX_VERSION:
        blocking_flags.append("invalid_provider_child_answer_packet_trace_matrix_version")

    if not _clean_text(report.report_id):
        blocking_flags.append("missing_provider_child_answer_packet_trace_matrix_report_id")

    if report.report_kind != OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_TRACE_MATRIX_KIND:
        blocking_flags.append("invalid_provider_child_answer_packet_trace_matrix_kind")

    if report.passed:
        if report.status != OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_TRACE_MATRIX_STATUS_PASSED:
            blocking_flags.append("passed_packet_trace_matrix_must_have_passed_status")

        if report.total_trace_records < 6:
            blocking_flags.append("packet_trace_matrix_requires_at_least_six_records")

        if not report.all_expected_outcomes_observed:
            blocking_flags.append("packet_trace_matrix_requires_all_expected_outcomes")

        if not report.all_records_preserve_non_consumption_boundary:
            blocking_flags.append("packet_trace_matrix_requires_non_consumption_boundary")

        if not report.all_records_preserve_protected_boundaries:
            blocking_flags.append("packet_trace_matrix_requires_protected_boundaries")

    if not report.passed:
        if report.status != OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_TRACE_MATRIX_STATUS_BLOCKED:
            blocking_flags.append("blocked_packet_trace_matrix_must_have_blocked_status")

    for record in report.trace_records:
        if not record.passed:
            blocking_flags.append(f"trace_record_failed:{record.outcome_id}")

        if not _record_preserves_non_consumption_boundary(record):
            blocking_flags.append(
                f"trace_record_breached_non_consumption_boundary:{record.outcome_id}"
            )

        if not _record_preserves_protected_boundaries(record):
            blocking_flags.append(
                f"trace_record_breached_protected_boundary:{record.outcome_id}"
            )

    blocking_flags.extend(report.blocking_flags)
    warning_flags.extend(report.warning_flags)

    return ObjectiveAgentProviderChildAnswerPacketTraceMatrixValidation(
        version=OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_TRACE_MATRIX_VERSION,
        is_valid=not blocking_flags,
        report_id=report.report_id,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )