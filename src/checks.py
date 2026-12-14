"""Deterministic CRM health checker. A report, not a fixer: it always exits 0.

Each check is a small function: (accounts, website, matches) -> list of (id, reason).

Run:  python -m src.checks                         # accounts from the live API (GET only)
      python -m src.checks --accounts data/clean/accounts.csv
"""
import argparse
from datetime import datetime
from pathlib import Path

import pandas as pd

from src.match import BELLHAVEN_PARENT_ID, WEBSITE_CSV, find_matches, prepare_accounts, prepare_website


def active(accounts):
    return accounts[(accounts["status"] == "Active") & ~accounts["is_parent"]]


def matched_ids(matches):
    return {a["account_id"] for pairs in matches.values() for a, _ in pairs}


# ---------------------------------------------------------------------------
# Checks
# ---------------------------------------------------------------------------
def c1_duplicate_address(accounts, website, matches):
    """More than one Active account at the same normalized street + zip."""
    acc = active(accounts)
    acc = acc[acc["street_norm"] != ""]
    fails = []
    for (street, zip5), group in acc.groupby(["street_norm", "zip5"]):
        if len(group) > 1:
            ids = sorted(group["account_id"])
            for aid in ids:
                fails.append((aid, f"shares '{street} {zip5}' with {', '.join(i for i in ids if i != aid)}"))
    return fails


def c2_brand_parent_mismatch(accounts, website, matches):
    """Active account named Bellhaven whose parent is not Bellhaven."""
    acc = active(accounts)
    bad = acc[acc["name"].str.contains("bellhaven", case=False) & (acc["parent_id"] != BELLHAVEN_PARENT_ID)]
    return [(a["account_id"], f"'{a['name']}' is under {a['parent_name'] or 'no parent'}") for _, a in bad.iterrows()]


def c3_orphan_on_site(accounts, website, matches):
    """Active account with no parent that matches a website location."""
    on_site = matched_ids(matches)
    acc = active(accounts)
    bad = acc[(acc["parent_id"] == "") & acc["account_id"].isin(on_site)]
    return [(a["account_id"], f"'{a['name']}' has no parent but is on the Bellhaven site") for _, a in bad.iterrows()]


def c4_site_location_missing(accounts, website, matches):
    """Website location with no Active Bellhaven account at that address."""
    fails = []
    for _, site in website.iterrows():
        good = [a for a, _ in matches[site["source_url"]]
                if a["status"] == "Active" and a["parent_id"] == BELLHAVEN_PARENT_ID]
        if not good:
            fails.append((site["name"], f"no Active Bellhaven account at {site['street']}, {site['zip']}"))
    return fails


def c5_bellhaven_not_on_site(accounts, website, matches):
    """Active Bellhaven account that matches no website location.
    Only status 'Active' is checked, so accounts set to 'Needs Review' drop out of this check."""
    on_site = matched_ids(matches)
    acc = active(accounts)
    bad = acc[(acc["parent_id"] == BELLHAVEN_PARENT_ID) & ~acc["account_id"].isin(on_site)]
    return [(a["account_id"], f"'{a['name']}' ({a['billing_street']}, {a['billing_zip']}) not on site")
            for _, a in bad.iterrows()]


def c6_field_mismatch(accounts, website, matches):
    """Matched account whose name, zip or street differs from the website after normalization."""
    fails = []
    for _, site in website.iterrows():
        for a, _ in matches[site["source_url"]]:
            diffs = [f for f, x, y in [("name", site["name_norm"], a["name_norm"]),
                                       ("zip", site["zip5"], a["zip5"]),
                                       ("street", site["street_norm"], a["street_norm"])] if x != y]
            if diffs:
                fails.append((a["account_id"], f"vs site '{site['name']}': {', '.join(diffs)} differ"))
    return fails


