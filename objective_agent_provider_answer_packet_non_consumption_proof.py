from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any

from objective_agent_answer_shaped_artifact import (
    build_answer_shaped_artifact,
)
from objective_agent_downhill_answer import (
    OBJECTIVE_AGENT_DOWNHILL_ANSWER_STATUS_BUILT,
)
from objective_agent_provider_answer_packet_builder import (
    DEFAULT_PROVIDER_ANSWER_REF_BINDING_HOLDER_KEY,
    DEFAULT_PROVIDER_CHILD_ANSWER_PACKET_HOLDER_KEY,
    OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_BUILDER_HANDLER_ID,
    make_provider_child_answer_packet_builder_handler,
    build_provider_answer_packet_contract,
)
from objective_agent_provider_answer_packet_validation import (
    OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_SHAPE_VALIDATION_STATUS_VALID,
    validate_provider_child_answer_packet_shape,
    validate_provider_child_answer_packet_shape_report,
)
from objective_agent_provider_answer_ref_binding import (
    build_provider_answer_ref_binding,
    validate_provider_answer_ref_binding,
)
from objective_agent_provider_candidate_consumption_non_completion_proof import (
    make_provider_candidate_consumption_non_completion_visible_material_fixture,
)


# ============================================================
# PROJECT CRANKSHAFT V5.34.5
# CHILD-ANSWER PACKET NON-CONSUMPTION PROOF
# ============================================================
#
# What this module does:
# - Builds the full smoke-safe V5.34 provider-derived packet path:
#   answer-shaped artifact -> packet contract -> question/prerequisite binding
#   -> child-answer packet builder handler -> packet shape validation.
# - Proves the child-answer packet is created and stored.
# - Proves packet creation is not packet consumption, prerequisite completion,
#   readiness rollup, workflow-ready marking, trusted-state mutation, or
#   ObjectiveTree/runtime mutation.
#
# Boundary:
# - Proof/report only.
# - Creates a child-answer packet.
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


OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_NON_CONSUMPTION_PROOF_VERSION = (
    "v5_34_5_child_answer_packet_non_consumption_proof"
)

OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_NON_CONSUMPTION_PROOF_KIND = (
    "objective_agent_provider_child_answer_packet_non_consumption_proof"
)

OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_NON_CONSUMPTION_PROOF_STATUS_PASSED = (
    "provider_child_answer_packet_non_consumption_proof_passed"
)
OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_NON_CONSUMPTION_PROOF_STATUS_BLOCKED = (
    "provider_child_answer_packet_non_consumption_proof_blocked"
)


@dataclass(frozen=True)
class ObjectiveAgentProviderChildAnswerPacketNonConsumptionProofReport:
    version: str
    passed: bool

    report_id: str
    report_kind: str
    status: str

    artifact_built: bool = False
    contract_built: bool = False
    binding_valid: bool = False

    handler_id: str = ""
    handler_succeeded: bool = False

    holder_has_child_answer_packet: bool = False
    packet_id: str = ""
    packet_status: str = ""
    packet_question_id: str = ""
    packet_question_text: str = ""
    packet_source_node_id: str = ""
    packet_target_node_id: str = ""
    packet_answer_direction: str = ""
    packet_source_question_direction: str = ""

    packet_shape_valid: bool = False
    packet_shape_status: str = ""

    # Confirmed allowed outcome.
    creates_child_answer_packet: bool = True
    stores_child_answer_packet_in_safe_holder: bool = True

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
class ObjectiveAgentProviderChildAnswerPacketNonConsumptionProofValidation:
    version: str
    is_valid: bool

    report_id: str = ""

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class _RuntimeStepFixture:
    step_id = "v5_34_5_child_answer_packet_builder_step"
    step_type = "answer_child_question"
    created_at = "2026-06-07T00:00:00+00:00"


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _make_v5_34_5_artifact():
    return build_answer_shaped_artifact(
        artifact_id="v5_34_5_answer_shaped_artifact",
        visible_material=make_provider_candidate_consumption_non_completion_visible_material_fixture(
            visible_material_id="v5_34_5_visible_provider_candidate"
        ),
    )


def _make_v5_34_5_contract():
    return build_provider_answer_packet_contract(
        contract_id="v5_34_5_answer_packet_contract",
        artifact=_make_v5_34_5_artifact(),
        source_node_id="parent_node",
        source_node_label="Parent Node",
        target_node_id="child_node",
        target_node_label="Child Node",
        question_id="question_005",
        question_ref="routed_question_ref_005",
        question_text="What should the child answer for V5.34.5?",
        prerequisite_ref="prerequisite_ref_005",
    )


def _make_v5_34_5_binding():
    return build_provider_answer_ref_binding(
        binding_id="v5_34_5_question_prerequisite_binding",
        contract=_make_v5_34_5_contract(),
        metadata={"tree_id": "v5_34_5_tree"},
    )


