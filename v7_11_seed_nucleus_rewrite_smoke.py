from __future__ import annotations

from dataclasses import dataclass, field
from types import MethodType
from typing import Any

from crankshaft_agent_prompt_builder import build_seed_conductor_prompt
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


def _make_tree() -> tuple[SyntheticTree, SyntheticNode, SyntheticNode, SyntheticNode]:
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
            child_objective_node_ids=["branch_conflict"],
        )
    )
    branch = tree.add_node(
        SyntheticNode(
            objective_node_id="branch_conflict",
            label="CONFLICT_AND_ANTAGONISTS",
            description="Develop the conflict and antagonist logic.",
            depth=2,
            parent_objective_node_id=story_root.objective_node_id,
            child_objective_node_ids=["child_antagonist"],
            metadata={
                BRANCH_COMPLETION_STATE_KEY: BRANCH_COMPLETION_STATE_CONTRIBUTED,
            },
        )
    )
    target_child = tree.add_node(
        SyntheticNode(
            objective_node_id="child_antagonist",
            label="ANTAGONIST_MOTIVATION_LAYERS",
            description="Explain the antagonist's layered motivations.",
            depth=3,
            parent_objective_node_id=branch.objective_node_id,
            child_objective_node_ids=[],
            metadata={
                BRANCH_COMPLETION_STATE_KEY: BRANCH_COMPLETION_STATE_CONTRIBUTED,
            },
        )
    )

    return tree, story_root, branch, target_child


def _payload_from_parse(parse_result: dict[str, Any]) -> dict[str, Any]:
    return {
        **parse_result,
        "parse_result": dict(parse_result),
        "target_branch": parse_result.get("target_branch", ""),
        "target_child": parse_result.get("target_child", ""),
        "proposed_children": list(parse_result.get("proposed_children", []) or []),
        "child_count": int(parse_result.get("child_count", 0) or 0),
        "v7_11_weigh_outcome": parse_result.get("v7_11_weigh_outcome", ""),
        "v7_11_seed_mature_no_growth": bool(
            parse_result.get("v7_11_seed_mature_no_growth", False)
        ),
        "v7_11_mature_reason": parse_result.get("v7_11_mature_reason", ""),
        "v7_12_subdivide_existing_child_target_label": parse_result.get(
            "v7_12_subdivide_existing_child_target_label",
            "",
        ),
    }


def test_prompt_nucleus_rewrite_with_v7_12_vocabulary() -> None:
    tree, story_root, branch, target_child = _make_tree()
    seed = tree.nodes_by_id["seed"]

    result = build_seed_conductor_prompt(
        seed_node=seed,
        story_outline_node=story_root,
        child_nodes=[branch],
        child_contribution_index=[
            {
                "v5_73_child_contribution": True,
                "contributing_child_label": branch.label,
                "summary": "Conflict logic has been developed at a high level.",
            }
        ],
        seed_check_count=3,
        artifact_type="story outline",
        objective_tree=tree,
    )

    _assert(result.built, "seed conductor prompt should build")
    prompt = result.prompt_text

    mature_index = prompt.index("(a) MATURE")
    subdivide_index = prompt.index("(b) SUBDIVIDE_EXISTING_CHILD")
    widen_index = prompt.index("(c) WIDEN")

    _assert(
        mature_index < subdivide_index < widen_index,
        "MATURE / SUBDIVIDE_EXISTING_CHILD / WIDEN must appear in order",
    )
    _assert(
        "DEEPEN" not in prompt,
        "old DEEPEN token should not appear in the Seed prompt",
    )
    _assert(
        "Do not skip to WIDEN by default." in prompt,
        "WIDEN default warning missing",
    )
    _assert(
        "SUBDIVIDE_EXISTING_CHILD requires an existing child to" in prompt,
        "SUBDIVIDE_EXISTING_CHILD availability warning missing",
    )
    _assert(
        "SUBDIVIDE_EXISTING_CHILD is not available" in prompt,
        "missing no-existing-child guidance for subdivide outcome",
    )
    _assert(
        "use WIDEN instead" in prompt,
        "missing WIDEN guidance when no existing child can be targeted",
    )
    _assert(
        "WIDEN still adds a real layer to the tree in this case." in prompt,
        "missing WIDEN real-layer clarification",
    )
    _assert(
        "WIDEN may still increase the tree's overall depth by one level" in prompt,
        "missing WIDEN depth clarification",
    )
    _assert(
        "do not read WIDEN as meaning shallow" in prompt,
        "missing WIDEN shallow-language warning",
    )
    _assert(
        "SEED_GROWTH: NONE" in prompt,
        "MATURE no-growth output rule missing",
    )
    _assert(
        "OUTCOME: [SUBDIVIDE_EXISTING_CHILD or WIDEN]" in prompt,
        "OUTCOME-bearing output rule missing",
    )
    _assert(
        "TARGET_CHILD: [existing child label if OUTCOME is SUBDIVIDE_EXISTING_CHILD, else NONE]"
        in prompt,
        "TARGET_CHILD output rule missing",
    )
    _assert(
        "existing_children:" in prompt,
        "V7.10 existing_children visibility missing",
    )
    _assert(
        target_child.label in prompt,
        "existing child label should be visible to Seed",
    )
    _assert(
        "Do NOT propose a child that duplicates one of them" in prompt,
        "V7.10 no-duplicate framing missing",
    )

    metadata = result.prompt_record.metadata
    _assert(metadata["v7_10_existing_children_shown"] is True, "V7.10 flag missing")
    _assert(metadata["v7_10_no_duplicate_framing"] is True, "V7.10 duplicate flag missing")
    _assert(metadata["v7_10_same_parent_duplicate_scope"] is True, "V7.10 scope flag missing")
    _assert(metadata["v7_11_seed_nucleus_rewrite"] is True, "V7.11 metadata missing")
    _assert(metadata["v7_11_weigh_outcome_required"] is True, "V7.11 outcome flag missing")
    _assert(metadata["v7_11_supports_mature_no_growth"] is True, "V7.11 MATURE flag missing")
    _assert(
        metadata["v7_12_supports_subdivide_existing_child_target"] is True,
        "V7.12 subdivide target flag missing",
    )


