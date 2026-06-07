from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from objective_agent_provider_answer_packet_builder import (
    OBJECTIVE_AGENT_PROVIDER_ANSWER_PACKET_CONTRACT_STATUS_READY,
    OBJECTIVE_AGENT_PROVIDER_ANSWER_PACKET_CONTRACT_VERSION,
    ObjectiveAgentProviderAnswerPacketContract,
    validate_provider_answer_packet_contract,
)


# ============================================================
# PROJECT CRANKSHAFT V5.34.2
# QUESTION / PREREQUISITE REF BINDING
# ============================================================
#
# What this module does:
# - Defines a binding record that ties a provider-derived answer packet
#   contract to the exact routed child question ref and prerequisite ref.
# - Preserves source/target node refs, question refs, prerequisite refs,
#   source artifact refs, provider refs, and provenance.
#
# Boundary:
# - Binding record only.
# - Does not build the child-answer packet yet.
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


OBJECTIVE_AGENT_PROVIDER_ANSWER_REF_BINDING_VERSION = (
    "v5_34_2_question_prerequisite_ref_binding"
)

OBJECTIVE_AGENT_PROVIDER_ANSWER_REF_BINDING_KIND = (
    "objective_agent_provider_answer_ref_binding"
)

OBJECTIVE_AGENT_PROVIDER_ANSWER_REF_BINDING_STATUS_BOUND = (
    "provider_answer_refs_bound"
)
OBJECTIVE_AGENT_PROVIDER_ANSWER_REF_BINDING_STATUS_BLOCKED = (
    "provider_answer_ref_binding_blocked"
)


