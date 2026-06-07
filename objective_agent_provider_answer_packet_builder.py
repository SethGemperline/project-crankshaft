from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from objective_agent_answer_shaped_artifact import (
    OBJECTIVE_AGENT_ANSWER_SHAPED_ARTIFACT_STATUS_NORMALIZED,
    ObjectiveAgentAnswerShapedArtifact,
    validate_answer_shaped_artifact,
)


# ============================================================
# PROJECT CRANKSHAFT V5.34.1
# ANSWER ARTIFACT TO CHILD-ANSWER PACKET CONTRACT
# ============================================================
#
# What this module does:
# - Defines the contract for converting a normalized provider-derived
#   answer-shaped artifact into a later child-answer packet.
# - Binds the artifact to the original routed question and prerequisite refs.
# - Preserves provider/candidate/review/intake/provenance refs.
#
# Boundary:
# - Contract only.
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


OBJECTIVE_AGENT_PROVIDER_ANSWER_PACKET_CONTRACT_VERSION = (
    "v5_34_1_answer_artifact_child_answer_packet_contract"
)

OBJECTIVE_AGENT_PROVIDER_ANSWER_PACKET_CONTRACT_KIND = (
    "objective_agent_provider_answer_packet_contract"
)

OBJECTIVE_AGENT_PROVIDER_ANSWER_PACKET_CONTRACT_STATUS_READY = (
    "provider_answer_packet_contract_ready"
)
OBJECTIVE_AGENT_PROVIDER_ANSWER_PACKET_CONTRACT_STATUS_BLOCKED = (
    "provider_answer_packet_contract_blocked"
)

OBJECTIVE_AGENT_PROVIDER_ANSWER_PACKET_DIRECTION_UPHILL = "uphill"
OBJECTIVE_AGENT_PROVIDER_ANSWER_PACKET_SOURCE_QUESTION_DIRECTION_DOWNHILL = "downhill"


