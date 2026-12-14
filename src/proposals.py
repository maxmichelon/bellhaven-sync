"""Turn match report rows into proposals: the exact API calls we would make, and why.

Nothing here talks to the CRM. A proposal is a plain dict:
    proposal_id, type, website_slug, targets, operations, before, after, evidence, note, sop_path

operations: list of {"method", "path", "body", "append_note", "save_id_as"}
    append_note  note text to APPEND to the account's existing note at apply time (never overwrite)
    save_id_as   for a POST: remember the new account_id under this placeholder (e.g. "$new")
before:  {account_id: {field: value}}  values that must still hold right before we write
after:   {account_id or "$new": {field: value}}  values we expect to see after writing
"""
import hashlib
import json

from src.match import (
    AMBIGUOUS,
    BELLHAVEN_PARENT_ID,
    BELLHAVEN_PARENT_NAME,
    CONFIRMED,
    DATE_PLACEHOLDER,
    DUPLICATE_CLUSTER,
    NEEDS_FIX,
    NEW,
    NOT_ON_SITE,
    money,
    same_address_other_parent,
    sop_path,
)
from src.normalize import CARE_MAP, normalize_phone

DIRECTORY_URL = "https://analyst-assessment-production.up.railway.app/communities"

# Queue order. PHONE_FIX is lower priority, so it is always last.
TYPE_ORDER = [
    "CHOW", "LINK_CHOW", "REPARENT", "FIELD_FIX", "MARK_DUPLICATE", "CREATE_NEW",
    "NEEDS_REVIEW", "CONFIRM_MATCH", "AMBIGUOUS", "PHONE_FIX",
]

# Area codes for the four states we operate in. Anything else is "unknown".
AREA_CODES = {
    "OH": {"216", "220", "234", "283", "326", "330", "380", "419", "436", "440", "513", "567", "614", "740", "937"},
    "MI": {"231", "248", "269", "313", "517", "586", "616", "679", "734", "810", "906", "947", "989"},
    "IN": {"219", "260", "317", "463", "574", "765", "812", "930"},
    "PA": {"215", "223", "267", "272", "412", "445", "484", "570", "582", "610", "717", "724", "814", "835", "878"},
}


def area_code_state(phone):
    code = normalize_phone(phone)[:3]
    for state, codes in AREA_CODES.items():
        if code in codes:
            return state
    return "unknown"


# ---------------------------------------------------------------------------
# Small building blocks
# ---------------------------------------------------------------------------
def proposal_id(ptype, target, after):
    """Stable hash of (type, target, sorted after-values). Same situation -> same id."""
    flat = sorted((key, field, str(value)) for key, fields in after.items() for field, value in fields.items())
    raw = json.dumps([ptype, target, flat])
    return "p_" + hashlib.sha1(raw.encode()).hexdigest()[:12]


def show(value):
    return "(empty)" if value in ("", None) else str(value)


def format_note(changes, source, reason):
    """'[<date> bellhaven-sync] field: old -> new; field: old -> new. Source: <url>. Reason: <sentence>.'
    <date> stays a placeholder until apply time."""
    parts = "; ".join(f"{field}: {show(old)} -> {show(new)}" for field, old, new in changes)
    reason = reason if reason.endswith(".") else reason + "."
    return f"[{DATE_PLACEHOLDER} bellhaven-sync] {parts}. Source: {source}. Reason: {reason}"


def parent_text(parent_id, parent_name):
    return f"{parent_id} ({parent_name})" if parent_id else ""


def previously(acct):
    return f"Previously under {acct['parent_name']}" if acct["parent_id"] else "Previously independent (no parent)"


def patch(account_id, body, note=None):
    return {"method": "PATCH", "path": f"/accounts/{account_id}", "body": body, "append_note": note, "save_id_as": None}


def post_account(body, note):
    return {"method": "POST", "path": "/accounts", "body": body, "append_note": note, "save_id_as": "$new"}


def make(ptype, *, slug="", targets=(), operations=(), before=None, after=None, evidence="", note="", sop="",
         on_approve=None):
    after = after or {}
    targets = list(targets)
    p = {
        "proposal_id": proposal_id(ptype, " ".join(targets) or slug, after),
        "type": ptype,
        "website_slug": slug,
        "targets": targets,
        "operations": list(operations),
        "before": before or {},
        "after": after,
        "evidence": evidence,
        "note": note,
        "sop_path": sop,
    }
    if on_approve:
        p["on_approve"] = on_approve
    return p


