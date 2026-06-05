from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional


# ============================================================
# PROJECT CRANKSHAFT V5.19.1
# GENERIC NODE-FAMILY ROLE RESOLVER
# ============================================================
#
# What this module does:
# - Given any ObjectiveTree node, resolve its local family position.
# - Identify its immediate parent, immediate children, siblings, depth, and
#   generic role flags.
# - Describe packet input/output expectations for later any-node hierarchy
#   behavior.
#
# What this module does NOT do:
# - It does not run child packet generation.
# - It does not run parent consumption.
# - It does not build packets.
# - It does not execute providers/models.
# - It does not create RuntimeTasks.
# - It does not mutate RuntimeTopology.
# - It does not change ObjectiveTree structure.
# - It does not execute leaf tasks.
# - It does not call live Ollama.
# - It does not route or control Artificial Judgment.


OBJECTIVE_AGENT_NODE_FAMILY_RESOLVER_VERSION = (
    "v5_19_1_generic_node_family_role_resolver"
)

OBJECTIVE_AGENT_NODE_FAMILY_ROLE_ROOT = "root"
OBJECTIVE_AGENT_NODE_FAMILY_ROLE_PARENT = "parent"
OBJECTIVE_AGENT_NODE_FAMILY_ROLE_CHILD = "child"
OBJECTIVE_AGENT_NODE_FAMILY_ROLE_LEAF_PARENTLESS = "leaf_parentless"
OBJECTIVE_AGENT_NODE_FAMILY_ROLE_INTERMEDIATE = "intermediate"
OBJECTIVE_AGENT_NODE_FAMILY_ROLE_WORKSTREAM = "workstream"
OBJECTIVE_AGENT_NODE_FAMILY_ROLE_TERMINAL_CHILD = "terminal_child"


@dataclass(frozen=True)
class ObjectiveAgentNodeFamilyMember:
    node_id: str
    label: str
    depth: int = 0
    child_count: int = 0

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentNodeFamilyRoleProfile:
    selected_node_id: str
    selected_node_label: str

    is_root: bool = False
    has_parent: bool = False
    has_children: bool = False
    has_siblings: bool = False

    can_consume_child_packets: bool = False
    can_packetize_upward: bool = False
    can_receive_downhill_questions: bool = False
    can_send_downhill_questions: bool = False

    role_labels: list[str] = field(default_factory=list)

    packet_input_expectation: str = ""
    packet_output_expectation: str = ""
    downhill_question_expectation: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentNodeFamilyResolution:
    version: str
    resolved: bool

    tree_id: str
    selected_node_id: str
    selected_node_label: str

    selected_depth: int = 0

    parent: Optional[ObjectiveAgentNodeFamilyMember] = None
    children: list[ObjectiveAgentNodeFamilyMember] = field(default_factory=list)
    siblings: list[ObjectiveAgentNodeFamilyMember] = field(default_factory=list)

    ancestor_path: list[ObjectiveAgentNodeFamilyMember] = field(default_factory=list)

    immediate_parent_node_id: str = ""
    immediate_child_node_ids: list[str] = field(default_factory=list)
    sibling_node_ids: list[str] = field(default_factory=list)

    immediate_child_count: int = 0
    sibling_count: int = 0
    ancestor_count: int = 0

    role_profile: Optional[ObjectiveAgentNodeFamilyRoleProfile] = None

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)

        if self.parent is not None:
            payload["parent"] = self.parent.to_dict()

        if self.role_profile is not None:
            payload["role_profile"] = self.role_profile.to_dict()

        payload["children"] = [child.to_dict() for child in self.children]
        payload["siblings"] = [sibling.to_dict() for sibling in self.siblings]
        payload["ancestor_path"] = [ancestor.to_dict() for ancestor in self.ancestor_path]

        return payload


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _tree_id(tree: Any) -> str:
    return _clean_text(getattr(tree, "tree_id", ""))


def _child_ids(node: Any) -> list[str]:
    return list(getattr(node, "child_objective_node_ids", []) or [])


def _node_label(tree: Any, node_id: str) -> str:
    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        return ""

    if node_id not in tree.nodes_by_id:
        return ""

    node = tree.get_node(node_id)

    return _clean_text(getattr(node, "label", "")) or node_id


