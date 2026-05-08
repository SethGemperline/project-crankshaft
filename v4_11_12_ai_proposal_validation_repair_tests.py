from __future__ import annotations

import copy
import json

from microcycle import build_demo_microcycle
from objective_tree import build_objective_tree_from_cycle
from runtime_topology import build_runtime_topology_from_cycle

from ai_decomposition_adapter import (
    AIObjectiveDecompositionInputBundle,
    build_ai_decomposition_result_from_response,
    detect_stale_demo_leakage_terms,
    format_ai_decomposition_adapter_result,
)


# ============================================================
# PROJECT CRANKSHAFT V4.11.12
# AI PROPOSAL VALIDATION / REPAIR TESTS
# ============================================================
#
# Purpose:
# - Prove AI proposal repair fills safe optional blanks.
# - Prove unknown/self/duplicate dependency refs are removed.
# - Prove hard dependency cycles are repaired before proposal application.
# - Prove stale demo/story leakage is detected as blocking.
# - Prove repair remains proposal-state only and does not mutate
#   ObjectiveTree or RuntimeTopology.
#
# Boundary:
# - No UI wiring.
# - No editable proposal review changes.
# - No ParentOrchestrationUnit creation.
# - No ChildWorkAssignment creation.
# - No RuntimeTask creation.
# - No ObjectiveTree mutation.
# - No RuntimeTopology mutation.


def make_input_bundle() -> AIObjectiveDecompositionInputBundle:
    return AIObjectiveDecompositionInputBundle(
        objective_label="Plan a tiny rooftop pollinator garden",
        objective_description=(
            "Create a practical rooftop pollinator garden concept for a small urban building."
        ),
        artifact_target="Rooftop pollinator garden concept plan",
        audience_notes="Apartment building residents.",
        avoid_notes="Avoid unsafe roof loads and permanent construction.",
        constraints="Keep it lightweight, removable, low-cost, and weather-aware.",
        operator_notes="Concept package only.",
        triad_ref="triad_001",
    )


def test_missing_optional_child_fields_are_repaired_with_safe_defaults() -> None:
    payload = {
        "children": [
            {
                "label": "Rooftop Constraints",
                "description": "",
                "instructions": "",
                "artifact_target": "",
                "scope_notes": "",
                "dependencies": [],
                "suggested_order": 1,
            }
        ],
        "context_policy": "",
        "revision_policy": "",
        "assumptions": [],
        "open_questions": [],
    }

    result = build_ai_decomposition_result_from_response(
        input_bundle=make_input_bundle(),
        raw_response_text=json.dumps(payload),
        allow_deterministic_fallback=False,
    )

    assert result.is_usable(), format_ai_decomposition_adapter_result(result)
    assert result.repair_report is not None
    assert result.repair_report.filled_missing_fields

    child = result.proposal.proposed_children[0]

    assert child.description
    assert child.instructions
    assert child.suggested_artifact_target
    assert child.scope_notes

    print("PASS: missing_optional_child_fields_are_repaired_with_safe_defaults")
    print(format_ai_decomposition_adapter_result(result))
    print()


def test_unknown_self_and_duplicate_dependencies_are_removed() -> None:
    payload = {
        "children": [
            {
                "label": "Garden Constraints",
                "description": "Define rooftop constraints.",
                "instructions": "Define constraints.",
                "artifact_target": "Constraint brief",
                "scope_notes": "Do not design final layout.",
                "dependencies": [],
                "suggested_order": 1,
            },
            {
                "label": "Planter Layout",
                "description": "Create planter layout.",
                "instructions": "Create layout.",
                "artifact_target": "Layout concept",
                "scope_notes": "Concept only.",
                "dependencies": [
                    "Garden Constraints",
                    "Missing Child",
                    "Garden Constraints",
                    "Planter Layout",
                ],
                "suggested_order": 2,
            },
        ],
        "context_policy": "Use dependency summaries.",
        "revision_policy": "Operator approves revisions.",
    }

    result = build_ai_decomposition_result_from_response(
        input_bundle=make_input_bundle(),
        raw_response_text=json.dumps(payload),
        allow_deterministic_fallback=False,
    )

    assert result.is_usable(), format_ai_decomposition_adapter_result(result)
    assert result.repair_report is not None

    first_child = result.proposal.proposed_children[0]
    second_child = result.proposal.proposed_children[1]

    assert second_child.suggested_dependency_refs == [
        first_child.proposed_child_id
    ]

    assert result.unresolved_dependency_refs
    assert result.repair_report.removed_duplicate_dependency_refs
    assert result.repair_report.removed_self_dependency_refs

    # Unknown label was omitted during label-to-ref parsing, before repair.
    assert any("Missing Child" in item for item in result.unresolved_dependency_refs)

    print("PASS: unknown_self_and_duplicate_dependencies_are_removed")
    print(format_ai_decomposition_adapter_result(result))
    print()


