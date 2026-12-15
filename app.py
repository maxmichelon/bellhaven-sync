"""Bellhaven sync review app.

Run:  streamlit run app.py

Everything here is read-only EXCEPT the Approve button, which calls executor.apply() with a client
that has writes enabled for that one call.
"""
import contextlib
import io
import json
import re
from datetime import date

import pandas as pd
import streamlit as st

from src.checks import load_accounts, run_checks
from src.crm_client import BASE_URL, CRMClient
from src.executor import apply, fill_note
from src.match import ACCOUNTS_CSV, BELLHAVEN_PARENT_ID, WEBSITE_CSV
from src.normalize import map_care_offerings, normalize_name, normalize_phone, normalize_street, normalize_zip
from src.pipeline import run as run_pipeline
from src.proposals import TYPE_ORDER
from src.store import Store

BADGE_COLOR = {"CHOW": "red", "LINK_CHOW": "red", "REPARENT": "orange", "FIELD_FIX": "blue",
               "MARK_DUPLICATE": "violet", "CREATE_NEW": "green", "NEEDS_REVIEW": "orange",
               "CONFIRM_MATCH": "gray", "AMBIGUOUS": "gray", "PHONE_FIX": "gray"}

# Evidence flags that deserve a yellow warning box, with a plain-English explanation.
FLAGS = {
    "area_code_state_mismatch": "Area code doesn't fit the state: the website phone may be wrong. Check before changing.",
    "survivor chosen by: lowest account_id": "Tiebreak: no data rule separated these accounts, so the lowest "
                                             "account_id was kept. Check which record is the right one.",
    "parse_fallback": "The street couldn't be parsed cleanly; a simpler comparison was used.",
    "manual_override": "Matched by a manual override a reviewer approved earlier.",
}

# One CRM account's evidence inside the evidence string, e.g.
# "001A34WFSUYHCRBLFT: street=exact zip=Y city_state=Y name_sim=100 phone=N"
ACCOUNT_EVIDENCE = re.compile(r"(\w{18}): street=(\S+) zip=([YN]) city_state=([YN]) name_sim=(\d+) phone=([YN])")
STREET_TEXT = {"exact": "Street matches ✓", "number_fuzzy": "Street nearly matches (same number) ~",
               "no_street": "Street can't be compared (PO box or blank) ✗", "none": "Street matches ✗"}

COMPARE_ROWS = ["Name", "Street", "City / State / Zip", "Phone", "Parent", "Status",
                "Lifetime revenue", "Outstanding AR", "Care type"]


# ---------------------------------------------------------------------------
# Data helpers
# ---------------------------------------------------------------------------
def load_lookups():
    """Account rows by id and website rows by slug, from the CSVs the last pipeline run saved."""
    accounts = pd.read_csv(ACCOUNTS_CSV, dtype=str).fillna("")
    website = pd.read_csv(WEBSITE_CSV, dtype=str).fillna("")
    website["slug"] = website["source_url"].str.rstrip("/").str.rsplit("/", n=1).str[-1]
    return accounts.set_index("account_id").to_dict("index"), website.set_index("slug").to_dict("index")


def sort_key(p):
    return (TYPE_ORDER.index(p["type"]), p["targets"], p["website_slug"])


def dollars(x):
    return f"${float(x or 0):,.0f}"


def short_parent(parent_name):
    if parent_name == "Bellhaven Senior Living (Parent Account)":
        return "Bellhaven"
    return parent_name.replace(" (Parent Account)", "") or "no parent"


def account_label(account_id, accounts):
    if account_id.startswith("$"):
        return "new account"
    return f"{accounts.get(account_id, {}).get('name', '?')} ({account_id})"


