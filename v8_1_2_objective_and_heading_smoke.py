from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from crankshaft_agent_prompt_builder import (
    V8_1_2_NO_SELF_HEADING_INSTRUCTION_LINES,
    build_answer_synthesis_prompt,
    build_leaf_execution_prompt,
    build_seed_decomposition_prompt,
)
from objective_tree_demo_templates import build_default_novel_objective_tree


@dataclass
class SyntheticNode:
    objective_node_id: str
    label: str
    description: str = ""
    depth: int = 0
    parent_objective_node_id: str = ""


def _instruction_text() -> str:
    return "\n".join(V8_1_2_NO_SELF_HEADING_INSTRUCTION_LINES)


def _fresh_story_root_node() -> Any:
    tree = build_default_novel_objective_tree()

    for node in tree.nodes_by_id.values():
        description = str(getattr(node, "description", "") or "")

        if "complete short story" in description.lower():
            return node

    raise AssertionError("Fresh template did not expose short-story objective")


def test_fresh_objective_is_complete_short_story_not_novel_outline() -> None:
    root = _fresh_story_root_node()
    description = str(getattr(root, "description", "") or "")

    assert getattr(root, "label", "") == "Harry Potter Short Story"
    assert getattr(root, "objective_field_ref", "") == (
        "demo_harry_potter_short_story_root"
    )

    assert "complete short story" in description.lower()
    assert "not an outline" in description.lower()
    assert "harry potter universe" in description.lower()
    assert "single sitting" in description.lower()
    assert "scenes, actions, consequences" in description.lower()
    assert "local dev-only proof objective" in description.lower()
    assert "original premise" not in description.lower()
    assert "complete novel outline" not in description.lower()

    metadata = getattr(root, "metadata", {}) or {}
    assert metadata.get("v8_1_2_short_story_objective") is True
    assert metadata.get("v8_1_2_operator_chosen_setting") == "harry_potter"
    assert metadata.get("v8_1_2_local_dev_only_objective") is True


def test_seed_decomposition_prompt_uses_short_story_objective() -> None:
    root = _fresh_story_root_node()

    result = build_seed_decomposition_prompt(
        node=root,
        artifact_type="Harry Potter short story",
    )

    assert result.built
    assert "Agent: Harry Potter Short Story" in result.prompt_text
    assert "Write a complete short story" in result.prompt_text
    assert "Harry Potter universe" in result.prompt_text
    assert "local dev-only proof objective" in result.prompt_text
    assert "not an outline" in result.prompt_text
    assert "original premise" not in result.prompt_text
    assert "complete novel outline" not in result.prompt_text
    assert result.prompt_record.metadata["v6_17_seed_decomposition_prompt"] is True


def test_leaf_execution_prompt_contains_no_self_heading_instruction() -> None:
    node = SyntheticNode(
        objective_node_id="leaf_scene_action",
        label="Scene Action",
        description="Identify concrete scene action.",
        depth=3,
        parent_objective_node_id="parent_branch",
    )
    parent_node = SyntheticNode(
        objective_node_id="parent_branch",
        label="Opening Movement",
        description="Opening story movement.",
        depth=2,
    )

    result = build_leaf_execution_prompt(
        node=node,
        parent_node=parent_node,
        task_description="Describe what physically happens in this beat.",
        parent_context="The short story needs concrete event material.",
        artifact_type="event reasoning",
    )

    assert result.built
    assert _instruction_text() in result.prompt_text
    assert (
        result.prompt_record.metadata["v8_1_2_no_self_heading_instruction"]
        is True
    )
    assert result.prompt_record.metadata["v7_7_coherence_guard_included"] is False


def test_answer_synthesis_prompt_contains_no_self_heading_instruction() -> None:
    node = SyntheticNode(
        objective_node_id="middle_branch",
        label="Opening Movement",
        description="Opening movement of the short story.",
        depth=2,
        parent_objective_node_id="story_root",
    )
    parent_node = SyntheticNode(
        objective_node_id="story_root",
        label="Harry Potter Short Story",
        description="Write a complete short story set in the Harry Potter universe.",
        depth=1,
    )

    result = build_answer_synthesis_prompt(
        node=node,
        parent_node=parent_node,
        objective_interpretation="Integrate child results into concrete event reasoning.",
        child_results=[
            {
                "node_label": "Scene Pressure",
                "summary": "A courier enters the flooded archive and makes a risky choice.",
            }
        ],
        is_middle_node=True,
        domain_label="Opening Movement",
    )

    assert result.built
    assert _instruction_text() in result.prompt_text
    assert (
        result.prompt_record.metadata["v8_1_2_no_self_heading_instruction"]
        is True
    )
    assert result.prompt_record.metadata["v7_8_synthesis_packet_supported"] is True


def run_all() -> None:
    test_fresh_objective_is_complete_short_story_not_novel_outline()
    test_seed_decomposition_prompt_uses_short_story_objective()
    test_leaf_execution_prompt_contains_no_self_heading_instruction()
    test_answer_synthesis_prompt_contains_no_self_heading_instruction()

    print("PASS: v8_1_2_objective_and_heading_smoke")


if __name__ == "__main__":
    run_all()