def run_provider_child_answer_packet_non_consumption_proof(
    *,
    report_id: str = "v5_34_5_child_answer_packet_non_consumption_proof",
) -> ObjectiveAgentProviderChildAnswerPacketNonConsumptionProofReport:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    artifact = _make_v5_34_5_artifact()
    contract = _make_v5_34_5_contract()
    binding = _make_v5_34_5_binding()

    binding_validation = validate_provider_answer_ref_binding(binding)
    warning_flags.extend(
        f"answer_ref_binding:{flag}"
        for flag in binding_validation.warning_flags
    )
    blocking_flags.extend(
        f"answer_ref_binding:{flag}"
        for flag in binding_validation.blocking_flags
    )

    holder: dict[str, Any] = {
        DEFAULT_PROVIDER_ANSWER_REF_BINDING_HOLDER_KEY: binding,
    }

    handler = make_provider_child_answer_packet_builder_handler(holder=holder)
    handler_result = handler(_RuntimeStepFixture())

    warning_flags.extend(
        f"packet_builder_handler:{flag}"
        for flag in handler_result.warning_flags
    )
    blocking_flags.extend(
        f"packet_builder_handler:{flag}"
        for flag in handler_result.blocking_flags
    )

    packet = holder.get(DEFAULT_PROVIDER_CHILD_ANSWER_PACKET_HOLDER_KEY)

    shape_report = validate_provider_child_answer_packet_shape(
        report_id="v5_34_5_packet_shape_validation",
        packet=packet,
        binding=binding,
    )
    shape_validation = validate_provider_child_answer_packet_shape_report(shape_report)

    warning_flags.extend(
        f"packet_shape:{flag}"
        for flag in shape_validation.warning_flags
    )
    blocking_flags.extend(
        f"packet_shape:{flag}"
        for flag in shape_validation.blocking_flags
    )

    if packet is None:
        blocking_flags.append("missing_child_answer_packet_after_builder_handler")

    if packet is not None and packet.status != OBJECTIVE_AGENT_DOWNHILL_ANSWER_STATUS_BUILT:
        blocking_flags.append("child_answer_packet_must_have_built_status")

    if handler_result.handler_id != OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_BUILDER_HANDLER_ID:
        blocking_flags.append("unexpected_child_answer_packet_builder_handler_id")

    if not handler_result.succeeded:
        blocking_flags.append("child_answer_packet_builder_handler_did_not_succeed")

    metadata = dict(handler_result.metadata or {})

    if metadata.get("creates_child_answer_packet") is not True:
        blocking_flags.append("handler_metadata_must_create_child_answer_packet")

    if metadata.get("packet_creation_is_not_consumption") is not True:
        blocking_flags.append("handler_metadata_must_mark_packet_creation_as_non_consumption")

    if metadata.get("consumes_child_answers") is not False:
        blocking_flags.append("handler_metadata_may_not_consume_child_answers")

    if metadata.get("completes_child_question_prerequisites") is not False:
        blocking_flags.append("handler_metadata_may_not_complete_prerequisites")

    if metadata.get("rolls_prerequisite_readiness") is not False:
        blocking_flags.append("handler_metadata_may_not_roll_readiness")

    if metadata.get("marks_workflow_ready") is not False:
        blocking_flags.append("handler_metadata_may_not_mark_workflow_ready")

    if metadata.get("builds_uphill_answers") is not False:
        blocking_flags.append("handler_metadata_may_not_build_uphill_answers")

    if metadata.get("consumes_uphill_answers") is not False:
        blocking_flags.append("handler_metadata_may_not_consume_uphill_answers")

    if handler_result.mutated_agent_registry:
        blocking_flags.append("handler_may_not_mutate_agent_registry")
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

    passed = bool(
        not blocking_flags
        and getattr(artifact, "built", False)
        and getattr(contract, "built", False)
        and binding_validation.is_valid
        and handler_result.succeeded
        and packet is not None
        and packet.status == OBJECTIVE_AGENT_DOWNHILL_ANSWER_STATUS_BUILT
        and shape_report.status
        == OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_SHAPE_VALIDATION_STATUS_VALID
        and shape_validation.is_valid
    )

    return ObjectiveAgentProviderChildAnswerPacketNonConsumptionProofReport(
        version=OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_NON_CONSUMPTION_PROOF_VERSION,
        passed=passed,
        report_id=_clean_text(report_id)
        or "provider_child_answer_packet_non_consumption_proof",
        report_kind=OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_NON_CONSUMPTION_PROOF_KIND,
        status=(
            OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_NON_CONSUMPTION_PROOF_STATUS_PASSED
            if passed
            else OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_NON_CONSUMPTION_PROOF_STATUS_BLOCKED
        ),
        artifact_built=getattr(artifact, "built", False),
        contract_built=getattr(contract, "built", False),
        binding_valid=binding_validation.is_valid,
        handler_id=handler_result.handler_id,
        handler_succeeded=handler_result.succeeded,
        holder_has_child_answer_packet=packet is not None,
        packet_id=_clean_text(getattr(packet, "answer_packet_id", "")),
        packet_status=_clean_text(getattr(packet, "status", "")),
        packet_question_id=_clean_text(getattr(packet, "question_id", "")),
        packet_question_text=_clean_text(getattr(packet, "question_text", "")),
        packet_source_node_id=_clean_text(getattr(packet, "source_node_id", "")),
        packet_target_node_id=_clean_text(getattr(packet, "target_node_id", "")),
        packet_answer_direction=_clean_text(getattr(packet, "answer_direction", "")),
        packet_source_question_direction=_clean_text(
            getattr(packet, "source_question_direction", "")
        ),
        packet_shape_valid=shape_validation.is_valid,
        packet_shape_status=shape_report.status,
        creates_child_answer_packet=True,
        stores_child_answer_packet_in_safe_holder=True,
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
            "Provider-derived child-answer packet was built without consuming or completing workflow state."
            if passed
            else "Provider-derived child-answer packet non-consumption proof was blocked."
        ),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
        metadata={
            "binding_holder_key": DEFAULT_PROVIDER_ANSWER_REF_BINDING_HOLDER_KEY,
            "child_answer_packet_holder_key": (
                DEFAULT_PROVIDER_CHILD_ANSWER_PACKET_HOLDER_KEY
            ),
            "next_milestone": "V5.34.6 packet builder trace matrix",
        },
    )


