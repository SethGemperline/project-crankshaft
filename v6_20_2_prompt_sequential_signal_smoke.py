from dataclasses import dataclass

from crankshaft_agent_prompt_builder import build_child_proposal_prompt


@dataclass
class MockNode:
    objective_node_id: str
    label: str
    description: str = ""
    parent_objective_node_id: str = ""
    depth: int = 1


def _children():
    return [
        MockNode(
            objective_node_id="child_a",
            label="NARRATIVE_STRUCTURE",
            description="Define the plot structure.",
            parent_objective_node_id="story_outline",
            depth=2,
        ),
        MockNode(
            objective_node_id="child_b",
            label="CHARACTER_DEVELOPMENT",
            description="Develop characters and arcs.",
            parent_objective_node_id="story_outline",
            depth=2,
        ),
        MockNode(
            objective_node_id="child_c",
            label="SETTING_AND_WORLD_BUILDING",
            description="Develop setting and world rules.",
            parent_objective_node_id="story_outline",
            depth=2,
        ),
    ]


def _contribution(child_id: str, child_label: str, cycle: int) -> dict:
    return {
        "v5_73_child_contribution": True,
        "parent_node_id": "story_outline",
        "parent_node_label": "Story Outline",
        "contributing_child_node_id": child_id,
        "contributing_child_label": child_label,
        "contribution_cycle": cycle,
        "source_result_ref": "ready_uphill_answer_consumption_result",
        "contribution_synthesis_summary": f"{child_label} contributed.",
    }


def _build_prompt(contributions):
    return build_child_proposal_prompt(
        node=MockNode(
            objective_node_id="story_outline",
            label="Story Outline",
            description="Write a complete novel outline.",
            parent_objective_node_id="seed",
            depth=1,
        ),
        parent_node=MockNode(
            objective_node_id="seed",
            label="Seed",
            description="Centralized growth conductor.",
            depth=0,
        ),
        interpretation=(
            "The full outline needs all remaining child domains before synthesis."
        ),
        parent_context="Write a complete novel outline.",
        prior_synthesis="Prior child contribution should be relayed forward.",
        child_nodes=_children(),
        child_contribution_index=contributions,
        spread_eligible=True,
        child_proposal_available=False,
    )


def test_v6_20_prompt_defaults_to_sequential_when_multiple_unvisited():
    result = _build_prompt(
        [
            _contribution("child_a", "NARRATIVE_STRUCTURE", 0),
        ]
    )

    assert not result.blocking_flags
    prompt_text = result.prompt_text

    assert "Route to ALL children that need this directive using sequential mode." in (
        prompt_text
    )
    assert "List each as a separate TARGET line. ROUTING_MODE: sequential" in (
        prompt_text
    )
    assert "ROUTING_MODE: sequential" in prompt_text
    assert "optional — sequential or parallel" not in prompt_text

    metadata = result.prompt_record.metadata
    assert metadata["v6_20_sequential_default_signal"] is True
    assert metadata["v6_20_unvisited_child_count"] == 2
    assert metadata["v6_20_routing_mode_line_included"] is True


def test_v6_20_prompt_keeps_single_target_format_when_one_unvisited():
    result = _build_prompt(
        [
            _contribution("child_a", "NARRATIVE_STRUCTURE", 0),
            _contribution("child_b", "CHARACTER_DEVELOPMENT", 1),
        ]
    )

    assert not result.blocking_flags
    prompt_text = result.prompt_text

    assert "Route to ALL children that need this directive using sequential mode." not in (
        prompt_text
    )
    assert "List each as a separate TARGET line. ROUTING_MODE: sequential" not in (
        prompt_text
    )
    assert "ROUTING_MODE: sequential" not in prompt_text
    assert "optional — sequential or parallel" not in prompt_text

    metadata = result.prompt_record.metadata
    assert metadata["v6_20_sequential_default_signal"] is False
    assert metadata["v6_20_unvisited_child_count"] == 1
    assert metadata["v6_20_routing_mode_line_included"] is False


if __name__ == "__main__":
    test_v6_20_prompt_defaults_to_sequential_when_multiple_unvisited()
    print("PASS: test_v6_20_prompt_defaults_to_sequential_when_multiple_unvisited")

    test_v6_20_prompt_keeps_single_target_format_when_one_unvisited()
    print("PASS: test_v6_20_prompt_keeps_single_target_format_when_one_unvisited")