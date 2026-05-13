from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Optional


VISUAL_SKELETON_MODEL_VERSION = "v5_4_1_selected_path_visual_map_model"

BAND_ROOT_GRANDPARENT = "root_grandparent"
BAND_PARENT_WORKSTREAM = "parent_workstream"
BAND_CHILD_OBJECTIVE = "child_objective"
BAND_LEAF_CANDIDATE = "leaf_candidate"

BAND_ORDER = [
    BAND_ROOT_GRANDPARENT,
    BAND_PARENT_WORKSTREAM,
    BAND_CHILD_OBJECTIVE,
    BAND_LEAF_CANDIDATE,
]

BAND_LABELS = {
    BAND_ROOT_GRANDPARENT: "Root / Grandparent",
    BAND_PARENT_WORKSTREAM: "Parent / Workstream",
    BAND_CHILD_OBJECTIVE: "Child Objective",
    BAND_LEAF_CANDIDATE: "Leaf / One-Shot Candidate",
}


@dataclass(frozen=True)
class ObjectiveTreeVisualNode:
    """
    V5.4.1 selected-path visual node record.

    Display model only. This does not mutate ObjectiveTree, RuntimeTopology,
    ParentOrchestration, RuntimeTasks, or execution state.
    """

    objective_node_id: str
    label: str
    depth: int
    status: str
    structural_level: str
    display_role_hint: str
    parent_objective_node_id: Optional[str]
    child_count: int
    sibling_count: int
    sibling_index: int
    is_selected: bool
    is_in_selected_path: bool
    is_direct_child_of_selected: bool
    is_leaf_candidate: bool
    visual_shape: str
    compact_id: str
    role_badges: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class ObjectiveTreeVisualBand:
    """
    One visible selected-path map band.

    The selected-path map is not a full graph layout. Each band shows the
    selected lineage node's siblings, or the selected node's direct descendants
    when looking one level below the selected node.
    """

    band_id: str
    label: str
    depth: int
    nodes: list[ObjectiveTreeVisualNode]
    selected_node_id: Optional[str]
    path_node_id: Optional[str]
    empty_message: str = ""

    @property
    def node_count(self) -> int:
        return len(self.nodes)


@dataclass(frozen=True)
class ObjectiveTreeSelectedPathVisualMap:
    """
    V5.4.1 selected-path visual map model.

    This is a focused visual browser model for the currently selected
    ObjectiveTree path. It is intentionally not a force-directed graph, full
    node-link engine, runtime topology, or execution model.
    """

    model_version: str
    tree_id: str
    tree_label: str
    root_node_id: Optional[str]
    selected_node_id: Optional[str]
    selected_label: str
    selected_depth: int
    lineage_node_ids: list[str]
    lineage_labels: list[str]
    bands: list[ObjectiveTreeVisualBand]
    direct_descendant_node_ids: list[str]
    selected_path_summary: str
    notes: list[str] = field(default_factory=list)

    def get_band(self, band_id: str) -> Optional[ObjectiveTreeVisualBand]:
        for band in self.bands:
            if band.band_id == band_id:
                return band

        return None


def _node_id(node: Any) -> str:
    return str(getattr(node, "objective_node_id", "") or "")


def _node_label(node: Any) -> str:
    return str(getattr(node, "label", "") or "")


def _node_depth(node: Any) -> int:
    try:
        return max(0, int(getattr(node, "depth", 0)))
    except (TypeError, ValueError):
        return 0


def _node_status(node: Any) -> str:
    return str(getattr(node, "status", "") or "unknown")


def _node_parent_id(node: Any) -> Optional[str]:
    parent_id = getattr(node, "parent_objective_node_id", None)

    if parent_id:
        return str(parent_id)

    return None


def _node_child_ids(node: Any) -> list[str]:
    return [
        str(child_id)
        for child_id in list(getattr(node, "child_objective_node_ids", []) or [])
        if child_id
    ]


def _tree_nodes_by_id(tree: Any) -> dict[str, Any]:
    nodes = getattr(tree, "nodes_by_id", {}) or {}

    if isinstance(nodes, dict):
        return nodes

    return {}


def _tree_get_node(tree: Any, objective_node_id: str) -> Any:
    if hasattr(tree, "get_node"):
        return tree.get_node(objective_node_id)

    return _tree_nodes_by_id(tree)[objective_node_id]


