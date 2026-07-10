from __future__ import annotations

import inspect
from dataclasses import dataclass, field
from types import MethodType
from typing import Any

from crankshaft_agent_prompt_builder import build_seed_decomposition_prompt
from crankshaft_ui import (
    CrankshaftMainWindow,
    _parse_seed_conductor_output,
)
from objective_tree import (
    BRANCH_COMPLETION_STATE_CONTRIBUTED,
    BRANCH_COMPLETION_STATE_KEY,
    BRANCH_COMPLETION_STATE_SEEDED,
)


@dataclass
class SyntheticPromptNode:
    objective_node_id: str
    label: str
    description: str
    depth: int = 0
    parent_objective_node_id: str = ""


@dataclass
class SyntheticNode:
    objective_node_id: str
    label: str
    description: str = ""
    depth: int = 0
    parent_objective_node_id: str = ""
    child_objective_node_ids: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)


class SyntheticTree:
    def __init__(self) -> None:
        self.nodes_by_id: dict[str, SyntheticNode] = {}
        self.created_counter = 0

    def add_node(self, node: SyntheticNode) -> SyntheticNode:
        self.nodes_by_id[node.objective_node_id] = node
        return node

    def add_child_node(
        self,
        *,
        parent_objective_node_id: str,
        label: str,
        description: str,
        status: str,
        created_by: str,
        notes: str,
        metadata: dict[str, Any],
    ) -> SyntheticNode:
        self.created_counter += 1
        parent = self.nodes_by_id[parent_objective_node_id]
        node_id = f"created_{self.created_counter}"

        child = SyntheticNode(
            objective_node_id=node_id,
            label=label,
            description=description,
            depth=int(parent.depth or 0) + 1,
            parent_objective_node_id=parent_objective_node_id,
            child_objective_node_ids=[],
            metadata=dict(metadata or {}),
        )
        self.nodes_by_id[node_id] = child
        parent.child_objective_node_ids.append(node_id)
        return child


class SyntheticMapPanel:
    def __init__(self, tree: SyntheticTree) -> None:
        self.tree = tree


class SyntheticWindow:
    def __init__(self, tree: SyntheticTree, story_root: SyntheticNode) -> None:
        self.map_panel = SyntheticMapPanel(tree)
        self.story_root = story_root
        self.global_step_count = 0

        self._apply_seed_conductor_payload = MethodType(
            CrankshaftMainWindow._apply_seed_conductor_payload,
            self,
        )
        self._v6_22_node_metadata_ref = MethodType(
            CrankshaftMainWindow._v6_22_node_metadata_ref,
            self,
        )
        self._v6_22_node_child_ids = MethodType(
            CrankshaftMainWindow._v6_22_node_child_ids,
            self,
        )
        self._v6_22_node_completion_state = MethodType(
            CrankshaftMainWindow._v6_22_node_completion_state,
            self,
        )
        self._v7_15_branch_recursive_pending_depth_report = MethodType(
            CrankshaftMainWindow._v7_15_branch_recursive_pending_depth_report,
            self,
        )
        self._v8_1_3_6_descendant_normalized_labels = MethodType(
            CrankshaftMainWindow._v8_1_3_6_descendant_normalized_labels,
            self,
        )

    def _v6_18_reasoning_root_node(self) -> SyntheticNode:
        return self.story_root

    def _v6_19_story_outline_child_nodes(
        self,
        story_outline_node: SyntheticNode,
    ) -> list[SyntheticNode]:
        return [
            self.map_panel.tree.nodes_by_id[child_id]
            for child_id in list(story_outline_node.child_objective_node_ids or [])
            if child_id in self.map_panel.tree.nodes_by_id
        ]


def _metadata(state: str) -> dict[str, str]:
    return {
        BRANCH_COMPLETION_STATE_KEY: state,
    }


