"""One command for the whole read-only pipeline:

    pull CRM (GET) -> scrape website -> match -> proposals -> store

Run:  python -m src.pipeline            (fetches fresh data)
      python -m src.pipeline --offline  (re-uses the saved CSVs)

Nothing is written to the CRM. Proposals are upserted into data/decisions.db; the review
queue is this run's proposals that have no decision yet.
"""
import argparse
from collections import Counter

from src import pull_crm, scrape_site
from src.match import REPORT_CSV, build_report, find_matches, load_inputs, prepare_all
from src.proposals import TYPE_ORDER, build_proposals
from src.report import write_markdown
from src.store import Store


def run(fetch=True, store=None):
    if fetch:
        pull_crm.main()
        scrape_site.main()

    store = store or Store()
    overrides = store.get_overrides()
    website, accounts, contacts = prepare_all(*load_inputs())
    report = build_report(website, accounts, contacts, overrides)
    report.to_csv(REPORT_CSV, index=False)
    write_markdown(report, website, accounts, find_matches(website, accounts, overrides))

    proposals = build_proposals(report, accounts)
    new_ids = store.upsert_proposals(proposals)
    decided = store.decided_ids()
    this_run = [p["proposal_id"] for p in proposals]
    pending = store.pending(this_run)

    counts = Counter(p["type"] for p in proposals)
    print("\n== Pipeline summary ==")
    print(f"Proposals this run:   {len(proposals)}")
    print(f"New proposals:        {len(new_ids)}")
    print(f"Already decided:      {sum(1 for pid in this_run if pid in decided)}")
    print(f"Pending review:       {len(pending)}")
    print("By type:", ", ".join(f"{t} {counts[t]}" for t in TYPE_ORDER if counts[t]))
    return {"proposals": proposals, "new_ids": new_ids, "pending": pending}


def main():
    parser = argparse.ArgumentParser(description="Read-only pipeline: pull, scrape, match, propose, store.")
    parser.add_argument("--offline", action="store_true", help="skip pull and scrape; use saved CSVs")
    args = parser.parse_args()
    run(fetch=not args.offline)


if __name__ == "__main__":
    main()
