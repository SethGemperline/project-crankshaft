from __future__ import annotations

from typing import List

from judgment_local_structure import LocalStructureJudgmentObservation
from judgment_discrete_packet_temporal import (
    DiscretePacketTemporalJudgmentObservation,
    observe_discrete_packet_temporal_pair,
    observe_discrete_packet_temporal_sequence,
    observe_latest_discrete_packet_temporal_pair,
    format_discrete_packet_temporal_observation_for_operator,
    format_discrete_packet_temporal_observations_compact,
)
from judgment_history import (
    JudgmentHistory,
    format_judgment_history_summary_for_operator,
    format_recent_discrete_packet_temporal_judgment_history_for_operator,
)


# ============================================================
# PROJECT CRANKSHAFT V3.2
# DISCRETE PACKET TEMPORAL SMOKE TESTS
# ============================================================
#
# Purpose:
# - Prove completed V3.1 local-structure observations can be compared over time.
# - Prove V3.2 creates packet-to-packet temporal observations.
# - Prove JudgmentHistory stores V3.2 observations separately.
# - Prove duplicate protection works.
#
# Boundary:
# - These tests do not touch Completion.
# - These tests do not re-measure raw node reports.
# - These tests do not create overlapping triad runtime behavior.


# ============================================================
# FAKE LOCAL STRUCTURE PACKET BUILDER
# ============================================================

def make_local_packet(
    *,
    observation_id: str,
    cycle_id: str,
    triad_net_progress: float,
    internal_coherence: float,
    path_coherence: float,
    span_coherence: float,
    structural_bend: float,
    field_turn_alignment: float,
    structural_efficiency: float,
    dominant_switch_count: int,
    progress_flip: bool,
    dominant_sequence: str,
) -> LocalStructureJudgmentObservation:
    """
    Build a lightweight fake V3.1 local-structure packet.

    V3.2 should consume completed LocalStructureJudgmentObservation objects.
    It should not re-embed reports or rebuild local structure from raw text.
    """

    return LocalStructureJudgmentObservation(
        observation_id=observation_id,

        triad_ref="triad_v3_2_smoke",
        cycle_id=cycle_id,

        node_a_report_ref=f"{cycle_id}_report_a",
        node_b_report_ref=f"{cycle_id}_report_b",
        node_c_report_ref=f"{cycle_id}_report_c",

        node_a_role_name="Planner / Interpreter",
        node_b_role_name="Producer / Builder",
        node_c_role_name="Reviewer / Verifier",

        field_vector_a=[0.50, 0.45, 0.40],
        field_vector_b=[0.60, 0.55, 0.50],
        field_vector_c=[0.65, 0.58, 0.52],

        regional_a=0.50,
        regional_b=0.60,
        regional_c=0.50 + triad_net_progress,

        mean_align_a=0.45,
        mean_align_b=0.55,
        mean_align_c=0.60,

        peak_align_a=0.50,
        peak_align_b=0.60,
        peak_align_c=0.65,

        coherence_a_b=path_coherence,
        coherence_b_c=path_coherence,
        coherence_a_c=span_coherence,

        internal_coherence=internal_coherence,
        path_coherence=path_coherence,
        span_coherence=span_coherence,
        structural_bend=structural_bend,

        delta_a_b=[0.10, 0.10, 0.10],
        delta_b_c=[0.05, 0.03, 0.02],
        delta_net=[0.15, 0.13, 0.12],

        mag_a_b=0.17,
        mag_b_c=0.06,
        path_length=0.23,
        net_displacement=0.20,

        field_turn_alignment=field_turn_alignment,
        structural_efficiency=structural_efficiency,

        step_progress_a_b=0.10,
        step_progress_b_c=triad_net_progress - 0.10,
        triad_net_progress=triad_net_progress,

        progress_flip=progress_flip,
        positive_step_count=1 if triad_net_progress > 0 else 0,
        nonnegative_step_count=1 if triad_net_progress >= 0 else 0,
        progress_persistence=1.0 if triad_net_progress > 0 and not progress_flip else -1.0,

        dominant_field_a=dominant_sequence.split(" -> ")[0],
        dominant_field_b=dominant_sequence.split(" -> ")[1],
        dominant_field_c=dominant_sequence.split(" -> ")[2],
        dominant_switch_count=dominant_switch_count,
        dominant_sequence=dominant_sequence,

        warning_flags=[],
        explanation_summary=f"Fake local packet for {cycle_id}.",
    )


