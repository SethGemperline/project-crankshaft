from __future__ import annotations

import sys

from PyQt6.QtWidgets import QApplication

from crankshaft_agent_output_parser import (
    CRANKSHAFT_AGENT_OUTPUT_PARSE_STATUS_SUCCESS,
    CRANKSHAFT_AGENT_OUTPUT_STEP_ANSWER_SYNTHESIS,
    CRANKSHAFT_AGENT_OUTPUT_STEP_CHILD_PROPOSAL,
    CRANKSHAFT_AGENT_OUTPUT_STEP_LEAF_EXECUTION,
    CRANKSHAFT_AGENT_OUTPUT_STEP_OBJECTIVE_INTERPRETATION,
    parse_agent_output,
    validate_parsed_agent_output,
)
from crankshaft_agent_prompt_builder import (
    build_answer_synthesis_prompt,
    build_child_proposal_prompt,
    build_leaf_execution_prompt,
    build_objective_interpretation_prompt,
    validate_crankshaft_prompt_build_result,
)
from crankshaft_live_agent_handler import (
    CRANKSHAFT_LIVE_ANSWER_SYNTHESIS_RESULT_REF,
    CRANKSHAFT_LIVE_CHILD_PROPOSAL_RESULT_REF,
    CRANKSHAFT_LIVE_LEAF_EXECUTION_RESULT_REF,
    CRANKSHAFT_LIVE_OBJECTIVE_INTERPRETATION_RESULT_REF,
    build_live_answer_synthesis_handler_report,
    build_live_child_proposal_handler_report,
    build_live_leaf_execution_handler_report,
    build_live_objective_interpretation_handler_report,
    make_live_answer_synthesis_handler,
    make_live_child_proposal_handler,
    make_live_leaf_execution_handler,
    make_live_objective_interpretation_handler,
    validate_live_answer_synthesis_handler_report,
    validate_live_child_proposal_handler_report,
    validate_live_leaf_execution_handler_report,
    validate_live_objective_interpretation_handler_report,
)
from crankshaft_ollama_config import enable_ollama_provider, make_default_ollama_config
from crankshaft_runtime_history import (
    CRANKSHAFT_RUNTIME_HISTORY_KIND,
    CRANKSHAFT_RUNTIME_HISTORY_VERSION,
    CrankshaftRuntimeHistoryEntry,
    CrankshaftRuntimeHistoryState,
)
from crankshaft_trace_registry import CrankshaftCanonicalTraceRecord
from crankshaft_ui_diagnostic_panel import (
    CrankshaftNodeDiagnosticPanel,
    validate_crankshaft_diagnostic_panel_report,
)
from objective_agent_runtime_step import (
    OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_ELIGIBLE,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_UPHILL,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_EXECUTE_LEAF,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION,
    make_objective_agent_runtime_step,
    make_runtime_step_boundary,
    make_runtime_step_ref,
)
from objective_agent_v540_stub_handlers import get_v540_stub_handler_for_step_type
from objective_tree_demo_templates import build_default_novel_objective_tree_static


# ============================================================
# PROJECT CRANKSHAFT V5.45.8
# LIVE INTELLIGENCE SMOKE INTEGRATION AND SIGNOFF TESTS
# ============================================================
#
# Boundary:
# - Full V5.45 smoke signoff.
# - Uses mocked provider transports only.
# - Does not require Ollama.
# - Does not mutate ObjectiveTree structure.
# - Does not mutate RuntimeTopology.
# - Does not create RuntimeTasks.
# - Does not route/control Judgment.
# - Does not enable organic growth.


_APP: QApplication | None = None


def _app() -> QApplication:
    global _APP

    app = QApplication.instance()

    if app is None:
        app = QApplication(sys.argv)

    _APP = app
    return app


def _model_available_transport(url: str, timeout_seconds: float) -> dict:
    return {
        "models": [
            {
                "name": "qwen3:latest",
                "model": "qwen3:latest",
            }
        ]
    }


