from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Callable, Optional

from objective_agent_provider_contract import (
    OBJECTIVE_AGENT_DECISION_ASK_HUMAN,
    OBJECTIVE_AGENT_DECISION_PACKETIZE_UPWARD,
    OBJECTIVE_AGENT_DECISION_PRODUCE_LOCAL_ARTIFACT,
    OBJECTIVE_AGENT_DECISION_REQUEST_LEAF_TASK,
    OBJECTIVE_AGENT_NEXT_ACTION_ASK_OPERATOR,
    OBJECTIVE_AGENT_NEXT_ACTION_BUILD_PACKET,
    OBJECTIVE_AGENT_NEXT_ACTION_CREATE_LEAF,
    OBJECTIVE_AGENT_NEXT_ACTION_SAVE_STATE,
    OBJECTIVE_AGENT_PROVIDER_CONTRACT_VERSION,
    OBJECTIVE_AGENT_PROVIDER_KIND_DETERMINISTIC,
    ObjectiveAgentHumanQuestion,
    ObjectiveAgentLeafRequestDraft,
    ObjectiveAgentProviderRequest,
    ObjectiveAgentProviderResponse,
    ObjectiveAgentSelfCheck,
    ObjectiveAgentStructuredResult,
    build_failed_provider_response,
    build_objective_agent_structured_result,
    build_provider_response_from_structured_result,
    validate_objective_agent_provider_request,
    validate_objective_agent_provider_response,
)


# ============================================================
# PROJECT CRANKSHAFT V5.17.3
# DETERMINISTIC OBJECTIVEAGENT PROVIDER ADAPTER HARNESS
# ============================================================
#
# Purpose:
# - Add the first provider runtime harness around the V5.17.1 contract.
# - Execute provider-neutral ObjectiveAgentProviderRequest objects through a
#   deterministic adapter.
# - Return validated ObjectiveAgentProviderResponse objects.
# - Prove adapter routing/normalization before Ollama or any live provider.
#
# Boundary:
# - Deterministic provider adapter only.
# - No live AI/provider calls.
# - No network calls.
# - No UI changes.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No leaf task execution.
# - No parent/root synthesis generation.
# - No old parent_synthesis.py / upward_synthesis.py attachment.
# - No autonomous traversal.
# - No Judgment routing/control.


OBJECTIVE_AGENT_PROVIDER_RUNTIME_VERSION = (
    "v5_17_3_deterministic_objective_agent_provider_adapter_harness"
)

OBJECTIVE_AGENT_DETERMINISTIC_PROVIDER_ADAPTER_NAME = (
    "v5_17_3_deterministic_provider_adapter"
)

OBJECTIVE_AGENT_DETERMINISTIC_MODE_ARTIFACT = "artifact"
OBJECTIVE_AGENT_DETERMINISTIC_MODE_LEAF = "leaf"
OBJECTIVE_AGENT_DETERMINISTIC_MODE_QUESTION = "question"
OBJECTIVE_AGENT_DETERMINISTIC_MODE_PACKET = "packet"


@dataclass(frozen=True)
class ObjectiveAgentProviderExecutionResult:
    version: str
    executed: bool

    request_id: str
    provider_kind: str
    provider_name: str
    model_name: str

    adapter_name: str = OBJECTIVE_AGENT_DETERMINISTIC_PROVIDER_ADAPTER_NAME

    response: Optional[ObjectiveAgentProviderResponse] = None

    decision_type: str = ""
    next_recommended_action: str = ""
    succeeded: bool = False

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)

        if self.response is not None:
            payload["response"] = self.response.to_dict()

        return payload


ObjectiveAgentProviderAdapter = Callable[
    [ObjectiveAgentProviderRequest],
    ObjectiveAgentProviderResponse,
]


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _context_value(request: ObjectiveAgentProviderRequest, key: str, fallback: Any = "") -> Any:
    context = request.context_payload or {}
    return context.get(key, fallback)


