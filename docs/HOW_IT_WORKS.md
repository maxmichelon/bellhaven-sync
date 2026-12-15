# How it works

My own cheat sheet. Files in the order they were built. Line numbers are as of Phase 3.

The big picture: **pull CRM → scrape site → normalize → match → classify → propose → store → review in app.py → execute.**
Nothing writes to the CRM except the Approve button in `app.py`. It is the only place that builds `CRMClient(allow_writes=True)` and calls `apply(..., dry_run=False)`.

---

## 1. `src/crm_client.py`

Talks to the CRM API with the bearer token from `.env`. Reads are free. Writes are blocked unless `allow_writes=True` is passed explicitly.

- `get(path, params)`: one GET, returns JSON.
- `get_all(path)`: pages through a list endpoint until `total` is reached.
- `CRMClient`: the object the executor uses. `get()` always works. `post()` and `patch()` raise unless `allow_writes=True`.

**If asked to change…**
- the API base URL → `BASE_URL` (line 12)
- the write safety switch → `CRMClient.__init__` / `_write` (lines 29–47)

## 2. `src/pull_crm.py`

Pulls every account and contact into `data/raw/*.json` and flattens accounts into `data/clean/accounts.csv`. It also prints a profile: field list, status counts, the parents, and the watch-list names.

- `main()`: GET /me, GET /accounts (all pages), GET /contacts, save, print the profile.

## 3. `src/scrape_site.py`

Collects community links from the homepage **and** every directory page (follows "Next"), then visits each detail page. The homepage matters because Findlay only appears there.

- `collect_links()`: homepage links + directory links, deduplicated.
- `parse_detail(url)`: name, address, care offerings, administrator, phone, history text.
- `parse_address(dd)`: splits "street<br>City, ST 12345".

**If asked to change…** the politeness delay → `DELAY_SECONDS` (line 19).

## 4. `src/usps_abbrev.py`

Plain dictionaries from USPS Publication 28: street suffixes (Appendix C1), directionals, and secondary unit designators (Appendix C2). `LOCAL_SUFFIX_ADDITIONS` holds spellings Pub 28 doesn't have but our CRM uses ("Pk" → pike).

- `SUFFIX_LOOKUP`: any spelling → the standard abbreviation.

**If asked to change…**
- add a suffix spelling → `STREET_SUFFIXES` (line 13), or `LOCAL_SUFFIX_ADDITIONS` (line 219) if it isn't in Pub 28
- directionals → `DIRECTIONALS` (line 223)
- unit words that get dropped → `SECONDARY_UNITS` (line 234)

## 5. `src/normalize.py`

Turns messy text into keys we can compare. Streets are parsed into parts by `usaddress`, and each part is standardized with the Pub 28 dictionaries.

- `parse_street(s)` → `{key, po_box, fallback}`. The key is number + pre-direction + name + suffix + post-direction, with units dropped.
- `normalize_street(s)`: just the key.
- `_fallback_key(s)`: the old word-by-word method, used only if usaddress can't parse. The evidence then shows `parse_fallback`.
- `normalize_name(s)`: lowercases and strips punctuation; & → and, rehab → rehabilitation, centre → center, health care → healthcare; drops a leading "the".
- `normalize_zip`, `normalize_phone`, `map_care_offerings`.

**If asked to change…**
- which address parts make up the street key → `KEY_PARTS` (line 21)
- name rules → `normalize_name` (line 107)
- website care label → CRM care_type mapping → `CARE_MAP` (line 14)

## 6. `src/match.py`

Compares every website location to every live CRM account, scores the evidence, and decides MATCH / not. Then it classifies each row (CONFIRMED, NEEDS_FIX, DUPLICATE_CLUSTER, NEW, AMBIGUOUS, NOT_ON_SITE) and writes `match_report.csv`.

