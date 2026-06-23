from __future__ import annotations

import inspect

from objective_agent_chainmail_context import (
    build_objective_agent_chainmail_context,
    build_objective_agent_provider_request_from_chainmail_context,
)
from objective_agent_leaf_runtime import (
    build_name_options_leaf_delegation_request,
    delegate_execute_and_consume_leaf_for_agent,
)
from objective_agent_leaf_task import make_objective_agent_leaf_task_registry
from objective_agent_provider_contract import (
    OBJECTIVE_AGENT_DECISION_ASK_HUMAN,
    OBJECTIVE_AGENT_DECISION_PACKETIZE_UPWARD,
    OBJECTIVE_AGENT_DECISION_PRODUCE_LOCAL_ARTIFACT,
    OBJECTIVE_AGENT_DECISION_REQUEST_LEAF_TASK,
    OBJECTIVE_AGENT_NEXT_ACTION_ASK_OPERATOR,
    OBJECTIVE_AGENT_NEXT_ACTION_BUILD_PACKET,
    OBJECTIVE_AGENT_NEXT_ACTION_CREATE_LEAF,
    OBJECTIVE_AGENT_NEXT_ACTION_SAVE_STATE,
    OBJECTIVE_AGENT_PROVIDER_KIND_OLLAMA,
    build_provider_profile,
    validate_objective_agent_provider_response,
)
from objective_agent_provider_runtime import (
    OBJECTIVE_AGENT_DETERMINISTIC_PROVIDER_ADAPTER_NAME,
    OBJECTIVE_AGENT_PROVIDER_RUNTIME_VERSION,
    build_deterministic_structured_result_for_request,
    deterministic_objective_agent_provider_adapter,
    execute_objective_agent_provider_request,
    format_objective_agent_provider_execution_result,
)
from objective_agent_registry import make_objective_agent_registry
from objective_tree_demo_templates import build_default_novel_objective_tree_static

# ============================================================
# PROJECT CRANKSHAFT V5.17.3
# DETERMINISTIC PROVIDER ADAPTER HARNESS TESTS
# ============================================================
#
# Purpose:
# - Prove V5.17 provider requests can execute through a deterministic adapter.
# - Prove adapter output is structured and validated.
# - Prove provider runtime can fail safely before live Ollama/provider calls.
# - Prove future non-deterministic provider profiles can be represented but are
#   not executed by the deterministic adapter.
#
# Boundary:
# - Deterministic provider adapter only.
# - No live AI/provider calls.
# - No network calls.
# - No UI changes.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No leaf task execution in this module.
# - No parent/root synthesis generation.
# - No autonomous traversal.
# - No Judgment routing/control.


def find_node_by_label(tree, label: str):
    matches = [
        node
        for node in tree.nodes_by_id.values()
        if node.label == label
    ]

    assert matches, f"Missing node label: {label}"
    return matches[0]


def build_protagonist_provider_request(*, allowed_decision_types=None, request_note=""):
    tree = build_default_novel_objective_tree_static()
    protagonist = find_node_by_label(tree, "Protagonist")

    agent_registry = make_objective_agent_registry()
    leaf_registry = make_objective_agent_leaf_task_registry()

    leaf_request = build_name_options_leaf_delegation_request(
        objective_node_id=protagonist.objective_node_id,
        requested_by="v5_17_3_test",
    )

    agent_registry, leaf_registry, delegation_result = (
        delegate_execute_and_consume_leaf_for_agent(
            tree=tree,
            agent_registry=agent_registry,
            leaf_registry=leaf_registry,
            request=leaf_request,
            created_at="2026-06-05T02:20:00+00:00",
            executed_at="2026-06-05T02:21:00+00:00",
            consumed_at="2026-06-05T02:22:00+00:00",
        )
    )

    assert delegation_result.delegated is True

    agent_registry, context_result = build_objective_agent_chainmail_context(
        tree=tree,
        registry=agent_registry,
        objective_node_id=protagonist.objective_node_id,
        allowed_decision_types=allowed_decision_types,
        created_at="2026-06-05T02:23:00+00:00",
        bound_at="2026-06-05T02:24:00+00:00",
    )

    assert context_result.built is True
    assert context_result.context is not None

    request = build_objective_agent_provider_request_from_chainmail_context(
        context=context_result.context,
        request_id="v5_17_3_provider_request_protagonist",
        max_calls=1,
        max_steps=1,
        max_tokens=2000,
        temperature=0.2,
    )

    if request_note:
        from dataclasses import replace

        request = replace(request, request_note=request_note)

    return request


