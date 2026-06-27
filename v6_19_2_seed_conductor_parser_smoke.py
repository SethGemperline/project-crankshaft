from crankshaft_ui import _parse_seed_conductor_output


def test_v6_19_seed_conductor_parser_extracts_valid_output():
    raw_output = """
SEED_GROWTH:
BRANCH: NARRATIVE_STRUCTURE
CHILD: Act One Setup
PURPOSE: Define the opening act beats and inciting incident.
CHILD: Act Two Escalation
PURPOSE: Map the rising conflict and midpoint reversal.
"""

    result = _parse_seed_conductor_output(
        raw_output,
        story_outline_child_labels=[
            "NARRATIVE_STRUCTURE",
            "CHARACTER_DEVELOPMENT",
        ],
    )

    assert result["succeeded"] is True
    assert result["blocking_flags"] == []
    assert result["target_branch"] == "NARRATIVE_STRUCTURE"
    assert result["child_count"] == 2
    assert result["proposed_children"][0]["label"] == "ACT_ONE_SETUP"
    assert result["proposed_children"][0]["purpose"] == (
        "Define the opening act beats and inciting incident."
    )
    assert result["proposed_children"][1]["label"] == "ACT_TWO_ESCALATION"


def test_v6_19_seed_conductor_parser_blocks_missing_branch():
    raw_output = """
SEED_GROWTH:
CHILD: Act One Setup
PURPOSE: Define the opening act beats and inciting incident.
"""

    result = _parse_seed_conductor_output(
        raw_output,
        story_outline_child_labels=[
            "NARRATIVE_STRUCTURE",
            "CHARACTER_DEVELOPMENT",
        ],
    )

    assert result["succeeded"] is False
    assert "v6_19_missing_target_branch" in result["blocking_flags"]
    assert result["proposed_children"] == []


def test_v6_19_seed_conductor_parser_blocks_degenerate_child_label():
    raw_output = """
SEED_GROWTH:
BRANCH: NARRATIVE_STRUCTURE
CHILD: None
PURPOSE: This should be rejected.
"""

    result = _parse_seed_conductor_output(
        raw_output,
        story_outline_child_labels=[
            "NARRATIVE_STRUCTURE",
            "CHARACTER_DEVELOPMENT",
        ],
    )

    assert result["succeeded"] is False
    assert "v6_19_degenerate_child_label" in result["blocking_flags"]
    assert result["proposed_children"] == []


def test_v6_19_seed_conductor_parser_blocks_unknown_target_branch():
    raw_output = """
SEED_GROWTH:
BRANCH: UNKNOWN_BRANCH
CHILD: Act One Setup
PURPOSE: Define the opening act beats and inciting incident.
"""

    result = _parse_seed_conductor_output(
        raw_output,
        story_outline_child_labels=[
            "NARRATIVE_STRUCTURE",
            "CHARACTER_DEVELOPMENT",
        ],
    )

    assert result["succeeded"] is False
    assert "v6_19_unknown_target_branch" in result["blocking_flags"]
    assert result["proposed_children"] == []


if __name__ == "__main__":
    test_v6_19_seed_conductor_parser_extracts_valid_output()
    print("PASS: test_v6_19_seed_conductor_parser_extracts_valid_output")

    test_v6_19_seed_conductor_parser_blocks_missing_branch()
    print("PASS: test_v6_19_seed_conductor_parser_blocks_missing_branch")

    test_v6_19_seed_conductor_parser_blocks_degenerate_child_label()
    print("PASS: test_v6_19_seed_conductor_parser_blocks_degenerate_child_label")

    test_v6_19_seed_conductor_parser_blocks_unknown_target_branch()
    print("PASS: test_v6_19_seed_conductor_parser_blocks_unknown_target_branch")