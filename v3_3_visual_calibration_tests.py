from __future__ import annotations

from dataclasses import dataclass, field
from typing import List

from judgment_visual_signals import (
    SEVERITY_ALERT,
    SEVERITY_CAUTION,
    SEVERITY_WATCH,
    build_triad_judgment_visual_signal,
    format_judgment_visual_signal,
)


@dataclass
class FakeObservation:
    warning_flags: List[str] = field(default_factory=list)


@dataclass
class FakeLocalObservation:
    cycle_id: str = "cycle_fake"
    triad_net_progress: float = 0.0
    field_turn_alignment: float = 0.0
    structural_efficiency: float = 0.75
    warning_flags: List[str] = field(default_factory=list)


@dataclass
class FakePacketObservation:
    packet_a_cycle_id: str = "cycle_a"
    packet_b_cycle_id: str = "cycle_b"
    warning_flags: List[str] = field(default_factory=list)


class FakeJudgmentHistory:
    def __init__(
        self,
        *,
        pairwise=None,
        local=None,
        packet=None,
    ):
        self.pairwise = pairwise or []
        self.local = local or []
        self.packet = packet or []

    def get_recent_pairwise_observations(self, limit: int = 10):
        return self.pairwise[-limit:]

    def get_recent_local_structure_observations(self, limit: int = 10):
        return self.local[-limit:]

    def get_recent_discrete_packet_temporal_observations(self, limit: int = 10):
        return self.packet[-limit:]


def test_high_warning_load_stays_caution() -> None:
    """
    Many caution warnings should not automatically become ALERT.
    """

    history = FakeJudgmentHistory(
        pairwise=[
            FakeObservation(
                warning_flags=[
                    "negative_regional_progress",
                    "dominant_field_shift",
                    "high_field_motion",
                    "low_continuity",
                    "possible_drift",
                    "negative_regional_progress",
                ]
            )
        ],
        local=[
            FakeLocalObservation(
                warning_flags=[
                    "field_turn_reversal",
                    "low_structural_efficiency",
                    "progress_flip_detected",
                    "dominant_field_instability",
                ]
            )
        ],
        packet=[
            FakePacketObservation(
                warning_flags=[
                    "packet_internal_coherence_drop",
                    "packet_span_coherence_drop",
                    "packet_efficiency_drop",
                    "packet_progress_flip_persisted",
                ]
            )
        ],
    )

    signal = build_triad_judgment_visual_signal(
        history=history,
        triad_ref="triad_high_warning_load",
    )

    assert signal.warning_count >= 10
    assert signal.severity == SEVERITY_CAUTION, (
        f"Expected high warning load to be CAUTION, got {signal.severity}"
    )

    print("PASS: high_warning_load_stays_caution")
    print(format_judgment_visual_signal(signal))
    print()


def test_fragmented_triad_becomes_alert() -> None:
    """
    Hard fragmentation should still become ALERT.
    """

    history = FakeJudgmentHistory(
        local=[
            FakeLocalObservation(
                warning_flags=[
                    "possible_fragmented_triad",
                ]
            )
        ],
    )

    signal = build_triad_judgment_visual_signal(
        history=history,
        triad_ref="triad_fragmented",
    )

    assert signal.severity == SEVERITY_ALERT, (
        f"Expected fragmented triad to be ALERT, got {signal.severity}"
    )

    print("PASS: fragmented_triad_becomes_alert")
    print(format_judgment_visual_signal(signal))
    print()


def test_packet_directional_flip_is_caution_not_alert() -> None:
    """
    A packet directional flip is important, but not automatically red.

    It may represent bad drift, but it may also represent recovery or role-driven
    reversal. Later role-aware interpretation can make this smarter.
    """

    history = FakeJudgmentHistory(
        packet=[
            FakePacketObservation(
                warning_flags=[
                    "packet_directional_flip",
                ]
            )
        ],
    )

    signal = build_triad_judgment_visual_signal(
        history=history,
        triad_ref="triad_packet_flip",
    )

    assert signal.severity == SEVERITY_CAUTION, (
        f"Expected packet directional flip to be CAUTION, got {signal.severity}"
    )

    print("PASS: packet_directional_flip_is_caution_not_alert")
    print(format_judgment_visual_signal(signal))
    print()


def test_unknown_warning_is_watch() -> None:
    """
    Unknown warning flags should be visible but not dramatic.
    """

    history = FakeJudgmentHistory(
        pairwise=[
            FakeObservation(
                warning_flags=[
                    "new_unknown_future_warning",
                ]
            )
        ],
    )

    signal = build_triad_judgment_visual_signal(
        history=history,
        triad_ref="triad_unknown_warning",
    )

    assert signal.severity == SEVERITY_WATCH, (
        f"Expected unknown warning to be WATCH, got {signal.severity}"
    )

    print("PASS: unknown_warning_is_watch")
    print(format_judgment_visual_signal(signal))
    print()


def main() -> None:
    print("=" * 72)
    print("PROJECT CRANKSHAFT V3.3 VISUAL CALIBRATION TESTS")
    print("=" * 72)

    test_high_warning_load_stays_caution()
    test_fragmented_triad_becomes_alert()
    test_packet_directional_flip_is_caution_not_alert()
    test_unknown_warning_is_watch()

    print("=" * 72)
    print("ALL V3.3 VISUAL CALIBRATION TESTS PASSED")
    print("=" * 72)


if __name__ == "__main__":
    main()