# ---------------------------------------------------------------------------
# Card pieces: headline, comparison, evidence, SOP
# ---------------------------------------------------------------------------
def headline(p, accounts, site):
    """One plain-English sentence saying what approving this proposal does."""
    acct = lambda aid: accounts.get(aid, {})  # noqa: E731
    name = lambda aid: acct(aid).get("name", "?")  # noqa: E731
    street = lambda aid: acct(aid).get("billing_street", "") or "no street"  # noqa: E731
    first = p["targets"][0] if p["targets"] else ""
    after = p["after"].get(first, {})
    kind = p["type"]

    if kind == "MARK_DUPLICATE":
        keep = after["duplicate_of_account"]
        return f"Mark '{name(first)}' ({street(first)}) as a duplicate of '{name(keep)}' ({street(keep)})"
    if kind == "REPARENT":
        text = f"Move '{name(first)}' from {short_parent(acct(first).get('parent_name', ''))} to Bellhaven"
        if after.get("name") and after["name"] != name(first):
            text += f", and rename it '{after['name']}'"
        return text
    if kind == "CHOW":
        return (f"Ownership change: create new Bellhaven account for '{p['after']['$new']['name']}'; "
                f"freeze old {short_parent(acct(first).get('parent_name', ''))} account for billing")
    if kind == "LINK_CHOW":
        current = p["targets"][1]
        return (f"Ownership change: link old '{name(first)}' ({short_parent(acct(first).get('parent_name', ''))}) "
                f"to the current owner's account '{name(current)}' "
                f"({short_parent(acct(current).get('parent_name', ''))}); old account kept for billing")
    if kind == "FIELD_FIX":
        fields = [f.replace("billing_", "").replace("_", " ") for f in after if f != "parent_name"]
        return f"Fix {', '.join(fields)} on '{name(first)}' to match the website"
    if kind == "CREATE_NEW":
        new = p["after"]["$new"]
        return (f"Create a new Bellhaven account for '{new['name']}' ({new['billing_street']}, "
                f"{new['billing_city']}): on the website but not in the CRM")
    if kind == "NEEDS_REVIEW":
        return (f"Flag '{name(first)}' ({street(first)}, {acct(first).get('billing_city', '')}) as Needs Review: "
                f"under Bellhaven but not on the website")
    if kind == "CONFIRM_MATCH":
        return (f"Confirm that CRM account '{name(first)}' ({street(first)}) is the website's "
                f"'{site['name'] if site else '?'}': the address can't be compared automatically")
    if kind == "PHONE_FIX":
        return f"Change the phone on '{name(first)}' from {p['before'][first]['phone']} to {after['phone']}"
    return f"Review '{name(first)}'"


def involved_records(p, accounts):
    """(column title, record) for every CRM account the proposal touches or points at."""
    first = p["targets"][0] if p["targets"] else ""
    proposed = {**p["after"].get("$new", {}), "lifetime_revenue": "", "outstanding_ar": ""}
    kind = p["type"]
    if kind == "MARK_DUPLICATE":
        keep = p["after"][first]["duplicate_of_account"]
        return [("This account (duplicate)", accounts.get(first, {})), ("Kept account (survivor)", accounts.get(keep, {}))]
    if kind == "CHOW":
        return [("Old account (frozen)", accounts.get(first, {})), ("New account (to create)", proposed)]
    if kind == "LINK_CHOW":
        return [("Old account (frozen)", accounts.get(first, {})),
                ("Current owner's account", accounts.get(p["targets"][1], {}))]
    if kind == "CREATE_NEW":
        return [("New account (to create)", proposed)]
    return [("CRM account", accounts.get(first, {}))]


def account_column(a):
    return [a.get("name", ""), a.get("billing_street", ""),
            f"{a.get('billing_city', '')}, {a.get('billing_state', '')} {a.get('billing_zip', '')}".strip(", "),
            a.get("phone", ""), short_parent(a.get("parent_name", "")), a.get("status", ""),
            dollars(a["lifetime_revenue"]) if a.get("lifetime_revenue") else "-",
            dollars(a["outstanding_ar"]) if a.get("outstanding_ar") else "-", a.get("care_type", "")]


def site_column(s):
    return [s["name"], s["street"], f"{s['city']}, {s['state']} {s['zip']}", s["phone"], "Bellhaven",
            "-", "-", "-", s["care_offerings"]]


