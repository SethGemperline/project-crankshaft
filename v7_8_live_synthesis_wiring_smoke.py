from __future__ import annotations

from dataclasses import dataclass

from crankshaft_live_handler_registry import make_crankshaft_live_handler_registry
from objective_agent_runtime_handler_registry import validate_runtime_handler_registry
from objective_agent_runtime_step import OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_UPHILL


@dataclass(frozen=True)
class FakeLiveConfig:
    enabled: bool = True


def fake_leaf_retrieval_packet_builder(node):
    return {
        "v7_5_retrieval_packet": True,
        "retrieved_count": 0,
        "retrieved_commitments": [],
    }


def fake_synthesis_retrieval_packet_builder(node, tree):
    return {
        "v7_8_synthesis_packet": True,
        "query_node_key": getattr(node, "objective_node_id", ""),
        "scope_node_keys": [],
        "children_commitments": [],
        "sibling_commitments": [],
        "children_count": 0,
        "siblings_count": 0,
        "commitment_count": 0,
        "failure": False,
    }


def run_smoke() -> None:
    registry = make_crankshaft_live_handler_registry(
        config=FakeLiveConfig(enabled=True),
        leaf_retrieval_packet_builder=fake_leaf_retrieval_packet_builder,
        synthesis_retrieval_packet_builder=fake_synthesis_retrieval_packet_builder,
    )

    blockers = validate_runtime_handler_registry(registry)
    assert blockers == []

    registration = registry.registrations_by_step_type[
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_UPHILL
    ]
    metadata = dict(getattr(registration, "metadata", {}) or {})

    assert metadata["v5_45_live_handler_registry"] is True
    assert metadata["live_provider_enabled"] is True
    assert metadata["provider_call_deferred_until_step_execution"] is True
    assert metadata["v7_8_synthesis_retrieval_packet_builder_present"] is True


if __name__ == "__main__":
    run_smoke()
    print("PASS: v7_8_live_synthesis_wiring_smoke")