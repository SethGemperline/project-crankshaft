from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from crankshaft_agent_output_parser import (
    CRANKSHAFT_AGENT_OUTPUT_PARSE_STATUS_MALFORMED,
    CRANKSHAFT_AGENT_OUTPUT_PARSE_STATUS_SUCCESS,
    CRANKSHAFT_AGENT_OUTPUT_STEP_LEAF_EXECUTION,
    parse_agent_output,
    validate_parsed_agent_output,
)
from crankshaft_agent_prompt_builder import (
    build_leaf_execution_prompt,
    validate_crankshaft_prompt_build_result,
)


@dataclass
class _SmokeNode:
    objective_node_id: str
    label: str
    description: str = ""
    parent_objective_node_id: str = ""
    depth: int = 3
    metadata: dict[str, Any] = field(
        default_factory=dict
    )


def _provider_result(text: str) -> dict[str, Any]:
    return {
        "status": "success",
        "response": text,
    }


def run_smoke() -> None:
    leaf_node = _SmokeNode(
        objective_node_id="objective_node_leaf",
        label="Technician Arrival",
        description=(
            "Determine the technician's concrete arrival "
            "details."
        ),
        parent_objective_node_id=(
            "objective_node_parent"
        ),
        depth=3,
    )
    parent_node = _SmokeNode(
        objective_node_id="objective_node_parent",
        label="Opening Sequence",
        description="Establish the opening situation.",
        depth=2,
    )

    # --------------------------------------------------
    # Prompt contract
    # --------------------------------------------------

    prompt_result = build_leaf_execution_prompt(
        node=leaf_node,
        parent_node=parent_node,
        task_description=(
            "Reason about how the technician arrives."
        ),
        parent_context=(
            "The story begins outside the castle."
        ),
    )

    assert prompt_result.built
    assert not validate_crankshaft_prompt_build_result(
        prompt_result
    )

    prompt_text = prompt_result.prompt_text
    prompt_metadata = dict(
        prompt_result.prompt_record.metadata
    )

    assert "CANON FACTS ARE OPTIONAL." in prompt_text
    assert "CANON_FACTS:" in prompt_text
    assert (
        "FACT: [one concrete, checkable sentence]"
        in prompt_text
    )
    assert (
        "When no genuine canon facts exist, omit the entire"
        in prompt_text
    )
    assert (
        prompt_metadata[
            "v8_13_optional_canon_facts_instruction"
        ]
        is True
    )
    assert (
        prompt_metadata["v8_13_canon_creation_point"]
        == "reasoning_leaf"
    )
    assert (
        prompt_metadata[
            "v8_13_canon_facts_expected_on_most_leaves"
        ]
        is False
    )
    assert (
        prompt_metadata[
            "v8_13_canon_fact_embedding_used"
        ]
        is False
    )

    # --------------------------------------------------
    # No CANON_FACTS block: old leaf behavior remains
    # --------------------------------------------------

    plain_leaf_text = (
        "LEAF: Jack arrives at the castle and begins "
        "surveying the installation route."
    )

    plain_result = parse_agent_output(
        provider_result=_provider_result(
            plain_leaf_text
        ),
        step_type=(
            CRANKSHAFT_AGENT_OUTPUT_STEP_LEAF_EXECUTION
        ),
        prompt_text=prompt_text,
    )

    assert (
        plain_result.parse_status
        == CRANKSHAFT_AGENT_OUTPUT_PARSE_STATUS_SUCCESS
    )
    assert plain_result.safe_for_backbone_candidate
    assert plain_result.parsed_text == plain_leaf_text
    assert not validate_parsed_agent_output(
        plain_result
    )

    plain_metadata = dict(plain_result.metadata)

    assert (
        plain_metadata[
            "v8_13_canon_facts_section_present"
        ]
        is False
    )
    assert (
        plain_metadata[
            "v8_13_candidate_canon_facts"
        ]
        == []
    )
    assert (
        plain_metadata[
            "v8_13_candidate_canon_fact_count"
        ]
        == 0
    )
    assert (
        plain_metadata[
            "v8_13_canon_facts_removed_from_reasoning_text"
        ]
        is False
    )

    # --------------------------------------------------
    # Optional facts are extracted and removed from prose
    # --------------------------------------------------

    reasoning_text = (
        "LEAF: Jack arrives in a blue service van. "
        "He parks outside the castle and unloads his "
        "installation equipment."
    )
    response_with_facts = (
        reasoning_text
        + "\n\n"
        + "CANON_FACTS:\n"
        + "FACT: Jack arrives in a blue service van.\n"
        + (
            "FACT: Jack brings installation equipment "
            "into the castle."
        )
    )

    facts_result = parse_agent_output(
        provider_result=_provider_result(
            response_with_facts
        ),
        step_type=(
            CRANKSHAFT_AGENT_OUTPUT_STEP_LEAF_EXECUTION
        ),
        prompt_text=prompt_text,
    )

    assert (
        facts_result.parse_status
        == CRANKSHAFT_AGENT_OUTPUT_PARSE_STATUS_SUCCESS
    )
    assert facts_result.safe_for_backbone_candidate
    assert facts_result.parsed_text == reasoning_text
    assert "CANON_FACTS:" not in facts_result.parsed_text
    assert (
        "FACT: Jack arrives"
        not in facts_result.parsed_text
    )
    assert not validate_parsed_agent_output(
        facts_result
    )

    facts_metadata = dict(facts_result.metadata)

    assert (
        facts_metadata[
            "v8_13_canon_facts_section_present"
        ]
        is True
    )
    assert (
        facts_metadata[
            "v8_13_candidate_canon_facts"
        ]
        == [
            "Jack arrives in a blue service van.",
            (
                "Jack brings installation equipment "
                "into the castle."
            ),
        ]
    )
    assert (
        facts_metadata[
            "v8_13_candidate_canon_fact_count"
        ]
        == 2
    )
    assert (
        facts_metadata[
            "v8_13_canon_facts_removed_from_reasoning_text"
        ]
        is True
    )
    assert (
        facts_metadata[
            "v8_13_leaf_reasoning_text_chars"
        ]
        == len(reasoning_text)
    )

    # --------------------------------------------------
    # Empty optional section is harmless
    # --------------------------------------------------

    empty_section_result = parse_agent_output(
        provider_result=_provider_result(
            reasoning_text
            + "\n\nCANON_FACTS:\n"
        ),
        step_type=(
            CRANKSHAFT_AGENT_OUTPUT_STEP_LEAF_EXECUTION
        ),
        prompt_text=prompt_text,
    )

    assert (
        empty_section_result.parse_status
        == CRANKSHAFT_AGENT_OUTPUT_PARSE_STATUS_SUCCESS
    )
    assert empty_section_result.safe_for_backbone_candidate
    assert (
        empty_section_result.parsed_text
        == reasoning_text
    )
    assert (
        "v8_13_empty_canon_facts_section_ignored"
        in empty_section_result.warning_flags
    )
    assert not validate_parsed_agent_output(
        empty_section_result
    )

    # --------------------------------------------------
    # Malformed content inside the block fails loud
    # --------------------------------------------------

    malformed_result = parse_agent_output(
        provider_result=_provider_result(
            reasoning_text
            + "\n\nCANON_FACTS:\n"
            + "Jack arrives in a blue service van."
        ),
        step_type=(
            CRANKSHAFT_AGENT_OUTPUT_STEP_LEAF_EXECUTION
        ),
        prompt_text=prompt_text,
    )

    assert (
        malformed_result.parse_status
        == CRANKSHAFT_AGENT_OUTPUT_PARSE_STATUS_MALFORMED
    )
    assert not malformed_result.safe_for_backbone_candidate
    assert (
        "v8_13_malformed_canon_facts_line"
        in malformed_result.blocking_flags
    )
    assert validate_parsed_agent_output(
        malformed_result
    )

    # --------------------------------------------------
    # Facts without leaf reasoning fail loud
    # --------------------------------------------------

    missing_reasoning_result = parse_agent_output(
        provider_result=_provider_result(
            "CANON_FACTS:\n"
            "FACT: Jack arrives in a blue service van."
        ),
        step_type=(
            CRANKSHAFT_AGENT_OUTPUT_STEP_LEAF_EXECUTION
        ),
        prompt_text=prompt_text,
    )

    assert (
        missing_reasoning_result.parse_status
        == CRANKSHAFT_AGENT_OUTPUT_PARSE_STATUS_MALFORMED
    )
    assert not (
        missing_reasoning_result
        .safe_for_backbone_candidate
    )
    assert (
        "v8_13_leaf_reasoning_missing_before_canon_facts"
        in missing_reasoning_result.blocking_flags
    )

    print(
        "PASS: V8.13.2 leaf candidate facts "
        "prompt/parser smoke"
    )


if __name__ == "__main__":
    run_smoke()