from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from objective_agent_provider_candidate_runtime_visibility_handler import (
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBLE_MATERIAL_STATUS_VISIBLE,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBLE_MATERIAL_VERSION,
    ObjectiveAgentProviderCandidateRuntimeVisibleMaterial,
    validate_provider_candidate_runtime_visible_material,
)


# ============================================================
# PROJECT CRANKSHAFT V5.33.1
# PROVIDER CANDIDATE CONSUMPTION CONTRACT
# ============================================================
#
# What this module does:
# - Defines the contract for consuming runtime-visible provider candidate
#   material into a later normalized answer-shaped runtime artifact.
# - Validates that only runtime-visible provider candidate material may enter
#   the V5.33 provider-to-answer backbone.
# - Preserves provider/candidate/intake/review/safety/budget refs.
# - Proves this step is still artifact-contract only.
#
# Boundary:
# - Contract/report only.
# - Does not build the final answer-shaped artifact yet.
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
# - Does not make provider output trusted state.


OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_CONTRACT_VERSION = (
    "v5_33_1_provider_candidate_consumption_contract"
)

OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_CONTRACT_KIND = (
    "objective_agent_provider_candidate_consumption_contract"
)

OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_CONTRACT_STATUS_READY = (
    "provider_candidate_consumption_contract_ready"
)
OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_CONTRACT_STATUS_BLOCKED = (
    "provider_candidate_consumption_contract_blocked"
)


DEFAULT_PROVIDER_CANDIDATE_ANSWER_SHAPED_ARTIFACT_HOLDER_KEY = (
    "provider_candidate_answer_shaped_artifact"
)
DEFAULT_PROVIDER_CANDIDATE_REJECTION_RECORD_HOLDER_KEY = (
    "provider_candidate_normalization_rejection_record"
)


@dataclass(frozen=True)
class ObjectiveAgentProviderCandidateConsumptionContract:
    version: str
    built: bool

    contract_id: str
    contract_kind: str
    status: str

    source_visible_material_id: str = ""
    source_visible_material_version: str = ""
    source_visible_material_status: str = ""

    answer_shaped_artifact_holder_key: str = (
        DEFAULT_PROVIDER_CANDIDATE_ANSWER_SHAPED_ARTIFACT_HOLDER_KEY
    )
    rejection_record_holder_key: str = (
        DEFAULT_PROVIDER_CANDIDATE_REJECTION_RECORD_HOLDER_KEY
    )

    intake_id: str = ""
    intake_version: str = ""
    runtime_target: str = ""
    intended_runtime_handler: str = ""

    candidate_material_id: str = ""
    review_id: str = ""
    review_decision: str = ""

    probe_report_id: str = ""
    provider_mode: str = ""
    provider_name: str = ""
    model_name: str = ""

    provider_result_id: str = ""
    provider_result_status: str = ""
    provider_safety_reason: str = ""
    budget_trace_id: str = ""

    provider_text_preview: str = ""
    structured_payload_keys: list[str] = field(default_factory=list)
    prompt_token_estimate: int = 0
    provider_was_called: bool = False

    # V5.33.1 intended behavior.
    defines_provider_candidate_consumption_contract: bool = True
    requires_runtime_visible_material: bool = True
    requires_valid_visible_material: bool = True
    requires_explicit_runtime_handler: bool = True
    defines_normalization_boundary: bool = True
    normalizes_into_answer_shaped_artifact_later: bool = True
    stores_artifact_only_in_safe_holder: bool = True
    failed_normalization_must_create_rejection_record: bool = True
    failed_normalization_must_not_be_silent: bool = True
    provider_output_remains_untrusted_until_later_consumption: bool = True

    # Explicit non-actions.
    accepted_as_trusted_state: bool = False
    consumes_child_answers: bool = False
    completes_child_question_prerequisites: bool = False
    rolls_prerequisite_readiness: bool = False
    builds_uphill_answers: bool = False
    consumes_uphill_answers: bool = False
    marks_workflow_ready: bool = False

    # Protected boundaries.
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
class ObjectiveAgentProviderCandidateConsumptionContractValidation:
    version: str
    is_valid: bool

    contract_id: str = ""

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def provider_candidate_consumption_contract_boundary_summary() -> list[str]:
    return [
        "V5.33.1 defines the runtime-visible provider candidate consumption contract.",
        "It accepts only valid runtime-visible provider candidate material as the source.",
        "It defines the next trust upgrade boundary: visible material may later normalize into an answer-shaped artifact.",
        "It preserves intake, review, candidate, provider result, provider safety, and budget refs.",
        "It requires failed normalization to become a rejection record rather than silence.",
        "It does not build the final answer-shaped artifact yet.",
        "It does not consume child answers.",
        "It does not complete child-question prerequisites.",
        "It does not roll prerequisite readiness.",
        "It does not build or consume uphill answers.",
        "It does not mark workflow ready.",
        "It does not mutate trusted state.",
        "It does not mutate workflow or node metadata.",
        "It does not mutate ObjectiveTree structure.",
        "It does not create RuntimeTasks.",
        "It does not mutate RuntimeTopology.",
        "It does not recursively execute.",
        "It does not call live Ollama/provider.",
        "It does not route or control Artificial Judgment.",
        "It does not enable organic growth.",
    ]


