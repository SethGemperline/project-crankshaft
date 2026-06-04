from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional


# ============================================================
# PROJECT CRANKSHAFT V5.17.1
# OBJECTIVEAGENT PROVIDER / STRUCTURED RESULT CONTRACT
# ============================================================
#
# Purpose:
# - Define the provider-neutral behavior contract for smarter ObjectiveAgents.
# - Keep ObjectiveAgents independent of Ollama, LangChain, LiteLLM, OpenAI,
#   Hugging Face, Codex/code-agent bridges, or any future backend.
# - Define structured agent behavior output before live provider calls exist.
#
# Boundary:
# - Contract/validation only.
# - No live AI/provider calls.
# - No UI changes.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No leaf task execution.
# - No parent/root synthesis generation.
# - No old parent_synthesis.py / upward_synthesis.py attachment.
# - No autonomous traversal.
# - No Judgment routing/control.


OBJECTIVE_AGENT_PROVIDER_CONTRACT_VERSION = (
    "v5_17_1_objective_agent_provider_structured_result_contract"
)

# Provider kinds are represented now, but V5.17.1 implements no live providers.
OBJECTIVE_AGENT_PROVIDER_KIND_DETERMINISTIC = "deterministic"
OBJECTIVE_AGENT_PROVIDER_KIND_OLLAMA = "ollama"
OBJECTIVE_AGENT_PROVIDER_KIND_LANGCHAIN = "langchain"
OBJECTIVE_AGENT_PROVIDER_KIND_LITELLM = "litellm"
OBJECTIVE_AGENT_PROVIDER_KIND_OPENAI_COMPATIBLE = "openai_compatible"
OBJECTIVE_AGENT_PROVIDER_KIND_HUGGINGFACE_LOCAL = "huggingface_local"
OBJECTIVE_AGENT_PROVIDER_KIND_EXTERNAL_CODE_AGENT = "external_code_agent"

OBJECTIVE_AGENT_PROVIDER_KIND_UNKNOWN = "unknown"

ALLOWED_OBJECTIVE_AGENT_PROVIDER_KINDS = {
    OBJECTIVE_AGENT_PROVIDER_KIND_DETERMINISTIC,
    OBJECTIVE_AGENT_PROVIDER_KIND_OLLAMA,
    OBJECTIVE_AGENT_PROVIDER_KIND_LANGCHAIN,
    OBJECTIVE_AGENT_PROVIDER_KIND_LITELLM,
    OBJECTIVE_AGENT_PROVIDER_KIND_OPENAI_COMPATIBLE,
    OBJECTIVE_AGENT_PROVIDER_KIND_HUGGINGFACE_LOCAL,
    OBJECTIVE_AGENT_PROVIDER_KIND_EXTERNAL_CODE_AGENT,
}

# These are behavior decisions, not direct runtime commands.
OBJECTIVE_AGENT_DECISION_PRODUCE_LOCAL_ARTIFACT = "produce_local_artifact"
OBJECTIVE_AGENT_DECISION_REQUEST_LEAF_TASK = "request_leaf_task"
OBJECTIVE_AGENT_DECISION_ASK_HUMAN = "ask_human"
OBJECTIVE_AGENT_DECISION_WAIT_FOR_CHILD_PACKETS = "wait_for_child_packets"
OBJECTIVE_AGENT_DECISION_CONSUME_CHILD_PACKETS = "consume_child_packets"
OBJECTIVE_AGENT_DECISION_PACKETIZE_UPWARD = "packetize_upward"
OBJECTIVE_AGENT_DECISION_REVISE_FROM_FEEDBACK = "revise_from_feedback"
OBJECTIVE_AGENT_DECISION_BLOCKED = "blocked"

