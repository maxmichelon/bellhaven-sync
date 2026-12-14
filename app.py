"""Bellhaven sync review app.

Run:  streamlit run app.py

Everything here is read-only EXCEPT the Approve button, which calls executor.apply() with a client
that has writes enabled for that one call.
"""
import contextlib
import io
import json
from datetime import date

import pandas as pd
import streamlit as st

from src.checks import load_accounts, run_checks
from src.crm_client import BASE_URL, CRMClient
from src.executor import apply, fill_note
from src.match import ACCOUNTS_CSV, WEBSITE_CSV, money
from src.pipeline import run as run_pipeline
from src.proposals import TYPE_ORDER
from src.store import Store

FLAG_WORDS = ["area_code_state_mismatch", "survivor chosen by: lowest account_id", "parse_fallback", "manual_override"]
BADGE_COLOR = {"CHOW": "red", "LINK_CHOW": "red", "REPARENT": "orange", "FIELD_FIX": "blue",
               "MARK_DUPLICATE": "violet", "CREATE_NEW": "green", "NEEDS_REVIEW": "orange",
               "CONFIRM_MATCH": "gray", "AMBIGUOUS": "gray", "PHONE_FIX": "gray"}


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


def account_label(account_id, accounts):
    if account_id.startswith("$"):
        return "new account"
    return f"{accounts.get(account_id, {}).get('name', '?')} ({account_id})"


def changes_table(p, accounts):
    """Before -> after, changed fields only."""
    rows = []
    for key, fields in p["after"].items():
        for field, new in fields.items():
            if key in ("match_override", "review"):
                old = ""
            elif key.startswith("$"):
                old = "(new account)"
            else:
                old = p["before"].get(key, {}).get(field, accounts.get(key, {}).get(field, ""))
            if str(old) != str(new):
                rows.append({"account": account_label(key, accounts) if key not in ("match_override", "review")
                             else key, "field": field, "before": old or "(empty)", "after": new})
    return pd.DataFrame(rows)


def sop_explanation(p, accounts):
    if not p["sop_path"]:
        return ""
    acct = accounts.get(p["targets"][0], {})
    revenue = money(float(acct.get("lifetime_revenue") or 0))
    ar = money(float(acct.get("outstanding_ar") or 0))
    if p["type"] == "LINK_CHOW":
        return f"Revenue {revenue} and AR {ar} > 0: old account frozen, linked to the existing current-owner account"
    if p["sop_path"] == "CHOW":
        return f"Revenue {revenue} and AR {ar} > 0: old account frozen, new account created"
    return f"Revenue {revenue}, AR {ar}: not both > 0, so the account is moved under Bellhaven in place"


def note_lines(p):
    today = date.today().isoformat()
    return [(op["method"], op["path"], fill_note(op["append_note"], today))
            for op in p["operations"] if op.get("append_note")]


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
# UI pieces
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


def show_recent():
    for p, result in st.session_state.get("recent", [])[:5]:
        label = f"{p['type']} {p['proposal_id']}"
        status = result["status"]
        if status == "applied":
            st.success(f"{label}: applied and verified.")
            st.json(result.get("verified", {}), expanded=False)
        elif status == "rejected":
            st.info(f"{label}: rejected. {result.get('reason') or ''}")
        else:
            st.error(f"{label}: {status}. " + "; ".join(result["problems"]))


def card(p, accounts, website, reviewer):
    pid = p["proposal_id"]
    with st.container(border=True):
        st.markdown(f":{BADGE_COLOR[p['type']]}-background[**{p['type']}**] &nbsp; `{pid}`")
        targets = ", ".join(account_label(t, accounts) for t in p["targets"]) or "new account"
        st.markdown(f"**Account:** {targets}")
        site = website.get(p["website_slug"])
        if site:
            st.markdown(f"**Website:** [{site['name']}]({site['source_url']})")
        else:
            st.markdown("**Website:** not on the Bellhaven website")

        table = changes_table(p, accounts)
        if len(table):
            st.dataframe(table, hide_index=True, width="stretch")
        if p["sop_path"]:
            st.markdown(f"**SOP path:** {p['sop_path']}: {sop_explanation(p, accounts)}")
        st.markdown(f"**Evidence:** {p['evidence']}")
        for flag in FLAG_WORDS:
            if flag in p["evidence"]:
                st.warning(f"Flag: {flag}")

        notes = note_lines(p)
        if notes:
            for method, path, line in notes:
                st.markdown(f"**Note appended to** `{path}`:")
                st.code(line, language=None, wrap_lines=True)
        else:
            st.markdown("**Note:** none")

        with st.expander("Raw requests"):
            if not p["operations"]:
                st.write("No CRM request. " + ("Approving saves a manual match override."
                                               if p.get("on_approve") else "Review only."))
            for op in p["operations"]:
                body = dict(op["body"])
                if op.get("append_note"):
                    body["note"] = "<existing note>\\n" + fill_note(op["append_note"], date.today().isoformat())
                st.code(f"{op['method']} {BASE_URL}{op['path']}\n{json.dumps(body, indent=2)}", language=None)

        last = Store().last_attempt(pid)
        if last and last["status"] != "applied":
            st.error(f"Last approve attempt ({last['attempted_at']}, {last['reviewer']}): {last['status']}. "
                     f"{last['error'] or ''}")
            if json.loads(last["result"] or "{}").get("new_ids"):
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
        decisions["applied result"] = decisions["result"].map(
            lambda r: json.loads(r).get("status", "") if r else "")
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
        show_recent()
        types = [t for t in TYPE_ORDER if any(p["type"] == t for p in pending)]
        chosen = st.multiselect("Filter by type", types, default=types)
        for p in pending:
            if p["type"] in chosen:
                card(p, accounts, website, reviewer)
    with done_tab:
        decided_tab()


main()
