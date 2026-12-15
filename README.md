# bellhaven-sync

**Demo video:** [Watch the demo (Loom)](https://www.loom.com/share/2edc31db28da4682ac698308ae9b1c7d)  
**Writeup:** [docs/WRITEUP.md](docs/WRITEUP.md)  
**Result:** all nine CRM health checks at zero after review; re-runs propose nothing new.

Keeps a CRM's account hierarchy in sync with the public website of "Bellhaven Senior Living" (a fictional
operator). It finds the communities on the website, matches them to CRM accounts by address, and proposes
fixes: re-parenting, renames, duplicates, change-of-ownership (CHOW) records and new accounts. A human
approves each fix in a small review app. Nothing writes to the CRM without that approval.

## Setup

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
cp .env.example .env        # then put the API token in CRM_TOKEN
```

## How to run

| What | Command |
|---|---|
| Pipeline (read-only: pull, scrape, match, propose, store) | `.venv/bin/python -m src.pipeline` (`--offline` reuses saved data) |
| Review app (the only thing that writes, via Approve) | `.venv/bin/streamlit run app.py` |
| Dry run of every proposal → `data/DRY_RUN.md` | `.venv/bin/python -m src.dry_run` |
| CRM health checks → `data/checks_<timestamp>.md` | `.venv/bin/python -m src.checks` (`--accounts <csv>` for a saved file) |
| Tests (no network) | `.venv/bin/python -m pytest` |

## How it works

A file-by-file guide with "edit here" pointers is in [docs/HOW_IT_WORKS.md](docs/HOW_IT_WORKS.md).

**Pull.** `src/pull_crm.py` pages through `GET /accounts` and `GET /contacts` and saves the raw JSON and a flat CSV. Only GET requests are used.

**Scrape.** `src/scrape_site.py` collects community links from the homepage *and* every directory page. Bellhaven Meadows of Findlay is only linked from the homepage. It then reads each detail page (name, address, care offerings, administrator, phone).

**Normalize.** `src/normalize.py` parses each street with `usaddress` and standardizes suffixes, directionals and units with USPS Publication 28 dictionaries (`src/usps_abbrev.py`). "1120 West Main Street" and "1120 W Main St" become the same key. PO boxes are flagged as "not comparable".

**Match and classify.** `src/match.py` compares every website location with every live CRM account and classifies each one: CONFIRMED, NEEDS_FIX, DUPLICATE_CLUSTER, NEW, AMBIGUOUS, or (for CRM accounts) NOT_ON_SITE. The output is `data/clean/match_report.csv` and `data/MATCH_REPORT.md`.

**Propose.** `src/proposals.py` turns report rows into proposals. Each one carries the exact API calls, the before and after values, the evidence, and the note text.

**Store.** `src/store.py` keeps proposals, decisions, approve attempts and manual match overrides in SQLite (`data/decisions.db`).

**Review and execute.** `app.py` shows the queue. Approve calls `src/executor.py`, which re-reads the account, refuses if anything changed (stale), runs the calls, then re-reads again to verify they landed.

**Check.** `src/checks.py` runs nine deterministic health checks on the CRM. It is a report only.

## Matching approach

- **Address beats name.** Names change when a community is acquired. Addresses don't. A website location matches a CRM account when the normalized street is identical AND (zip OR city+state) matches.
- **Name and phone are evidence only.** They never make a match on their own. Amberly Manor is a good example: the website lists one in Hudson, OH, and the CRM has one with the same name in Colorado Springs, CO. Those are different places.
- **AMBIGUOUS for what the rules can't settle.** Examples: a street that can't be compared (a PO box), a near-miss street number, an Inactive-only match, or one account matching two sites. A human confirms these. A confirmed match is saved as a manual override.
- **Duplicates.** When several live accounts sit at one address, one survivor is kept. The survivor is chosen by the first rule that separates them:
  1. already under the Bellhaven parent
  2. lifetime revenue > 0
  3. holds a contact who is the website's administrator
  4. care type matches the website
  5. phone matches the website
  6. acquired-parent priority (Harborview over Cedar Trail, per /about)
  7. lowest account_id

  The evidence records which rule decided.
- **Deterministic.** Everything is sorted by stable keys, so two runs produce identical files. A test checks this.

## SOP handling

Every parent change goes through one function, `sop_path(revenue, ar)`:

- **REPARENT** unless the account has both lifetime revenue > 0 and outstanding AR > 0. The account's `parent_id` is changed in place (plus its name, if the website uses a different one).
- **CHOW** when both are > 0. The old account is frozen for billing. A **new** account is created under Bellhaven from website data. The old account gets exactly one change, `chow_current_account = <new id>`: no parent, note, status or phone change.
- **LINK_CHOW** applies when the current owner's account already exists at the same address. The old account gets only `chow_current_account = <existing id>`. The current account gets a note naming its predecessor.

Every note this tool writes has one format and is **appended**, never overwritten:
`[YYYY-MM-DD bellhaven-sync] field: old -> new; field: old -> new. Source: <url>. Reason: <sentence>.`
The date is filled in at apply time, not when the proposal is made.

## Re-run safety

- **Stable ids.** A proposal's id is a hash of its type, target and intended after-values. Re-running the pipeline on the same data produces the same ids, so the second run reports **0 new proposals**.
- **Rejected stays rejected.** The queue shows only proposals with no decision. A rejection only comes back if the data changes, because then the proposal (and its id) is different.
- **Historical records are skipped.** Accounts with `chow_current_account` or `duplicate_of_account` set are excluded from matching, clustering and checks. A test applies every proposal to a fake CRM, regenerates, and gets zero new proposals.
- **Stale check.** Before writing, the executor re-reads each target. If the "before" values no longer hold, it writes nothing.
- **Failed approvals stay in the queue.** A stale or failed approve is recorded as an attempt with its error. It is not recorded as a decision, so the proposal stays visible.

## Decisions I made

- **Kettering tiebreak.** Three live accounts sit at 3313 Wilmington Pike: one independent, one under Cedar Trail, one under Harborview. They tie on every data rule: no revenue, no administrator contact, same care type, no phone match. The /about page says *all* Harborview communities joined in 2025 but only *select* Cedar Trail ones did in 2026. So Kettering Care Centre (Harborview) survives, is re-parented and renamed "Bellhaven of Kettering", and the other two are marked duplicates of it.
- **Sandusky LINK_CHOW.** Bellhaven of Sandusky (revenue 130,000, AR 5,200) is not on the website. Millstone Care of Sandusky is live at the same address under another parent. That looks like the facility changed hands, so the old account is linked to Millstone with `chow_current_account` rather than closed or moved.
- **Ashtabula PO box.** The CRM billing street is "PO Box 517", so the address can't be compared, but name, zip, city and phone all match the website. It goes to CONFIRM_MATCH: a human approves, and the match is saved as an override. A PO-box billing street is never treated as a field to "fix".
- **Needs Review for Alliance and Coldwater.** Both are under Bellhaven, Active, and not on the website, with no revenue or AR. They are not closed, because a website can be incomplete. Their status is set to "Needs Review" with a note, so someone can check. The API schema doesn't document allowed status values, so "Needs Review" is unverified until the first real approve.
- **Phones are their own low-priority proposals.** They are never bundled with other changes, never proposed for frozen (CHOW) or duplicate accounts, and sorted last. 13 of 15 website phones have an area code from a different state than the facility, so each one is flagged `area_code_state_mismatch`. I expect most to be rejected.

## Schedule

- **Local:** `deploy/crontab.txt` runs the pipeline daily at 6:00 AM and logs to `logs/pipeline.log`. It only generates proposals.
- **GitHub Actions:** `.github/workflows/daily.yml` runs the pipeline and dry run daily, using the `BH_TOKEN` repository secret. It uploads `DRY_RUN.md` and the match report as artifacts. `decisions.db` is local state; in production it would live in a shared database so the workflow and the review app see the same decisions.

## How I used AI tools

I used Claude in two roles. One chat was my planner and reviewer: reading the brief, exploring the data, deciding rules, writing prompts, and checking each phase's output before moving on. Claude Code was the builder, working in phases with hard stops: read-only data pull, matching report, a dry run of every proposed API call, then the review app. Nothing wrote to the CRM until I'd read the dry run, and I approved the first five writes one at a time to confirm each field type worked.

To check its work: 34 pytest tests (SOP routing, CHOW touching exactly one field on the old account, a re-run producing zero new proposals, stable proposal ids), a regression diff when I swapped in the USPS normalizer (zero changed rows), and the health checker as an end-state check. Two things broke along the way and got fixed: the tests originally read live data, so they failed once the pipeline refreshed it (moved to frozen fixtures), and a commit went through with failing tests because the output was piped (tests now run unpiped and must pass before any commit).

## What I'd build next

- Move contacts from inactive duplicates to the account we kept. Owosso's admissions director is still on the inactive record.
- A same-address guard. One address can hold two facilities (a campus with separate nursing and assisted living operators) or a shared corporate billing office. I'd route same-address clusters with different care types, unit numbers or operators to review instead of marking them duplicates, and match on a physical address field rather than billing address where one exists.
- General hygiene checks beyond this dataset: required fields, zip/state/phone formats, parent links that point nowhere or loop, and active contacts on inactive accounts. My nine checks were built around this data's problems.
- A shared database for decisions, so the scheduled job and the review app see the same state.
- A CRM view that hides CHOW'd accounts from sales lists, so reps don't see two of the same facility.
- For facilities that left the site, check other operators' sites to find the new owner.
- A phone source of record, such as CMS provider data for skilled nursing, or last-modified dates, before proposing phone changes.
