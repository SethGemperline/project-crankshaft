from __future__ import annotations

from dataclasses import dataclass

from crankshaft_agent_output_parser import (
    CRANKSHAFT_AGENT_OUTPUT_PARSE_STATUS_ECHO_DETECTED,
    CRANKSHAFT_AGENT_OUTPUT_PARSE_STATUS_EMPTY,
    CRANKSHAFT_AGENT_OUTPUT_PARSE_STATUS_MALFORMED,
    CRANKSHAFT_AGENT_OUTPUT_PARSE_STATUS_SUCCESS,
    CRANKSHAFT_AGENT_OUTPUT_SECTION_FULL_TEXT,
    CRANKSHAFT_AGENT_OUTPUT_SECTION_INTERPRETATION,
    CRANKSHAFT_AGENT_OUTPUT_SECTION_PROPOSAL,
    CRANKSHAFT_AGENT_OUTPUT_SECTION_SYNTHESIS,
    CRANKSHAFT_AGENT_OUTPUT_STEP_ANSWER_SYNTHESIS,
    CRANKSHAFT_AGENT_OUTPUT_STEP_CHILD_PROPOSAL,
    CRANKSHAFT_AGENT_OUTPUT_STEP_LEAF_EXECUTION,
    CRANKSHAFT_AGENT_OUTPUT_STEP_OBJECTIVE_INTERPRETATION,
    parse_agent_output,
    validate_parsed_agent_output,
)


# ============================================================
# PROJECT CRANKSHAFT V5.45.2
# AGENT OUTPUT PARSER TESTS
# ============================================================
#
# Boundary:
# - Parser only.
# - No Ollama calls.
# - No provider bridge calls.
# - No live handler wiring.
# - No tree mutation.
# - No runtime mutation.
# - No task creation.
# - No trusted-state mutation.
# - No organic growth.


@dataclass(frozen=True)
class FakeProviderResult:
    status: str
    text: str
    raw_output: str = ""


def _provider(text: str, *, status: str = "success") -> FakeProviderResult:
    return FakeProviderResult(status=status, text=text, raw_output=text)


def _assert_boundaries_closed(parsed) -> None:
    assert parsed.calls_provider_bridge is False
    assert parsed.calls_live_provider is False
    assert parsed.mutates_trusted_state is False
    assert parsed.mutates_runtime_topology is False
    assert parsed.mutates_objective_tree_structure is False
    assert parsed.creates_runtime_tasks is False
    assert parsed.routes_or_controls_judgment is False
    assert parsed.organic_growth_enabled is False


def test_v5_45_2_leaf_execution_uses_full_text_output() -> None:
    parsed = parse_agent_output(
        provider_result=_provider(
            "The story premise is a haunted courier mystery about memory and debt."
        ),
        step_type=CRANKSHAFT_AGENT_OUTPUT_STEP_LEAF_EXECUTION,
    )

    assert parsed.parse_status == CRANKSHAFT_AGENT_OUTPUT_PARSE_STATUS_SUCCESS
    assert parsed.step_type == CRANKSHAFT_AGENT_OUTPUT_STEP_LEAF_EXECUTION
    assert parsed.expected_section == CRANKSHAFT_AGENT_OUTPUT_SECTION_FULL_TEXT
    assert parsed.section_found is True
    assert parsed.safe_for_backbone_candidate is True
    assert parsed.parsed_text == (
        "The story premise is a haunted courier mystery about memory and debt."
    )
    assert parsed.blocking_flags == []
    assert validate_parsed_agent_output(parsed) == []
    _assert_boundaries_closed(parsed)