def _payload_from_parse(parse_result: dict[str, Any]) -> dict[str, Any]:
    return {
        **parse_result,
        "parse_result": dict(parse_result),
        "target_branch": parse_result.get("target_branch", ""),
        "target_child": parse_result.get("target_child", ""),
        "proposed_children": list(parse_result.get("proposed_children", []) or []),
        "child_count": int(parse_result.get("child_count", 0) or 0),
        "v7_11_weigh_outcome": parse_result.get("v7_11_weigh_outcome", ""),
        "v7_12_subdivide_existing_child_target_label": parse_result.get(
            "v7_12_subdivide_existing_child_target_label",
            "",
        ),
    }


def _make_school_history_tree(
    *,
    pending_grandchildren: bool,
) -> tuple[SyntheticTree, SyntheticNode, SyntheticNode]:
    tree = SyntheticTree()

    seed = tree.add_node(
        SyntheticNode(
            objective_node_id="seed",
            label="Seed",
            description="Growth conductor.",
            depth=0,
            metadata={},
        )
    )
    story_root = tree.add_node(
        SyntheticNode(
            objective_node_id="story_root",
            label="Hidden Magical School Short Story",
            description="Write a complete hidden magical school short story.",
            depth=1,
            parent_objective_node_id=seed.objective_node_id,
            child_objective_node_ids=[],
            metadata={},
        )
    )
    branch = tree.add_node(
        SyntheticNode(
            objective_node_id="school_history",
            label="School Setting & History",
            description="School setting and historical frame.",
            depth=2,
            parent_objective_node_id=story_root.objective_node_id,
            child_objective_node_ids=["evolution_over_time"],
            metadata=_metadata(BRANCH_COMPLETION_STATE_CONTRIBUTED),
        )
    )
    story_root.child_objective_node_ids.append(branch.objective_node_id)

    evolution = tree.add_node(
        SyntheticNode(
            objective_node_id="evolution_over_time",
            label="EVOLUTION_OVER_TIME",
            description="How the school changed over time.",
            depth=3,
            parent_objective_node_id=branch.objective_node_id,
            child_objective_node_ids=[
                "historical_shifts",
                "modern_adaptations",
            ],
            metadata=_metadata(BRANCH_COMPLETION_STATE_CONTRIBUTED),
        )
    )

    grandchild_state = (
        BRANCH_COMPLETION_STATE_SEEDED
        if pending_grandchildren
        else BRANCH_COMPLETION_STATE_CONTRIBUTED
    )

    tree.add_node(
        SyntheticNode(
            objective_node_id="historical_shifts",
            label="HISTORICAL_SHIFTS",
            description="Historical changes.",
            depth=4,
            parent_objective_node_id=evolution.objective_node_id,
            child_objective_node_ids=[],
            metadata=_metadata(grandchild_state),
        )
    )
    tree.add_node(
        SyntheticNode(
            objective_node_id="modern_adaptations",
            label="MODERN_ADAPTATIONS",
            description="Modern adaptations.",
            depth=4,
            parent_objective_node_id=evolution.objective_node_id,
            child_objective_node_ids=[],
            metadata=_metadata(grandchild_state),
        )
    )

    return tree, story_root, branch


def test_germination_contract_restored_to_three_to_five() -> None:
    node = SyntheticPromptNode(
        objective_node_id="root",
        label="Hidden Magical School Short Story",
        description="Write a complete short story about a hidden magical school.",
    )

    result = build_seed_decomposition_prompt(
        node=node,
        artifact_type="short story",
    )

    assert result.built
    assert "Identify the 3 to 5 primary domains" in result.prompt_text
    assert "Identify the 2 to 3 primary domains" not in result.prompt_text

    metadata = result.prompt_record.metadata
    assert metadata["v7_13_seed_decomposition_target_domain_range"] == "3-5"
    assert metadata["v8_1_3_5_germination_trim_active"] is False
    assert metadata["v8_1_3_6_germination_restored"] is True

    source = inspect.getsource(
        CrankshaftMainWindow._run_seed_decomposition_provider_call
    )
    assert "len(domains) < 3" in source
    assert "v6_17_seed_domain_count_below_3" in source
    assert "len(domains) > 5" in source
    assert "v6_17_seed_domain_count_above_5" in source
    assert "v8_1_3_6_seed_decomposition_target_domain_range" in source


