"""Match website locations to CRM accounts and classify every row.

Read-only: reads the saved CSVs, writes data/clean/match_report.csv and data/MATCH_REPORT.md.

Run:  python -m src.match
"""
from pathlib import Path

import pandas as pd
from rapidfuzz import fuzz

from src.normalize import (
    is_po_box,
    map_care_offerings,
    normalize_name,
    normalize_phone,
    normalize_street,
    normalize_zip,
    split_street,
)

# ---------------------------------------------------------------------------
# Rules and thresholds. Everything you might want to tune lives here.
# ---------------------------------------------------------------------------
WEBSITE_CSV = Path("data/clean/website_locations.csv")
ACCOUNTS_CSV = Path("data/clean/accounts.csv")
REPORT_CSV = Path("data/clean/match_report.csv")

BELLHAVEN_PARENT_ID = "0015QAPLGS3FVYEEEM"   # Bellhaven Senior Living (Parent Account)
HARBORVIEW_PARENT_ID = "001FJZYHR7MLFMNPLL"  # Harborview Care Group (Parent Account)
CEDAR_TRAIL_PARENT_ID = "001FWSQ30SFW6S7604"  # Cedar Trail Communities (Parent Account)
# Accounts under these parents (or with no parent) must be explained if they match nothing.
IN_SCOPE_PARENT_IDS = {BELLHAVEN_PARENT_ID, HARBORVIEW_PARENT_ID, CEDAR_TRAIL_PARENT_ID, ""}

# Same street number and street-name similarity at or above this = "number_fuzzy".
# This is evidence only: it never makes a MATCH, it makes a row AMBIGUOUS.
STREET_FUZZY_MIN = 85
# A NEW row mentions any CRM account anywhere with a name this similar (evidence only).
# Also: if the CRM street can't be compared (PO box / blank) but zip or city matches and the
# name is this similar, the row is AMBIGUOUS (a human decides), never a MATCH.
NAME_LOOKALIKE_MIN = 90

# A candidate is a MATCH when: street_match == "exact" AND (zip_match OR city_state_match).
# Name similarity and phone never make a match on their own: names change, addresses don't.

CONFIRMED = "CONFIRMED"
NEEDS_FIX = "NEEDS_FIX"
DUPLICATE_CLUSTER = "DUPLICATE_CLUSTER"
NEW = "NEW"
AMBIGUOUS = "AMBIGUOUS"
NOT_ON_SITE = "NOT_ON_SITE"
CLASS_ORDER = [CONFIRMED, NEEDS_FIX, DUPLICATE_CLUSTER, NEW, AMBIGUOUS, NOT_ON_SITE]

DATE_PLACEHOLDER = "<date>"  # filled in when a change is actually made; keeps output deterministic


# ---------------------------------------------------------------------------
# Loading
# ---------------------------------------------------------------------------
def prepare_accounts(df):
    """Add normalized columns to a raw accounts table (from CSV or API)."""
    df = df.fillna("").copy()
    for col in df.columns:
        if col not in ("lifetime_revenue", "outstanding_ar"):
            df[col] = df[col].astype(str)
    df["lifetime_revenue"] = pd.to_numeric(df["lifetime_revenue"], errors="coerce").fillna(0)
    df["outstanding_ar"] = pd.to_numeric(df["outstanding_ar"], errors="coerce").fillna(0)
    df["street_norm"] = df["billing_street"].map(normalize_street)
    df["zip5"] = df["billing_zip"].map(normalize_zip)
    df["city_norm"] = df["billing_city"].str.strip().str.lower()
    df["state_norm"] = df["billing_state"].str.strip().str.upper()
    df["name_norm"] = df["name"].map(normalize_name)
    df["phone_norm"] = df["phone"].map(normalize_phone)
    parent_ids = set(df["parent_id"]) - {""}
    df["is_parent"] = df["account_id"].isin(parent_ids)
    return df.sort_values("account_id").reset_index(drop=True)