def test_v5_45_2_interpretation_section_extracts_content() -> None:
    parsed = parse_agent_output(
        provider_result=_provider(
            "INTERPRETATION: Story Foundation means defining premise, promise, tone, and theme."
        ),
        step_type=CRANKSHAFT_AGENT_OUTPUT_STEP_OBJECTIVE_INTERPRETATION,
    )

    assert parsed.parse_status == CRANKSHAFT_AGENT_OUTPUT_PARSE_STATUS_SUCCESS
    assert parsed.expected_section == CRANKSHAFT_AGENT_OUTPUT_SECTION_INTERPRETATION
    assert parsed.section_found is True
    assert parsed.safe_for_backbone_candidate is True
    assert parsed.parsed_text == (
        "Story Foundation means defining premise, promise, tone, and theme."
    )
    assert validate_parsed_agent_output(parsed) == []
    _assert_boundaries_closed(parsed)


def test_v5_45_2_proposal_section_extracts_until_next_known_section() -> None:
    parsed = parse_agent_output(
        provider_result=_provider(
            "PROPOSAL: Ask the first child to draft a one-paragraph premise.\n"
            "SYNTHESIS: This should not be included."
        ),
        step_type=CRANKSHAFT_AGENT_OUTPUT_STEP_CHILD_PROPOSAL,
    )

    assert parsed.parse_status == CRANKSHAFT_AGENT_OUTPUT_PARSE_STATUS_SUCCESS
    assert parsed.expected_section == CRANKSHAFT_AGENT_OUTPUT_SECTION_PROPOSAL
    assert parsed.section_found is True
    assert parsed.parsed_text == "Ask the first child to draft a one-paragraph premise."
    assert "SYNTHESIS" not in parsed.parsed_text
    assert validate_parsed_agent_output(parsed) == []
    _assert_boundaries_closed(parsed)


def test_v5_45_2_synthesis_section_extracts_content() -> None:
    parsed = parse_agent_output(
        provider_result=_provider(
            "SYNTHESIS: The foundation combines a haunted courier premise with eerie tone."
        ),
        step_type=CRANKSHAFT_AGENT_OUTPUT_STEP_ANSWER_SYNTHESIS,
    )

    assert parsed.parse_status == CRANKSHAFT_AGENT_OUTPUT_PARSE_STATUS_SUCCESS
    assert parsed.expected_section == CRANKSHAFT_AGENT_OUTPUT_SECTION_SYNTHESIS
    assert parsed.section_found is True
    assert parsed.safe_for_backbone_candidate is True
    assert parsed.parsed_text == (
        "The foundation combines a haunted courier premise with eerie tone."
    )
    assert validate_parsed_agent_output(parsed) == []
    _assert_boundaries_closed(parsed)


def test_v5_45_2_missing_section_returns_malformed_without_exception() -> None:
    parsed = parse_agent_output(
        provider_result=_provider("This is free-form text without a labeled section."),
        step_type=CRANKSHAFT_AGENT_OUTPUT_STEP_CHILD_PROPOSAL,
    )

    assert parsed.parse_status == CRANKSHAFT_AGENT_OUTPUT_PARSE_STATUS_MALFORMED
    assert parsed.expected_section == CRANKSHAFT_AGENT_OUTPUT_SECTION_PROPOSAL
    assert parsed.section_found is False
    assert parsed.safe_for_backbone_candidate is False
    assert "missing_proposal_section" in parsed.blocking_flags
    assert "missing_proposal_section" in validate_parsed_agent_output(parsed)
    _assert_boundaries_closed(parsed)


def test_v5_45_2_empty_provider_text_returns_empty_without_exception() -> None:
    parsed = parse_agent_output(
        provider_result=_provider(""),
        step_type=CRANKSHAFT_AGENT_OUTPUT_STEP_LEAF_EXECUTION,
    )

    assert parsed.parse_status == CRANKSHAFT_AGENT_OUTPUT_PARSE_STATUS_EMPTY
    assert parsed.expected_section == CRANKSHAFT_AGENT_OUTPUT_SECTION_FULL_TEXT
    assert parsed.safe_for_backbone_candidate is False
    assert "empty_provider_output" in parsed.blocking_flags
    assert "empty_provider_output" in validate_parsed_agent_output(parsed)
    _assert_boundaries_closed(parsed)