def _selected_node_label(request: ObjectiveAgentProviderRequest) -> str:
    return (
        _clean_text(request.objective_node_label)
        or _clean_text(_context_value(request, "objective_node_label", ""))
        or "ObjectiveAgent"
    )


def _assignment(request: ObjectiveAgentProviderRequest) -> str:
    return _clean_text(_context_value(request, "assignment", "")) or "No assignment provided."


def _allowed(request: ObjectiveAgentProviderRequest, decision_type: str) -> bool:
    if not request.allowed_decision_types:
        return True

    return decision_type in request.allowed_decision_types


def _deterministic_mode_from_request(request: ObjectiveAgentProviderRequest) -> str:
    note = (
        request.request_note
        + " "
        + request.user_prompt
        + " "
        + str(request.context_payload)
    ).lower()

    if "leaf" in note and _allowed(request, OBJECTIVE_AGENT_DECISION_REQUEST_LEAF_TASK):
        return OBJECTIVE_AGENT_DETERMINISTIC_MODE_LEAF

    if (
        "question" in note
        or "ask human" in note
        or "ask operator" in note
    ) and _allowed(request, OBJECTIVE_AGENT_DECISION_ASK_HUMAN):
        return OBJECTIVE_AGENT_DETERMINISTIC_MODE_QUESTION

    if (
        "packet" in note
        or "packetize" in note
    ) and _allowed(request, OBJECTIVE_AGENT_DECISION_PACKETIZE_UPWARD):
        return OBJECTIVE_AGENT_DETERMINISTIC_MODE_PACKET

    if _allowed(request, OBJECTIVE_AGENT_DECISION_PRODUCE_LOCAL_ARTIFACT):
        return OBJECTIVE_AGENT_DETERMINISTIC_MODE_ARTIFACT

    if _allowed(request, OBJECTIVE_AGENT_DECISION_REQUEST_LEAF_TASK):
        return OBJECTIVE_AGENT_DETERMINISTIC_MODE_LEAF

    if _allowed(request, OBJECTIVE_AGENT_DECISION_ASK_HUMAN):
        return OBJECTIVE_AGENT_DETERMINISTIC_MODE_QUESTION

    if _allowed(request, OBJECTIVE_AGENT_DECISION_PACKETIZE_UPWARD):
        return OBJECTIVE_AGENT_DETERMINISTIC_MODE_PACKET

    return OBJECTIVE_AGENT_DETERMINISTIC_MODE_ARTIFACT


