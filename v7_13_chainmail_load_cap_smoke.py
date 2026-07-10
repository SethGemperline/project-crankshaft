from __future__ import annotations

from dataclasses import dataclass, field
from types import MethodType
from typing import Any

from crankshaft_agent_prompt_builder import (
    build_seed_conductor_prompt,
    build_seed_decomposition_prompt,
)
from crankshaft_ui import (
    CrankshaftMainWindow,
    _parse_seed_conductor_output,
)
from objective_tree import (
    BRANCH_COMPLETION_STATE_CONTRIBUTED,
    BRANCH_COMPLETION_STATE_KEY,
)


SUBDIVIDE_OUTCOME = "SUBDIVIDE_EXISTING_CHILD"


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
        node_id = f"synthetic_created_{self.created_counter}"
        parent = self.nodes_by_id[parent_objective_node_id]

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


def _assert(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def _contributed_metadata() -> dict[str, str]:
    return {
        BRANCH_COMPLETION_STATE_KEY: BRANCH_COMPLETION_STATE_CONTRIBUTED,
    }


def _add_branch_with_children(
    tree: SyntheticTree,
    story_root: SyntheticNode,
    *,
    branch_id: str,
    label: str,
    child_count: int,
) -> SyntheticNode:
    child_ids = [
        f"{branch_id}_child_{index}"
        for index in range(1, child_count + 1)
    ]

    branch = tree.add_node(
        SyntheticNode(
            objective_node_id=branch_id,
            label=label,
            description=f"{label} branch.",
            depth=2,
            parent_objective_node_id=story_root.objective_node_id,
            child_objective_node_ids=list(child_ids),
            metadata=_contributed_metadata(),
        )
    )
    story_root.child_objective_node_ids.append(branch.objective_node_id)

    for index, child_id in enumerate(child_ids, start=1):
        tree.add_node(
            SyntheticNode(
                objective_node_id=child_id,
                label=f"{label}_CHILD_{index}",
                description=f"{label} existing child {index}.",
                depth=3,
                parent_objective_node_id=branch.objective_node_id,
                child_objective_node_ids=[],
                metadata=_contributed_metadata(),
            )
        )

    return branch


def _make_tree() -> tuple[
    SyntheticTree,
    SyntheticNode,
    SyntheticNode,
    SyntheticNode,
    SyntheticNode,
]:
    tree = SyntheticTree()

    seed = tree.add_node(
        SyntheticNode(
            objective_node_id="seed",
            label="Seed",
            description="Growth conductor.",
            depth=0,
            metadata={"v6_18_seed_node": True},
        )
    )
    story_root = tree.add_node(
        SyntheticNode(
            objective_node_id="story_root",
            label="Story Outline",
            description="Build a coherent story outline.",
            depth=1,
            parent_objective_node_id=seed.objective_node_id,
            child_objective_node_ids=[],
        )
    )

    open_branch = _add_branch_with_children(
        tree,
        story_root,
        branch_id="open_branch",
        label="OPEN_BRANCH",
        child_count=4,
    )
    nearly_full_branch = _add_branch_with_children(
        tree,
        story_root,
        branch_id="nearly_full_branch",
        label="NEARLY_FULL_BRANCH",
        child_count=5,
    )
    saturated_branch = _add_branch_with_children(
        tree,
        story_root,
        branch_id="saturated_branch",
        label="SATURATED_BRANCH",
        child_count=6,
    )

    return tree, story_root, open_branch, nearly_full_branch, saturated_branch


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


def test_seed_decomposition_prompt_uses_three_to_five_target() -> None:
    tree, story_root, _open_branch, _nearly_full_branch, _saturated_branch = _make_tree()

    result = build_seed_decomposition_prompt(
        node=story_root,
        artifact_type="story outline",
    )

    _assert(result.built is True, "seed decomposition prompt should build")
    _assert(
        "Identify the 3 to 5 primary domains needed to address this objective."
        in result.prompt_text,
        "V8.1.3.6 restored germination target wording missing",
    )
    _assert(
        "Identify the 2 to 3 primary domains needed to address this objective."
        not in result.prompt_text,
        "temporary 2 to 3 germination trim should be gone",
    )
    _assert(
        result.prompt_record.metadata.get(
            "v7_13_seed_decomposition_target_domain_range"
        ) == "3-5",
        "V8.1.3.6 restored germination metadata missing",
    )
    


def test_seed_prompt_exposes_width_status() -> None:
    tree, story_root, open_branch, _nearly_full_branch, saturated_branch = _make_tree()
    seed = tree.nodes_by_id["seed"]

    result = build_seed_conductor_prompt(
        seed_node=seed,
        story_outline_node=story_root,
        child_nodes=[open_branch, saturated_branch],
        child_contribution_index=[],
        seed_check_count=1,
        artifact_type="story outline",
        objective_tree=tree,
    )

    prompt = result.prompt_text

    _assert(result.built is True, "seed conductor prompt should build")
    _assert("direct_child_count: 4" in prompt, "open branch count missing")
    _assert("direct_child_count: 6" in prompt, "saturated branch count missing")
    _assert("width_status: open" in prompt, "open width status missing")
    _assert("width_status: saturated" in prompt, "saturated width status missing")
    _assert("WIDEN_AVAILABLE: yes" in prompt, "open WIDEN availability missing")
    _assert("WIDEN_AVAILABLE: no" in prompt, "saturated WIDEN availability missing")
    _assert(
        "If width_status is 'saturated' for the branch" in prompt,
        "Seed WEIGH saturation guidance missing",
    )


def test_widen_under_cap_applies_normally() -> None:
    tree, story_root, open_branch, _nearly_full_branch, _saturated_branch = _make_tree()
    window = SyntheticWindow(tree, story_root)

    parse_result = _parse_seed_conductor_output(
        """
SEED_GROWTH:
OUTCOME: WIDEN
BRANCH: OPEN_BRANCH
TARGET_CHILD: NONE
CHILD: OPEN_NEW_1
PURPOSE: Add one missing open branch area.
CHILD: OPEN_NEW_2
PURPOSE: Add another missing open branch area.
        """,
        story_outline_child_labels=[open_branch.label],
    )
    payload = _payload_from_parse(parse_result)

    before_count = len(open_branch.child_objective_node_ids)
    added_count = window._apply_seed_conductor_payload(payload)

    _assert(parse_result["succeeded"] is True, "WIDEN parse should succeed")
    _assert(added_count == 2, "WIDEN below cap should add two children")
    _assert(
        len(open_branch.child_objective_node_ids) == before_count + 2,
        "WIDEN below cap should mutate target branch",
    )
    _assert(
        len(open_branch.child_objective_node_ids) == 6,
        "WIDEN below cap may fill exactly to cap",
    )
    _assert(payload["v7_11_apply_blocking_flags"] == [], "below-cap WIDEN should not block")


def test_widen_at_cap_blocks_loudly() -> None:
    tree, story_root, _open_branch, _nearly_full_branch, saturated_branch = _make_tree()
    window = SyntheticWindow(tree, story_root)

    parse_result = _parse_seed_conductor_output(
        """
SEED_GROWTH:
OUTCOME: WIDEN
BRANCH: SATURATED_BRANCH
TARGET_CHILD: NONE
CHILD: SHOULD_NOT_CREATE
PURPOSE: This must not be added beyond the cap.
        """,
        story_outline_child_labels=[saturated_branch.label],
    )
    payload = _payload_from_parse(parse_result)

    before_count = len(saturated_branch.child_objective_node_ids)
    before_nodes = len(tree.nodes_by_id)
    added_count = window._apply_seed_conductor_payload(payload)

    _assert(parse_result["succeeded"] is True, "WIDEN parse should succeed")
    _assert(added_count == 0, "WIDEN at cap should add zero children")
    _assert(len(tree.nodes_by_id) == before_nodes, "blocked WIDEN should not mutate tree")
    _assert(
        len(saturated_branch.child_objective_node_ids) == before_count,
        "blocked WIDEN should not mutate branch children",
    )
    _assert(
        payload["v7_11_apply_blocking_flags"]
        == ["v7_13_widen_blocked_branch_width_saturated"],
        "blocked WIDEN should use V7.13 saturation flag",
    )


def test_widen_that_would_cross_cap_blocks_loudly() -> None:
    tree, story_root, _open_branch, nearly_full_branch, _saturated_branch = _make_tree()
    window = SyntheticWindow(tree, story_root)

    parse_result = _parse_seed_conductor_output(
        """
SEED_GROWTH:
OUTCOME: WIDEN
BRANCH: NEARLY_FULL_BRANCH
TARGET_CHILD: NONE
CHILD: OVER_CAP_1
PURPOSE: First over-cap child.
CHILD: OVER_CAP_2
PURPOSE: Second over-cap child.
        """,
        story_outline_child_labels=[nearly_full_branch.label],
    )
    payload = _payload_from_parse(parse_result)

    before_count = len(nearly_full_branch.child_objective_node_ids)
    before_nodes = len(tree.nodes_by_id)
    added_count = window._apply_seed_conductor_payload(payload)

    _assert(parse_result["succeeded"] is True, "WIDEN parse should succeed")
    _assert(added_count == 0, "WIDEN crossing cap should add zero children")
    _assert(len(tree.nodes_by_id) == before_nodes, "blocked over-cap WIDEN should not mutate tree")
    _assert(
        len(nearly_full_branch.child_objective_node_ids) == before_count,
        "blocked over-cap WIDEN should not mutate branch children",
    )
    _assert(
        payload["v7_11_apply_blocking_flags"]
        == ["v7_13_widen_blocked_branch_width_saturated"],
        "over-cap WIDEN should use V7.13 saturation flag",
    )


def test_subdivide_remains_available_on_saturated_branch() -> None:
    tree, story_root, _open_branch, _nearly_full_branch, saturated_branch = _make_tree()
    window = SyntheticWindow(tree, story_root)

    target_child_id = saturated_branch.child_objective_node_ids[0]
    target_child = tree.nodes_by_id[target_child_id]

    parse_result = _parse_seed_conductor_output(
        f"""
SEED_GROWTH:
OUTCOME: {SUBDIVIDE_OUTCOME}
BRANCH: SATURATED_BRANCH
TARGET_CHILD: {target_child.label}
CHILD: DEPTH_CHILD_1
PURPOSE: Add depth under the selected existing child.
CHILD: DEPTH_CHILD_2
PURPOSE: Add another depth child under the selected existing child.
        """,
        story_outline_child_labels=[saturated_branch.label],
    )
    payload = _payload_from_parse(parse_result)

    branch_count_before = len(saturated_branch.child_objective_node_ids)
    target_child_count_before = len(target_child.child_objective_node_ids)
    added_count = window._apply_seed_conductor_payload(payload)

    _assert(parse_result["succeeded"] is True, "SUBDIVIDE parse should succeed")
    _assert(added_count == 2, "SUBDIVIDE on saturated branch should add children")
    _assert(
        len(saturated_branch.child_objective_node_ids) == branch_count_before,
        "SUBDIVIDE should not widen saturated branch",
    )
    _assert(
        len(target_child.child_objective_node_ids) == target_child_count_before + 2,
        "SUBDIVIDE should add depth under target child",
    )
    _assert(
        payload["v7_11_apply_blocking_flags"] == [],
        "SUBDIVIDE on saturated branch should not block",
    )


def run_all() -> None:
    test_seed_decomposition_prompt_uses_three_to_five_target()
    test_seed_prompt_exposes_width_status()
    test_widen_under_cap_applies_normally()
    test_widen_at_cap_blocks_loudly()
    test_widen_that_would_cross_cap_blocks_loudly()
    test_subdivide_remains_available_on_saturated_branch()
    print("PASS: v7_13_chainmail_load_cap_smoke")


if __name__ == "__main__":
    run_all()