from __future__ import annotations

from types import SimpleNamespace
from typing import Any

import crankshaft_live_agent_handler as handler_module

from crankshaft_agent_output_parser import (
    CRANKSHAFT_AGENT_OUTPUT_PARSE_STATUS_SUCCESS,
)
from crankshaft_live_agent_handler import (
    CRANKSHAFT_LIVE_ANSWER_SYNTHESIS_BLOCKED_REF,
    CRANKSHAFT_LIVE_ANSWER_SYNTHESIS_RESULT_REF,
    make_live_answer_synthesis_handler,
)
from crankshaft_ollama_config import (
    make_default_ollama_config,
)
from crankshaft_provider_bridge import (
    CRANKSHAFT_PROVIDER_BRIDGE_STATUS_SUCCESS,
)
from objective_agent_runtime_step import (
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_UPHILL,
)


PROMPT_TEXT = (
    "=== V8.13 SYNTHESIS TRUNCATION SMOKE ===\n"
    + ("candidate-bearing synthesis context " * 160)
)

PROVIDER_RESPONSE = """SYNTHESIS: The parent preserves the established fact.
RECONCILED_FACTS:
CARRY: F1
COMPLETE: NO
COMPLETION_REASON: More reasoning remains."""


def _make_step(
    *,
    node_id: str,
    node_label: str,
    node_depth: int,
) -> Any:
    parent_node_id = (
        "v5_56_bootstrap_workflow_root"
        if node_depth == 0
        else "v8_13_parent_node"
    )

    return SimpleNamespace(
        step_type=(
            OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_UPHILL
        ),
        step_id=f"v8_13_truncation_{node_id}",
        title="Synthesize child reasoning",
        rationale="Combine the returned child result.",
        target_refs=[
            SimpleNamespace(
                ref_id=node_id,
                label=node_label,
                metadata={
                    "description": (
                        "Reconcile the direct child reasoning."
                    ),
                },
            )
        ],
        source_refs=[
            SimpleNamespace(
                ref_id=parent_node_id,
                label="Parent Objective",
                metadata={},
            )
        ],
        workflow_refs=[],
        metadata={
            "node_id": node_id,
            "node_label": node_label,
            "node_depth": str(node_depth),
            "objective_interpretation": (
                "Reconcile the direct child result and "
                "return a coherent uphill synthesis."
            ),
            "child_results": [
                {
                    "node_label": "Direct Child",
                    "summary": (
                        "Jack arrives at the castle in a "
                        "blue service van."
                    ),
                }
            ],
            "runtime_cycle_count": "5",
        },
    )


def _candidate_packet(
    *,
    node_key: str,
    node_depth: int,
    candidate_count: int,
) -> Any:
    if candidate_count <= 0:
        return SimpleNamespace(
            built=True,
            parent_node_key=node_key,
            parent_depth=node_depth,
            direct_child_node_keys=[],
            candidates=[],
            candidate_count=0,
            total_candidate_chars=0,
            alias_to_commitment_id={},
            scope_node_keys=[node_key],
            reads_direct_children_only=True,
            sibling_fact_channel_used=False,
            uses_similarity_search=False,
            uses_embeddings=False,
            warning_flags=[],
            blocking_flags=[],
        )

    fact_text = (
        "Jack arrives at the castle in a blue "
        "service van."
    )

    return SimpleNamespace(
        built=True,
        parent_node_key=node_key,
        parent_depth=node_depth,
        direct_child_node_keys=[
            f"{node_key}_child"
        ],
        candidates=[
            {
                "alias": "F1",
                "child_node_key": (
                    f"{node_key}_child"
                ),
                "child_label": "Direct Child",
                "commitment_id": (
                    "v8_13_source_fact"
                ),
                "fact_text": fact_text,
            }
        ],
        candidate_count=1,
        total_candidate_chars=len(fact_text),
        alias_to_commitment_id={
            "F1": "v8_13_source_fact"
        },
        scope_node_keys=[
            node_key,
            f"{node_key}_child",
        ],
        reads_direct_children_only=True,
        sibling_fact_channel_used=False,
        uses_similarity_search=False,
        uses_embeddings=False,
        warning_flags=[],
        blocking_flags=[],
    )


