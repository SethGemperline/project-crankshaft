from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from objective_agent_runtime_executor import (
    ObjectiveAgentRuntimeStepHandler,
    make_runtime_step_handler_result,
)
from objective_agent_uphill_answer_build_contract import (
    OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_CONTRACT_STATUS_READY,
    OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_CONTRACT_VERSION,
    OBJECTIVE_AGENT_UPHILL_ANSWER_PACKET_KIND,
    ObjectiveAgentUphillAnswerBuildContract,
    validate_uphill_answer_build_contract,
)
from objective_agent_uphill_answer_build_status import (
    OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_BUILT,
)


# ============================================================
# PROJECT CRANKSHAFT V5.37.4
# UPHILL ANSWER BUILD HANDLER
# ============================================================
#
# What this module does:
# - Builds an uphill answer packet/draft from a V5.37.3 build contract.
# - Produces an executor-compatible handler result.
# - Stores the build result in a holder when used as a runtime handler.
#
# Boundary:
# - Uphill answer packet/draft build only.
# - Builds uphill answer packet: YES.
# - Does not consume the answer at the parent/root.
# - Does not mark parent/root complete.
# - Does not mark workflow ready by shortcut.
# - Does not consume child answers.
# - Does not complete child-question prerequisites.
# - Does not roll prerequisite readiness.
# - Does not mutate ObjectiveAgent registry/state.
# - Does not mutate workflow.
# - Does not mutate node metadata.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not mutate ObjectiveTree structure.
# - Does not run a runtime loop.
# - Does not recursively execute.
# - Does not call live Ollama/provider.
# - Does not route or control Artificial Judgment.
# - Does not enable organic growth.


OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_HANDLER_VERSION = (
    "v5_37_4_uphill_answer_build_handler"
)

OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_HANDLER_ID = (
    "v5_37_4_uphill_answer_build_handler"
)

OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_RESULT_KIND = (
    "objective_agent_uphill_answer_build_result"
)

OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_BUILT = (
    "uphill_answer_build_handler_built_packet"
)
OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_BLOCKED = (
    "uphill_answer_build_handler_blocked"
)

DEFAULT_UPHILL_ANSWER_BUILD_CONTRACT_HOLDER_KEY = (
    "uphill_answer_build_contract"
)
DEFAULT_UPHILL_ANSWER_BUILD_RESULT_HOLDER_KEY = (
    "uphill_answer_build_result"
)
DEFAULT_UPHILL_ANSWER_PACKET_HOLDER_KEY = (
    "uphill_answer_packet"
)


@dataclass(frozen=True)
class ObjectiveAgentUphillAnswerPacket:
    version: str
    packet_id: str
    packet_kind: str
    build_status: str

    workflow_id: str
    tree_id: str

    source_node_id: str
    source_node_label: str
    source_agent_id: str

    parent_question_id: str
    parent_source_node_id: str
    parent_source_node_label: str

    answer_direction: str = "uphill"
    answer_summary: str = ""
    answer_body: str = ""

    source_contract_id: str = ""
    source_build_status_record_id: str = ""

    provenance: dict[str, Any] = field(default_factory=dict)

    # Packet boundary.
    is_packet_only: bool = True
    ready_for_parent_consumption: bool = True

    # Explicit non-actions.
    consumed_at_parent: bool = False
    parent_or_root_completed: bool = False
    workflow_ready_shortcut_used: bool = False

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentUphillAnswerBuildResult:
    version: str
    built: bool

    result_id: str
    result_kind: str
    status: str

    handler_id: str = OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_HANDLER_ID

    source_contract_id: str = ""
    source_contract_status: str = ""

    workflow_id: str = ""
    tree_id: str = ""

    source_node_id: str = ""
    source_node_label: str = ""
    source_agent_id: str = ""

    parent_question_id: str = ""
    parent_source_node_id: str = ""
    parent_source_node_label: str = ""

    answer_packet_id: str = ""
    answer_packet_kind: str = OBJECTIVE_AGENT_UPHILL_ANSWER_PACKET_KIND
    answer_direction: str = "uphill"
    answer_summary: str = ""

    answer_packet: Optional[ObjectiveAgentUphillAnswerPacket] = None

    # V5.37.4 intended behavior.
    uses_v5_37_3_build_contract: bool = True
    builds_uphill_answer: bool = True
    creates_uphill_answer_packet: bool = True
    packet_only_boundary: bool = True
    parent_consumption_requires_later_boundary: bool = True

    # Explicit non-actions.
    consumes_uphill_answer_at_parent: bool = False
    marks_parent_or_root_complete: bool = False
    marks_workflow_ready: bool = False
    consumes_child_answers: bool = False
    completes_child_question_prerequisites: bool = False
    rolls_prerequisite_readiness: bool = False

    # Protected boundaries.
    mutates_agent_registry: bool = False
    mutates_workflow: bool = False
    mutates_node_metadata: bool = False
    creates_runtime_tasks: bool = False
    mutates_runtime_topology: bool = False
    mutates_objective_tree_structure: bool = False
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
        payload = asdict(self)

        if self.answer_packet is not None:
            payload["answer_packet"] = self.answer_packet.to_dict()

        return payload