def build_fake_packets() -> List[LocalStructureJudgmentObservation]:
    return [
        make_local_packet(
            observation_id="local_packet_1",
            cycle_id="cycle_packet_1",
            triad_net_progress=0.20,
            internal_coherence=0.78,
            path_coherence=0.74,
            span_coherence=0.80,
            structural_bend=-0.06,
            field_turn_alignment=0.40,
            structural_efficiency=0.82,
            dominant_switch_count=0,
            progress_flip=False,
            dominant_sequence=(
                "Primary Objective -> Primary Objective -> Primary Objective"
            ),
        ),
        make_local_packet(
            observation_id="local_packet_2",
            cycle_id="cycle_packet_2",
            triad_net_progress=0.12,
            internal_coherence=0.70,
            path_coherence=0.66,
            span_coherence=0.72,
            structural_bend=-0.02,
            field_turn_alignment=0.10,
            structural_efficiency=0.72,
            dominant_switch_count=1,
            progress_flip=True,
            dominant_sequence=(
                "Primary Objective -> Operational Interpretation -> Primary Objective"
            ),
        ),
        make_local_packet(
            observation_id="local_packet_3",
            cycle_id="cycle_packet_3",
            triad_net_progress=-0.08,
            internal_coherence=0.58,
            path_coherence=0.54,
            span_coherence=0.62,
            structural_bend=0.08,
            field_turn_alignment=-0.35,
            structural_efficiency=0.50,
            dominant_switch_count=2,
            progress_flip=True,
            dominant_sequence=(
                "Operational Interpretation -> Success-Oriented Framing -> Primary Objective"
            ),
        ),
    ]


# ============================================================
# ASSERTION HELPERS
# ============================================================

def assert_temporal_observation_shape(
    observation: DiscretePacketTemporalJudgmentObservation,
    *,
    label: str,
) -> None:
    assert observation.observation_id, f"{label}: missing observation_id"
    assert observation.triad_ref == "triad_v3_2_smoke", (
        f"{label}: unexpected triad_ref={observation.triad_ref}"
    )

    assert observation.packet_a_cycle_id, f"{label}: missing packet_a_cycle_id"
    assert observation.packet_b_cycle_id, f"{label}: missing packet_b_cycle_id"
    assert observation.packet_a_cycle_id != observation.packet_b_cycle_id, (
        f"{label}: packet pair should compare two different cycles"
    )

    assert observation.packet_a_observation_ref, (
        f"{label}: missing packet_a_observation_ref"
    )
    assert observation.packet_b_observation_ref, (
        f"{label}: missing packet_b_observation_ref"
    )

    float_fields = [
        observation.packet_a_triad_net_progress,
        observation.packet_b_triad_net_progress,
        observation.delta_triad_net_progress,
        observation.packet_a_internal_coherence,
        observation.packet_b_internal_coherence,
        observation.delta_internal_coherence,
        observation.packet_a_path_coherence,
        observation.packet_b_path_coherence,
        observation.delta_path_coherence,
        observation.packet_a_span_coherence,
        observation.packet_b_span_coherence,
        observation.delta_span_coherence,
        observation.packet_a_structural_bend,
        observation.packet_b_structural_bend,
        observation.delta_structural_bend,
        observation.packet_a_field_turn_alignment,
        observation.packet_b_field_turn_alignment,
        observation.delta_field_turn_alignment,
        observation.packet_a_structural_efficiency,
        observation.packet_b_structural_efficiency,
        observation.delta_structural_efficiency,
    ]

    for value in float_fields:
        assert isinstance(value, float), f"{label}: expected float, got {type(value)}"

    bool_fields = [
        observation.packet_a_progress_flip,
        observation.packet_b_progress_flip,
        observation.progress_flip_persisted,
        observation.directional_consistency,
        observation.directional_flip,
        observation.dominant_sequence_changed,
    ]

    for value in bool_fields:
        assert isinstance(value, bool), f"{label}: expected bool, got {type(value)}"

    assert isinstance(observation.warning_flags, list), (
        f"{label}: warning_flags should be list"
    )
    assert observation.explanation_summary, f"{label}: missing explanation_summary"


# ============================================================
# TESTS
# ============================================================

def test_single_packet_temporal_pair() -> DiscretePacketTemporalJudgmentObservation:
    packets = build_fake_packets()

    observation = observe_discrete_packet_temporal_pair(
        packet_a=packets[0],
        packet_b=packets[1],
        temporal_index=1,
    )

    assert_temporal_observation_shape(
        observation,
        label="single_packet_temporal_pair",
    )

    assert observation.packet_a_cycle_id == "cycle_packet_1"
    assert observation.packet_b_cycle_id == "cycle_packet_2"
    assert abs(observation.delta_triad_net_progress - (-0.08)) < 0.000001
    assert observation.directional_flip is False
    assert observation.dominant_sequence_changed is True

    print("PASS: single_packet_temporal_pair")
    print(format_discrete_packet_temporal_observation_for_operator(observation))
    print()

    return observation


def test_directional_flip_pair() -> DiscretePacketTemporalJudgmentObservation:
    packets = build_fake_packets()

    observation = observe_discrete_packet_temporal_pair(
        packet_a=packets[1],
        packet_b=packets[2],
        temporal_index=2,
    )

    assert_temporal_observation_shape(
        observation,
        label="directional_flip_pair",
    )

    assert observation.packet_a_sign == 1
    assert observation.packet_b_sign == -1
    assert observation.directional_flip is True
    assert "packet_directional_flip" in observation.warning_flags
    assert "packet_progress_flip_persisted" in observation.warning_flags

    print("PASS: directional_flip_pair")
    print(format_discrete_packet_temporal_observation_for_operator(observation))
    print()

    return observation


def test_packet_temporal_sequence() -> List[DiscretePacketTemporalJudgmentObservation]:
    packets = build_fake_packets()

    observations = observe_discrete_packet_temporal_sequence(packets)

    assert len(observations) == 2
    assert observations[0].packet_a_cycle_id == "cycle_packet_1"
    assert observations[0].packet_b_cycle_id == "cycle_packet_2"
    assert observations[1].packet_a_cycle_id == "cycle_packet_2"
    assert observations[1].packet_b_cycle_id == "cycle_packet_3"

    for index, observation in enumerate(observations, start=1):
        assert_temporal_observation_shape(
            observation,
            label=f"packet_temporal_sequence_{index}",
        )

    print("PASS: packet_temporal_sequence")
    print(format_discrete_packet_temporal_observations_compact(observations))
    print()

    return observations


def test_latest_packet_temporal_pair() -> None:
    packets = build_fake_packets()

    observation = observe_latest_discrete_packet_temporal_pair(packets)

    assert observation is not None
    assert observation.packet_a_cycle_id == "cycle_packet_2"
    assert observation.packet_b_cycle_id == "cycle_packet_3"
    assert observation.temporal_index == 2

    print("PASS: latest_packet_temporal_pair")
    print(format_discrete_packet_temporal_observation_for_operator(observation))
    print()


def test_judgment_history_packet_temporal_storage(
    observations: List[DiscretePacketTemporalJudgmentObservation],
) -> None:
    history = JudgmentHistory()

    for observation in observations:
        was_added = history.add_discrete_packet_temporal_observation(observation)
        assert was_added, (
            "Expected first add to succeed for "
            f"{observation.packet_a_cycle_id}->{observation.packet_b_cycle_id}"
        )

    assert history.count_pairwise_observations() == 0
    assert history.count_local_structure_observations() == 0
    assert history.count_discrete_packet_temporal_observations() == len(observations)
    assert history.count_total_observations() == len(observations)

    latest = observations[-1]
    assert history.get_latest_discrete_packet_temporal_observation() is latest

    same_pair = history.get_discrete_packet_temporal_observations_for_packet_pair(
        packet_a_cycle_id=latest.packet_a_cycle_id,
        packet_b_cycle_id=latest.packet_b_cycle_id,
    )
    assert len(same_pair) == 1
    assert same_pair[0] is latest

    same_cycle = history.get_discrete_packet_temporal_observations_for_cycle(
        latest.packet_b_cycle_id
    )
    assert latest in same_cycle

    duplicate_added = history.add_discrete_packet_temporal_observation(latest)
    assert duplicate_added is False
    assert history.count_discrete_packet_temporal_observations() == len(observations)

    assert history.has_discrete_packet_temporal_observation_between(
        packet_a_cycle_id=latest.packet_a_cycle_id,
        packet_b_cycle_id=latest.packet_b_cycle_id,
    )

    print("PASS: JudgmentHistory discrete packet temporal storage + duplicate protection")
    print()
    print(format_judgment_history_summary_for_operator(history))
    print()
    print(format_recent_discrete_packet_temporal_judgment_history_for_operator(history))
    print()


def main() -> None:
    print("=" * 78)
    print("PROJECT CRANKSHAFT V3.2 DISCRETE PACKET TEMPORAL SMOKE TESTS")
    print("=" * 78)

    test_single_packet_temporal_pair()
    test_directional_flip_pair()
    sequence_observations = test_packet_temporal_sequence()
    test_latest_packet_temporal_pair()
    test_judgment_history_packet_temporal_storage(sequence_observations)

    print("=" * 78)
    print("ALL V3.2 DISCRETE PACKET TEMPORAL SMOKE TESTS PASSED")
    print("=" * 78)


if __name__ == "__main__":
    main()