def test_hard_dependency_cycle_is_repaired() -> None:
    payload = {
        "children": [
            {
                "label": "A",
                "description": "First child.",
                "instructions": "Do A.",
                "artifact_target": "A artifact",
                "scope_notes": "A scope.",
                "dependencies": ["B"],
                "suggested_order": 1,
            },
            {
                "label": "B",
                "description": "Second child.",
                "instructions": "Do B.",
                "artifact_target": "B artifact",
                "scope_notes": "B scope.",
                "dependencies": ["A"],
                "suggested_order": 2,
            },
        ],
        "context_policy": "Use dependency summaries.",
        "revision_policy": "No hard revision cycles.",
    }

    result = build_ai_decomposition_result_from_response(
        input_bundle=make_input_bundle(),
        raw_response_text=json.dumps(payload),
        allow_deterministic_fallback=False,
    )

    assert result.is_usable(), format_ai_decomposition_adapter_result(result)
    assert result.repair_report is not None
    assert result.repair_report.removed_cycle_edges

    total_dependency_edges = sum(
        len(child.suggested_dependency_refs)
        for child in result.proposal.proposed_children
    )

    assert total_dependency_edges == 1

    print("PASS: hard_dependency_cycle_is_repaired")
    print(format_ai_decomposition_adapter_result(result))
    print()


def test_stale_demo_leakage_is_blocking() -> None:
    payload = {
        "children": [
            {
                "label": "Crankshaft Concept Brief Draft",
                "description": "Create a one-page concept brief for Project Crankshaft.",
                "instructions": "Explain the crankshaft metaphor.",
                "artifact_target": "Project Crankshaft One-Page Concept Brief",
                "scope_notes": "Old stale demo output.",
                "dependencies": [],
                "suggested_order": 1,
            }
        ],
        "context_policy": "Use parent context.",
        "revision_policy": "Operator approval.",
    }

    result = build_ai_decomposition_result_from_response(
        input_bundle=make_input_bundle(),
        raw_response_text=json.dumps(payload),
        allow_deterministic_fallback=False,
    )

    assert result.is_usable() is False
    assert result.validation is not None
    assert result.validation.is_valid is False
    assert result.repair_report is not None
    assert result.repair_report.stale_demo_leakage_terms
    assert "stale_demo_leakage_detected" in result.validation.warning_flags

    print("PASS: stale_demo_leakage_is_blocking")
    print(format_ai_decomposition_adapter_result(result))
    print()


def test_stale_demo_detector_finds_story_and_default_terms() -> None:
    text = (
        "This mentions Project Crankshaft One-Page Concept Brief and also "
        "lost key hidden histories."
    )

    terms = detect_stale_demo_leakage_terms(text)

    assert "project crankshaft one-page concept brief" in terms
    assert "lost key" in terms
    assert "hidden histories" in terms

    print("PASS: stale_demo_detector_finds_story_and_default_terms")
    print()


def test_ai_repair_does_not_mutate_tree_or_topology() -> None:
    cycle = build_demo_microcycle()

    cycle.start_new_job(
        objective_label="Plan a tiny rooftop pollinator garden",
        objective_description="Create a rooftop pollinator garden concept.",
        artifact_target="Rooftop garden concept plan",
        constraints="Keep it removable and lightweight.",
    )

    tree = build_objective_tree_from_cycle(cycle)
    topology = build_runtime_topology_from_cycle(
        cycle,
        objective_tree=tree,
    )

    tree_before = copy.deepcopy(tree.to_dict())
    topology_before = copy.deepcopy(topology.to_dict())

    payload = {
        "children": [
            {
                "label": "A",
                "description": "First child.",
                "instructions": "Do A.",
                "artifact_target": "A artifact",
                "scope_notes": "A scope.",
                "dependencies": ["B"],
                "suggested_order": 1,
            },
            {
                "label": "B",
                "description": "Second child.",
                "instructions": "Do B.",
                "artifact_target": "B artifact",
                "scope_notes": "B scope.",
                "dependencies": ["A"],
                "suggested_order": 2,
            },
        ]
    }

    result = build_ai_decomposition_result_from_response(
        input_bundle=make_input_bundle(),
        raw_response_text=json.dumps(payload),
        allow_deterministic_fallback=False,
    )

    assert result.is_usable()

    assert tree.to_dict() == tree_before
    assert topology.to_dict() == topology_before

    print("PASS: ai_repair_does_not_mutate_tree_or_topology")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V4.11.12 AI PROPOSAL VALIDATION / REPAIR TESTS")
    print("=" * 80)
    print()

    test_missing_optional_child_fields_are_repaired_with_safe_defaults()
    test_unknown_self_and_duplicate_dependencies_are_removed()
    test_hard_dependency_cycle_is_repaired()
    test_stale_demo_leakage_is_blocking()
    test_stale_demo_detector_finds_story_and_default_terms()
    test_ai_repair_does_not_mutate_tree_or_topology()

    print("=" * 80)
    print("ALL V4.11.12 AI PROPOSAL VALIDATION / REPAIR TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()