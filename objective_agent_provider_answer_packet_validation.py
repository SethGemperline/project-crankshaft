from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from objective_agent_downhill_answer import (
    OBJECTIVE_AGENT_DOWNHILL_ANSWER_PACKET_KIND,
    OBJECTIVE_AGENT_DOWNHILL_ANSWER_STATUS_BUILT,
    OBJECTIVE_AGENT_DOWNHILL_ANSWER_VERSION,
    ObjectiveAgentDownhillAnswerPacket,
)
from objective_agent_provider_answer_packet_builder import (
    validate_provider_derived_child_answer_packet,
)
from objective_agent_provider_answer_ref_binding import (
    OBJECTIVE_AGENT_PROVIDER_ANSWER_REF_BINDING_STATUS_BOUND,
    OBJECTIVE_AGENT_PROVIDER_ANSWER_REF_BINDING_VERSION,
    ObjectiveAgentProviderAnswerRefBinding,
    validate_provider_answer_ref_binding,
)


# ============================================================
# PROJECT CRANKSHAFT V5.34.4
# PROVIDER-DERIVED CHILD-ANSWER PACKET SHAPE VALIDATION
# ============================================================
#
# What this module does:
# - Validates provider-derived child-answer packet shape.
# - Confirms packet is still bound to the original question ref and
#   prerequisite ref through the V5.34.2 binding record.
# - Confirms source/target node refs, answer body/summary, provenance,
#   provider safety refs, and packet direction.
#
# Boundary:
# - Validation/report only.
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


OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_SHAPE_VALIDATION_VERSION = (
    "v5_34_4_provider_child_answer_packet_shape_validation"
)

OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_SHAPE_VALIDATION_KIND = (
    "objective_agent_provider_child_answer_packet_shape_validation"
)

OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_SHAPE_VALIDATION_STATUS_VALID = (
    "provider_child_answer_packet_shape_valid"
)
OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_SHAPE_VALIDATION_STATUS_BLOCKED = (
    "provider_child_answer_packet_shape_blocked"
)