ALLOWED_OBJECTIVE_AGENT_DECISION_TYPES = {
    OBJECTIVE_AGENT_DECISION_PRODUCE_LOCAL_ARTIFACT,
    OBJECTIVE_AGENT_DECISION_REQUEST_LEAF_TASK,
    OBJECTIVE_AGENT_DECISION_ASK_HUMAN,
    OBJECTIVE_AGENT_DECISION_WAIT_FOR_CHILD_PACKETS,
    OBJECTIVE_AGENT_DECISION_CONSUME_CHILD_PACKETS,
    OBJECTIVE_AGENT_DECISION_PACKETIZE_UPWARD,
    OBJECTIVE_AGENT_DECISION_REVISE_FROM_FEEDBACK,
    OBJECTIVE_AGENT_DECISION_BLOCKED,
}

OBJECTIVE_AGENT_NEXT_ACTION_SAVE_STATE = "save_state"
OBJECTIVE_AGENT_NEXT_ACTION_CREATE_LEAF = "create_leaf"
OBJECTIVE_AGENT_NEXT_ACTION_WAIT = "wait"
OBJECTIVE_AGENT_NEXT_ACTION_ASK_OPERATOR = "ask_operator"
OBJECTIVE_AGENT_NEXT_ACTION_BUILD_PACKET = "build_packet"
OBJECTIVE_AGENT_NEXT_ACTION_RUN_PARENT = "run_parent"
OBJECTIVE_AGENT_NEXT_ACTION_REVISE = "revise"
OBJECTIVE_AGENT_NEXT_ACTION_BLOCK = "block"

ALLOWED_OBJECTIVE_AGENT_NEXT_ACTIONS = {
    OBJECTIVE_AGENT_NEXT_ACTION_SAVE_STATE,
    OBJECTIVE_AGENT_NEXT_ACTION_CREATE_LEAF,
    OBJECTIVE_AGENT_NEXT_ACTION_WAIT,
    OBJECTIVE_AGENT_NEXT_ACTION_ASK_OPERATOR,
    OBJECTIVE_AGENT_NEXT_ACTION_BUILD_PACKET,
    OBJECTIVE_AGENT_NEXT_ACTION_RUN_PARENT,
    OBJECTIVE_AGENT_NEXT_ACTION_REVISE,
    OBJECTIVE_AGENT_NEXT_ACTION_BLOCK,
}


@dataclass(frozen=True)
class ObjectiveAgentProviderProfile:
    version: str
    provider_kind: str
    provider_name: str
    model_name: str

    supports_structured_output: bool = False
    supports_streaming: bool = False
    supports_tool_calls: bool = False
    supports_local_execution: bool = False
    requires_network: bool = False
    may_have_usage_cost: bool = False

    profile_note: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentLeafRequestDraft:
    label: str
    instruction: str
    expected_artifact_type: str

    reason: str = ""
    priority: str = "normal"
    must_be_direct_agent_owned: bool = True

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentHumanQuestion:
    question: str
    reason: str = ""
    target_node_id: str = ""
    target_node_label: str = ""
    urgency: str = "normal"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentSelfCheck:
    matches_assignment: bool
    respects_parent_objective: bool
    sufficient_for_next_step: bool

    confidence: float = 0.0
    drift_risk: str = "unknown"
    sibling_conflict_risk: str = "unknown"

    missing_information: list[str] = field(default_factory=list)
    recommended_revision: str = ""
    self_check_note: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentStructuredResult:
    version: str
    decision_type: str

    artifact_title: str = ""
    artifact_summary: str = ""
    artifact_text: str = ""

    leaf_requests: list[ObjectiveAgentLeafRequestDraft] = field(default_factory=list)
    questions_for_human: list[ObjectiveAgentHumanQuestion] = field(default_factory=list)

    blockers: list[str] = field(default_factory=list)
    self_check: Optional[ObjectiveAgentSelfCheck] = None

    confidence: float = 0.0
    next_recommended_action: str = OBJECTIVE_AGENT_NEXT_ACTION_SAVE_STATE

    packet_ready_summary: str = ""
    notes_for_parent: str = ""
    notes_for_siblings: str = ""

    raw_model_text: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)

        if self.self_check is not None:
            payload["self_check"] = self.self_check.to_dict()

        payload["leaf_requests"] = [
            request.to_dict()
            for request in self.leaf_requests
        ]
        payload["questions_for_human"] = [
            question.to_dict()
            for question in self.questions_for_human
        ]

        return payload