def _transport_for_text(expected_fragment: str, response: str):
    def transport(payload: dict) -> dict:
        assert payload["model"] == "qwen3"
        assert expected_fragment in payload["prompt"]

        return {
            "status": "success",
            "response": response,
            "raw_output": response,
            "structured_payload": {"response": response},
            "elapsed_ms": 20,
            "validation_passed": True,
            "trusted_state_update_allowed": False,
            "fake_transport": True,
        }

    return transport


def _tree_nodes():
    tree = build_default_novel_objective_tree_static()
    root = tree.get_root_node()
    assert root is not None

    workstream = None
    child = None
    leaf = None

    for candidate_workstream in tree.get_children(root.objective_node_id):
        candidate_children = tree.get_children(
            candidate_workstream.objective_node_id
        )

        for candidate_child in candidate_children:
            candidate_leaves = tree.get_children(candidate_child.objective_node_id)

            if candidate_leaves:
                workstream = candidate_workstream
                child = candidate_child
                leaf = candidate_leaves[0]
                break

        if workstream is not None:
            break

    assert workstream is not None, "Demo tree should contain at least one populated workstream."
    assert child is not None, "Demo tree should contain at least one populated child objective."
    assert leaf is not None, "Demo tree should contain at least one leaf candidate."

    return tree, root, workstream, child, leaf


def _make_execute_leaf_step():
    return make_objective_agent_runtime_step(
        step_id="v5_45_8_execute_leaf",
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_EXECUTE_LEAF,
        title="Execute live leaf task",
        rationale="Execute the first live leaf task through mocked qwen3.",
        status=OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_ELIGIBLE,
        source_refs=[
            make_runtime_step_ref(
                ref_type="leaf_task",
                ref_id="leaf_task_draft_premise",
                label="Draft a one-paragraph premise",
                role="leaf_task",
                metadata={
                    "task_description": "Draft a one-paragraph premise for the novel.",
                },
            )
        ],
        target_refs=[
            make_runtime_step_ref(
                ref_type="objective_agent",
                ref_id="leaf_node_draft_premise",
                label="Draft a one-paragraph premise",
                role="leaf_agent",
            )
        ],
        boundary=make_runtime_step_boundary(
            may_mutate_leaf_registry=True,
            may_call_live_provider=True,
        ),
        eligible=True,
        metadata={
            "parent_node_id": "story_foundation_node",
            "parent_node_label": "Story Foundation",
            "parent_context": "The story foundation needs a concrete premise.",
        },
    )


def _make_route_step(*, with_interpretation: bool = True):
    metadata = {
        "parent_node_id": "story_outline_root",
        "parent_node_label": "Story Outline",
        "parent_context": "The root objective is to create a usable story outline.",
        "node_depth": "1",
        "child_nodes": [
            {
                "objective_node_id": "premise_and_genre_node",
                "label": "Premise and Genre",
                "description": "Define the core premise and genre lane.",
                "parent_node_id": "story_foundation_node",
            }
        ],
    }

    if with_interpretation:
        metadata["objective_interpretation"] = (
            "Story Foundation means defining premise, reader promise, tone, theme, "
            "and central question before drafting."
        )

    return make_objective_agent_runtime_step(
        step_id="v5_45_8_route_child_question",
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION,
        title="Route planned child question",
        rationale="Use live interpretation/proposal candidate material.",
        status=OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_ELIGIBLE,
        source_refs=[
            make_runtime_step_ref(
                ref_type="objective_agent",
                ref_id="story_outline_root",
                label="Story Outline",
                role="parent_objective",
            )
        ],
        target_refs=[
            make_runtime_step_ref(
                ref_type="objective_agent",
                ref_id="story_foundation_node",
                label="Story Foundation",
                role="asking_node",
                metadata={
                    "description": "Premise, genre, reader promise, tone, theme.",
                    "depth": "1",
                    "parent_node_id": "story_outline_root",
                },
            )
        ],
        boundary=make_runtime_step_boundary(
            may_mutate_workflow=True,
            may_call_live_provider=True,
        ),
        eligible=True,
        metadata=metadata,
    )


def _make_answer_step():
    return make_objective_agent_runtime_step(
        step_id="v5_45_8_answer_uphill",
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_UPHILL,
        title="Build uphill answer",
        rationale="Synthesize child and leaf results.",
        status=OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_ELIGIBLE,
        target_refs=[
            make_runtime_step_ref(
                ref_type="objective_agent",
                ref_id="story_foundation_node",
                label="Story Foundation",
                role="answering_node",
                metadata={
                    "description": "Premise, genre, reader promise, tone, theme.",
                    "depth": "1",
                    "parent_node_id": "story_outline_root",
                },
            )
        ],
        boundary=make_runtime_step_boundary(
            may_mutate_workflow=True,
            may_call_live_provider=True,
        ),
        eligible=True,
        metadata={
            "parent_node_id": "story_outline_root",
            "parent_node_label": "Story Outline",
            "objective_interpretation": (
                "Story Foundation means defining premise, reader promise, tone, theme, "
                "and central question before drafting."
            ),
            "child_results": [
                {
                    "node_label": "Premise and Genre",
                    "summary": "The premise is a haunted courier mystery about memory and debt.",
                },
                {
                    "node_label": "Reader Promise and Tone",
                    "summary": "The tone is eerie mystery with emotional payoff.",
                },
            ],
        },
    )


def _assert_handler_boundaries(result) -> None:
    assert result.created_runtime_tasks is False
    assert result.mutated_runtime_topology is False
    assert result.mutated_objective_tree_structure is False
    assert result.started_recursive_execution is False
    assert result.routed_or_controlled_judgment is False


def test_v5_45_8_prompt_builder_and_parser_contracts() -> None:
    tree, root, workstream, child, leaf = _tree_nodes()

    leaf_prompt = build_leaf_execution_prompt(
        node=leaf,
        parent_node=child,
        task_description="Draft one paragraph explaining the premise.",
        parent_context="The parent needs a concrete story premise.",
    )
    interpretation_prompt = build_objective_interpretation_prompt(
        node=workstream,
        parent_node=root,
        parent_context="The root objective is a usable story outline.",
    )
    proposal_prompt = build_child_proposal_prompt(
        node=workstream,
        parent_node=root,
        interpretation="Story Foundation defines premise and reader promise.",
        child_nodes=tree.get_children(workstream.objective_node_id),
    )
    synthesis_prompt = build_answer_synthesis_prompt(
        node=workstream,
        parent_node=root,
        objective_interpretation="Story Foundation defines premise and reader promise.",
        child_results=[
            {
                "node_label": "Premise and Genre",
                "summary": "A haunted courier mystery about memory and debt.",
            }
        ],
    )

    for prompt_result in [
        leaf_prompt,
        interpretation_prompt,
        proposal_prompt,
        synthesis_prompt,
    ]:
        assert prompt_result.built is True
        assert validate_crankshaft_prompt_build_result(prompt_result) == []
        assert prompt_result.prompt_record.calls_provider_bridge is False
        assert prompt_result.prompt_record.calls_live_provider is False
        assert prompt_result.prompt_record.mutates_objective_tree_structure is False

    parse_cases = [
        (
            CRANKSHAFT_AGENT_OUTPUT_STEP_LEAF_EXECUTION,
            "A haunted courier discovers the city is rewriting memory.",
            "A haunted courier discovers the city is rewriting memory.",
        ),
        (
            CRANKSHAFT_AGENT_OUTPUT_STEP_OBJECTIVE_INTERPRETATION,
            "INTERPRETATION: Story Foundation defines premise and tone.",
            "Story Foundation defines premise and tone.",
        ),
        (
            CRANKSHAFT_AGENT_OUTPUT_STEP_CHILD_PROPOSAL,
            "PROPOSAL: Ask Premise and Genre to draft the premise.",
            "Ask Premise and Genre to draft the premise.",
        ),
        (
            CRANKSHAFT_AGENT_OUTPUT_STEP_ANSWER_SYNTHESIS,
            "SYNTHESIS: Story Foundation is ready as a coherent answer.",
            "Story Foundation is ready as a coherent answer.",
        ),
    ]

    for step_type, raw_text, expected_text in parse_cases:
        parsed = parse_agent_output(
            provider_result={"status": "success", "text": raw_text},
            step_type=step_type,
        )

        assert parsed.parse_status == CRANKSHAFT_AGENT_OUTPUT_PARSE_STATUS_SUCCESS
        assert parsed.parsed_text == expected_text
        assert parsed.safe_for_backbone_candidate is True
        assert validate_parsed_agent_output(parsed) == []


