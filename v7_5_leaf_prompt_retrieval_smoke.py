from dataclasses import dataclass

from crankshaft_agent_prompt_builder import build_leaf_execution_prompt


@dataclass
class FakeNode:
    objective_node_id: str
    label: str
    description: str
    depth: int = 2
    parent_objective_node_id: str = ""


def _metadata(prompt_result) -> dict:
    return dict(prompt_result.prompt_record.metadata or {})


def run_smoke() -> None:
    node = FakeNode(
        objective_node_id="node_character",
        label="Character Development",
        description="Develop motivation, wound, and moral arc.",
        depth=2,
        parent_objective_node_id="node_story",
    )
    parent_node = FakeNode(
        objective_node_id="node_story",
        label="Story Outline",
        description="Build the story outline.",
        depth=1,
    )

    retrieval_packet = {
        "v7_5_retrieval_packet": True,
        "query_node_key": "node_character",
        "retrieved_count": 3,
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
            {
                "node_key": "node_world",
                "score": 0.45123,
                "text_snippet": "Worldbuilding reasoning about the setting's ethical constraints.",
            },
        ],
    }

    with_retrieval = build_leaf_execution_prompt(
        node=node,
        parent_node=parent_node,
        task_description="Write the character arc seed.",
        parent_context="The parent needs protagonist arc material.",
        artifact_type="short prose",
        retrieval_packet=retrieval_packet,
    )

    prompt_text = with_retrieval.prompt_text
    metadata = _metadata(with_retrieval)

    assert "=== RELEVANT PRIOR REASONING (reference only) ===" in prompt_text
    assert "=== END PRIOR REASONING ===" in prompt_text
    assert "reference only" in prompt_text
    assert "context," in prompt_text
    assert "not instruction" in prompt_text
    assert "(relevance 0.55)" in prompt_text
    assert "(relevance 0.49)" in prompt_text
    assert "(relevance 0.45)" in prompt_text
    assert "Theme reasoning about moral agency and responsibility." in prompt_text
    assert "Conflict reasoning about external pressure and impossible choices." in prompt_text
    assert "Worldbuilding reasoning about the setting's ethical constraints." in prompt_text
    assert "LEAF: [your complete response to the task above]" in prompt_text

    forbidden_phrases = [
        "make sure your output is consistent",
        "reconcile contradictions",
        "defer to",
        "treat the prior reasoning as constraints",
        "obey the prior reasoning",
    ]

    lowered_prompt = prompt_text.lower()

    for phrase in forbidden_phrases:
        assert phrase not in lowered_prompt

    assert metadata["v7_5_retrieval_packet_supported"] is True
    assert metadata["v7_5_retrieval_block_included"] is True
    assert metadata["v7_5_retrieved_count"] == 3

    without_retrieval = build_leaf_execution_prompt(
        node=node,
        parent_node=parent_node,
        task_description="Write the character arc seed.",
        parent_context="The parent needs protagonist arc material.",
        artifact_type="short prose",
        retrieval_packet=None,
    )

    prompt_without = without_retrieval.prompt_text
    metadata_without = _metadata(without_retrieval)

    assert "=== RELEVANT PRIOR REASONING" not in prompt_without
    assert "=== END PRIOR REASONING ===" not in prompt_without
    assert "LEAF: [your complete response to the task above]" in prompt_without
    assert metadata_without["v7_5_retrieval_packet_supported"] is True
    assert metadata_without["v7_5_retrieval_block_included"] is False
    assert metadata_without["v7_5_retrieved_count"] == 0

    empty_packet = {
        "v7_5_retrieval_packet": True,
        "query_node_key": "node_character",
        "retrieved_count": 0,
        "retrieved_commitments": [],
    }

    with_empty_packet = build_leaf_execution_prompt(
        node=node,
        parent_node=parent_node,
        task_description="Write the character arc seed.",
        parent_context="The parent needs protagonist arc material.",
        retrieval_packet=empty_packet,
    )

    assert "=== RELEVANT PRIOR REASONING" not in with_empty_packet.prompt_text
    assert _metadata(with_empty_packet)["v7_5_retrieval_block_included"] is False
    assert _metadata(with_empty_packet)["v7_5_retrieved_count"] == 0


if __name__ == "__main__":
    run_smoke()
    print("PASS: v7_5_leaf_prompt_retrieval_smoke")