def test_provider_runtime_contract_exists() -> None:
    import objective_agent_provider_runtime

    source = inspect.getsource(objective_agent_provider_runtime)

    assert (
        OBJECTIVE_AGENT_PROVIDER_RUNTIME_VERSION
        == "v5_17_3_deterministic_objective_agent_provider_adapter_harness"
    )
    assert "def build_deterministic_structured_result_for_request" in source
    assert "def deterministic_objective_agent_provider_adapter" in source
    assert "def execute_objective_agent_provider_request" in source
    assert "class ObjectiveAgentProviderExecutionResult" in source

    print("PASS: provider_runtime_contract_exists")
    print()


def test_deterministic_adapter_produces_local_artifact_result() -> None:
    request = build_protagonist_provider_request(
        allowed_decision_types=[OBJECTIVE_AGENT_DECISION_PRODUCE_LOCAL_ARTIFACT],
    )

    result = build_deterministic_structured_result_for_request(request)

    assert result.decision_type == OBJECTIVE_AGENT_DECISION_PRODUCE_LOCAL_ARTIFACT
    assert result.next_recommended_action == OBJECTIVE_AGENT_NEXT_ACTION_SAVE_STATE
    assert result.artifact_title
    assert result.artifact_summary
    assert result.artifact_text
    assert result.self_check is not None
    assert result.self_check.matches_assignment is True
    assert result.metadata["deterministic_mode"] == "artifact"

    print("PASS: deterministic_adapter_produces_local_artifact_result")
    print()


def test_execute_provider_request_returns_valid_response() -> None:
    request = build_protagonist_provider_request(
        allowed_decision_types=[OBJECTIVE_AGENT_DECISION_PRODUCE_LOCAL_ARTIFACT],
    )

    execution = execute_objective_agent_provider_request(request=request)

    assert execution.executed is True
    assert execution.succeeded is True
    assert execution.version == OBJECTIVE_AGENT_PROVIDER_RUNTIME_VERSION
    assert execution.adapter_name == OBJECTIVE_AGENT_DETERMINISTIC_PROVIDER_ADAPTER_NAME
    assert execution.decision_type == OBJECTIVE_AGENT_DECISION_PRODUCE_LOCAL_ARTIFACT
    assert execution.next_recommended_action == OBJECTIVE_AGENT_NEXT_ACTION_SAVE_STATE
    assert execution.response is not None

    response_validation = validate_objective_agent_provider_response(
        execution.response
    )

    assert response_validation.is_valid is True
    assert execution.response.metadata["no_live_provider_called"] is True
    assert execution.response.estimated_cost == 0.0

    print("PASS: execute_provider_request_returns_valid_response")
    print(format_objective_agent_provider_execution_result(execution))
    print()


def test_deterministic_adapter_can_return_leaf_request_decision() -> None:
    request = build_protagonist_provider_request(
        allowed_decision_types=[OBJECTIVE_AGENT_DECISION_REQUEST_LEAF_TASK],
        request_note="Please test leaf behavior.",
    )

    execution = execute_objective_agent_provider_request(request=request)

    assert execution.executed is True
    assert execution.decision_type == OBJECTIVE_AGENT_DECISION_REQUEST_LEAF_TASK
    assert execution.next_recommended_action == OBJECTIVE_AGENT_NEXT_ACTION_CREATE_LEAF
    assert execution.response is not None
    assert execution.response.structured_result is not None
    assert len(execution.response.structured_result.leaf_requests) == 1

    leaf = execution.response.structured_result.leaf_requests[0]

    assert leaf.must_be_direct_agent_owned is True
    assert leaf.label

    print("PASS: deterministic_adapter_can_return_leaf_request_decision")
    print()


def test_deterministic_adapter_can_return_human_question_decision() -> None:
    request = build_protagonist_provider_request(
        allowed_decision_types=[OBJECTIVE_AGENT_DECISION_ASK_HUMAN],
        request_note="Please ask human question behavior.",
    )

    execution = execute_objective_agent_provider_request(request=request)

    assert execution.executed is True
    assert execution.decision_type == OBJECTIVE_AGENT_DECISION_ASK_HUMAN
    assert execution.next_recommended_action == OBJECTIVE_AGENT_NEXT_ACTION_ASK_OPERATOR
    assert execution.response is not None
    assert execution.response.structured_result is not None
    assert len(execution.response.structured_result.questions_for_human) == 1

    question = execution.response.structured_result.questions_for_human[0]

    assert question.question
    assert question.target_node_label == "Protagonist"

    print("PASS: deterministic_adapter_can_return_human_question_decision")
    print()


