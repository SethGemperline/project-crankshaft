from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Optional


VISUAL_SKELETON_MODEL_VERSION = "v5_4_1_selected_path_visual_map_model"

LEAF_CONCEPT_VERSION = "v5_4_6_leaf_concept_display_only"
LEAF_DISPLAY_SEMANTICS = "display_only_no_execution_semantics"
LEAF_VISUAL_ROLE = "leaf_visual_structural_marker"

VISUAL_BAND_SOFT_NODE_LIMIT = 5
VISUAL_BAND_OVERFLOW_MODE = "compact_scroll_ready_band"
VISUAL_BAND_MAX_FIRST_PASS_EXPECTED_NODES = 8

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
    visual_token: str
    visual_fill: str
    visual_emphasis: str
    visual_language: str
    compact_id: str
    role_badges: list[str] = field(default_factory=list)
    display_badges: list[str] = field(default_factory=list)
    leaf_candidate_reason: str = ""
    leaf_display_semantics: str = LEAF_DISPLAY_SEMANTICS
    leaf_future_notes: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class ObjectiveTreeVisualBand:
    """
    One visible selected-path map band.

    The selected-path map is not a full graph layout. Each band shows the
    selected lineage node's siblings, or the selected node's direct descendants
    when looking one level below the selected node.

    V5.4.7:
    Adds lightweight overflow/readability metadata. This does not hide nodes,
    paginate, zoom, or become a graph engine.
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

    @property
    def has_overflow(self) -> bool:
        return self.node_count > VISUAL_BAND_SOFT_NODE_LIMIT

    @property
    def overflow_count(self) -> int:
        return max(0, self.node_count - VISUAL_BAND_SOFT_NODE_LIMIT)

    @property
    def display_density(self) -> str:
        if self.node_count <= 0:
            return "empty"

        if self.node_count <= 3:
            return "comfortable"

        if self.node_count <= VISUAL_BAND_SOFT_NODE_LIMIT:
            return "dense"

        return "compact_overflow"

    @property
    def overflow_summary(self) -> str:
        if not self.has_overflow:
            return "none"

        return (
            f"{self.node_count} visible nodes; "
            f"soft limit={VISUAL_BAND_SOFT_NODE_LIMIT}; "
            f"overflow_count={self.overflow_count}; "
            f"mode={VISUAL_BAND_OVERFLOW_MODE}"
        )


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


def is_leaf_candidate_node(node: Any) -> bool:
    """
    V5.4.3 display-only leaf candidate inference.

    Leaf candidates are visual/structural markers only. They do not create
    RuntimeTasks, execution objects, routing behavior, or new backend semantics.

    Root nodes are never leaf candidates in this first visual skeleton pass.
    Non-root nodes with no visible children may be displayed as leaf candidates,
    and depth 3+ nodes are displayed as leaf-style terminal candidates.
    """

    depth = _node_depth(node)
    child_count = len(_node_child_ids(node))

    if depth == 0:
        return False

    if depth >= 3:
        return True

    return child_count == 0


def visual_shape_for_node(node: Any) -> str:
    """
    V5.4.3 first-pass visual shape language.

    - circle: objective / branch / coordinating node
    - triangle: leaf / bounded one-shot candidate marker
    """

    if is_leaf_candidate_node(node):
        return "triangle"

    return "circle"

def leaf_candidate_reason_for_node(node: Any) -> str:
    """
    V5.4.6 display-only reason for leaf-candidate classification.

    This is visual interpretation only. It does not create leaf execution
    semantics, RuntimeTasks, routing behavior, or new backend objects.
    """

    depth = _node_depth(node)
    child_count = len(_node_child_ids(node))

    if depth == 0:
        return "root_not_leaf_candidate"

    if depth >= 3 and child_count == 0:
        return "depth_3_plus_terminal_candidate"

    if depth >= 3 and child_count > 0:
        return "depth_3_plus_deep_structure_candidate"

    if child_count == 0:
        return "non_root_no_visible_children"

    return "has_visible_children_not_leaf_candidate"


def leaf_display_semantics_for_node(node: Any) -> str:
    """
    V5.4.6 leaf display semantics label.

    Leaf candidates remain visual/structural markers only.
    """

    if is_leaf_candidate_node(node):
        return LEAF_DISPLAY_SEMANTICS

    return "objective_node_not_leaf_candidate"


def leaf_future_notes_for_node(node: Any) -> list[str]:
    """
    V5.4.6 near-front icebox notes for leaf candidates.

    These notes preserve the architecture idea without implementing it.
    """

    if not is_leaf_candidate_node(node):
        return []

    return [
        "future_leaf_execution_semantics_not_implemented",
        "future_question_one_shot_task_or_runtime_task",
        "future_question_report_upward_as_artifact",
        "no_runtime_behavior_added_in_v5_4_6",
    ]


def format_leaf_concept_display_notes() -> str:
    """
    V5.4.6 shared leaf concept explanation for UI/debug surfaces.
    """

    lines = [
        "LEAF CONCEPT — DISPLAY ONLY",
        "---------------------------",
        f"Leaf Concept Version: {LEAF_CONCEPT_VERSION}",
        f"Display Semantics: {LEAF_DISPLAY_SEMANTICS}",
        f"Visual Role: {LEAF_VISUAL_ROLE}",
        "",
        "Meaning:",
        "- Leaf candidates are bounded terminal-looking work candidates.",
        "- In V5.4 they are visual/structural markers only.",
        "- They do not create RuntimeTasks.",
        "- They do not execute work.",
        "- They do not route through Judgment.",
        "- They do not add Completion behavior.",
        "- They do not add sibling-circuit behavior.",
        "",
        "Future questions preserved:",
        "- When does an objective become a leaf?",
        "- Should a leaf run as a one-shot task?",
        "- Does a leaf report upward as artifact/history?",
        "- Can parent/workstream/child nodes all spawn leaves directly?",
    ]

    return "\n".join(lines)

def format_visual_band_overflow_notes() -> str:
    """
    V5.4.7 shared visual band overflow/readability note.

    First-pass handling only. This keeps the selected-path map readable without
    building a graph layout engine, zoom system, drag canvas, or runtime map.
    """

    lines = [
        "VISUAL BAND OVERFLOW — FIRST PASS",
        "---------------------------------",
        f"Soft Node Limit Per Band: {VISUAL_BAND_SOFT_NODE_LIMIT}",
        f"Expected First-Pass Usable Range: 1-{VISUAL_BAND_MAX_FIRST_PASS_EXPECTED_NODES} nodes",
        f"Overflow Mode: {VISUAL_BAND_OVERFLOW_MODE}",
        "",
        "Meaning:",
        "- Bands remain readable by switching to compact overflow language.",
        "- Nodes are not hidden in V5.4.7.",
        "- Horizontal scrolling / wrapping / centering can be added later.",
        "- This is not a zoomable graph engine.",
        "- This is not a RuntimeTopology map.",
    ]

    return "\n".join(lines)

def visual_language_for_node(node: Any) -> str:
    """
    V5.4.3 operator-facing visual language category.
    """

    if is_leaf_candidate_node(node):
        return "leaf_candidate"

    return "objective_node"


def visual_emphasis_for_node(
    *,
    is_selected: bool,
    is_in_selected_path: bool,
) -> str:
    """
    V5.4.3 visual emphasis language.

    selected: current node
    path: ancestor/current selected path context
    option: visible sibling or descendant option
    """

    if is_selected:
        return "selected"

    if is_in_selected_path:
        return "path"

    return "option"


def visual_fill_for_emphasis(visual_emphasis: str) -> str:
    """
    V5.4.3 fill language for first-pass visual skeleton display.
    """

    if visual_emphasis == "selected":
        return "filled"

    if visual_emphasis == "path":
        return "path_highlight"

    return "outline"


def visual_token_for_node(
    *,
    visual_shape: str,
    visual_emphasis: str,
) -> str:
    """
    V5.4.3 text-safe visual token.

    Uses simple circle/triangle glyphs for the first visual skeleton pass.
    This is not a graph engine or canvas layout.
    """

    if visual_shape == "triangle":
        if visual_emphasis == "selected":
            return "▲"

        return "△"

    if visual_shape == "circle":
        if visual_emphasis == "selected":
            return "●"

        if visual_emphasis == "path":
            return "◉"

        return "○"

    return "□"


def status_badge_for_node(node: Any) -> str:
    status = _node_status(node).strip().upper() or "UNKNOWN"
    return f"[{status}]"


def structural_badge_for_node(node: Any) -> str:
    return f"[{structural_level_for_depth(_node_depth(node))}]"


def display_badges_for_node(
    *,
    node: Any,
    is_selected: bool,
    is_in_selected_path: bool,
    is_direct_child_of_selected: bool,
) -> list[str]:
    """
    V5.4.3 compact visual badges for display surfaces.
    """

    badges = [
        structural_badge_for_node(node),
        status_badge_for_node(node),
    ]

    if is_leaf_candidate_node(node):
        badges.append("[LEAF CANDIDATE]")
    else:
        badges.append("[OBJECTIVE NODE]")

    if is_selected:
        badges.append("[SELECTED]")
    elif is_in_selected_path:
        badges.append("[PATH]")
    else:
        badges.append("[OPTION]")

    if is_direct_child_of_selected:
        badges.append("[DIRECT CHILD]")

    return badges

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

    is_selected = node_id == selected_node_id
    is_in_selected_path = node_id in lineage_node_ids
    is_direct_child = _node_parent_id(node) == selected_node_id
    visual_shape = visual_shape_for_node(node)
    visual_language = visual_language_for_node(node)
    visual_emphasis = visual_emphasis_for_node(
        is_selected=is_selected,
        is_in_selected_path=is_in_selected_path,
    )
    visual_fill = visual_fill_for_emphasis(visual_emphasis)
    visual_token = visual_token_for_node(
        visual_shape=visual_shape,
        visual_emphasis=visual_emphasis,
    )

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
        is_selected=is_selected,
        is_in_selected_path=is_in_selected_path,
        is_direct_child_of_selected=is_direct_child,
        is_leaf_candidate=is_leaf_candidate_node(node),
        visual_shape=visual_shape,
        visual_token=visual_token,
        visual_fill=visual_fill,
        visual_emphasis=visual_emphasis,
        visual_language=visual_language,
        compact_id=compact_objective_node_id(node_id),
        role_badges=_role_badges_for_node(node),
        display_badges=display_badges_for_node(
            node=node,
            is_selected=is_selected,
            is_in_selected_path=is_in_selected_path,
            is_direct_child_of_selected=is_direct_child,
        ),
        leaf_candidate_reason=leaf_candidate_reason_for_node(node),
        leaf_display_semantics=leaf_display_semantics_for_node(node),
        leaf_future_notes=leaf_future_notes_for_node(node),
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
                f"- display_density={band.display_density}",
                f"- has_overflow={band.has_overflow}",
                f"- overflow_summary={band.overflow_summary}",
                f"- path_node_id={band.path_node_id or 'none'}",
                f"- empty_message={band.empty_message or 'none'}",
            ]
        )

        for index, node in enumerate(band.nodes, start=1):
            selected = "selected" if node.is_selected else "option"
            path = "path" if node.is_in_selected_path else "off_path"

            lines.append(
                (
                    f"  - [{index}/{band.node_count}] {node.visual_token} {node.label} "
                    f"({selected}; {path}; shape={node.visual_shape}; "
                    f"fill={node.visual_fill}; "
                    f"visual_language={node.visual_language}; "
                    f"level={node.structural_level}; children={node.child_count}; "
                    f"id={node.compact_id})"
                )
            )
            lines.append(
                f"    badges={' '.join(node.display_badges)}"
            )
            if node.is_leaf_candidate:
                lines.append(
                    (
                        f"    leaf_reason={node.leaf_candidate_reason}; "
                        f"leaf_semantics={node.leaf_display_semantics}"
                    )
                )
                lines.append(
                    f"    leaf_future_notes={node.leaf_future_notes}"
                )


        lines.append("")

    return "\n".join(lines)


# ============================================================
# PROJECT CRANKSHAFT V5.5.1 / V5.5.2 / V5.5.4 / V5.6.1 / V5.6.2
# OPERATOR MAP FORMATTER / CARD RENDERER PROTOTYPE
# ============================================================
#
# V5.5.1:
# - Keep the V5.4 selected-path visual model as the data source.
# - Add a clean operator-facing formatter that hides diagnostic clutter.
# - Preserve the dense V5.4 formatter as the debug/diagnostic map.
#
# V5.5.2:
# - Simplify the operator rendering further so it reads like a map, not a
#   report.
# - Keep node label/title first.
# - Show only token, selected/path/option emphasis, structural level, status,
#   and child count.
#
# V5.5.4:
# - Strengthen readable node-title/card language.
# - Keep each node's label as the primary operator-facing element.
# - Point extra detail to Selected Detail instead of crowding the map.
#
# V5.5.5:
# - Formalize selected-path labels and direct descendant reveal helpers.
#
# V5.5.6:
# - Clean up shallow no-child workstream wording so it reads as undecomposed,
#   not as a true executable leaf task.
#
# V5.6.1:
# - Prototype a card-like operator renderer using the existing selected-path
#   visual model.
# - Keep the implementation text-widget safe for now.
# - Preserve old debug/report surfaces.
#
# V5.6.2:
# - Make the four conceptual bands visually distinct.
# - Add clear band numbering, band purpose text, and spacing between bands.
# - Keep laptop-safe text rendering and avoid full graph-engine overreach.
#
# Boundary:
# - Does not mutate ObjectiveTree.
# - Does not create ParentOrchestrationUnit.
# - Does not create ChildWorkAssignment.
# - Does not create RuntimeTask.
# - Does not mutate RuntimeTopology.
# - Does not execute work.
# - Does not route via Judgment.
# - Does not add leaf execution semantics.
# - Does not build a full graph engine.
# - Does not use semantic color coding.

OPERATOR_MAP_FORMAT_VERSION = "v5_5_2_simplified_selected_path_rendering"
OPERATOR_MAP_CARD_LANGUAGE_VERSION = "v5_5_4_node_labels_minimal_card_language"
OPERATOR_MAP_REVEAL_VERSION = "v5_5_5_selection_path_descendant_reveal"
OPERATOR_MAP_UNDECOMPOSED_WORDING_VERSION = (
    "v5_5_6_leaf_undecomposed_branch_wording_cleanup"
)
OPERATOR_MAP_CARD_RENDERER_VERSION = (
    "v5_6_1_operator_map_card_renderer_prototype"
)
OPERATOR_MAP_CARD_LAYOUT_VERSION = (
    "v5_6_2_four_band_card_layout_spacing"
)

OPERATOR_MAP_CARD_CONTENT_VERSION = (
    "v5_6_3_node_card_content_rules"
)

OPERATOR_MAP_SELECTION_EMPHASIS_VERSION = (
    "v5_6_4_selection_emphasis_click_behavior"
)

OPERATOR_MAP_DETAIL_SYNC_VERSION = (
    "v5_6_5_detail_on_demand_sync"
)

OPERATOR_MAP_DEMO_VALIDATION_VERSION = (
    "v5_6_6_demo_tree_visual_validation"
)

_OPERATOR_MAP_CARD_BORDER = "  +------------------------------------------------------------+"
_OPERATOR_MAP_PATH_CARD_BORDER = "  +============================================================+"
_OPERATOR_MAP_SELECTED_CARD_BORDER = "  #============================================================#"
_OPERATOR_MAP_BAND_RULE = (
    "================================================================"
)

_OPERATOR_MAP_BAND_PURPOSE = {
    "Root / Grandparent": "Project-level frame and selected-path anchor.",
    "Parent / Workstream": "Major branch choices around the selected path.",
    "Child Objective": "Coherent sub-objective options below the active branch.",
    "Leaf / One-Shot Candidate": (
        "Bounded terminal-looking candidates; display-only for now."
    ),
}


def _operator_map_node_marker(node: ObjectiveTreeVisualNode) -> str:
    if node.is_selected:
        return "SELECTED"

    if node.is_in_selected_path:
        return "PATH"

    if node.is_direct_child_of_selected:
        return "OPTION"

    return "OPTION"


def _operator_map_child_count_label(child_count: int) -> str:
    if child_count <= 0:
        return "no children"

    if child_count == 1:
        return "1 child"

    return f"{child_count} children"


def _operator_map_node_title(node: ObjectiveTreeVisualNode) -> str:
    title = str(getattr(node, "label", "") or "").strip()

    if title:
        return title

    return "Untitled Objective"


def _operator_map_detail_hint(node: ObjectiveTreeVisualNode) -> str:
    if node.is_selected:
        return "shown in Selected Detail"

    return "select for detail"


def _operator_map_structural_display_label(
    node: ObjectiveTreeVisualNode,
) -> str:
    """
    V5.5.6 operator-facing structural wording.

    The V5.4 model may mark any non-root no-child node as a leaf candidate for
    visual purposes. In the clean operator map, shallow no-child workstreams
    should not read like true leaf tasks.

    Display-only wording cleanup:
    - depth 1 no-child node -> Undecomposed Workstream
    - depth 3+ no-child/leaf candidate -> Leaf / One-Shot Candidate
    - other nodes keep the model structural label

    Boundary:
    - Does not mutate ObjectiveTree.
    - Does not change leaf execution semantics.
    - Does not create RuntimeTasks.
    - Does not mutate RuntimeTopology.
    """

    child_count = int(getattr(node, "child_count", 0) or 0)
    depth = int(getattr(node, "depth", 0) or 0)

    if child_count > 0:
        return node.structural_level

    if depth == 1:
        return "Undecomposed Workstream"

    if depth >= 3 and getattr(node, "is_leaf_candidate", False):
        return "Leaf / One-Shot Candidate"

    return node.structural_level


def _operator_map_card_border_for_node(node: ObjectiveTreeVisualNode) -> str:
    """
    V5.6.4 non-color card emphasis.

    Selected/path/option meaning must not depend on color. Use border strength
    plus existing text markers instead.
    """

    if node.is_selected:
        return _OPERATOR_MAP_SELECTED_CARD_BORDER

    if node.is_in_selected_path:
        return _OPERATOR_MAP_PATH_CARD_BORDER

    return _OPERATOR_MAP_CARD_BORDER


def _operator_map_node_line(
    node: ObjectiveTreeVisualNode,
    *,
    index: int,
    total: int,
) -> str:
    marker = _operator_map_node_marker(node)
    title = _operator_map_node_title(node)
    child_text = _operator_map_child_count_label(node.child_count)
    detail_hint = _operator_map_detail_hint(node)
    structural_label = _operator_map_structural_display_label(node)
    border = _operator_map_card_border_for_node(node)

    # V5.6.4:
    # Use stronger non-color borders for selected/path cards while preserving
    # the same readable title/meta substrings older tests rely on.
    return (
        f"{border}\n"
        f"  {node.visual_token} {title}  [{marker}]\n"
        f"     {structural_label} · {node.status} · {child_text} · {detail_hint}\n"
        f"{border}"
    )


def _operator_map_band_header(label: str) -> str:
    return f"--- {label.upper()} ---"


def _operator_map_band_purpose(label: str) -> str:
    return _OPERATOR_MAP_BAND_PURPOSE.get(
        label,
        "Visible selected-path map band.",
    )


def _operator_map_band_layout_header(
    *,
    label: str,
    band_index: int,
    total_bands: int,
    node_count: int,
) -> list[str]:
    """
    V5.6.2 card-layout band header.

    Adds clear visual spacing and band purpose text while preserving the older
    V5.5/V5.6.1 band header substring for regression compatibility.
    """

    node_text = (
        "1 visible card"
        if node_count == 1
        else f"{node_count} visible cards"
    )

    return [
        _OPERATOR_MAP_BAND_RULE,
        f"BAND {band_index}/{total_bands}: {label}",
        f"Purpose: {_operator_map_band_purpose(label)}",
        f"Cards: {node_text}",
        _operator_map_band_header(label),
    ]


def operator_map_selected_path_labels(
    model: ObjectiveTreeSelectedPathVisualMap,
) -> list[str]:
    """
    V5.5.5 selected-path labels for operator-map reveal behavior.

    Display/helper only. This does not mutate ObjectiveTree, execute work,
    route through Judgment, or add leaf execution semantics.
    """

    return [
        str(label).strip()
        for label in list(getattr(model, "lineage_labels", []) or [])
        if str(label).strip()
    ]


def operator_map_revealed_descendant_labels(
    model: ObjectiveTreeSelectedPathVisualMap,
) -> list[str]:
    """
    V5.5.5 direct-descendant reveal labels.

    Returns the visible nodes directly below the selected node. This formalizes
    the operator-map behavior:
    - selected root reveals workstreams
    - selected workstream reveals child objectives
    - selected child objective reveals leaf/candidate descendants

    Display/helper only. This does not mutate ObjectiveTree, execute work,
    route through Judgment, or add leaf execution semantics.
    """

    labels: list[str] = []

    for band in list(getattr(model, "bands", []) or []):
        for node in list(getattr(band, "nodes", []) or []):
            if getattr(node, "is_direct_child_of_selected", False):
                label = str(getattr(node, "label", "") or "").strip()

                if label:
                    labels.append(label)

    return labels


def format_selected_path_operator_map(
    model: ObjectiveTreeSelectedPathVisualMap,
) -> str:
    """
    Clean operator-facing selected-path map.

    V5.5.1 hides dense diagnostic fields such as raw model debug, compact IDs,
    leaf reasons, leaf future notes, sync rules, shape/fill fields, and
    internal visual_language values.

    V5.5.2 simplifies the visible rendering further:
    - node label/title first
    - visual token
    - selected/path/option emphasis
    - structural level
    - status
    - child count

    V5.5.4 strengthens minimal card language:
    - each visible node has a readable title
    - selected node points to Selected Detail
    - unselected visible nodes say they can be selected for detail

    V5.6.1 prototypes card-like rendering:
    - four bands remain text-widget safe
    - each node is wrapped as a neutral card block
    - meaning comes from layout, text, border, and selection/path markers
    - no semantic color coding is introduced

    V5.6.2 clarifies four-band layout:
    - each band gets a visual divider
    - each band gets band numbering
    - each band gets a short operator purpose
    - empty bands stay compact

    The dense V5.4 formatter remains available through
    format_selected_path_visual_map().
    """

    lines = [
        "PROJECT CRANKSHAFT — SELECTED-PATH CARD MAP",
        "============================================",
        "V5.5.1 Operator Map / Debug Map Split.",
        "V5.5.2 Simplified Selected-Path Rendering.",
        "V5.5.4 Node Labels / Minimal Card Language.",
        "V5.5.6 Leaf / Undecomposed Branch Wording Cleanup.",
        "V5.6.1 Operator Map Card Renderer Prototype.",
        "V5.6.2 Four-Band Card Layout and Spacing.",
        "V5.6.3 Node Card Content Rules.",
        "V5.6.4 Selection Emphasis and Click Behavior.",
        "V5.6.5 Detail-on-Demand Sync.",
        "V5.6.6 Demo Tree Visual Validation.",
        "FOUR-BAND VISUAL SKELETON",
        "",
        f"Selected: {model.selected_label}",
        f"Path: {model.selected_path_summary}",
        "",
    ]

    total_bands = len(model.bands)

    for band_index, band in enumerate(model.bands, start=1):
        lines.extend(
            _operator_map_band_layout_header(
                label=band.label,
                band_index=band_index,
                total_bands=total_bands,
                node_count=band.node_count,
            )
        )

        if not band.nodes:
            lines.append("  [empty band]")
            if band.empty_message:
                lines.append(f"  {band.empty_message}")
            lines.append("")
            continue

        for index, node in enumerate(band.nodes, start=1):
            lines.append(
                _operator_map_node_line(
                    node,
                    index=index,
                    total=band.node_count,
                )
            )

        if band.has_overflow:
            lines.append(f"  + {band.overflow_count} beyond soft visual target")

        lines.append("")

    return "\n".join(lines)