def test_widen_blocks_branch_with_recursive_pending_depth() -> None:
    tree, story_root, branch = _make_school_history_tree(
        pending_grandchildren=True
    )
    window = SyntheticWindow(tree, story_root)

    parse_result = _parse_seed_conductor_output(
        """
SEED_GROWTH:
OUTCOME: WIDEN
BRANCH: School Setting & History
TARGET_CHILD: NONE
CHILD: HISTORICAL_SHIFTS
PURPOSE: Duplicate of pending descendant.
CHILD: MODERN_ADAPTATIONS
PURPOSE: Duplicate of pending descendant.
        """,
        story_outline_child_labels=[branch.label],
    )
    payload = _payload_from_parse(parse_result)

    before_nodes = len(tree.nodes_by_id)
    before_children = list(branch.child_objective_node_ids)
    added_count = window._apply_seed_conductor_payload(payload)

    assert parse_result["succeeded"] is True
    assert added_count == 0
    assert len(tree.nodes_by_id) == before_nodes
    assert branch.child_objective_node_ids == before_children
    assert payload["v7_11_apply_blocking_flags"] == [
        "v7_15_widen_blocked_branch_recursive_pending_depth"
    ]
    assert payload["v8_1_3_6_target_recursive_pending_depth"] is True
    assert payload["v8_1_3_6_target_pending_descendant_count"] == 2


def test_widen_blocks_duplicate_of_existing_descendant_label() -> None:
    tree, story_root, branch = _make_school_history_tree(
        pending_grandchildren=False
    )
    window = SyntheticWindow(tree, story_root)

    parse_result = _parse_seed_conductor_output(
        """
SEED_GROWTH:
OUTCOME: WIDEN
BRANCH: School Setting & History
TARGET_CHILD: NONE
CHILD: HISTORICAL_SHIFTS
PURPOSE: Duplicate of an already existing descendant.
        """,
        story_outline_child_labels=[branch.label],
    )
    payload = _payload_from_parse(parse_result)

    before_nodes = len(tree.nodes_by_id)
    before_children = list(branch.child_objective_node_ids)
    added_count = window._apply_seed_conductor_payload(payload)

    assert parse_result["succeeded"] is True
    assert added_count == 0
    assert len(tree.nodes_by_id) == before_nodes
    assert branch.child_objective_node_ids == before_children
    assert payload["v7_11_apply_blocking_flags"] == [
        "v8_1_3_6_widen_blocked_descendant_duplicate_label"
    ]
    assert payload["v8_1_3_6_descendant_duplicate_labels"] == [
        "HISTORICAL_SHIFTS"
    ]


def test_apply_source_contains_recursive_pending_and_descendant_duplicate_guards() -> None:
    source = inspect.getsource(CrankshaftMainWindow._apply_seed_conductor_payload)

    assert "v7_15_widen_blocked_branch_recursive_pending_depth" in source
    assert "v8_1_3_6_widen_blocked_descendant_duplicate_label" in source
    assert "_v8_1_3_6_descendant_normalized_labels" in source


def run_all() -> None:
    test_germination_contract_restored_to_three_to_five()
    test_widen_blocks_branch_with_recursive_pending_depth()
    test_widen_blocks_duplicate_of_existing_descendant_label()
    test_apply_source_contains_recursive_pending_and_descendant_duplicate_guards()

    print("PASS: v8_1_3_6_recursive_pending_depth_guard_smoke")


if __name__ == "__main__":
    run_all()