def build_provider_candidate_consumption_contract(
    *,
    contract_id: str,
    visible_material: Optional[ObjectiveAgentProviderCandidateRuntimeVisibleMaterial],
    answer_shaped_artifact_holder_key: str = (
        DEFAULT_PROVIDER_CANDIDATE_ANSWER_SHAPED_ARTIFACT_HOLDER_KEY
    ),
    rejection_record_holder_key: str = (
        DEFAULT_PROVIDER_CANDIDATE_REJECTION_RECORD_HOLDER_KEY
    ),
    metadata: Optional[dict[str, Any]] = None,
    warning_flags: Optional[list[str]] = None,
    blocking_flags: Optional[list[str]] = None,
) -> ObjectiveAgentProviderCandidateConsumptionContract:
    visible_validation = validate_provider_candidate_runtime_visible_material(
        visible_material
    )

    merged_warning_flags = [
        *list(warning_flags or []),
        *[
            f"runtime_visible_material:{flag}"
            for flag in visible_validation.warning_flags
        ],
    ]

    merged_blocking_flags = [
        *list(blocking_flags or []),
        *[
            f"runtime_visible_material:{flag}"
            for flag in visible_validation.blocking_flags
        ],
    ]

    if not _clean_text(contract_id):
        merged_blocking_flags.append("missing_provider_candidate_consumption_contract_id")

    if not _clean_text(answer_shaped_artifact_holder_key):
        merged_blocking_flags.append("missing_answer_shaped_artifact_holder_key")

    if not _clean_text(rejection_record_holder_key):
        merged_blocking_flags.append("missing_rejection_record_holder_key")

    if visible_material is None:
        merged_blocking_flags.append("missing_runtime_visible_provider_candidate_material")
    else:
        if visible_material.version != OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBLE_MATERIAL_VERSION:
            merged_blocking_flags.append(
                "provider_candidate_consumption_requires_v5_32_visible_material"
            )

        if visible_material.status != OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBLE_MATERIAL_STATUS_VISIBLE:
            merged_blocking_flags.append(
                "provider_candidate_consumption_requires_visible_material_status"
            )

        if not visible_material.visible:
            merged_blocking_flags.append(
                "provider_candidate_consumption_requires_visible_material_flag"
            )

        if not visible_material.provider_output_remains_untrusted:
            merged_blocking_flags.append(
                "provider_candidate_consumption_requires_untrusted_provider_output"
            )

        if not visible_material.requires_later_runtime_handler_for_consumption:
            merged_blocking_flags.append(
                "provider_candidate_consumption_requires_later_runtime_handler"
            )

        if visible_material.accepted_as_trusted_state:
            merged_blocking_flags.append(
                "provider_candidate_consumption_source_may_not_be_trusted_state"
            )

        if visible_material.consumes_child_answers:
            merged_blocking_flags.append(
                "provider_candidate_consumption_source_may_not_consume_child_answers"
            )

        if visible_material.completes_child_question_prerequisites:
            merged_blocking_flags.append(
                "provider_candidate_consumption_source_may_not_complete_prerequisites"
            )

        if visible_material.rolls_prerequisite_readiness:
            merged_blocking_flags.append(
                "provider_candidate_consumption_source_may_not_roll_readiness"
            )

        if visible_material.builds_uphill_answers:
            merged_blocking_flags.append(
                "provider_candidate_consumption_source_may_not_build_uphill_answers"
            )

        if visible_material.consumes_uphill_answers:
            merged_blocking_flags.append(
                "provider_candidate_consumption_source_may_not_consume_uphill_answers"
            )

        if visible_material.marks_workflow_ready:
            merged_blocking_flags.append(
                "provider_candidate_consumption_source_may_not_mark_workflow_ready"
            )

        if visible_material.mutates_agent_registry:
            merged_blocking_flags.append(
                "provider_candidate_consumption_source_may_not_mutate_agent_registry"
            )

        if visible_material.mutates_workflow:
            merged_blocking_flags.append(
                "provider_candidate_consumption_source_may_not_mutate_workflow"
            )

        if visible_material.mutates_node_metadata:
            merged_blocking_flags.append(
                "provider_candidate_consumption_source_may_not_mutate_node_metadata"
            )

        if visible_material.creates_runtime_tasks:
            merged_blocking_flags.append(
                "provider_candidate_consumption_source_may_not_create_runtime_tasks"
            )

        if visible_material.mutates_runtime_topology:
            merged_blocking_flags.append(
                "provider_candidate_consumption_source_may_not_mutate_runtime_topology"
            )

        if visible_material.mutates_objective_tree_structure:
            merged_blocking_flags.append(
                "provider_candidate_consumption_source_may_not_mutate_objective_tree_structure"
            )

        if visible_material.recursive_execution_started:
            merged_blocking_flags.append(
                "provider_candidate_consumption_source_may_not_start_recursive_execution"
            )

        if visible_material.calls_live_provider:
            merged_blocking_flags.append(
                "provider_candidate_consumption_source_may_not_call_live_provider"
            )

        if visible_material.routes_or_controls_judgment:
            merged_blocking_flags.append(
                "provider_candidate_consumption_source_may_not_route_or_control_judgment"
            )

        if visible_material.organic_growth_enabled:
            merged_blocking_flags.append(
                "provider_candidate_consumption_source_may_not_enable_organic_growth"
            )

    built = not merged_blocking_flags

    return ObjectiveAgentProviderCandidateConsumptionContract(
        version=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_CONTRACT_VERSION,
        built=built,
        contract_id=_clean_text(contract_id) or "provider_candidate_consumption_contract",
        contract_kind=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_CONTRACT_KIND,
        status=(
            OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_CONTRACT_STATUS_READY
            if built
            else OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_CONTRACT_STATUS_BLOCKED
        ),
        source_visible_material_id=(
            _clean_text(getattr(visible_material, "visible_material_id", ""))
            if visible_material is not None
            else ""
        ),
        source_visible_material_version=(
            _clean_text(getattr(visible_material, "version", ""))
            if visible_material is not None
            else ""
        ),
        source_visible_material_status=(
            _clean_text(getattr(visible_material, "status", ""))
            if visible_material is not None
            else ""
        ),
        answer_shaped_artifact_holder_key=(
            _clean_text(answer_shaped_artifact_holder_key)
            or DEFAULT_PROVIDER_CANDIDATE_ANSWER_SHAPED_ARTIFACT_HOLDER_KEY
        ),
        rejection_record_holder_key=(
            _clean_text(rejection_record_holder_key)
            or DEFAULT_PROVIDER_CANDIDATE_REJECTION_RECORD_HOLDER_KEY
        ),
        intake_id=(
            _clean_text(getattr(visible_material, "intake_id", ""))
            if visible_material is not None
            else ""
        ),
        intake_version=(
            _clean_text(getattr(visible_material, "intake_version", ""))
            if visible_material is not None
            else ""
        ),
        runtime_target=(
            _clean_text(getattr(visible_material, "runtime_target", ""))
            if visible_material is not None
            else ""
        ),
        intended_runtime_handler=(
            _clean_text(getattr(visible_material, "intended_runtime_handler", ""))
            if visible_material is not None
            else ""
        ),
        candidate_material_id=(
            _clean_text(getattr(visible_material, "candidate_material_id", ""))
            if visible_material is not None
            else ""
        ),
        review_id=(
            _clean_text(getattr(visible_material, "review_id", ""))
            if visible_material is not None
            else ""
        ),
        review_decision=(
            _clean_text(getattr(visible_material, "review_decision", ""))
            if visible_material is not None
            else ""
        ),
        probe_report_id=(
            _clean_text(getattr(visible_material, "probe_report_id", ""))
            if visible_material is not None
            else ""
        ),
        provider_mode=(
            _clean_text(getattr(visible_material, "provider_mode", ""))
            if visible_material is not None
            else ""
        ),
        provider_name=(
            _clean_text(getattr(visible_material, "provider_name", ""))
            if visible_material is not None
            else ""
        ),
        model_name=(
            _clean_text(getattr(visible_material, "model_name", ""))
            if visible_material is not None
            else ""
        ),
        provider_result_id=(
            _clean_text(getattr(visible_material, "provider_result_id", ""))
            if visible_material is not None
            else ""
        ),
        provider_result_status=(
            _clean_text(getattr(visible_material, "provider_result_status", ""))
            if visible_material is not None
            else ""
        ),
        provider_safety_reason=(
            _clean_text(getattr(visible_material, "provider_safety_reason", ""))
            if visible_material is not None
            else ""
        ),
        budget_trace_id=(
            _clean_text(getattr(visible_material, "budget_trace_id", ""))
            if visible_material is not None
            else ""
        ),
        provider_text_preview=(
            _clean_text(getattr(visible_material, "provider_text_preview", ""))
            if visible_material is not None
            else ""
        ),
        structured_payload_keys=(
            list(getattr(visible_material, "structured_payload_keys", []) or [])
            if visible_material is not None
            else []
        ),
        prompt_token_estimate=(
            int(getattr(visible_material, "prompt_token_estimate", 0) or 0)
            if visible_material is not None
            else 0
        ),
        provider_was_called=(
            bool(getattr(visible_material, "provider_was_called", False))
            if visible_material is not None
            else False
        ),
        defines_provider_candidate_consumption_contract=True,
        requires_runtime_visible_material=True,
        requires_valid_visible_material=True,
        requires_explicit_runtime_handler=True,
        defines_normalization_boundary=True,
        normalizes_into_answer_shaped_artifact_later=True,
        stores_artifact_only_in_safe_holder=True,
        failed_normalization_must_create_rejection_record=True,
        failed_normalization_must_not_be_silent=True,
        provider_output_remains_untrusted_until_later_consumption=True,
        accepted_as_trusted_state=False,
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
        recursive_execution_started=False,
        calls_live_provider=False,
        routes_or_controls_judgment=False,
        organic_growth_enabled=False,
        message=(
            "Provider candidate consumption contract is ready; visible material may later normalize into an answer-shaped artifact."
            if built
            else "Provider candidate consumption contract was blocked."
        ),
        warning_flags=merged_warning_flags,
        blocking_flags=merged_blocking_flags,
        metadata=dict(metadata or {}),
    )