def test_parse_mature_none() -> None:
    parse_result = _parse_seed_conductor_output(
        """
SEED_GROWTH: NONE
REASON: CONFLICT_AND_ANTAGONISTS and THEMES_AND_SYMBOLISM already look mature.
        """,
        story_outline_child_labels=["CONFLICT_AND_ANTAGONISTS"],
    )

    _assert(parse_result["succeeded"] is True, "MATURE parse should succeed")
    _assert(parse_result["v7_11_weigh_outcome"] == "MATURE", "MATURE outcome missing")
    _assert(
        parse_result["v7_11_seed_mature_no_growth"] is True,
        "MATURE no-growth flag missing",
    )
    _assert(parse_result["child_count"] == 0, "MATURE should add no children")
    _assert(parse_result["proposed_children"] == [], "MATURE should have no child proposals")
    _assert(parse_result["blocking_flags"] == [], "MATURE should not block")


def test_apply_mature_none_success_no_growth() -> None:
    tree, story_root, branch, _target_child = _make_tree()
    window = SyntheticWindow(tree, story_root)

    parse_result = _parse_seed_conductor_output(
        """
SEED_GROWTH: NONE
REASON: CONFLICT_AND_ANTAGONISTS is mature for this cycle.
        """,
        story_outline_child_labels=[branch.label],
    )
    payload = _payload_from_parse(parse_result)

    before_count = len(tree.nodes_by_id)
    added_count = window._apply_seed_conductor_payload(payload)

    _assert(added_count == 0, "MATURE should add zero children")
    _assert(len(tree.nodes_by_id) == before_count, "MATURE should not mutate tree")
    _assert(
        payload["v7_11_seed_mature_no_growth"] is True,
        "MATURE payload flag should be preserved",
    )
    _assert(
        payload["v7_11_apply_blocking_flags"] == [],
        "MATURE should not create apply blocking flags",
    )


def test_parse_subdivide_existing_child() -> None:
    tree, story_root, branch, target_child = _make_tree()

    parse_result = _parse_seed_conductor_output(
        f"""
SEED_GROWTH:
OUTCOME: {SUBDIVIDE_OUTCOME}
BRANCH: CONFLICT_AND_ANTAGONISTS
TARGET_CHILD: ANTAGONIST_MOTIVATION_LAYERS
CHILD: ANTAGONIST_BACKSTORY_PRESSURE
PURPOSE: Define formative pressures behind the antagonist's worldview.
CHILD: ANTAGONIST_MORAL_JUSTIFICATION
PURPOSE: Define how the antagonist justifies their choices.
        """,
        story_outline_child_labels=[branch.label],
    )

    _assert(parse_result["succeeded"] is True, "SUBDIVIDE parse should succeed")
    _assert(
        parse_result["v7_11_weigh_outcome"] == SUBDIVIDE_OUTCOME,
        "SUBDIVIDE outcome should be preserved",
    )
    _assert(
        parse_result["target_child"] == "ANTAGONIST_MOTIVATION_LAYERS",
        "TARGET_CHILD should be parsed",
    )
    _assert(
        parse_result["v7_12_subdivide_existing_child_target_label"]
        == "ANTAGONIST_MOTIVATION_LAYERS",
        "V7.12 subdivide target label should be captured",
    )
    _assert(parse_result["child_count"] == 2, "SUBDIVIDE should parse two children")
    _assert(tree.nodes_by_id[target_child.objective_node_id] is target_child, "tree fixture sanity")


