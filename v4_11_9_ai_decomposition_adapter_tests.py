from __future__ import annotations

import copy
import json

from microcycle import build_demo_microcycle
from objective_tree import build_objective_tree_from_cycle
from runtime_topology import build_runtime_topology_from_cycle

from ai_decomposition_adapter import (
    AI_DECOMPOSITION_ADAPTER_VERSION,
    AIObjectiveDecompositionInputBundle,
    build_ai_decomposition_input_from_cycle,
    build_ai_decomposition_json_schema,
    build_ai_decomposition_prompt,
    build_ai_decomposition_result_from_response,
    extract_json_object_from_text,
    format_ai_decomposition_adapter_result,
    request_ai_decomposition_proposal,
)

from objective_decomposer import (
    format_objective_decomposition_proposal,
    validate_decomposition_proposal_model,
)


# ============================================================
# PROJECT CRANKSHAFT V4.11.9
# AI DECOMPOSITION BACKEND ADAPTER TESTS
# ============================================================
#
# Purpose:
# - Prove an AI decomposition prompt includes the humanized objective fields.
# - Prove valid AI JSON can be parsed into ObjectiveDecompositionProposal.
# - Prove AI-generated children are not forced into old deterministic templates.
# - Prove malformed AI response is caught and surfaced safely.
# - Prove deterministic fallback is explicit when enabled.
# - Prove adapter calls do not mutate parent state, ObjectiveTree,
#   RuntimeTopology, RuntimeTasks, or execute work.
#
# Boundary:
# - No UI wiring yet.
# - No editable proposal review surface yet.
# - No ParentOrchestrationUnit creation.
# - No ChildWorkAssignment creation.
# - No RuntimeTask creation.
# - No ObjectiveTree mutation.
# - No RuntimeTopology mutation.


OLD_TEMPLATE_LABELS = {
    "Premise and Genre Definition",
    "Protagonist Profile",
    "Antagonist / Central Opposition",
    "Setting Seed",
    "Plot Spine / Act Structure",
    "Opening Scene or First Chapter Outline",
    "Continuity Review",
    "Requirements and Success Criteria",
    "Site and Space Constraints",
    "Safety Constraints and Risk Controls",
    "Materials and Setup Plan",
    "Concept Design",
    "Review and Next Steps",
    "Core Gameplay Loop",
    "World and Content Scope",
    "Systems and Mechanics",
    "Prototype Review Criteria",
}


def make_input_bundle() -> AIObjectiveDecompositionInputBundle:
    return AIObjectiveDecompositionInputBundle(
        objective_label="Design a floating balcony garden system",
        objective_description=(
            "Create a practical concept for a modular floating balcony garden "
            "system for apartment residents with limited space."
        ),
        artifact_target="Floating balcony garden concept plan",
        audience_notes="Apartment renters who want a low-maintenance garden.",
        avoid_notes="Avoid permanent construction, unsafe railing loads, and expensive hydroponic systems.",
        constraints=(
            "Keep it lightweight, renter-friendly, low-cost, weather-aware, and easy to remove."
        ),
        operator_notes="This should be a concept package, not a full engineering plan.",
        triad_ref="triad_001",
    )


def make_valid_ai_response() -> str:
    return json.dumps(
        {
            "children": [
                {
                    "label": "User Needs and Balcony Constraints",
                    "description": (
                        "Define the target user, balcony conditions, space limits, "
                        "weight limits, weather exposure, and success criteria."
                    ),
                    "instructions": (
                        "Create a requirements brief for renter-friendly balcony garden use."
                    ),
                    "artifact_target": "User needs and balcony constraints brief",
                    "scope_notes": (
                        "Do not design hardware yet. Capture constraints and assumptions."
                    ),
                    "dependencies": [],
                    "rationale": "The concept needs real constraints before components are proposed.",
                    "suggested_order": 1,
                },
                {
                    "label": "Planting Module Concept",
                    "description": (
                        "Design the modular planter/container approach, water handling, "
                        "plant categories, and portability assumptions."
                    ),
                    "instructions": (
                        "Create a modular planting concept based on accepted balcony constraints."
                    ),
                    "artifact_target": "Planting module concept",
                    "scope_notes": (
                        "Stay concept-level and do not provide structural engineering claims."
                    ),
                    "dependencies": ["User Needs and Balcony Constraints"],
                    "rationale": "The planting module depends on space, weight, and user constraints.",
                    "suggested_order": 2,
                },
                {
                    "label": "Safety and Maintenance Review",
                    "description": (
                        "Review the concept for safety, renter constraints, maintenance burden, "
                        "weather risks, and unresolved operator questions."
                    ),
                    "instructions": (
                        "Review the proposed balcony garden concept for risk, usability, and next decisions."
                    ),
                    "artifact_target": "Safety and maintenance review checklist",
                    "scope_notes": (
                        "Do not approve construction; surface risks and open questions."
                    ),
                    "dependencies": ["Planting Module Concept"],
                    "rationale": "The parent needs a review child before synthesis.",
                    "suggested_order": 3,
                },
            ],
            "context_policy": (
                "Use parent objective, accepted dependency summaries, selected sibling summaries, "
                "and explicit constraints. Do not use unrelated branches."
            ),
            "revision_policy": (
                "Recommended revisions require operator approval and should not overwrite accepted canon."
            ),
            "assumptions": [
                "The operator wants a concept-level plan.",
                "Exact balcony dimensions are not yet known.",
            ],
            "open_questions": [
                "What balcony size and railing/weight restrictions apply?",
                "Which climate/weather exposure should the design assume?",
            ],
            "recommended_scope_limits": [
                "Keep this as a concept package, not an engineering certification.",
            ],
        }
    )