@dataclass(frozen=True)
class ObjectiveAgentUphillAnswerBuildValidation:
    version: str
    is_valid: bool

    result_id: str = ""

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _blocked_result(
    *,
    result_id: str,
    contract: Optional[ObjectiveAgentUphillAnswerBuildContract],
    message: str,
    warning_flags: Optional[list[str]] = None,
    blocking_flags: Optional[list[str]] = None,
) -> ObjectiveAgentUphillAnswerBuildResult:
    return ObjectiveAgentUphillAnswerBuildResult(
        version=OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_HANDLER_VERSION,
        built=False,
        result_id=_clean_text(result_id) or "uphill_answer_build_result",
        result_kind=OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_RESULT_KIND,
        status=OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_BLOCKED,
        source_contract_id=_clean_text(getattr(contract, "contract_id", "")),
        source_contract_status=_clean_text(getattr(contract, "status", "")),
        workflow_id=_clean_text(getattr(contract, "workflow_id", "")),
        tree_id=_clean_text(getattr(contract, "tree_id", "")),
        source_node_id=_clean_text(getattr(contract, "source_node_id", "")),
        source_node_label=_clean_text(getattr(contract, "source_node_label", "")),
        source_agent_id=_clean_text(getattr(contract, "source_agent_id", "")),
        parent_question_id=_clean_text(getattr(contract, "parent_question_id", "")),
        parent_source_node_id=_clean_text(
            getattr(contract, "parent_source_node_id", "")
        ),
        parent_source_node_label=_clean_text(
            getattr(contract, "parent_source_node_label", "")
        ),
        answer_packet_kind=OBJECTIVE_AGENT_UPHILL_ANSWER_PACKET_KIND,
        builds_uphill_answer=False,
        creates_uphill_answer_packet=False,
        packet_only_boundary=False,
        uses_v5_37_3_build_contract=False,
        message=message,
        warning_flags=list(warning_flags or []),
        blocking_flags=list(blocking_flags or []),
    )


