from __future__ import annotations

from dataclasses import dataclass, asdict, field
from typing import Dict, List

from objective_tree import (
    BRANCH_COMPLETION_STATE_ACTIVE,
    BRANCH_COMPLETION_STATE_KEY,
    OBJECTIVE_NODE_STATUS_ACTIVE,
    OBJECTIVE_NODE_STATUS_PROPOSED,
    ObjectiveTree,
    ObjectiveTreeNode,
    make_objective_tree,
    validate_objective_tree,
)


# ============================================================
# PROJECT CRANKSHAFT V5.5.3
# DEFAULT MULTI-LEVEL NOVEL TEMPLATE LOADER
# ============================================================
#
# Purpose:
# - Provide a known multi-level ObjectiveTree for visual-map validation.
# - Prove root -> workstream -> child objective -> leaf/candidate display.
# - Avoid depending on flat AI proposal output for V5.5 visual testing.
#
# Boundary:
# - Creates a standalone demo ObjectiveTree only.
# - Does not run AI.
# - Does not create ParentOrchestrationUnit.
# - Does not create ChildWorkAssignment.
# - Does not create RuntimeTask.
# - Does not mutate RuntimeTopology.
# - Does not execute work.
# - Does not route via Judgment.
# - Does not add leaf execution semantics.
# - Does not recursively decompose anything.
# - Does not make this template the only decomposition strategy.


DEFAULT_NOVEL_OBJECTIVE_TREE_TEMPLATE_VERSION = (
    "v5_5_3_default_multi_level_novel_template"
)

DEFAULT_NOVEL_TEMPLATE_METADATA_KEY = "v5_5_3_demo_template"


@dataclass(frozen=True)
class DemoNovelTemplateSummary:
    template_version: str
    tree_id: str
    tree_label: str
    root_node_id: str
    total_node_count: int
    workstream_count: int
    child_objective_count: int
    leaf_candidate_count: int
    notes: List[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)


def _template_metadata(
    *,
    structural_level: str,
    template_role: str,
    display_only_leaf_candidate: bool = False,
) -> dict:
    return {
        BRANCH_COMPLETION_STATE_KEY: BRANCH_COMPLETION_STATE_ACTIVE,
        DEFAULT_NOVEL_TEMPLATE_METADATA_KEY: {
            "template_version": DEFAULT_NOVEL_OBJECTIVE_TREE_TEMPLATE_VERSION,
            "template_name": "Default Multi-Level Novel Template",
            "structural_level": structural_level,
            "template_role": template_role,
            "demo_only": True,
            "fallback_test_structure": True,
            "display_only_leaf_candidate": display_only_leaf_candidate,
            "no_runtime_behavior": True,
            "no_leaf_execution_semantics": True,
        }
    }


def _add_workstream(
    tree: ObjectiveTree,
    root: ObjectiveTreeNode,
    *,
    label: str,
    description: str,
) -> ObjectiveTreeNode:
    return tree.add_child_node(
        parent_objective_node_id=root.objective_node_id,
        label=label,
        objective_field_ref=f"demo_novel_workstream_{label.lower().replace(' ', '_').replace('/', '_')}",
        description=description,
        status=OBJECTIVE_NODE_STATUS_PROPOSED,
        created_by=DEFAULT_NOVEL_OBJECTIVE_TREE_TEMPLATE_VERSION,
        notes="Demo novel workstream. Template-only structure for visual validation.",
        metadata=_template_metadata(
            structural_level="workstream",
            template_role="parent_workstream",
        ),
    )