def _tree_root_node(tree: Any) -> Any:
    if hasattr(tree, "get_root_node"):
        return tree.get_root_node()

    nodes = _tree_nodes_by_id(tree)

    for node in nodes.values():
        if _node_parent_id(node) is None:
            return node

    return None


def compact_objective_node_id(objective_node_id: str, *, max_prefix: int = 18) -> str:
    node_id = str(objective_node_id or "")

    if not node_id:
        return "none"

    if len(node_id) <= max_prefix:
        return node_id

    return f"{node_id[:max_prefix]}..."


def structural_level_for_depth(depth: int) -> str:
    """
    V5.4.1 four-band display scaffold.

    This is display language, not permanent execution semantics. Later versions
    may allow leaf-style task candidates under different objective levels.
    """

    try:
        normalized_depth = max(0, int(depth))
    except (TypeError, ValueError):
        normalized_depth = 0

    if normalized_depth == 0:
        return "Root / Grandparent"

    if normalized_depth == 1:
        return "Parent / Workstream"

    if normalized_depth == 2:
        return "Child Objective"

    return "Leaf / One-Shot Candidate"


def band_id_for_depth(depth: int) -> str:
    try:
        normalized_depth = max(0, int(depth))
    except (TypeError, ValueError):
        normalized_depth = 0

    if normalized_depth == 0:
        return BAND_ROOT_GRANDPARENT

    if normalized_depth == 1:
        return BAND_PARENT_WORKSTREAM

    if normalized_depth == 2:
        return BAND_CHILD_OBJECTIVE

    return BAND_LEAF_CANDIDATE


def display_role_hint_for_node(node: Any) -> str:
    depth = _node_depth(node)
    child_count = len(_node_child_ids(node))

    if depth == 0:
        return "Top-level project frame / grandparent context"

    if depth == 1:
        if child_count > 0:
            return "Parent workstream with visible child objectives"
        return "Parent workstream candidate; can be decomposed"

    if depth == 2:
        if child_count > 0:
            return "Child objective with visible lower-level candidates"
        return "Child objective candidate; may later produce leaf tasks"

    if child_count > 0:
        return "Deep objective node with further descendants"

    return "Leaf / bounded one-shot task candidate"


def visual_shape_for_node(node: Any) -> str:
    depth = _node_depth(node)
    child_count = len(_node_child_ids(node))

    if depth >= 3 or child_count == 0:
        return "triangle"

    return "circle"


def is_leaf_candidate_node(node: Any) -> bool:
    """
    Display-only leaf candidate inference.

    For V5.4, leaf does not mean new execution semantics. It only marks a
    bounded terminal-looking candidate in the visual skeleton.
    """

    depth = _node_depth(node)
    child_count = len(_node_child_ids(node))

    return depth >= 3 or child_count == 0


def lineage_nodes_for_selected(tree: Any, selected_node_id: Optional[str]) -> list[Any]:
    nodes = _tree_nodes_by_id(tree)

    if not nodes:
        return []

    root = _tree_root_node(tree)

    if root is None:
        return []

    root_id = _node_id(root)
    target_id = selected_node_id if selected_node_id in nodes else root_id

    lineage_reversed = []
    current_id = target_id
    visited = set()

    while current_id and current_id in nodes and current_id not in visited:
        visited.add(current_id)
        current_node = _tree_get_node(tree, current_id)
        lineage_reversed.append(current_node)
        current_id = _node_parent_id(current_node)

    lineage = list(reversed(lineage_reversed))

    if lineage and _node_id(lineage[0]) == root_id:
        return lineage

    return [root]


def child_nodes_for_display(tree: Any, node: Any) -> list[Any]:
    nodes = _tree_nodes_by_id(tree)
    children = []

    for child_id in _node_child_ids(node):
        if child_id in nodes:
            children.append(_tree_get_node(tree, child_id))

    return children


def sibling_nodes_for_display(tree: Any, node: Any) -> list[Any]:
    parent_id = _node_parent_id(node)

    if not parent_id:
        return [node]

    nodes = _tree_nodes_by_id(tree)

    if parent_id not in nodes:
        return [node]

    parent = _tree_get_node(tree, parent_id)
    siblings = child_nodes_for_display(tree, parent)

    return siblings or [node]


