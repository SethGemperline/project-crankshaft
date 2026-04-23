from dataclasses import dataclass


@dataclass(frozen=True)
class DemoNodeProfile:
    label: str
    role_type: str
    alignment: float
    coherence: float
    continuity: float
    repeated_yellow_count: int = 0
    critical_flags_count: int = 0


@dataclass(frozen=True)
class DemoConfig:
    root_objective: str
    triad_id: str
    triad_label: str
    node_a: DemoNodeProfile
    node_b: DemoNodeProfile
    node_c: DemoNodeProfile


DEMO_CONFIG = DemoConfig(
    root_objective="Demonstrate one simulated V1 triad microcycle.",
    triad_id="triad_001",
    triad_label="Worker Triad 1",
    node_a=DemoNodeProfile(
        label="Agent A",
        role_type="worker",
        alignment=0.90,
        coherence=0.88,
        continuity=0.86,
    ),
    node_b=DemoNodeProfile(
        label="Agent B",
        role_type="worker",
        alignment=0.68,
        coherence=0.64,
        continuity=0.67,
        repeated_yellow_count=1,
    ),
    node_c=DemoNodeProfile(
        label="Agent C",
        role_type="worker",
        alignment=0.58,
        coherence=0.61,
        continuity=0.57,
    ),
)