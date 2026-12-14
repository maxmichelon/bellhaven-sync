"""Dry-run every current proposal and write data/DRY_RUN.md, grouped by type.

Uses the real CRM client with writes disabled: the executor only GETs (stale check, current note).

Run:  python -m src.dry_run
"""
import json
from datetime import date
from pathlib import Path

from src.crm_client import CRMClient
from src.executor import apply
from src.match import build_report, load_inputs, prepare_all
from src.proposals import TYPE_ORDER, build_proposals
from src.store import Store

OUT = Path("data/DRY_RUN.md")


def before_after_lines(p):
    lines = []
    keys = list(dict.fromkeys(list(p["before"]) + list(p["after"])))
    for key in keys:
        before, after = p["before"].get(key, {}), p["after"].get(key, {})
        for field in dict.fromkeys(list(before) + list(after)):
            old = before[field] if field in before else None
            old = "(not checked)" if old is None else (old or "(empty)")
            lines.append(f"- `{key}.{field}`: `{old}` → `{after.get(field, '(unchanged)')}`")
    return lines


def main():
    today = date.today().isoformat()
    store = Store()
    website, accounts, contacts = prepare_all(*load_inputs())
    report = build_report(website, accounts, contacts, store.get_overrides())
    proposals = build_proposals(report, accounts)
    client = CRMClient(allow_writes=False)

    md = ["# Dry run", "",
          f"Every current proposal, run through `executor.apply(..., dry_run=True)` on {today}. "
          "Nothing was written: the client has writes disabled and the executor only sent GETs "
          "(stale check and reading the current note). Note `<date>` is filled with the apply date.", "",
          "| type | count |", "|---|---|"]
    md += [f"| {t} | {sum(p['type'] == t for p in proposals)} |" for t in TYPE_ORDER
           if any(p["type"] == t for p in proposals)]
    md += [f"| **total** | **{len(proposals)}** |", ""]

    for ptype in TYPE_ORDER:
        group = [p for p in proposals if p["type"] == ptype]
        if not group:
            continue
        md += [f"## {ptype} ({len(group)})", ""]
        for p in group:
            result = apply(p, client, dry_run=True, today=today, verbose=False)
            target = ", ".join(p["targets"]) or "(new account)"
            md += [f"### {p['proposal_id']} · {target}" + (f" · {p['website_slug']}" if p["website_slug"] else ""),
                   "", f"Status: **{result['status']}**" + (f" · sop_path: {p['sop_path']}" if p["sop_path"] else ""), ""]
            md += ["**Before → after**", ""] + before_after_lines(p) + [""]
            md += ["**Requests**", ""]
            if result["requests"]:
                md += ["```"]
                for req in result["requests"]:
                    md += [f"{req['method']} {req['url']}", json.dumps(req["body"], indent=2, sort_keys=True), ""]
                md[-1:] = ["```"] if md[-1] == "" else md[-1:] + ["```"]
            else:
                md += ["None (review only, nothing would be sent)."]
            for problem in result["problems"]:
                md += [f"- ! {problem}"]
            md += ["", f"**Note:** {p['note'] or '(none)'}", "", f"**Evidence:** {p['evidence']}", ""]

    OUT.write_text("\n".join(md))
    print(f"Wrote {OUT} ({len(proposals)} proposals)")


if __name__ == "__main__":
    main()