@dataclass(frozen=True)
class ObjectiveAgentProviderRequest:
    version: str
    request_id: str

    agent_id: str
    objective_node_id: str
    objective_node_label: str

    provider_profile: ObjectiveAgentProviderProfile

    system_prompt: str
    user_prompt: str

    context_payload: dict[str, Any] = field(default_factory=dict)
    allowed_decision_types: list[str] = field(default_factory=list)
    requested_output_schema_name: str = "ObjectiveAgentStructuredResult"

    max_calls: int = 1
    max_steps: int = 1
    max_tokens: int = 0
    temperature: float = 0.2

    request_note: str = ""

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["provider_profile"] = self.provider_profile.to_dict()
        return payload


@dataclass(frozen=True)
class ObjectiveAgentProviderResponse:
    version: str
    request_id: str

    provider_profile: ObjectiveAgentProviderProfile
    succeeded: bool

    structured_result: Optional[ObjectiveAgentStructuredResult] = None
    raw_text: str = ""

    latency_ms: int = 0
    input_tokens: int = 0
    output_tokens: int = 0
    estimated_cost: float = 0.0

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)

        payload["provider_profile"] = self.provider_profile.to_dict()

        if self.structured_result is not None:
            payload["structured_result"] = self.structured_result.to_dict()

        return payload


@dataclass(frozen=True)
class ObjectiveAgentProviderValidationResult:
    is_valid: bool
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _safe_float(value: Any, *, fallback: float = 0.0) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return fallback


def normalize_objective_agent_provider_kind(value: Any) -> str:
    cleaned = _clean_text(value).lower()

    if cleaned in ALLOWED_OBJECTIVE_AGENT_PROVIDER_KINDS:
        return cleaned

    return OBJECTIVE_AGENT_PROVIDER_KIND_UNKNOWN


def normalize_objective_agent_decision_type(value: Any) -> str:
    cleaned = _clean_text(value).lower()

    if cleaned in ALLOWED_OBJECTIVE_AGENT_DECISION_TYPES:
        return cleaned

    return OBJECTIVE_AGENT_DECISION_BLOCKED


def normalize_objective_agent_next_action(value: Any) -> str:
    cleaned = _clean_text(value).lower()

    if cleaned in ALLOWED_OBJECTIVE_AGENT_NEXT_ACTIONS:
        return cleaned

    return OBJECTIVE_AGENT_NEXT_ACTION_BLOCK


def build_deterministic_objective_agent_provider_profile(
    *,
    provider_name: str = "deterministic_objective_agent_provider",
    model_name: str = "deterministic_v5_17_1_contract_model",
) -> ObjectiveAgentProviderProfile:
    return ObjectiveAgentProviderProfile(
        version=OBJECTIVE_AGENT_PROVIDER_CONTRACT_VERSION,
        provider_kind=OBJECTIVE_AGENT_PROVIDER_KIND_DETERMINISTIC,
        provider_name=_clean_text(provider_name) or "deterministic_objective_agent_provider",
        model_name=_clean_text(model_name) or "deterministic_v5_17_1_contract_model",
        supports_structured_output=True,
        supports_streaming=False,
        supports_tool_calls=False,
        supports_local_execution=True,
        requires_network=False,
        may_have_usage_cost=False,
        profile_note="Deterministic local contract harness; no live model call.",
    )