def _add_child_objective(
    tree: ObjectiveTree,
    workstream: ObjectiveTreeNode,
    *,
    label: str,
    description: str,
) -> ObjectiveTreeNode:
    return tree.add_child_node(
        parent_objective_node_id=workstream.objective_node_id,
        label=label,
        objective_field_ref=f"demo_novel_child_{label.lower().replace(' ', '_').replace('/', '_')}",
        description=description,
        status=OBJECTIVE_NODE_STATUS_PROPOSED,
        created_by=DEFAULT_NOVEL_OBJECTIVE_TREE_TEMPLATE_VERSION,
        notes="Demo novel child objective. Template-only structure for visual validation.",
        metadata=_template_metadata(
            structural_level="child_objective",
            template_role="child_objective",
        ),
    )


def _add_leaf_candidate(
    tree: ObjectiveTree,
    child_objective: ObjectiveTreeNode,
    *,
    label: str,
    description: str,
) -> ObjectiveTreeNode:
    return tree.add_child_node(
        parent_objective_node_id=child_objective.objective_node_id,
        label=label,
        objective_field_ref=f"demo_novel_leaf_{label.lower().replace(' ', '_').replace('/', '_')}",
        description=description,
        status=OBJECTIVE_NODE_STATUS_PROPOSED,
        created_by=DEFAULT_NOVEL_OBJECTIVE_TREE_TEMPLATE_VERSION,
        notes=(
            "Display-only leaf/candidate marker for V5.5 visual validation. "
            "This is not an executable RuntimeTask."
        ),
        metadata=_template_metadata(
            structural_level="leaf_candidate",
            template_role="display_only_leaf_candidate",
            display_only_leaf_candidate=True,
        ),
    )

def build_default_novel_objective_tree() -> ObjectiveTree:
    """
    V8.7: Seed-node bootstrap tree for the concrete Wi-Fi installation proof.

    Seed remains the ObjectiveTree root. The reasoning root now describes one
    contained, event-driven short story so Sprout section differentiation and
    concrete-only Core Facts can be evaluated on a clean premise.
    """

    tree = make_objective_tree(
        label="Demo Template: The First Wi-Fi at Hogwarts",
    )

    seed = tree.add_root_node(
        label="Seed",
        objective_field_ref="demo_novel_seed_growth_conductor",
        description=(
            "Centralized growth conductor. Evaluates tree state and decides "
            "where growth is needed. Does not execute domain work."
        ),
        status=OBJECTIVE_NODE_STATUS_ACTIVE,
        created_by=DEFAULT_NOVEL_OBJECTIVE_TREE_TEMPLATE_VERSION,
        metadata=_template_metadata(
            structural_level="seed",
            template_role="seed_conductor",
        ),
    )

    seed.metadata["v6_18_seed_node"] = True
    seed.metadata["seed_conductor_active"] = False
    seed.metadata["structural_level"] = "seed"

    root = tree.add_child_node(
        parent_objective_node_id=seed.objective_node_id,
        label="The First Wi-Fi at Hogwarts",
        objective_field_ref="demo_first_wifi_at_hogwarts_short_story_root",
        description=(
            "Write a complete whimsical, comic, lightly mysterious short "
            "story about a nonmagical cable technician arriving at a "
            "traditional magical boarding school to install its first "
            "high-speed Wi-Fi network. The staff must conceal the school's "
            "magic while portraits, ghosts, moving staircases, and protective "
            "wards interfere with the installation. Keep the central cast to "
            "the technician, one curious student, one traditionalist "
            "professor, one practical modernizing teacher or administrator, "
            "and optionally one ghost, portrait, or creature. Keep the story "
            "focused on this single installation event, approximately "
            "1,500-3,000 words, with no war, prophecy, dark-lord plot, global "
            "magical politics, sprawling curriculum, or more than five named "
            "major characters. End with the installation event resolved and "
            "one small mystery hook."
        ),
        status=OBJECTIVE_NODE_STATUS_ACTIVE,
        created_by=DEFAULT_NOVEL_OBJECTIVE_TREE_TEMPLATE_VERSION,
        metadata=_template_metadata(
            structural_level="root",
            template_role="root_grandparent",
        ),
    )

    root.metadata["organic_growth_enabled"] = True
    root.metadata["v6_7_root_organic_growth"] = True
    root.metadata["v6_17_seed_decomposition_pending"] = True
    root.metadata["v8_7_first_wifi_objective"] = True
    root.metadata["v8_7_concrete_event_driven_objective"] = True
    root.metadata["v8_7_contained_cast_and_scope"] = True

    validation = validate_objective_tree(tree)

    if not validation.is_valid:
        raise ValueError(
            "Default novel ObjectiveTree template failed validation: "
            f"{validation.warning_flags}"
        )

    return tree


