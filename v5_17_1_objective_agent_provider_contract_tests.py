from __future__ import annotations

import inspect

from objective_agent_provider_contract import (
    ALLOWED_OBJECTIVE_AGENT_PROVIDER_KINDS,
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
    OBJECTIVE_AGENT_PROVIDER_KIND_EXTERNAL_CODE_AGENT,
    OBJECTIVE_AGENT_PROVIDER_KIND_HUGGINGFACE_LOCAL,
    OBJECTIVE_AGENT_PROVIDER_KIND_LANGCHAIN,
    OBJECTIVE_AGENT_PROVIDER_KIND_LITELLM,
    OBJECTIVE_AGENT_PROVIDER_KIND_OLLAMA,
    OBJECTIVE_AGENT_PROVIDER_KIND_OPENAI_COMPATIBLE,
    ObjectiveAgentHumanQuestion,
    ObjectiveAgentLeafRequestDraft,
    ObjectiveAgentProviderRequest,
    ObjectiveAgentSelfCheck,
    build_deterministic_objective_agent_provider_profile,
    build_failed_provider_response,
    build_objective_agent_structured_result,
    build_provider_profile,
    build_provider_response_from_structured_result,
    format_objective_agent_provider_response,
    format_objective_agent_structured_result,
    normalize_objective_agent_decision_type,
    normalize_objective_agent_next_action,
    normalize_objective_agent_provider_kind,
    validate_objective_agent_provider_request,
    validate_objective_agent_provider_response,
    validate_objective_agent_structured_result,
)


# ============================================================
# PROJECT CRANKSHAFT V5.17.1
# OBJECTIVEAGENT PROVIDER / STRUCTURED RESULT CONTRACT TESTS
# ============================================================
#
# Purpose:
# - Prove V5.17 has a provider-neutral ObjectiveAgent behavior contract.
# - Prove provider kinds include deterministic, Ollama, LangChain, LiteLLM,
#   OpenAI-compatible, Hugging Face local, and external code-agent bridges.
# - Prove structured agent decisions validate before any live provider exists.
# - Prove future AI behavior returns structured decisions, not raw text only.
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
# - No autonomous traversal.
# - No Judgment routing/control.


def test_provider_contract_exists() -> None:
    import objective_agent_provider_contract

    source = inspect.getsource(objective_agent_provider_contract)

    assert (
        OBJECTIVE_AGENT_PROVIDER_CONTRACT_VERSION
        == "v5_17_1_objective_agent_provider_structured_result_contract"
    )

    assert "class ObjectiveAgentProviderProfile" in source
    assert "class ObjectiveAgentProviderRequest" in source
    assert "class ObjectiveAgentProviderResponse" in source
    assert "class ObjectiveAgentStructuredResult" in source
    assert "class ObjectiveAgentLeafRequestDraft" in source
    assert "class ObjectiveAgentHumanQuestion" in source
    assert "class ObjectiveAgentSelfCheck" in source

    print("PASS: provider_contract_exists")
    print()


def test_provider_kinds_are_declared_without_binding_agents_to_one_backend() -> None:
    expected = {
        OBJECTIVE_AGENT_PROVIDER_KIND_DETERMINISTIC,
        OBJECTIVE_AGENT_PROVIDER_KIND_OLLAMA,
        OBJECTIVE_AGENT_PROVIDER_KIND_LANGCHAIN,
        OBJECTIVE_AGENT_PROVIDER_KIND_LITELLM,
        OBJECTIVE_AGENT_PROVIDER_KIND_OPENAI_COMPATIBLE,
        OBJECTIVE_AGENT_PROVIDER_KIND_HUGGINGFACE_LOCAL,
        OBJECTIVE_AGENT_PROVIDER_KIND_EXTERNAL_CODE_AGENT,
    }

    assert expected.issubset(ALLOWED_OBJECTIVE_AGENT_PROVIDER_KINDS)

    for provider_kind in expected:
        assert normalize_objective_agent_provider_kind(provider_kind) == provider_kind

    assert normalize_objective_agent_provider_kind("bad_provider") == "unknown"

    print("PASS: provider_kinds_are_declared_without_binding_agents_to_one_backend")
    print()