def _run_handler_case(
    *,
    node_id: str,
    node_depth: int,
    candidate_count: int,
) -> tuple[Any, dict[str, Any]]:
    observed: dict[str, Any] = {
        "prompt_calls": 0,
        "parse_calls": 0,
        "writer_calls": 0,
        "prompt_kwargs": {},
        "writer_kwargs": [],
    }

    original_build_prompt = (
        handler_module.build_answer_synthesis_prompt
    )
    original_validate_prompt = (
        handler_module
        .validate_crankshaft_prompt_build_result
    )
    original_call_bridge = (
        handler_module.call_provider_bridge
    )
    original_validate_bridge = (
        handler_module.validate_provider_bridge_result
    )
    original_parse_output = (
        handler_module.parse_agent_output
    )
    original_validate_parse = (
        handler_module.validate_parsed_agent_output
    )

    def fake_build_prompt(
        **kwargs: Any,
    ) -> Any:
        observed["prompt_calls"] += 1
        observed["prompt_kwargs"] = dict(kwargs)

        return SimpleNamespace(
            prompt_text=PROMPT_TEXT,
            prompt_record=SimpleNamespace(
                metadata={}
            ),
            warning_flags=[],
            blocking_flags=[],
        )

    def fake_validate_prompt(
        prompt_result: Any,
    ) -> list[str]:
        return []

    def fake_call_bridge(
        **kwargs: Any,
    ) -> Any:
        return SimpleNamespace(
            status=(
                CRANKSHAFT_PROVIDER_BRIDGE_STATUS_SUCCESS
            ),
            response_text=PROVIDER_RESPONSE,
            live_provider_used=True,
            warning_flags=[],
            blocking_flags=[],
            provider_result=SimpleNamespace(
                text=PROVIDER_RESPONSE,
                raw_output=PROVIDER_RESPONSE,
                structured_payload={
                    # Deliberately far below the rough
                    # prompt token estimate.
                    "prompt_eval_count": 1,
                },
                metadata={},
            ),
        )

    def fake_validate_bridge(
        bridge_result: Any,
    ) -> list[str]:
        return []

    def fake_parse_output(
        **kwargs: Any,
    ) -> Any:
        observed["parse_calls"] += 1

        reconciled_records = []

        if candidate_count > 0:
            reconciled_records = [
                {
                    "record_index": 1,
                    "resolution_form": "CARRY",
                    "fact_text": "",
                    "winning_alias": "F1",
                    "source_aliases": ["F1"],
                    "superseded_aliases": ["F1"],
                    "accounted_aliases": ["F1"],
                }
            ]

        return SimpleNamespace(
            parse_status=(
                CRANKSHAFT_AGENT_OUTPUT_PARSE_STATUS_SUCCESS
            ),
            safe_for_backbone_candidate=True,
            parsed_text=(
                "The parent preserves the established fact."
            ),
            raw_text=PROVIDER_RESPONSE,
            warning_flags=[],
            blocking_flags=[],
            metadata={
                "v8_13_reconciled_canon_records": (
                    reconciled_records
                ),
            },
        )

    def fake_validate_parse(
        parsed_output: Any,
    ) -> list[str]:
        return []

    def fake_packet_builder(
        node: Any,
        tree: Any,
    ) -> Any:
        resolved_node_id = str(
            getattr(
                node,
                "objective_node_id",
                node_id,
            )
            or node_id
        )

        return _candidate_packet(
            node_key=resolved_node_id,
            node_depth=node_depth,
            candidate_count=candidate_count,
        )

    def fake_reconciliation_writer(
        **kwargs: Any,
    ) -> Any:
        observed["writer_calls"] += 1
        observed["writer_kwargs"].append(
            dict(kwargs)
        )

        return SimpleNamespace(
            succeeded=True,
            written=True,
            skipped_idempotent=False,
            warning_flags=[],
            blocking_flags=[],
        )

    handler_module.build_answer_synthesis_prompt = (
        fake_build_prompt
    )
    handler_module.validate_crankshaft_prompt_build_result = (
        fake_validate_prompt
    )
    handler_module.call_provider_bridge = (
        fake_call_bridge
    )
    handler_module.validate_provider_bridge_result = (
        fake_validate_bridge
    )
    handler_module.parse_agent_output = (
        fake_parse_output
    )
    handler_module.validate_parsed_agent_output = (
        fake_validate_parse
    )

    try:
        handler = make_live_answer_synthesis_handler(
            config=make_default_ollama_config(
                enabled=True,
                inter_call_gap_enabled=False,
                max_retries=0,
            ),
            canon_fact_packet_builder=(
                fake_packet_builder
            ),
            canon_fact_reconciliation_writer=(
                fake_reconciliation_writer
            ),
        )

        result = handler(
            _make_step(
                node_id=node_id,
                node_label=(
                    "Root Objective"
                    if node_depth == 0
                    else "Middle Objective"
                ),
                node_depth=node_depth,
            )
        )
    finally:
        handler_module.build_answer_synthesis_prompt = (
            original_build_prompt
        )
        handler_module.validate_crankshaft_prompt_build_result = (
            original_validate_prompt
        )
        handler_module.call_provider_bridge = (
            original_call_bridge
        )
        handler_module.validate_provider_bridge_result = (
            original_validate_bridge
        )
        handler_module.parse_agent_output = (
            original_parse_output
        )
        handler_module.validate_parsed_agent_output = (
            original_validate_parse
        )

    return result, observed


def test_root_truncation_blocks_before_parse() -> None:
    result, observed = _run_handler_case(
        node_id="v8_13_root",
        node_depth=0,
        candidate_count=1,
    )

    assert result.succeeded is False
    assert (
        result.result_ref
        == CRANKSHAFT_LIVE_ANSWER_SYNTHESIS_BLOCKED_REF
    )
    assert (
        "v8_13_root_synthesis_prompt_"
        "truncation_suspected"
        in list(result.blocking_flags or [])
    )

    assert observed["prompt_calls"] == 1
    assert observed["parse_calls"] == 0
    assert observed["writer_calls"] == 0
    assert (
        observed["prompt_kwargs"]["is_root"]
        is True
    )

    metadata = dict(result.metadata or {})
    truncation_check = dict(
        metadata.get(
            "v8_13_synthesis_prompt_truncation_check",
            {},
        )
        or {}
    )

    assert truncation_check["checked"] is True
    assert (
        truncation_check["truncation_suspected"]
        is True
    )
    assert truncation_check["prompt_eval_count"] == 1

    assert (
        metadata[
            "v8_13_root_truncation_blocked_before_parse"
        ]
        is True
    )
    assert (
        metadata[
            "v8_13_root_truncation_blocked_before_canon_write"
        ]
        is True
    )
    assert (
        metadata["v8_13_canon_fact_write_count"]
        == 0
    )


def test_non_root_truncation_warns_and_writes() -> None:
    result, observed = _run_handler_case(
        node_id="v8_13_middle",
        node_depth=2,
        candidate_count=1,
    )

    assert result.succeeded is True
    assert (
        result.result_ref
        == CRANKSHAFT_LIVE_ANSWER_SYNTHESIS_RESULT_REF
    )

    assert observed["prompt_calls"] == 1
    assert observed["parse_calls"] == 1
    assert observed["writer_calls"] == 1
    assert (
        observed["prompt_kwargs"]["is_root"]
        is False
    )

    warning_flags = list(
        result.warning_flags or []
    )

    assert any(
        flag.startswith(
            "v8_13_non_root_synthesis_prompt_"
            "truncation_suspected:"
        )
        for flag in warning_flags
    )

    metadata = dict(result.metadata or {})
    truncation_check = dict(
        metadata.get(
            "v8_13_synthesis_prompt_truncation_check",
            {},
        )
        or {}
    )

    assert truncation_check["checked"] is True
    assert (
        truncation_check["truncation_suspected"]
        is True
    )
    assert (
        metadata[
            "v8_13_synthesis_prompt_truncation_checked"
        ]
        is True
    )
    assert (
        metadata[
            "v8_13_synthesis_prompt_truncation_suspected"
        ]
        is True
    )
    assert (
        metadata["v8_13_canon_synthesis_is_root"]
        is False
    )
    assert (
        metadata["v8_13_canon_fact_write_count"]
        == 1
    )


def test_no_candidate_path_skips_check() -> None:
    result, observed = _run_handler_case(
        node_id="v8_13_no_candidates",
        node_depth=2,
        candidate_count=0,
    )

    assert result.succeeded is True
    assert (
        result.result_ref
        == CRANKSHAFT_LIVE_ANSWER_SYNTHESIS_RESULT_REF
    )

    assert observed["prompt_calls"] == 1
    assert observed["parse_calls"] == 1
    assert observed["writer_calls"] == 0

    assert not any(
        flag.startswith(
            "v8_13_non_root_synthesis_prompt_"
            "truncation_suspected:"
        )
        for flag in list(
            result.warning_flags or []
        )
    )

    metadata = dict(result.metadata or {})
    truncation_check = dict(
        metadata.get(
            "v8_13_synthesis_prompt_truncation_check",
            {},
        )
        or {}
    )

    assert truncation_check["checked"] is False
    assert (
        truncation_check["reason"]
        == "canon_candidate_block_absent"
    )
    assert (
        truncation_check["truncation_suspected"]
        is False
    )
    assert metadata["v8_13_canon_candidate_count"] == 0
    assert metadata["v8_13_canon_fact_write_count"] == 0


def run_smoke() -> None:
    test_root_truncation_blocks_before_parse()
    test_non_root_truncation_warns_and_writes()
    test_no_candidate_path_skips_check()

    print(
        "PASS: V8.13.3 synthesis truncation policy smoke"
    )


if __name__ == "__main__":
    run_smoke()