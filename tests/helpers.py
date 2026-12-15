"""Shared test helpers: a fake in-memory CRM client and a one-call proposal builder. No network."""
import json
from pathlib import Path

import pandas as pd

from src.match import build_report, prepare_all
from src.proposals import build_proposals

# Frozen copies of the Phase 0 pull (commit adb4c98), so tests don't change when the live pipeline
# refreshes data/. To refresh them on purpose, copy new files in and update the tests that break.
FIXTURES = Path(__file__).parent / "fixtures"
WEBSITE_CSV = FIXTURES / "website_locations.csv"
ACCOUNTS_CSV = FIXTURES / "accounts.csv"
CONTACTS_JSON = FIXTURES / "contacts.json"

WEBSITE = pd.read_csv(WEBSITE_CSV, dtype=str)
CONTACTS = json.loads(CONTACTS_JSON.read_text())


def saved_accounts():
    """Accounts from the fixture CSV, shaped like API records (numbers as numbers)."""
    df = pd.read_csv(ACCOUNTS_CSV, dtype=str).fillna("")
    records = df.to_dict("records")
    for r in records:
        for col in ("lifetime_revenue", "outstanding_ar"):
            r[col] = float(r[col]) if r[col] != "" else None
    return records


def proposals_for(records, overrides=None):
    website, accounts, contacts = prepare_all(WEBSITE, pd.DataFrame(records), CONTACTS)
    report = build_report(website, accounts, contacts, overrides or {})
    return build_proposals(report, accounts)


def edit(records, account_id, **changes):
    """Copy of records with one account changed."""
    out = [dict(r) for r in records]
    for r in out:
        if r["account_id"] == account_id:
            r.update(changes)
    return out


class FakeClient:
    """Behaves like the CRM API for get/post/patch. Records every call."""

    def __init__(self, records):
        self.accounts = {r["account_id"]: dict(r) for r in records}
        self.calls = []
        self._next = 0

    def get(self, path, params=None):
        self.calls.append(("GET", path, None))
        if path == "/accounts":
            data = [dict(a) for _, a in sorted(self.accounts.items())]
            return {"data": data, "page": 1, "page_size": len(data), "total": len(data)}
        return dict(self.accounts[path.rsplit("/", 1)[-1]])

    def post(self, path, body):
        self.calls.append(("POST", path, dict(body)))
        self._next += 1
        new_id = f"001FAKE{self._next:011d}"
        record = {"account_id": new_id, "parent_name": "", "lifetime_revenue": None, "outstanding_ar": None,
                  "chow_current_account": "", "duplicate_of_account": "", "note": "", "parent_id": ""}
        record.update(body)
        self.accounts[new_id] = record
        self._sync_parent_name(new_id)
        return dict(record)

    def patch(self, path, body):
        self.calls.append(("PATCH", path, dict(body)))
        account_id = path.rsplit("/", 1)[-1]
        self.accounts[account_id].update(body)
        self._sync_parent_name(account_id)
        return dict(self.accounts[account_id])

    def _sync_parent_name(self, account_id):
        acct = self.accounts[account_id]
        parent = self.accounts.get(acct.get("parent_id", ""))
        acct["parent_name"] = parent["name"] if parent else ""

    def writes(self):
        return [c for c in self.calls if c[0] in ("POST", "PATCH")]