@dataclass(frozen=True)
class ObjectiveAgentProviderAnswerPacketContract:
    version: str
    built: bool

    contract_id: str
    contract_kind: str
    status: str

    source_artifact_id: str = ""
    source_artifact_version: str = ""
    source_artifact_status: str = ""
    source_artifact_trust_level: str = ""

    source_visible_material_id: str = ""
    source_candidate_material_id: str = ""
    source_review_id: str = ""
    source_review_decision: str = ""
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
    answer_direction: str = OBJECTIVE_AGENT_PROVIDER_ANSWER_PACKET_DIRECTION_UPHILL
    source_question_direction: str = (
        OBJECTIVE_AGENT_PROVIDER_ANSWER_PACKET_SOURCE_QUESTION_DIRECTION_DOWNHILL
    )

    provenance_chain: list[str] = field(default_factory=list)

    # V5.34.1 intended behavior.
    defines_artifact_to_child_answer_packet_contract: bool = True
    requires_normalized_answer_shaped_artifact: bool = True
    requires_question_ref_binding: bool = True
    requires_prerequisite_ref_binding: bool = True
    requires_source_and_target_node_binding: bool = True
    packet_builder_required_later: bool = True
    packet_creation_is_later_step: bool = True
    packet_consumption_is_later_step: bool = True
    prerequisite_completion_is_later_step: bool = True
    readiness_rollup_is_later_step: bool = True
    provider_output_remains_untrusted_until_packet_consumption: bool = True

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
class ObjectiveAgentProviderAnswerPacketContractValidation:
    version: str
    is_valid: bool

    contract_id: str = ""

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def build_provider_answer_packet_contract(
    *,
    contract_id: str,
    artifact: Optional[ObjectiveAgentAnswerShapedArtifact],
    source_node_id: str,
    source_node_label: str,
    target_node_id: str,
    target_node_label: str,
    question_id: str,
    question_ref: str,
    question_text: str,
    prerequisite_ref: str,
    metadata: Optional[dict[str, Any]] = None,
    warning_flags: Optional[list[str]] = None,
    blocking_flags: Optional[list[str]] = None,
) -> ObjectiveAgentProviderAnswerPacketContract:
    artifact_validation = validate_answer_shaped_artifact(artifact)

    merged_warning_flags = [
        *list(warning_flags or []),
        *[
            f"answer_shaped_artifact:{flag}"
            for flag in artifact_validation.warning_flags
        ],
    ]

    merged_blocking_flags = [
        *list(blocking_flags or []),
        *[
            f"answer_shaped_artifact:{flag}"
            for flag in artifact_validation.blocking_flags
        ],
    ]

    cleaned_contract_id = _clean_text(contract_id)

    if not cleaned_contract_id:
        merged_blocking_flags.append("missing_provider_answer_packet_contract_id")

    if artifact is None:
        merged_blocking_flags.append("missing_answer_shaped_artifact")
    else:
        if artifact.status != OBJECTIVE_AGENT_ANSWER_SHAPED_ARTIFACT_STATUS_NORMALIZED:
            merged_blocking_flags.append(
                "provider_answer_packet_contract_requires_normalized_artifact"
            )

        if not artifact.built:
            merged_blocking_flags.append(
                "provider_answer_packet_contract_requires_built_artifact"
            )

        if artifact.creates_child_answer_packet:
            merged_blocking_flags.append(
                "source_artifact_may_not_already_create_child_answer_packet"
            )

        if artifact.consumes_child_answers:
            merged_blocking_flags.append(
                "source_artifact_may_not_consume_child_answers"
            )

        if artifact.completes_child_question_prerequisites:
            merged_blocking_flags.append(
                "source_artifact_may_not_complete_prerequisites"
            )

        if artifact.rolls_prerequisite_readiness:
            merged_blocking_flags.append("source_artifact_may_not_roll_readiness")

        if artifact.marks_workflow_ready:
            merged_blocking_flags.append("source_artifact_may_not_mark_workflow_ready")

    required_text_fields = {
        "source_node_id": source_node_id,
        "target_node_id": target_node_id,
        "question_id": question_id,
        "question_ref": question_ref,
        "question_text": question_text,
        "prerequisite_ref": prerequisite_ref,
    }

    for field_name, field_value in required_text_fields.items():
        if not _clean_text(field_value):
            merged_blocking_flags.append(f"missing_{field_name}")

    answer_text = (
        _clean_text(getattr(artifact, "normalized_answer_text", ""))
        if artifact is not None
        else ""
    )
    answer_summary = (
        _clean_text(getattr(artifact, "normalized_answer_summary", ""))
        if artifact is not None
        else ""
    )

    if not answer_text:
        merged_blocking_flags.append("missing_artifact_answer_text")

    if not answer_summary:
        merged_blocking_flags.append("missing_artifact_answer_summary")

    built = not merged_blocking_flags

    return ObjectiveAgentProviderAnswerPacketContract(
        version=OBJECTIVE_AGENT_PROVIDER_ANSWER_PACKET_CONTRACT_VERSION,
        built=built,
        contract_id=cleaned_contract_id or "provider_answer_packet_contract",
        contract_kind=OBJECTIVE_AGENT_PROVIDER_ANSWER_PACKET_CONTRACT_KIND,
        status=(
            OBJECTIVE_AGENT_PROVIDER_ANSWER_PACKET_CONTRACT_STATUS_READY
            if built
            else OBJECTIVE_AGENT_PROVIDER_ANSWER_PACKET_CONTRACT_STATUS_BLOCKED
        ),
        source_artifact_id=(
            _clean_text(getattr(artifact, "artifact_id", ""))
            if artifact is not None
            else ""
        ),
        source_artifact_version=(
            _clean_text(getattr(artifact, "version", ""))
            if artifact is not None
            else ""
        ),
        source_artifact_status=(
            _clean_text(getattr(artifact, "status", ""))
            if artifact is not None
            else ""
        ),
        source_artifact_trust_level=(
            _clean_text(getattr(artifact, "trust_level", ""))
            if artifact is not None
            else ""
        ),
        source_visible_material_id=(
            _clean_text(getattr(artifact, "source_visible_material_id", ""))
            if artifact is not None
            else ""
        ),
        source_candidate_material_id=(
            _clean_text(getattr(artifact, "source_candidate_material_id", ""))
            if artifact is not None
            else ""
        ),
        source_review_id=(
            _clean_text(getattr(artifact, "source_review_id", ""))
            if artifact is not None
            else ""
        ),
        source_review_decision=(
            _clean_text(getattr(artifact, "source_review_decision", ""))
            if artifact is not None
            else ""
        ),
        intake_id=(
            _clean_text(getattr(artifact, "intake_id", ""))
            if artifact is not None
            else ""
        ),
        provider_result_id=(
            _clean_text(getattr(artifact, "provider_result_id", ""))
            if artifact is not None
            else ""
        ),
        provider_safety_reason=(
            _clean_text(getattr(artifact, "provider_safety_reason", ""))
            if artifact is not None
            else ""
        ),
        budget_trace_id=(
            _clean_text(getattr(artifact, "budget_trace_id", ""))
            if artifact is not None
            else ""
        ),
        source_node_id=_clean_text(source_node_id),
        source_node_label=_clean_text(source_node_label),
        target_node_id=_clean_text(target_node_id),
        target_node_label=_clean_text(target_node_label),
        question_id=_clean_text(question_id),
        question_ref=_clean_text(question_ref),
        question_text=_clean_text(question_text),
        prerequisite_ref=_clean_text(prerequisite_ref),
        answer_text=answer_text,
        answer_summary=answer_summary,
        answer_direction=OBJECTIVE_AGENT_PROVIDER_ANSWER_PACKET_DIRECTION_UPHILL,
        source_question_direction=(
            OBJECTIVE_AGENT_PROVIDER_ANSWER_PACKET_SOURCE_QUESTION_DIRECTION_DOWNHILL
        ),
        provenance_chain=(
            list(getattr(artifact, "provenance_chain", []) or [])
            if artifact is not None
            else []
        ),
        message=(
            "Provider-derived answer artifact is bound to child-answer packet contract."
            if built
            else "Provider-derived answer packet contract was blocked."
        ),
        warning_flags=merged_warning_flags,
        blocking_flags=merged_blocking_flags,
        metadata=dict(metadata or {}),
    )


