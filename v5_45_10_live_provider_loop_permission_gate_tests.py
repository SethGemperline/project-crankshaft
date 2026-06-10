from __future__ import annotations

from objective_agent_runtime_executor import (
    make_runtime_step_handler_result,
    _validate_handler_result_against_boundaries,
)
from objective_agent_runtime_loop_contract import (
    make_runtime_loop_budget,
    make_runtime_loop_config,
    validate_runtime_loop_budget,
    validate_runtime_loop_config,
)
from objective_agent_runtime_step import (
    OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_ELIGIBLE,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION,
    make_objective_agent_runtime_step,
    make_runtime_step_boundary,
    make_runtime_step_ref,
)


# ============================================================
# PROJECT CRANKSHAFT V5.45.10
# LIVE PROVIDER LOOP PERMISSION GATE TESTS
# ============================================================


def test_v5_45_10_direct_budget_still_blocks_provider_calls() -> None:
    budget = make_runtime_loop_budget(provider_calls_allowed=True)

    blockers = validate_runtime_loop_budget(budget)

    assert "v5_26_1_loop_budget_may_not_allow_provider_calls" in blockers


def test_v5_45_10_loop_config_allows_provider_calls_only_with_live_gate() -> None:
    budget = make_runtime_loop_budget(provider_calls_allowed=True)

    config_without_gate = make_runtime_loop_config(
        loop_id="v5_45_10_without_gate",
        budget=budget,
        metadata={
            "v5_45_slice": "V5.45.10",
            "provider_calls_allowed": True,
            "live_handler_registry_active": False,
        },
    )

    blockers_without_gate = validate_runtime_loop_config(config_without_gate)

    assert "v5_26_1_loop_budget_may_not_allow_provider_calls" in blockers_without_gate
    assert "v5_26_1_loop_config_may_not_call_live_provider" in blockers_without_gate

    config_with_gate = make_runtime_loop_config(
        loop_id="v5_45_10_with_gate",
        budget=budget,
        metadata={
            "v5_45_slice": "V5.45.10",
            "provider_calls_allowed": True,
            "live_handler_registry_active": True,
        },
    )

    blockers_with_gate = validate_runtime_loop_config(config_with_gate)

    assert "v5_26_1_loop_budget_may_not_allow_provider_calls" not in blockers_with_gate
    assert "v5_26_1_loop_config_may_not_call_live_provider" not in blockers_with_gate
    assert blockers_with_gate == []


def test_v5_45_10_handler_live_provider_requires_step_boundary_permission() -> None:
    blocked_step = make_objective_agent_runtime_step(
        step_id="v5_45_10_blocked_live_provider_step",
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION,
        title="Route child question without provider boundary",
        rationale="Prove handler live provider calls remain gated.",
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
            )
        ],
        boundary=make_runtime_step_boundary(
            may_mutate_workflow=True,
            may_call_live_provider=False,
        ),
        eligible=True,
    )

    permitted_step = make_objective_agent_runtime_step(
        step_id="v5_45_10_permitted_live_provider_step",
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION,
        title="Route child question with provider boundary",
        rationale="Prove handler live provider calls can pass when step permits.",
        status=OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_ELIGIBLE,
        source_refs=blocked_step.source_refs,
        target_refs=blocked_step.target_refs,
        boundary=make_runtime_step_boundary(
            may_mutate_workflow=True,
            may_call_live_provider=True,
        ),
        eligible=True,
    )

    handler_result = make_runtime_step_handler_result(
        handler_id="v5_45_10_live_handler",
        succeeded=True,
        result_ref="live_objective_interpretation_result",
        result_summary="Live provider returned candidate material.",
        mutated_workflow=True,
        called_live_provider=True,
        metadata={
            "v5_45_slice": "V5.45.10",
            "provider_bridge_result": {"status": "success"},
        },
    )

    blocked_blockers = _validate_handler_result_against_boundaries(
        step=blocked_step,
        handler_result=handler_result,
    )
    permitted_blockers = _validate_handler_result_against_boundaries(
        step=permitted_step,
        handler_result=handler_result,
    )

    assert "handler_called_live_provider_without_step_permission" in blocked_blockers
    assert "handler_called_live_provider_without_step_permission" not in permitted_blockers
    assert permitted_blockers == []


def run_all_tests() -> None:
    test_v5_45_10_direct_budget_still_blocks_provider_calls()
    test_v5_45_10_loop_config_allows_provider_calls_only_with_live_gate()
    test_v5_45_10_handler_live_provider_requires_step_boundary_permission()


if __name__ == "__main__":
    run_all_tests()
    print("PASS: v5_45_10_live_provider_loop_permission_gate_tests")