def build_deterministic_structured_result_for_request(
    request: ObjectiveAgentProviderRequest,
) -> ObjectiveAgentStructuredResult:
    """
    Build a deterministic structured result from the provider request.

    This simulates provider behavior while preserving the exact V5.17 provider
    contract. It is intentionally simple, inspectable, and local.
    """

    label = _selected_node_label(request)
    assignment = _assignment(request)
    mode = _deterministic_mode_from_request(request)

    if mode == OBJECTIVE_AGENT_DETERMINISTIC_MODE_LEAF:
        leaf_request = ObjectiveAgentLeafRequestDraft(
            label=f"Clarify focused work for {label}",
            instruction=(
                f"Create a focused one-shot support artifact for {label}. "
                f"Use this assignment as the boundary: {assignment}"
            ),
            expected_artifact_type="Focused ObjectiveAgent Support Artifact",
            reason=(
                "The deterministic provider selected a leaf request because "
                "the context indicates focused subwork would help."
            ),
            priority="normal",
            must_be_direct_agent_owned=True,
        )

        return build_objective_agent_structured_result(
            decision_type=OBJECTIVE_AGENT_DECISION_REQUEST_LEAF_TASK,
            leaf_requests=[leaf_request],
            confidence=0.72,
            next_recommended_action=OBJECTIVE_AGENT_NEXT_ACTION_CREATE_LEAF,
            packet_ready_summary="",
            notes_for_parent=(
                f"{label} is requesting a direct leaf task before reporting upward."
            ),
            raw_model_text="deterministic leaf request result",
            metadata={
                "provider_runtime_version": OBJECTIVE_AGENT_PROVIDER_RUNTIME_VERSION,
                "deterministic_mode": mode,
            },
            self_check=ObjectiveAgentSelfCheck(
                matches_assignment=True,
                respects_parent_objective=True,
                sufficient_for_next_step=False,
                confidence=0.72,
                drift_risk="low",
                sibling_conflict_risk="unknown",
                missing_information=["Focused support artifact not yet produced."],
                recommended_revision="Create and consume the requested direct leaf.",
                self_check_note="Leaf request is bounded and direct-agent-owned.",
            ),
        )

    if mode == OBJECTIVE_AGENT_DETERMINISTIC_MODE_QUESTION:
        question = ObjectiveAgentHumanQuestion(
            question=f"What should {label} prioritize before continuing?",
            reason=(
                "The deterministic provider selected a human question because "
                "the request context suggested operator clarification."
            ),
            target_node_id=request.objective_node_id,
            target_node_label=label,
            urgency="normal",
        )

        return build_objective_agent_structured_result(
            decision_type=OBJECTIVE_AGENT_DECISION_ASK_HUMAN,
            questions_for_human=[question],
            confidence=0.58,
            next_recommended_action=OBJECTIVE_AGENT_NEXT_ACTION_ASK_OPERATOR,
            raw_model_text="deterministic human question result",
            metadata={
                "provider_runtime_version": OBJECTIVE_AGENT_PROVIDER_RUNTIME_VERSION,
                "deterministic_mode": mode,
            },
            self_check=ObjectiveAgentSelfCheck(
                matches_assignment=True,
                respects_parent_objective=True,
                sufficient_for_next_step=False,
                confidence=0.58,
                drift_risk="medium",
                sibling_conflict_risk="unknown",
                missing_information=["Operator priority clarification."],
                recommended_revision="Wait for operator answer before proceeding.",
                self_check_note="Question is targeted to the selected ObjectiveAgent.",
            ),
        )

    if mode == OBJECTIVE_AGENT_DETERMINISTIC_MODE_PACKET:
        return build_objective_agent_structured_result(
            decision_type=OBJECTIVE_AGENT_DECISION_PACKETIZE_UPWARD,
            confidence=0.81,
            next_recommended_action=OBJECTIVE_AGENT_NEXT_ACTION_BUILD_PACKET,
            packet_ready_summary=(
                f"{label} has enough local context to prepare an upward packet. "
                f"Assignment boundary: {assignment}"
            ),
            notes_for_parent=(
                f"{label} is ready to report its current state upward."
            ),
            raw_model_text="deterministic packetize result",
            metadata={
                "provider_runtime_version": OBJECTIVE_AGENT_PROVIDER_RUNTIME_VERSION,
                "deterministic_mode": mode,
            },
            self_check=ObjectiveAgentSelfCheck(
                matches_assignment=True,
                respects_parent_objective=True,
                sufficient_for_next_step=True,
                confidence=0.81,
                drift_risk="low",
                sibling_conflict_risk="low",
                self_check_note="Packet-ready summary is present.",
            ),
        )

    artifact_text = (
        f"{label} deterministic provider artifact.\n\n"
        f"Assignment boundary:\n{assignment}\n\n"
        "Behavior note:\n"
        "This is a provider-adapter harness result, not a live model response."
    )

    return build_objective_agent_structured_result(
        decision_type=OBJECTIVE_AGENT_DECISION_PRODUCE_LOCAL_ARTIFACT,
        artifact_title=f"{label} deterministic ObjectiveAgent artifact",
        artifact_summary=(
            f"{label} produced a deterministic structured artifact from "
            "provider-ready chainmail context."
        ),
        artifact_text=artifact_text,
        confidence=0.8,
        next_recommended_action=OBJECTIVE_AGENT_NEXT_ACTION_SAVE_STATE,
        packet_ready_summary=(
            f"{label} has a deterministic local artifact available for future packetization."
        ),
        notes_for_parent=(
            f"{label} completed a local artifact under the current assignment."
        ),
        raw_model_text="deterministic local artifact result",
        metadata={
            "provider_runtime_version": OBJECTIVE_AGENT_PROVIDER_RUNTIME_VERSION,
            "deterministic_mode": mode,
        },
        self_check=ObjectiveAgentSelfCheck(
            matches_assignment=True,
            respects_parent_objective=True,
            sufficient_for_next_step=True,
            confidence=0.8,
            drift_risk="low",
            sibling_conflict_risk="unknown",
            self_check_note=(
                "Deterministic artifact is structured and assignment-bounded."
            ),
        ),
    )


