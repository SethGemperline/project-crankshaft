from __future__ import annotations

import inspect
from dataclasses import dataclass
from typing import Any

from crankshaft_agent_prompt_builder import build_seed_decomposition_prompt
from crankshaft_ui import CrankshaftMainWindow
from crankshaft_step_carryforward import update_step_carryforward_after_bridge_result
from objective_tree import (
    OBJECTIVE_NODE_STATUS_ACTIVE,
    OBJECTIVE_NODE_STATUS_PROPOSED,
    ObjectiveTreeWidthCapExceeded,
    V7_13_BRANCH_WIDTH_CAP,
    make_objective_tree,
)


@dataclass
class SyntheticPromptNode:
    objective_node_id: str
    label: str
    description: str
    depth: int = 0
    parent_objective_node_id: str = ""


def _make_parent_tree():
    tree = make_objective_tree(label="V8.1.3.5 Universal Guard Smoke")
    root = tree.add_root_node(
        label="Root",
        description="Root node.",
        status=OBJECTIVE_NODE_STATUS_ACTIVE,
    )
    return tree, root


def _add_children(tree: Any, parent: Any, count: int) -> None:
    for index in range(1, count + 1):
        tree.add_child_node(
            parent_objective_node_id=parent.objective_node_id,
            label=f"Existing Child {index}",
            description=f"Existing child {index}.",
            status=OBJECTIVE_NODE_STATUS_PROPOSED,
            created_by="v8_1_3_5_smoke",
            notes="Synthetic width-cap child.",
            metadata={
                "synthetic_width_cap_child": True,
            },
        )


def _max_direct_child_count(tree: Any) -> int:
    return max(
        len(list(node.child_objective_node_ids or []))
        for node in tree.nodes_by_id.values()
    )


def test_saturated_parent_blocks_direct_non_seed_child_creation() -> None:
    tree, root = _make_parent_tree()
    _add_children(tree, root, V7_13_BRANCH_WIDTH_CAP)

    before_child_ids = list(root.child_objective_node_ids)

    try:
        tree.add_child_node(
            parent_objective_node_id=root.objective_node_id,
            label="Seventh Child",
            description="This child should not be created.",
            status=OBJECTIVE_NODE_STATUS_PROPOSED,
            created_by="legacy_non_seed_path",
            notes="Simulates a non-Seed direct mutation path.",
            metadata={
                "simulated_legacy_non_seed_path": True,
            },
        )
    except ObjectiveTreeWidthCapExceeded as exc:
        assert exc.parent_objective_node_id == root.objective_node_id
        assert exc.child_count == V7_13_BRANCH_WIDTH_CAP
        assert exc.cap == V7_13_BRANCH_WIDTH_CAP
    else:
        raise AssertionError("Expected ObjectiveTreeWidthCapExceeded")

    assert root.child_objective_node_ids == before_child_ids
    assert len(root.child_objective_node_ids) == V7_13_BRANCH_WIDTH_CAP
    assert _max_direct_child_count(tree) <= V7_13_BRANCH_WIDTH_CAP


def test_unsaturated_parent_sanitizes_bracket_label_at_mutation_boundary() -> None:
    tree, root = _make_parent_tree()
    _add_children(tree, root, V7_13_BRANCH_WIDTH_CAP - 1)

    child = tree.add_child_node(
        parent_objective_node_id=root.objective_node_id,
        label="[Symbiotic Dynamics]",
        description="Bracket label should be cleaned.",
        status=OBJECTIVE_NODE_STATUS_PROPOSED,
        created_by="legacy_non_seed_path",
        notes="Simulates bracket label leak through non-Seed path.",
        metadata={
            "simulated_legacy_non_seed_path": True,
        },
    )

    assert child.label == "Symbiotic Dynamics"
    assert "[" not in child.label
    assert "]" not in child.label
    assert len(root.child_objective_node_ids) == V7_13_BRANCH_WIDTH_CAP
    assert _max_direct_child_count(tree) <= V7_13_BRANCH_WIDTH_CAP


def test_saturated_parent_blocks_after_sanitized_sixth_child() -> None:
    tree, root = _make_parent_tree()
    _add_children(tree, root, V7_13_BRANCH_WIDTH_CAP - 1)

    tree.add_child_node(
        parent_objective_node_id=root.objective_node_id,
        label="Sixth Child",
        description="Allowed sixth child.",
        status=OBJECTIVE_NODE_STATUS_PROPOSED,
        created_by="v8_1_3_5_smoke",
        notes="Allowed within cap.",
        metadata={},
    )

    try:
        tree.add_child_node(
            parent_objective_node_id=root.objective_node_id,
            label="[Seventh Child]",
            description="Blocked even though label could be sanitized.",
            status=OBJECTIVE_NODE_STATUS_PROPOSED,
            created_by="legacy_non_seed_path",
            notes="Should block before mutation.",
            metadata={},
        )
    except ObjectiveTreeWidthCapExceeded:
        pass
    else:
        raise AssertionError("Expected ObjectiveTreeWidthCapExceeded")

    assert len(root.child_objective_node_ids) == V7_13_BRANCH_WIDTH_CAP
    assert _max_direct_child_count(tree) <= V7_13_BRANCH_WIDTH_CAP


def test_seed_decomposition_prompt_uses_restored_three_to_five_range() -> None:
    node = SyntheticPromptNode(
        objective_node_id="root",
        label="Hidden Magical School Short Story",
        description=(
            "Write a complete short story about a hidden magical school."
        ),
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


def test_seed_decomposition_runtime_accepts_three_to_five_contract() -> None:
    source = inspect.getsource(
        CrankshaftMainWindow._run_seed_decomposition_provider_call
    )

    assert "len(domains) < 3" in source
    assert "v6_17_seed_domain_count_below_3" in source
    assert "len(domains) > 5" in source
    assert "v6_17_seed_domain_count_above_5" in source
    assert "v8_1_3_5_germination_trim_active" in source
    assert "v8_1_3_6_germination_restored" in source
    assert "v8_1_3_6_seed_decomposition_target_domain_range" in source


def test_seed_conductor_apply_path_handles_universal_guard_flag() -> None:
    source = inspect.getsource(CrankshaftMainWindow._apply_seed_conductor_payload)

    assert "ObjectiveTreeWidthCapExceeded" in source
    assert "v7_13_universal_width_cap_blocked" in source
    assert "v7_13_universal_width_cap_message" in source

def test_organic_carryforward_path_handles_universal_guard_flag() -> None:
    source = inspect.getsource(update_step_carryforward_after_bridge_result)

    assert "ObjectiveTreeWidthCapExceeded" in source
    assert "v7_13_universal_width_cap_blocked" in source
    assert "v6_5_organic_growth_blocked_by_universal_width_cap" in source
    assert "universal_width_cap_blocked" in source
    assert "not universal_width_cap_blocked" in source

def run_all() -> None:
    test_saturated_parent_blocks_direct_non_seed_child_creation()
    test_unsaturated_parent_sanitizes_bracket_label_at_mutation_boundary()
    test_saturated_parent_blocks_after_sanitized_sixth_child()
    test_seed_decomposition_prompt_uses_restored_three_to_five_range()
    test_seed_decomposition_runtime_accepts_three_to_five_contract()
    test_seed_conductor_apply_path_handles_universal_guard_flag()
    test_organic_carryforward_path_handles_universal_guard_flag()

    print("PASS: v8_1_3_5_universal_growth_boundary_smoke")


if __name__ == "__main__":
    run_all()