def child_labels(proposal) -> set[str]:
    return {
        child.label
        for child in proposal.proposed_children
    }


def test_ai_decomposition_prompt_contains_all_humanized_input_fields() -> None:
    input_bundle = make_input_bundle()

    prompt = build_ai_decomposition_prompt(input_bundle)
    schema = build_ai_decomposition_json_schema()

    assert "Design a floating balcony garden system" in prompt
    assert "modular floating balcony garden" in prompt
    assert "Floating balcony garden concept plan" in prompt
    assert "Apartment renters" in prompt
    assert "Avoid permanent construction" in prompt
    assert "renter-friendly" in prompt
    assert "concept package" in prompt

    assert "children" in schema["properties"]
    assert "label" in schema["properties"]["children"]["items"]["properties"]
    assert "dependencies" in schema["properties"]["children"]["items"]["properties"]

    print("PASS: ai_decomposition_prompt_contains_all_humanized_input_fields")
    print()


def test_valid_ai_json_becomes_objective_decomposition_proposal() -> None:
    input_bundle = make_input_bundle()

    result = build_ai_decomposition_result_from_response(
        input_bundle=input_bundle,
        raw_response_text=make_valid_ai_response(),
        allow_deterministic_fallback=False,
        notes="V4.11.9 valid AI response test.",
    )

    assert result.is_usable(), format_ai_decomposition_adapter_result(result)
    assert result.proposal is not None
    assert result.validation is not None
    assert result.validation.is_valid
    assert result.used_fallback is False
    assert result.proposal.created_by == "ai_decomposition_adapter_v4_11_9"
    assert result.proposal.proposal_status == "draft"
    assert len(result.proposal.proposed_children) == 3
    assert result.proposal.dependency_plan.records
    assert result.proposal.context_policy is not None
    assert result.proposal.revision_policy is not None

    labels = child_labels(result.proposal)

    assert "User Needs and Balcony Constraints" in labels
    assert "Planting Module Concept" in labels
    assert "Safety and Maintenance Review" in labels

    leaked_old_template_labels = sorted(labels.intersection(OLD_TEMPLATE_LABELS))

    assert not leaked_old_template_labels, (
        f"AI proposal should not be forced into old templates: {leaked_old_template_labels}"
    )

    second_child = result.proposal.proposed_children[1]

    assert second_child.suggested_dependency_refs, (
        "Expected dependency label to resolve into proposed child ID."
    )

    formatted = format_objective_decomposition_proposal(result.proposal)

    assert "Floating balcony garden concept plan" in formatted
    assert "AI-proposed" not in formatted or "AI" in result.proposal.notes
    assert "Created by" in result.proposal.notes
    assert AI_DECOMPOSITION_ADAPTER_VERSION in result.proposal.notes

    print("PASS: valid_ai_json_becomes_objective_decomposition_proposal")
    print(format_ai_decomposition_adapter_result(result))
    print()


def test_markdown_fenced_ai_json_can_be_extracted() -> None:
    raw = "```json\n" + make_valid_ai_response() + "\n```"

    parsed = extract_json_object_from_text(raw)

    assert isinstance(parsed, dict)
    assert "children" in parsed
    assert len(parsed["children"]) == 3

    print("PASS: markdown_fenced_ai_json_can_be_extracted")
    print()


def test_malformed_ai_response_is_caught_without_fallback() -> None:
    input_bundle = make_input_bundle()

    result = build_ai_decomposition_result_from_response(
        input_bundle=input_bundle,
        raw_response_text="This is not JSON and should fail.",
        allow_deterministic_fallback=False,
    )

    assert result.proposal is None
    assert result.validation is None
    assert result.is_usable() is False
    assert result.used_fallback is False
    assert result.raw_result.error_message

    print("PASS: malformed_ai_response_is_caught_without_fallback")
    print(format_ai_decomposition_adapter_result(result))
    print()