@dataclass(frozen=True)
class ObjectiveAgentProviderAnswerRefBinding:
    version: str
    built: bool

    binding_id: str
    binding_kind: str
    status: str

    source_contract_id: str = ""
    source_contract_version: str = ""
    source_contract_status: str = ""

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

    answer_text: str = ""
    answer_summary: str = ""
    answer_direction: str = ""
    source_question_direction: str = ""

    provenance_chain: list[str] = field(default_factory=list)

    # V5.34.2 intended behavior.
    binding_record_only: bool = True
    binds_to_specific_question_ref: bool = True
    binds_to_specific_prerequisite_ref: bool = True
    binds_to_specific_source_node: bool = True
    binds_to_specific_target_node: bool = True
    preserves_answer_packet_contract_refs: bool = True
    preserves_artifact_refs: bool = True
    preserves_provider_refs: bool = True
    packet_builder_required_later: bool = True
    packet_creation_is_later_step: bool = True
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
class ObjectiveAgentProviderAnswerRefBindingValidation:
    version: str
    is_valid: bool

    binding_id: str = ""

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def build_provider_answer_ref_binding(
    *,
    binding_id: str,
    contract: Optional[ObjectiveAgentProviderAnswerPacketContract],
    metadata: Optional[dict[str, Any]] = None,
    warning_flags: Optional[list[str]] = None,
    blocking_flags: Optional[list[str]] = None,
) -> ObjectiveAgentProviderAnswerRefBinding:
    contract_validation = validate_provider_answer_packet_contract(contract)

    merged_warning_flags = [
        *list(warning_flags or []),
        *[
            f"provider_answer_packet_contract:{flag}"
            for flag in contract_validation.warning_flags
        ],
    ]

    merged_blocking_flags = [
        *list(blocking_flags or []),
        *[
            f"provider_answer_packet_contract:{flag}"
            for flag in contract_validation.blocking_flags
        ],
    ]

    cleaned_binding_id = _clean_text(binding_id)

    if not cleaned_binding_id:
        merged_blocking_flags.append("missing_provider_answer_ref_binding_id")

    if contract is None:
        merged_blocking_flags.append("missing_provider_answer_packet_contract")
    else:
        if contract.version != OBJECTIVE_AGENT_PROVIDER_ANSWER_PACKET_CONTRACT_VERSION:
            merged_blocking_flags.append(
                "answer_ref_binding_requires_v5_34_1_contract"
            )

        if contract.status != OBJECTIVE_AGENT_PROVIDER_ANSWER_PACKET_CONTRACT_STATUS_READY:
            merged_blocking_flags.append(
                "answer_ref_binding_requires_ready_answer_packet_contract"
            )

        if not contract.built:
            merged_blocking_flags.append(
                "answer_ref_binding_requires_built_answer_packet_contract"
            )

        required_contract_fields = {
            "source_artifact_id": contract.source_artifact_id,
            "source_node_id": contract.source_node_id,
            "target_node_id": contract.target_node_id,
            "question_id": contract.question_id,
            "question_ref": contract.question_ref,
            "question_text": contract.question_text,
            "prerequisite_ref": contract.prerequisite_ref,
            "answer_text": contract.answer_text,
            "answer_summary": contract.answer_summary,
        }

        for field_name, field_value in required_contract_fields.items():
            if not _clean_text(field_value):
                merged_blocking_flags.append(
                    f"answer_ref_binding_missing_{field_name}"
                )

        if contract.creates_child_answer_packet:
            merged_blocking_flags.append(
                "answer_ref_binding_source_contract_may_not_create_packet"
            )

        if contract.consumes_child_answers:
            merged_blocking_flags.append(
                "answer_ref_binding_source_contract_may_not_consume_answers"
            )

        if contract.completes_child_question_prerequisites:
            merged_blocking_flags.append(
                "answer_ref_binding_source_contract_may_not_complete_prerequisites"
            )

        if contract.rolls_prerequisite_readiness:
            merged_blocking_flags.append(
                "answer_ref_binding_source_contract_may_not_roll_readiness"
            )

        if contract.marks_workflow_ready:
            merged_blocking_flags.append(
                "answer_ref_binding_source_contract_may_not_mark_workflow_ready"
            )

    built = not merged_blocking_flags

    return ObjectiveAgentProviderAnswerRefBinding(
        version=OBJECTIVE_AGENT_PROVIDER_ANSWER_REF_BINDING_VERSION,
        built=built,
        binding_id=cleaned_binding_id or "provider_answer_ref_binding",
        binding_kind=OBJECTIVE_AGENT_PROVIDER_ANSWER_REF_BINDING_KIND,
        status=(
            OBJECTIVE_AGENT_PROVIDER_ANSWER_REF_BINDING_STATUS_BOUND
            if built
            else OBJECTIVE_AGENT_PROVIDER_ANSWER_REF_BINDING_STATUS_BLOCKED
        ),
        source_contract_id=(
            _clean_text(getattr(contract, "contract_id", ""))
            if contract is not None
            else ""
        ),
        source_contract_version=(
            _clean_text(getattr(contract, "version", ""))
            if contract is not None
            else ""
        ),
        source_contract_status=(
            _clean_text(getattr(contract, "status", ""))
            if contract is not None
            else ""
        ),
        source_artifact_id=(
            _clean_text(getattr(contract, "source_artifact_id", ""))
            if contract is not None
            else ""
        ),
        source_visible_material_id=(
            _clean_text(getattr(contract, "source_visible_material_id", ""))
            if contract is not None
            else ""
        ),
        source_candidate_material_id=(
            _clean_text(getattr(contract, "source_candidate_material_id", ""))
            if contract is not None
            else ""
        ),
        source_review_id=(
            _clean_text(getattr(contract, "source_review_id", ""))
            if contract is not None
            else ""
        ),
        intake_id=(
            _clean_text(getattr(contract, "intake_id", ""))
            if contract is not None
            else ""
        ),
        provider_result_id=(
            _clean_text(getattr(contract, "provider_result_id", ""))
            if contract is not None
            else ""
        ),
        provider_safety_reason=(
            _clean_text(getattr(contract, "provider_safety_reason", ""))
            if contract is not None
            else ""
        ),
        budget_trace_id=(
            _clean_text(getattr(contract, "budget_trace_id", ""))
            if contract is not None
            else ""
        ),
        source_node_id=(
            _clean_text(getattr(contract, "source_node_id", ""))
            if contract is not None
            else ""
        ),
        source_node_label=(
            _clean_text(getattr(contract, "source_node_label", ""))
            if contract is not None
            else ""
        ),
        target_node_id=(
            _clean_text(getattr(contract, "target_node_id", ""))
            if contract is not None
            else ""
        ),
        target_node_label=(
            _clean_text(getattr(contract, "target_node_label", ""))
            if contract is not None
            else ""
        ),
        question_id=(
            _clean_text(getattr(contract, "question_id", ""))
            if contract is not None
            else ""
        ),
        question_ref=(
            _clean_text(getattr(contract, "question_ref", ""))
            if contract is not None
            else ""
        ),
        question_text=(
            _clean_text(getattr(contract, "question_text", ""))
            if contract is not None
            else ""
        ),
        prerequisite_ref=(
            _clean_text(getattr(contract, "prerequisite_ref", ""))
            if contract is not None
            else ""
        ),
        answer_text=(
            _clean_text(getattr(contract, "answer_text", ""))
            if contract is not None
            else ""
        ),
        answer_summary=(
            _clean_text(getattr(contract, "answer_summary", ""))
            if contract is not None
            else ""
        ),
        answer_direction=(
            _clean_text(getattr(contract, "answer_direction", ""))
            if contract is not None
            else ""
        ),
        source_question_direction=(
            _clean_text(getattr(contract, "source_question_direction", ""))
            if contract is not None
            else ""
        ),
        provenance_chain=(
            list(getattr(contract, "provenance_chain", []) or [])
            if contract is not None
            else []
        ),
        message=(
            "Provider-derived answer refs were bound to question and prerequisite."
            if built
            else "Provider-derived answer ref binding was blocked."
        ),
        warning_flags=merged_warning_flags,
        blocking_flags=merged_blocking_flags,
        metadata=dict(metadata or {}),
    )