def test_v5_45_8_live_handler_reports_all_pass() -> None:
    config = enable_ollama_provider(make_default_ollama_config())

    leaf_report = build_live_leaf_execution_handler_report(
        config=config,
        fallback_handler=get_v540_stub_handler_for_step_type(
            OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_EXECUTE_LEAF
        ),
        transport=_transport_for_text("Complete your task", "leaf output"),
        model_check_transport=_model_available_transport,
    )
    interpretation_report = build_live_objective_interpretation_handler_report(
        config=config,
        fallback_handler=get_v540_stub_handler_for_step_type(
            OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION
        ),
        transport=_transport_for_text("INTERPRETATION:", "INTERPRETATION: output"),
        model_check_transport=_model_available_transport,
    )
    proposal_report = build_live_child_proposal_handler_report(
        config=config,
        fallback_handler=get_v540_stub_handler_for_step_type(
            OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION
        ),
        transport=_transport_for_text("PROPOSAL:", "PROPOSAL: output"),
        model_check_transport=_model_available_transport,
    )
    synthesis_report = build_live_answer_synthesis_handler_report(
        config=config,
        fallback_handler=get_v540_stub_handler_for_step_type(
            OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_UPHILL
        ),
        transport=_transport_for_text("SYNTHESIS:", "SYNTHESIS: output"),
        model_check_transport=_model_available_transport,
    )

    assert validate_live_leaf_execution_handler_report(leaf_report) == []
    assert validate_live_objective_interpretation_handler_report(interpretation_report) == []
    assert validate_live_child_proposal_handler_report(proposal_report) == []
    assert validate_live_answer_synthesis_handler_report(synthesis_report) == []


def test_v5_45_8_live_handlers_execute_with_mocked_provider() -> None:
    config = enable_ollama_provider(make_default_ollama_config())

    leaf_handler = make_live_leaf_execution_handler(
        config=config,
        fallback_handler=get_v540_stub_handler_for_step_type(
            OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_EXECUTE_LEAF
        ),
        transport=_transport_for_text(
            "Complete your task",
            "A courier discovers the city is rewriting memory through unpaid debts.",
        ),
        model_check_transport=_model_available_transport,
    )
    interpretation_handler = make_live_objective_interpretation_handler(
        config=config,
        fallback_handler=get_v540_stub_handler_for_step_type(
            OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION
        ),
        transport=_transport_for_text(
            "INTERPRETATION:",
            "INTERPRETATION: Story Foundation defines premise, tone, and promise.",
        ),
        model_check_transport=_model_available_transport,
    )
    proposal_handler = make_live_child_proposal_handler(
        config=config,
        fallback_handler=get_v540_stub_handler_for_step_type(
            OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION
        ),
        transport=_transport_for_text(
            "PROPOSAL:",
            "PROPOSAL: Ask Premise and Genre to draft a one-paragraph premise.",
        ),
        model_check_transport=_model_available_transport,
    )
    synthesis_handler = make_live_answer_synthesis_handler(
        config=config,
        fallback_handler=get_v540_stub_handler_for_step_type(
            OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_UPHILL
        ),
        transport=_transport_for_text(
            "SYNTHESIS:",
            "SYNTHESIS: Story Foundation establishes a haunted courier premise.",
        ),
        model_check_transport=_model_available_transport,
    )

    leaf_result = leaf_handler(_make_execute_leaf_step())
    interpretation_result = interpretation_handler(_make_route_step())
    proposal_result = proposal_handler(_make_route_step())
    synthesis_result = synthesis_handler(_make_answer_step())

    assert leaf_result.succeeded is True
    assert leaf_result.result_ref == CRANKSHAFT_LIVE_LEAF_EXECUTION_RESULT_REF
    assert leaf_result.called_live_provider is True

    assert interpretation_result.succeeded is True
    assert interpretation_result.result_ref == CRANKSHAFT_LIVE_OBJECTIVE_INTERPRETATION_RESULT_REF
    assert interpretation_result.called_live_provider is True

    assert proposal_result.succeeded is True
    assert proposal_result.result_ref == CRANKSHAFT_LIVE_CHILD_PROPOSAL_RESULT_REF
    assert proposal_result.called_live_provider is True

    assert synthesis_result.succeeded is True
    assert synthesis_result.result_ref == CRANKSHAFT_LIVE_ANSWER_SYNTHESIS_RESULT_REF
    assert synthesis_result.called_live_provider is True

    for result in [
        leaf_result,
        interpretation_result,
        proposal_result,
        synthesis_result,
    ]:
        assert result.blocking_flags == []
        assert result.metadata["provider_bridge_result"]["status"] == "success"
        assert result.metadata["parsed_output"]["parse_status"] == "success"
        assert result.metadata["parsed_output"]["safe_for_backbone_candidate"] is True
        _assert_handler_boundaries(result)


def test_v5_45_8_diagnostic_panel_displays_live_call_metadata() -> None:
    _app()

    tree = build_default_novel_objective_tree_static()
    root = tree.get_root_node()
    assert root is not None

    live_metadata = {
        "v5_45_decision_point": "answer_synthesis",
        "prompt_record": {
            "prompt_type": "answer_synthesis",
            "prompt_text": "SYNTHESIS prompt for Story Foundation.",
        },
        "provider_result": {
            "status": "success",
            "raw_output": "raw qwen3 output payload",
        },
        "parsed_output": {
            "parse_status": "success",
            "parsed_text": "Story Foundation synthesized answer.",
            "safe_for_backbone_candidate": True,
        },
    }

    trace = CrankshaftCanonicalTraceRecord(
        trace_id="v5_45_8_live_trace",
        node_id=root.objective_node_id,
        selected_step_type="answer_uphill",
        result_ref="live_answer_synthesis_result",
        result_summary="Story Foundation synthesized answer.",
        current_stage_name="answer_uphill",
        metadata=live_metadata,
    )

    history_entry = CrankshaftRuntimeHistoryEntry(
        version=CRANKSHAFT_RUNTIME_HISTORY_VERSION,
        entry_kind=CRANKSHAFT_RUNTIME_HISTORY_KIND,
        step_number=8,
        step_type="answer_uphill",
        node_id=root.objective_node_id,
        result_ref="live_answer_synthesis_result",
        timestamp="2026-06-10T00:00:00+00:00",
        result_summary="Story Foundation synthesized answer.",
        session_only=True,
        metadata=live_metadata,
    )

    panel = CrankshaftNodeDiagnosticPanel(
        tree=tree,
        latest_trace_by_node_id={root.objective_node_id: trace},
        runtime_history_state=CrankshaftRuntimeHistoryState(entries=[history_entry]),
    )

    panel.select_node(root.objective_node_id)

    assert panel.value_labels["live_call_decision_point"].text() == "answer_synthesis"
    assert panel.value_labels["live_call_status"].text() == "success"
    assert panel.value_labels["live_call_raw_response"].text() == "raw qwen3 output payload"
    assert (
        panel.value_labels["live_call_parsed_output"].text()
        == "Story Foundation synthesized answer."
    )

    report = panel.inspect_panel()

    assert report.live_call_section_present is True
    assert report.live_call_fields_rendered is True
    assert report.calls_live_provider is False
    assert report.mutates_runtime_topology is False
    assert report.mutates_objective_tree_structure is False
    assert report.creates_runtime_tasks is False
    assert report.organic_growth_enabled is False
    assert validate_crankshaft_diagnostic_panel_report(report) == []


def run_all_tests() -> None:
    test_v5_45_8_prompt_builder_and_parser_contracts()
    test_v5_45_8_live_handler_reports_all_pass()
    test_v5_45_8_live_handlers_execute_with_mocked_provider()
    test_v5_45_8_diagnostic_panel_displays_live_call_metadata()


if __name__ == "__main__":
    run_all_tests()
    print("PASS: v5_45_8_live_intelligence_smoke_signoff_tests")