def test_deterministic_provider_profile_is_local_free_first_contract_harness() -> None:
    profile = build_deterministic_objective_agent_provider_profile()

    assert profile.version == OBJECTIVE_AGENT_PROVIDER_CONTRACT_VERSION
    assert profile.provider_kind == OBJECTIVE_AGENT_PROVIDER_KIND_DETERMINISTIC
    assert profile.supports_structured_output is True
    assert profile.supports_local_execution is True
    assert profile.requires_network is False
    assert profile.may_have_usage_cost is False
    assert "no live model call" in profile.profile_note

    print("PASS: deterministic_provider_profile_is_local_free_first_contract_harness")
    print(profile.to_dict())
    print()


def test_future_provider_profiles_can_be_represented_as_optional_backends() -> None:
    ollama = build_provider_profile(
        provider_kind=OBJECTIVE_AGENT_PROVIDER_KIND_OLLAMA,
        provider_name="local_ollama",
        model_name="qwen_or_llama_local",
        supports_structured_output=False,
        supports_local_execution=True,
        requires_network=False,
        may_have_usage_cost=False,
    )

    langchain = build_provider_profile(
        provider_kind=OBJECTIVE_AGENT_PROVIDER_KIND_LANGCHAIN,
        provider_name="langchain_adapter",
        model_name="wrapped_model",
        supports_structured_output=True,
        supports_tool_calls=True,
        supports_local_execution=True,
        requires_network=False,
        may_have_usage_cost=False,
    )

    litellm = build_provider_profile(
        provider_kind=OBJECTIVE_AGENT_PROVIDER_KIND_LITELLM,
        provider_name="litellm_router",
        model_name="provider/model",
        supports_structured_output=True,
        supports_tool_calls=True,
        supports_local_execution=False,
        requires_network=True,
        may_have_usage_cost=True,
    )

    assert ollama.provider_kind == OBJECTIVE_AGENT_PROVIDER_KIND_OLLAMA
    assert langchain.provider_kind == OBJECTIVE_AGENT_PROVIDER_KIND_LANGCHAIN
    assert litellm.provider_kind == OBJECTIVE_AGENT_PROVIDER_KIND_LITELLM

    assert ollama.may_have_usage_cost is False
    assert langchain.may_have_usage_cost is False
    assert litellm.may_have_usage_cost is True

    print("PASS: future_provider_profiles_can_be_represented_as_optional_backends")
    print()


def test_structured_result_validates_local_artifact_decision() -> None:
    result = build_objective_agent_structured_result(
        decision_type=OBJECTIVE_AGENT_DECISION_PRODUCE_LOCAL_ARTIFACT,
        artifact_title="Protagonist seed",
        artifact_summary="A compact protagonist seed with goal and pressure.",
        artifact_text=(
            "The protagonist wants control over a collapsing situation but is "
            "pressured by a wound that makes trust difficult."
        ),
        confidence=0.82,
        next_recommended_action=OBJECTIVE_AGENT_NEXT_ACTION_SAVE_STATE,
        packet_ready_summary=(
            "Protagonist seed is ready for parent Character System review."
        ),
        self_check=ObjectiveAgentSelfCheck(
            matches_assignment=True,
            respects_parent_objective=True,
            sufficient_for_next_step=True,
            confidence=0.82,
            drift_risk="low",
            sibling_conflict_risk="unknown",
            self_check_note="Output remains within Protagonist assignment.",
        ),
    )

    validation = validate_objective_agent_structured_result(result)

    assert validation.is_valid is True
    assert validation.blocking_flags == []
    assert result.decision_type == OBJECTIVE_AGENT_DECISION_PRODUCE_LOCAL_ARTIFACT
    assert result.next_recommended_action == OBJECTIVE_AGENT_NEXT_ACTION_SAVE_STATE

    print("PASS: structured_result_validates_local_artifact_decision")
    print(format_objective_agent_structured_result(result))
    print()