def _make_member(tree: Any, node_id: str, depth: int = 0) -> ObjectiveAgentNodeFamilyMember:
    node = tree.get_node(node_id)

    return ObjectiveAgentNodeFamilyMember(
        node_id=node_id,
        label=_node_label(tree, node_id),
        depth=depth,
        child_count=len(_child_ids(node)),
    )


def find_immediate_parent_node_id(
    *,
    tree: Any,
    selected_node_id: str,
) -> str:
    """
    Find the immediate parent by scanning ObjectiveTree child lists.

    This avoids relying on any one stored parent pointer shape.
    """

    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        return ""

    cleaned_selected_id = _clean_text(selected_node_id)

    for candidate_id, candidate_node in tree.nodes_by_id.items():
        if cleaned_selected_id in _child_ids(candidate_node):
            return candidate_id

    return ""


def find_root_node_ids(tree: Any) -> list[str]:
    """
    Return nodes that are not listed as a child of any other node.
    """

    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        return []

    all_node_ids = set(tree.nodes_by_id.keys())
    child_node_ids: set[str] = set()

    for node in tree.nodes_by_id.values():
        child_node_ids.update(_child_ids(node))

    return sorted(all_node_ids - child_node_ids)


def calculate_node_depth(
    *,
    tree: Any,
    selected_node_id: str,
) -> int:
    """
    Calculate depth by walking parent pointers discovered from child lists.

    Root depth is 0.
    """

    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        return 0

    cleaned_selected_id = _clean_text(selected_node_id)

    if cleaned_selected_id not in tree.nodes_by_id:
        return 0

    depth = 0
    seen: set[str] = set()
    current_id = cleaned_selected_id

    while current_id and current_id not in seen:
        seen.add(current_id)
        parent_id = find_immediate_parent_node_id(
            tree=tree,
            selected_node_id=current_id,
        )

        if not parent_id:
            break

        depth += 1
        current_id = parent_id

    return depth


def build_ancestor_path(
    *,
    tree: Any,
    selected_node_id: str,
) -> list[ObjectiveAgentNodeFamilyMember]:
    """
    Build ancestor path from root-ish ancestor down to immediate parent.
    """

    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        return []

    cleaned_selected_id = _clean_text(selected_node_id)

    if cleaned_selected_id not in tree.nodes_by_id:
        return []

    ancestors_reversed: list[str] = []
    seen: set[str] = set()
    current_id = cleaned_selected_id

    while current_id and current_id not in seen:
        seen.add(current_id)
        parent_id = find_immediate_parent_node_id(
            tree=tree,
            selected_node_id=current_id,
        )

        if not parent_id:
            break

        ancestors_reversed.append(parent_id)
        current_id = parent_id

    ancestor_ids = list(reversed(ancestors_reversed))

    return [
        _make_member(
            tree,
            ancestor_id,
            depth=calculate_node_depth(tree=tree, selected_node_id=ancestor_id),
        )
        for ancestor_id in ancestor_ids
    ]