def differs_from_site(row, a, s):
    """True when this account's value for the row disagrees with the website (after normalization)."""
    if row == "Name":
        return normalize_name(a.get("name")) != normalize_name(s["name"])
    if row == "Street":
        return normalize_street(a.get("billing_street")) != normalize_street(s["street"])
    if row == "City / State / Zip":
        return ((a.get("billing_city", "").lower(), a.get("billing_state"), normalize_zip(a.get("billing_zip")))
                != (s["city"].lower(), s["state"], normalize_zip(s["zip"])))
    if row == "Phone":
        return normalize_phone(a.get("phone")) != normalize_phone(s["phone"])
    if row == "Parent":
        return a.get("parent_id") != BELLHAVEN_PARENT_ID
    if row == "Care type":
        return a.get("care_type") not in map_care_offerings(s["care_offerings"])
    return False  # status, revenue, AR: the website has no value to compare


def comparison_table(p, accounts, site):
    """Website vs each CRM account involved. Cells that differ from the website are highlighted."""
    records = involved_records(p, accounts)
    table = pd.DataFrame({"Website": site_column(site) if site else ["(not on website)"] + ["-"] * 8},
                         index=COMPARE_ROWS)
    for title, record in records:
        table[title] = account_column(record)

    def highlight(df):
        colors = pd.DataFrame("", index=df.index, columns=df.columns)
        if site:
            for title, record in records:
                for row in COMPARE_ROWS:
                    if record and differs_from_site(row, record, site):
                        colors.loc[row, title] = "background-color: #fde2e1; color: #8a1c1c; font-weight: bold"
        return colors

    return table.style.apply(highlight, axis=None)


def show_evidence(p, accounts):
    """The evidence string as a checklist, plus any flags as warnings."""
    found = ACCOUNT_EVIDENCE.findall(p["evidence"])
    if found:
        columns = st.columns(len(found))
        for col, (aid, street, zip_ok, city_ok, name_sim, phone_ok) in zip(columns, found):
            mark = lambda ok: "✓" if ok == "Y" else "✗"  # noqa: E731
            col.markdown(f"**{accounts.get(aid, {}).get('name', aid)}**  \n"
                         f"{STREET_TEXT.get(street, street)}  \n"
                         f"Zip matches {mark(zip_ok)}  \n"
                         f"City / state matches {mark(city_ok)}  \n"
                         f"Name similarity {name_sim}%  \n"
                         f"Phone matches {mark(phone_ok)}")
    # Everything else in the evidence ("survivor chosen by: ...", "revenue 0, AR 0", ...) as plain lines.
    for part in p["evidence"].split(" ; "):
        part = part.strip()
        if ACCOUNT_EVIDENCE.search(part) or part.startswith("area_code_state_mismatch"):
            continue
        st.markdown(f"- {part[0].upper() + part[1:]}")
    for flag, explanation in FLAGS.items():
        if flag in p["evidence"]:
            detail = re.search(r"area_code_state_mismatch \(([^)]*)\)", p["evidence"]) if "area_code" in flag else None
            st.warning(f"{explanation}" + (f" ({detail.group(1)})" if detail else ""))


def sop_sentence(p, accounts):
    """One sentence on which SOP path applies and why (CHOW, LINK_CHOW, REPARENT only)."""
    old = accounts.get(p["targets"][0], {})
    revenue, ar = dollars(old.get("lifetime_revenue")), dollars(old.get("outstanding_ar"))
    if p["type"] == "CHOW":
        return f"Revenue {revenue} and AR {ar} > 0 → old account frozen, new account created (SOP)"
    if p["type"] == "LINK_CHOW":
        return (f"Revenue {revenue} and AR {ar} > 0 → old account frozen for billing and linked to the "
                f"current owner's existing account (SOP)")
    return f"Revenue {revenue}, AR {ar}: not both > 0 → account moved under Bellhaven in place (SOP)"


def changes_table(p, accounts):
    """Before -> after on EXISTING accounts, changed fields only.
    (A new account's values are already in the comparison table's 'New account (to create)' column.)"""
    rows = []
    for key, fields in p["after"].items():
        for field, new in fields.items():
            if key in ("match_override", "review") or key.startswith("$"):
                continue
            old = p["before"].get(key, {}).get(field, accounts.get(key, {}).get(field, ""))
            if str(old) != str(new):
                show = lambda v: (account_label(v, accounts) if v in accounts or str(v).startswith("$")  # noqa: E731
                                  else v)  # ids -> names
                rows.append({"account": account_label(key, accounts), "field": field,
                             "before": show(old) or "(empty)", "after": show(new)})
    return pd.DataFrame(rows)