- `prepare_accounts` / `prepare_website`: add the normalized columns. Also flag `is_parent` and `is_historical`.
- `live_pool(accounts)`: what can be matched. That excludes parents and **historical** accounts (CHOW'd or already marked duplicate).
- `street_match(site, acct)`: exact / number_fuzzy / no_street (PO box or blank) / none.
- `score(...)`: separate pieces of evidence: street, zip, city+state, name similarity, phone, parse_fallback, override.
- `is_match(s)`: **the match rule.**
- `field_diffs(site, acct)`: which differences count (name, parent, zip, street; a PO-box street is never a diff).
- `choose_survivor(...)`: picks a cluster's survivor and says which rule decided.
- `sop_path(revenue, ar)`: CHOW if both > 0, else REPARENT. Null counts as 0.
- `classify_site(...)`: one website location → one report row.
- `build_report(...)`: all rows, sorted so that two runs give identical output.

**If asked to change…**
- **the match rule** → `is_match` (line 202). Today: exact street AND (zip OR city+state), or a manual override.
- what counts as a candidate → `is_candidate` (line 198)
- the near-miss street threshold → `STREET_FUZZY_MIN` (line 39)
- the name lookalike / PO-box AMBIGUOUS threshold → `NAME_LOOKALIKE_MIN` (line 43)
- **survivor order** → `SURVIVOR_RULES` (line 63). The order of the list is the priority. Each rule scores higher-is-better (True/False count as 1/0). Lowest account_id breaks a full tie.
- **acquired-parent tiebreak** (Harborview 2 > Cedar Trail 1 > others 0, cites /about) → `ACQUIRED_PARENT_PRIORITY` (line 52), with its evidence wording in `ACQUIRED_PARENT_LABEL` (line 56)
- **SOP routing** (CHOW vs REPARENT) → `sop_path` (line 231)
- which diffs count → `field_diffs` (line 238)
- **re-run skip** (CHOW'd / duplicate accounts ignored) → `is_historical` in `prepare_accounts` (line 103) and `live_pool` (line 163)
- which parents are in scope for NOT_ON_SITE → `IN_SCOPE_PARENT_IDS` (line 35)

## 7. `src/report.py`

Formatting only. It turns the report DataFrame into `data/MATCH_REPORT.md`: counts, every non-CONFIRMED row, draft notes, and a close-look section with revenue/AR.

- `write_markdown(df, website, accounts, matches)`: writes the file.
- `focus_section(...)`: one block per place in `FOCUS` (line 10).

## 8. `src/checks.py`

A deterministic CRM health report: nine small checks, each returning failing ids with a reason. It always exits 0 and saves `data/checks_<timestamp>.md`. Historical accounts are skipped by every check except C7 and C8, which validate those links. Manual overrides count as matches.

- `run_checks(raw_accounts, website_csv, overrides)`: runs all nine.
- `CHECKS` (line 149): the list of (name, function). Add or remove checks here.

**If asked to change a check:**
- C1 duplicate_address → line 48
- C2 brand_parent_mismatch → line 61
- C3 orphan_on_site → line 68
- C4 site_location_missing → line 76
- C5 bellhaven_not_on_site → line 87 (skips Needs Review via `active()`, and CHOW'd via `live_pool`)
- C6 field_mismatch → line 98 (reuses `match.field_diffs`)
- C7 duplicate_link_integrity → line 110
- C8 chow_link_integrity → line 125
- C9 parent_name_consistency → line 138 (skips historical via `not_historical()`)
- what "active" means for checks → `active()` (line 30)

## 9. `src/store.py`

SQLite at `data/decisions.db` (gitignored) with four tables: proposals, decisions, attempts, match_overrides. The queue is "proposals with no decision". A rejected proposal keeps its id, so it stays rejected until the data changes.

- `upsert_proposals(list)`: inserts new ones, bumps `last_seen` on known ones, returns the NEW ids.
- `pending(ids)`: the review queue for given ids. `pending_latest()`: the queue for the latest pipeline run; this is what the app shows.
- `decide(id, 'approved'|'rejected', reviewer, reason)`, `record_result(id, result, error)`.
- `record_attempt(...)`, `last_attempt(id)`: every Approve click. A failed or stale one is recorded here but not as a decision, so the card stays in the queue.
- `save_override(slug, account_id)`, `get_overrides()`.

## 10. `src/proposals.py`

Turns report rows into proposals: the exact API calls, the before/after values, the evidence and the note. One small function per type, plus a router that decides which types a row gets.

- `proposals_for_row(...)` (line 296): **the router.** Classification → proposal types.
- `fixes_for_matched_account(...)` (line 286): **SOP routing** for a matched account: CHOW, else REPARENT, else FIELD_FIX, plus PHONE_FIX when allowed.
- `chow`, `link_chow`, `reparent`, `field_fix`, `mark_duplicate`, `create_new`, `needs_review`, `confirm_match`, `ambiguous`, `phone_fix`: one per type.
- `format_note(changes, source, reason)` (line 70): **the one note format.** `[<date> bellhaven-sync] field: old -> new; … Source: url. Reason: sentence.`
- `proposal_id(type, target, after)` (line 59): **the stable id.** A hash of type + target + sorted after-values. The note wording is not part of it.

**If asked to change…**
- **the phone rule** → `phone_fix` (line 264). Who never gets one: the CHOW branch in `fixes_for_matched_account` and the loser loop in `proposals_for_row`. The area codes are in `AREA_CODES` (line 40).
- queue order (phone last) → `TYPE_ORDER` (line 34)
- what a new account looks like (CHOW / CREATE_NEW) → `new_account_body` (line 125)
- when a duplicate loser becomes AMBIGUOUS instead → the loser loop in `proposals_for_row`
- LINK_CHOW vs NEEDS_REVIEW for not-on-site accounts → the `NOT_ON_SITE` branch in `proposals_for_row`
- what LINK_CHOW writes (old account: only `chow_current_account`; current account: a note-only PATCH naming its predecessor) → `link_chow` (line 182)
- the note format → `format_note` (line 70)
- **the proposal_id** → `proposal_id` (line 59)

## 11. `src/executor.py`

Applies one proposal: stale check → operations in order → verify → record. In dry-run it only prints/returns the requests.

- `apply(proposal, client, dry_run=True, store=None)` (line 68): the whole flow. On success `result['verified']` holds the values read back.
- `check_before(...)` (line 38): re-GETs targets. If any "before" value changed, the status is `stale` and nothing is written.
- `verify_after(...)` (line 50): re-GETs and confirms every "after" value. This includes `parent_name`, and that our note line is at the end of the note.
- `append_note` (line 28): existing note + newline + new line. Never overwrites.
- `fill_note` (line 24): `<date>` → today. This happens at apply time, not at proposal time.

**If asked to change…** how notes are joined → `append_note`. What counts as stale → `check_before`.

## 12. `src/pipeline.py`

One command: `python -m src.pipeline` (add `--offline` to skip pull and scrape). It runs pull → scrape → match → proposals → store and prints new / already decided / pending counts.

- `run(fetch, store)`: the whole thing. The second run in a row prints `New proposals: 0`.

## 13. `src/dry_run.py`

`python -m src.dry_run` runs every current proposal through `apply(dry_run=True)` with a client whose writes are disabled. It writes `data/DRY_RUN.md`, grouped by type.

## 14. `app.py` (Streamlit review app)

The review screen: `streamlit run app.py`. It shows the latest run's pending proposals as cards, and it is the **only** place that writes to the CRM: the Approve button.

- `main()`: caption, sidebar, then two tabs: Pending (filterable by type) and Decided.
- `sidebar(pending)`: pending count per type, reviewer name, **Run pipeline** (read-only), **Run health checks** (live GET, fail count per check).
- `card(p, ...)`: one proposal, laid out for a data analyst rather than a developer:
  - `headline()`: one plain-English sentence per type ("Move 'X' from Harborview Care Group to Bellhaven"), names not ids; ids go in the caption under it.
  - `comparison_table()`: Website vs every CRM account involved (duplicate + survivor, old + new, ...). Cells that differ from the website (after normalization, `differs_from_site()`) are highlighted.
  - `show_evidence()`: the evidence string parsed into a checklist per account (street / zip / city-state / name similarity / phone), other facts as bullets, and `FLAGS` as warnings.
  - `sop_sentence()`: one line for CHOW / LINK_CHOW / REPARENT, e.g. "Revenue $84,000 and AR $12,400 > 0 → old account frozen, new account created (SOP)".
  - then what changes on existing accounts, the exact note line, raw requests, the last failed attempt, and Approve / Reject.
- `approve(p, reviewer)`: builds `CRMClient(allow_writes=True)` for this one call, then runs `executor.apply(dry_run=False)`. Only status `applied` is saved as an approved decision. Stale, failed or verify_failed are saved as attempts and the card stays with the error.
- `reject(p, reviewer, reason)`: saves a rejected decision with the optional reason.
- `show_recent()`: results of this session's clicks; after a successful approve it lists the account ids to look up in the CRM browser.
- `decided_tab()`: all decisions (time, reviewer, decision, reason, applied result, error) plus all approve attempts.

**If asked to change…**
- which flags get a yellow warning, and their wording → `FLAGS` (top of file)
- the SOP one-liner → `sop_sentence`
- a card's headline → `headline`
- what counts as success on Approve → `approve`

## 15. Schedule (`deploy/crontab.txt`, `.github/workflows/daily.yml`)

The cron line runs `python -m src.pipeline` daily at 6:00 AM local and logs to `logs/pipeline.log`. The GitHub workflow does the same on a UTC cron with `BH_TOKEN` from repo secrets, runs the dry run, and uploads `DRY_RUN.md` and the match report. Both only generate proposals. `decisions.db` is local, so in production it would be a shared database.

## 16. Tests (`tests/`)

- `fixtures/`: frozen copies of the Phase 0 data (accounts, website, contacts from commit adb4c98). Tests read only these, never `data/`, so a live pipeline run can't change test results.
- `helpers.py`: `FakeClient` (an in-memory CRM that records every call) and `proposals_for(records)`.
- `test_normalize.py`: street equivalences, units, PO box, fallback, name rules.
- `test_sop.py`: the four `sop_path` cases.
- `test_determinism.py`: two report runs are byte-identical.
- `test_proposals.py`: CHOW order and the old-account body, LINK_CHOW (old account body + note-only PATCH on the current one), Kettering survivor by acquired-parent priority, REPARENT paths, MARK_DUPLICATE, loser → AMBIGUOUS, phone rules, note format, append-only notes, stable ids, dry run writes nothing, stale check.
- `test_store.py`: apply everything to the fake CRM, then regenerate → 0 new proposals. A rejected proposal is not re-queued.