def build_default_novel_objective_tree_static() -> ObjectiveTree:
    """
    Build the V5.5.3 default multi-level novel demo ObjectiveTree.

    This is a deterministic demo/template tree for visual-map validation.
    It is not an AI decomposition result, not a runtime plan, and not an
    execution workflow.
    """

    tree = make_objective_tree(
        label="Demo Template: Write a Novel",
    )

    root = tree.add_root_node(
        label="Story Outline",
        objective_field_ref="demo_novel_root_write_a_novel",
        description=(
            "Demo root objective for proving Project Crankshaft can display a "
            "multi-level objective structure."
        ),
        status=OBJECTIVE_NODE_STATUS_ACTIVE,
        created_by=DEFAULT_NOVEL_OBJECTIVE_TREE_TEMPLATE_VERSION,
        notes=(
            "V5.5.3 demo/template root. Used for visual-map validation only; "
            "not an execution workflow."
        ),
        metadata=_template_metadata(
            structural_level="root",
            template_role="root_grandparent",
        ),
    )

    story_foundation = _add_workstream(
        tree,
        root,
        label="Story Foundation",
        description="Premise, genre, reader promise, tone, theme, and central question.",
    )
    # V6.5: Enable organic growth on Story Foundation only.
    story_foundation.metadata["organic_growth_enabled"] = True
    story_foundation.metadata["v6_5_organic_growth_node"] = True

    character_system = _add_workstream(
        tree,
        root,
        label="Character System",
        description="Protagonist, opposition, and supporting cast structure.",
    )
    plot_structure = _add_workstream(
        tree,
        root,
        label="Plot and Chapter Structure",
        description="Act structure, escalation, resolution, and continuity review.",
    )
    setting_context = _add_workstream(
        tree,
        root,
        label="Setting and World Context",
        description="Primary setting, world rules, constraints, and key locations.",
    )
    draft_pipeline = _add_workstream(
        tree,
        root,
        label="Draft and Review Pipeline",
        description="Opening scene planning, drafting pass, revision, and consistency review.",
    )

    # V6.5: Story Foundation intentionally starts with no predefined children.
    # It must propose its own child domains through guarded organic growth.

    protagonist = _add_child_objective(
        tree,
        character_system,
        label="Protagonist",
        description="Define the main character's goal, pressure, wound, and arc seed.",
    )
    antagonist = _add_child_objective(
        tree,
        character_system,
        label="Antagonist / Opposition",
        description="Define the opposing force and how it pressures the protagonist.",
    )
    supporting_cast = _add_child_objective(
        tree,
        character_system,
        label="Supporting Cast",
        description="Identify key support characters and their story functions.",
    )

    act_i = _add_child_objective(
        tree,
        plot_structure,
        label="Act I Setup",
        description="Opening situation, inciting pressure, and first major turn.",
    )
    act_ii = _add_child_objective(
        tree,
        plot_structure,
        label="Act II Escalation",
        description="Complications, reversals, midpoint, and deepening stakes.",
    )
    act_iii = _add_child_objective(
        tree,
        plot_structure,
        label="Act III Resolution",
        description="Final confrontation, emotional payoff, and resolution logic.",
    )
    continuity = _add_child_objective(
        tree,
        plot_structure,
        label="Continuity Review",
        description="Track contradictions, unresolved setup, and canon consistency.",
    )

    primary_setting = _add_child_objective(
        tree,
        setting_context,
        label="Primary Setting",
        description="Define the main story location and its emotional/story function.",
    )
    rules = _add_child_objective(
        tree,
        setting_context,
        label="Rules and Constraints",
        description="Define world constraints, social rules, genre rules, and limits.",
    )
    locations = _add_child_objective(
        tree,
        setting_context,
        label="Key Locations",
        description="List important recurring locations and why they matter.",
    )

    opening_scene = _add_child_objective(
        tree,
        draft_pipeline,
        label="Opening Scene Plan",
        description="Plan the first scene's hook, purpose, character pressure, and exit.",
    )
    drafting_pass = _add_child_objective(
        tree,
        draft_pipeline,
        label="Chapter Drafting Pass",
        description="Create an initial chapter-drafting sequence from accepted structure.",
    )
    revision_pass = _add_child_objective(
        tree,
        draft_pipeline,
        label="Revision and Consistency Pass",
        description="Review drafted material for continuity, tone, and structural fit.",
    )

    _add_leaf_candidate(
        tree,
        protagonist,
        label="List protagonist external goal",
        description="Display-only candidate: identify the protagonist's external goal.",
    )
    _add_leaf_candidate(
        tree,
        antagonist,
        label="Write antagonist pressure point",
        description="Display-only candidate: identify how opposition pressures the story.",
    )
    _add_leaf_candidate(
        tree,
        act_i,
        label="Draft opening scene hook",
        description="Display-only candidate: draft a first-scene hook idea.",
    )
    _add_leaf_candidate(
        tree,
        continuity,
        label="Identify one continuity risk",
        description="Display-only candidate: identify one likely continuity issue.",
    )
    _add_leaf_candidate(
        tree,
        revision_pass,
        label="Draft revision checklist",
        description="Display-only candidate: list a small revision checklist.",
    )

    validation = validate_objective_tree(tree)

    if not validation.is_valid:
        raise ValueError(
            "Default novel ObjectiveTree template failed validation: "
            f"{validation.warning_flags}"
        )

    return tree