@dataclass(frozen=True)
class ObjectiveAgentProviderChildAnswerPacketShapeValidationReport:
    version: str
    passed: bool

    report_id: str
    report_kind: str
    status: str

    packet_id: str = ""
    packet_version: str = ""
    packet_kind: str = ""
    packet_status: str = ""

    binding_id: str = ""
    binding_version: str = ""
    binding_status: str = ""

    source_contract_id: str = ""
    source_artifact_id: str = ""
    source_visible_material_id: str = ""
    source_candidate_material_id: str = ""
    source_review_id: str = ""
    intake_id: str = ""

    provider_result_id: str = ""
    provider_safety_reason: str = ""
    budget_trace_id: str = ""

    source_node_id: str = ""
    source_node_label: str = ""
    target_node_id: str = ""
    target_node_label: str = ""

    question_id: str = ""
    question_ref: str = ""
    question_text: str = ""
    prerequisite_ref: str = ""

    answer_text_present: bool = False
    answer_summary_present: bool = False
    source_question_direction: str = ""
    answer_direction: str = ""

    provenance_chain: list[str] = field(default_factory=list)

    # V5.34.4 intended behavior.
    validates_packet_shape_only: bool = True
    requires_packet_built_status: bool = True
    requires_binding_record: bool = True
    requires_question_ref: bool = True
    requires_prerequisite_ref: bool = True
    requires_source_and_target_nodes: bool = True
    requires_answer_body_and_summary: bool = True
    requires_provider_safety_ref: bool = True
    requires_provenance_chain: bool = True
    packet_consumption_is_later_step: bool = True
    prerequisite_completion_is_later_step: bool = True
    readiness_rollup_is_later_step: bool = True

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
class ObjectiveAgentProviderChildAnswerPacketShapeValidation:
    version: str
    is_valid: bool

    report_id: str = ""
    packet_id: str = ""

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def validate_provider_child_answer_packet_shape(
    *,
    report_id: str,
    packet: Optional[ObjectiveAgentDownhillAnswerPacket],
    binding: Optional[ObjectiveAgentProviderAnswerRefBinding],
    metadata: Optional[dict[str, Any]] = None,
    warning_flags: Optional[list[str]] = None,
    blocking_flags: Optional[list[str]] = None,
) -> ObjectiveAgentProviderChildAnswerPacketShapeValidationReport:
    merged_warning_flags = list(warning_flags or [])
    merged_blocking_flags = list(blocking_flags or [])

    cleaned_report_id = _clean_text(report_id)

    if not cleaned_report_id:
        merged_blocking_flags.append("missing_provider_child_answer_packet_shape_report_id")

    packet_blockers = validate_provider_derived_child_answer_packet(packet)
    binding_validation = validate_provider_answer_ref_binding(binding)

    merged_blocking_flags.extend(
        f"provider_child_answer_packet:{flag}"
        for flag in packet_blockers
    )
    merged_warning_flags.extend(
        f"provider_answer_ref_binding:{flag}"
        for flag in binding_validation.warning_flags
    )
    merged_blocking_flags.extend(
        f"provider_answer_ref_binding:{flag}"
        for flag in binding_validation.blocking_flags
    )

    if packet is None:
        merged_blocking_flags.append("missing_child_answer_packet_for_shape_validation")

    if binding is None:
        merged_blocking_flags.append("missing_answer_ref_binding_for_shape_validation")

    if packet is not None:
        if packet.version != OBJECTIVE_AGENT_DOWNHILL_ANSWER_VERSION:
            merged_blocking_flags.append("packet_shape_requires_downhill_answer_version")

        if packet.packet_kind != OBJECTIVE_AGENT_DOWNHILL_ANSWER_PACKET_KIND:
            merged_blocking_flags.append("packet_shape_requires_downhill_answer_packet_kind")

        if packet.status != OBJECTIVE_AGENT_DOWNHILL_ANSWER_STATUS_BUILT:
            merged_blocking_flags.append("packet_shape_requires_built_packet_status")

    if binding is not None:
        if binding.version != OBJECTIVE_AGENT_PROVIDER_ANSWER_REF_BINDING_VERSION:
            merged_blocking_flags.append("packet_shape_requires_v5_34_2_binding")

        if binding.status != OBJECTIVE_AGENT_PROVIDER_ANSWER_REF_BINDING_STATUS_BOUND:
            merged_blocking_flags.append("packet_shape_requires_bound_binding")

        required_binding_fields = {
            "question_ref": binding.question_ref,
            "prerequisite_ref": binding.prerequisite_ref,
            "source_node_id": binding.source_node_id,
            "target_node_id": binding.target_node_id,
            "answer_text": binding.answer_text,
            "answer_summary": binding.answer_summary,
            "provider_safety_reason": binding.provider_safety_reason,
        }

        for field_name, field_value in required_binding_fields.items():
            if not _clean_text(field_value):
                merged_blocking_flags.append(f"packet_shape_missing_binding_{field_name}")

        if not list(binding.provenance_chain or []):
            merged_blocking_flags.append("packet_shape_missing_provenance_chain")

    if packet is not None and binding is not None:
        mismatch_checks = {
            "question_id": (packet.question_id, binding.question_id),
            "question_text": (packet.question_text, binding.question_text),
            "source_node_id": (packet.source_node_id, binding.source_node_id),
            "source_node_label": (packet.source_node_label, binding.source_node_label),
            "target_node_id": (packet.target_node_id, binding.target_node_id),
            "target_node_label": (packet.target_node_label, binding.target_node_label),
            "answer_text": (packet.answer_text, binding.answer_text),
            "answer_summary": (packet.answer_summary, binding.answer_summary),
            "source_question_direction": (
                packet.source_question_direction,
                binding.source_question_direction,
            ),
            "answer_direction": (packet.answer_direction, binding.answer_direction),
        }

        for field_name, values in mismatch_checks.items():
            packet_value, binding_value = values

            if _clean_text(packet_value) != _clean_text(binding_value):
                merged_blocking_flags.append(f"packet_binding_mismatch_{field_name}")

        if packet.child_latest_artifact_ref != binding.source_artifact_id:
            merged_blocking_flags.append("packet_binding_mismatch_source_artifact_id")

    passed = not merged_blocking_flags

    return ObjectiveAgentProviderChildAnswerPacketShapeValidationReport(
        version=OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_SHAPE_VALIDATION_VERSION,
        passed=passed,
        report_id=cleaned_report_id or "provider_child_answer_packet_shape_validation",
        report_kind=OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_SHAPE_VALIDATION_KIND,
        status=(
            OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_SHAPE_VALIDATION_STATUS_VALID
            if passed
            else OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_SHAPE_VALIDATION_STATUS_BLOCKED
        ),
        packet_id=(
            _clean_text(getattr(packet, "answer_packet_id", ""))
            if packet is not None
            else ""
        ),
        packet_version=(
            _clean_text(getattr(packet, "version", ""))
            if packet is not None
            else ""
        ),
        packet_kind=(
            _clean_text(getattr(packet, "packet_kind", ""))
            if packet is not None
            else ""
        ),
        packet_status=(
            _clean_text(getattr(packet, "status", ""))
            if packet is not None
            else ""
        ),
        binding_id=(
            _clean_text(getattr(binding, "binding_id", ""))
            if binding is not None
            else ""
        ),
        binding_version=(
            _clean_text(getattr(binding, "version", ""))
            if binding is not None
            else ""
        ),
        binding_status=(
            _clean_text(getattr(binding, "status", ""))
            if binding is not None
            else ""
        ),
        source_contract_id=(
            _clean_text(getattr(binding, "source_contract_id", ""))
            if binding is not None
            else ""
        ),
        source_artifact_id=(
            _clean_text(getattr(binding, "source_artifact_id", ""))
            if binding is not None
            else ""
        ),
        source_visible_material_id=(
            _clean_text(getattr(binding, "source_visible_material_id", ""))
            if binding is not None
            else ""
        ),
        source_candidate_material_id=(
            _clean_text(getattr(binding, "source_candidate_material_id", ""))
            if binding is not None
            else ""
        ),
        source_review_id=(
            _clean_text(getattr(binding, "source_review_id", ""))
            if binding is not None
            else ""
        ),
        intake_id=(
            _clean_text(getattr(binding, "intake_id", ""))
            if binding is not None
            else ""
        ),
        provider_result_id=(
            _clean_text(getattr(binding, "provider_result_id", ""))
            if binding is not None
            else ""
        ),
        provider_safety_reason=(
            _clean_text(getattr(binding, "provider_safety_reason", ""))
            if binding is not None
            else ""
        ),
        budget_trace_id=(
            _clean_text(getattr(binding, "budget_trace_id", ""))
            if binding is not None
            else ""
        ),
        source_node_id=(
            _clean_text(getattr(binding, "source_node_id", ""))
            if binding is not None
            else ""
        ),
        source_node_label=(
            _clean_text(getattr(binding, "source_node_label", ""))
            if binding is not None
            else ""
        ),
        target_node_id=(
            _clean_text(getattr(binding, "target_node_id", ""))
            if binding is not None
            else ""
        ),
        target_node_label=(
            _clean_text(getattr(binding, "target_node_label", ""))
            if binding is not None
            else ""
        ),
        question_id=(
            _clean_text(getattr(binding, "question_id", ""))
            if binding is not None
            else ""
        ),
        question_ref=(
            _clean_text(getattr(binding, "question_ref", ""))
            if binding is not None
            else ""
        ),
        question_text=(
            _clean_text(getattr(binding, "question_text", ""))
            if binding is not None
            else ""
        ),
        prerequisite_ref=(
            _clean_text(getattr(binding, "prerequisite_ref", ""))
            if binding is not None
            else ""
        ),
        answer_text_present=bool(
            _clean_text(getattr(packet, "answer_text", ""))
            if packet is not None
            else False
        ),
        answer_summary_present=bool(
            _clean_text(getattr(packet, "answer_summary", ""))
            if packet is not None
            else False
        ),
        source_question_direction=(
            _clean_text(getattr(packet, "source_question_direction", ""))
            if packet is not None
            else ""
        ),
        answer_direction=(
            _clean_text(getattr(packet, "answer_direction", ""))
            if packet is not None
            else ""
        ),
        provenance_chain=(
            list(getattr(binding, "provenance_chain", []) or [])
            if binding is not None
            else []
        ),
        validates_packet_shape_only=True,
        requires_packet_built_status=True,
        requires_binding_record=True,
        requires_question_ref=True,
        requires_prerequisite_ref=True,
        requires_source_and_target_nodes=True,
        requires_answer_body_and_summary=True,
        requires_provider_safety_ref=True,
        requires_provenance_chain=True,
        packet_consumption_is_later_step=True,
        prerequisite_completion_is_later_step=True,
        readiness_rollup_is_later_step=True,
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
            "Provider-derived child-answer packet shape is valid."
            if passed
            else "Provider-derived child-answer packet shape validation was blocked."
        ),
        warning_flags=merged_warning_flags,
        blocking_flags=merged_blocking_flags,
        metadata=dict(metadata or {}),
    )


