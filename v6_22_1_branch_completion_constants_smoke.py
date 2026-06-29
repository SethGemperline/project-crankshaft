from objective_tree import (
    BRANCH_COMPLETION_STATE_ACTIVE,
    BRANCH_COMPLETION_STATE_CONTRIBUTED,
    BRANCH_COMPLETION_STATE_KEY,
    BRANCH_COMPLETION_STATE_SEEDED,
)


def test_v6_22_branch_completion_constants_are_importable():
    assert BRANCH_COMPLETION_STATE_SEEDED == "seeded"
    assert BRANCH_COMPLETION_STATE_ACTIVE == "active"
    assert BRANCH_COMPLETION_STATE_CONTRIBUTED == "contributed"
    assert BRANCH_COMPLETION_STATE_KEY == "v6_22_branch_completion_state"


def test_v6_22_branch_completion_state_values_are_distinct():
    state_values = {
        BRANCH_COMPLETION_STATE_SEEDED,
        BRANCH_COMPLETION_STATE_ACTIVE,
        BRANCH_COMPLETION_STATE_CONTRIBUTED,
    }

    assert len(state_values) == 3


if __name__ == "__main__":
    test_v6_22_branch_completion_constants_are_importable()
    print("PASS: test_v6_22_branch_completion_constants_are_importable")

    test_v6_22_branch_completion_state_values_are_distinct()
    print("PASS: test_v6_22_branch_completion_state_values_are_distinct")