def test_malformed_ai_response_can_use_explicit_deterministic_fallback() -> None:
    input_bundle = make_input_bundle()

    result = build_ai_decomposition_result_from_response(
        input_bundle=input_bundle,
        raw_response_text="MALFORMED AI OUTPUT",
        allow_deterministic_fallback=True,
    )

    assert result.proposal is not None
    assert result.validation is not None
    assert result.validation.is_valid
    assert result.used_fallback is True
    assert result.fallback_reason
    assert result.proposal.created_by == "deterministic_fallback_after_ai_decomposition_error"
    assert "Fallback proposal created" in result.proposal.notes
    assert "malformed AI output" in result.proposal.notes

    print("PASS: malformed_ai_response_can_use_explicit_deterministic_fallback")
    print(format_ai_decomposition_adapter_result(result))
    print()


def test_request_adapter_uses_response_provider_and_preserves_schema() -> None:
    input_bundle = make_input_bundle()
    observed = {}

    def fake_response_provider(prompt: str, schema: dict) -> str:
        observed["prompt"] = prompt
        observed["schema"] = schema
        return make_valid_ai_response()

    result = request_ai_decomposition_proposal(
        input_bundle=input_bundle,
        response_provider=fake_response_provider,
        allow_deterministic_fallback=False,
        notes="V4.11.9 fake provider test.",
    )

    assert result.is_usable()
    assert "Design a floating balcony garden system" in observed["prompt"]
    assert "children" in observed["schema"]["properties"]
    assert result.proposal is not None
    assert result.proposal.created_by == "ai_decomposition_adapter_v4_11_9"

    print("PASS: request_adapter_uses_response_provider_and_preserves_schema")
    print()


def test_ai_decomposition_input_from_cycle_preserves_job_fields() -> None:
    cycle = build_demo_microcycle()

    cycle.start_new_job(
        objective_label="Design a tiny mobile coffee cart concept",
        objective_description=(
            "Create a compact concept package for a tiny mobile coffee cart "
            "that can serve a small outdoor event."
        ),
        artifact_target="Mobile coffee cart concept package",
        constraints=(
            "Constraints / must-haves / scope limits:\n"
            "Keep it low-cost, lightweight, and event-scale.\n\n"
            "Avoid / exclusions:\n"
            "Do not design a full cafe business plan.\n\n"
            "Operator notes / audience / intended use:\n"
            "This is for comparing possible side-project concepts."
        ),
    )

    input_bundle = build_ai_decomposition_input_from_cycle(
        cycle,
        audience_notes="Small-event operators.",
        avoid_notes="Avoid full cafe scope.",
        operator_notes="Use as concept planning material.",
    )

    assert input_bundle.objective_label == "Design a tiny mobile coffee cart concept"
    assert "tiny mobile coffee cart" in input_bundle.objective_description
    assert "Mobile coffee cart concept package" in input_bundle.artifact_target
    assert "Small-event operators" in input_bundle.audience_notes
    assert "Avoid full cafe scope" in input_bundle.avoid_notes
    assert "side-project concepts" in input_bundle.constraints
    assert "Use as concept planning material" in input_bundle.operator_notes

    print("PASS: ai_decomposition_input_from_cycle_preserves_job_fields")
    print()


def test_ai_adapter_does_not_mutate_tree_or_topology() -> None:
    cycle = build_demo_microcycle()

    cycle.start_new_job(
        objective_label="Design a floating balcony garden system",
        objective_description="Create a concept package for a renter-friendly balcony garden.",
        artifact_target="Floating balcony garden concept plan",
        constraints="Keep it lightweight and renter-friendly.",
    )

    tree = build_objective_tree_from_cycle(cycle)
    topology = build_runtime_topology_from_cycle(
        cycle,
        objective_tree=tree,
    )

    tree_before = copy.deepcopy(tree.to_dict())
    topology_before = copy.deepcopy(topology.to_dict())

    input_bundle = build_ai_decomposition_input_from_cycle(cycle)

    result = build_ai_decomposition_result_from_response(
        input_bundle=input_bundle,
        raw_response_text=make_valid_ai_response(),
        allow_deterministic_fallback=False,
    )

    assert result.is_usable()

    assert tree.to_dict() == tree_before
    assert topology.to_dict() == topology_before

    print("PASS: ai_adapter_does_not_mutate_tree_or_topology")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V4.11.9 AI DECOMPOSITION BACKEND ADAPTER TESTS")
    print("=" * 80)
    print()

    test_ai_decomposition_prompt_contains_all_humanized_input_fields()
    test_valid_ai_json_becomes_objective_decomposition_proposal()
    test_markdown_fenced_ai_json_can_be_extracted()
    test_malformed_ai_response_is_caught_without_fallback()
    test_malformed_ai_response_can_use_explicit_deterministic_fallback()
    test_request_adapter_uses_response_provider_and_preserves_schema()
    test_ai_decomposition_input_from_cycle_preserves_job_fields()
    test_ai_adapter_does_not_mutate_tree_or_topology()

    print("=" * 80)
    print("ALL V4.11.9 AI DECOMPOSITION BACKEND ADAPTER TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()