def test_apply_subdivide_existing_child_attaches_under_target_child() -> None:
    tree, story_root, branch, target_child = _make_tree()
    window = SyntheticWindow(tree, story_root)

    parse_result = _parse_seed_conductor_output(
        f"""
SEED_GROWTH:
OUTCOME: {SUBDIVIDE_OUTCOME}
BRANCH: CONFLICT_AND_ANTAGONISTS
TARGET_CHILD: ANTAGONIST_MOTIVATION_LAYERS
CHILD: ANTAGONIST_BACKSTORY_PRESSURE
PURPOSE: Define formative pressures behind the antagonist's worldview.
CHILD: ANTAGONIST_MORAL_JUSTIFICATION
PURPOSE: Define how the antagonist justifies their choices.
        """,
        story_outline_child_labels=[branch.label],
    )
    payload = _payload_from_parse(parse_result)

    branch_children_before = list(branch.child_objective_node_ids)
    target_children_before = list(target_child.child_objective_node_ids)

    added_count = window._apply_seed_conductor_payload(payload)

    _assert(parse_result["succeeded"] is True, "SUBDIVIDE parse should succeed")
    _assert(added_count == 2, "SUBDIVIDE should add two children")
    _assert(
        branch.child_objective_node_ids == branch_children_before,
        "SUBDIVIDE should not add direct children to the branch",
    )
    _assert(
        len(target_child.child_objective_node_ids)
        == len(target_children_before) + 2,
        "SUBDIVIDE should attach children under TARGET_CHILD",
    )

    created_labels = [
        tree.nodes_by_id[child_id].label
        for child_id in target_child.child_objective_node_ids
        if child_id not in target_children_before
    ]
    _assert(
        created_labels == [
            "ANTAGONIST_BACKSTORY_PRESSURE",
            "ANTAGONIST_MORAL_JUSTIFICATION",
        ],
        "SUBDIVIDE created labels mismatch",
    )
    _assert(
        payload["v7_12_subdivide_existing_child_target"]["node_id"]
        == target_child.objective_node_id,
        "SUBDIVIDE target child node id not captured",
    )
    _assert(
        payload["v7_11_apply_blocking_flags"] == [],
        "valid SUBDIVIDE should not block",
    )


def test_apply_widen_attaches_under_branch() -> None:
    tree, story_root, branch, target_child = _make_tree()
    window = SyntheticWindow(tree, story_root)

    parse_result = _parse_seed_conductor_output(
        """
SEED_GROWTH:
OUTCOME: WIDEN
BRANCH: CONFLICT_AND_ANTAGONISTS
TARGET_CHILD: NONE
CHILD: CONFLICT_ESCALATION_DYNAMICS
PURPOSE: Define how conflict escalates across the story.
CHILD: MORAL_AMBIGUITY_IN_CONFLICT
PURPOSE: Define the ethical ambiguity around the conflict.
        """,
        story_outline_child_labels=[branch.label],
    )
    payload = _payload_from_parse(parse_result)

    branch_children_before = list(branch.child_objective_node_ids)
    target_children_before = list(target_child.child_objective_node_ids)

    added_count = window._apply_seed_conductor_payload(payload)

    _assert(parse_result["succeeded"] is True, "WIDEN parse should succeed")
    _assert(added_count == 2, "WIDEN should add two children")
    _assert(
        len(branch.child_objective_node_ids) == len(branch_children_before) + 2,
        "WIDEN should attach direct children under branch",
    )
    _assert(
        target_child.child_objective_node_ids == target_children_before,
        "WIDEN should not mutate existing child",
    )

    created_labels = [
        tree.nodes_by_id[child_id].label
        for child_id in branch.child_objective_node_ids
        if child_id not in branch_children_before
    ]
    _assert(
        created_labels == [
            "CONFLICT_ESCALATION_DYNAMICS",
            "MORAL_AMBIGUITY_IN_CONFLICT",
        ],
        "WIDEN created labels mismatch",
    )
    _assert(
        payload["v7_11_apply_blocking_flags"] == [],
        "valid WIDEN should not block",
    )


