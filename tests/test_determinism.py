from src.match import build_report, load_inputs, prepare_all
from tests.helpers import ACCOUNTS_CSV, CONTACTS_JSON, WEBSITE_CSV


def report_csv():
    inputs = load_inputs(WEBSITE_CSV, ACCOUNTS_CSV, CONTACTS_JSON)
    return build_report(*prepare_all(*inputs), overrides={}).to_csv(index=False)


def test_two_runs_give_identical_output():
    assert report_csv() == report_csv()