def build_uphill_answer_from_contract(
    *,
    contract: Optional[ObjectiveAgentUphillAnswerBuildContract],
    result_id: str = "v5_37_4_uphill_answer_build_result",
    packet_id: str = "",
) -> ObjectiveAgentUphillAnswerBuildResult:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    contract_validation = validate_uphill_answer_build_contract(contract)

    warning_flags.extend(
        f"uphill_answer_build_contract:{flag}"
        for flag in contract_validation.warning_flags
    )
    blocking_flags.extend(
        f"uphill_answer_build_contract:{flag}"
        for flag in contract_validation.blocking_flags
    )

    if contract is None:
        blocking_flags.append("missing_uphill_answer_build_contract")
        return _blocked_result(
            result_id=result_id,
            contract=contract,
            message="Uphill answer build was blocked before packet creation.",
            warning_flags=warning_flags,
            blocking_flags=blocking_flags,
        )

    if contract.version != OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_CONTRACT_VERSION:
        blocking_flags.append("uphill_answer_build_handler_requires_v5_37_3_contract")

    if not contract.ready:
        blocking_flags.append("uphill_answer_build_handler_requires_ready_contract")

    if contract.status != OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_CONTRACT_STATUS_READY:
        blocking_flags.append("uphill_answer_build_handler_requires_ready_status")

    if contract.builds_uphill_answer:
        blocking_flags.append("source_contract_may_not_already_build_uphill_answer")

    if contract.consumes_uphill_answer_at_parent:
        blocking_flags.append("source_contract_may_not_consume_at_parent")

    if contract.mutates_workflow:
        blocking_flags.append("source_contract_may_not_mutate_workflow")

    if contract.executes_runtime_step:
        blocking_flags.append("source_contract_may_not_execute_runtime_step")

    required_refs = {
        "workflow_id": contract.workflow_id,
        "source_node_id": contract.source_node_id,
        "parent_question_id": contract.parent_question_id,
        "parent_source_node_id": contract.parent_source_node_id,
    }

    for field_name, field_value in required_refs.items():
        if not _clean_text(field_value):
            blocking_flags.append(f"uphill_answer_build_missing_{field_name}")

    if blocking_flags:
        return _blocked_result(
            result_id=result_id,
            contract=contract,
            message="Uphill answer build was blocked before packet creation.",
            warning_flags=warning_flags,
            blocking_flags=blocking_flags,
        )

    actual_packet_id = (
        _clean_text(packet_id)
        or f"v5_37_4_uphill_answer_packet_{contract.workflow_id}"
    )

    answer_summary = (
        f"{contract.source_node_label or contract.source_node_id} built an uphill "
        f"answer packet for {contract.parent_source_node_label or contract.parent_source_node_id}."
    )

    answer_body = "\n".join(
        [
            f"Parent question: {contract.parent_question_id}",
            f"Source workflow: {contract.workflow_id}",
            f"Answer source node: {contract.source_node_label or contract.source_node_id}",
            "",
            "Uphill answer draft:",
            "The source workflow has completed its required prerequisites and is ready to answer uphill.",
            "This packet is produced for later parent/root consumption, but this build handler does not consume it.",
        ]
    ).strip()

    packet = ObjectiveAgentUphillAnswerPacket(
        version=OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_HANDLER_VERSION,
        packet_id=actual_packet_id,
        packet_kind=OBJECTIVE_AGENT_UPHILL_ANSWER_PACKET_KIND,
        build_status=OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_BUILT,
        workflow_id=contract.workflow_id,
        tree_id=contract.tree_id,
        source_node_id=contract.source_node_id,
        source_node_label=contract.source_node_label,
        source_agent_id=contract.source_agent_id,
        parent_question_id=contract.parent_question_id,
        parent_source_node_id=contract.parent_source_node_id,
        parent_source_node_label=contract.parent_source_node_label,
        answer_direction="uphill",
        answer_summary=answer_summary,
        answer_body=answer_body,
        source_contract_id=contract.contract_id,
        source_build_status_record_id=contract.source_build_status_record_id,
        provenance={
            "build_contract_version": contract.version,
            "build_contract_id": contract.contract_id,
            "source_build_status_record_id": contract.source_build_status_record_id,
            "source_build_status": contract.source_build_status,
            "packet_only_boundary": True,
            "parent_consumption_deferred": True,
        },
        is_packet_only=True,
        ready_for_parent_consumption=True,
        consumed_at_parent=False,
        parent_or_root_completed=False,
        workflow_ready_shortcut_used=False,
    )

    return ObjectiveAgentUphillAnswerBuildResult(
        version=OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_HANDLER_VERSION,
        built=True,
        result_id=_clean_text(result_id) or "uphill_answer_build_result",
        result_kind=OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_RESULT_KIND,
        status=OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_BUILT,
        source_contract_id=contract.contract_id,
        source_contract_status=contract.status,
        workflow_id=contract.workflow_id,
        tree_id=contract.tree_id,
        source_node_id=contract.source_node_id,
        source_node_label=contract.source_node_label,
        source_agent_id=contract.source_agent_id,
        parent_question_id=contract.parent_question_id,
        parent_source_node_id=contract.parent_source_node_id,
        parent_source_node_label=contract.parent_source_node_label,
        answer_packet_id=packet.packet_id,
        answer_packet_kind=packet.packet_kind,
        answer_direction=packet.answer_direction,
        answer_summary=packet.answer_summary,
        answer_packet=packet,
        uses_v5_37_3_build_contract=True,
        builds_uphill_answer=True,
        creates_uphill_answer_packet=True,
        packet_only_boundary=True,
        parent_consumption_requires_later_boundary=True,
        consumes_uphill_answer_at_parent=False,
        marks_parent_or_root_complete=False,
        marks_workflow_ready=False,
        consumes_child_answers=False,
        completes_child_question_prerequisites=False,
        rolls_prerequisite_readiness=False,
        mutates_agent_registry=False,
        mutates_workflow=False,
        mutates_node_metadata=False,
        creates_runtime_tasks=False,
        mutates_runtime_topology=False,
        mutates_objective_tree_structure=False,
        runs_runtime_loop=False,
        recursive_execution_started=False,
        calls_live_provider=False,
        routes_or_controls_judgment=False,
        organic_growth_enabled=False,
        message="Uphill answer packet was built without parent/root consumption.",
        warning_flags=warning_flags,
        blocking_flags=[],
        metadata={
            "next_milestone": "V5.37.5 uphill answer build registry adapter",
            "build_status": OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_BUILT,
            "packet_only_boundary": True,
        },
    )