def test_v5_45_2_empty_structured_section_returns_empty() -> None:
    parsed = parse_agent_output(
        provider_result=_provider("PROPOSAL:   "),
        step_type=CRANKSHAFT_AGENT_OUTPUT_STEP_CHILD_PROPOSAL,
    )

    assert parsed.parse_status == CRANKSHAFT_AGENT_OUTPUT_PARSE_STATUS_EMPTY
    assert parsed.expected_section == CRANKSHAFT_AGENT_OUTPUT_SECTION_PROPOSAL
    assert parsed.section_found is True
    assert parsed.safe_for_backbone_candidate is False
    assert "empty_proposal_section" in parsed.blocking_flags
    assert "empty_proposal_section" in validate_parsed_agent_output(parsed)
    _assert_boundaries_closed(parsed)


def test_v5_45_2_echo_detection_blocks_prompt_echo() -> None:
    prompt = (
        "You are an agent working on a specific objective within a larger objective tree. /no_think\n"
        "Your objective: Story Foundation\n"
        "Respond in exactly this format:\n"
        "PROPOSAL: [one specific task or question to send to your first child]"
    )

    parsed = parse_agent_output(
        provider_result=_provider(
            "PROPOSAL: You are an agent working on a specific objective within a larger objective tree."
        ),
        step_type=CRANKSHAFT_AGENT_OUTPUT_STEP_CHILD_PROPOSAL,
        prompt_text=prompt,
    )

    assert parsed.parse_status == CRANKSHAFT_AGENT_OUTPUT_PARSE_STATUS_ECHO_DETECTED
    assert parsed.prompt_echo_detected is True
    assert parsed.safe_for_backbone_candidate is False
    assert "provider_output_appears_to_echo_prompt" in parsed.blocking_flags
    assert "provider_output_appears_to_echo_prompt" in validate_parsed_agent_output(parsed)
    _assert_boundaries_closed(parsed)


def test_v5_45_2_unknown_step_type_returns_malformed_without_exception() -> None:
    parsed = parse_agent_output(
        provider_result=_provider("Some output."),
        step_type="unknown_step",
    )

    assert parsed.parse_status == CRANKSHAFT_AGENT_OUTPUT_PARSE_STATUS_MALFORMED
    assert parsed.step_type == "unknown_step"
    assert parsed.safe_for_backbone_candidate is False
    assert "unknown_agent_output_step_type" in parsed.blocking_flags
    assert "invalid_parsed_agent_output_step_type" in validate_parsed_agent_output(parsed)
    _assert_boundaries_closed(parsed)


def test_v5_45_2_dict_provider_result_is_supported() -> None:
    parsed = parse_agent_output(
        provider_result={
            "status": "success",
            "text": "INTERPRETATION: Dict provider result works.",
        },
        step_type=CRANKSHAFT_AGENT_OUTPUT_STEP_OBJECTIVE_INTERPRETATION,
    )

    assert parsed.parse_status == CRANKSHAFT_AGENT_OUTPUT_PARSE_STATUS_SUCCESS
    assert parsed.provider_result_status == "success"
    assert parsed.parsed_text == "Dict provider result works."
    assert validate_parsed_agent_output(parsed) == []
    _assert_boundaries_closed(parsed)


def run_all_tests() -> None:
    test_v5_45_2_leaf_execution_uses_full_text_output()
    test_v5_45_2_interpretation_section_extracts_content()
    test_v5_45_2_proposal_section_extracts_until_next_known_section()
    test_v5_45_2_synthesis_section_extracts_content()
    test_v5_45_2_missing_section_returns_malformed_without_exception()
    test_v5_45_2_empty_provider_text_returns_empty_without_exception()
    test_v5_45_2_empty_structured_section_returns_empty()
    test_v5_45_2_echo_detection_blocks_prompt_echo()
    test_v5_45_2_unknown_step_type_returns_malformed_without_exception()
    test_v5_45_2_dict_provider_result_is_supported()


if __name__ == "__main__":
    run_all_tests()
    print("PASS: v5_45_2_agent_output_parser_tests")