def validate_provider_answer_ref_binding(
    binding: Optional[ObjectiveAgentProviderAnswerRefBinding],
) -> ObjectiveAgentProviderAnswerRefBindingValidation:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    if binding is None:
        return ObjectiveAgentProviderAnswerRefBindingValidation(
            version=OBJECTIVE_AGENT_PROVIDER_ANSWER_REF_BINDING_VERSION,
            is_valid=False,
            blocking_flags=["missing_provider_answer_ref_binding"],
        )

    if binding.version != OBJECTIVE_AGENT_PROVIDER_ANSWER_REF_BINDING_VERSION:
        blocking_flags.append("invalid_provider_answer_ref_binding_version")

    if not _clean_text(binding.binding_id):
        blocking_flags.append("missing_provider_answer_ref_binding_id")

    if binding.binding_kind != OBJECTIVE_AGENT_PROVIDER_ANSWER_REF_BINDING_KIND:
        blocking_flags.append("invalid_provider_answer_ref_binding_kind")

    if binding.built:
        if binding.status != OBJECTIVE_AGENT_PROVIDER_ANSWER_REF_BINDING_STATUS_BOUND:
            blocking_flags.append("built_answer_ref_binding_must_have_bound_status")

        required_fields = {
            "source_contract_id": binding.source_contract_id,
            "source_artifact_id": binding.source_artifact_id,
            "source_node_id": binding.source_node_id,
            "target_node_id": binding.target_node_id,
            "question_id": binding.question_id,
            "question_ref": binding.question_ref,
            "question_text": binding.question_text,
            "prerequisite_ref": binding.prerequisite_ref,
            "answer_text": binding.answer_text,
            "answer_summary": binding.answer_summary,
        }

        for field_name, field_value in required_fields.items():
            if not _clean_text(field_value):
                blocking_flags.append(f"built_answer_ref_binding_missing_{field_name}")

    if not binding.built:
        if binding.status != OBJECTIVE_AGENT_PROVIDER_ANSWER_REF_BINDING_STATUS_BLOCKED:
            blocking_flags.append("blocked_answer_ref_binding_must_have_blocked_status")

    required_true_flags = {
        "binding_record_only": binding.binding_record_only,
        "binds_to_specific_question_ref": binding.binds_to_specific_question_ref,
        "binds_to_specific_prerequisite_ref": (
            binding.binds_to_specific_prerequisite_ref
        ),
        "binds_to_specific_source_node": binding.binds_to_specific_source_node,
        "binds_to_specific_target_node": binding.binds_to_specific_target_node,
        "preserves_answer_packet_contract_refs": (
            binding.preserves_answer_packet_contract_refs
        ),
        "preserves_artifact_refs": binding.preserves_artifact_refs,
        "preserves_provider_refs": binding.preserves_provider_refs,
        "packet_builder_required_later": binding.packet_builder_required_later,
        "packet_creation_is_later_step": binding.packet_creation_is_later_step,
        "packet_consumption_is_later_step": binding.packet_consumption_is_later_step,
        "prerequisite_completion_is_later_step": (
            binding.prerequisite_completion_is_later_step
        ),
        "readiness_rollup_is_later_step": binding.readiness_rollup_is_later_step,
    }

    for flag_name, flag_value in required_true_flags.items():
        if flag_value is not True:
            blocking_flags.append(f"answer_ref_binding_requires_{flag_name}")

    forbidden_true_flags = {
        "creates_child_answer_packet": binding.creates_child_answer_packet,
        "consumes_child_answers": binding.consumes_child_answers,
        "completes_child_question_prerequisites": (
            binding.completes_child_question_prerequisites
        ),
        "rolls_prerequisite_readiness": binding.rolls_prerequisite_readiness,
        "builds_uphill_answers": binding.builds_uphill_answers,
        "consumes_uphill_answers": binding.consumes_uphill_answers,
        "marks_workflow_ready": binding.marks_workflow_ready,
        "accepts_provider_output_as_trusted_state": (
            binding.accepts_provider_output_as_trusted_state
        ),
        "mutates_trusted_state": binding.mutates_trusted_state,
        "mutates_agent_registry": binding.mutates_agent_registry,
        "mutates_workflow": binding.mutates_workflow,
        "mutates_node_metadata": binding.mutates_node_metadata,
        "creates_runtime_tasks": binding.creates_runtime_tasks,
        "mutates_runtime_topology": binding.mutates_runtime_topology,
        "mutates_objective_tree_structure": binding.mutates_objective_tree_structure,
        "recursive_execution_started": binding.recursive_execution_started,
        "calls_live_provider": binding.calls_live_provider,
        "routes_or_controls_judgment": binding.routes_or_controls_judgment,
        "organic_growth_enabled": binding.organic_growth_enabled,
    }

    for flag_name, flag_value in forbidden_true_flags.items():
        if flag_value is True:
            blocking_flags.append(f"answer_ref_binding_may_not_{flag_name}")

    blocking_flags.extend(binding.blocking_flags)
    warning_flags.extend(binding.warning_flags)

    return ObjectiveAgentProviderAnswerRefBindingValidation(
        version=OBJECTIVE_AGENT_PROVIDER_ANSWER_REF_BINDING_VERSION,
        is_valid=not blocking_flags,
        binding_id=binding.binding_id,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )