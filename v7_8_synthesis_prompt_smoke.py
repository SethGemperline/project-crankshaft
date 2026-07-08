from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from crankshaft_agent_prompt_builder import build_answer_synthesis_prompt


@dataclass
class FakeNode:
    objective_node_id: str
    label: str
    description: str = ""
    depth: int = 1
    parent_objective_node_id: str = ""
    child_objective_node_ids: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)


def _metadata(prompt_result) -> dict:
    return dict(prompt_result.prompt_record.metadata or {})


def run_smoke() -> None:
    node = FakeNode(
        objective_node_id="node_story",
        label="Story Outline",
        description="Build the story outline.",
        depth=1,
        parent_objective_node_id="seed",
        child_objective_node_ids=["node_character", "node_conflict"],
    )
    parent_node = FakeNode(
        objective_node_id="seed",
        label="Seed",
        depth=0,
    )
    character_node = FakeNode(
        objective_node_id="node_character",
        label="CHARACTER_DEVELOPMENT",
        depth=2,
        parent_objective_node_id="node_story",
    )
    conflict_node = FakeNode(
        objective_node_id="node_conflict",
        label="CONFLICT_AND_STAKES",
        depth=2,
        parent_objective_node_id="node_story",
    )

    synthesis_packet = {
        "v7_8_synthesis_packet": True,
        "query_node_key": "node_story",
        "scope_node_keys": [
            "node_character",
            "node_conflict",
            "node_theme_sibling",
        ],
        "children_commitments": [
            {
                "relationship": "child",
                "node_key": "node_character",
                "node_label": "CHARACTER_DEVELOPMENT",
                "text": "Full character reasoning about Elias's wound, desire, agency, and final sacrifice.",
                "cycle": 2,
            },
            {
                "relationship": "child",
                "node_key": "node_conflict",
                "node_label": "CONFLICT_AND_STAKES",
                "text": "Full conflict reasoning about memory instability, reality risk, and escalating choices.",
                "cycle": 2,
            },
        ],
        "sibling_commitments": [
            {
                "relationship": "sibling",
                "node_key": "node_theme_sibling",
                "node_label": "THEMES_AND_MOTIFS",
                "text": "Related sibling reasoning establishes existential fragility and recurring echo imagery.",
                "cycle": 1,
            },
        ],
        "children_count": 2,
        "siblings_count": 1,
        "commitment_count": 3,
        "failure": False,
    }

    prompt_result = build_answer_synthesis_prompt(
        node=node,
        parent_node=parent_node,
        objective_interpretation="Unify the child domains into a coherent outline.",
        child_results=[
            {
                "node_label": "CHARACTER_DEVELOPMENT",
                "summary": "Character summary remains available as structural child-result material.",
            },
            {
                "node_label": "CONFLICT_AND_STAKES",
                "summary": "Conflict summary remains available as structural child-result material.",
            },
        ],
        child_nodes=[character_node, conflict_node],
        child_contribution_index=[
            {
                "v5_73_child_contribution": True,
                "contributing_child_node_id": "node_character",
                "contributing_child_label": "CHARACTER_DEVELOPMENT",
                "contribution_cycle": 0,
            },
            {
                "v5_73_child_contribution": True,
                "contributing_child_node_id": "node_conflict",
                "contributing_child_label": "CONFLICT_AND_STAKES",
                "contribution_cycle": 0,
            },
        ],
        synthesis_packet=synthesis_packet,
        is_root=True,
    )

    prompt_text = prompt_result.prompt_text
    metadata = _metadata(prompt_result)

    assert "=== CHILD COVERAGE ===" in prompt_text
    assert "- CHARACTER_DEVELOPMENT: contributed in cycles 0" in prompt_text
    assert "- CONFLICT_AND_STAKES: contributed in cycles 0" in prompt_text

    assert "=== FULL REASONING FROM YOUR CHILDREN ===" in prompt_text
    assert "Reconcile" in prompt_text
    assert "Resolve tensions" in prompt_text
    assert "unify your children's work" in prompt_text
    assert "Child reasoning — Character Development:" in prompt_text
    assert "Child reasoning — Conflict And Stakes:" in prompt_text
    assert "[child: CHARACTER_DEVELOPMENT]" not in prompt_text
    assert "[child: CONFLICT_AND_STAKES]" not in prompt_text
    assert "Full character reasoning about Elias's wound" in prompt_text
    assert "Full conflict reasoning about memory instability" in prompt_text
    assert "=== END CHILDREN REASONING ===" in prompt_text

    assert "=== ESTABLISHED REASONING FROM RELATED WORK ===" in prompt_text
    assert "Stay" in prompt_text
    assert "consistent with the facts and decisions here" in prompt_text
    assert "not material to reconcile" in prompt_text
    assert "Related reasoning — Themes And Motifs:" in prompt_text
    assert "[related: THEMES_AND_MOTIFS]" not in prompt_text
    assert "Related sibling reasoning establishes existential fragility" in prompt_text
    assert "=== END RELATED REASONING ===" in prompt_text

    assert "WHAT JUST ARRIVED FROM BELOW:" in prompt_text
    assert "Character summary remains available" in prompt_text
    assert "Conflict summary remains available" in prompt_text

    assert metadata["v7_8_synthesis_packet_supported"] is True
    assert metadata["v7_8_children_block_included"] is True
    assert metadata["v7_8_siblings_block_included"] is True
    assert metadata["v7_8_children_count"] == 2
    assert "domain manager" not in prompt_text.lower()

    empty_prompt_result = build_answer_synthesis_prompt(
        node=node,
        parent_node=parent_node,
        objective_interpretation="Unify the child domains into a coherent outline.",
        child_results=[
            {
                "node_label": "CHARACTER_DEVELOPMENT",
                "summary": "Character summary.",
            },
        ],
        synthesis_packet=None,
    )

    empty_prompt_text = empty_prompt_result.prompt_text
    empty_metadata = _metadata(empty_prompt_result)

    assert "=== FULL REASONING FROM YOUR CHILDREN ===" not in empty_prompt_text
    assert "=== ESTABLISHED REASONING FROM RELATED WORK ===" not in empty_prompt_text
    assert empty_metadata["v7_8_synthesis_packet_supported"] is True
    assert empty_metadata["v7_8_children_block_included"] is False
    assert empty_metadata["v7_8_siblings_block_included"] is False
    assert empty_metadata["v7_8_children_count"] == 0
    assert empty_metadata["v7_8_siblings_count"] == 0


if __name__ == "__main__":
    run_smoke()
    print("PASS: v7_8_synthesis_prompt_smoke")