def prepare_website(df):
    df = df.fillna("").astype(str).copy()
    df["street_norm"] = df["street"].map(normalize_street)
    df["zip5"] = df["zip"].map(normalize_zip)
    df["city_norm"] = df["city"].str.strip().str.lower()
    df["state_norm"] = df["state"].str.strip().str.upper()
    df["name_norm"] = df["name"].map(normalize_name)
    df["phone_norm"] = df["phone"].map(normalize_phone)
    df["care_mapped"] = df["care_offerings"].map(map_care_offerings)
    return df.sort_values("source_url").reset_index(drop=True)


def load(website_path=WEBSITE_CSV, accounts_path=ACCOUNTS_CSV):
    website = prepare_website(pd.read_csv(website_path, dtype=str))
    accounts = prepare_accounts(pd.read_csv(accounts_path, dtype=str))
    return website, accounts


# ---------------------------------------------------------------------------
# Scoring and matching
# ---------------------------------------------------------------------------
def street_match(site_street, crm_street):
    """'exact' | 'number_fuzzy' | 'no_street' (PO box or blank, can't compare) | 'none'"""
    if not site_street or not crm_street or is_po_box(site_street) or is_po_box(crm_street):
        return "no_street"
    if site_street == crm_street:
        return "exact"
    site_num, site_rest = split_street(site_street)
    crm_num, crm_rest = split_street(crm_street)
    if site_num and site_num == crm_num and fuzz.ratio(site_rest, crm_rest) >= STREET_FUZZY_MIN:
        return "number_fuzzy"
    return "none"


def score(site, acct):
    """Separate evidence components for one website location vs one CRM account."""
    return {
        "street_match": street_match(site["street_norm"], acct["street_norm"]),
        "zip_match": bool(site["zip5"]) and site["zip5"] == acct["zip5"],
        "city_state_match": bool(site["city_norm"])
        and (site["city_norm"], site["state_norm"]) == (acct["city_norm"], acct["state_norm"]),
        "name_similarity": round(fuzz.token_set_ratio(site["name_norm"], acct["name_norm"])),
        "phone_match": bool(site["phone_norm"]) and site["phone_norm"] == acct["phone_norm"],
    }


def is_candidate(s):
    return s["zip_match"] or s["city_state_match"] or s["street_match"] == "exact"


def is_match(s):
    return s["street_match"] == "exact" and (s["zip_match"] or s["city_state_match"])


def find_candidates(website, accounts):
    """{source_url: [(account_row, score), ...]} for every candidate, sorted by account_id."""
    pool = accounts[~accounts["is_parent"]]
    result = {}
    for _, site in website.iterrows():
        pairs = []
        for _, acct in pool.iterrows():
            s = score(site, acct)
            if is_candidate(s):
                pairs.append((acct, s))
        result[site["source_url"]] = pairs
    return result


def find_matches(website, accounts):
    """{source_url: [(account_row, score), ...]} for MATCHES only."""
    candidates = find_candidates(website, accounts)
    return {url: [(a, s) for a, s in pairs if is_match(s)] for url, pairs in candidates.items()}


# ---------------------------------------------------------------------------
# Rules used in classification
# ---------------------------------------------------------------------------
def sop_path(lifetime_revenue, outstanding_ar):
    """CHOW if the account has both revenue and open AR, else a plain REPARENT. Null counts as 0."""
    revenue = lifetime_revenue or 0
    ar = outstanding_ar or 0
    return "CHOW" if revenue > 0 and ar > 0 else "REPARENT"


def field_diffs(site, acct):
    """Diffs that count: name, parent, zip, street. Phone and care type never count."""
    diffs = []
    if site["name_norm"] != acct["name_norm"]:
        diffs.append("name")
    if acct["parent_id"] != BELLHAVEN_PARENT_ID:
        diffs.append("parent")
    if site["zip5"] != acct["zip5"]:
        diffs.append("zip")
    if site["street_norm"] != acct["street_norm"]:
        diffs.append("street")  # can't happen for a MATCH today, kept so the rule is explicit
    return diffs


def care_info(site, acct):
    """Info only. Says when the CRM care_type isn't among the website's (mapped) offerings."""
    if acct["care_type"] in site["care_mapped"]:
        return ""
    return f"{acct['account_id']}: CRM '{acct['care_type'] or 'blank'}' not in site {site['care_mapped']}"


def survivor_key(acct, site):
    """Lower sorts first. Order: under Bellhaven > has revenue > phone matches site > lowest id."""
    return (
        acct["parent_id"] != BELLHAVEN_PARENT_ID,
        not acct["lifetime_revenue"] > 0,
        acct["phone_norm"] != site["phone_norm"],
        acct["account_id"],
    )


def evidence_text(acct, s):
    yn = lambda b: "Y" if b else "N"  # noqa: E731
    return (
        f"{acct['account_id']}: street={s['street_match']} zip={yn(s['zip_match'])} "
        f"city_state={yn(s['city_state_match'])} name_sim={s['name_similarity']} phone={yn(s['phone_match'])}"
    )


def parent_label(acct):
    return acct["parent_name"] or "no parent"


def money(x):
    return f"{x:,.0f}"


# ---------------------------------------------------------------------------
# Draft notes (every future change carries prior state + evidence)
# ---------------------------------------------------------------------------
def site_ref(site):
    where = f"{site['street']}, {site['city']}, {site['state']} {site['zip']}"
    source = "website 'New this year' notice" if site["found_on"] == "homepage_only" else "website directory"
    return f"'{site['name']}' at {where} per Bellhaven {source} ({site['source_url']})"


def note_for_match(site, acct, diffs):
    parts = []
    if "parent" in diffs:
        prior = f"under {acct['parent_name']}" if acct["parent_id"] else "independent (no parent)"
        path = sop_path(acct["lifetime_revenue"], acct["outstanding_ar"])
        action = "Re-parented to Bellhaven Senior Living" if path == "REPARENT" else "CHOW to Bellhaven Senior Living"
        parts.append(
            f"Previously {prior}. Listed as {site_ref(site)}. {action} {DATE_PLACEHOLDER} "
            f"(revenue {money(acct['lifetime_revenue'])}, AR {money(acct['outstanding_ar'])})."
        )
    if "name" in diffs:
        parts.append(f"Previously named '{acct['name']}'. Renamed to '{site['name']}' per website {DATE_PLACEHOLDER}.")
    if "zip" in diffs:
        parts.append(f"Billing zip was {acct['billing_zip']}; website shows {site['zip']}. Updated {DATE_PLACEHOLDER}.")
    if "street" in diffs:
        parts.append(f"Billing street was '{acct['billing_street']}'; website shows '{site['street']}'.")
    if "parent" not in diffs:
        parts.append(f"Evidence: {site_ref(site)}.")
    return " ".join(parts)


def note_for_cluster(site, members, survivor):
    s = survivor
    lines = [
        f"{s['account_id']} (survivor): duplicate cluster at {s['billing_street']} {s['billing_zip']}; "
        f"kept as the record for {site_ref(site)}. Previously {parent_label(s)}, named '{s['name']}'."
    ]
    if s["parent_id"] != BELLHAVEN_PARENT_ID:
        path = sop_path(s["lifetime_revenue"], s["outstanding_ar"])
        lines.append(f"Parent change via {path} {DATE_PLACEHOLDER}.")
    for m in members:
        if m["account_id"] == s["account_id"]:
            continue
        lines.append(
            f"|| {m['account_id']}: duplicate of {s['account_id']} (same address {m['billing_street']} "
            f"{m['billing_zip']}). Previously {parent_label(m)}, named '{m['name']}', status {m['status']}, "
            f"revenue {money(m['lifetime_revenue'])}, AR {money(m['outstanding_ar'])}. Marked duplicate {DATE_PLACEHOLDER}."
        )
    return " ".join(lines)


# ---------------------------------------------------------------------------
# Building the report rows
# ---------------------------------------------------------------------------
def empty_row():
    cols = [
        "classification", "website_name", "website_street", "website_city", "website_state", "website_zip",
        "website_care_offerings", "website_phone", "website_url", "found_on",
        "account_ids", "crm_name", "crm_street", "crm_zip", "crm_parent_name", "crm_status",
        "crm_care_type", "crm_phone", "lifetime_revenue", "outstanding_ar",
        "diffs", "care_info", "sop_path", "survivor", "same_address_other_parent", "evidence", "draft_note",
    ]
    return {c: "" for c in cols}


def fill_site(row, site):
    row.update(
        website_name=site["name"], website_street=site["street"], website_city=site["city"],
        website_state=site["state"], website_zip=site["zip"], website_care_offerings=site["care_offerings"],
        website_phone=site["phone"], website_url=site["source_url"], found_on=site["found_on"],
    )


def fill_accounts(row, accts):
    """One or more accounts -> ' | '-joined columns, in account_id order."""
    join = lambda key, fmt=str: " | ".join(fmt(a[key]) for a in accts)  # noqa: E731
    row.update(
        account_ids=join("account_id"), crm_name=join("name"), crm_street=join("billing_street"),
        crm_zip=join("billing_zip"), crm_parent_name=join("parent_name"), crm_status=join("status"),
        crm_care_type=join("care_type"), crm_phone=join("phone"),
        lifetime_revenue=join("lifetime_revenue", money), outstanding_ar=join("outstanding_ar", money),
    )


def classify_site(site, matches, candidates, accounts, shared_accounts):
    row = empty_row()
    fill_site(row, site)
    accts = [a for a, _ in matches]
    row["evidence"] = " ; ".join(evidence_text(a, s) for a, s in matches)

    if not matches:
        near = [(a, s) for a, s in candidates if (s["zip_match"] or s["city_state_match"]) and (
                s["street_match"] == "number_fuzzy"
                or (s["street_match"] == "no_street" and s["name_similarity"] >= NAME_LOOKALIKE_MIN))]
        candidate_ids = {a["account_id"] for a, _ in candidates}
        lookalikes = [a for _, a in accounts[~accounts["is_parent"]].iterrows()
                      if a["account_id"] not in candidate_ids
                      and fuzz.token_set_ratio(site["name_norm"], a["name_norm"]) >= NAME_LOOKALIKE_MIN]
        notes = [f"{evidence_text(a, s)} '{a['name']}' {a['billing_street']}" for a, s in candidates]
        notes += [f"name lookalike elsewhere: {a['account_id']} '{a['name']}' {a['billing_street']}, "
                  f"{a['billing_city']} {a['billing_state']} {a['billing_zip']} ({parent_label(a)})" for a in lookalikes]
        row["evidence"] = " ; ".join(dict.fromkeys(notes)) or "no CRM account at this address, zip, or city"
        if near:
            row["classification"] = AMBIGUOUS
            fill_accounts(row, [a for a, _ in near])
            reasons = [f"{a['account_id']} billing street '{a['billing_street']}' "
                       + ("is not a comparable street address" if s["street_match"] == "no_street"
                          else "has the same number but a slightly different street name")
                       for a, s in near]
            row["draft_note"] = (f"Possible match for {site_ref(site)}: {'; '.join(reasons)}. "
                                 "Needs a human to confirm it is the same building before any change.")
        else:
            row["classification"] = NEW
            row["draft_note"] = (f"No CRM account found at this address. Website lists {site_ref(site)}, "
                                 f"care: {site['care_offerings']}. Create under Bellhaven Senior Living {DATE_PLACEHOLDER}.")
        return row

    fill_accounts(row, accts)
    row["care_info"] = " ; ".join(x for x in (care_info(site, a) for a in accts) if x)

    shared = [a["account_id"] for a in accts if a["account_id"] in shared_accounts]
    if shared:
        row["classification"] = AMBIGUOUS
        row["draft_note"] = (f"Account(s) {', '.join(shared)} also match another website location. "
                             f"Needs a human decision. Evidence: {site_ref(site)}.")
        return row

    if len(accts) == 1:
        acct = accts[0]
        if acct["status"] != "Active":
            row["classification"] = AMBIGUOUS
            row["draft_note"] = (f"Only match is {acct['account_id']} with status {acct['status']}. "
                                 f"Decide whether to reactivate it or create a new account. Evidence: {site_ref(site)}.")
            return row
        diffs = field_diffs(site, acct)
        row["diffs"] = ", ".join(diffs)
        if "parent" in diffs:
            row["sop_path"] = sop_path(acct["lifetime_revenue"], acct["outstanding_ar"])
        row["classification"] = NEEDS_FIX if diffs else CONFIRMED
        row["draft_note"] = note_for_match(site, acct, diffs) if diffs else ""
        return row

    survivor = sorted(accts, key=lambda a: survivor_key(a, site))[0]
    row["classification"] = DUPLICATE_CLUSTER
    row["survivor"] = survivor["account_id"]
    row["diffs"] = ", ".join(f"{survivor['account_id']}:{d}" for d in field_diffs(site, survivor))
    if survivor["parent_id"] != BELLHAVEN_PARENT_ID:
        row["sop_path"] = sop_path(survivor["lifetime_revenue"], survivor["outstanding_ar"])
    row["draft_note"] = note_for_cluster(site, accts, survivor)
    return row


