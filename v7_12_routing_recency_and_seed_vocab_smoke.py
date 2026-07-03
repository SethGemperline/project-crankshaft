from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from objective_tree import (
    BRANCH_COMPLETION_STATE_ACTIVE,
    BRANCH_COMPLETION_STATE_CONTRIBUTED,
    BRANCH_COMPLETION_STATE_KEY,
)

from objective_agent_runtime_scanner import (
    _v6_22_order_child_nodes_for_routing,
    _v7_12_mark_route_target_selected,
)

from crankshaft_agent_prompt_builder import build_seed_conductor_prompt


@dataclass
class SmokeNode:
    objective_node_id: str
    label: str
    description: str = ""
    parent_objective_node_id: str = ""
    depth: int = 0
    child_objective_node_ids: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class SmokeTree:
    nodes_by_id: dict[str, SmokeNode]
    root_objective_node_id: str = "root"


def _make_contributed_child(node_id: str, label: str, index: int) -> SmokeNode:
    return SmokeNode(
        objective_node_id=node_id,
        label=label,
        parent_objective_node_id="root",
        depth=1,
        metadata={
            BRANCH_COMPLETION_STATE_KEY: BRANCH_COMPLETION_STATE_CONTRIBUTED,
            "original_index": index,
        },
    )


def test_same_rank_defaults_to_original_index() -> None:
    children = [
        _make_contributed_child("a", "A", 0),
        _make_contributed_child("b", "B", 1),
        _make_contributed_child("c", "C", 2),
    ]
    tree = SmokeTree(nodes_by_id={child.objective_node_id: child for child in children})

    ordered, records, reordered = _v6_22_order_child_nodes_for_routing(
        child_nodes=children,
        objective_tree=tree,
    )

    assert [node.label for node in ordered] == ["A", "B", "C"]
    assert [record["last_routed_global_step"] for record in records] == [-1, -1, -1]
    assert reordered is False


def test_same_rank_recency_rotates_after_route_selection() -> None:
    children = [
        _make_contributed_child("a", "A", 0),
        _make_contributed_child("b", "B", 1),
        _make_contributed_child("c", "C", 2),
    ]
    tree = SmokeTree(nodes_by_id={child.objective_node_id: child for child in children})

    _v7_12_mark_route_target_selected(
        node=children[0],
        current_global_step_count=10,
    )

    ordered, _records, _reordered = _v6_22_order_child_nodes_for_routing(
        child_nodes=children,
        objective_tree=tree,
    )

    assert ordered[0].label == "B"

    _v7_12_mark_route_target_selected(
        node=ordered[0],
        current_global_step_count=11,
    )

    ordered, _records, _reordered = _v6_22_order_child_nodes_for_routing(
        child_nodes=children,
        objective_tree=tree,
    )

    assert ordered[0].label == "C"

    _v7_12_mark_route_target_selected(
        node=ordered[0],
        current_global_step_count=12,
    )

    ordered, _records, _reordered = _v6_22_order_child_nodes_for_routing(
        child_nodes=children,
        objective_tree=tree,
    )

    assert ordered[0].label == "A"


def test_rank_still_beats_recency() -> None:
    active = _make_contributed_child("a", "A", 0)
    active.metadata[BRANCH_COMPLETION_STATE_KEY] = BRANCH_COMPLETION_STATE_ACTIVE
    active.metadata["v7_12_last_routed_global_step"] = 100

    contributed_never_routed = _make_contributed_child("b", "B", 1)

    tree = SmokeTree(
        nodes_by_id={
            active.objective_node_id: active,
            contributed_never_routed.objective_node_id: contributed_never_routed,
        }
    )

    ordered, records, _reordered = _v6_22_order_child_nodes_for_routing(
        child_nodes=[contributed_never_routed, active],
        objective_tree=tree,
    )

    assert ordered[0].label == "A"
    assert records[0]["routing_priority_label"] == "active"


def test_seed_prompt_uses_subdivide_existing_child_vocabulary() -> None:
    seed = SmokeNode(
        objective_node_id="seed",
        label="Seed",
        metadata={"v6_18_seed_node": True},
    )
    story_outline = SmokeNode(
        objective_node_id="root",
        label="Story Outline",
    )
    branch = SmokeNode(
        objective_node_id="plot",
        label="PLOT_STRUCTURE",
        parent_objective_node_id="root",
        depth=1,
        metadata={BRANCH_COMPLETION_STATE_KEY: BRANCH_COMPLETION_STATE_CONTRIBUTED},
    )

    result = build_seed_conductor_prompt(
        seed_node=seed,
        story_outline_node=story_outline,
        child_nodes=[branch],
        child_contribution_index=[],
        seed_check_count=1,
        artifact_type="story outline",
        objective_tree=SmokeTree(
            nodes_by_id={
                seed.objective_node_id: seed,
                story_outline.objective_node_id: story_outline,
                branch.objective_node_id: branch,
            }
        ),
    )

    prompt_text = result.prompt_text

    assert result.built is True
    assert "DEEPEN" not in prompt_text
    assert "SUBDIVIDE_EXISTING_CHILD" in prompt_text
    assert (
        "SUBDIVIDE_EXISTING_CHILD requires an existing child to"
        in prompt_text
    )
    assert (
        "WIDEN may still increase the tree's overall depth by one level"
        in prompt_text
    )


def main() -> None:
    test_same_rank_defaults_to_original_index()
    test_same_rank_recency_rotates_after_route_selection()
    test_rank_still_beats_recency()
    test_seed_prompt_uses_subdivide_existing_child_vocabulary()
    print("V7.12 routing recency + Seed vocabulary smoke passed.")


if __name__ == "__main__":
    main()