def validate_provider_child_answer_packet_shape_report(
    report: Optional[ObjectiveAgentProviderChildAnswerPacketShapeValidationReport],
) -> ObjectiveAgentProviderChildAnswerPacketShapeValidation:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    if report is None:
        return ObjectiveAgentProviderChildAnswerPacketShapeValidation(
            version=OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_SHAPE_VALIDATION_VERSION,
            is_valid=False,
            blocking_flags=["missing_provider_child_answer_packet_shape_report"],
        )

    if report.version != OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_SHAPE_VALIDATION_VERSION:
        blocking_flags.append("invalid_provider_child_answer_packet_shape_report_version")

    if not _clean_text(report.report_id):
        blocking_flags.append("missing_provider_child_answer_packet_shape_report_id")

    if report.report_kind != OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_SHAPE_VALIDATION_KIND:
        blocking_flags.append("invalid_provider_child_answer_packet_shape_report_kind")

    if report.passed:
        if report.status != OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_SHAPE_VALIDATION_STATUS_VALID:
            blocking_flags.append("passed_packet_shape_report_must_have_valid_status")

        required_fields = {
            "packet_id": report.packet_id,
            "binding_id": report.binding_id,
            "source_artifact_id": report.source_artifact_id,
            "source_node_id": report.source_node_id,
            "target_node_id": report.target_node_id,
            "question_id": report.question_id,
            "question_ref": report.question_ref,
            "question_text": report.question_text,
            "prerequisite_ref": report.prerequisite_ref,
            "provider_safety_reason": report.provider_safety_reason,
        }

        for field_name, field_value in required_fields.items():
            if not _clean_text(field_value):
                blocking_flags.append(f"passed_packet_shape_missing_{field_name}")

        if report.packet_status != OBJECTIVE_AGENT_DOWNHILL_ANSWER_STATUS_BUILT:
            blocking_flags.append("passed_packet_shape_requires_built_packet")

        if not report.answer_text_present:
            blocking_flags.append("passed_packet_shape_requires_answer_text")

        if not report.answer_summary_present:
            blocking_flags.append("passed_packet_shape_requires_answer_summary")

        if not report.provenance_chain:
            blocking_flags.append("passed_packet_shape_requires_provenance_chain")

    if not report.passed:
        if report.status != OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_SHAPE_VALIDATION_STATUS_BLOCKED:
            blocking_flags.append("blocked_packet_shape_report_must_have_blocked_status")

    required_true_flags = {
        "validates_packet_shape_only": report.validates_packet_shape_only,
        "requires_packet_built_status": report.requires_packet_built_status,
        "requires_binding_record": report.requires_binding_record,
        "requires_question_ref": report.requires_question_ref,
        "requires_prerequisite_ref": report.requires_prerequisite_ref,
        "requires_source_and_target_nodes": report.requires_source_and_target_nodes,
        "requires_answer_body_and_summary": report.requires_answer_body_and_summary,
        "requires_provider_safety_ref": report.requires_provider_safety_ref,
        "requires_provenance_chain": report.requires_provenance_chain,
        "packet_consumption_is_later_step": report.packet_consumption_is_later_step,
        "prerequisite_completion_is_later_step": (
            report.prerequisite_completion_is_later_step
        ),
        "readiness_rollup_is_later_step": report.readiness_rollup_is_later_step,
    }

    for flag_name, flag_value in required_true_flags.items():
        if flag_value is not True:
            blocking_flags.append(f"packet_shape_requires_{flag_name}")

    forbidden_true_flags = {
        "creates_child_answer_packet": report.creates_child_answer_packet,
        "consumes_child_answers": report.consumes_child_answers,
        "completes_child_question_prerequisites": (
            report.completes_child_question_prerequisites
        ),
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
            blocking_flags.append(f"packet_shape_may_not_{flag_name}")

    blocking_flags.extend(report.blocking_flags)
    warning_flags.extend(report.warning_flags)

    return ObjectiveAgentProviderChildAnswerPacketShapeValidation(
        version=OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_SHAPE_VALIDATION_VERSION,
        is_valid=not blocking_flags,
        report_id=report.report_id,
        packet_id=report.packet_id,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )