from __future__ import annotations

import inspect

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.15.17
# FUTURE RUNTIME PLACEHOLDER VISUAL POLISH TESTS
# ============================================================
#
# Purpose:
# - Polish the Future Automated Runtime System placeholder.
# - Make the future play/pause/maintenance intent clearer.
# - Preserve the current Objective Agent Map as the actual production surface.
#
# Boundary:
# - UI text/layout polish only.
# - No ObjectiveTree mutation.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No execution.
# - No real automation loop implementation.


def test_v5_15_17_runtime_placeholder_polish_exists() -> None:
    source = inspect.getsource(CrankshaftUIShell._build_runtime_strip)

    assert "V5.15.17 Future Automated Runtime System visual polish" in source
    assert "Future Automated Runtime System" in source
    assert "Planned: Play / Pause / Maintenance" in source
    assert "latest_v5_15_17_runtime_placeholder_polish_message" in source

    print("PASS: v5_15_17_runtime_placeholder_polish_exists")
    print()


def test_v5_15_17_runtime_placeholder_names_future_dependencies() -> None:
    source = inspect.getsource(CrankshaftUIShell._build_runtime_strip)

    assert "synthesis" in source
    assert "decomposition" in source
    assert "leaf tasks" in source
    assert "node-agent orchestration" in source

    print("PASS: v5_15_17_runtime_placeholder_names_future_dependencies")
    print()


def test_v5_15_17_runtime_placeholder_preserves_execution_boundaries() -> None:
    source = inspect.getsource(CrankshaftUIShell._build_runtime_strip)

    forbidden = [
        "self.run_full_cycle",
        "self.request_maintenance",
        "self.resume_system",
        "self.step_once",
        "create_runtime_task",
        "execute_runtime_task",
        "build_runtime_topology_from_cycle",
        "create_leaf_task",
        "spawn_leaf",
        "LeafTask(",
        "execute_leaf",
    ]

    for text in forbidden:
        assert text not in source, text

    print("PASS: v5_15_17_runtime_placeholder_preserves_execution_boundaries")
    print()


if __name__ == "__main__":
    test_v5_15_17_runtime_placeholder_polish_exists()
    test_v5_15_17_runtime_placeholder_names_future_dependencies()
    test_v5_15_17_runtime_placeholder_preserves_execution_boundaries()

    print("ALL V5.15.17 FUTURE RUNTIME PLACEHOLDER VISUAL POLISH TESTS PASSED")