def _role_badges_for_node(node: Any) -> list[str]:
    badges = [
        structural_level_for_depth(_node_depth(node)),
        _node_status(node),
    ]

    if is_leaf_candidate_node(node):
        badges.append("leaf_candidate")

    return badges


def visual_node_from_objective_node(
    *,
    tree: Any,
    node: Any,
    selected_node_id: Optional[str],
    lineage_node_ids: list[str],
    selected_node_parent_id: Optional[str],
) -> ObjectiveTreeVisualNode:
    node_id = _node_id(node)
    child_count = len(_node_child_ids(node))
    siblings = sibling_nodes_for_display(tree, node)

    sibling_index = 0

    for index, sibling in enumerate(siblings):
        if _node_id(sibling) == node_id:
            sibling_index = index
            break

    return ObjectiveTreeVisualNode(
        objective_node_id=node_id,
        label=_node_label(node),
        depth=_node_depth(node),
        status=_node_status(node),
        structural_level=structural_level_for_depth(_node_depth(node)),
        display_role_hint=display_role_hint_for_node(node),
        parent_objective_node_id=_node_parent_id(node),
        child_count=child_count,
        sibling_count=len(siblings),
        sibling_index=sibling_index,
        is_selected=node_id == selected_node_id,
        is_in_selected_path=node_id in lineage_node_ids,
        is_direct_child_of_selected=_node_parent_id(node) == selected_node_id,
        is_leaf_candidate=is_leaf_candidate_node(node),
        visual_shape=visual_shape_for_node(node),
        compact_id=compact_objective_node_id(node_id),
        role_badges=_role_badges_for_node(node),
    )


def _nodes_for_band(
    *,
    tree: Any,
    band_depth: int,
    selected_node: Any,
    lineage_nodes: list[Any],
) -> tuple[list[Any], Optional[str], str]:
    """
    Returns nodes, path_node_id, empty message for one band.

    If the selected path has a node at this depth, show that node's siblings.
    If this band is one level below the selected node, show selected node's
    direct children. Otherwise leave it empty.
    """

    selected_depth = _node_depth(selected_node)

    if band_depth < len(lineage_nodes):
        path_node = lineage_nodes[band_depth]
        return (
            sibling_nodes_for_display(tree, path_node),
            _node_id(path_node),
            "",
        )

    if band_depth == selected_depth + 1:
        children = child_nodes_for_display(tree, selected_node)

        if children:
            return (
                children,
                None,
                "",
            )

        return (
            [],
            None,
            f"No visible descendants at {structural_level_for_depth(band_depth)} level.",
        )

    return (
        [],
        None,
        f"No selected-path nodes at {structural_level_for_depth(band_depth)} level yet.",
    )