def site_where(r):
    return f"{r['website_street']}, {r['website_city']}, {r['website_state']} {r['website_zip']}"


def site_source(r):
    if r["found_on"] == "homepage_only":
        return "the Bellhaven homepage 'New this year' notice"
    return "the Bellhaven website directory"


def new_account_body(r):
    """A new account built only from website data. Revenue and AR are left out (start empty)."""
    offerings = [o.strip() for o in r["website_care_offerings"].split(";") if o.strip()]
    care = CARE_MAP.get(offerings[0], offerings[0]) if offerings else ""
    return {
        "name": r["website_name"],
        "parent_id": BELLHAVEN_PARENT_ID,
        "billing_street": r["website_street"],
        "billing_city": r["website_city"],
        "billing_state": r["website_state"],
        "billing_zip": r["website_zip"],
        "care_type": care,
        "phone": r["website_phone"],
        "status": "Active",
    }


# ---------------------------------------------------------------------------
# One function per proposal type
# ---------------------------------------------------------------------------
def reparent(r, acct, diffs):
    path = sop_path(acct["lifetime_revenue"], acct["outstanding_ar"])
    assert path == "REPARENT", "reparent() called for a CHOW-path account"
    aid = acct["account_id"]
    body = {"parent_id": BELLHAVEN_PARENT_ID}
    changes = [("parent_id", parent_text(acct["parent_id"], acct["parent_name"]),
                parent_text(BELLHAVEN_PARENT_ID, BELLHAVEN_PARENT_NAME))]
    before = {"parent_id": acct["parent_id"]}
    after = {"parent_id": BELLHAVEN_PARENT_ID, "parent_name": BELLHAVEN_PARENT_NAME}
    for diff, field, new in [("name", "name", r["website_name"]), ("zip", "billing_zip", r["website_zip"])]:
        if diff in diffs:
            body[field] = new
            changes.append((field, acct[field], new))
            before[field], after[field] = acct[field], new
    reason = f"{previously(acct)}; listed in {site_source(r)} as '{r['website_name']}' at {site_where(r)}"
    note = format_note(changes, r["website_url"], reason)
    return make("REPARENT", slug=r["website_slug"], targets=[aid], operations=[patch(aid, body, note)],
                before={aid: before}, after={aid: after}, note=note, sop=path,
                evidence=f"{r['evidence']} ; revenue {money(acct['lifetime_revenue'])}, AR {money(acct['outstanding_ar'])}")


def chow(r, acct):
    path = sop_path(acct["lifetime_revenue"], acct["outstanding_ar"])
    assert path == "CHOW", "chow() called for a REPARENT-path account"
    old = acct["account_id"]
    body = new_account_body(r)
    reason = (f"CHOW from {old} ({acct['name']}, previously under {acct['parent_name'] or 'no parent'}). "
              f"Old account preserved for billing: revenue {money(acct['lifetime_revenue'])}, "
              f"AR {money(acct['outstanding_ar'])}")
    note = format_note([("chow_from", "", old)], r["website_url"], reason)
    ops = [post_account(body, note), patch(old, {"chow_current_account": "$new"})]  # old account: ONLY this field
    after = {"$new": {**body, "parent_name": BELLHAVEN_PARENT_NAME}, old: {"chow_current_account": "$new"}}
    before = {old: {"chow_current_account": "", "parent_id": acct["parent_id"]}}
    return make("CHOW", slug=r["website_slug"], targets=[old], operations=ops, before=before, after=after,
                note=note, sop=path, evidence=f"{r['evidence']} ; {reason}")


def link_chow(acct, current):
    old, new = acct["account_id"], current["account_id"]
    evidence = (f"{old} '{acct['name']}' ({acct['parent_name']}) has revenue {money(acct['lifetime_revenue'])} and "
                f"AR {money(acct['outstanding_ar'])}, is not on the Bellhaven website, and {new} '{current['name']}' "
                f"({current['parent_name']}) is live at the same address {acct['billing_street']} {acct['billing_zip']}")
    # The note goes on the CURRENT account. The old account gets ONLY chow_current_account (it is frozen).
    source = (f"CRM, same address as {old}: {acct['billing_street']}, {acct['billing_city']} "
              f"{acct['billing_state']} {acct['billing_zip']}")
    reason = (f"Old account preserved for billing (revenue {money(acct['lifetime_revenue'])}, "
              f"AR {money(acct['outstanding_ar'])})")
    note = format_note([("chow_predecessor", "", f"{old} ({acct['name']})")], source, reason)
    ops = [patch(old, {"chow_current_account": new}), patch(new, {}, note)]  # second PATCH: note only
    return make("LINK_CHOW", targets=[old, new], operations=ops,
                before={old: {"chow_current_account": ""}, new: {"parent_id": current["parent_id"]}},
                after={old: {"chow_current_account": new}, new: {}},
                note=note, evidence=evidence, sop="CHOW")


def field_fix(r, acct, diffs):
    aid = acct["account_id"]
    fields = [("name", "name", r["website_name"]), ("zip", "billing_zip", r["website_zip"]),
              ("street", "billing_street", r["website_street"])]
    body, before, after, changes = {}, {}, {}, []
    for diff, field, new in fields:
        if diff in diffs:
            body[field] = new
            before[field], after[field] = acct[field], new
            changes.append((field, acct[field], new))
    reason = f"Listed this way in {site_source(r)} at the same street address"
    note = format_note(changes, r["website_url"], reason)
    return make("FIELD_FIX", slug=r["website_slug"], targets=[aid], operations=[patch(aid, body, note)],
                before={aid: before}, after={aid: after}, note=note, evidence=r["evidence"])


def mark_duplicate(r, loser, survivor):
    lid, sid = loser["account_id"], survivor["account_id"]
    body = {"duplicate_of_account": sid, "status": "Inactive"}
    reason = (f"Same address as {sid} ('{survivor['name']}'), kept as the record for '{r['website_name']}' "
              f"(survivor chosen by: {r['survivor_rule']}); this account was under "
              f"{loser['parent_name'] or 'no parent'} and named '{loser['name']}'")
    note = format_note([("duplicate_of_account", "", sid), ("status", loser["status"], "Inactive")],
                       r["website_url"], reason)
    return make("MARK_DUPLICATE", slug=r["website_slug"], targets=[lid], operations=[patch(lid, body, note)],
                before={lid: {"duplicate_of_account": "", "status": loser["status"]}}, after={lid: body},
                note=note, evidence=f"{r['evidence']} ; loser revenue {money(loser['lifetime_revenue'])}, "
                                    f"AR {money(loser['outstanding_ar'])}")


def create_new(r):
    body = new_account_body(r)
    reason = f"Listed in {site_source(r)} at {site_where(r)} and no live CRM account exists at this address"
    note = format_note([("account", "", "created under Bellhaven Senior Living")], r["website_url"], reason)
    return make("CREATE_NEW", slug=r["website_slug"], operations=[post_account(body, note)],
                after={"$new": {**body, "parent_name": BELLHAVEN_PARENT_NAME}}, note=note, evidence=r["evidence"])


def needs_review(acct):
    aid = acct["account_id"]
    reason = "Under Bellhaven Senior Living but not listed on the Bellhaven website directory or homepage"
    note = format_note([("status", acct["status"], "Needs Review")], DIRECTORY_URL, reason)
    return make("NEEDS_REVIEW", targets=[aid], operations=[patch(aid, {"status": "Needs Review"}, note)],
                before={aid: {"status": acct["status"]}}, after={aid: {"status": "Needs Review"}}, note=note,
                evidence=f"no website location matches {acct['billing_street']}, {acct['billing_city']} "
                         f"{acct['billing_zip']} ; revenue {money(acct['lifetime_revenue'])}, "
                         f"AR {money(acct['outstanding_ar'])}")


def confirm_match(r, acct):
    """No CRM write. Approving it saves a manual match override (website slug -> account_id)."""
    aid, slug = acct["account_id"], r["website_slug"]
    return make("CONFIRM_MATCH", slug=slug, targets=[aid],
                after={"match_override": {"website_slug": slug, "account_id": aid}},
                on_approve={"save_override": {"website_slug": slug, "account_id": aid}},
                evidence=f"{r['ambiguous_reason']}: {r['evidence']}")


def ambiguous(reason, slug="", targets=(), evidence=""):
    """No CRM write. Sits in the queue so a human sees it."""
    return make("AMBIGUOUS", slug=slug, targets=targets, after={"review": {"reason": reason}},
                evidence=evidence)