def parse_result(r):
    """A stored result as a dict. NULL in SQLite arrives as None, or as NaN (a float) once in pandas."""
    return json.loads(r) if isinstance(r, str) and r.strip() else {}


def note_lines(p):
    today = date.today().isoformat()
    return [(op["path"], fill_note(op["append_note"], today)) for op in p["operations"] if op.get("append_note")]


# ---------------------------------------------------------------------------
# Actions
# ---------------------------------------------------------------------------
def approve(p, reviewer):
    """The ONLY place that writes to the CRM. Writes are enabled for this one call."""
    store = Store()
    client = CRMClient(allow_writes=True)
    result = apply(p, client, dry_run=False, store=store, verbose=False)
    error = "; ".join(result["problems"]) or None
    store.record_attempt(p["proposal_id"], reviewer, result, error)
    if result["status"] == "applied":
        store.decide(p["proposal_id"], "approved", reviewer)
        store.record_result(p["proposal_id"], result, None)
    # Any other status (stale / failed / verify_failed) is NOT a decision: the card stays with its error.
    st.session_state.setdefault("recent", []).insert(0, (p, result))


def reject(p, reviewer, reason):
    Store().decide(p["proposal_id"], "rejected", reviewer, reason)
    st.session_state.setdefault("recent", []).insert(0, (p, {"status": "rejected", "reason": reason}))


# ---------------------------------------------------------------------------
# UI
# ---------------------------------------------------------------------------
def sidebar(pending):
    st.sidebar.header("Review queue")
    reviewer = st.sidebar.text_input("Reviewer", value="Max")
    counts = pd.Series([p["type"] for p in pending], dtype=str).value_counts()
    st.sidebar.dataframe(pd.DataFrame({"pending": [int(counts.get(t, 0)) for t in TYPE_ORDER]}, index=TYPE_ORDER),
                         width="stretch")

    if st.sidebar.button("Run pipeline"):
        with st.spinner("Pulling CRM (GET only), scraping site, matching, proposing..."):
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                run_pipeline(fetch=True)
        st.session_state["pipeline_log"] = out.getvalue()
        st.rerun()
    if "pipeline_log" in st.session_state:
        with st.sidebar.expander("Last pipeline run"):
            st.code(st.session_state["pipeline_log"].split("== Pipeline summary ==")[-1])

    if st.sidebar.button("Run health checks"):
        with st.spinner("Reading accounts from the CRM (GET only)..."):
            raw, _ = load_accounts()
            results = run_checks(raw, overrides=Store().get_overrides())
        st.session_state["checks"] = pd.DataFrame({"check": [n for n, _ in results],
                                                   "fails": [len(f) for _, f in results]})
    if "checks" in st.session_state:
        st.sidebar.dataframe(st.session_state["checks"], hide_index=True, width="stretch")
    return reviewer


def show_recent(accounts):
    """Results of this session's last few Approve / Reject clicks."""
    for p, result in st.session_state.get("recent", [])[:5]:
        label = f"{p['type']} {p['proposal_id']}"
        status = result["status"]
        if status == "applied":
            st.success(f"{label}: applied and verified.")
            new_ids = result.get("new_ids") or {}
            ids = [(t, accounts.get(t, {}).get("name", "")) for t in p["targets"]]
            ids += [(i, p["after"].get(k, {}).get("name", "new account")) for k, i in new_ids.items()]
            st.markdown("**View in CRM browser:** search for these account ids to see the change and the new note:\n"
                        + "\n".join(f"- {name}: `{aid}`" for aid, name in ids))
            with st.expander("Values read back from the CRM"):
                st.json(result.get("verified", {}))
        elif status == "rejected":
            st.info(f"{label}: rejected. {result.get('reason') or ''}")
        else:
            st.error(f"{label}: {status}. " + "; ".join(result["problems"]))