def make_demo_novel_objective_tree() -> ObjectiveTree:
    """
    V6.8.6 default demo tree.

    Story Outline starts with one organic child: Story Foundation.
    Story Foundation grows one level of child domains organically.
    """

    return build_default_novel_objective_tree()


def make_demo_novel_objective_tree_static() -> ObjectiveTree:
    """
    Full pre-V6.7 static scaffold for regression/laboratory tests only.
    """

    return build_default_novel_objective_tree_static()


def summarize_default_novel_objective_tree(
    tree: ObjectiveTree,
) -> DemoNovelTemplateSummary:
    workstream_count = 0
    child_objective_count = 0
    leaf_candidate_count = 0

    for node in tree.nodes_by_id.values():
        metadata = node.metadata.get(DEFAULT_NOVEL_TEMPLATE_METADATA_KEY, {})
        structural_level = metadata.get("structural_level", "")

        if structural_level == "workstream":
            workstream_count += 1
        elif structural_level == "child_objective":
            child_objective_count += 1
        elif structural_level == "leaf_candidate":
            leaf_candidate_count += 1

    return DemoNovelTemplateSummary(
        template_version=DEFAULT_NOVEL_OBJECTIVE_TREE_TEMPLATE_VERSION,
        tree_id=tree.tree_id,
        tree_label=tree.label,
        root_node_id=tree.root_objective_node_id or "",
        total_node_count=len(tree.nodes_by_id),
        workstream_count=workstream_count,
        child_objective_count=child_objective_count,
        leaf_candidate_count=leaf_candidate_count,
        notes=[
            "Demo/template structure only.",
            "No RuntimeTasks are created.",
            "No RuntimeTopology mutation occurs.",
            "Leaf candidates remain display-only.",
        ],
    )