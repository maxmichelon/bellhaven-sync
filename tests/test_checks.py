import pandas as pd

from src.checks import run_checks
from src.match import BELLHAVEN_PARENT_ID, BELLHAVEN_PARENT_NAME
from tests.helpers import edit, saved_accounts

MARIETTA = "001A34WFSUYHCRBLFT"  # 'Bellhaven of Marietta', under Cedar Trail
NEW_ID = "001NEWMARIETTA0001"


def failing_ids(results, check_prefix):
    return {fid for name, fails in results if name.startswith(check_prefix) for fid, _ in fails}


def test_chow_old_account_and_its_new_account_raise_no_c1_or_c2():
    old = next(r for r in saved_accounts() if r["account_id"] == MARIETTA)
    new = {**old, "account_id": NEW_ID, "parent_id": BELLHAVEN_PARENT_ID, "parent_name": BELLHAVEN_PARENT_NAME,
           "lifetime_revenue": None, "outstanding_ar": None, "chow_current_account": "", "note": ""}
    records = edit(saved_accounts(), MARIETTA, chow_current_account=NEW_ID) + [new]

    before = run_checks(pd.DataFrame(saved_accounts()), overrides={})
    assert MARIETTA in failing_ids(before, "C2")  # the problem exists before the CHOW

    after = run_checks(pd.DataFrame(records), overrides={})
    involved = {MARIETTA, NEW_ID}
    assert not failing_ids(after, "C1") & involved   # same address, but the old one is historical
    assert not failing_ids(after, "C2") & involved   # Bellhaven name under Cedar Trail, but historical
    assert not failing_ids(after, "C8") & involved   # and the CHOW link itself is valid