def deterministic_objective_agent_provider_adapter(
    request: ObjectiveAgentProviderRequest,
) -> ObjectiveAgentProviderResponse:
    """
    Deterministic provider adapter.

    It validates the request, checks that the provider profile is deterministic,
    then returns a structured response. No live provider is called.
    """

    request_validation = validate_objective_agent_provider_request(request)

    if not request_validation.is_valid:
        profile = (
            request.provider_profile
            if request is not None
            else None
        )

        if profile is None:
            from objective_agent_provider_contract import (
                build_deterministic_objective_agent_provider_profile,
            )

            profile = build_deterministic_objective_agent_provider_profile()

        return build_failed_provider_response(
            request_id=_clean_text(getattr(request, "request_id", "")),
            provider_profile=profile,
            blocking_flags=list(request_validation.blocking_flags),
            raw_text="",
            metadata={
                "provider_runtime_version": OBJECTIVE_AGENT_PROVIDER_RUNTIME_VERSION,
                "failed_stage": "request_validation",
            },
        )

    if request.provider_profile.provider_kind != OBJECTIVE_AGENT_PROVIDER_KIND_DETERMINISTIC:
        return build_failed_provider_response(
            request_id=request.request_id,
            provider_profile=request.provider_profile,
            blocking_flags=[
                "deterministic_adapter_requires_deterministic_provider_kind"
            ],
            raw_text="",
            metadata={
                "provider_runtime_version": OBJECTIVE_AGENT_PROVIDER_RUNTIME_VERSION,
                "failed_stage": "provider_kind_check",
            },
        )

    structured_result = build_deterministic_structured_result_for_request(request)

    return build_provider_response_from_structured_result(
        request_id=request.request_id,
        provider_profile=request.provider_profile,
        structured_result=structured_result,
        raw_text=structured_result.raw_model_text,
        latency_ms=0,
        input_tokens=0,
        output_tokens=0,
        estimated_cost=0.0,
        metadata={
            "provider_runtime_version": OBJECTIVE_AGENT_PROVIDER_RUNTIME_VERSION,
            "adapter_name": OBJECTIVE_AGENT_DETERMINISTIC_PROVIDER_ADAPTER_NAME,
            "no_live_provider_called": True,
        },
    )


