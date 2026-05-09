from __future__ import annotations

import inspect
from types import SimpleNamespace

from ai_decomposition_adapter import OllamaAIDecompositionClient
from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V4.11.15
# LIVE PROVIDER MANUAL CALIBRATION TESTS
# ============================================================
#
# Purpose:
# - Prove the UI exposes a manual Ollama provider configuration path.
# - Prove the provider configuration uses the existing AI decomposition adapter.
# - Prove clearing the provider returns to visible deterministic fallback posture.
#
# Boundary:
# - No live Ollama call in smoke tests.
# - No proposal generation required.
# - No ParentOrchestrationUnit creation.
# - No RuntimeTask creation.
# - No ObjectiveTree or RuntimeTopology mutation.


def test_tools_menu_exposes_ai_decomposition_provider_controls() -> None:
    source = inspect.getsource(CrankshaftUIShell._build_menu_strip)

    assert 'label="Configure Ollama AI Decomposition Provider..."' in source
    assert 'label="Clear AI Decomposition Provider"' in source
    assert "open_ollama_ai_decomposition_provider_dialog" in source
    assert "clear_ai_decomposition_response_provider" in source

    print("PASS: tools_menu_exposes_ai_decomposition_provider_controls")
    print()


def test_ollama_provider_dialog_exists_and_preserves_boundaries() -> None:
    assert hasattr(
        CrankshaftUIShell,
        "open_ollama_ai_decomposition_provider_dialog",
    )

    source = inspect.getsource(
        CrankshaftUIShell.open_ollama_ai_decomposition_provider_dialog
    )

    assert "configure_ollama_ai_decomposition_provider" in source
    assert "File -> Propose Child Assignments" in source
    assert "Does not generate a proposal by itself." in source
    assert "Does not create parent assignments." in source
    assert "Does not create RuntimeTasks." in source
    assert "Does not mutate ObjectiveTree or RuntimeTopology." in source

    print("PASS: ollama_provider_dialog_exists_and_preserves_boundaries")
    print()


def test_configure_ollama_provider_uses_adapter_client() -> None:
    shell = SimpleNamespace(
        ai_decomposition_response_provider=None,
        drawer_lines=[],
        _append_drawer_line=lambda message: shell.drawer_lines.append(message),
    )

    CrankshaftUIShell.configure_ollama_ai_decomposition_provider(
        shell,
        model="test-model",
        base_url="http://127.0.0.1:11434",
        timeout_seconds=12,
    )

    assert isinstance(shell.ai_decomposition_response_provider, OllamaAIDecompositionClient)
    assert shell.ai_decomposition_response_provider.model == "test-model"
    assert shell.ai_decomposition_response_provider.base_url == "http://127.0.0.1:11434"
    assert shell.ai_decomposition_response_provider.timeout_seconds == 12
    assert shell.drawer_lines
    assert "Configured Ollama AI decomposition provider" in shell.drawer_lines[-1]

    print("PASS: configure_ollama_provider_uses_adapter_client")
    print()


def test_clear_provider_returns_to_visible_fallback_posture() -> None:
    shell = SimpleNamespace(
        ai_decomposition_response_provider=object(),
        latest_decomposition_proposal_source_message="",
        drawer_lines=[],
        _append_drawer_line=lambda message: shell.drawer_lines.append(message),
        refresh_views=lambda message: shell.drawer_lines.append(message),
    )

    CrankshaftUIShell.clear_ai_decomposition_response_provider(shell)

    assert shell.ai_decomposition_response_provider is None
    assert (
        shell.latest_decomposition_proposal_source_message
        == "No AI decomposition provider configured. Using deterministic fallback proposal."
    )
    assert any(
        "deterministic fallback will be used" in line
        for line in shell.drawer_lines
    )

    print("PASS: clear_provider_returns_to_visible_fallback_posture")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V4.11.15 LIVE PROVIDER MANUAL CALIBRATION TESTS")
    print("=" * 80)
    print()

    test_tools_menu_exposes_ai_decomposition_provider_controls()
    test_ollama_provider_dialog_exists_and_preserves_boundaries()
    test_configure_ollama_provider_uses_adapter_client()
    test_clear_provider_returns_to_visible_fallback_posture()

    print("=" * 80)
    print("ALL V4.11.15 LIVE PROVIDER MANUAL CALIBRATION TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()