def test_structured_result_validates_leaf_request_decision() -> None:
    leaf_request = ObjectiveAgentLeafRequestDraft(
        label="Generate wound and goal pairings",
        instruction=(
            "Generate three protagonist wound/goal pairings with one-line "
            "story pressure notes."
        ),
        expected_artifact_type="Wound Goal Pairings",
        reason="The protagonist agent needs focused options before choosing.",
    )

    result = build_objective_agent_structured_result(
        decision_type=OBJECTIVE_AGENT_DECISION_REQUEST_LEAF_TASK,
        leaf_requests=[leaf_request],
        confidence=0.74,
        next_recommended_action=OBJECTIVE_AGENT_NEXT_ACTION_CREATE_LEAF,
        self_check=ObjectiveAgentSelfCheck(
            matches_assignment=True,
            respects_parent_objective=True,
            sufficient_for_next_step=False,
            confidence=0.74,
            drift_risk="low",
            sibling_conflict_risk="low",
            missing_information=["Specific wound/goal pairing options"],
        ),
    )

    validation = validate_objective_agent_structured_result(result)

    assert validation.is_valid is True
    assert result.leaf_requests[0].must_be_direct_agent_owned is True
    assert result.next_recommended_action == OBJECTIVE_AGENT_NEXT_ACTION_CREATE_LEAF

    print("PASS: structured_result_validates_leaf_request_decision")
    print(format_objective_agent_structured_result(result))
    print()


def test_structured_result_validates_human_question_decision() -> None:
    question = ObjectiveAgentHumanQuestion(
        question="Should the protagonist arc lean tragic or redemptive?",
        reason="The requested tone affects the whole Character System.",
        target_node_label="Protagonist",
        urgency="normal",
    )

    result = build_objective_agent_structured_result(
        decision_type=OBJECTIVE_AGENT_DECISION_ASK_HUMAN,
        questions_for_human=[question],
        confidence=0.55,
        next_recommended_action=OBJECTIVE_AGENT_NEXT_ACTION_ASK_OPERATOR,
        self_check=ObjectiveAgentSelfCheck(
            matches_assignment=True,
            respects_parent_objective=True,
            sufficient_for_next_step=False,
            confidence=0.55,
            drift_risk="medium",
            sibling_conflict_risk="unknown",
            missing_information=["User's desired protagonist arc tone"],
        ),
    )

    validation = validate_objective_agent_structured_result(result)

    assert validation.is_valid is True
    assert result.questions_for_human[0].question.startswith("Should the protagonist")
    assert result.next_recommended_action == OBJECTIVE_AGENT_NEXT_ACTION_ASK_OPERATOR

    print("PASS: structured_result_validates_human_question_decision")
    print()


def test_packetize_decision_requires_packet_ready_summary() -> None:
    invalid = build_objective_agent_structured_result(
        decision_type=OBJECTIVE_AGENT_DECISION_PACKETIZE_UPWARD,
        confidence=0.9,
        next_recommended_action=OBJECTIVE_AGENT_NEXT_ACTION_BUILD_PACKET,
    )

    invalid_validation = validate_objective_agent_structured_result(invalid)

    assert invalid_validation.is_valid is False
    assert "packetize_missing_packet_ready_summary" in invalid_validation.blocking_flags

    valid = build_objective_agent_structured_result(
        decision_type=OBJECTIVE_AGENT_DECISION_PACKETIZE_UPWARD,
        packet_ready_summary="Protagonist has enough local state to report upward.",
        confidence=0.9,
        next_recommended_action=OBJECTIVE_AGENT_NEXT_ACTION_BUILD_PACKET,
    )

    valid_validation = validate_objective_agent_structured_result(valid)

    assert valid_validation.is_valid is True

    print("PASS: packetize_decision_requires_packet_ready_summary")
    print()


