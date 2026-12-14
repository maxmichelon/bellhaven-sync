import re

import pytest

from src.executor import apply
from src.match import BELLHAVEN_PARENT_ID
from src.proposals import DIRECTORY_URL
from tests.helpers import FakeClient, edit, proposals_for, saved_accounts

MARIETTA = "001A34WFSUYHCRBLFT"     # Cedar Trail, revenue 51,250 / AR 3,800 -> CHOW
SANDUSKY = "001SXSF4ELF0Z2LGDM"     # Bellhaven, not on site, revenue + AR, Millstone at same address
PORT_CLINTON_LOSER = "001JD2MWRA74LTSN24"

NOTE_PATTERN = re.compile(
    r"^\[\d{4}-\d{2}-\d{2} bellhaven-sync\] "      # [date bellhaven-sync]
    r"[a-z_]+: .+? -> .+?(; [a-z_]+: .+? -> .+?)*"  # field: old -> new; field: old -> new
    r"\. Source: (https?://\S+)\. Reason: .+\.$"     # . Source: url. Reason: sentence.
)


@pytest.fixture(scope="module")
def records():
    return saved_accounts()


@pytest.fixture(scope="module")
def proposals(records):
    return proposals_for(records)


def of_type(proposals, ptype):
    return [p for p in proposals if p["type"] == ptype]


def test_chow_posts_first_then_patches_only_chow_current_account(records, proposals):
    p = next(p for p in of_type(proposals, "CHOW") if p["targets"] == [MARIETTA])
    client = FakeClient(records)
    result = apply(p, client, dry_run=False, verbose=False)
    assert result["status"] == "applied", result["problems"]
    writes = client.writes()
    assert [w[0] for w in writes] == ["POST", "PATCH"]
    new_id = result["new_ids"]["$new"]
    assert writes[1][1] == f"/accounts/{MARIETTA}"
    assert writes[1][2] == {"chow_current_account": new_id}          # ONLY this field
    assert client.accounts[new_id]["parent_id"] == BELLHAVEN_PARENT_ID
    assert client.accounts[MARIETTA]["parent_id"] != BELLHAVEN_PARENT_ID  # old account keeps its parent


def test_link_chow_patches_only_chow_current_account(records, proposals):
    p = next(p for p in of_type(proposals, "LINK_CHOW") if p["targets"] == [SANDUSKY])
    client = FakeClient(records)
    result = apply(p, client, dry_run=False, verbose=False)
    assert result["status"] == "applied", result["problems"]
    assert client.writes() == [("PATCH", f"/accounts/{SANDUSKY}", {"chow_current_account": "0017JP8Z1UQ763BVK3"})]


@pytest.mark.parametrize("revenue, ar", [(100, 0), (0, 50), (None, None)])
def test_reparent_path_when_not_both_revenue_and_ar(records, revenue, ar):
    changed = edit(records, MARIETTA, lifetime_revenue=revenue, outstanding_ar=ar)
    proposals = proposals_for(changed)
    mine = [p for p in proposals if MARIETTA in p["targets"] and p["type"] in ("CHOW", "REPARENT")]
    assert [p["type"] for p in mine] == ["REPARENT"]
    assert mine[0]["sop_path"] == "REPARENT"
    assert mine[0]["operations"][0]["body"]["parent_id"] == BELLHAVEN_PARENT_ID


def test_chow_path_never_patches_parent_id(proposals):
    for p in proposals:
        if p["sop_path"] == "CHOW":
            for op in p["operations"]:
                if op["method"] == "PATCH":
                    assert "parent_id" not in op["body"]


def test_mark_duplicate_sets_duplicate_and_inactive(records, proposals):
    p = next(p for p in of_type(proposals, "MARK_DUPLICATE") if p["targets"] == [PORT_CLINTON_LOSER])
    body = p["operations"][0]["body"]
    assert body == {"duplicate_of_account": "001UELXDAKFRKB8932", "status": "Inactive"}


def test_loser_with_revenue_and_ar_becomes_ambiguous(records):
    changed = edit(records, PORT_CLINTON_LOSER, lifetime_revenue=100.0, outstanding_ar=50.0)
    proposals = proposals_for(changed)
    assert not [p for p in of_type(proposals, "MARK_DUPLICATE") if p["targets"] == [PORT_CLINTON_LOSER]]
    assert [p for p in of_type(proposals, "AMBIGUOUS") if p["targets"] == [PORT_CLINTON_LOSER]]


def test_phone_fix_never_for_chow_old_account_or_duplicate_loser(records, proposals):
    frozen = {t for p in proposals if p["type"] in ("CHOW", "LINK_CHOW", "MARK_DUPLICATE") for t in p["targets"]}
    phone_targets = {t for p in of_type(proposals, "PHONE_FIX") for t in p["targets"]}
    assert phone_targets and frozen
    assert not phone_targets & frozen
    # Make sure the test means something: these frozen accounts DO have a phone that differs from the site.
    assert MARIETTA in frozen and PORT_CLINTON_LOSER in frozen


def test_phone_fix_is_never_bundled_and_sorts_last(proposals):
    for p in proposals:
        for op in p["operations"]:
            if "phone" in op["body"] and p["type"] != "PHONE_FIX":
                assert op["method"] == "POST"  # only new accounts carry a phone
    types = [p["type"] for p in proposals]
    first_phone = types.index("PHONE_FIX")
    assert all(t == "PHONE_FIX" for t in types[first_phone:])


def test_every_note_matches_standard_format_and_cites_source(proposals):
    notes = [p for p in proposals if p["note"]]
    assert notes
    for p in notes:
        filled = p["note"].replace("<date>", "2026-12-14")
        match = NOTE_PATTERN.match(filled)
        assert match, filled
        url = match.group(2)
        if p["website_slug"]:
            assert url.endswith("/communities/" + p["website_slug"])
        else:
            assert url == DIRECTORY_URL


def test_notes_are_appended_never_overwritten(records, proposals):
    p = next(p for p in of_type(proposals, "NEEDS_REVIEW"))
    target = p["targets"][0]
    client = FakeClient(edit(records, target, note="Old note from a human."))
    result = apply(p, client, dry_run=False, today="2026-12-14", verbose=False)
    assert result["status"] == "applied", result["problems"]
    note = client.accounts[target]["note"]
    assert note.startswith("Old note from a human.\n[2026-12-14 bellhaven-sync] status: Active -> Needs Review")


def test_proposal_id_is_stable(records):
    first = [p["proposal_id"] for p in proposals_for(records)]
    second = [p["proposal_id"] for p in proposals_for(list(reversed(records)))]
    assert first == second
    assert len(set(first)) == len(first)


def test_dry_run_writes_nothing(records, proposals):
    client = FakeClient(records)
    for p in proposals:
        apply(p, client, dry_run=True, verbose=False)
    assert client.writes() == []


def test_stale_proposal_is_not_written(records, proposals):
    p = next(p for p in of_type(proposals, "REPARENT"))
    target = p["targets"][0]
    client = FakeClient(edit(records, target, parent_id="001YRHHXQ5HJ0TCL2U"))  # someone moved it meanwhile
    result = apply(p, client, dry_run=False, verbose=False)
    assert result["status"] == "stale"
    assert client.writes() == []