def validate_provider_candidate_consumption_contract(
    contract: Optional[ObjectiveAgentProviderCandidateConsumptionContract],
) -> ObjectiveAgentProviderCandidateConsumptionContractValidation:
    blocking_flags: list[str] = []
    warning_flags: list[str] = []

    if contract is None:
        return ObjectiveAgentProviderCandidateConsumptionContractValidation(
            version=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_CONTRACT_VERSION,
            is_valid=False,
            blocking_flags=["missing_provider_candidate_consumption_contract"],
        )

    if contract.version != OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_CONTRACT_VERSION:
        blocking_flags.append("invalid_provider_candidate_consumption_contract_version")

    if not _clean_text(contract.contract_id):
        blocking_flags.append("missing_provider_candidate_consumption_contract_id")

    if contract.contract_kind != OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_CONTRACT_KIND:
        blocking_flags.append("invalid_provider_candidate_consumption_contract_kind")

    if contract.built:
        if contract.status != OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_CONTRACT_STATUS_READY:
            blocking_flags.append("built_consumption_contract_must_have_ready_status")

        if not _clean_text(contract.source_visible_material_id):
            blocking_flags.append("built_consumption_contract_missing_source_visible_material_id")

        if contract.source_visible_material_version != OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBLE_MATERIAL_VERSION:
            blocking_flags.append("built_consumption_contract_requires_v5_32_visible_material")

        if contract.source_visible_material_status != OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBLE_MATERIAL_STATUS_VISIBLE:
            blocking_flags.append("built_consumption_contract_requires_visible_material_status")

    if not contract.built:
        if contract.status != OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_CONTRACT_STATUS_BLOCKED:
            blocking_flags.append("blocked_consumption_contract_must_have_blocked_status")

        if not contract.blocking_flags:
            warning_flags.append("blocked_consumption_contract_without_blocking_flags")

    if not _clean_text(contract.answer_shaped_artifact_holder_key):
        blocking_flags.append("missing_answer_shaped_artifact_holder_key")

    if not _clean_text(contract.rejection_record_holder_key):
        blocking_flags.append("missing_rejection_record_holder_key")

    if not contract.defines_provider_candidate_consumption_contract:
        blocking_flags.append("consumption_contract_must_define_contract")

    if not contract.requires_runtime_visible_material:
        blocking_flags.append("consumption_contract_must_require_visible_material")

    if not contract.requires_valid_visible_material:
        blocking_flags.append("consumption_contract_must_require_valid_visible_material")

    if not contract.requires_explicit_runtime_handler:
        blocking_flags.append("consumption_contract_must_require_explicit_runtime_handler")

    if not contract.defines_normalization_boundary:
        blocking_flags.append("consumption_contract_must_define_normalization_boundary")

    if not contract.normalizes_into_answer_shaped_artifact_later:
        blocking_flags.append("consumption_contract_must_target_answer_shaped_artifact_later")

    if not contract.stores_artifact_only_in_safe_holder:
        blocking_flags.append("consumption_contract_must_store_artifact_only_in_safe_holder")

    if not contract.failed_normalization_must_create_rejection_record:
        blocking_flags.append("consumption_contract_must_require_rejection_record_on_failure")

    if not contract.failed_normalization_must_not_be_silent:
        blocking_flags.append("consumption_contract_must_not_allow_silent_normalization_failure")

    if not contract.provider_output_remains_untrusted_until_later_consumption:
        blocking_flags.append("consumption_contract_must_preserve_untrusted_provider_output_boundary")

    if contract.accepted_as_trusted_state:
        blocking_flags.append("consumption_contract_may_not_accept_provider_output_as_trusted_state")

    if contract.consumes_child_answers:
        blocking_flags.append("consumption_contract_may_not_consume_child_answers")

    if contract.completes_child_question_prerequisites:
        blocking_flags.append("consumption_contract_may_not_complete_prerequisites")

    if contract.rolls_prerequisite_readiness:
        blocking_flags.append("consumption_contract_may_not_roll_readiness")

    if contract.builds_uphill_answers:
        blocking_flags.append("consumption_contract_may_not_build_uphill_answers")

    if contract.consumes_uphill_answers:
        blocking_flags.append("consumption_contract_may_not_consume_uphill_answers")

    if contract.marks_workflow_ready:
        blocking_flags.append("consumption_contract_may_not_mark_workflow_ready")

    if contract.mutates_trusted_state:
        blocking_flags.append("consumption_contract_may_not_mutate_trusted_state")

    if contract.mutates_agent_registry:
        blocking_flags.append("consumption_contract_may_not_mutate_agent_registry")

    if contract.mutates_workflow:
        blocking_flags.append("consumption_contract_may_not_mutate_workflow")

    if contract.mutates_node_metadata:
        blocking_flags.append("consumption_contract_may_not_mutate_node_metadata")

    if contract.creates_runtime_tasks:
        blocking_flags.append("consumption_contract_may_not_create_runtime_tasks")

    if contract.mutates_runtime_topology:
        blocking_flags.append("consumption_contract_may_not_mutate_runtime_topology")

    if contract.mutates_objective_tree_structure:
        blocking_flags.append("consumption_contract_may_not_mutate_objective_tree_structure")

    if contract.recursive_execution_started:
        blocking_flags.append("consumption_contract_may_not_start_recursive_execution")

    if contract.calls_live_provider:
        blocking_flags.append("consumption_contract_may_not_call_live_provider")

    if contract.routes_or_controls_judgment:
        blocking_flags.append("consumption_contract_may_not_route_or_control_judgment")

    if contract.organic_growth_enabled:
        blocking_flags.append("consumption_contract_may_not_enable_organic_growth")

    blocking_flags.extend(contract.blocking_flags)
    warning_flags.extend(contract.warning_flags)

    return ObjectiveAgentProviderCandidateConsumptionContractValidation(
        version=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_CONTRACT_VERSION,
        is_valid=not blocking_flags,
        contract_id=contract.contract_id,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )

# ============================================================
# PROJECT CRANKSHAFT V5.33.3
# PROVIDER CANDIDATE CONSUMPTION HANDLER
# ============================================================
#
# What this section does:
# - Reads runtime-visible provider candidate material from a holder.
# - Normalizes it into an answer-shaped artifact using the V5.33.2 model.
# - Stores the artifact in a safe holder key.
# - Returns an executor-compatible handler result.
#
# Boundary:
# - Handler only.
# - Creates answer-shaped artifact only.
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


from objective_agent_answer_shaped_artifact import (
    build_answer_shaped_artifact,
    validate_answer_shaped_artifact,
)
from objective_agent_provider_candidate_runtime_visibility_handler import (
    DEFAULT_PROVIDER_CANDIDATE_VISIBLE_MATERIAL_HOLDER_KEY,
)
from objective_agent_runtime_executor import (
    ObjectiveAgentRuntimeStepHandler,
    make_runtime_step_handler_result,
)


OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_HANDLER_VERSION = (
    "v5_33_3_provider_candidate_consumption_handler"
)

OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_HANDLER_ID = (
    "v5_33_3_provider_candidate_consumption_handler"
)


def make_provider_candidate_consumption_handler(
    *,
    holder: dict[str, Any],
    handler_id: str = OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_HANDLER_ID,
    visible_material_holder_key: str = DEFAULT_PROVIDER_CANDIDATE_VISIBLE_MATERIAL_HOLDER_KEY,
    answer_shaped_artifact_holder_key: str = (
        DEFAULT_PROVIDER_CANDIDATE_ANSWER_SHAPED_ARTIFACT_HOLDER_KEY
    ),
) -> ObjectiveAgentRuntimeStepHandler:
    def _handler(step):
        visible_material = holder.get(visible_material_holder_key)

        if visible_material is None:
            return make_runtime_step_handler_result(
                handler_id=handler_id,
                succeeded=False,
                result_ref="",
                result_summary=(
                    "Runtime-visible provider candidate material missing from holder."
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
                blocking_flags=[
                    "missing_runtime_visible_provider_candidate_material",
                ],
                metadata={
                    "visible_material_holder_key": visible_material_holder_key,
                    "answer_shaped_artifact_holder_key": answer_shaped_artifact_holder_key,
                    "handler_version": OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_HANDLER_VERSION,
                },
            )

        artifact = build_answer_shaped_artifact(
            artifact_id=(
                "answer_shaped_artifact_"
                f"{getattr(visible_material, 'visible_material_id', 'unknown')}"
            ),
            visible_material=visible_material,
            metadata={
                "runtime_step_id": getattr(step, "step_id", ""),
                "runtime_step_type": getattr(step, "step_type", ""),
                "handler_id": handler_id,
                "handler_version": OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_HANDLER_VERSION,
                "visible_material_holder_key": visible_material_holder_key,
                "answer_shaped_artifact_holder_key": answer_shaped_artifact_holder_key,
            },
        )

        holder[answer_shaped_artifact_holder_key] = artifact

        validation = validate_answer_shaped_artifact(artifact)

        return make_runtime_step_handler_result(
            handler_id=handler_id,
            succeeded=validation.is_valid,
            result_ref=artifact.artifact_id,
            result_summary=artifact.message,
            mutated_agent_registry=False,
            mutated_workflow=False,
            mutated_node_metadata=False,
            created_runtime_tasks=False,
            mutated_runtime_topology=False,
            mutated_objective_tree_structure=False,
            started_recursive_execution=False,
            called_live_provider=False,
            routed_or_controlled_judgment=False,
            warning_flags=validation.warning_flags,
            blocking_flags=validation.blocking_flags,
            metadata={
                "visible_material_holder_key": visible_material_holder_key,
                "answer_shaped_artifact_holder_key": answer_shaped_artifact_holder_key,
                "artifact_status": artifact.status,
                "artifact_schema_status": artifact.schema_status,
                "artifact_trust_level": artifact.trust_level,
                "provider_output_remains_untrusted_until_later_consumption": (
                    artifact.provider_output_remains_untrusted_until_later_consumption
                ),
                "creates_child_answer_packet": artifact.creates_child_answer_packet,
                "consumes_child_answers": artifact.consumes_child_answers,
                "completes_child_question_prerequisites": (
                    artifact.completes_child_question_prerequisites
                ),
                "rolls_prerequisite_readiness": artifact.rolls_prerequisite_readiness,
                "marks_workflow_ready": artifact.marks_workflow_ready,
                "handler_version": OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_HANDLER_VERSION,
            },
        )

    return _handler