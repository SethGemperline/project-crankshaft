from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from objective_agent_runtime_scanner import _scan_execute_leaf_candidate
from crankshaft_live_agent_handler import _infer_leaf_node_from_step
from crankshaft_ui import _build_v7_5_retrieval_packet_from_store


@dataclass
class FakeNode:
    objective_node_id: str
    label: str
    description: str = ""
    parent_objective_node_id: str = ""
    depth: int = 1
    child_objective_node_ids: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class FakeTree:
    root_objective_node_id: str
    nodes_by_id: dict[str, Any]


@dataclass
class FakeWorkflow:
    source_node_id: str = "node_character"
    source_node_label: str = "SHOULD_NOT_BE_GENERIC"
    parent_source_node_id: str = "node_story"
    parent_source_node_label: str = "Story Outline"
    parent_question_text: str = "Build character-domain material."
    accepted_proposal_text: str = "Create a focused character-development artifact."
    expected_artifact_type: str = "reasoning"


class FakeTrunkStore:
    def __init__(self) -> None:
        self.last_query_vector = None
        self.last_top_k = None

    def search_by_vector(self, query_vector, top_k=5):
        self.last_query_vector = list(query_vector)
        self.last_top_k = top_k
        return []


def fake_embed_text(text: str) -> list[float]:
    assert "CHARACTER_DEVELOPMENT" in text
    assert "Develop protagonist motivation, wound, agency, and moral arc." in text
    assert "Story Outline" in text
    assert "Execute pending leaf task" not in text

    return [0.0] * 768


def run_smoke() -> None:
    story_node = FakeNode(
        objective_node_id="node_story",
        label="Story Outline",
        description="Owns the full story outline.",
        depth=0,
    )
    character_node = FakeNode(
        objective_node_id="node_character",
        label="CHARACTER_DEVELOPMENT",
        description="Develop protagonist motivation, wound, agency, and moral arc.",
        parent_objective_node_id="node_story",
        depth=1,
        metadata={
            "organic_growth_enabled": True,
        },
    )
    tree = FakeTree(
        root_objective_node_id="seed_node",
        nodes_by_id={
            "node_story": story_node,
            "node_character": character_node,
        },
    )
    workflow = FakeWorkflow()

    step = _scan_execute_leaf_candidate(
        scan_id="v7_6_scan",
        pending_leaf_task_ids=["leaf_task_character_1"],
        leaf_execution_result=None,
        workflow=workflow,
        objective_tree=tree,
        warning_flags=[],
    )

    assert step is not None
    assert step.title == "Execute pending leaf task"

    metadata = dict(step.metadata or {})

    assert metadata["leaf_node_id"] == "node_character"
    assert metadata["leaf_node_label"] == "CHARACTER_DEVELOPMENT"
    assert (
        metadata["leaf_node_description"]
        == "Develop protagonist motivation, wound, agency, and moral arc."
    )
    assert metadata["parent_node_id"] == "node_story"
    assert metadata["parent_node_label"] == "Story Outline"
    assert metadata["v7_6_leaf_objective_metadata_injected"] is True

    inferred_leaf_node = _infer_leaf_node_from_step(step)

    assert inferred_leaf_node.objective_node_id == "node_character"
    assert inferred_leaf_node.label == "CHARACTER_DEVELOPMENT"
    assert (
        inferred_leaf_node.description
        == "Develop protagonist motivation, wound, agency, and moral arc."
    )
    assert inferred_leaf_node.parent_objective_node_id == "node_story"
    assert inferred_leaf_node.metadata["parent_node_label"] == "Story Outline"

    fake_store = FakeTrunkStore()

    packet = _build_v7_5_retrieval_packet_from_store(
        trunk_store=fake_store,
        node=inferred_leaf_node,
        embed_callable=fake_embed_text,
    )

    assert packet["query_node_key"] == "node_character"
    assert "CHARACTER_DEVELOPMENT" in packet["query_text"]
    assert "Develop protagonist motivation, wound, agency, and moral arc." in packet["query_text"]
    assert "Story Outline" in packet["query_text"]
    assert "Execute pending leaf task" not in packet["query_text"]
    assert packet["retrieved_count"] == 0
    assert packet["failure"] is False
    assert fake_store.last_top_k == 4


if __name__ == "__main__":
    run_smoke()
    print("PASS: v7_6_retrieval_query_quality_smoke")