"""Pull accounts and contacts from the CRM and print a quick profile.

Run:  python -m src.pull_crm
"""
import json
from collections import Counter
from pathlib import Path

import pandas as pd

from src.crm_client import get, get_all

RAW = Path("data/raw")
CLEAN = Path("data/clean")
WATCH_WORDS = ["bellhaven", "harborview", "cedar trail"]


def save_json(records, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(records, indent=2))


def main():
    print("== /me ==")
    print(get("/me"))

    accounts = get_all("/accounts")
    contacts = get_all("/contacts")
    save_json(accounts, RAW / "accounts.json")
    save_json(contacts, RAW / "contacts.json")

    # Flatten: collect every key seen in any record, so no field is dropped.
    df = pd.json_normalize(accounts)
    CLEAN.mkdir(parents=True, exist_ok=True)
    df.to_csv(CLEAN / "accounts.csv", index=False)

    print(f"\n== Accounts: {len(df)}  |  Contacts: {len(contacts)} ==")
    print("Fields:", list(df.columns))
    print("Status values:", dict(Counter(df["status"])))

    print("\n== Accounts matching", WATCH_WORDS, "==")
    pattern = "|".join(WATCH_WORDS)
    hits = df[df["name"].str.lower().str.contains(pattern)]
    print(hits[["account_id", "name", "parent_id", "status"]].to_string(index=False))

    print("\n== Candidate parent accounts (referenced as someone's parent_id) ==")
    names = dict(zip(df["account_id"], df["name"]))
    child_counts = Counter(p for p in df["parent_id"] if p)
    for parent_id, count in child_counts.most_common():
        print(f"  {parent_id}  {names.get(parent_id, '<not in accounts>'):<50} children={count}")

    bellhaven_parents = [p for p in child_counts if "bellhaven" in names.get(p, "").lower()]
    if len(bellhaven_parents) > 1:
        print(f"\n!! FLAG: {len(bellhaven_parents)} Bellhaven-looking parents: {bellhaven_parents}")


if __name__ == "__main__":
    main()
