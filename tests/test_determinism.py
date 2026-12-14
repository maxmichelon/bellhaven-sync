from src.match import build_report


def test_two_runs_give_identical_output():
    first = build_report().to_csv(index=False)
    second = build_report().to_csv(index=False)
    assert first == second