def test_deterministic_adapter_can_return_packetize_decision() -> None:
    request = build_protagonist_provider_request(
        allowed_decision_types=[OBJECTIVE_AGENT_DECISION_PACKETIZE_UPWARD],
        request_note="Please packetize upward.",
    )

    execution = execute_objective_agent_provider_request(request=request)

    assert execution.executed is True
    assert execution.decision_type == OBJECTIVE_AGENT_DECISION_PACKETIZE_UPWARD
    assert execution.next_recommended_action == OBJECTIVE_AGENT_NEXT_ACTION_BUILD_PACKET
    assert execution.response is not None
    assert execution.response.structured_result is not None
    assert execution.response.structured_result.packet_ready_summary

    print("PASS: deterministic_adapter_can_return_packetize_decision")
    print()


def test_deterministic_adapter_blocks_non_deterministic_provider_profile() -> None:
    request = build_protagonist_provider_request(
        allowed_decision_types=[OBJECTIVE_AGENT_DECISION_PRODUCE_LOCAL_ARTIFACT],
    )

    ollama_profile = build_provider_profile(
        provider_kind=OBJECTIVE_AGENT_PROVIDER_KIND_OLLAMA,
        provider_name="local_ollama_future_adapter",
        model_name="qwen_or_llama_local",
        supports_local_execution=True,
        requires_network=False,
        may_have_usage_cost=False,
    )

    from dataclasses import replace

    request = replace(request, provider_profile=ollama_profile)

    response = deterministic_objective_agent_provider_adapter(request)

    assert response.succeeded is False
    assert "deterministic_adapter_requires_deterministic_provider_kind" in (
        response.blocking_flags
    )

    print("PASS: deterministic_adapter_blocks_non_deterministic_provider_profile")
    print()


def test_execute_provider_request_blocks_invalid_request() -> None:
    request = build_protagonist_provider_request(
        allowed_decision_types=[OBJECTIVE_AGENT_DECISION_PRODUCE_LOCAL_ARTIFACT],
    )

    from dataclasses import replace

    invalid = replace(request, system_prompt="")

    execution = execute_objective_agent_provider_request(request=invalid)

    assert execution.executed is False
    assert execution.succeeded is False
    assert "missing_system_prompt" in execution.blocking_flags
    assert execution.response is not None
    assert execution.response.succeeded is False

    print("PASS: execute_provider_request_blocks_invalid_request")
    print()


def test_execute_provider_request_catches_adapter_exception() -> None:
    request = build_protagonist_provider_request(
        allowed_decision_types=[OBJECTIVE_AGENT_DECISION_PRODUCE_LOCAL_ARTIFACT],
    )

    def bad_adapter(_request):
        raise RuntimeError("simulated adapter failure")

    execution = execute_objective_agent_provider_request(
        request=request,
        adapter=bad_adapter,
    )

    assert execution.executed is False
    assert execution.succeeded is False
    assert "provider_adapter_exception" in execution.blocking_flags
    assert execution.response is not None
    assert "simulated adapter failure" in execution.response.raw_text

    print("PASS: execute_provider_request_catches_adapter_exception")
    print()


def test_v5_17_3_preserves_architecture_boundaries() -> None:
    import objective_agent_provider_runtime

    source = inspect.getsource(objective_agent_provider_runtime)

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
        "requests.",
        "urllib",
        "httpx",
        "aiohttp",
    ]

    for text in forbidden:
        assert text not in source, text

    print("PASS: v5_17_3_preserves_architecture_boundaries")
    print()


if __name__ == "__main__":
    test_provider_runtime_contract_exists()
    test_deterministic_adapter_produces_local_artifact_result()
    test_execute_provider_request_returns_valid_response()
    test_deterministic_adapter_can_return_leaf_request_decision()
    test_deterministic_adapter_can_return_human_question_decision()
    test_deterministic_adapter_can_return_packetize_decision()
    test_deterministic_adapter_blocks_non_deterministic_provider_profile()
    test_execute_provider_request_blocks_invalid_request()
    test_execute_provider_request_catches_adapter_exception()
    test_v5_17_3_preserves_architecture_boundaries()

    print("ALL V5.17.3 DETERMINISTIC PROVIDER ADAPTER HARNESS TESTS PASSED")