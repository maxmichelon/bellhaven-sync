from src.match import build_report_from_disk


def test_two_runs_give_identical_output():
    first = build_report_from_disk().to_csv(index=False)
    second = build_report_from_disk().to_csv(index=False)
    assert first == second