def test_unresolvable_subdivide_fails_loudly_without_widen_fallback() -> None:
    tree, story_root, branch, target_child = _make_tree()
    window = SyntheticWindow(tree, story_root)

    parse_result = _parse_seed_conductor_output(
        f"""
SEED_GROWTH:
OUTCOME: {SUBDIVIDE_OUTCOME}
BRANCH: CONFLICT_AND_ANTAGONISTS
TARGET_CHILD: NOT_A_REAL_CHILD
CHILD: SHOULD_NOT_BE_CREATED
PURPOSE: This must not be silently widened.
        """,
        story_outline_child_labels=[branch.label],
    )
    payload = _payload_from_parse(parse_result)

    branch_children_before = list(branch.child_objective_node_ids)
    target_children_before = list(target_child.child_objective_node_ids)
    node_count_before = len(tree.nodes_by_id)

    added_count = window._apply_seed_conductor_payload(payload)

    _assert(
        parse_result["succeeded"] is True,
        "bad SUBDIVIDE target is an apply failure",
    )
    _assert(added_count == 0, "unresolvable SUBDIVIDE should add zero children")
    _assert(len(tree.nodes_by_id) == node_count_before, "bad SUBDIVIDE should not mutate tree")
    _assert(
        branch.child_objective_node_ids == branch_children_before,
        "bad SUBDIVIDE must not fall back to WIDEN under branch",
    )
    _assert(
        target_child.child_objective_node_ids == target_children_before,
        "bad SUBDIVIDE should not mutate existing child",
    )
    _assert(
        payload["v7_11_apply_blocking_flags"]
        == ["v7_12_subdivide_existing_child_unresolvable_target_child"],
        "bad SUBDIVIDE should fail loudly with clear V7.12 reason",
    )


def test_missing_outcome_fails_parse_loudly() -> None:
    parse_result = _parse_seed_conductor_output(
        """
SEED_GROWTH:
BRANCH: CONFLICT_AND_ANTAGONISTS
CHILD: SHOULD_NOT_PARSE
PURPOSE: Missing OUTCOME should not fall back to old WIDEN behavior.
        """,
        story_outline_child_labels=["CONFLICT_AND_ANTAGONISTS"],
    )

    _assert(parse_result["succeeded"] is False, "missing OUTCOME should fail")
    _assert(
        "v7_11_missing_weigh_outcome" in parse_result["blocking_flags"],
        "missing OUTCOME blocking flag absent",
    )
    _assert(
        parse_result["proposed_children"] == [],
        "failed parse should not preserve child proposals",
    )


def test_old_deepen_token_fails_parse_loudly() -> None:
    parse_result = _parse_seed_conductor_output(
        """
SEED_GROWTH:
OUTCOME: DEEPEN
BRANCH: CONFLICT_AND_ANTAGONISTS
TARGET_CHILD: ANTAGONIST_MOTIVATION_LAYERS
CHILD: SHOULD_NOT_PARSE
PURPOSE: Old token should no longer be accepted.
        """,
        story_outline_child_labels=["CONFLICT_AND_ANTAGONISTS"],
    )

    _assert(parse_result["succeeded"] is False, "old DEEPEN token should fail")
    _assert(
        "v7_12_invalid_weigh_outcome" in parse_result["blocking_flags"],
        "old DEEPEN token should fail with V7.12 invalid outcome flag",
    )
    _assert(
        parse_result["proposed_children"] == [],
        "failed DEEPEN parse should not preserve child proposals",
    )


def run_all() -> None:
    test_prompt_nucleus_rewrite_with_v7_12_vocabulary()
    test_parse_mature_none()
    test_apply_mature_none_success_no_growth()
    test_parse_subdivide_existing_child()
    test_apply_subdivide_existing_child_attaches_under_target_child()
    test_apply_widen_attaches_under_branch()
    test_unresolvable_subdivide_fails_loudly_without_widen_fallback()
    test_missing_outcome_fails_parse_loudly()
    test_old_deepen_token_fails_parse_loudly()
    print("PASS: v7_11_seed_nucleus_rewrite_smoke")


if __name__ == "__main__":
    run_all()