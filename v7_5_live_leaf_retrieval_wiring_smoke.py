from __future__ import annotations

from dataclasses import dataclass, field, replace
from typing import Any

import crankshaft_live_agent_handler as live_handler
from crankshaft_agent_output_parser import (
    CRANKSHAFT_AGENT_OUTPUT_PARSE_STATUS_SUCCESS,
)
from crankshaft_live_agent_handler import make_live_leaf_execution_handler
from crankshaft_ollama_config import make_default_ollama_config
from objective_agent_runtime_step import (
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_EXECUTE_LEAF,
)


@dataclass
class FakeStep:
    step_id: str = "v7_5_fake_leaf_step"
    step_type: str = OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_EXECUTE_LEAF
    title: str = "Execute Character Development"
    rationale: str = "The leaf should write character motivation material."
    target_refs: list[Any] = field(default_factory=list)
    source_refs: list[Any] = field(default_factory=list)
    workflow_refs: list[Any] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class FakeProviderBridgeResult:
    status: str
    live_provider_used: bool = True
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)
    provider_result: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "status": self.status,
            "live_provider_used": self.live_provider_used,
            "warning_flags": list(self.warning_flags),
            "blocking_flags": list(self.blocking_flags),
            "provider_result": dict(self.provider_result),
        }


@dataclass
class FakeParsedOutput:
    parse_status: str = CRANKSHAFT_AGENT_OUTPUT_PARSE_STATUS_SUCCESS
    parsed_text: str = "Retrieved context reached the leaf."
    safe_for_backbone_candidate: bool = True
    warning_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "parse_status": self.parse_status,
            "parsed_text": self.parsed_text,
            "safe_for_backbone_candidate": self.safe_for_backbone_candidate,
            "warning_flags": list(self.warning_flags),
        }


def run_smoke() -> None:
    original_call_provider_bridge = live_handler.call_provider_bridge
    original_validate_provider_bridge_result = live_handler.validate_provider_bridge_result
    original_parse_agent_output = live_handler.parse_agent_output
    original_validate_parsed_agent_output = live_handler.validate_parsed_agent_output

    retrieval_calls: list[str] = []

    def fake_retrieval_packet_builder(node: Any) -> dict[str, Any]:
        retrieval_calls.append(getattr(node, "objective_node_id", ""))

        return {
            "v7_5_retrieval_packet": True,
            "query_node_key": getattr(node, "objective_node_id", ""),
            "query_text": f"{getattr(node, 'label', '')} — {getattr(node, 'description', '')}",
            "retrieved_count": 2,
            "retrieved_commitments": [
                {
                    "node_key": "node_theme",
                    "score": 0.55231,
                    "text_snippet": "Theme reasoning about moral agency and responsibility.",
                },
                {
                    "node_key": "node_conflict",
                    "score": 0.49111,
                    "text_snippet": "Conflict reasoning about external pressure and impossible choices.",
                },
            ],
            "self_match_excluded": False,
            "failure": False,
            "failure_message": "",
        }

    def fake_call_provider_bridge(*args, **kwargs) -> FakeProviderBridgeResult:
        prompt = kwargs.get("prompt", "")

        assert "=== RELEVANT PRIOR REASONING (reference only) ===" in prompt
        assert "Theme reasoning about moral agency and responsibility." in prompt
        assert "Conflict reasoning about external pressure and impossible choices." in prompt
        assert "context," in prompt
        assert "not instruction" in prompt
        assert "reconcile contradictions" not in prompt.lower()

        return FakeProviderBridgeResult(
            status=live_handler.CRANKSHAFT_PROVIDER_BRIDGE_STATUS_SUCCESS,
            provider_result={
                "response_text": "LEAF: Retrieved context reached the leaf."
            },
        )

    try:
        live_handler.call_provider_bridge = fake_call_provider_bridge
        live_handler.validate_provider_bridge_result = lambda _result: []
        live_handler.parse_agent_output = lambda **_kwargs: FakeParsedOutput()
        live_handler.validate_parsed_agent_output = lambda _parsed: []

        config = replace(
            make_default_ollama_config(),
            enabled=True,
        )

        handler = make_live_leaf_execution_handler(
            config=config,
            retrieval_packet_builder=fake_retrieval_packet_builder,
        )

        step = FakeStep(
            metadata={
                "leaf_node_id": "node_character",
                "leaf_node_label": "Character Development",
                "leaf_node_description": "Motivation, wound, and moral arc.",
                "parent_node_id": "node_story",
                "parent_node_label": "Story Outline",
                "task_description": "Write the character arc seed.",
                "parent_context": "The parent needs protagonist arc material.",
            }
        )

        result = handler(step)

        assert result.succeeded is True
        assert retrieval_calls == ["node_character"]

        metadata = dict(result.metadata or {})
        prompt_record = dict(metadata.get("prompt_record", {}) or {})
        prompt_metadata = dict(prompt_record.get("metadata", {}) or {})
        retrieval_packet = dict(metadata.get("v7_5_retrieval_packet", {}) or {})

        assert metadata["v7_5_retrieval_packet_present"] is True
        assert metadata["v7_5_retrieval_block_included"] is True
        assert metadata["v7_5_retrieved_count"] == 2
        assert retrieval_packet["query_node_key"] == "node_character"
        assert retrieval_packet["retrieved_count"] == 2
        assert prompt_metadata["v7_5_retrieval_block_included"] is True
        assert prompt_metadata["v7_5_retrieved_count"] == 2

    finally:
        live_handler.call_provider_bridge = original_call_provider_bridge
        live_handler.validate_provider_bridge_result = original_validate_provider_bridge_result
        live_handler.parse_agent_output = original_parse_agent_output
        live_handler.validate_parsed_agent_output = original_validate_parsed_agent_output


if __name__ == "__main__":
    run_smoke()
    print("PASS: v7_5_live_leaf_retrieval_wiring_smoke")