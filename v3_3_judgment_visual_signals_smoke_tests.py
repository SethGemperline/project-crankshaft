from __future__ import annotations

from dataclasses import dataclass, field
from typing import List

from judgment_visual_signals import (
    SEVERITY_ALERT,
    SEVERITY_CAUTION,
    SEVERITY_CLEAR,
    JudgmentVisualSignal,
    build_node_judgment_visual_signal,
    build_node_judgment_visual_signals,
    build_triad_judgment_visual_signal,
    format_judgment_visual_signal,
    format_judgment_visual_signals_compact,
)


# ============================================================
# PROJECT CRANKSHAFT V3.3
# JUDGMENT VISUAL SIGNAL SMOKE TESTS
# ============================================================
#
# Purpose:
# - Prove raw Judgment warnings can map into simple visual severity.
# - Prove triad-level visual signal works.
# - Prove node-level visual signal works.
# - Prove CLEAR / CAUTION / ALERT cases are reachable.
#
# Boundary:
# - These tests do not touch Completion.
# - These tests do not change runtime state.
# - These tests do not reroute agents.
# - These tests do not rewrite objectives.
# - These tests are display-signal only.


# ============================================================
# FAKE OBSERVATION OBJECTS
# ============================================================

@dataclass
class FakePairwiseObservation:
    source_node_ref: str
    target_node_ref: str
    regional_progress: float = 0.0
    local_coherence: float = 0.75
    field_motion_mag: float = 0.10
    warning_flags: List[str] = field(default_factory=list)


@dataclass
class FakeLocalStructureObservation:
    cycle_id: str
    triad_net_progress: float = 0.0
    field_turn_alignment: float = 0.0
    structural_efficiency: float = 0.75
    warning_flags: List[str] = field(default_factory=list)


@dataclass
class FakePacketTemporalObservation:
    packet_a_cycle_id: str
    packet_b_cycle_id: str
    warning_flags: List[str] = field(default_factory=list)


class FakeJudgmentHistory:
    def __init__(
        self,
        *,
        pairwise_observations=None,
        local_structure_observations=None,
        discrete_packet_temporal_observations=None,
    ):
        self.pairwise_observations = pairwise_observations or []
        self.local_structure_observations = local_structure_observations or []
        self.discrete_packet_temporal_observations = (
            discrete_packet_temporal_observations or []
        )

    def get_recent_pairwise_observations(self, limit: int = 10):
        return self.pairwise_observations[-limit:]

    def get_recent_local_structure_observations(self, limit: int = 10):
        return self.local_structure_observations[-limit:]

    def get_recent_discrete_packet_temporal_observations(self, limit: int = 10):
        return self.discrete_packet_temporal_observations[-limit:]


# ============================================================
# TEST CASE BUILDERS
# ============================================================

def build_clear_history() -> FakeJudgmentHistory:
    return FakeJudgmentHistory(
        pairwise_observations=[
            FakePairwiseObservation(
                source_node_ref="node_a",
                target_node_ref="node_b",
                warning_flags=[],
            )
        ],
        local_structure_observations=[
            FakeLocalStructureObservation(
                cycle_id="cycle_clear",
                warning_flags=[],
            )
        ],
        discrete_packet_temporal_observations=[],
    )


def build_caution_history() -> FakeJudgmentHistory:
    return FakeJudgmentHistory(
        pairwise_observations=[
            FakePairwiseObservation(
                source_node_ref="node_a",
                target_node_ref="node_b",
                regional_progress=-0.05,
                field_motion_mag=0.30,
                warning_flags=[
                    "negative_regional_progress",
                    "dominant_field_shift",
                ],
            )
        ],
        local_structure_observations=[
            FakeLocalStructureObservation(
                cycle_id="cycle_caution",
                triad_net_progress=-0.04,
                field_turn_alignment=-0.50,
                structural_efficiency=0.30,
                warning_flags=[
                    "negative_triad_net_progress",
                    "field_turn_reversal",
                    "low_structural_efficiency",
                ],
            )
        ],
        discrete_packet_temporal_observations=[],
    )


def build_alert_history() -> FakeJudgmentHistory:
    return FakeJudgmentHistory(
        pairwise_observations=[
            FakePairwiseObservation(
                source_node_ref="node_a",
                target_node_ref="node_b",
                warning_flags=[
                    "negative_regional_progress",
                    "dominant_field_shift",
                ],
            ),
            FakePairwiseObservation(
                source_node_ref="node_b",
                target_node_ref="node_c",
                warning_flags=[
                    "high_field_motion",
                    "negative_regional_progress",
                ],
            ),
        ],
        local_structure_observations=[
            FakeLocalStructureObservation(
                cycle_id="cycle_alert",
                warning_flags=[
                    "possible_fragmented_triad",
                    "field_turn_reversal",
                ],
            )
        ],
        discrete_packet_temporal_observations=[
            FakePacketTemporalObservation(
                packet_a_cycle_id="cycle_1",
                packet_b_cycle_id="cycle_2",
                warning_flags=[
                    "packet_directional_flip",
                    "packet_turn_degradation",
                ],
            )
        ],
    )


# ============================================================
# ASSERTION HELPERS
# ============================================================

def assert_signal_shape(
    signal: JudgmentVisualSignal,
    *,
    label: str,
) -> None:
    assert signal.target_ref, f"{label}: missing target_ref"
    assert signal.target_type, f"{label}: missing target_type"
    assert signal.severity, f"{label}: missing severity"
    assert isinstance(signal.severity_rank, int), f"{label}: severity_rank not int"
    assert signal.color_token, f"{label}: missing color_token"
    assert signal.display_label, f"{label}: missing display_label"
    assert isinstance(signal.warning_count, int), f"{label}: warning_count not int"
    assert isinstance(signal.recent_observation_count, int), (
        f"{label}: recent_observation_count not int"
    )
    assert isinstance(signal.source_counts, dict), f"{label}: source_counts not dict"
    assert isinstance(signal.reasons, list), f"{label}: reasons not list"


# ============================================================
# TESTS
# ============================================================

def test_clear_triad_signal() -> None:
    history = build_clear_history()

    signal = build_triad_judgment_visual_signal(
        history=history,
        triad_ref="triad_clear",
    )

    assert_signal_shape(signal, label="clear_triad_signal")
    assert signal.severity == SEVERITY_CLEAR
    assert signal.warning_count == 0

    print("PASS: clear_triad_signal")
    print(format_judgment_visual_signal(signal))
    print()


def test_caution_triad_signal() -> None:
    history = build_caution_history()

    signal = build_triad_judgment_visual_signal(
        history=history,
        triad_ref="triad_caution",
    )

    assert_signal_shape(signal, label="caution_triad_signal")
    assert signal.severity == SEVERITY_CAUTION
    assert signal.warning_count >= 5

    print("PASS: caution_triad_signal")
    print(format_judgment_visual_signal(signal))
    print()


def test_alert_triad_signal() -> None:
    history = build_alert_history()

    signal = build_triad_judgment_visual_signal(
        history=history,
        triad_ref="triad_alert",
    )

    assert_signal_shape(signal, label="alert_triad_signal")
    assert signal.severity == SEVERITY_ALERT
    assert signal.warning_count >= 1

    print("PASS: alert_triad_signal")
    print(format_judgment_visual_signal(signal))
    print()


def test_node_signal() -> None:
    history = build_alert_history()

    signal = build_node_judgment_visual_signal(
        history=history,
        node_ref="node_b",
    )

    assert_signal_shape(signal, label="node_signal")
    assert signal.target_type == "node"
    assert signal.target_ref == "node_b"
    assert signal.warning_count >= 1

    print("PASS: node_signal")
    print(format_judgment_visual_signal(signal))
    print()


def test_multiple_node_signals() -> None:
    history = build_alert_history()

    signals_by_node = build_node_judgment_visual_signals(
        history=history,
        node_refs=["node_a", "node_b", "node_c"],
    )

    assert set(signals_by_node.keys()) == {"node_a", "node_b", "node_c"}

    signals = list(signals_by_node.values())

    for signal in signals:
        assert_signal_shape(signal, label=f"node_signal_{signal.target_ref}")

    print("PASS: multiple_node_signals")
    print(format_judgment_visual_signals_compact(signals))
    print()


def main() -> None:
    print("=" * 72)
    print("PROJECT CRANKSHAFT V3.3 JUDGMENT VISUAL SIGNAL SMOKE TESTS")
    print("=" * 72)

    test_clear_triad_signal()
    test_caution_triad_signal()
    test_alert_triad_signal()
    test_node_signal()
    test_multiple_node_signals()

    print("=" * 72)
    print("ALL V3.3 JUDGMENT VISUAL SIGNAL SMOKE TESTS PASSED")
    print("=" * 72)


if __name__ == "__main__":
    main()