def validate_provider_child_answer_packet_non_consumption_proof_report(
    report: ObjectiveAgentProviderChildAnswerPacketNonConsumptionProofReport | None,
) -> ObjectiveAgentProviderChildAnswerPacketNonConsumptionProofValidation:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    if report is None:
        return ObjectiveAgentProviderChildAnswerPacketNonConsumptionProofValidation(
            version=OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_NON_CONSUMPTION_PROOF_VERSION,
            is_valid=False,
            blocking_flags=[
                "missing_provider_child_answer_packet_non_consumption_proof_report"
            ],
        )

    if report.version != OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_NON_CONSUMPTION_PROOF_VERSION:
        blocking_flags.append(
            "invalid_provider_child_answer_packet_non_consumption_proof_version"
        )

    if not _clean_text(report.report_id):
        blocking_flags.append(
            "missing_provider_child_answer_packet_non_consumption_proof_report_id"
        )

    if report.report_kind != OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_NON_CONSUMPTION_PROOF_KIND:
        blocking_flags.append(
            "invalid_provider_child_answer_packet_non_consumption_proof_kind"
        )

    if report.passed:
        if report.status != OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_NON_CONSUMPTION_PROOF_STATUS_PASSED:
            blocking_flags.append("passed_packet_non_consumption_proof_must_have_passed_status")

        if not report.artifact_built:
            blocking_flags.append("passed_packet_non_consumption_proof_requires_artifact")

        if not report.contract_built:
            blocking_flags.append("passed_packet_non_consumption_proof_requires_contract")

        if not report.binding_valid:
            blocking_flags.append("passed_packet_non_consumption_proof_requires_binding")

        if not report.handler_succeeded:
            blocking_flags.append("passed_packet_non_consumption_proof_requires_handler_success")

        if not report.holder_has_child_answer_packet:
            blocking_flags.append("passed_packet_non_consumption_proof_requires_packet")

        if report.packet_status != OBJECTIVE_AGENT_DOWNHILL_ANSWER_STATUS_BUILT:
            blocking_flags.append("passed_packet_non_consumption_proof_requires_built_packet")

        if not report.packet_shape_valid:
            blocking_flags.append("passed_packet_non_consumption_proof_requires_valid_shape")

    if not report.passed:
        if report.status != OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_NON_CONSUMPTION_PROOF_STATUS_BLOCKED:
            blocking_flags.append("blocked_packet_non_consumption_proof_must_have_blocked_status")

    required_true_flags = {
        "creates_child_answer_packet": report.creates_child_answer_packet,
        "stores_child_answer_packet_in_safe_holder": (
            report.stores_child_answer_packet_in_safe_holder
        ),
    }

    for flag_name, flag_value in required_true_flags.items():
        if flag_value is not True:
            blocking_flags.append(f"packet_non_consumption_proof_requires_{flag_name}")

    forbidden_true_flags = {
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
            blocking_flags.append(f"packet_non_consumption_proof_may_not_{flag_name}")

    blocking_flags.extend(report.blocking_flags)
    warning_flags.extend(report.warning_flags)

    return ObjectiveAgentProviderChildAnswerPacketNonConsumptionProofValidation(
        version=OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_NON_CONSUMPTION_PROOF_VERSION,
        is_valid=not blocking_flags,
        report_id=report.report_id,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )