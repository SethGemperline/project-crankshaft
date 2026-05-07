from __future__ import annotations

from dataclasses import dataclass, asdict, field
from typing import Any, List, Optional
import uuid

from objective_tree import (
    OBJECTIVE_NODE_STATUS_PROPOSED,
    ObjectiveTree,
)

# ============================================================
# PROJECT CRANKSHAFT V4.4
# OBJECTIVE DECOMPOSITION DRAFT MODE
# ============================================================
#
# Purpose:
# - Produce draft child-objective proposals for broad objectives.
# - Keep proposals separate from the live ObjectiveTree.
# - Surface assumptions, open questions, and suggested constraints.
#
# Boundary:
# - This does NOT mutate ObjectiveTree.
# - This does NOT create triads.
# - This does NOT route work.
# - This does NOT rewrite objectives.
# - This does NOT approve proposals.
# - This does NOT perform recursive unattended expansion.
# - This does NOT change Completion.
# - This does NOT change Judgment.
#
# V4.4 question:
#   Can the system draft a decomposition proposal without changing live structure?


# ============================================================
# DATA MODELS
# ============================================================

DECOMPOSITION_PROPOSAL_VERSION = "v4_11_2_decomposition_proposal_data_model"


@dataclass
class DecompositionDependencyRecord:
    """
    One proposed dependency relationship between proposed child assignments.

    V4.11.2 rule:
    This is proposal metadata only. It does not mutate parent assignments,
    ObjectiveTree, RuntimeTask, or RuntimeTopology.
    """

    dependent_child_ref: str
    depends_on_child_refs: List[str] = field(default_factory=list)
    dependency_notes: str = ""
    is_hard_dependency: bool = True

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class DecompositionDependencyPlan:
    """
    Proposed dependency/order plan for child assignments.

    Revision loops should not be represented as hard circular dependencies.
    They should become review recommendations or operator-approved follow-up
    work later.
    """

    records: List[DecompositionDependencyRecord] = field(default_factory=list)
    plan_notes: str = ""
    revision_loops_are_followups: bool = True
    allow_dependency_cycles: bool = False
    dependency_version: str = DECOMPOSITION_PROPOSAL_VERSION

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class DecompositionContextPolicy:
    """
    Proposed context policy for future child assignments.

    This models the V4.10 chain-mail context rule:
    family-scoped, summary-first, relationship-aware, and not global memory.
    """

    include_parent_objective: bool = True
    include_dependency_summaries: bool = True
    include_selected_sibling_summaries: bool = True
    include_parent_canon: bool = True
    include_scope_constraints: bool = True

    raw_artifact_bodies_allowed: bool = False
    unrelated_branch_context_allowed: bool = False
    global_memory_allowed: bool = False

    sibling_summary_policy: str = "selected_relevant_summaries_only"
    policy_notes: List[str] = field(default_factory=list)

    context_version: str = DECOMPOSITION_PROPOSAL_VERSION

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class DecompositionRevisionPolicy:
    """
    Proposed revision policy for future review loops.

    V4.11.2 separates revision recommendations from dependency edges so
    continuity review can recommend changes without creating hard dependency
    cycles or silently overwriting accepted canon.
    """

    revision_loops_create_hard_dependencies: bool = False
    revision_recommendations_require_operator_approval: bool = True
    accepted_canon_not_overwritten_automatically: bool = True
    follow_up_task_policy: str = "operator_approved_follow_up_task"
    policy_notes: List[str] = field(default_factory=list)

    revision_version: str = DECOMPOSITION_PROPOSAL_VERSION

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class ProposedChildObjective:
    """
    One proposed child objective / child assignment inside a draft decomposition.

    This is not live parent structure.
    V4.11.5 will decide how approved proposals become ParentOrchestration
    child assignments.
    """

    proposed_child_id: str
    label: str
    description: str

    suggested_artifact_target: str = ""
    suggested_constraints: List[str] = field(default_factory=list)
    rationale: str = ""
    priority: int = 0

    # V4.11.2 child-assignment-oriented fields.
    instructions: str = ""
    scope_notes: str = ""
    suggested_dependency_refs: List[str] = field(default_factory=list)
    suggested_runtime_target_ref: str = "triad_001"
    context_policy_notes: str = ""
    priority_order: int = 0

    proposal_version: str = DECOMPOSITION_PROPOSAL_VERSION

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class DecompositionProposalValidationResult:
    """
    Lightweight validation result for the V4.11.2 proposal data model.

    This validates proposal structure only. It does not validate semantic
    proposal quality and does not approve or apply a proposal.
    """

    is_valid: bool
    warning_flags: List[str] = field(default_factory=list)
    checks_passed: int = 0
    checks_failed: int = 0
    explanation_summary: str = ""

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class ObjectiveDecompositionProposal:
    """
    Draft decomposition proposal for operator review.

    This object is intentionally separate from ObjectiveTree,
    ParentOrchestrationUnit, RuntimeTask, and RuntimeTopology.
    It should be reviewable, rejectable, editable, and only later approvable.
    """

    proposal_id: str

    source_objective_label: str
    source_objective_description: str = ""
    source_artifact_target: str = ""
    source_constraints: str = ""

    proposed_children: List[ProposedChildObjective] = field(default_factory=list)

    dependency_plan: DecompositionDependencyPlan = field(
        default_factory=DecompositionDependencyPlan
    )
    context_policy: DecompositionContextPolicy = field(
        default_factory=DecompositionContextPolicy
    )
    revision_policy: DecompositionRevisionPolicy = field(
        default_factory=DecompositionRevisionPolicy
    )

    assumptions: List[str] = field(default_factory=list)
    open_questions: List[str] = field(default_factory=list)
    recommended_scope_limits: List[str] = field(default_factory=list)

    proposal_status: str = "draft"
    created_by: str = "objective_decomposer_v4_11_2"
    notes: str = ""
    proposal_version: str = DECOMPOSITION_PROPOSAL_VERSION

    def to_dict(self) -> dict:
        return asdict(self)


# Compatibility aliases for V4.11 naming.
ProposedChildAssignment = ProposedChildObjective
DecompositionProposal = ObjectiveDecompositionProposal


# ============================================================
# SMALL HELPERS
# ============================================================

def make_decomposition_proposal_id() -> str:
    return f"decomposition_proposal_{uuid.uuid4().hex[:8]}"


def make_proposed_child_id() -> str:
    return f"proposed_child_{uuid.uuid4().hex[:8]}"


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _normalize(value: Any) -> str:
    return " ".join(_clean_text(value).lower().split())


def _contains_any(text: str, phrases: List[str]) -> bool:
    normalized = _normalize(text)
    return any(phrase in normalized for phrase in phrases)


def _make_child(
    *,
    label: str,
    description: str,
    suggested_artifact_target: str,
    suggested_constraints: Optional[List[str]] = None,
    rationale: str = "",
    priority: int = 0,
    instructions: str = "",
    scope_notes: str = "",
    suggested_dependency_refs: Optional[List[str]] = None,
    suggested_runtime_target_ref: str = "triad_001",
    context_policy_notes: str = "",
) -> ProposedChildObjective:
    cleaned_description = _clean_text(description)
    cleaned_artifact_target = _clean_text(suggested_artifact_target)

    return ProposedChildObjective(
        proposed_child_id=make_proposed_child_id(),
        label=_clean_text(label),
        description=cleaned_description,
        suggested_artifact_target=cleaned_artifact_target,
        suggested_constraints=suggested_constraints or [],
        rationale=_clean_text(rationale),
        priority=priority,
        instructions=(
            _clean_text(instructions)
            or cleaned_description
            or f"Produce child artifact for: {_clean_text(label)}."
        ),
        scope_notes=(
            _clean_text(scope_notes)
            or (
                "Proposed V4.11 child assignment. Do not execute until the "
                "operator approves the decomposition proposal."
            )
        ),
        suggested_dependency_refs=suggested_dependency_refs or [],
        suggested_runtime_target_ref=(
            _clean_text(suggested_runtime_target_ref) or "triad_001"
        ),
        context_policy_notes=(
            _clean_text(context_policy_notes)
            or (
                "Use parent objective, approved dependency summaries, selected "
                "relevant sibling summaries, parent canon, and scope constraints. "
                "Do not load unrelated branches or raw artifact bodies."
            )
        ),
        priority_order=priority,
    )


def _source_bundle(
    *,
    objective_label: str,
    objective_description: str = "",
    artifact_target: str = "",
    constraints: str = "",
) -> str:
    return " ".join(
        [
            _clean_text(objective_label),
            _clean_text(objective_description),
            _clean_text(artifact_target),
            _clean_text(constraints),
        ]
    )

# ============================================================
# V4.11.2 PROPOSAL MODEL HELPERS
# ============================================================

def _unique_clean_strings(values: List[str]) -> List[str]:
    result: List[str] = []
    seen = set()

    for value in values:
        cleaned = _clean_text(value)

        if not cleaned or cleaned in seen:
            continue

        seen.add(cleaned)
        result.append(cleaned)

    return result


def build_decomposition_dependency_record(
    *,
    dependent_child_ref: str,
    depends_on_child_refs: Optional[List[str]] = None,
    dependency_notes: str = "",
    is_hard_dependency: bool = True,
) -> DecompositionDependencyRecord:
    dependent_child_ref = _clean_text(dependent_child_ref)
    dependency_refs = _unique_clean_strings(depends_on_child_refs or [])

    if not dependent_child_ref:
        raise ValueError("dependent_child_ref cannot be empty.")

    if dependent_child_ref in dependency_refs:
        raise ValueError("A proposed child cannot depend on itself.")

    return DecompositionDependencyRecord(
        dependent_child_ref=dependent_child_ref,
        depends_on_child_refs=dependency_refs,
        dependency_notes=_clean_text(dependency_notes),
        is_hard_dependency=is_hard_dependency,
    )


def build_linear_dependency_plan_for_children(
    children: List[ProposedChildObjective],
    *,
    plan_notes: str = "",
) -> DecompositionDependencyPlan:
    """
    Build a simple draft dependency plan for V4.11.2.

    This is intentionally generic. V4.11.3 will make dependency plans
    objective-sensitive. For now, the model can represent run order without
    turning revision loops into circular dependencies.
    """

    records: List[DecompositionDependencyRecord] = []

    previous_child_ref = ""

    for child in children:
        dependency_refs = [previous_child_ref] if previous_child_ref else []

        records.append(
            build_decomposition_dependency_record(
                dependent_child_ref=child.proposed_child_id,
                depends_on_child_refs=dependency_refs,
                dependency_notes=(
                    "Initial V4.11.2 draft dependency order. "
                    "Objective-sensitive dependency generation comes in V4.11.3."
                ),
                is_hard_dependency=bool(dependency_refs),
            )
        )

        previous_child_ref = child.proposed_child_id

    return DecompositionDependencyPlan(
        records=records,
        plan_notes=(
            _clean_text(plan_notes)
            or (
                "Initial draft dependency plan. Dependencies define suggested "
                "run order only after operator approval."
            )
        ),
        revision_loops_are_followups=True,
        allow_dependency_cycles=False,
    )


def _sync_child_dependency_refs_from_plan(
    children: List[ProposedChildObjective],
    dependency_plan: DecompositionDependencyPlan,
) -> None:
    child_by_ref = {
        child.proposed_child_id: child
        for child in children
    }

    for record in dependency_plan.records:
        child = child_by_ref.get(record.dependent_child_ref)

        if child is None:
            continue

        child.suggested_dependency_refs = list(record.depends_on_child_refs)


def _detect_dependency_cycles(
    records: List[DecompositionDependencyRecord],
) -> List[List[str]]:
    graph = {
        record.dependent_child_ref: list(record.depends_on_child_refs)
        for record in records
    }

    cycles: List[List[str]] = []

    visiting: set[str] = set()
    visited: set[str] = set()

    def visit(node_ref: str, path: List[str]) -> None:
        if node_ref in visiting:
            try:
                start = path.index(node_ref)
            except ValueError:
                start = 0
            cycles.append(path[start:] + [node_ref])
            return

        if node_ref in visited:
            return

        visiting.add(node_ref)

        for dependency_ref in graph.get(node_ref, []):
            visit(dependency_ref, path + [dependency_ref])

        visiting.remove(node_ref)
        visited.add(node_ref)

    for node_ref in graph:
        visit(node_ref, [node_ref])

    return cycles


def validate_decomposition_proposal_model(
    proposal: ObjectiveDecompositionProposal,
) -> DecompositionProposalValidationResult:
    """
    Validate V4.11.2 proposal data shape.

    This does not judge whether the proposed decomposition is good.
    It only verifies that the proposal is structurally safe and reviewable.
    """

    warnings: List[str] = []
    checks_passed = 0
    checks_failed = 0

    def check(condition: bool, warning_flag: str) -> None:
        nonlocal checks_passed, checks_failed

        if condition:
            checks_passed += 1
        else:
            checks_failed += 1
            warnings.append(warning_flag)

    check(bool(_clean_text(proposal.proposal_id)), "missing_proposal_id")
    check(bool(_clean_text(proposal.source_objective_label)), "missing_source_objective_label")
    check(proposal.proposal_status == "draft", "proposal_not_draft")
    check(bool(proposal.proposed_children), "missing_proposed_children")

    child_refs = [
        child.proposed_child_id
        for child in proposal.proposed_children
    ]
    child_ref_set = set(child_refs)

    check(len(child_refs) == len(child_ref_set), "duplicate_proposed_child_refs")

    for child in proposal.proposed_children:
        check(bool(_clean_text(child.proposed_child_id)), "child_missing_id")
        check(bool(_clean_text(child.label)), "child_missing_label")
        check(bool(_clean_text(child.description)), "child_missing_description")
        check(bool(_clean_text(child.instructions)), "child_missing_instructions")
        check(bool(_clean_text(child.suggested_runtime_target_ref)), "child_missing_runtime_target_ref")

        for dependency_ref in child.suggested_dependency_refs:
            check(
                dependency_ref in child_ref_set,
                f"child_dependency_ref_missing:{dependency_ref}",
            )

    dependency_plan = proposal.dependency_plan

    check(
        dependency_plan.revision_loops_are_followups is True,
        "revision_loops_not_marked_as_followups",
    )
    check(
        dependency_plan.allow_dependency_cycles is False,
        "dependency_plan_allows_cycles",
    )

    for record in dependency_plan.records:
        check(
            record.dependent_child_ref in child_ref_set,
            f"dependency_dependent_child_missing:{record.dependent_child_ref}",
        )

        check(
            record.dependent_child_ref not in record.depends_on_child_refs,
            f"dependency_self_reference:{record.dependent_child_ref}",
        )

        for dependency_ref in record.depends_on_child_refs:
            check(
                dependency_ref in child_ref_set,
                f"dependency_source_child_missing:{dependency_ref}",
            )

    cycles = _detect_dependency_cycles(dependency_plan.records)

    check(not cycles, "dependency_cycle_detected")

    context_policy = proposal.context_policy

    check(
        context_policy.raw_artifact_bodies_allowed is False,
        "context_policy_allows_raw_artifact_bodies",
    )
    check(
        context_policy.unrelated_branch_context_allowed is False,
        "context_policy_allows_unrelated_branch_context",
    )
    check(
        context_policy.global_memory_allowed is False,
        "context_policy_allows_global_memory",
    )

    revision_policy = proposal.revision_policy

    check(
        revision_policy.revision_loops_create_hard_dependencies is False,
        "revision_policy_creates_hard_dependency_loops",
    )
    check(
        revision_policy.revision_recommendations_require_operator_approval is True,
        "revision_policy_lacks_operator_approval",
    )
    check(
        revision_policy.accepted_canon_not_overwritten_automatically is True,
        "revision_policy_allows_auto_canon_overwrite",
    )

    is_valid = checks_failed == 0

    if is_valid:
        explanation = "Decomposition proposal model is structurally valid."
    else:
        explanation = (
            "Decomposition proposal model has structural warnings: "
            + ", ".join(warnings)
        )

    return DecompositionProposalValidationResult(
        is_valid=is_valid,
        warning_flags=warnings,
        checks_passed=checks_passed,
        checks_failed=checks_failed,
        explanation_summary=explanation,
    )

# ============================================================
# DRAFT TEMPLATE BUILDERS
# ============================================================

def _build_game_design_children() -> List[ProposedChildObjective]:
    return [
        _make_child(
            label="Core Gameplay Loop",
            description=(
                "Define the main player activity loop, success conditions, "
                "failure conditions, and repeatable moment-to-moment experience."
            ),
            suggested_artifact_target="Core gameplay loop brief",
            suggested_constraints=[
                "Keep the first pass prototype-sized.",
                "Include player action, feedback, reward, and failure cases.",
            ],
            rationale="A game-like objective needs its playable loop defined before expanding content.",
            priority=1,
        ),
        _make_child(
            label="World and Content Scope",
            description=(
                "Define the initial playable world slice, major locations, content boundaries, "
                "and what is explicitly out of scope for the prototype."
            ),
            suggested_artifact_target="World/content scope brief",
            suggested_constraints=[
                "Limit the first pass to one starter area or equivalent slice.",
                "Separate prototype content from future expansion content.",
            ],
            rationale="Broad game objectives tend to sprawl unless world/content scope is constrained early.",
            priority=2,
        ),
        _make_child(
            label="Systems and Mechanics",
            description=(
                "Define the initial mechanics, progression rules, interaction systems, "
                "and implementation-facing system notes."
            ),
            suggested_artifact_target="Systems/mechanics brief",
            suggested_constraints=[
                "Focus on the smallest playable system set.",
                "Avoid full production architecture in the first draft.",
            ],
            rationale="System rules need their own child objective so mechanics do not get mixed with content writing.",
            priority=3,
        ),
        _make_child(
            label="Prototype Review Criteria",
            description=(
                "Define how the prototype plan will be reviewed for coherence, feasibility, "
                "scope control, and next-step readiness."
            ),
            suggested_artifact_target="Prototype review checklist",
            suggested_constraints=[
                "Include feasibility, clarity, scope risk, and missing-dependency checks.",
            ],
            rationale="A review child objective gives the hierarchy a clear verification point.",
            priority=4,
        ),
    ]


def _build_research_plan_children() -> List[ProposedChildObjective]:
    return [
        _make_child(
            label="Background Research",
            description=(
                "Gather the core background facts, known constraints, relevant history, "
                "and key sources needed to understand the objective."
            ),
            suggested_artifact_target="Background research summary",
            suggested_constraints=[
                "Separate verified facts from assumptions.",
                "Capture source gaps and uncertainty.",
            ],
            rationale="Research objectives need a grounded fact base before recommendations.",
            priority=1,
        ),
        _make_child(
            label="Constraint and Risk Review",
            description=(
                "Identify legal, technical, safety, cost, timing, or feasibility constraints "
                "that could change the plan."
            ),
            suggested_artifact_target="Constraint and risk brief",
            suggested_constraints=[
                "Flag unknowns explicitly.",
                "Do not treat uncertain claims as established facts.",
            ],
            rationale="Constraint review prevents false progress on incomplete assumptions.",
            priority=2,
        ),
        _make_child(
            label="Actionable Next-Step Plan",
            description=(
                "Turn the research into a practical sequence of next steps, decision points, "
                "and follow-up questions."
            ),
            suggested_artifact_target="Next-step action plan",
            suggested_constraints=[
                "Keep steps realistic and ordered.",
                "Include what should be checked before execution.",
            ],
            rationale="The parent objective needs a usable action plan rather than only background notes.",
            priority=3,
        ),
    ]


def _build_document_artifact_children() -> List[ProposedChildObjective]:
    return [
        _make_child(
            label="Audience and Purpose Framing",
            description=(
                "Define who the document is for, what it needs to accomplish, "
                "and what the reader should understand after reading it."
            ),
            suggested_artifact_target="Audience/purpose framing notes",
            suggested_constraints=[
                "Name the target reader.",
                "Name the practical use of the document.",
            ],
            rationale="Document objectives need audience framing before drafting.",
            priority=1,
        ),
        _make_child(
            label="Draft Artifact",
            description=(
                "Produce the first usable version of the requested document or text artifact."
            ),
            suggested_artifact_target="First-pass draft artifact",
            suggested_constraints=[
                "Keep it coherent, inspectable, and revision-friendly.",
            ],
            rationale="The main production child objective should create the artifact itself.",
            priority=2,
        ),
        _make_child(
            label="Review and Tightening Pass",
            description=(
                "Review the draft for clarity, completeness, alignment, and readiness "
                "for the intended use."
            ),
            suggested_artifact_target="Review notes and revised draft recommendations",
            suggested_constraints=[
                "Separate polish issues from structural issues.",
                "Flag missing information clearly.",
            ],
            rationale="The review child objective protects against rubber-stamping the first draft.",
            priority=3,
        ),
    ]


def _build_generic_children(objective_label: str) -> List[ProposedChildObjective]:
    label = _clean_text(objective_label) or "Current Objective"

    return [
        _make_child(
            label=f"{label} — Scope Definition",
            description=(
                "Clarify the objective boundaries, intended output, constraints, "
                "and what should not be included in the first pass."
            ),
            suggested_artifact_target="Scope definition brief",
            suggested_constraints=[
                "Define the smallest useful first version.",
                "List exclusions explicitly.",
            ],
            rationale="Broad objectives need scope control before execution.",
            priority=1,
        ),
        _make_child(
            label=f"{label} — Main Work Product",
            description=(
                "Produce the primary artifact or work product requested by the parent objective."
            ),
            suggested_artifact_target="Primary work product",
            suggested_constraints=[
                "Keep the output inspectable and handoff-ready.",
            ],
            rationale="The main child objective should produce the central deliverable.",
            priority=2,
        ),
        _make_child(
            label=f"{label} — Review and Next Steps",
            description=(
                "Review the work product, identify gaps, and produce a practical next-step plan."
            ),
            suggested_artifact_target="Review and next-step summary",
            suggested_constraints=[
                "Identify blockers, risks, and unresolved decisions.",
            ],
            rationale="The parent objective needs a compact upward summary after work is produced.",
            priority=3,
        ),
    ]


def _select_child_templates(
    *,
    objective_label: str,
    objective_description: str,
    artifact_target: str,
    constraints: str,
) -> List[ProposedChildObjective]:
    bundle = _source_bundle(
        objective_label=objective_label,
        objective_description=objective_description,
        artifact_target=artifact_target,
        constraints=constraints,
    )

    if _contains_any(
        bundle,
        [
            "game",
            "rpg",
            "mmorpg",
            "dungeon",
            "combat",
            "player",
            "quest",
            "prototype",
        ],
    ):
        return _build_game_design_children()

    if _contains_any(
        bundle,
        [
            "research",
            "investigate",
            "study",
            "sources",
            "legal",
            "historical",
            "evidence",
        ],
    ):
        return _build_research_plan_children()

    if _contains_any(
        bundle,
        [
            "document",
            "brief",
            "write",
            "draft",
            "summary",
            "proposal",
            "one-page",
            "text artifact",
        ],
    ):
        return _build_document_artifact_children()

    return _build_generic_children(objective_label)


def _build_assumptions(
    *,
    objective_label: str,
    objective_description: str,
    artifact_target: str,
    constraints: str,
) -> List[str]:
    assumptions = [
        "The parent objective is broad enough to benefit from child objective structure.",
        "The proposed children are draft planning units, not approved live work units.",
    ]

    if artifact_target:
        assumptions.append(
            f"The requested artifact target is: {artifact_target}."
        )
    else:
        assumptions.append(
            "No specific artifact target was provided, so the proposal uses generic artifact targets."
        )

    if constraints:
        assumptions.append(
            "Provided constraints should be preserved during operator review."
        )
    else:
        assumptions.append(
            "No explicit constraints were provided, so scope limits should be reviewed carefully."
        )

    return assumptions


def _build_open_questions(
    *,
    objective_label: str,
    objective_description: str,
    artifact_target: str,
    constraints: str,
) -> List[str]:
    questions = [
        "Which proposed child objectives should be approved, edited, rejected, or merged?",
        "What is the smallest useful first version of this objective?",
    ]

    if not objective_description:
        questions.append("What additional description is needed to make the parent objective actionable?")

    if not artifact_target:
        questions.append("What concrete artifact should the first approved child objective produce?")

    if not constraints:
        questions.append("What constraints should limit scope, length, cost, risk, or implementation depth?")

    return questions


def _build_scope_limits(
    *,
    objective_label: str,
    objective_description: str,
    artifact_target: str,
    constraints: str,
) -> List[str]:
    limits = [
        "Do not create live objective tree nodes until operator approval exists.",
        "Do not spawn or assign new triads from this draft proposal.",
        "Keep the first decomposition shallow unless the operator asks for nested planning.",
    ]

    bundle = _source_bundle(
        objective_label=objective_label,
        objective_description=objective_description,
        artifact_target=artifact_target,
        constraints=constraints,
    )

    if _contains_any(bundle, ["mmorpg", "large system", "platform", "full game", "from scratch"]):
        limits.append(
            "Treat the objective as too broad for direct execution; constrain it to a prototype-sized first pass."
        )

    return limits