def build_node_family_role_profile(
    *,
    selected_node_id: str,
    selected_node_label: str,
    selected_depth: int,
    has_parent: bool,
    has_children: bool,
    has_siblings: bool,
) -> ObjectiveAgentNodeFamilyRoleProfile:
    role_labels: list[str] = []

    if not has_parent:
        role_labels.append(OBJECTIVE_AGENT_NODE_FAMILY_ROLE_ROOT)

    if has_children:
        role_labels.append(OBJECTIVE_AGENT_NODE_FAMILY_ROLE_PARENT)

    if has_parent:
        role_labels.append(OBJECTIVE_AGENT_NODE_FAMILY_ROLE_CHILD)

    if has_parent and has_children:
        role_labels.append(OBJECTIVE_AGENT_NODE_FAMILY_ROLE_INTERMEDIATE)
        role_labels.append(OBJECTIVE_AGENT_NODE_FAMILY_ROLE_WORKSTREAM)

    if has_parent and not has_children:
        role_labels.append(OBJECTIVE_AGENT_NODE_FAMILY_ROLE_TERMINAL_CHILD)

    if not has_parent and not has_children:
        role_labels.append(OBJECTIVE_AGENT_NODE_FAMILY_ROLE_LEAF_PARENTLESS)

    can_consume_child_packets = has_children
    can_packetize_upward = has_parent
    can_receive_downhill_questions = has_parent
    can_send_downhill_questions = has_children

    if has_children:
        packet_input_expectation = (
            "Node may consume trusted packets from immediate children only."
        )
    else:
        packet_input_expectation = (
            "Node has no immediate children to consume as child-packet inputs."
        )

    if has_parent:
        packet_output_expectation = (
            "Node may produce an upward packet for its immediate parent."
        )
    else:
        packet_output_expectation = (
            "Node has no immediate parent; upward packet output is root-level/final."
        )

    if has_children:
        downhill_question_expectation = (
            "Node may send structured downhill questions to immediate children later."
        )
    else:
        downhill_question_expectation = (
            "Node cannot send downhill questions because it has no immediate children."
        )

    return ObjectiveAgentNodeFamilyRoleProfile(
        selected_node_id=selected_node_id,
        selected_node_label=selected_node_label,
        is_root=not has_parent,
        has_parent=has_parent,
        has_children=has_children,
        has_siblings=has_siblings,
        can_consume_child_packets=can_consume_child_packets,
        can_packetize_upward=can_packetize_upward,
        can_receive_downhill_questions=can_receive_downhill_questions,
        can_send_downhill_questions=can_send_downhill_questions,
        role_labels=role_labels,
        packet_input_expectation=packet_input_expectation,
        packet_output_expectation=packet_output_expectation,
        downhill_question_expectation=downhill_question_expectation,
    )


def resolve_objective_agent_node_family(
    *,
    tree: Any,
    selected_node_id: str,
) -> ObjectiveAgentNodeFamilyResolution:
    """
    Resolve local family context for any selected ObjectiveTree node.

    This is read-only. It does not mutate the tree or agent state.
    """

    cleaned_selected_id = _clean_text(selected_node_id)

    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        return ObjectiveAgentNodeFamilyResolution(
            version=OBJECTIVE_AGENT_NODE_FAMILY_RESOLVER_VERSION,
            resolved=False,
            tree_id="",
            selected_node_id=cleaned_selected_id,
            selected_node_label="",
            message="Cannot resolve node family: ObjectiveTree is missing.",
            blocking_flags=["missing_objective_tree"],
        )

    if cleaned_selected_id not in tree.nodes_by_id:
        return ObjectiveAgentNodeFamilyResolution(
            version=OBJECTIVE_AGENT_NODE_FAMILY_RESOLVER_VERSION,
            resolved=False,
            tree_id=_tree_id(tree),
            selected_node_id=cleaned_selected_id,
            selected_node_label="",
            message="Cannot resolve node family: selected node missing.",
            blocking_flags=["selected_node_missing"],
        )

    selected_node = tree.get_node(cleaned_selected_id)
    selected_label = _node_label(tree, cleaned_selected_id)
    selected_depth = calculate_node_depth(
        tree=tree,
        selected_node_id=cleaned_selected_id,
    )

    parent_id = find_immediate_parent_node_id(
        tree=tree,
        selected_node_id=cleaned_selected_id,
    )

    parent_member = (
        _make_member(
            tree,
            parent_id,
            depth=calculate_node_depth(tree=tree, selected_node_id=parent_id),
        )
        if parent_id
        else None
    )

    child_ids = _child_ids(selected_node)

    child_members = [
        _make_member(
            tree,
            child_id,
            depth=calculate_node_depth(tree=tree, selected_node_id=child_id),
        )
        for child_id in child_ids
        if child_id in tree.nodes_by_id
    ]

    sibling_ids: list[str] = []

    if parent_id:
        parent_node = tree.get_node(parent_id)
        sibling_ids = [
            child_id
            for child_id in _child_ids(parent_node)
            if child_id != cleaned_selected_id and child_id in tree.nodes_by_id
        ]

    sibling_members = [
        _make_member(
            tree,
            sibling_id,
            depth=calculate_node_depth(tree=tree, selected_node_id=sibling_id),
        )
        for sibling_id in sibling_ids
    ]

    ancestor_path = build_ancestor_path(
        tree=tree,
        selected_node_id=cleaned_selected_id,
    )

    role_profile = build_node_family_role_profile(
        selected_node_id=cleaned_selected_id,
        selected_node_label=selected_label,
        selected_depth=selected_depth,
        has_parent=bool(parent_id),
        has_children=bool(child_members),
        has_siblings=bool(sibling_members),
    )

    warning_flags: list[str] = []

    missing_child_refs = [
        child_id
        for child_id in child_ids
        if child_id not in tree.nodes_by_id
    ]

    if missing_child_refs:
        warning_flags.extend(
            f"missing_child_ref:{child_id}"
            for child_id in missing_child_refs
        )

    return ObjectiveAgentNodeFamilyResolution(
        version=OBJECTIVE_AGENT_NODE_FAMILY_RESOLVER_VERSION,
        resolved=True,
        tree_id=_tree_id(tree),
        selected_node_id=cleaned_selected_id,
        selected_node_label=selected_label,
        selected_depth=selected_depth,
        parent=parent_member,
        children=child_members,
        siblings=sibling_members,
        ancestor_path=ancestor_path,
        immediate_parent_node_id=parent_id,
        immediate_child_node_ids=[member.node_id for member in child_members],
        sibling_node_ids=[member.node_id for member in sibling_members],
        immediate_child_count=len(child_members),
        sibling_count=len(sibling_members),
        ancestor_count=len(ancestor_path),
        role_profile=role_profile,
        message=(
            f"{selected_label} node family resolved: "
            f"parent={bool(parent_member)}, "
            f"children={len(child_members)}, "
            f"siblings={len(sibling_members)}, "
            f"depth={selected_depth}."
        ),
        warning_flags=warning_flags,
        blocking_flags=[],
    )


