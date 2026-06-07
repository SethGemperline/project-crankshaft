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
# PROJECT CRANKSHAFT V5.35.1
# PROVIDER-DERIVED CHILD-ANSWER PACKET CONSUMPTION CONTRACT
# ============================================================
#
# What this module does:
# - Defines the contract for letting a provider-derived child-answer packet
#   enter the existing parent/source consumption boundary.
# - Requires a built child-answer packet.
# - Requires the V5.34.2 question/prerequisite binding.
# - Preserves the exact question ref and prerequisite ref that will govern
#   later consumption and prerequisite completion.
#
# Boundary:
# - Contract only.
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


OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_CONTRACT_VERSION = (
    "v5_35_1_provider_child_answer_consumption_contract"
)

OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_CONTRACT_KIND = (
    "objective_agent_provider_child_answer_consumption_contract"
)

OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_CONTRACT_STATUS_READY = (
    "provider_child_answer_consumption_contract_ready"
)
OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_CONTRACT_STATUS_BLOCKED = (
    "provider_child_answer_consumption_contract_blocked"
)


@dataclass(frozen=True)
class ObjectiveAgentProviderChildAnswerConsumptionContract:
    version: str
    built: bool

    contract_id: str
    contract_kind: str
    status: str

    packet_id: str = ""
    packet_version: str = ""
    packet_kind: str = ""
    packet_status: str = ""

    source_binding_id: str = ""
    source_binding_version: str = ""
    source_binding_status: str = ""

    source_contract_id: str = ""
    source_artifact_id: str = ""
    source_visible_material_id: str = ""
    source_candidate_material_id: str = ""
    source_review_id: str = ""
    intake_id: str = ""

    provider_result_id: str = ""
    provider_safety_reason: str = ""
    budget_trace_id: str = ""

    tree_id: str = ""

    parent_node_id: str = ""
    parent_node_label: str = ""
    child_node_id: str = ""
    child_node_label: str = ""

    question_id: str = ""
    question_ref: str = ""
    question_text: str = ""
    prerequisite_ref: str = ""

    answer_text: str = ""
    answer_summary: str = ""
    answer_direction: str = ""
    source_question_direction: str = ""

    provenance_chain: list[str] = field(default_factory=list)

    # V5.35.1 intended behavior.
    defines_provider_child_answer_consumption_contract: bool = True
    requires_built_child_answer_packet: bool = True
    requires_bound_question_prerequisite_ref: bool = True
    requires_parent_child_node_binding: bool = True
    requires_existing_parent_consumption_path: bool = True
    allows_later_parent_consumption: bool = True
    prerequisite_completion_requires_later_handler: bool = True
    readiness_rollup_requires_later_handler: bool = True
    stale_packet_detection_required_before_consumption: bool = True
    duplicate_consumption_guard_required_before_consumption: bool = True
    provider_output_trust_upgrade_requires_explicit_consumption: bool = True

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

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentProviderChildAnswerConsumptionContractValidation:
    version: str
    is_valid: bool

    contract_id: str = ""

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def build_provider_child_answer_consumption_contract(
    *,
    contract_id: str,
    packet: Optional[ObjectiveAgentDownhillAnswerPacket],
    binding: Optional[ObjectiveAgentProviderAnswerRefBinding],
    metadata: Optional[dict[str, Any]] = None,
    warning_flags: Optional[list[str]] = None,
    blocking_flags: Optional[list[str]] = None,
) -> ObjectiveAgentProviderChildAnswerConsumptionContract:
    merged_warning_flags = list(warning_flags or [])
    merged_blocking_flags = list(blocking_flags or [])

    cleaned_contract_id = _clean_text(contract_id)

    if not cleaned_contract_id:
        merged_blocking_flags.append(
            "missing_provider_child_answer_consumption_contract_id"
        )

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
        merged_blocking_flags.append("missing_provider_child_answer_packet")

    if binding is None:
        merged_blocking_flags.append("missing_provider_answer_ref_binding")

    if packet is not None:
        if packet.version != OBJECTIVE_AGENT_DOWNHILL_ANSWER_VERSION:
            merged_blocking_flags.append(
                "provider_child_answer_consumption_requires_downhill_answer_version"
            )

        if packet.packet_kind != OBJECTIVE_AGENT_DOWNHILL_ANSWER_PACKET_KIND:
            merged_blocking_flags.append(
                "provider_child_answer_consumption_requires_downhill_answer_packet_kind"
            )

        if packet.status != OBJECTIVE_AGENT_DOWNHILL_ANSWER_STATUS_BUILT:
            merged_blocking_flags.append(
                "provider_child_answer_consumption_requires_built_packet"
            )

    if binding is not None:
        if binding.version != OBJECTIVE_AGENT_PROVIDER_ANSWER_REF_BINDING_VERSION:
            merged_blocking_flags.append(
                "provider_child_answer_consumption_requires_v5_34_2_binding"
            )

        if binding.status != OBJECTIVE_AGENT_PROVIDER_ANSWER_REF_BINDING_STATUS_BOUND:
            merged_blocking_flags.append(
                "provider_child_answer_consumption_requires_bound_binding"
            )

        required_binding_fields = {
            "question_ref": binding.question_ref,
            "prerequisite_ref": binding.prerequisite_ref,
            "source_node_id": binding.source_node_id,
            "target_node_id": binding.target_node_id,
            "answer_text": binding.answer_text,
            "answer_summary": binding.answer_summary,
        }

        for field_name, field_value in required_binding_fields.items():
            if not _clean_text(field_value):
                merged_blocking_flags.append(
                    f"provider_child_answer_consumption_missing_{field_name}"
                )

    if packet is not None and binding is not None:
        mismatch_checks = {
            "tree_id": (
                packet.tree_id,
                _clean_text(binding.metadata.get("tree_id", "")),
            ),
            "question_id": (packet.question_id, binding.question_id),
            "question_text": (packet.question_text, binding.question_text),
            "parent_node_id": (packet.source_node_id, binding.source_node_id),
            "parent_node_label": (packet.source_node_label, binding.source_node_label),
            "child_node_id": (packet.target_node_id, binding.target_node_id),
            "child_node_label": (packet.target_node_label, binding.target_node_label),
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

            # tree_id may be absent from older binding metadata; the contract still
            # preserves packet.tree_id and does not block solely on absent metadata.
            if field_name == "tree_id" and not _clean_text(binding_value):
                continue

            if _clean_text(packet_value) != _clean_text(binding_value):
                merged_blocking_flags.append(
                    f"provider_child_answer_consumption_mismatch_{field_name}"
                )

        if packet.child_latest_artifact_ref != binding.source_artifact_id:
            merged_blocking_flags.append(
                "provider_child_answer_consumption_mismatch_source_artifact_id"
            )

    built = not merged_blocking_flags

    return ObjectiveAgentProviderChildAnswerConsumptionContract(
        version=OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_CONTRACT_VERSION,
        built=built,
        contract_id=cleaned_contract_id
        or "provider_child_answer_consumption_contract",
        contract_kind=OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_CONTRACT_KIND,
        status=(
            OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_CONTRACT_STATUS_READY
            if built
            else OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_CONTRACT_STATUS_BLOCKED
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
        source_binding_id=(
            _clean_text(getattr(binding, "binding_id", ""))
            if binding is not None
            else ""
        ),
        source_binding_version=(
            _clean_text(getattr(binding, "version", ""))
            if binding is not None
            else ""
        ),
        source_binding_status=(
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
        tree_id=(
            _clean_text(getattr(packet, "tree_id", ""))
            if packet is not None
            else ""
        ),
        parent_node_id=(
            _clean_text(getattr(packet, "source_node_id", ""))
            if packet is not None
            else ""
        ),
        parent_node_label=(
            _clean_text(getattr(packet, "source_node_label", ""))
            if packet is not None
            else ""
        ),
        child_node_id=(
            _clean_text(getattr(packet, "target_node_id", ""))
            if packet is not None
            else ""
        ),
        child_node_label=(
            _clean_text(getattr(packet, "target_node_label", ""))
            if packet is not None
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
        answer_text=(
            _clean_text(getattr(packet, "answer_text", ""))
            if packet is not None
            else ""
        ),
        answer_summary=(
            _clean_text(getattr(packet, "answer_summary", ""))
            if packet is not None
            else ""
        ),
        answer_direction=(
            _clean_text(getattr(packet, "answer_direction", ""))
            if packet is not None
            else ""
        ),
        source_question_direction=(
            _clean_text(getattr(packet, "source_question_direction", ""))
            if packet is not None
            else ""
        ),
        provenance_chain=(
            list(getattr(binding, "provenance_chain", []) or [])
            if binding is not None
            else []
        ),
        defines_provider_child_answer_consumption_contract=True,
        requires_built_child_answer_packet=True,
        requires_bound_question_prerequisite_ref=True,
        requires_parent_child_node_binding=True,
        requires_existing_parent_consumption_path=True,
        allows_later_parent_consumption=True,
        prerequisite_completion_requires_later_handler=True,
        readiness_rollup_requires_later_handler=True,
        stale_packet_detection_required_before_consumption=True,
        duplicate_consumption_guard_required_before_consumption=True,
        provider_output_trust_upgrade_requires_explicit_consumption=True,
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
            "Provider-derived child-answer packet consumption contract is ready."
            if built
            else "Provider-derived child-answer packet consumption contract was blocked."
        ),
        warning_flags=merged_warning_flags,
        blocking_flags=merged_blocking_flags,
        metadata=dict(metadata or {}),
    )


def validate_provider_child_answer_consumption_contract(
    contract: Optional[ObjectiveAgentProviderChildAnswerConsumptionContract],
) -> ObjectiveAgentProviderChildAnswerConsumptionContractValidation:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    if contract is None:
        return ObjectiveAgentProviderChildAnswerConsumptionContractValidation(
            version=OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_CONTRACT_VERSION,
            is_valid=False,
            blocking_flags=[
                "missing_provider_child_answer_consumption_contract"
            ],
        )

    if contract.version != OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_CONTRACT_VERSION:
        blocking_flags.append(
            "invalid_provider_child_answer_consumption_contract_version"
        )

    if not _clean_text(contract.contract_id):
        blocking_flags.append(
            "missing_provider_child_answer_consumption_contract_id"
        )

    if contract.contract_kind != OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_CONTRACT_KIND:
        blocking_flags.append(
            "invalid_provider_child_answer_consumption_contract_kind"
        )

    if contract.built:
        if contract.status != OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_CONTRACT_STATUS_READY:
            blocking_flags.append(
                "built_child_answer_consumption_contract_must_have_ready_status"
            )

        required_fields = {
            "packet_id": contract.packet_id,
            "source_binding_id": contract.source_binding_id,
            "tree_id": contract.tree_id,
            "parent_node_id": contract.parent_node_id,
            "child_node_id": contract.child_node_id,
            "question_id": contract.question_id,
            "question_ref": contract.question_ref,
            "question_text": contract.question_text,
            "prerequisite_ref": contract.prerequisite_ref,
            "answer_text": contract.answer_text,
            "answer_summary": contract.answer_summary,
        }

        for field_name, field_value in required_fields.items():
            if not _clean_text(field_value):
                blocking_flags.append(
                    f"built_child_answer_consumption_contract_missing_{field_name}"
                )

        if contract.packet_status != OBJECTIVE_AGENT_DOWNHILL_ANSWER_STATUS_BUILT:
            blocking_flags.append(
                "built_child_answer_consumption_contract_requires_built_packet"
            )

    if not contract.built:
        if contract.status != OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_CONTRACT_STATUS_BLOCKED:
            blocking_flags.append(
                "blocked_child_answer_consumption_contract_must_have_blocked_status"
            )

    required_true_flags = {
        "defines_provider_child_answer_consumption_contract": (
            contract.defines_provider_child_answer_consumption_contract
        ),
        "requires_built_child_answer_packet": (
            contract.requires_built_child_answer_packet
        ),
        "requires_bound_question_prerequisite_ref": (
            contract.requires_bound_question_prerequisite_ref
        ),
        "requires_parent_child_node_binding": (
            contract.requires_parent_child_node_binding
        ),
        "requires_existing_parent_consumption_path": (
            contract.requires_existing_parent_consumption_path
        ),
        "allows_later_parent_consumption": contract.allows_later_parent_consumption,
        "prerequisite_completion_requires_later_handler": (
            contract.prerequisite_completion_requires_later_handler
        ),
        "readiness_rollup_requires_later_handler": (
            contract.readiness_rollup_requires_later_handler
        ),
        "stale_packet_detection_required_before_consumption": (
            contract.stale_packet_detection_required_before_consumption
        ),
        "duplicate_consumption_guard_required_before_consumption": (
            contract.duplicate_consumption_guard_required_before_consumption
        ),
        "provider_output_trust_upgrade_requires_explicit_consumption": (
            contract.provider_output_trust_upgrade_requires_explicit_consumption
        ),
    }

    for flag_name, flag_value in required_true_flags.items():
        if flag_value is not True:
            blocking_flags.append(
                f"child_answer_consumption_contract_requires_{flag_name}"
            )

    forbidden_true_flags = {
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
        "mutates_objective_tree_structure": (
            contract.mutates_objective_tree_structure
        ),
        "recursive_execution_started": contract.recursive_execution_started,
        "calls_live_provider": contract.calls_live_provider,
        "routes_or_controls_judgment": contract.routes_or_controls_judgment,
        "organic_growth_enabled": contract.organic_growth_enabled,
    }

    for flag_name, flag_value in forbidden_true_flags.items():
        if flag_value is True:
            blocking_flags.append(
                f"child_answer_consumption_contract_may_not_{flag_name}"
            )

    blocking_flags.extend(contract.blocking_flags)
    warning_flags.extend(contract.warning_flags)

    return ObjectiveAgentProviderChildAnswerConsumptionContractValidation(
        version=OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_CONTRACT_VERSION,
        is_valid=not blocking_flags,
        contract_id=contract.contract_id,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )