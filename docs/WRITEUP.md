# Bellhaven sync: writeup

**Result.** I wrote nine deterministic health checks for the CRM. They went from failing (14 duplicate addresses, 4 Bellhaven facilities under the wrong parent, 11 site locations missing, 13 field mismatches) to zero across all nine. A second pipeline run proposes nothing new.

**Matching approach.** Address decides identity, not name. A website community matches a CRM account when the normalized street matches and the zip or city/state matches. Names and phones are only supporting evidence, because names are exactly what change when ownership changes. Streets are parsed with usaddress and standardized with USPS Publication 28 abbreviations, so "1120 West Main Street" and "1120 W Main St" land on the same key. Anything the rules can't settle, like a PO box billing street, goes to a human as ambiguous.

Every parent change runs through one SOP function. If revenue and outstanding AR are both above zero, the old account is frozen, a new account is created under the right parent, and chow_current_account links them. Otherwise the account is re-parented in place.

The calls I'd flag:
- **Kettering** had three accounts at one address and every signal tied. I broke the tie with the About page: all Harborview communities joined in 2025 but only select Cedar Trail ones, so the Harborview record was kept and the other two were marked duplicates.
- **Sandusky** was the reverse case. Bellhaven of Sandusky had $130K revenue and $5.2K AR, was gone from the site, and Millstone already had an account at that address. I left the old account frozen with its billing history and pointed it at Millstone's existing account instead of creating a third.
- **Old CHOW accounts** get exactly one field written. The explanation lives in a note on the current account.
- **Alliance and Coldwater** are under Bellhaven but gone from the site, with no other account at their address to show a new owner. I marked them Needs Review instead of guessing.
- **Phones:** I built phone fixes as separate proposals and rejected all 15. Area codes don't fit the facility's state on either side, so neither source is reliable.

**How I used AI tools.** I used Claude in two roles. One chat was my planner and reviewer: reading the brief, exploring the data, deciding rules, writing prompts, and checking each phase's output before moving on. Claude Code was the builder, working in phases with hard stops: read-only data pull, matching report, a dry run of every proposed API call, then the review app. Nothing wrote to the CRM until I'd read the dry run, and I approved the first five writes one at a time to confirm each field type worked.

To check its work: 34 pytest tests (SOP routing, CHOW touching exactly one field on the old account, a re-run producing zero new proposals, stable proposal ids), a regression diff when I swapped in the USPS normalizer (zero changed rows), and the health checker as an end-state check. Two things broke along the way and got fixed: the tests originally read live data, so they failed once the pipeline refreshed it (moved to frozen fixtures), and a commit went through with failing tests because the output was piped (tests now run unpiped and must pass before any commit).

**What I'd build next.**
- Move contacts from inactive duplicates to the account we kept. Owosso's admissions director is still on the inactive record.
- Split a same-address cluster when care types differ, since one campus can hold a nursing building and an assisted living building.
- A shared database for decisions, so the scheduled job and the review app see the same state.
- A CRM view that hides CHOW'd accounts from sales lists, so reps don't see two of the same facility.
- For facilities that left the site, check other operators' sites to find the new owner.
- A phone source of record, such as CMS provider data for skilled nursing, before proposing phone changes.