def validate_provider_answer_packet_contract(
    contract: Optional[ObjectiveAgentProviderAnswerPacketContract],
) -> ObjectiveAgentProviderAnswerPacketContractValidation:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    if contract is None:
        return ObjectiveAgentProviderAnswerPacketContractValidation(
            version=OBJECTIVE_AGENT_PROVIDER_ANSWER_PACKET_CONTRACT_VERSION,
            is_valid=False,
            blocking_flags=["missing_provider_answer_packet_contract"],
        )

    if contract.version != OBJECTIVE_AGENT_PROVIDER_ANSWER_PACKET_CONTRACT_VERSION:
        blocking_flags.append("invalid_provider_answer_packet_contract_version")

    if not _clean_text(contract.contract_id):
        blocking_flags.append("missing_provider_answer_packet_contract_id")

    if contract.contract_kind != OBJECTIVE_AGENT_PROVIDER_ANSWER_PACKET_CONTRACT_KIND:
        blocking_flags.append("invalid_provider_answer_packet_contract_kind")

    if contract.built:
        if contract.status != OBJECTIVE_AGENT_PROVIDER_ANSWER_PACKET_CONTRACT_STATUS_READY:
            blocking_flags.append("built_answer_packet_contract_must_have_ready_status")

        if contract.source_artifact_status != OBJECTIVE_AGENT_ANSWER_SHAPED_ARTIFACT_STATUS_NORMALIZED:
            blocking_flags.append("built_answer_packet_contract_requires_normalized_artifact")

        required_text_fields = {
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

        for field_name, field_value in required_text_fields.items():
            if not _clean_text(field_value):
                blocking_flags.append(f"built_answer_packet_contract_missing_{field_name}")

    if not contract.built:
        if contract.status != OBJECTIVE_AGENT_PROVIDER_ANSWER_PACKET_CONTRACT_STATUS_BLOCKED:
            blocking_flags.append("blocked_answer_packet_contract_must_have_blocked_status")

    required_true_flags = {
        "defines_artifact_to_child_answer_packet_contract": (
            contract.defines_artifact_to_child_answer_packet_contract
        ),
        "requires_normalized_answer_shaped_artifact": (
            contract.requires_normalized_answer_shaped_artifact
        ),
        "requires_question_ref_binding": contract.requires_question_ref_binding,
        "requires_prerequisite_ref_binding": contract.requires_prerequisite_ref_binding,
        "requires_source_and_target_node_binding": (
            contract.requires_source_and_target_node_binding
        ),
        "packet_builder_required_later": contract.packet_builder_required_later,
        "packet_creation_is_later_step": contract.packet_creation_is_later_step,
        "packet_consumption_is_later_step": contract.packet_consumption_is_later_step,
        "prerequisite_completion_is_later_step": (
            contract.prerequisite_completion_is_later_step
        ),
        "readiness_rollup_is_later_step": contract.readiness_rollup_is_later_step,
        "provider_output_remains_untrusted_until_packet_consumption": (
            contract.provider_output_remains_untrusted_until_packet_consumption
        ),
    }

    for flag_name, flag_value in required_true_flags.items():
        if flag_value is not True:
            blocking_flags.append(f"answer_packet_contract_requires_{flag_name}")

    forbidden_true_flags = {
        "creates_child_answer_packet": contract.creates_child_answer_packet,
        "consumes_child_answers": contract.consumes_child_answers,
        "completes_child_question_prerequisites": (
            contract.completes_child_question_prerequisites
        ),
        "rolls_prerequisite_readiness": contract.rolls_prerequisite_readiness,
        "builds_uphill_answers": contract.builds_uphill_answers,
        "consumes_uphill_answers": contract.consumes_uphill_answers,
        "marks_workflow_ready": contract.marks_workflow_ready,
        "accepts_provider_output_as_trusted_state": (
            contract.accepts_provider_output_as_trusted_state
        ),
        "mutates_trusted_state": contract.mutates_trusted_state,
        "mutates_agent_registry": contract.mutates_agent_registry,
        "mutates_workflow": contract.mutates_workflow,
        "mutates_node_metadata": contract.mutates_node_metadata,
        "creates_runtime_tasks": contract.creates_runtime_tasks,
        "mutates_runtime_topology": contract.mutates_runtime_topology,
        "mutates_objective_tree_structure": contract.mutates_objective_tree_structure,
        "recursive_execution_started": contract.recursive_execution_started,
        "calls_live_provider": contract.calls_live_provider,
        "routes_or_controls_judgment": contract.routes_or_controls_judgment,
        "organic_growth_enabled": contract.organic_growth_enabled,
    }

    for flag_name, flag_value in forbidden_true_flags.items():
        if flag_value is True:
            blocking_flags.append(f"answer_packet_contract_may_not_{flag_name}")

    blocking_flags.extend(contract.blocking_flags)
    warning_flags.extend(contract.warning_flags)

    return ObjectiveAgentProviderAnswerPacketContractValidation(
        version=OBJECTIVE_AGENT_PROVIDER_ANSWER_PACKET_CONTRACT_VERSION,
        is_valid=not blocking_flags,
        contract_id=contract.contract_id,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )

# ============================================================
# PROJECT CRANKSHAFT V5.34.3
# PROVIDER-DERIVED CHILD-ANSWER PACKET BUILDER HANDLER
# ============================================================
#
# What this section does:
# - Reads a V5.34.2 provider answer ref binding from a holder.
# - Builds a formal ObjectiveAgentDownhillAnswerPacket from the bound
#   provider-derived answer artifact.
# - Stores the child-answer packet in a safe holder key.
# - Returns an executor-compatible handler result.
#
# Boundary:
# - Packet builder only.
# - Creates child-answer packet only.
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


from dataclasses import replace
from datetime import datetime, timezone

from objective_agent_downhill_answer import (
    OBJECTIVE_AGENT_DOWNHILL_ANSWER_PACKET_KIND,
    OBJECTIVE_AGENT_DOWNHILL_ANSWER_STATUS_BUILT,
    OBJECTIVE_AGENT_DOWNHILL_ANSWER_VERSION,
    ObjectiveAgentDownhillAnswerPacket,
)
from objective_agent_provider_answer_ref_binding import (
    OBJECTIVE_AGENT_PROVIDER_ANSWER_REF_BINDING_STATUS_BOUND,
    OBJECTIVE_AGENT_PROVIDER_ANSWER_REF_BINDING_VERSION,
    ObjectiveAgentProviderAnswerRefBinding,
    validate_provider_answer_ref_binding,
)
from objective_agent_runtime_executor import (
    ObjectiveAgentRuntimeStepHandler,
    make_runtime_step_handler_result,
)


OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_BUILDER_HANDLER_VERSION = (
    "v5_34_3_provider_child_answer_packet_builder_handler"
)

OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_BUILDER_HANDLER_ID = (
    "v5_34_3_provider_child_answer_packet_builder_handler"
)

DEFAULT_PROVIDER_ANSWER_REF_BINDING_HOLDER_KEY = "provider_answer_ref_binding"
DEFAULT_PROVIDER_CHILD_ANSWER_PACKET_HOLDER_KEY = (
    "provider_derived_child_answer_packet"
)


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def build_provider_derived_child_answer_packet_from_binding(
    *,
    binding: ObjectiveAgentProviderAnswerRefBinding,
    answer_packet_id: str = "",
    tree_id: str = "",
    created_at: str = "",
) -> ObjectiveAgentDownhillAnswerPacket:
    actual_answer_packet_id = (
        _clean_text(answer_packet_id)
        or f"provider_child_answer_packet_{binding.binding_id}"
    )

    actual_tree_id = (
        _clean_text(tree_id)
        or _clean_text(binding.metadata.get("tree_id", ""))
        or "provider_derived_tree"
    )

    actual_created_at = _clean_text(created_at) or _utc_now_iso()

    return ObjectiveAgentDownhillAnswerPacket(
        version=OBJECTIVE_AGENT_DOWNHILL_ANSWER_VERSION,
        answer_packet_id=actual_answer_packet_id,
        packet_kind=OBJECTIVE_AGENT_DOWNHILL_ANSWER_PACKET_KIND,
        status=OBJECTIVE_AGENT_DOWNHILL_ANSWER_STATUS_BUILT,
        tree_id=actual_tree_id,
        question_id=binding.question_id,
        question_kind="provider_derived_downhill_question",
        question_text=binding.question_text,
        source_node_id=binding.source_node_id,
        source_node_label=binding.source_node_label,
        target_node_id=binding.target_node_id,
        target_node_label=binding.target_node_label,
        answer_text=binding.answer_text,
        answer_summary=binding.answer_summary,
        source_question_direction=binding.source_question_direction or "downhill",
        answer_direction=binding.answer_direction or "uphill",
        child_local_state_summary=(
            "Provider-derived answer-shaped artifact packetized through V5.34.3."
        ),
        child_latest_artifact_ref=binding.source_artifact_id,
        confidence=0.8,
        created_at=actual_created_at,
        warning_flags=list(binding.warning_flags),
        blocking_flags=[],
    )


def validate_provider_derived_child_answer_packet(
    packet: ObjectiveAgentDownhillAnswerPacket | None,
) -> list[str]:
    blockers: list[str] = []

    if packet is None:
        return ["missing_provider_derived_child_answer_packet"]

    if packet.version != OBJECTIVE_AGENT_DOWNHILL_ANSWER_VERSION:
        blockers.append("invalid_provider_derived_child_answer_packet_version")

    if packet.packet_kind != OBJECTIVE_AGENT_DOWNHILL_ANSWER_PACKET_KIND:
        blockers.append("invalid_provider_derived_child_answer_packet_kind")

    if packet.status != OBJECTIVE_AGENT_DOWNHILL_ANSWER_STATUS_BUILT:
        blockers.append("provider_derived_child_answer_packet_not_built")

    required_fields = {
        "answer_packet_id": packet.answer_packet_id,
        "tree_id": packet.tree_id,
        "question_id": packet.question_id,
        "question_text": packet.question_text,
        "source_node_id": packet.source_node_id,
        "target_node_id": packet.target_node_id,
        "answer_text": packet.answer_text,
        "answer_summary": packet.answer_summary,
    }

    for field_name, field_value in required_fields.items():
        if not _clean_text(field_value):
            blockers.append(f"missing_{field_name}")

    if packet.source_question_direction != "downhill":
        blockers.append("provider_derived_packet_source_question_direction_not_downhill")

    if packet.answer_direction != "uphill":
        blockers.append("provider_derived_packet_answer_direction_not_uphill")

    blockers.extend(list(packet.blocking_flags))

    return blockers


def make_provider_child_answer_packet_builder_handler(
    *,
    holder: dict[str, Any],
    handler_id: str = OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_BUILDER_HANDLER_ID,
    binding_holder_key: str = DEFAULT_PROVIDER_ANSWER_REF_BINDING_HOLDER_KEY,
    child_answer_packet_holder_key: str = (
        DEFAULT_PROVIDER_CHILD_ANSWER_PACKET_HOLDER_KEY
    ),
) -> ObjectiveAgentRuntimeStepHandler:
    def _handler(step):
        binding = holder.get(binding_holder_key)

        binding_validation = validate_provider_answer_ref_binding(binding)

        if not binding_validation.is_valid:
            return make_runtime_step_handler_result(
                handler_id=handler_id,
                succeeded=False,
                result_ref="",
                result_summary=(
                    "Provider answer ref binding missing or invalid; child-answer "
                    "packet was not built."
                ),
                mutated_agent_registry=False,
                mutated_workflow=False,
                mutated_node_metadata=False,
                created_runtime_tasks=False,
                mutated_runtime_topology=False,
                mutated_objective_tree_structure=False,
                started_recursive_execution=False,
                called_live_provider=False,
                routed_or_controlled_judgment=False,
                warning_flags=list(binding_validation.warning_flags),
                blocking_flags=list(binding_validation.blocking_flags),
                metadata={
                    "handler_version": (
                        OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_BUILDER_HANDLER_VERSION
                    ),
                    "binding_holder_key": binding_holder_key,
                    "child_answer_packet_holder_key": child_answer_packet_holder_key,
                    "creates_child_answer_packet": False,
                    "consumes_child_answers": False,
                    "completes_child_question_prerequisites": False,
                    "rolls_prerequisite_readiness": False,
                    "marks_workflow_ready": False,
                },
            )

        if binding.version != OBJECTIVE_AGENT_PROVIDER_ANSWER_REF_BINDING_VERSION:
            return make_runtime_step_handler_result(
                handler_id=handler_id,
                succeeded=False,
                result_ref="",
                result_summary="Provider answer ref binding version is invalid.",
                mutated_agent_registry=False,
                mutated_workflow=False,
                mutated_node_metadata=False,
                created_runtime_tasks=False,
                mutated_runtime_topology=False,
                mutated_objective_tree_structure=False,
                started_recursive_execution=False,
                called_live_provider=False,
                routed_or_controlled_judgment=False,
                blocking_flags=["provider_child_answer_packet_builder_requires_v5_34_2_binding"],
                metadata={
                    "handler_version": (
                        OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_BUILDER_HANDLER_VERSION
                    ),
                    "creates_child_answer_packet": False,
                    "consumes_child_answers": False,
                    "completes_child_question_prerequisites": False,
                    "rolls_prerequisite_readiness": False,
                    "marks_workflow_ready": False,
                },
            )

        if binding.status != OBJECTIVE_AGENT_PROVIDER_ANSWER_REF_BINDING_STATUS_BOUND:
            return make_runtime_step_handler_result(
                handler_id=handler_id,
                succeeded=False,
                result_ref="",
                result_summary="Provider answer ref binding is not bound.",
                mutated_agent_registry=False,
                mutated_workflow=False,
                mutated_node_metadata=False,
                created_runtime_tasks=False,
                mutated_runtime_topology=False,
                mutated_objective_tree_structure=False,
                started_recursive_execution=False,
                called_live_provider=False,
                routed_or_controlled_judgment=False,
                blocking_flags=["provider_child_answer_packet_builder_requires_bound_binding"],
                metadata={
                    "handler_version": (
                        OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_BUILDER_HANDLER_VERSION
                    ),
                    "creates_child_answer_packet": False,
                    "consumes_child_answers": False,
                    "completes_child_question_prerequisites": False,
                    "rolls_prerequisite_readiness": False,
                    "marks_workflow_ready": False,
                },
            )

        packet = build_provider_derived_child_answer_packet_from_binding(
            binding=binding,
            answer_packet_id=f"provider_child_answer_packet_{binding.binding_id}",
            tree_id=_clean_text(binding.metadata.get("tree_id", "")),
            created_at=getattr(step, "created_at", "") or _utc_now_iso(),
        )

        holder[child_answer_packet_holder_key] = packet

        packet_blockers = validate_provider_derived_child_answer_packet(packet)

        return make_runtime_step_handler_result(
            handler_id=handler_id,
            succeeded=not packet_blockers,
            result_ref=packet.answer_packet_id,
            result_summary=(
                "Provider-derived child-answer packet was built but not consumed."
            ),
            mutated_agent_registry=False,
            mutated_workflow=False,
            mutated_node_metadata=False,
            created_runtime_tasks=False,
            mutated_runtime_topology=False,
            mutated_objective_tree_structure=False,
            started_recursive_execution=False,
            called_live_provider=False,
            routed_or_controlled_judgment=False,
            warning_flags=list(packet.warning_flags),
            blocking_flags=packet_blockers,
            metadata={
                "handler_version": (
                    OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_BUILDER_HANDLER_VERSION
                ),
                "binding_holder_key": binding_holder_key,
                "child_answer_packet_holder_key": child_answer_packet_holder_key,
                "binding_id": binding.binding_id,
                "source_artifact_id": binding.source_artifact_id,
                "question_id": binding.question_id,
                "question_ref": binding.question_ref,
                "prerequisite_ref": binding.prerequisite_ref,
                "answer_packet_id": packet.answer_packet_id,
                "packet_status": packet.status,
                "creates_child_answer_packet": True,
                "consumes_child_answers": False,
                "completes_child_question_prerequisites": False,
                "rolls_prerequisite_readiness": False,
                "marks_workflow_ready": False,
                "builds_uphill_answers": False,
                "consumes_uphill_answers": False,
                "packet_creation_is_not_consumption": True,
            },
        )

    return _handler