def c7_duplicate_link_integrity(accounts, website, matches):
    """duplicate_of_account set but not Inactive, or points to a missing account or to another duplicate."""
    by_id = accounts.set_index("account_id")
    fails = []
    for _, a in accounts[accounts["duplicate_of_account"] != ""].iterrows():
        target = a["duplicate_of_account"]
        if a["status"] != "Inactive":
            fails.append((a["account_id"], f"marked duplicate of {target} but status is {a['status']}"))
        if target not in by_id.index:
            fails.append((a["account_id"], f"duplicate_of_account {target} does not exist"))
        elif by_id.loc[target, "duplicate_of_account"] != "":
            fails.append((a["account_id"], f"duplicate_of_account {target} is itself a duplicate"))
    return fails


def c8_chow_link_integrity(accounts, website, matches):
    """chow_current_account points to a missing account, or to one with the same parent as the old one."""
    by_id = accounts.set_index("account_id")
    fails = []
    for _, a in accounts[accounts["chow_current_account"] != ""].iterrows():
        target = a["chow_current_account"]
        if target not in by_id.index:
            fails.append((a["account_id"], f"chow_current_account {target} does not exist"))
        elif by_id.loc[target, "parent_id"] == a["parent_id"]:
            fails.append((a["account_id"], f"chow_current_account {target} has the same parent as this account"))
    return fails


def c9_parent_name_consistency(accounts, website, matches):
    """parent_name doesn't match the actual name of parent_id."""
    names = dict(zip(accounts["account_id"], accounts["name"]))
    fails = []
    for _, a in accounts.iterrows():
        expected = names.get(a["parent_id"], "<missing parent>") if a["parent_id"] else ""
        if a["parent_name"] != expected:
            fails.append((a["account_id"], f"parent_name '{a['parent_name']}' but parent_id is '{expected}'"))
    return fails


CHECKS = [
    ("C1 duplicate_address", c1_duplicate_address),
    ("C2 brand_parent_mismatch", c2_brand_parent_mismatch),
    ("C3 orphan_on_site", c3_orphan_on_site),
    ("C4 site_location_missing", c4_site_location_missing),
    ("C5 bellhaven_not_on_site", c5_bellhaven_not_on_site),
    ("C6 field_mismatch", c6_field_mismatch),
    ("C7 duplicate_link_integrity", c7_duplicate_link_integrity),
    ("C8 chow_link_integrity", c8_chow_link_integrity),
    ("C9 parent_name_consistency", c9_parent_name_consistency),
]


# ---------------------------------------------------------------------------
# Running
# ---------------------------------------------------------------------------
def load_accounts(csv_path=None):
    if csv_path:
        return pd.read_csv(csv_path, dtype=str), f"CSV {csv_path}"
    from src.crm_client import get_all
    return pd.DataFrame(get_all("/accounts")), "live CRM API (GET /accounts)"


def run_checks(raw_accounts, website_csv=WEBSITE_CSV):
    """Return [(check_name, [(id, reason), ...]), ...]. Deterministic: rows sorted by id then reason."""
    accounts = prepare_accounts(raw_accounts)
    website = prepare_website(pd.read_csv(website_csv, dtype=str))
    matches = find_matches(website, accounts)
    return [(name, sorted(fn(accounts, website, matches))) for name, fn in CHECKS]


def render(results, source):
    lines = ["# CRM health checks", "", f"Source: {source}. Website: {WEBSITE_CSV}.", "",
             "| check | fails |", "|---|---|"]
    lines += [f"| {name} | {len(fails)} |" for name, fails in results]
    for name, fails in results:
        lines += ["", f"## {name} ({len(fails)})"]
        lines += [f"- `{fid}`: {reason}" for fid, reason in fails] or ["- none"]
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description="CRM health checks (read-only report).")
    parser.add_argument("--accounts", help="accounts CSV path; default is the live API")
    parser.add_argument("--website", default=str(WEBSITE_CSV))
    args = parser.parse_args()

    raw, source = load_accounts(args.accounts)
    results = run_checks(raw, args.website)
    text = render(results, source)
    print(text)

    out = Path("data") / f"checks_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
    out.write_text(text)
    print(f"Saved {out}")


if __name__ == "__main__":
    main()
