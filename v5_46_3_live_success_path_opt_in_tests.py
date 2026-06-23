from __future__ import annotations

import os
from typing import Any

from crankshaft_ollama_config import (
    CRANKSHAFT_OLLAMA_STATUS_CONNECTED,
    check_ollama_model_available,
    enable_ollama_provider,
    make_default_ollama_config,
    replace_ollama_config,
)
from crankshaft_runtime_bridge import (
    bootstrap_crankshaft_workflow,
    run_crankshaft_one_step,
)
from crankshaft_runtime_history import (
    append_runtime_history_from_bridge_result,
    make_initial_runtime_history_state,
    validate_runtime_history_state,
)
from crankshaft_trace_registry import make_crankshaft_trace_registry
from crankshaft_live_handler_registry import make_crankshaft_live_handler_registry
from objective_agent_registry import make_objective_agent_registry
from objective_tree_demo_templates import build_default_novel_objective_tree_static


# ============================================================
# PROJECT CRANKSHAFT V5.46.3
# OPT-IN LIVE SUCCESS PATH TEST
# ============================================================
#
# This test is intentionally opt-in.
#
# Normal smoke must pass without Ollama/qwen3.
#
# To run the real live path:
#   $env:CRANKSHAFT_RUN_LIVE_PROVIDER_TESTS="1"
#   python v5_46_3_live_success_path_opt_in_tests.py
#
# Boundary:
# - No ObjectiveTree structural mutation.
# - No RuntimeTopology mutation.
# - No RuntimeTask creation.
# - No AJ.
# - No organic growth.
# - Provider output remains candidate/display material only.


LIVE_TEST_ENV_VAR = "CRANKSHAFT_RUN_LIVE_PROVIDER_TESTS"


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _live_tests_enabled() -> bool:
    return _clean_text(os.environ.get(LIVE_TEST_ENV_VAR)).lower() in {
        "1",
        "true",
        "yes",
        "live",
        "on",
    }


def _node_count(tree: Any) -> int:
    nodes = getattr(tree, "nodes_by_id", {}) or {}

    if isinstance(nodes, dict):
        return len(nodes)

    try:
        return len(list(nodes))
    except TypeError:
        return 0


def _latest_one_step_result(bridge_result: Any) -> Any:
    loop_report = getattr(bridge_result, "loop_run_report", None)
    one_step_results = getattr(loop_report, "one_step_results", []) or []

    if not one_step_results:
        return None

    return one_step_results[-1]


def _handler_result_from_one_step_result(one_step_result: Any) -> Any:
    if one_step_result is None:
        return None

    direct_handler_result = getattr(one_step_result, "handler_result", None)

    if direct_handler_result is not None:
        return direct_handler_result

    execution_result = getattr(one_step_result, "execution_result", None)

    if execution_result is not None:
        handler_result = getattr(execution_result, "handler_result", None)

        if handler_result is not None:
            return handler_result

    return None


def _dict_from_metadata(source: Any) -> dict[str, Any]:
    metadata = getattr(source, "metadata", {}) or {}

    if isinstance(metadata, dict):
        return dict(metadata)

    return {}


def test_v5_46_3_live_success_path_is_opt_in() -> None:
    if not _live_tests_enabled():
        print(
            "SKIP: V5.46.3 live success path requires "
            f"{LIVE_TEST_ENV_VAR}=1 and running Ollama/qwen3."
        )
        return

    config = enable_ollama_provider(
        replace_ollama_config(
            make_default_ollama_config(),
            timeout_seconds=60.0,
        )
    )

    ollama_check = check_ollama_model_available(config)

    if (
        ollama_check.status != CRANKSHAFT_OLLAMA_STATUS_CONNECTED
        or ollama_check.model_available is not True
    ):
        print(
            "SKIP: V5.46.3 live success path requires Ollama connected "
            f"with model {config.model!r}. Current status: {ollama_check.status}."
        )
        return

    tree = build_default_novel_objective_tree_static()
    starting_node_count = _node_count(tree)

    registry = make_objective_agent_registry()
    bootstrap_result = bootstrap_crankshaft_workflow(
        tree=tree,
        registry=registry,
    )

    if bootstrap_result.updated_registry is not None:
        registry = bootstrap_result.updated_registry

    assert bootstrap_result.workflow is not None
    assert bootstrap_result.child_question_plan is not None

    trace_registry = make_crankshaft_trace_registry()
    handler_registry = make_crankshaft_live_handler_registry(config=config)

    bridge_result = run_crankshaft_one_step(
        tree=tree,
        registry=registry,
        workflow=bootstrap_result.workflow,
        trace_registry=trace_registry,
        handler_registry=handler_registry,
        child_question_plan=bootstrap_result.child_question_plan,
    )

    assert _node_count(tree) == starting_node_count
    assert bridge_result.loop_run_report is not None
    assert bridge_result.last_result_ref
    assert "v5_40" not in bridge_result.last_result_ref

    one_step_result = _latest_one_step_result(bridge_result)
    assert one_step_result is not None

    handler_result = _handler_result_from_one_step_result(one_step_result)
    assert handler_result is not None
    assert handler_result.called_live_provider is True
    assert handler_result.succeeded is True

    handler_metadata = _dict_from_metadata(handler_result)

    assert handler_metadata.get("v5_45_decision_point") in {
        "objective_interpretation",
        "child_proposal",
    }

    provider_bridge_result = handler_metadata.get("provider_bridge_result") or {}
    provider_result = handler_metadata.get("provider_result") or {}
    parsed_output = handler_metadata.get("parsed_output") or {}
    prompt_record = handler_metadata.get("prompt_record") or {}

    assert provider_bridge_result.get("status") == "success"
    assert provider_result.get("status") == "success"
    assert parsed_output.get("parse_status") == "success"
    assert _clean_text(parsed_output.get("parsed_text"))
    assert _clean_text(prompt_record.get("prompt_text"))

    history_state = append_runtime_history_from_bridge_result(
        state=make_initial_runtime_history_state(),
        bridge_result=bridge_result,
        step_number=1,
    )

    assert validate_runtime_history_state(history_state) == []
    assert history_state.entries

    history_entry = history_state.entries[0]
    history_metadata = dict(history_entry.metadata or {})

    assert history_metadata.get("v5_45_decision_point") in {
        "objective_interpretation",
        "child_proposal",
    }
    assert history_metadata.get("live_call_metadata_copied_for_diagnostic_display") is True
    assert isinstance(history_metadata.get("prompt_record"), dict)
    assert isinstance(history_metadata.get("provider_result"), dict)
    assert isinstance(history_metadata.get("provider_bridge_result"), dict)
    assert isinstance(history_metadata.get("parsed_output"), dict)

    history_parsed_output = history_metadata["parsed_output"]
    assert history_parsed_output.get("parse_status") == "success"
    assert _clean_text(history_parsed_output.get("parsed_text"))


def run_all_tests() -> None:
    test_v5_46_3_live_success_path_is_opt_in()


if __name__ == "__main__":
    run_all_tests()
    print("PASS: v5_46_3_live_success_path_opt_in_tests")