def build_provider_profile(
    *,
    provider_kind: str,
    provider_name: str,
    model_name: str,
    supports_structured_output: bool = False,
    supports_streaming: bool = False,
    supports_tool_calls: bool = False,
    supports_local_execution: bool = False,
    requires_network: bool = False,
    may_have_usage_cost: bool = False,
    profile_note: str = "",
) -> ObjectiveAgentProviderProfile:
    return ObjectiveAgentProviderProfile(
        version=OBJECTIVE_AGENT_PROVIDER_CONTRACT_VERSION,
        provider_kind=normalize_objective_agent_provider_kind(provider_kind),
        provider_name=_clean_text(provider_name),
        model_name=_clean_text(model_name),
        supports_structured_output=bool(supports_structured_output),
        supports_streaming=bool(supports_streaming),
        supports_tool_calls=bool(supports_tool_calls),
        supports_local_execution=bool(supports_local_execution),
        requires_network=bool(requires_network),
        may_have_usage_cost=bool(may_have_usage_cost),
        profile_note=_clean_text(profile_note),
    )


def build_objective_agent_structured_result(
    *,
    decision_type: str,
    artifact_title: str = "",
    artifact_summary: str = "",
    artifact_text: str = "",
    leaf_requests: Optional[list[ObjectiveAgentLeafRequestDraft]] = None,
    questions_for_human: Optional[list[ObjectiveAgentHumanQuestion]] = None,
    blockers: Optional[list[str]] = None,
    self_check: Optional[ObjectiveAgentSelfCheck] = None,
    confidence: float = 0.0,
    next_recommended_action: str = OBJECTIVE_AGENT_NEXT_ACTION_SAVE_STATE,
    packet_ready_summary: str = "",
    notes_for_parent: str = "",
    notes_for_siblings: str = "",
    raw_model_text: str = "",
    metadata: Optional[dict[str, Any]] = None,
) -> ObjectiveAgentStructuredResult:
    return ObjectiveAgentStructuredResult(
        version=OBJECTIVE_AGENT_PROVIDER_CONTRACT_VERSION,
        decision_type=normalize_objective_agent_decision_type(decision_type),
        artifact_title=_clean_text(artifact_title),
        artifact_summary=_clean_text(artifact_summary),
        artifact_text=_clean_text(artifact_text),
        leaf_requests=list(leaf_requests or []),
        questions_for_human=list(questions_for_human or []),
        blockers=[
            _clean_text(blocker)
            for blocker in list(blockers or [])
            if _clean_text(blocker)
        ],
        self_check=self_check,
        confidence=max(0.0, min(1.0, _safe_float(confidence))),
        next_recommended_action=normalize_objective_agent_next_action(
            next_recommended_action
        ),
        packet_ready_summary=_clean_text(packet_ready_summary),
        notes_for_parent=_clean_text(notes_for_parent),
        notes_for_siblings=_clean_text(notes_for_siblings),
        raw_model_text=_clean_text(raw_model_text),
        metadata=dict(metadata or {}),
    )


def validate_objective_agent_provider_profile(
    profile: ObjectiveAgentProviderProfile,
) -> ObjectiveAgentProviderValidationResult:
    if profile is None:
        return ObjectiveAgentProviderValidationResult(
            is_valid=False,
            blocking_flags=["missing_provider_profile"],
        )

    blocking_flags: list[str] = []
    warning_flags: list[str] = []

    if profile.version != OBJECTIVE_AGENT_PROVIDER_CONTRACT_VERSION:
        blocking_flags.append("unexpected_provider_profile_version")

    if profile.provider_kind not in ALLOWED_OBJECTIVE_AGENT_PROVIDER_KINDS:
        blocking_flags.append("unsupported_provider_kind")

    if not _clean_text(profile.provider_name):
        blocking_flags.append("missing_provider_name")

    if not _clean_text(profile.model_name):
        warning_flags.append("missing_model_name")

    if profile.requires_network and not profile.may_have_usage_cost:
        warning_flags.append("network_provider_marked_no_cost_check_assumption")

    return ObjectiveAgentProviderValidationResult(
        is_valid=not blocking_flags,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )


def validate_objective_agent_leaf_request_draft(
    request: ObjectiveAgentLeafRequestDraft,
) -> ObjectiveAgentProviderValidationResult:
    if request is None:
        return ObjectiveAgentProviderValidationResult(
            is_valid=False,
            blocking_flags=["missing_leaf_request"],
        )

    blocking_flags: list[str] = []
    warning_flags: list[str] = []

    if not _clean_text(request.label):
        blocking_flags.append("missing_leaf_label")

    if not _clean_text(request.instruction):
        blocking_flags.append("missing_leaf_instruction")

    if not _clean_text(request.expected_artifact_type):
        warning_flags.append("missing_expected_artifact_type")

    if not request.must_be_direct_agent_owned:
        blocking_flags.append("leaf_request_must_be_direct_agent_owned")

    return ObjectiveAgentProviderValidationResult(
        is_valid=not blocking_flags,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )


def validate_objective_agent_structured_result(
    result: ObjectiveAgentStructuredResult,
) -> ObjectiveAgentProviderValidationResult:
    if result is None:
        return ObjectiveAgentProviderValidationResult(
            is_valid=False,
            blocking_flags=["missing_structured_result"],
        )

    blocking_flags: list[str] = []
    warning_flags: list[str] = []

    if result.version != OBJECTIVE_AGENT_PROVIDER_CONTRACT_VERSION:
        blocking_flags.append("unexpected_structured_result_version")

    if result.decision_type not in ALLOWED_OBJECTIVE_AGENT_DECISION_TYPES:
        blocking_flags.append("unsupported_decision_type")

    if result.next_recommended_action not in ALLOWED_OBJECTIVE_AGENT_NEXT_ACTIONS:
        blocking_flags.append("unsupported_next_recommended_action")

    if result.confidence < 0.0 or result.confidence > 1.0:
        blocking_flags.append("confidence_out_of_range")

    if result.decision_type == OBJECTIVE_AGENT_DECISION_PRODUCE_LOCAL_ARTIFACT:
        if not _clean_text(result.artifact_summary):
            blocking_flags.append("produce_artifact_missing_summary")
        if not _clean_text(result.artifact_text):
            blocking_flags.append("produce_artifact_missing_text")

    if result.decision_type == OBJECTIVE_AGENT_DECISION_REQUEST_LEAF_TASK:
        if not result.leaf_requests:
            blocking_flags.append("request_leaf_missing_leaf_requests")

    if result.decision_type == OBJECTIVE_AGENT_DECISION_ASK_HUMAN:
        if not result.questions_for_human:
            blocking_flags.append("ask_human_missing_questions")

    if result.decision_type == OBJECTIVE_AGENT_DECISION_PACKETIZE_UPWARD:
        if not _clean_text(result.packet_ready_summary):
            blocking_flags.append("packetize_missing_packet_ready_summary")

    if result.decision_type == OBJECTIVE_AGENT_DECISION_BLOCKED:
        if not result.blockers:
            warning_flags.append("blocked_result_without_blocker_detail")

    for index, request in enumerate(result.leaf_requests):
        validation = validate_objective_agent_leaf_request_draft(request)

        warning_flags.extend(
            f"leaf_request_{index}:{flag}"
            for flag in validation.warning_flags
        )
        blocking_flags.extend(
            f"leaf_request_{index}:{flag}"
            for flag in validation.blocking_flags
        )

    for index, question in enumerate(result.questions_for_human):
        if not _clean_text(question.question):
            blocking_flags.append(f"human_question_{index}:missing_question")

    if result.self_check is None:
        warning_flags.append("missing_self_check")

    return ObjectiveAgentProviderValidationResult(
        is_valid=not blocking_flags,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )


def validate_objective_agent_provider_request(
    request: ObjectiveAgentProviderRequest,
) -> ObjectiveAgentProviderValidationResult:
    if request is None:
        return ObjectiveAgentProviderValidationResult(
            is_valid=False,
            blocking_flags=["missing_provider_request"],
        )

    profile_validation = validate_objective_agent_provider_profile(
        request.provider_profile
    )

    blocking_flags = list(profile_validation.blocking_flags)
    warning_flags = list(profile_validation.warning_flags)

    if request.version != OBJECTIVE_AGENT_PROVIDER_CONTRACT_VERSION:
        blocking_flags.append("unexpected_provider_request_version")

    if not _clean_text(request.request_id):
        blocking_flags.append("missing_request_id")

    if not _clean_text(request.agent_id):
        blocking_flags.append("missing_agent_id")

    if not _clean_text(request.objective_node_id):
        blocking_flags.append("missing_objective_node_id")

    if not _clean_text(request.objective_node_label):
        warning_flags.append("missing_objective_node_label")

    if not _clean_text(request.system_prompt):
        blocking_flags.append("missing_system_prompt")

    if not _clean_text(request.user_prompt):
        blocking_flags.append("missing_user_prompt")

    if request.max_calls <= 0:
        blocking_flags.append("max_calls_must_be_positive")

    if request.max_steps <= 0:
        blocking_flags.append("max_steps_must_be_positive")

    unsupported_decisions = [
        decision
        for decision in request.allowed_decision_types
        if decision not in ALLOWED_OBJECTIVE_AGENT_DECISION_TYPES
    ]

    if unsupported_decisions:
        blocking_flags.append(
            "unsupported_allowed_decision_types:" + ",".join(unsupported_decisions)
        )

    return ObjectiveAgentProviderValidationResult(
        is_valid=not blocking_flags,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )


def validate_objective_agent_provider_response(
    response: ObjectiveAgentProviderResponse,
) -> ObjectiveAgentProviderValidationResult:
    if response is None:
        return ObjectiveAgentProviderValidationResult(
            is_valid=False,
            blocking_flags=["missing_provider_response"],
        )

    profile_validation = validate_objective_agent_provider_profile(
        response.provider_profile
    )

    blocking_flags = list(profile_validation.blocking_flags)
    warning_flags = list(profile_validation.warning_flags)

    if response.version != OBJECTIVE_AGENT_PROVIDER_CONTRACT_VERSION:
        blocking_flags.append("unexpected_provider_response_version")

    if not _clean_text(response.request_id):
        blocking_flags.append("missing_request_id")

    if response.succeeded and response.structured_result is None:
        blocking_flags.append("succeeded_response_missing_structured_result")

    if response.structured_result is not None:
        result_validation = validate_objective_agent_structured_result(
            response.structured_result
        )
        warning_flags.extend(result_validation.warning_flags)
        blocking_flags.extend(result_validation.blocking_flags)

    if not response.succeeded and not response.blocking_flags:
        warning_flags.append("failed_response_without_blocking_flags")

    return ObjectiveAgentProviderValidationResult(
        is_valid=not blocking_flags,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )


def build_provider_response_from_structured_result(
    *,
    request_id: str,
    provider_profile: ObjectiveAgentProviderProfile,
    structured_result: ObjectiveAgentStructuredResult,
    raw_text: str = "",
    latency_ms: int = 0,
    input_tokens: int = 0,
    output_tokens: int = 0,
    estimated_cost: float = 0.0,
    metadata: Optional[dict[str, Any]] = None,
) -> ObjectiveAgentProviderResponse:
    result_validation = validate_objective_agent_structured_result(
        structured_result
    )

    return ObjectiveAgentProviderResponse(
        version=OBJECTIVE_AGENT_PROVIDER_CONTRACT_VERSION,
        request_id=_clean_text(request_id),
        provider_profile=provider_profile,
        succeeded=result_validation.is_valid,
        structured_result=structured_result,
        raw_text=_clean_text(raw_text),
        latency_ms=max(0, int(latency_ms or 0)),
        input_tokens=max(0, int(input_tokens or 0)),
        output_tokens=max(0, int(output_tokens or 0)),
        estimated_cost=max(0.0, _safe_float(estimated_cost)),
        warning_flags=list(result_validation.warning_flags),
        blocking_flags=list(result_validation.blocking_flags),
        metadata=dict(metadata or {}),
    )


def build_failed_provider_response(
    *,
    request_id: str,
    provider_profile: ObjectiveAgentProviderProfile,
    blocking_flags: list[str],
    raw_text: str = "",
    metadata: Optional[dict[str, Any]] = None,
) -> ObjectiveAgentProviderResponse:
    return ObjectiveAgentProviderResponse(
        version=OBJECTIVE_AGENT_PROVIDER_CONTRACT_VERSION,
        request_id=_clean_text(request_id),
        provider_profile=provider_profile,
        succeeded=False,
        structured_result=None,
        raw_text=_clean_text(raw_text),
        warning_flags=[],
        blocking_flags=[
            _clean_text(flag)
            for flag in blocking_flags
            if _clean_text(flag)
        ] or ["provider_failed"],
        metadata=dict(metadata or {}),
    )


def format_objective_agent_structured_result(
    result: ObjectiveAgentStructuredResult,
) -> str:
    validation = validate_objective_agent_structured_result(result)

    lines = [
        "OBJECTIVE AGENT STRUCTURED RESULT",
        "=================================",
        f"Version: {result.version}",
        f"Decision: {result.decision_type}",
        f"Next action: {result.next_recommended_action}",
        f"Confidence: {result.confidence}",
        f"Valid: {validation.is_valid}",
    ]

    if result.artifact_title:
        lines.extend(["", "Artifact title:", result.artifact_title])

    if result.artifact_summary:
        lines.extend(["", "Artifact summary:", result.artifact_summary])

    if result.artifact_text:
        lines.extend(["", "Artifact text:", result.artifact_text])

    if result.leaf_requests:
        lines.extend(["", "Leaf requests:"])
        for request in result.leaf_requests:
            lines.append(f"- {request.label}: {request.instruction}")

    if result.questions_for_human:
        lines.extend(["", "Questions for human:"])
        for question in result.questions_for_human:
            lines.append(f"- {question.question}")

    if result.packet_ready_summary:
        lines.extend(["", "Packet-ready summary:", result.packet_ready_summary])

    if result.self_check is not None:
        lines.extend(
            [
                "",
                "Self-check:",
                f"- Matches assignment: {result.self_check.matches_assignment}",
                (
                    "- Respects parent objective: "
                    f"{result.self_check.respects_parent_objective}"
                ),
                (
                    "- Sufficient for next step: "
                    f"{result.self_check.sufficient_for_next_step}"
                ),
                f"- Drift risk: {result.self_check.drift_risk}",
                f"- Confidence: {result.self_check.confidence}",
            ]
        )

    if validation.warning_flags:
        lines.extend(["", "Warnings:"])
        lines.extend(f"- {flag}" for flag in validation.warning_flags)

    if validation.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in validation.blocking_flags)

    return "\n".join(lines).strip()


def format_objective_agent_provider_response(
    response: ObjectiveAgentProviderResponse,
) -> str:
    validation = validate_objective_agent_provider_response(response)

    lines = [
        "OBJECTIVE AGENT PROVIDER RESPONSE",
        "=================================",
        f"Version: {response.version}",
        f"Succeeded: {response.succeeded}",
        f"Request: {response.request_id}",
        f"Provider kind: {response.provider_profile.provider_kind}",
        f"Provider: {response.provider_profile.provider_name}",
        f"Model: {response.provider_profile.model_name}",
        f"Valid: {validation.is_valid}",
        f"Latency ms: {response.latency_ms}",
        f"Input tokens: {response.input_tokens}",
        f"Output tokens: {response.output_tokens}",
        f"Estimated cost: {response.estimated_cost}",
    ]

    if response.structured_result is not None:
        lines.extend(["", format_objective_agent_structured_result(response.structured_result)])

    if response.warning_flags:
        lines.extend(["", "Response warnings:"])
        lines.extend(f"- {flag}" for flag in response.warning_flags)

    if response.blocking_flags:
        lines.extend(["", "Response blocking flags:"])
        lines.extend(f"- {flag}" for flag in response.blocking_flags)

    return "\n".join(lines).strip()