def build_selected_path_visual_map(
    *,
    tree: Any,
    selected_objective_node_id: Optional[str] = None,
) -> ObjectiveTreeSelectedPathVisualMap:
    """
    V5.4.1 selected-path visual map model builder.

    Display model only:
    - does not mutate ObjectiveTree
    - does not mutate RuntimeTopology
    - does not create ParentOrchestrationUnit
    - does not create ChildWorkAssignment
    - does not create RuntimeTask
    - does not execute work
    """

    nodes = _tree_nodes_by_id(tree)

    if not nodes:
        return ObjectiveTreeSelectedPathVisualMap(
            model_version=VISUAL_SKELETON_MODEL_VERSION,
            tree_id=str(getattr(tree, "tree_id", "") or "none"),
            tree_label=str(getattr(tree, "label", "") or "none"),
            root_node_id=None,
            selected_node_id=None,
            selected_label="none",
            selected_depth=0,
            lineage_node_ids=[],
            lineage_labels=[],
            bands=[
                ObjectiveTreeVisualBand(
                    band_id=band_id,
                    label=BAND_LABELS[band_id],
                    depth=index,
                    nodes=[],
                    selected_node_id=None,
                    path_node_id=None,
                    empty_message="No ObjectiveTree state available.",
                )
                for index, band_id in enumerate(BAND_ORDER)
            ],
            direct_descendant_node_ids=[],
            selected_path_summary="No ObjectiveTree state available.",
            notes=["empty_tree"],
        )

    root = _tree_root_node(tree)
    root_id = _node_id(root) if root is not None else None

    selected_id = selected_objective_node_id if selected_objective_node_id in nodes else root_id
    notes = []

    if selected_objective_node_id and selected_objective_node_id not in nodes:
        notes.append("selected_node_missing_fell_back_to_root")

    lineage_nodes = lineage_nodes_for_selected(tree, selected_id)
    lineage_node_ids = [_node_id(node) for node in lineage_nodes]
    lineage_labels = [_node_label(node) for node in lineage_nodes]

    selected_node = _tree_get_node(tree, selected_id) if selected_id in nodes else root
    selected_depth = _node_depth(selected_node)
    selected_parent_id = _node_parent_id(selected_node)

    bands = []

    for band_depth, band_id in enumerate(BAND_ORDER):
        raw_nodes, path_node_id, empty_message = _nodes_for_band(
            tree=tree,
            band_depth=band_depth,
            selected_node=selected_node,
            lineage_nodes=lineage_nodes,
        )

        visual_nodes = [
            visual_node_from_objective_node(
                tree=tree,
                node=node,
                selected_node_id=selected_id,
                lineage_node_ids=lineage_node_ids,
                selected_node_parent_id=selected_parent_id,
            )
            for node in raw_nodes
        ]

        bands.append(
            ObjectiveTreeVisualBand(
                band_id=band_id,
                label=BAND_LABELS[band_id],
                depth=band_depth,
                nodes=visual_nodes,
                selected_node_id=selected_id,
                path_node_id=path_node_id,
                empty_message=empty_message,
            )
        )

    direct_descendants = child_nodes_for_display(tree, selected_node)
    direct_descendant_node_ids = [_node_id(node) for node in direct_descendants]

    selected_label = _node_label(selected_node)

    selected_path_summary = (
        " -> ".join(lineage_labels)
        if lineage_labels
        else selected_label
    )

    return ObjectiveTreeSelectedPathVisualMap(
        model_version=VISUAL_SKELETON_MODEL_VERSION,
        tree_id=str(getattr(tree, "tree_id", "") or "none"),
        tree_label=str(getattr(tree, "label", "") or "none"),
        root_node_id=root_id,
        selected_node_id=selected_id,
        selected_label=selected_label,
        selected_depth=selected_depth,
        lineage_node_ids=lineage_node_ids,
        lineage_labels=lineage_labels,
        bands=bands,
        direct_descendant_node_ids=direct_descendant_node_ids,
        selected_path_summary=selected_path_summary,
        notes=notes,
    )


def format_selected_path_visual_map(model: ObjectiveTreeSelectedPathVisualMap) -> str:
    """
    Human-readable debug formatter for V5.4.1 tests and future UI bridge.
    """

    lines = [
        "OBJECTIVETREE SELECTED-PATH VISUAL MAP",
        "======================================",
        f"Model Version: {model.model_version}",
        f"Tree ID: {model.tree_id}",
        f"Tree Label: {model.tree_label}",
        f"Root Node ID: {model.root_node_id or 'none'}",
        f"Selected Node ID: {model.selected_node_id or 'none'}",
        f"Selected Label: {model.selected_label}",
        f"Selected Depth: {model.selected_depth}",
        f"Selected Path: {model.selected_path_summary}",
        f"Direct Descendants: {len(model.direct_descendant_node_ids)}",
        f"Notes: {model.notes if model.notes else 'none'}",
        "",
        "BANDS",
        "-----",
    ]

    for band in model.bands:
        lines.extend(
            [
                f"{band.label} [{band.band_id}]",
                f"- depth={band.depth}",
                f"- nodes={band.node_count}",
                f"- path_node_id={band.path_node_id or 'none'}",
                f"- empty_message={band.empty_message or 'none'}",
            ]
        )

        for node in band.nodes:
            selected = "selected" if node.is_selected else "option"
            path = "path" if node.is_in_selected_path else "off_path"

            lines.append(
                (
                    f"  - {node.label} "
                    f"({selected}; {path}; shape={node.visual_shape}; "
                    f"level={node.structural_level}; children={node.child_count}; "
                    f"id={node.compact_id})"
                )
            )

        lines.append("")

    return "\n".join(lines)