def format_objective_agent_node_family_resolution(
    resolution: ObjectiveAgentNodeFamilyResolution,
) -> str:
    lines = [
        "OBJECTIVEAGENT NODE FAMILY RESOLUTION",
        "=====================================",
        f"Version: {resolution.version}",
        f"Resolved: {resolution.resolved}",
        f"Tree: {resolution.tree_id}",
        f"Selected: {resolution.selected_node_label} [{resolution.selected_node_id}]",
        f"Depth: {resolution.selected_depth}",
        f"Immediate parent: {resolution.immediate_parent_node_id}",
        f"Immediate children: {resolution.immediate_child_count}",
        f"Siblings: {resolution.sibling_count}",
        f"Ancestors: {resolution.ancestor_count}",
    ]

    if resolution.message:
        lines.extend(["", "Message:", resolution.message])

    if resolution.role_profile is not None:
        profile = resolution.role_profile
        lines.extend(
            [
                "",
                "Role profile:",
                f"- is_root: {profile.is_root}",
                f"- has_parent: {profile.has_parent}",
                f"- has_children: {profile.has_children}",
                f"- has_siblings: {profile.has_siblings}",
                f"- role_labels: {', '.join(profile.role_labels)}",
                f"- can_consume_child_packets: {profile.can_consume_child_packets}",
                f"- can_packetize_upward: {profile.can_packetize_upward}",
                f"- can_receive_downhill_questions: {profile.can_receive_downhill_questions}",
                f"- can_send_downhill_questions: {profile.can_send_downhill_questions}",
            ]
        )

    if resolution.parent is not None:
        lines.extend(
            [
                "",
                "Parent:",
                f"- {resolution.parent.label} [{resolution.parent.node_id}]",
            ]
        )

    if resolution.children:
        lines.extend(["", "Children:"])
        lines.extend(
            f"- {child.label} [{child.node_id}] child_count={child.child_count}"
            for child in resolution.children
        )

    if resolution.siblings:
        lines.extend(["", "Siblings:"])
        lines.extend(
            f"- {sibling.label} [{sibling.node_id}] child_count={sibling.child_count}"
            for sibling in resolution.siblings
        )

    if resolution.ancestor_path:
        lines.extend(["", "Ancestor path:"])
        lines.extend(
            f"- depth {ancestor.depth}: {ancestor.label} [{ancestor.node_id}]"
            for ancestor in resolution.ancestor_path
        )

    if resolution.warning_flags:
        lines.extend(["", "Warnings:"])
        lines.extend(f"- {flag}" for flag in resolution.warning_flags)

    if resolution.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in resolution.blocking_flags)

    return "\n".join(lines).strip()
