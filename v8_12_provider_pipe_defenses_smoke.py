from __future__ import annotations

from pathlib import Path

from crankshaft_canopy_writing_leaf import (
    parse_canopy_writing_response,
)
from crankshaft_core_facts import (
    detect_prompt_truncation,
    parse_core_facts_response,
)


def _ui_method_source(
    method_name: str,
    next_method_name: str,
) -> str:
    source = Path(
        "crankshaft_ui.py"
    ).read_text(
        encoding="utf-8"
    )

    method_start = source.index(
        f"    def {method_name}("
    )
    method_end = source.index(
        f"    def {next_method_name}(",
        method_start,
    )

    return source[
        method_start:method_end
    ]


def test_prompt_truncation_suspected_on_large_shortfall() -> None:
    prompt_text = "A" * 4000

    result = detect_prompt_truncation(
        prompt_text=prompt_text,
        structured_payload={
            "prompt_eval_count": 500,
        },
    )

    assert result["checked"] is True
    assert result["prompt_chars"] == 4000
    assert result["estimated_tokens"] == 1000
    assert result["prompt_eval_count"] == 500
    assert result["threshold_tokens"] == 700
    assert result["truncation_suspected"] is True


def test_prompt_truncation_not_suspected_at_estimate() -> None:
    prompt_text = "B" * 4000

    result = detect_prompt_truncation(
        prompt_text=prompt_text,
        structured_payload={
            "prompt_eval_count": 1000,
        },
    )

    assert result["checked"] is True
    assert result["estimated_tokens"] == 1000
    assert result["prompt_eval_count"] == 1000
    assert result["truncation_suspected"] is False


def test_prompt_eval_count_unavailable_is_visible() -> None:
    result = detect_prompt_truncation(
        prompt_text="C" * 4000,
        structured_payload={},
    )

    assert result["checked"] is False
    assert (
        result["reason"]
        == "prompt_eval_count_unavailable"
    )
    assert result["estimated_tokens"] == 1000
    assert result["prompt_eval_count"] is None
    assert result["truncation_suspected"] is False


def test_invalid_prompt_eval_count_is_visible() -> None:
    result = detect_prompt_truncation(
        prompt_text="D" * 400,
        structured_payload={
            "prompt_eval_count": "unknown",
        },
    )

    assert result["checked"] is False
    assert (
        result["reason"]
        == "prompt_eval_count_unavailable"
    )
    assert result["prompt_eval_count"] is None
    assert result["truncation_suspected"] is False


def test_core_facts_consumption_blocks_before_commit() -> None:
    source = Path(
        "crankshaft_ui.py"
    ).read_text(
        encoding="utf-8"
    )
    method_source = _ui_method_source(
        "_run_v8_6_core_facts_provider_call",
        "_start_v8_6_core_facts_worker",
    )

    assert "detect_prompt_truncation" in source
    assert (
        "structured_payload = getattr("
        in method_source
    )
    assert (
        '"structured_payload"'
        in method_source
    )
    assert "truncation_check =" in method_source
    assert (
        "v8_12_core_facts_prompt_"
        "truncation_suspected"
        in method_source
    )
    assert (
        '"v8_12_prompt_truncation_check": dict('
        in method_source
    )

    truncation_check_position = (
        method_source.index(
            "truncation_check ="
        )
    )
    truncation_blocker_position = (
        method_source.index(
            "v8_12_core_facts_prompt_"
            "truncation_suspected"
        )
    )
    commit_guard_position = (
        method_source.index(
            "            if not blocking_flags:"
        )
    )
    commitment_write_position = (
        method_source.index(
            "write_core_facts_commitment(",
            commit_guard_position,
        )
    )

    assert (
        truncation_check_position
        < truncation_blocker_position
        < commit_guard_position
        < commitment_write_position
    )


def test_writing_consumption_warns_without_blocking_commit() -> None:
    method_source = _ui_method_source(
        "_run_v8_3_canopy_writing_provider_call",
        "_start_v8_3_canopy_writing_worker",
    )

    assert (
        "structured_payload = getattr("
        in method_source
    )
    assert (
        '"structured_payload"'
        in method_source
    )
    assert "truncation_check =" in method_source
    assert (
        "v8_12_writing_prompt_"
        "truncation_suspected:"
        in method_source
    )
    assert (
        '"v8_12_prompt_truncation_check": dict('
        in method_source
    )

    truncation_check_position = (
        method_source.index(
            "truncation_check ="
        )
    )
    warning_flag_position = (
        method_source.index(
            "v8_12_writing_prompt_"
            "truncation_suspected:"
        )
    )
    commit_guard_position = (
        method_source.index(
            "            if not blocking_flags:"
        )
    )
    commitment_write_position = (
        method_source.index(
            "write_canopy_prose_commitment(",
            commit_guard_position,
        )
    )

    assert (
        truncation_check_position
        < warning_flag_position
        < commit_guard_position
        < commitment_write_position
    )

    warning_context_start = max(
        0,
        warning_flag_position - 200,
    )
    warning_context_end = min(
        len(method_source),
        warning_flag_position + 300,
    )
    warning_context = method_source[
        warning_context_start:warning_context_end
    ]

    assert "warning_flags.append(" in warning_context
    assert (
        "blocking_flags.append("
        not in warning_context
    )


def test_canopy_opening_think_tag_blocks_response() -> None:
    raw_text = (
        "<think>\n"
        "Private model reasoning.\n"
        "</think>\n"
        "Reader-facing prose."
    )

    result = parse_canopy_writing_response(
        raw_text
    )

    assert result.succeeded is False
    assert result.prose_text == ""
    assert result.raw_text == raw_text
    assert (
        "v8_12_think_block_in_canopy_prose_response"
        in result.blocking_flags
    )


def test_canopy_closing_think_tag_alone_blocks_response() -> None:
    raw_text = (
        "Reader-facing prose.\n"
        "</think>"
    )

    result = parse_canopy_writing_response(
        raw_text
    )

    assert result.succeeded is False
    assert result.prose_text == ""
    assert result.raw_text == raw_text
    assert (
        "v8_12_think_block_in_canopy_prose_response"
        in result.blocking_flags
    )


def test_core_facts_opening_think_tag_blocks_response() -> None:
    raw_text = (
        "<think>\n"
        "Private model reasoning.\n"
        "</think>\n"
        "- Fact one\n"
        "- Fact two\n"
        "- Fact three\n"
        "- Fact four\n"
        "- Fact five"
    )

    result = parse_core_facts_response(
        raw_text
    )

    assert result.succeeded is False
    assert result.facts == []
    assert result.facts_text == ""
    assert result.raw_text == raw_text
    assert result.blocking_flags == [
        "v8_12_think_block_in_core_facts_response"
    ]


def test_core_facts_closing_think_tag_alone_blocks_response() -> None:
    raw_text = (
        "- Fact one\n"
        "- Fact two\n"
        "- Fact three\n"
        "- Fact four\n"
        "- Fact five\n"
        "</think>"
    )

    result = parse_core_facts_response(
        raw_text
    )

    assert result.succeeded is False
    assert result.facts == []
    assert result.facts_text == ""
    assert result.raw_text == raw_text
    assert result.blocking_flags == [
        "v8_12_think_block_in_core_facts_response"
    ]


def test_core_facts_preamble_line_is_skipped() -> None:
    raw_text = (
        "Here are the core facts:\n"
        "- Jack is a cable technician.\n"
        "- The assignment takes place in a castle.\n"
        "- Jack must install a working router.\n"
        "- Magic interferes with wireless signals.\n"
        "- The installation must be completed before nightfall."
    )

    result = parse_core_facts_response(
        raw_text
    )

    assert result.succeeded is True
    assert len(result.facts) == 5
    assert (
        "Here are the core facts:"
        not in result.facts
    )
    assert result.blocking_flags == []
    assert result.warning_flags == [
        "v8_12_core_facts_preamble_line_skipped"
    ]


def test_exact_core_facts_list_has_no_preamble_warning() -> None:
    result = parse_core_facts_response(
        "- Jack is a cable technician.\n"
        "- The assignment takes place in a castle.\n"
        "- Jack must install a working router.\n"
        "- Magic interferes with wireless signals.\n"
        "- The installation must be completed before nightfall."
    )

    assert result.succeeded is True
    assert len(result.facts) == 5
    assert result.blocking_flags == []
    assert (
        "v8_12_core_facts_preamble_line_skipped"
        not in result.warning_flags
    )


def test_clean_canopy_response_remains_accepted() -> None:
    result = parse_canopy_writing_response(
        "Jack carried the router into the castle."
    )

    assert result.succeeded is True
    assert (
        result.prose_text
        == "Jack carried the router into the castle."
    )
    assert result.blocking_flags == []


def run_all() -> None:
    test_prompt_truncation_suspected_on_large_shortfall()
    test_prompt_truncation_not_suspected_at_estimate()
    test_prompt_eval_count_unavailable_is_visible()
    test_invalid_prompt_eval_count_is_visible()
    test_core_facts_consumption_blocks_before_commit()
    test_writing_consumption_warns_without_blocking_commit()
    test_canopy_opening_think_tag_blocks_response()
    test_canopy_closing_think_tag_alone_blocks_response()
    test_core_facts_opening_think_tag_blocks_response()
    test_core_facts_closing_think_tag_alone_blocks_response()
    test_core_facts_preamble_line_is_skipped()
    test_exact_core_facts_list_has_no_preamble_warning()
    test_clean_canopy_response_remains_accepted()

    print(
        "PASS: "
        "v8_12_provider_pipe_defenses_smoke "
        "C1 truncation, C2 think blocks, and C3 preamble defense"
    )


if __name__ == "__main__":
    run_all()