# ============================================================
# PUBLIC BUILDER
# ============================================================

def build_objective_decomposition_proposal(
    *,
    objective_label: str,
    objective_description: str = "",
    artifact_target: str = "",
    constraints: str = "",
    notes: str = "",
) -> ObjectiveDecompositionProposal:
    """
    Build a draft decomposition proposal.

    V4.4 intentionally returns a proposal object only.
    It does not mutate ObjectiveTree or create ObjectiveTreeNode objects.
    """

    objective_label = _clean_text(objective_label)
    objective_description = _clean_text(objective_description)
    artifact_target = _clean_text(artifact_target)
    constraints = _clean_text(constraints)

    if not objective_label:
        raise ValueError("objective_label cannot be empty.")

    children = _select_child_templates(
        objective_label=objective_label,
        objective_description=objective_description,
        artifact_target=artifact_target,
        constraints=constraints,
    )

    dependency_plan = build_linear_dependency_plan_for_children(
        children,
        plan_notes=(
            "V4.11.2 structural dependency draft. V4.11.3 will replace this "
            "with objective-sensitive proposal generation."
        ),
    )
    _sync_child_dependency_refs_from_plan(children, dependency_plan)

    context_policy = DecompositionContextPolicy(
        policy_notes=[
            "Use parent objective and source constraints.",
            "Use accepted dependency summaries after approval and execution.",
            "Use selected sibling summaries only when relevant.",
            "Do not include unrelated branch summaries.",
            "Do not load raw artifact bodies into child context.",
        ],
    )

    revision_policy = DecompositionRevisionPolicy(
        policy_notes=[
            "Continuity/review children may recommend revisions.",
            "Recommended revisions must become operator-approved follow-up work.",
            "Do not create hard circular dependencies for revision loops.",
            "Do not overwrite accepted canon automatically.",
        ],
    )

    return ObjectiveDecompositionProposal(
        proposal_id=make_decomposition_proposal_id(),
        source_objective_label=objective_label,
        source_objective_description=objective_description,
        source_artifact_target=artifact_target,
        source_constraints=constraints,
        proposed_children=children,
        dependency_plan=dependency_plan,
        context_policy=context_policy,
        revision_policy=revision_policy,
        assumptions=_build_assumptions(
            objective_label=objective_label,
            objective_description=objective_description,
            artifact_target=artifact_target,
            constraints=constraints,
        ),
        open_questions=_build_open_questions(
            objective_label=objective_label,
            objective_description=objective_description,
            artifact_target=artifact_target,
            constraints=constraints,
        ),
        recommended_scope_limits=_build_scope_limits(
            objective_label=objective_label,
            objective_description=objective_description,
            artifact_target=artifact_target,
            constraints=constraints,
        ),
        proposal_status="draft",
        notes=_clean_text(notes),
    )

# ============================================================
# RUNTIME BRIDGE HELPERS
# ============================================================

def build_objective_decomposition_proposal_from_cycle(
    cycle: Any,
    *,
    notes: str = "",
) -> ObjectiveDecompositionProposal:
    """
    Build a draft decomposition proposal from the current runtime cycle.

    V4.4 bridge rule:
    - read current cycle/job objective fields
    - produce a draft ObjectiveDecompositionProposal
    - do NOT mutate ObjectiveTree
    - do NOT create triads
    - do NOT route work
    """

    job = getattr(cycle, "job", None)

    if job is None:
        raise ValueError("Cannot build decomposition proposal: cycle has no job.")

    root_field = getattr(job, "root_objective_field", None)
    local_field = getattr(job, "local_objective_field", None)

    if root_field is None:
        raise ValueError(
            "Cannot build decomposition proposal: job has no root objective field."
        )

    root_label = _clean_text(getattr(root_field, "label", ""))
    root_description = _clean_text(getattr(root_field, "description", ""))
    root_success_notes = _clean_text(getattr(root_field, "success_notes", ""))

    local_label = ""
    local_description = ""
    local_success_notes = ""

    if local_field is not None:
        local_label = _clean_text(getattr(local_field, "label", ""))
        local_description = _clean_text(getattr(local_field, "description", ""))
        local_success_notes = _clean_text(getattr(local_field, "success_notes", ""))

    objective_label = root_label or local_label

    objective_description_parts = [
        part
        for part in [
            root_description,
            local_description,
        ]
        if part
    ]

    objective_description = "\n\n".join(objective_description_parts)

    constraints_parts = [
        part
        for part in [
            root_success_notes,
            local_success_notes,
        ]
        if part
    ]

    constraints = "\n\n".join(constraints_parts)

    artifact_target = local_label or _clean_text(getattr(job, "triad_ref", ""))

    return build_objective_decomposition_proposal(
        objective_label=objective_label,
        objective_description=objective_description,
        artifact_target=artifact_target,
        constraints=constraints,
        notes=notes,
    )

# ============================================================
# V4.5 OPERATOR-APPROVED DECOMPOSITION WORKFLOW
# ============================================================
#
# Purpose:
# - Convert draft proposed child objectives into live ObjectiveTree nodes
#   only after explicit operator decision.
#
# Boundary:
# - Approval is explicit.
# - Rejection does not mutate the tree.
# - Edit-and-approve records edited values.
# - No recursive unattended expansion.
# - No triad spawning.
# - No routing.
# - No AI-owned hierarchy authority.


DECOMPOSITION_DECISION_APPROVE = "approve"
DECOMPOSITION_DECISION_REJECT = "reject"
DECOMPOSITION_DECISION_EDIT_AND_APPROVE = "edit_and_approve"

_ALLOWED_DECOMPOSITION_DECISIONS = {
    DECOMPOSITION_DECISION_APPROVE,
    DECOMPOSITION_DECISION_REJECT,
    DECOMPOSITION_DECISION_EDIT_AND_APPROVE,
}


@dataclass
class ObjectiveDecompositionDecision:
    """
    One explicit operator decision for one proposed child objective.

    V4.5 rule:
    A proposal alone does not mutate the tree.
    A decision is required before any proposed child can become live structure.
    """

    decision_id: str
    proposal_id: str
    proposed_child_id: str

    decision_type: str

    operator_note: str = ""

    edited_label: str = ""
    edited_description: str = ""
    edited_artifact_target: str = ""
    edited_constraints: List[str] = field(default_factory=list)

    decided_by: str = "operator"

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class ApprovedObjectiveTreeMutation:
    """
    Audit record for a V4.5 decomposition decision.

    For approve/edit-and-approve:
    - created_objective_node_id points to the new live ObjectiveTree node.

    For reject:
    - created_objective_node_id stays None.
    - mutation_status should show rejection/no mutation.
    """

    mutation_id: str
    proposal_id: str
    proposed_child_id: str
    decision_id: str

    parent_objective_node_id: str
    created_objective_node_id: Optional[str]

    action_type: str
    mutation_status: str

    approved_label: str = ""
    approved_description: str = ""
    approved_artifact_target: str = ""
    approved_constraints: List[str] = field(default_factory=list)

    operator_note: str = ""

    def to_dict(self) -> dict:
        return asdict(self)


def make_decomposition_decision_id() -> str:
    return f"decomposition_decision_{uuid.uuid4().hex[:8]}"


def make_approved_tree_mutation_id() -> str:
    return f"approved_tree_mutation_{uuid.uuid4().hex[:8]}"


def build_objective_decomposition_decision(
    *,
    proposal_id: str,
    proposed_child_id: str,
    decision_type: str,
    operator_note: str = "",
    edited_label: str = "",
    edited_description: str = "",
    edited_artifact_target: str = "",
    edited_constraints: Optional[List[str]] = None,
    decided_by: str = "operator",
) -> ObjectiveDecompositionDecision:
    """
    Build one explicit operator decision.

    decision_type must be:
    - approve
    - reject
    - edit_and_approve
    """

    proposal_id = _clean_text(proposal_id)
    proposed_child_id = _clean_text(proposed_child_id)
    decision_type = _clean_text(decision_type)

    if not proposal_id:
        raise ValueError("proposal_id cannot be empty.")

    if not proposed_child_id:
        raise ValueError("proposed_child_id cannot be empty.")

    if decision_type not in _ALLOWED_DECOMPOSITION_DECISIONS:
        raise ValueError(
            f"Unsupported decomposition decision type: {decision_type}. "
            f"Allowed: {sorted(_ALLOWED_DECOMPOSITION_DECISIONS)}"
        )

    return ObjectiveDecompositionDecision(
        decision_id=make_decomposition_decision_id(),
        proposal_id=proposal_id,
        proposed_child_id=proposed_child_id,
        decision_type=decision_type,
        operator_note=_clean_text(operator_note),
        edited_label=_clean_text(edited_label),
        edited_description=_clean_text(edited_description),
        edited_artifact_target=_clean_text(edited_artifact_target),
        edited_constraints=edited_constraints or [],
        decided_by=_clean_text(decided_by) or "operator",
    )


def get_proposed_child_by_id(
    proposal: ObjectiveDecompositionProposal,
    proposed_child_id: str,
) -> ProposedChildObjective:
    proposed_child_id = _clean_text(proposed_child_id)

    for child in proposal.proposed_children:
        if child.proposed_child_id == proposed_child_id:
            return child

    raise KeyError(f"No proposed child found: {proposed_child_id}")


def _build_approved_child_values(
    child: ProposedChildObjective,
    decision: ObjectiveDecompositionDecision,
) -> tuple[str, str, str, List[str]]:
    """
    Return approved label/description/artifact/constraints.

    For normal approve:
    - use proposal child values.

    For edit_and_approve:
    - edited values override proposal child values when provided.
    """

    if decision.decision_type == DECOMPOSITION_DECISION_EDIT_AND_APPROVE:
        label = _clean_text(decision.edited_label) or child.label
        description = _clean_text(decision.edited_description) or child.description
        artifact_target = (
            _clean_text(decision.edited_artifact_target)
            or child.suggested_artifact_target
        )
        constraints = (
            decision.edited_constraints
            if decision.edited_constraints
            else child.suggested_constraints
        )
    else:
        label = child.label
        description = child.description
        artifact_target = child.suggested_artifact_target
        constraints = child.suggested_constraints

    if not _clean_text(label):
        raise ValueError("Approved child objective label cannot be empty.")

    if not _clean_text(description):
        raise ValueError("Approved child objective description cannot be empty.")

    return (
        _clean_text(label),
        _clean_text(description),
        _clean_text(artifact_target),
        constraints,
    )


def _build_objective_tree_node_notes(
    *,
    child: ProposedChildObjective,
    decision: ObjectiveDecompositionDecision,
    approved_artifact_target: str,
    approved_constraints: List[str],
) -> str:
    lines = [
        "Created from V4.5 operator-approved decomposition workflow.",
        f"Proposal child ID: {child.proposed_child_id}",
        f"Decision ID: {decision.decision_id}",
        f"Decision Type: {decision.decision_type}",
    ]

    if approved_artifact_target:
        lines.append(f"Approved Artifact Target: {approved_artifact_target}")

    if approved_constraints:
        lines.append("Approved Constraints:")
        for constraint in approved_constraints:
            lines.append(f"- {constraint}")

    if child.rationale:
        lines.append(f"Original Proposal Rationale: {child.rationale}")

    if decision.operator_note:
        lines.append(f"Operator Note: {decision.operator_note}")

    return "\n".join(lines)


def apply_decomposition_decision_to_tree(
    *,
    tree: ObjectiveTree,
    parent_objective_node_id: str,
    proposal: ObjectiveDecompositionProposal,
    decision: ObjectiveDecompositionDecision,
) -> ApprovedObjectiveTreeMutation:
    """
    Apply one operator decision to an ObjectiveTree.

    Approve / edit_and_approve:
    - creates one child ObjectiveTreeNode under the selected parent.

    Reject:
    - records rejection but does not mutate the tree.
    """

    if decision.proposal_id != proposal.proposal_id:
        raise ValueError(
            "Decision proposal_id does not match proposal. "
            f"decision={decision.proposal_id}, proposal={proposal.proposal_id}"
        )

    parent = tree.get_node(parent_objective_node_id)
    child = get_proposed_child_by_id(
        proposal,
        decision.proposed_child_id,
    )

    if decision.decision_type == DECOMPOSITION_DECISION_REJECT:
        return ApprovedObjectiveTreeMutation(
            mutation_id=make_approved_tree_mutation_id(),
            proposal_id=proposal.proposal_id,
            proposed_child_id=child.proposed_child_id,
            decision_id=decision.decision_id,
            parent_objective_node_id=parent.objective_node_id,
            created_objective_node_id=None,
            action_type=DECOMPOSITION_DECISION_REJECT,
            mutation_status="rejected_no_mutation",
            approved_label=child.label,
            approved_description=child.description,
            approved_artifact_target=child.suggested_artifact_target,
            approved_constraints=child.suggested_constraints,
            operator_note=decision.operator_note,
        )

    (
        approved_label,
        approved_description,
        approved_artifact_target,
        approved_constraints,
    ) = _build_approved_child_values(child, decision)

    created_node = tree.add_child_node(
        parent_objective_node_id=parent.objective_node_id,
        label=approved_label,
        objective_field_ref=f"field_from_{child.proposed_child_id}",
        description=approved_description,
        status=OBJECTIVE_NODE_STATUS_PROPOSED,
        assigned_triad_ref=None,
        created_by="operator_approved_decomposition",
        notes=_build_objective_tree_node_notes(
            child=child,
            decision=decision,
            approved_artifact_target=approved_artifact_target,
            approved_constraints=approved_constraints,
        ),
        metadata={
            "source": "v4_5_operator_approved_decomposition",
            "proposal_id": proposal.proposal_id,
            "proposed_child_id": child.proposed_child_id,
            "decision_id": decision.decision_id,
            "decision_type": decision.decision_type,
            "approved_artifact_target": approved_artifact_target,
            "approved_constraints": approved_constraints,
        },
    )

    return ApprovedObjectiveTreeMutation(
        mutation_id=make_approved_tree_mutation_id(),
        proposal_id=proposal.proposal_id,
        proposed_child_id=child.proposed_child_id,
        decision_id=decision.decision_id,
        parent_objective_node_id=parent.objective_node_id,
        created_objective_node_id=created_node.objective_node_id,
        action_type=decision.decision_type,
        mutation_status="applied",
        approved_label=approved_label,
        approved_description=approved_description,
        approved_artifact_target=approved_artifact_target,
        approved_constraints=approved_constraints,
        operator_note=decision.operator_note,
    )


def apply_decomposition_decisions_to_tree(
    *,
    tree: ObjectiveTree,
    parent_objective_node_id: str,
    proposal: ObjectiveDecompositionProposal,
    decisions: List[ObjectiveDecompositionDecision],
) -> List[ApprovedObjectiveTreeMutation]:
    """
    Apply multiple explicit operator decisions.

    This does not recursively expand proposed children.
    Each decision affects only one proposed child objective.
    """

    mutations: List[ApprovedObjectiveTreeMutation] = []

    for decision in decisions:
        mutation = apply_decomposition_decision_to_tree(
            tree=tree,
            parent_objective_node_id=parent_objective_node_id,
            proposal=proposal,
            decision=decision,
        )
        mutations.append(mutation)

    return mutations


def format_objective_decomposition_decision(
    decision: ObjectiveDecompositionDecision,
) -> str:
    lines = [
        "OBJECTIVE DECOMPOSITION DECISION",
        "--------------------------------",
        f"Decision ID: {decision.decision_id}",
        f"Proposal ID: {decision.proposal_id}",
        f"Proposed Child ID: {decision.proposed_child_id}",
        f"Decision Type: {decision.decision_type}",
        f"Decided By: {decision.decided_by}",
        f"Operator Note: {decision.operator_note or 'none'}",
    ]

    if decision.decision_type == DECOMPOSITION_DECISION_EDIT_AND_APPROVE:
        lines.extend(
            [
                "",
                "Edited Values:",
                f"  Label: {decision.edited_label or 'use original'}",
                f"  Description: {decision.edited_description or 'use original'}",
                f"  Artifact Target: {decision.edited_artifact_target or 'use original'}",
                "  Constraints:",
            ]
        )

        if decision.edited_constraints:
            for constraint in decision.edited_constraints:
                lines.append(f"    - {constraint}")
        else:
            lines.append("    use original")

    return "\n".join(lines)


def format_approved_objective_tree_mutation(
    mutation: ApprovedObjectiveTreeMutation,
) -> str:
    lines = [
        "APPROVED OBJECTIVE TREE MUTATION",
        "--------------------------------",
        f"Mutation ID: {mutation.mutation_id}",
        f"Proposal ID: {mutation.proposal_id}",
        f"Proposed Child ID: {mutation.proposed_child_id}",
        f"Decision ID: {mutation.decision_id}",
        f"Action Type: {mutation.action_type}",
        f"Mutation Status: {mutation.mutation_status}",
        f"Parent Objective Node ID: {mutation.parent_objective_node_id}",
        f"Created Objective Node ID: {mutation.created_objective_node_id or 'none'}",
        f"Approved Label: {mutation.approved_label or 'none'}",
        f"Approved Description: {mutation.approved_description or 'none'}",
        f"Approved Artifact Target: {mutation.approved_artifact_target or 'none'}",
        "Approved Constraints:",
    ]

    if mutation.approved_constraints:
        for constraint in mutation.approved_constraints:
            lines.append(f"  - {constraint}")
    else:
        lines.append("  none")

    lines.append(f"Operator Note: {mutation.operator_note or 'none'}")

    return "\n".join(lines)


def format_approved_objective_tree_mutations(
    mutations: List[ApprovedObjectiveTreeMutation],
) -> str:
    if not mutations:
        return "No objective tree mutations recorded."

    parts: List[str] = []

    for index, mutation in enumerate(mutations, start=1):
        parts.append(f"[{index}]")
        parts.append(format_approved_objective_tree_mutation(mutation))

    return "\n\n".join(parts)

# ============================================================
# FORMATTERS
# ============================================================

def format_decomposition_dependency_plan(
    plan: DecompositionDependencyPlan,
) -> str:
    if plan is None:
        return "none"

    lines = [
        "DECOMPOSITION DEPENDENCY PLAN",
        "-----------------------------",
        f"Version: {plan.dependency_version}",
        f"Revision Loops Are Follow-Ups: {plan.revision_loops_are_followups}",
        f"Allow Dependency Cycles: {plan.allow_dependency_cycles}",
        f"Notes: {plan.plan_notes or 'none'}",
        "",
        "Records:",
    ]

    if not plan.records:
        lines.append("  none")
    else:
        for record in plan.records:
            deps = (
                ", ".join(record.depends_on_child_refs)
                if record.depends_on_child_refs
                else "none"
            )

            lines.extend(
                [
                    f"  - Child: {record.dependent_child_ref}",
                    f"    Depends On: {deps}",
                    f"    Hard Dependency: {record.is_hard_dependency}",
                    f"    Notes: {record.dependency_notes or 'none'}",
                ]
            )

    return "\n".join(lines)


def format_decomposition_context_policy(
    policy: DecompositionContextPolicy,
) -> str:
    if policy is None:
        return "none"

    lines = [
        "DECOMPOSITION CONTEXT POLICY",
        "----------------------------",
        f"Version: {policy.context_version}",
        f"Include Parent Objective: {policy.include_parent_objective}",
        f"Include Dependency Summaries: {policy.include_dependency_summaries}",
        f"Include Selected Sibling Summaries: {policy.include_selected_sibling_summaries}",
        f"Include Parent Canon: {policy.include_parent_canon}",
        f"Include Scope Constraints: {policy.include_scope_constraints}",
        f"Raw Artifact Bodies Allowed: {policy.raw_artifact_bodies_allowed}",
        f"Unrelated Branch Context Allowed: {policy.unrelated_branch_context_allowed}",
        f"Global Memory Allowed: {policy.global_memory_allowed}",
        f"Sibling Summary Policy: {policy.sibling_summary_policy}",
        "Policy Notes:",
    ]

    if policy.policy_notes:
        for note in policy.policy_notes:
            lines.append(f"  - {note}")
    else:
        lines.append("  none")

    return "\n".join(lines)


def format_decomposition_revision_policy(
    policy: DecompositionRevisionPolicy,
) -> str:
    if policy is None:
        return "none"

    lines = [
        "DECOMPOSITION REVISION POLICY",
        "-----------------------------",
        f"Version: {policy.revision_version}",
        f"Revision Loops Create Hard Dependencies: {policy.revision_loops_create_hard_dependencies}",
        f"Revision Recommendations Require Operator Approval: {policy.revision_recommendations_require_operator_approval}",
        f"Accepted Canon Not Overwritten Automatically: {policy.accepted_canon_not_overwritten_automatically}",
        f"Follow-Up Task Policy: {policy.follow_up_task_policy}",
        "Policy Notes:",
    ]

    if policy.policy_notes:
        for note in policy.policy_notes:
            lines.append(f"  - {note}")
    else:
        lines.append("  none")

    return "\n".join(lines)


def format_decomposition_proposal_validation_result(
    result: DecompositionProposalValidationResult,
) -> str:
    lines = [
        "DECOMPOSITION PROPOSAL VALIDATION",
        "---------------------------------",
        f"Valid: {result.is_valid}",
        f"Checks Passed: {result.checks_passed}",
        f"Checks Failed: {result.checks_failed}",
        "Warnings:",
    ]

    if result.warning_flags:
        for warning in result.warning_flags:
            lines.append(f"  - {warning}")
    else:
        lines.append("  none")

    lines.extend(
        [
            "",
            "Summary:",
            result.explanation_summary or "none",
        ]
    )

    return "\n".join(lines)


def format_proposed_child_objective(child: ProposedChildObjective) -> str:
    dependency_refs = (
        ", ".join(child.suggested_dependency_refs)
        if child.suggested_dependency_refs
        else "none"
    )

    lines = [
        f"Proposed Child ID: {child.proposed_child_id}",
        f"Label: {child.label}",
        f"Priority: {child.priority}",
        f"Priority Order: {child.priority_order}",
        f"Runtime Target Ref: {child.suggested_runtime_target_ref or 'none'}",
        f"Artifact Target: {child.suggested_artifact_target or 'none'}",
        f"Dependency Refs: {dependency_refs}",
        f"Description: {child.description}",
        f"Instructions: {child.instructions or 'none'}",
        f"Scope Notes: {child.scope_notes or 'none'}",
        f"Context Policy Notes: {child.context_policy_notes or 'none'}",
        f"Rationale: {child.rationale or 'none'}",
        "Suggested Constraints:",
    ]

    if child.suggested_constraints:
        for constraint in child.suggested_constraints:
            lines.append(f"  - {constraint}")
    else:
        lines.append("  none")

    return "\n".join(lines)


def format_objective_decomposition_proposal(
    proposal: ObjectiveDecompositionProposal,
) -> str:
    lines = [
        "OBJECTIVE DECOMPOSITION PROPOSAL",
        "--------------------------------",
        f"Proposal ID: {proposal.proposal_id}",
        f"Status: {proposal.proposal_status}",
        f"Created By: {proposal.created_by}",
        f"Version: {proposal.proposal_version}",
        "",
        "SOURCE OBJECTIVE",
        "----------------",
        f"Label: {proposal.source_objective_label}",
        f"Description: {proposal.source_objective_description or 'none'}",
        f"Artifact Target: {proposal.source_artifact_target or 'none'}",
        f"Constraints: {proposal.source_constraints or 'none'}",
        "",
        "PROPOSED CHILD OBJECTIVES",
        "-------------------------",
    ]

    if not proposal.proposed_children:
        lines.append("none")
    else:
        for index, child in enumerate(proposal.proposed_children, start=1):
            lines.append(f"[{index}]")
            lines.append(format_proposed_child_objective(child))
            lines.append("")

    lines.extend(
        [
            format_decomposition_dependency_plan(proposal.dependency_plan),
            "",
            format_decomposition_context_policy(proposal.context_policy),
            "",
            format_decomposition_revision_policy(proposal.revision_policy),
            "",
            "ASSUMPTIONS",
            "-----------",
        ]
    )

    if proposal.assumptions:
        for assumption in proposal.assumptions:
            lines.append(f"- {assumption}")
    else:
        lines.append("none")

    lines.extend(
        [
            "",
            "OPEN QUESTIONS",
            "--------------",
        ]
    )

    if proposal.open_questions:
        for question in proposal.open_questions:
            lines.append(f"- {question}")
    else:
        lines.append("none")

    lines.extend(
        [
            "",
            "RECOMMENDED SCOPE LIMITS",
            "------------------------",
        ]
    )

    if proposal.recommended_scope_limits:
        for limit in proposal.recommended_scope_limits:
            lines.append(f"- {limit}")
    else:
        lines.append("none")

    if proposal.notes:
        lines.extend(["", "NOTES", "-----", proposal.notes])

    return "\n".join(lines)