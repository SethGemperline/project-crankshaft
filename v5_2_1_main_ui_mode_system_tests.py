from __future__ import annotations

import inspect
from types import SimpleNamespace

from ui_shell import (
    DEFAULT_UI_MODE,
    UI_MODE_DIAGNOSTICS,
    UI_MODE_OBJECTIVE_TREE,
    UI_MODE_RUNTIME_TRIAD,
    CrankshaftUIShell,
)


# ============================================================
# PROJECT CRANKSHAFT V5.2.1
# MAIN UI MODE SYSTEM TESTS
# ============================================================
#
# Purpose:
# - Prove top-level UI modes exist.
# - Prove ObjectiveTree Mode is default.
# - Prove Runtime/Triad and Diagnostics modes remain available.
# - Prove this is mode state/control only, not a layout rebuild or runtime change.
#
# Boundary:
# - No real tkinter window creation.
# - No ObjectiveTree mutation.
# - No RuntimeTopology mutation.
# - No RuntimeTask creation.
# - No execution.
# - No deletion of legacy controls.


class FakeVar:
    def __init__(self, value=""):
        self.value = value

    def set(self, value):
        self.value = value

    def get(self):
        return self.value


def make_shell_stub():
    shell = SimpleNamespace(
        current_ui_mode=DEFAULT_UI_MODE,
        ui_mode_var=FakeVar(),
        ui_mode_description_var=FakeVar(),
        status_var=FakeVar(),
        drawer_lines=[],
        objective_tree_main_view_text=None,
        objective_tree_selected_detail_text=None,
    )

    def _append_drawer_line(message):
        shell.drawer_lines.append(message)

    shell._append_drawer_line = _append_drawer_line

    return shell


def test_mode_constants_exist_and_objective_tree_is_default() -> None:
    assert UI_MODE_OBJECTIVE_TREE == "objective_tree"
    assert UI_MODE_RUNTIME_TRIAD == "runtime_triad"
    assert UI_MODE_DIAGNOSTICS == "diagnostics"
    assert DEFAULT_UI_MODE == UI_MODE_OBJECTIVE_TREE

    print("PASS: mode_constants_exist_and_objective_tree_is_default")
    print()


def test_build_ui_includes_mode_strip_between_runtime_and_main_body() -> None:
    build_ui_source = inspect.getsource(CrankshaftUIShell._build_ui)
    mode_strip_source = inspect.getsource(CrankshaftUIShell._build_mode_strip)

    assert "_build_mode_strip" in build_ui_source
    assert "_build_runtime_strip" in build_ui_source
    assert "_build_main_body" in build_ui_source

    assert "Main UI Mode" in mode_strip_source
    assert "ObjectiveTree Mode" in mode_strip_source
    assert "Runtime / Triad Mode" in mode_strip_source
    assert "Diagnostics Mode" in mode_strip_source
    assert "set_main_ui_mode" in mode_strip_source

    print("PASS: build_ui_includes_mode_strip_between_runtime_and_main_body")
    print()


def test_mode_normalization_and_labels_work() -> None:
    shell = make_shell_stub()

    assert (
        CrankshaftUIShell._normalize_main_ui_mode(shell, "objective tree")
        == UI_MODE_OBJECTIVE_TREE
    )
    assert (
        CrankshaftUIShell._normalize_main_ui_mode(shell, "runtime")
        == UI_MODE_RUNTIME_TRIAD
    )
    assert (
        CrankshaftUIShell._normalize_main_ui_mode(shell, "debug")
        == UI_MODE_DIAGNOSTICS
    )
    assert (
        CrankshaftUIShell._normalize_main_ui_mode(shell, "bad mode")
        == DEFAULT_UI_MODE
    )

    assert (
        CrankshaftUIShell._main_ui_mode_label(shell, UI_MODE_OBJECTIVE_TREE)
        == "ObjectiveTree Mode"
    )
    assert (
        CrankshaftUIShell._main_ui_mode_label(shell, UI_MODE_RUNTIME_TRIAD)
        == "Runtime / Triad Mode"
    )
    assert (
        CrankshaftUIShell._main_ui_mode_label(shell, UI_MODE_DIAGNOSTICS)
        == "Diagnostics Mode"
    )

    print("PASS: mode_normalization_and_labels_work")
    print()


def test_set_main_ui_mode_updates_state_labels_status_and_drawer() -> None:
    shell = make_shell_stub()

    result = CrankshaftUIShell.set_main_ui_mode(
        shell,
        UI_MODE_RUNTIME_TRIAD,
    )

    assert result == UI_MODE_RUNTIME_TRIAD
    assert shell.current_ui_mode == UI_MODE_RUNTIME_TRIAD
    assert shell.ui_mode_var.value == "Mode: Runtime / Triad Mode"
    assert "Legacy/runtime testing surface" in shell.ui_mode_description_var.value
    assert shell.status_var.value == "Main UI mode set to: Runtime / Triad Mode"
    assert shell.drawer_lines[-1] == "Main UI mode set to: Runtime / Triad Mode"

    result = CrankshaftUIShell.set_main_ui_mode(
        shell,
        UI_MODE_DIAGNOSTICS,
    )

    assert result == UI_MODE_DIAGNOSTICS
    assert shell.current_ui_mode == UI_MODE_DIAGNOSTICS
    assert shell.ui_mode_var.value == "Mode: Diagnostics Mode"
    assert "Developer/diagnostic surface" in shell.ui_mode_description_var.value

    print("PASS: set_main_ui_mode_updates_state_labels_status_and_drawer")
    print()


def test_mode_summary_is_operator_readable() -> None:
    shell = make_shell_stub()

    CrankshaftUIShell.set_main_ui_mode(shell, UI_MODE_OBJECTIVE_TREE)

    text = CrankshaftUIShell._format_main_ui_mode_summary(shell)

    assert "PROJECT CRANKSHAFT — MAIN UI MODE SYSTEM" in text
    assert "Current Mode: ObjectiveTree Mode" in text
    assert "Mode Key: objective_tree" in text
    assert "AVAILABLE MODES" in text
    assert "Runtime / Triad Mode" in text
    assert "Diagnostics Mode" in text
    assert "does not rebuild ObjectiveTree Mode layout yet" in text

    print("PASS: mode_summary_is_operator_readable")
    print()


def test_v5_2_1_preserves_mode_only_no_runtime_or_backend_boundary() -> None:
    methods = [
        CrankshaftUIShell._build_mode_strip,
        CrankshaftUIShell._normalize_main_ui_mode,
        CrankshaftUIShell._main_ui_mode_label,
        CrankshaftUIShell._main_ui_mode_description,
        CrankshaftUIShell._format_main_ui_mode_summary,
        CrankshaftUIShell._refresh_main_ui_mode_state,
        CrankshaftUIShell.set_main_ui_mode,
        CrankshaftUIShell.get_main_ui_mode,
    ]

    combined = "\n".join(inspect.getsource(method) for method in methods)

    forbidden_calls = [
        "create_parent_orchestration_unit",
        "add_child_work_assignment",
        "approve_decomposition_proposal_into_parent_assignments",
        "create_runtime_task",
        "execute_runtime_task_with_microcycle",
        "build_runtime_topology_from_cycle",
        "apply_objective_tree_preview_to_tree",
        "link_parent_orchestration_to_objective_tree",
        ".add_child_node(",
        ".add_root_node(",
        "run_full_cycle(",
        "run_active_scoped_runtime_task(",
    ]

    for forbidden in forbidden_calls:
        assert forbidden not in combined, (
            f"V5.2.1 mode system should not call backend/runtime logic: {forbidden}"
        )

    print("PASS: v5_2_1_preserves_mode_only_no_runtime_or_backend_boundary")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V5.2.1 MAIN UI MODE SYSTEM TESTS")
    print("=" * 80)
    print()

    test_mode_constants_exist_and_objective_tree_is_default()
    test_build_ui_includes_mode_strip_between_runtime_and_main_body()
    test_mode_normalization_and_labels_work()
    test_set_main_ui_mode_updates_state_labels_status_and_drawer()
    test_mode_summary_is_operator_readable()
    test_v5_2_1_preserves_mode_only_no_runtime_or_backend_boundary()

    print("=" * 80)
    print("ALL V5.2.1 MAIN UI MODE SYSTEM TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()