def card(p, accounts, website, reviewer):
    pid = p["proposal_id"]
    site = website.get(p["website_slug"])
    with st.container(border=True):
        st.markdown(f":{BADGE_COLOR[p['type']]}-background[**{p['type']}**] &nbsp; "
                    f"**{headline(p, accounts, site)}**")
        ids = [t for t in p["targets"]]
        if p["type"] == "MARK_DUPLICATE":
            ids.append(p["after"][p["targets"][0]]["duplicate_of_account"])
        st.caption(f"Proposal {pid} · account ids: {', '.join(ids) or 'new account'}")
        if site:
            st.markdown(f"Website: [{site['name']}]({site['source_url']})")

        st.dataframe(comparison_table(p, accounts, site), width="stretch")
        if site:
            st.caption("Red cells differ from the website.")

        st.markdown("**Evidence**")
        show_evidence(p, accounts)

        if p["type"] in ("CHOW", "LINK_CHOW", "REPARENT"):
            st.info(sop_sentence(p, accounts))

        changes = changes_table(p, accounts)
        if len(changes):
            st.markdown("**What changes**")
            st.dataframe(changes, hide_index=True, width="stretch")
        if "$new" in p["after"]:
            st.markdown("**New account:** created with the values in the 'New account (to create)' column above.")
        if p["type"] == "CONFIRM_MATCH":
            st.markdown("**What changes:** nothing in the CRM. Approving saves this match so future runs use it.")

        for path, line in note_lines(p):
            st.markdown(f"**Note appended to** `{path}`:")
            st.code(line, language=None, wrap_lines=True)

        with st.expander("Raw requests"):
            if not p["operations"]:
                st.write("No CRM request.")
            for op in p["operations"]:
                body = dict(op["body"])
                if op.get("append_note"):
                    body["note"] = "<existing note>\\n" + fill_note(op["append_note"], date.today().isoformat())
                st.code(f"{op['method']} {BASE_URL}{op['path']}\n{json.dumps(body, indent=2)}", language=None)

        last = Store().last_attempt(pid)
        if last and last["status"] != "applied":
            st.error(f"Last approve attempt ({last['attempted_at']}, {last['reviewer']}): {last['status']}. "
                     f"{last['error'] or ''}")
            if parse_result(last["result"]).get("new_ids"):
                st.warning("That attempt created a new account before failing. Check the CRM before retrying.")

        left, right = st.columns([1, 2])
        if left.button("Approve", key=f"approve_{pid}", type="primary"):
            approve(p, reviewer)
            st.rerun()
        reason = right.text_input("Reject reason (optional)", key=f"reason_{pid}")
        if right.button("Reject", key=f"reject_{pid}"):
            reject(p, reviewer, reason)
            st.rerun()


def decided_tab():
    store = Store()
    decisions = pd.DataFrame(store.all_decisions())
    if decisions.empty:
        st.write("No decisions yet.")
    else:
        decisions["applied result"] = decisions["result"].map(lambda r: parse_result(r).get("status", ""))
        st.dataframe(decisions[["decided_at", "reviewer", "decision", "proposal_id", "reason", "applied_at",
                                "applied result", "error"]], hide_index=True, width="stretch")
    attempts = pd.DataFrame(store.all_attempts())
    if not attempts.empty:
        st.subheader("Approve attempts")
        st.dataframe(attempts, hide_index=True, width="stretch")


def main():
    st.set_page_config(page_title="Bellhaven sync review", layout="wide")
    st.title("Bellhaven sync review")
    st.caption("Nothing writes to the CRM except the Approve button. The pipeline, health checks and this "
               "page only read (GET). Approve applies one proposal, then re-reads the CRM to verify it.")

    pending = sorted(Store().pending_latest(), key=sort_key)
    reviewer = sidebar(pending)
    accounts, website = load_lookups()

    pending_tab, done_tab = st.tabs([f"Pending ({len(pending)})", "Decided"])
    with pending_tab:
        show_recent(accounts)
        types = [t for t in TYPE_ORDER if any(p["type"] == t for p in pending)]
        chosen = st.multiselect("Filter by type", types, default=types)
        for p in pending:
            if p["type"] in chosen:
                card(p, accounts, website, reviewer)
    with done_tab:
        decided_tab()


main()