def execute_objective_agent_provider_request(
    *,
    request: ObjectiveAgentProviderRequest,
    adapter: Optional[ObjectiveAgentProviderAdapter] = None,
) -> ObjectiveAgentProviderExecutionResult:
    """
    Execute one provider request through an adapter.

    V5.17.3 defaults to the deterministic local adapter. Future slices can
    pass an Ollama/LangChain/LiteLLM adapter without changing the ObjectiveAgent
    provider contract.
    """

    profile = getattr(request, "provider_profile", None)

    if profile is None:
        from objective_agent_provider_contract import (
            build_deterministic_objective_agent_provider_profile,
        )

        profile = build_deterministic_objective_agent_provider_profile()

    request_id = _clean_text(getattr(request, "request_id", ""))

    request_validation = validate_objective_agent_provider_request(request)

    if not request_validation.is_valid:
        response = build_failed_provider_response(
            request_id=request_id,
            provider_profile=profile,
            blocking_flags=list(request_validation.blocking_flags),
            raw_text="",
            metadata={
                "provider_runtime_version": OBJECTIVE_AGENT_PROVIDER_RUNTIME_VERSION,
                "failed_stage": "execution_request_validation",
            },
        )

        return ObjectiveAgentProviderExecutionResult(
            version=OBJECTIVE_AGENT_PROVIDER_RUNTIME_VERSION,
            executed=False,
            request_id=request_id,
            provider_kind=profile.provider_kind,
            provider_name=profile.provider_name,
            model_name=profile.model_name,
            response=response,
            succeeded=False,
            message="Provider request execution blocked: request validation failed.",
            warning_flags=list(request_validation.warning_flags),
            blocking_flags=list(request_validation.blocking_flags),
        )

    adapter_to_call = adapter or deterministic_objective_agent_provider_adapter

    try:
        response = adapter_to_call(request)
    except Exception as exc:
        response = build_failed_provider_response(
            request_id=request.request_id,
            provider_profile=request.provider_profile,
            blocking_flags=["provider_adapter_exception"],
            raw_text=str(exc),
            metadata={
                "provider_runtime_version": OBJECTIVE_AGENT_PROVIDER_RUNTIME_VERSION,
                "failed_stage": "adapter_exception",
                "exception": str(exc),
            },
        )

    response_validation = validate_objective_agent_provider_response(response)

    structured = response.structured_result

    decision_type = ""
    next_action = ""

    if structured is not None:
        decision_type = structured.decision_type
        next_action = structured.next_recommended_action

    executed = response.succeeded and response_validation.is_valid

    return ObjectiveAgentProviderExecutionResult(
        version=OBJECTIVE_AGENT_PROVIDER_RUNTIME_VERSION,
        executed=executed,
        request_id=request.request_id,
        provider_kind=request.provider_profile.provider_kind,
        provider_name=request.provider_profile.provider_name,
        model_name=request.provider_profile.model_name,
        response=response,
        decision_type=decision_type,
        next_recommended_action=next_action,
        succeeded=response.succeeded,
        message=(
            "Provider request executed through deterministic adapter."
            if executed
            else "Provider request execution failed or returned invalid response."
        ),
        warning_flags=[
            *response.warning_flags,
            *response_validation.warning_flags,
        ],
        blocking_flags=[
            *response.blocking_flags,
            *response_validation.blocking_flags,
        ],
    )


def format_objective_agent_provider_execution_result(
    result: ObjectiveAgentProviderExecutionResult,
) -> str:
    lines = [
        "OBJECTIVE AGENT PROVIDER EXECUTION RESULT",
        "=========================================",
        f"Version: {result.version}",
        f"Executed: {result.executed}",
        f"Succeeded: {result.succeeded}",
        f"Request: {result.request_id}",
        f"Provider kind: {result.provider_kind}",
        f"Provider: {result.provider_name}",
        f"Model: {result.model_name}",
        f"Adapter: {result.adapter_name}",
        f"Decision: {result.decision_type}",
        f"Next action: {result.next_recommended_action}",
    ]

    if result.message:
        lines.extend(["", "Message:", result.message])

    if result.response is not None and result.response.structured_result is not None:
        structured = result.response.structured_result
        lines.extend(
            [
                "",
                "Structured result:",
                f"- Decision: {structured.decision_type}",
                f"- Next action: {structured.next_recommended_action}",
                f"- Confidence: {structured.confidence}",
            ]
        )

        if structured.artifact_summary:
            lines.append(f"- Artifact summary: {structured.artifact_summary}")

        if structured.packet_ready_summary:
            lines.append(f"- Packet-ready summary: {structured.packet_ready_summary}")

        if structured.leaf_requests:
            lines.append(f"- Leaf requests: {len(structured.leaf_requests)}")

        if structured.questions_for_human:
            lines.append(f"- Human questions: {len(structured.questions_for_human)}")

    if result.warning_flags:
        lines.extend(["", "Warnings:"])
        lines.extend(f"- {flag}" for flag in result.warning_flags)

    if result.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in result.blocking_flags)

    return "\n".join(lines).strip()