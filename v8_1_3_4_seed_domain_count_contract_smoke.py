from __future__ import annotations

import inspect

from crankshaft_ui import (
    CrankshaftMainWindow,
    _parse_seed_decomposition,
)


def test_seed_decomposition_parser_preserves_three_domains() -> None:
    domains = _parse_seed_decomposition(
        """
SEED_DECOMPOSITION:
DOMAIN: Character Arc
PURPOSE: Track the protagonist's emotional change.
DOMAIN: Magical School Setting
PURPOSE: Establish the school and its rules.
DOMAIN: Historical Mystery
PURPOSE: Build the hidden secret tied to the school's past.
        """
    )

    assert len(domains) == 3
    assert [domain["label"] for domain in domains] == [
        "Character Arc",
        "Magical School Setting",
        "Historical Mystery",
    ]


def test_seed_decomposition_parser_preserves_five_domains_for_upper_bound() -> None:
    domains = _parse_seed_decomposition(
        """
SEED_DECOMPOSITION:
DOMAIN: Character Arc
PURPOSE: Track the protagonist's emotional change.
DOMAIN: Magical School Setting
PURPOSE: Establish the school and its rules.
DOMAIN: Historical Mystery
PURPOSE: Build the hidden secret tied to the school's past.
DOMAIN: Magic System
PURPOSE: Define the logic of magic.
DOMAIN: Conflict Structure
PURPOSE: Define the major conflict pressure.
        """
    )

    assert len(domains) == 5


def test_seed_decomposition_runtime_count_contract_is_three_to_five() -> None:
    source = inspect.getsource(
        CrankshaftMainWindow._run_seed_decomposition_provider_call
    )

    assert "len(domains) < 3" in source
    assert "v6_17_seed_domain_count_below_3" in source
    assert "len(domains) > 5" in source
    assert "v6_17_seed_domain_count_above_5" in source
    assert "v6_17_seed_domain_count_below_2" not in source
    assert "v6_17_seed_domain_count_above_3" not in source


def run_all() -> None:
    test_seed_decomposition_parser_preserves_three_domains()
    test_seed_decomposition_parser_preserves_five_domains_for_upper_bound()
    test_seed_decomposition_runtime_count_contract_is_three_to_five()

    print("PASS: v8_1_3_4_seed_domain_count_contract_smoke")


if __name__ == "__main__":
    run_all()