def test_provider_request_and_response_validate() -> None:
    profile = build_deterministic_objective_agent_provider_profile()

    request = ObjectiveAgentProviderRequest(
        version=OBJECTIVE_AGENT_PROVIDER_CONTRACT_VERSION,
        request_id="provider_request_v5_17_1_protagonist",
        agent_id="agent_protagonist_v5_17_1",
        objective_node_id="objective_node_protagonist",
        objective_node_label="Protagonist",
        provider_profile=profile,
        system_prompt="You are an ObjectiveAgent operating inside Project Crankshaft.",
        user_prompt="Produce a structured decision for the Protagonist node.",
        context_payload={
            "assignment": "Define protagonist goal, pressure, wound, and arc seed.",
            "parent": "Character System",
        },
        allowed_decision_types=[
            OBJECTIVE_AGENT_DECISION_PRODUCE_LOCAL_ARTIFACT,
            OBJECTIVE_AGENT_DECISION_REQUEST_LEAF_TASK,
            OBJECTIVE_AGENT_DECISION_ASK_HUMAN,
        ],
        max_calls=1,
        max_steps=1,
    )

    request_validation = validate_objective_agent_provider_request(request)

    assert request_validation.is_valid is True

    structured = build_objective_agent_structured_result(
        decision_type=OBJECTIVE_AGENT_DECISION_PRODUCE_LOCAL_ARTIFACT,
        artifact_title="Protagonist seed",
        artifact_summary="A compact protagonist seed.",
        artifact_text="A useful protagonist seed artifact.",
        confidence=0.8,
        next_recommended_action=OBJECTIVE_AGENT_NEXT_ACTION_SAVE_STATE,
        self_check=ObjectiveAgentSelfCheck(
            matches_assignment=True,
            respects_parent_objective=True,
            sufficient_for_next_step=True,
            confidence=0.8,
            drift_risk="low",
            sibling_conflict_risk="low",
        ),
    )

    response = build_provider_response_from_structured_result(
        request_id=request.request_id,
        provider_profile=profile,
        structured_result=structured,
        raw_text="deterministic structured response",
        latency_ms=12,
        input_tokens=100,
        output_tokens=80,
        estimated_cost=0.0,
    )

    response_validation = validate_objective_agent_provider_response(response)

    assert response.succeeded is True
    assert response_validation.is_valid is True
    assert response.provider_profile.provider_kind == (
        OBJECTIVE_AGENT_PROVIDER_KIND_DETERMINISTIC
    )

    print("PASS: provider_request_and_response_validate")
    print(format_objective_agent_provider_response(response))
    print()


def test_failed_provider_response_is_representable_without_structured_result() -> None:
    profile = build_deterministic_objective_agent_provider_profile()

    response = build_failed_provider_response(
        request_id="failed_request_v5_17_1",
        provider_profile=profile,
        blocking_flags=["provider_timeout"],
        raw_text="",
    )

    validation = validate_objective_agent_provider_response(response)

    assert response.succeeded is False
    assert response.structured_result is None
    assert "provider_timeout" in response.blocking_flags
    assert validation.is_valid is True

    print("PASS: failed_provider_response_is_representable_without_structured_result")
    print()


def test_normalizers_block_unknown_decisions_and_actions_safely() -> None:
    assert normalize_objective_agent_decision_type("BAD") == "blocked"
    assert normalize_objective_agent_next_action("BAD") == "block"

    result = build_objective_agent_structured_result(
        decision_type="BAD",
        confidence=9.0,
        next_recommended_action="BAD",
        blockers=["Unknown decision was normalized."],
    )

    assert result.decision_type == "blocked"
    assert result.next_recommended_action == "block"
    assert result.confidence == 1.0

    validation = validate_objective_agent_structured_result(result)

    assert validation.is_valid is True

    print("PASS: normalizers_block_unknown_decisions_and_actions_safely")
    print()


def test_v5_17_1_preserves_architecture_boundaries() -> None:
    import objective_agent_provider_contract

    source = inspect.getsource(objective_agent_provider_contract)

    forbidden = [
        "from runtime_task import",
        "import runtime_task",
        "from runtime_topology import",
        "import runtime_topology",
        "RuntimeTask(",
        "RuntimeTopology(",
        "request_ai_decomposition_proposal",
        "request_grounded_node_ai_collaboration_turn",
        "OllamaAIDecompositionClient",
        "tk.",
        "messagebox",
        "attach_parent_synthesis_artifact_to_objective_node(",
        "generate_higher_synthesis_root_draft_from_packet(",
        "build_parent_workstream_synthesis_artifact_from_immediate_sources(",
        "execute_runtime_task",
        "build_runtime_topology_from_cycle",
    ]

    for text in forbidden:
        assert text not in source, text

    print("PASS: v5_17_1_preserves_architecture_boundaries")
    print()


if __name__ == "__main__":
    test_provider_contract_exists()
    test_provider_kinds_are_declared_without_binding_agents_to_one_backend()
    test_deterministic_provider_profile_is_local_free_first_contract_harness()
    test_future_provider_profiles_can_be_represented_as_optional_backends()
    test_structured_result_validates_local_artifact_decision()
    test_structured_result_validates_leaf_request_decision()
    test_structured_result_validates_human_question_decision()
    test_packetize_decision_requires_packet_ready_summary()
    test_provider_request_and_response_validate()
    test_failed_provider_response_is_representable_without_structured_result()
    test_normalizers_block_unknown_decisions_and_actions_safely()
    test_v5_17_1_preserves_architecture_boundaries()

    print("ALL V5.17.1 OBJECTIVEAGENT PROVIDER CONTRACT TESTS PASSED")