def validate_uphill_answer_build_result(
    result: Optional[ObjectiveAgentUphillAnswerBuildResult],
) -> ObjectiveAgentUphillAnswerBuildValidation:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    if result is None:
        return ObjectiveAgentUphillAnswerBuildValidation(
            version=OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_HANDLER_VERSION,
            is_valid=False,
            blocking_flags=["missing_uphill_answer_build_result"],
        )

    if result.version != OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_HANDLER_VERSION:
        blocking_flags.append("invalid_uphill_answer_build_result_version")

    if not _clean_text(result.result_id):
        blocking_flags.append("missing_uphill_answer_build_result_id")

    if result.result_kind != OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_RESULT_KIND:
        blocking_flags.append("invalid_uphill_answer_build_result_kind")

    if result.built:
        if result.status != OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_BUILT:
            blocking_flags.append("built_uphill_answer_result_must_have_built_status")

        if result.answer_packet is None:
            blocking_flags.append("built_uphill_answer_result_requires_packet")

        if not _clean_text(result.answer_packet_id):
            blocking_flags.append("built_uphill_answer_result_requires_packet_id")

        if not result.builds_uphill_answer:
            blocking_flags.append("built_uphill_answer_result_must_build_uphill")

        if not result.creates_uphill_answer_packet:
            blocking_flags.append("built_uphill_answer_result_must_create_packet")

        if not result.packet_only_boundary:
            blocking_flags.append("built_uphill_answer_result_must_be_packet_only")

    if not result.built:
        if result.status != OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_BLOCKED:
            blocking_flags.append("blocked_uphill_answer_result_must_have_blocked_status")

    required_true_flags = {
        "parent_consumption_requires_later_boundary": (
            result.parent_consumption_requires_later_boundary
        ),
    }

    if result.built:
        required_true_flags["uses_v5_37_3_build_contract"] = (
            result.uses_v5_37_3_build_contract
        )
        required_true_flags["builds_uphill_answer"] = result.builds_uphill_answer
        required_true_flags["creates_uphill_answer_packet"] = (
            result.creates_uphill_answer_packet
        )
        required_true_flags["packet_only_boundary"] = result.packet_only_boundary

    for flag_name, flag_value in required_true_flags.items():
        if flag_value is not True:
            blocking_flags.append(f"uphill_answer_build_requires_{flag_name}")

    forbidden_true_flags = {
        "consumes_uphill_answer_at_parent": result.consumes_uphill_answer_at_parent,
        "marks_parent_or_root_complete": result.marks_parent_or_root_complete,
        "marks_workflow_ready": result.marks_workflow_ready,
        "consumes_child_answers": result.consumes_child_answers,
        "completes_child_question_prerequisites": (
            result.completes_child_question_prerequisites
        ),
        "rolls_prerequisite_readiness": result.rolls_prerequisite_readiness,
        "mutates_agent_registry": result.mutates_agent_registry,
        "mutates_workflow": result.mutates_workflow,
        "mutates_node_metadata": result.mutates_node_metadata,
        "creates_runtime_tasks": result.creates_runtime_tasks,
        "mutates_runtime_topology": result.mutates_runtime_topology,
        "mutates_objective_tree_structure": result.mutates_objective_tree_structure,
        "runs_runtime_loop": result.runs_runtime_loop,
        "recursive_execution_started": result.recursive_execution_started,
        "calls_live_provider": result.calls_live_provider,
        "routes_or_controls_judgment": result.routes_or_controls_judgment,
        "organic_growth_enabled": result.organic_growth_enabled,
    }

    for flag_name, flag_value in forbidden_true_flags.items():
        if flag_value is True:
            blocking_flags.append(f"uphill_answer_build_may_not_{flag_name}")

    blocking_flags.extend(result.blocking_flags)
    warning_flags.extend(result.warning_flags)

    return ObjectiveAgentUphillAnswerBuildValidation(
        version=OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_HANDLER_VERSION,
        is_valid=not blocking_flags,
        result_id=result.result_id,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )


def make_uphill_answer_build_handler(
    *,
    holder: dict[str, Any],
    handler_id: str = OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_HANDLER_ID,
    contract_holder_key: str = DEFAULT_UPHILL_ANSWER_BUILD_CONTRACT_HOLDER_KEY,
    result_holder_key: str = DEFAULT_UPHILL_ANSWER_BUILD_RESULT_HOLDER_KEY,
    packet_holder_key: str = DEFAULT_UPHILL_ANSWER_PACKET_HOLDER_KEY,
) -> ObjectiveAgentRuntimeStepHandler:
    def _handler(step):
        contract = holder.get(contract_holder_key)

        result = build_uphill_answer_from_contract(
            contract=contract,
            result_id=f"uphill_answer_build_{getattr(step, 'step_id', '')}",
        )

        holder[result_holder_key] = result

        if result.answer_packet is not None:
            holder[packet_holder_key] = result.answer_packet

        validation = validate_uphill_answer_build_result(result)

        return make_runtime_step_handler_result(
            handler_id=handler_id,
            succeeded=validation.is_valid,
            result_ref=result.result_id,
            result_summary=result.message,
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
                "handler_version": OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_HANDLER_VERSION,
                "builds_uphill_answer": result.builds_uphill_answer,
                "creates_uphill_answer_packet": result.creates_uphill_answer_packet,
                "packet_only_boundary": result.packet_only_boundary,
                "consumes_uphill_answer_at_parent": (
                    result.consumes_uphill_answer_at_parent
                ),
                "marks_parent_or_root_complete": result.marks_parent_or_root_complete,
                "mutates_workflow": result.mutates_workflow,
            },
        )

    return _handler