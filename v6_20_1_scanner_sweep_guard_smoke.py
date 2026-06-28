from dataclasses import dataclass, field

from objective_agent_runtime_scanner import _scan_organic_growth_route_candidate


@dataclass
class MockWorkflow:
    source_node_id: str = "story_outline"
    source_node_label: str = "Story Outline"
    parent_source_node_id: str = "seed"
    parent_source_node_label: str = "Seed"
    workflow_id: str = "workflow_story_outline"
    status: str = "bootstrapped"
    ready_to_answer_uphill: bool = True
    accepted_proposal_text: str = ""
    parent_question_text: str = "Route the next sequential spread target."


@dataclass
class MockNode:
    objective_node_id: str
    label: str
    description: str = ""
    parent_objective_node_id: str = ""
    child_objective_node_ids: list[str] = field(default_factory=list)
    metadata: dict = field(default_factory=dict)
    depth: int = 1


@dataclass
class MockTree:
    nodes_by_id: dict


def _make_tree() -> MockTree:
    story_outline = MockNode(
        objective_node_id="story_outline",
        label="Story Outline",
        description="Write a complete novel outline.",
        parent_objective_node_id="seed",
        child_objective_node_ids=[],
        metadata={
            "organic_growth_enabled": True,
        },
        depth=1,
    )

    return MockTree(
        nodes_by_id={
            "story_outline": story_outline,
        }
    )


def _scan(
    *,
    spread_routing_mode: str,
    spread_cycle_complete: bool,
    warning_flags: list[str],
):
    return _scan_organic_growth_route_candidate(
        scan_id="scan",
        workflow=MockWorkflow(),
        child_question_plan=None,
        child_route_execution_result=None,
        live_candidate_material_by_decision_point={
            "prior_synthesis": {
                "parsed_text": "Prior synthesis with enough pressure. " * 20,
            },
        },
        objective_tree=_make_tree(),
        spread_routing_mode=spread_routing_mode,
        spread_target_children=["A", "B", "C"],
        spread_completed_children=["A"],
        spread_cycle_complete=spread_cycle_complete,
        latest_child_result_text="",
        compound_artifact_consumption_result=None,
        child_contribution_index=[],
        warning_flags=warning_flags,
    )


def test_v6_20_pulse_to_root_deferred_during_incomplete_sequential_sweep():
    warning_flags: list[str] = []

    step = _scan(
        spread_routing_mode="sequential",
        spread_cycle_complete=False,
        warning_flags=warning_flags,
    )

    assert step is not None
    assert step.step_type == "route_child_question"
    assert "v6_20_pulse_to_root_deferred_sweep_in_progress" in warning_flags
    assert "v6_7_organic_route_blocked_pending_uphill_pulse" not in warning_flags
    assert step.metadata["v6_20_sequential_sweep_in_progress"] is True
    assert step.metadata["v6_20_next_pending_spread_child"] == "B"


def test_v6_20_pulse_to_root_still_blocks_after_sweep_complete():
    warning_flags: list[str] = []

    step = _scan(
        spread_routing_mode="sequential",
        spread_cycle_complete=True,
        warning_flags=warning_flags,
    )

    assert step is None
    assert "v6_7_organic_route_blocked_pending_uphill_pulse" in warning_flags
    assert "v6_20_pulse_to_root_deferred_sweep_in_progress" not in warning_flags


def test_v6_20_pulse_to_root_still_blocks_outside_sequential_sweep():
    warning_flags: list[str] = []

    step = _scan(
        spread_routing_mode="",
        spread_cycle_complete=False,
        warning_flags=warning_flags,
    )

    assert step is None
    assert "v6_7_organic_route_blocked_pending_uphill_pulse" in warning_flags
    assert "v6_20_pulse_to_root_deferred_sweep_in_progress" not in warning_flags


if __name__ == "__main__":
    test_v6_20_pulse_to_root_deferred_during_incomplete_sequential_sweep()
    print(
        "PASS: "
        "test_v6_20_pulse_to_root_deferred_during_incomplete_sequential_sweep"
    )

    test_v6_20_pulse_to_root_still_blocks_after_sweep_complete()
    print("PASS: test_v6_20_pulse_to_root_still_blocks_after_sweep_complete")

    test_v6_20_pulse_to_root_still_blocks_outside_sequential_sweep()
    print("PASS: test_v6_20_pulse_to_root_still_blocks_outside_sequential_sweep")