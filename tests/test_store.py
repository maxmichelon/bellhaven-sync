import pandas as pd

from src.executor import apply
from src.store import Store
from tests.helpers import FakeClient, proposals_for, saved_accounts


def test_rerun_after_applying_everything_gives_zero_new_proposals(tmp_path):
    store = Store(tmp_path / "decisions.db")
    client = FakeClient(saved_accounts())

    first = proposals_for(list(client.accounts.values()), store.get_overrides())
    assert store.upsert_proposals(first)
    for p in first:
        store.decide(p["proposal_id"], "approved", reviewer="test")
        result = apply(p, client, dry_run=False, store=store, verbose=False)
        assert result["status"] == "applied", (p["type"], p["targets"], result["problems"])

    records = client.get("/accounts")["data"]
    second = proposals_for(records, store.get_overrides())
    assert store.upsert_proposals(second) == []          # zero new proposals
    assert store.pending([p["proposal_id"] for p in second]) == []


def test_rejected_proposal_is_not_requeued(tmp_path):
    store = Store(tmp_path / "decisions.db")
    proposals = proposals_for(saved_accounts())
    store.upsert_proposals(proposals)
    rejected = proposals[0]["proposal_id"]
    store.decide(rejected, "rejected", reviewer="test")

    again = proposals_for(saved_accounts())
    assert store.upsert_proposals(again) == []
    pending_ids = {p["proposal_id"] for p in store.pending([p["proposal_id"] for p in again])}
    assert rejected not in pending_ids
    assert len(pending_ids) == len(again) - 1
    assert store.get_decision(rejected)["decision"] == "rejected"