def not_on_site_row(acct, accounts):
    row = empty_row()
    row["classification"] = NOT_ON_SITE
    fill_accounts(row, [acct])
    same_addr = accounts[
        (accounts["street_norm"] == acct["street_norm"]) & (accounts["zip5"] == acct["zip5"])
        & (accounts["account_id"] != acct["account_id"]) & (accounts["parent_id"] != acct["parent_id"])
        & (acct["street_norm"] != "")
    ]
    others = [f"{o['account_id']} '{o['name']}' ({parent_label(o)}, {o['status']})" for _, o in same_addr.iterrows()]
    row["same_address_other_parent"] = " ; ".join(others)
    row["evidence"] = "no website location matches this account's street + zip/city"

    prior = f"Under {acct['parent_name']}" if acct["parent_id"] else "No parent account"
    note = f"{prior}, status {acct['status']}. Not listed on the Bellhaven website (checked {DATE_PLACEHOLDER})."
    if acct["parent_id"] == BELLHAVEN_PARENT_ID:
        note += " Under Bellhaven but not on the site: review before any change."
    else:
        note += " No Bellhaven move indicated."
    if others:
        note += f" Shares address {acct['billing_street']} {acct['billing_zip']} with: {'; '.join(others)}."
    row["draft_note"] = note
    return row


def build_report(website_path=WEBSITE_CSV, accounts_path=ACCOUNTS_CSV):
    """Return the full report as a DataFrame, sorted deterministically."""
    website, accounts = load(website_path, accounts_path)
    candidates = find_candidates(website, accounts)
    matches = {url: [(a, s) for a, s in pairs if is_match(s)] for url, pairs in candidates.items()}

    # Accounts matched by more than one website location can't be settled automatically.
    match_count = {}
    for pairs in matches.values():
        for a, _ in pairs:
            match_count[a["account_id"]] = match_count.get(a["account_id"], 0) + 1
    shared_accounts = {aid for aid, n in match_count.items() if n > 1}

    rows = [classify_site(site, matches[site["source_url"]], candidates[site["source_url"]], accounts, shared_accounts)
            for _, site in website.iterrows()]

    # Accounts already shown on a website row (matched, or listed as an AMBIGUOUS possibility).
    on_a_site_row = {aid for row in rows for aid in row["account_ids"].split(" | ") if aid}

    in_scope = accounts[~accounts["is_parent"] & accounts["parent_id"].isin(IN_SCOPE_PARENT_IDS)]
    for _, acct in in_scope.iterrows():
        if acct["account_id"] not in on_a_site_row:
            rows.append(not_on_site_row(acct, accounts))

    df = pd.DataFrame(rows)
    df["_order"] = df["classification"].map(CLASS_ORDER.index)
    df = df.sort_values(["_order", "website_name", "account_ids"]).drop(columns="_order")
    return df.reset_index(drop=True)


def inactive_matches(website_path=WEBSITE_CSV, accounts_path=ACCOUNTS_CSV):
    """Inactive CRM accounts that match a website location (for the report)."""
    website, accounts = load(website_path, accounts_path)
    out = []
    for url, pairs in sorted(find_matches(website, accounts).items()):
        site = website[website["source_url"] == url].iloc[0]
        out += [(site["name"], a) for a, _ in pairs if a["status"] == "Inactive"]
    return out


def main():
    from src.report import write_markdown  # local import keeps match.py usable on its own

    df = build_report()
    REPORT_CSV.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(REPORT_CSV, index=False)
    print(f"Wrote {REPORT_CSV} ({len(df)} rows)")
    print(df["classification"].value_counts().reindex(CLASS_ORDER, fill_value=0).to_string())
    write_markdown(df)


if __name__ == "__main__":
    main()
