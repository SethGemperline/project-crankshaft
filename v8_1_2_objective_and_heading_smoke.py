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

HIDDEN_MAGICAL_SCHOOL_OBJECTIVE = (
    "Write a complete short story about a young student's first year "
    "at a hidden magical school, where they begin to uncover a secret "
    "tied to the school's past."
)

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

    assert getattr(root, "label", "") == "Hidden Magical School Short Story"
    assert getattr(root, "objective_field_ref", "") == (
        "demo_hidden_magical_school_short_story_root"
    )

    assert description == HIDDEN_MAGICAL_SCHOOL_OBJECTIVE
    assert "complete short story" in description.lower()
    assert "hidden magical school" in description.lower()
    assert "first year" in description.lower()
    assert "school's past" in description.lower()
    assert "harry potter" not in description.lower()
    assert "mirror of erised" not in description.lower()
    assert "complete novel outline" not in description.lower()

    metadata = getattr(root, "metadata", {}) or {}
    assert metadata.get("v8_1_3_hidden_magical_school_objective") is True
    assert metadata.get("v8_1_3_plain_single_sentence_objective") is True
    assert metadata.get("v8_1_3_named_ip_free_objective") is True


def test_seed_decomposition_prompt_uses_short_story_objective() -> None:
    root = _fresh_story_root_node()

    result = build_seed_decomposition_prompt(
        node=root,
        artifact_type="short story",
    )

    assert result.built
    assert "Agent: Hidden Magical School Short Story" in result.prompt_text
    assert HIDDEN_MAGICAL_SCHOOL_OBJECTIVE in result.prompt_text
    assert "Harry Potter" not in result.prompt_text
    assert "Mirror of Erised" not in result.prompt_text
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
        label="Hidden Magical School Short Story",
        description=HIDDEN_MAGICAL_SCHOOL_OBJECTIVE,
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