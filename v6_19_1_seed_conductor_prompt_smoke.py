from dataclasses import dataclass, field

from crankshaft_agent_prompt_builder import build_seed_conductor_prompt


@dataclass
class MockNode:
    objective_node_id: str
    label: str
    description: str = ""
    depth: int = 0
    parent_objective_node_id: str = ""
    child_objective_node_ids: list[str] = field(default_factory=list)


def test_v6_19_seed_conductor_prompt_builds():
    seed_node = MockNode(
        objective_node_id="seed",
        label="Seed",
        description="Central growth conductor",
        depth=0,
    )
    story_outline_node = MockNode(
        objective_node_id="story_outline",
        label="Story Outline",
        description="Build a novel outline",
        depth=1,
        parent_objective_node_id="seed",
    )
    child_nodes = [
        MockNode(
            objective_node_id="narrative_structure",
            label="NARRATIVE_STRUCTURE",
            description="Plot structure",
            depth=2,
            parent_objective_node_id="story_outline",
        ),
        MockNode(
            objective_node_id="character_development",
            label="CHARACTER_DEVELOPMENT",
            description="Character arcs",
            depth=2,
            parent_objective_node_id="story_outline",
            child_objective_node_ids=["existing_child"],
        ),
    ]
    child_contribution_index = [
        {
            "v5_73_child_contribution": True,
            "contributing_child_node_id": "narrative_structure",
            "contributing_child_label": "NARRATIVE_STRUCTURE",
            "summary": "The branch has contributed a structural plot summary.",
        }
    ]

    result = build_seed_conductor_prompt(
        seed_node=seed_node,
        story_outline_node=story_outline_node,
        child_nodes=child_nodes,
        child_contribution_index=child_contribution_index,
        seed_check_count=1,
        artifact_type="novel outline",
    )

    assert result.blocking_flags == []
    assert result.built is True
    assert "/no_think" in result.prompt_text
    assert "SEED_GROWTH:" in result.prompt_text
    assert "NARRATIVE_STRUCTURE" in result.prompt_text
    assert "has_children: no" in result.prompt_text
    assert result.prompt_record.metadata["v6_19_seed_conductor_prompt"] is True
    assert result.prompt_record.metadata["v6_19_structure_only"] is True
    assert result.prompt_record.metadata["v6_19_seed_check_count"] == 1


def test_v6_19_seed_conductor_prompt_blocks_missing_inputs():
    result = build_seed_conductor_prompt(
        seed_node=None,
        story_outline_node=None,
        child_nodes=[],
        child_contribution_index=[],
    )

    assert result.built is False
    assert "missing_seed_node" in result.blocking_flags
    assert "missing_story_outline_node" in result.blocking_flags
    assert "missing_story_outline_child_nodes" in result.blocking_flags


if __name__ == "__main__":
    test_v6_19_seed_conductor_prompt_builds()
    print("PASS: test_v6_19_seed_conductor_prompt_builds")

    test_v6_19_seed_conductor_prompt_blocks_missing_inputs()
    print("PASS: test_v6_19_seed_conductor_prompt_blocks_missing_inputs")