def phone_fix(r, acct):
    """Separate, low-priority proposal. Returns [] when the phone already matches."""
    site_phone = r["website_phone"]
    if not normalize_phone(site_phone) or normalize_phone(site_phone) == acct["phone_norm"]:
        return []
    aid = acct["account_id"]
    flags = []
    code_state = area_code_state(site_phone)
    if code_state != r["website_state"]:
        flags.append(f"area_code_state_mismatch (website area code {normalize_phone(site_phone)[:3]} is "
                     f"{code_state}, facility is in {r['website_state']})")
    reason = f"{site_source(r)[0].upper()}{site_source(r)[1:]} lists a different phone number for this facility"
    note = format_note([("phone", acct["phone"], site_phone)], r["website_url"], reason)
    return [make("PHONE_FIX", slug=r["website_slug"], targets=[aid],
                 operations=[patch(aid, {"phone": site_phone}, note)],
                 before={aid: {"phone": acct["phone"]}}, after={aid: {"phone": site_phone}}, note=note,
                 evidence=" ; ".join([f"CRM {acct['phone']} vs website {site_phone}"] + flags))]


# ---------------------------------------------------------------------------
# Routing: one report row -> zero or more proposals
# ---------------------------------------------------------------------------
def fixes_for_matched_account(r, acct, diffs):
    """SOP routing for the one live account that represents a website location."""
    if "parent" in diffs:
        if sop_path(acct["lifetime_revenue"], acct["outstanding_ar"]) == "CHOW":
            return [chow(r, acct)]  # old account is frozen: no parent PATCH, no phone fix
        return [reparent(r, acct, diffs)] + phone_fix(r, acct)
    out = [field_fix(r, acct, diffs)] if diffs else []
    return out + phone_fix(r, acct)


def proposals_for_row(r, acct_of, accounts):
    cls = r["classification"]
    ids = [a for a in r["account_ids"].split(" | ") if a]

    if cls in (CONFIRMED, NEEDS_FIX):
        diffs = [d for d in r["diffs"].split(", ") if d]
        return fixes_for_matched_account(r, acct_of[ids[0]], diffs)

    if cls == DUPLICATE_CLUSTER:
        survivor = acct_of[r["survivor"]]
        diffs = [d.split(":", 1)[1] for d in r["diffs"].split(", ") if d]
        out = fixes_for_matched_account(r, survivor, diffs)
        for lid in ids:
            if lid == survivor["account_id"]:
                continue
            loser = acct_of[lid]
            if sop_path(loser["lifetime_revenue"], loser["outstanding_ar"]) == "CHOW":
                out.append(ambiguous("duplicate_loser_has_revenue_and_ar", r["website_slug"], [lid],
                                     f"{lid} would be marked duplicate of {survivor['account_id']} but has revenue "
                                     f"{money(loser['lifetime_revenue'])} and AR {money(loser['outstanding_ar'])}"))
            else:
                out.append(mark_duplicate(r, loser, survivor))
        return out

    if cls == NEW:
        return [create_new(r)]

    if cls == AMBIGUOUS:
        if r["ambiguous_reason"] in ("street_not_comparable", "street_near_miss"):
            return [confirm_match(r, acct_of[aid]) for aid in ids]
        return [ambiguous(r["ambiguous_reason"], r["website_slug"], ids, r["evidence"])]

    if cls == NOT_ON_SITE:
        acct = acct_of[ids[0]]
        # Only Bellhaven accounts that are still Active get a proposal. Independents, Harborview and
        # Cedar Trail accounts with no Bellhaven evidence get none.
        if acct["parent_id"] != BELLHAVEN_PARENT_ID or acct["status"] != "Active":
            return []
        others = same_address_other_parent(acct, accounts)
        if sop_path(acct["lifetime_revenue"], acct["outstanding_ar"]) == "CHOW" and len(others):
            if len(others) == 1:
                return [link_chow(acct, others.iloc[0])]
            return [ambiguous("several_current_owners_at_address", targets=[acct["account_id"]],
                              evidence=r["same_address_other_parent"])]
        return [needs_review(acct)]

    return []


def build_proposals(report, accounts):
    """Report DataFrame + prepared accounts -> sorted list of proposals (deterministic)."""
    acct_of = {a["account_id"]: a for _, a in accounts.iterrows()}
    proposals = []
    for _, r in report.fillna("").iterrows():
        proposals.extend(proposals_for_row(r, acct_of, accounts))
    proposals = list({p["proposal_id"]: p for p in proposals}.values())  # drop exact repeats
    return sorted(proposals, key=lambda p: (TYPE_ORDER.index(p["type"]), p["targets"], p["website_slug"],
                                            p["proposal_id"]))
