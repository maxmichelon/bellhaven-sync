# Phase 0 notes: what the data looks like

Observations only. Nothing has been fixed or written to the CRM.
Pulled 2026-12-09 (every CRM record has `updated_at = 2026-12-09 01:08:14Z`).

## Sources and files

| File | What it is |
|---|---|
| `data/raw/accounts.json` | All CRM accounts, raw (`GET /accounts`, page_size=100, 2 pages) |
| `data/raw/contacts.json` | All CRM contacts, raw (`GET /contacts`) |
| `data/clean/accounts.csv` | Accounts flattened, one row per account |
| `data/clean/website_locations.csv` | One row per community detail page on the website |

API notes: `page_size=100` is accepted. List responses are `{data, page, page_size, total}`.
`/me` returns `{"candidate": ..., "message": "Token OK..."}`.

## Counts

- CRM accounts: **121** (112 Active, 9 Inactive). 6 of them are parent accounts.
- CRM contacts: **67** (all `is_active = True`, all point to an existing account).
- Website communities: **35** unique (34 from the directory + 1 homepage-only).

## Fields

**Accounts (18):** `account_id, name, parent_id, parent_name, billing_street, billing_city, billing_state, billing_zip, care_type, status, phone, lifetime_revenue, outstanding_ar, chow_current_account, duplicate_of_account, note, created_by_candidate, updated_at`

- `chow_current_account`, `duplicate_of_account`, `note` are empty on all 121 rows. They look like fields we are expected to fill later.
- `created_by_candidate` is False everywhere.
- `care_type` values: Skilled Nursing 42, Assisted Living 36, Memory Care 22, Independent Living 15, blank 6 (the 6 parents).
- `status` values: Active, Inactive.
- 47 accounts have `lifetime_revenue > 0`, 11 have `outstanding_ar > 0`.

**Contacts (9):** `contact_id, account_id, name, title, email, phone, is_active, created_by_candidate, updated_at`

**Website (11 columns):** `name, source_url, street, city, state, zip, care_offerings, administrator, phone, history, found_on`

## Parent accounts

| account_id | Name | Children |
|---|---|---|
| 001DAAUWV2J3SHQJ34 | Juniper Point Healthcare (Parent Account) | 30 |
| 0015QAPLGS3FVYEEEM | Bellhaven Senior Living (Parent Account) | 29 |
| 00139TNDS8HNLUZ5A6 | Stonebridge Eldercare (Parent Account) | 25 |
| 001FJZYHR7MLFMNPLL | Harborview Care Group (Parent Account) | 5 |
| 001FWSQ30SFW6S7604 | Cedar Trail Communities (Parent Account) | 5 |
| 001YRHHXQ5HJ0TCL2U | Millstone Health Partners (Parent Account) | 1 |

- Only **one** Bellhaven-looking parent. No duplicate Bellhaven parent.
- `parent_name` always matches the real name of `parent_id`.
- The About page says Bellhaven took over the **Harborview Care Group** communities in 2025 and "select communities" from **Cedar Trail** in 2026. In the CRM those are still under their old parents.

## Website

- Homepage says "35 communities"; the directory says "34 communities listed" over 3 pages.
- **Homepage-only:** Bellhaven Meadows of Findlay (`/communities/bellhaven-meadows-of-findlay`), in a "New this year" notice.
- Directory pages past 3 (`?page=4`, `?page=5`) just repeat page 3. Nothing hidden there.
- Detail pages have no "formerly known as" text. The only history is the About page paragraph quoted above. The `history` column is empty for all 35.
- Detail pages also show an **Administrator** name, which I kept. 20 of 35 administrator names match a CRM contact name.
- The care vocabulary is different. Website: "Short-Term Rehabilitation & Nursing", "Assisted Living", "Memory Support". CRM: "Skilled Nursing", "Assisted Living", "Memory Care", "Independent Living". Two website communities list 2 offerings; the CRM has one `care_type` per account.

## Odd things noticed

### Duplicates in the CRM
- **Bellhaven of Owosso** appears twice: `001EGU7BMJ942ZTRE6` (1120 W Main St, (734) 503-1363) and `001QU150PM4Z15UA71` (1120 West Main Street, (330) 383-5991). Same zip and parent, street spelled differently, different phone. The website phone matches the first one.
- **Same street + zip under different parents:**
  - 2715 Columbus Ave 44870: Bellhaven of Sandusky (Bellhaven) and Millstone Care of Sandusky (Millstone). Sandusky is not on the website.
  - 3313 Wilmington Pike 45429: Kettering Care Centre (Harborview), Kettering Nursing & Rehabilitation (no parent), and Kettering Senior Campus (Cedar Trail, written "Wilmington Pk"). The website calls this address **Bellhaven of Kettering**.
  - 750 Stewart Rd 48162: Bellhaven Gardens of Monroe (Bellhaven) and Monroe Gardens Care Center (Harborview). Cedar Trail of Monroe shares the zip too.
- Address formats vary ("St" vs "Street", "Ln" vs "Lane", "Pk" vs "Pike", "NW" vs "Northwest"). Exact address matching will miss some.

### Accounts with no parent_id (20, not counting the 6 parents)
Includes **Bellhaven Meadows of Findlay** (`001UKEFGADQ8YCZ4YM`). It is named Bellhaven and is on the Bellhaven site, but has no parent. Also Kettering Nursing & Rehabilitation (shares the Kettering address above). The other 18 are non-Bellhaven names (Aspen Court, Brookfield Manor, Rosewood, Willowbrook, Winding Creek, etc.); 3 of those are Inactive.

### Website vs CRM name and address mismatches
Exact name match for 23 of 35 (one of those, Amberly Manor, is a different place; see below). The rest:

| Website name | Closest CRM account (same zip) | Note |
|---|---|---|
| Bellhaven Rehabilitation & Nursing of Grove City | Bellhaven Rehab and Nursing of Grove City | wording |
| Bellhaven at Sycamore Ridge | Bellhaven of Sycamore Ridge | wording |
| The Arbors at Bellhaven - Dayton | Arbors at Bellhaven Dayton | wording |
| Bellhaven Healthcare Centre of Ashland | Bellhaven Health Care Center of Ashland | wording |
| Bellhaven of Kettering | 3 Kettering accounts at one address | see duplicates |
| Bellhaven of Zanesville | Cedar Trail of Zanesville (Cedar Trail parent) | probably renamed after the Cedar Trail deal |
| Bellhaven of Chagrin Falls | Riverbend Manor Care Center (Bellhaven parent, same street) | old name kept in CRM? |
| Bellhaven Willow Creek | Sunny Acres Retirement Home (Bellhaven parent, same street) | old name kept in CRM? |
| Bellhaven at Union Square | Union Square Senior Living (Juniper Point, **different street**: 240 Market St vs 118 Union Square Dr) | may not be the same place |
| Bellhaven of Chesterton | Chesterton Senior Commons (Bellhaven parent, same street and phone) | old name kept in CRM? |
| Bellhaven of Batavia | nothing | not in CRM? |
| Bellhaven of Carlisle | nothing | not in CRM? |

Other mismatches:
- **Bellhaven of Portsmouth**: name, street and phone match, but zip differs: website 45662, CRM 45626 (digits swapped?).
- **Amberly Manor** (website: 4390 Darrow Rd, Hudson OH 44236) shares a name with a CRM account under Juniper Point in **Colorado Springs, CO**. Different place, same name.
- Bellhaven of Maplewood: the zip also matches Maplewood Senior Care Center (Stonebridge, 431 Main St). Different street, so probably a different place.
- **Harborview** accounts that share a zip with a Bellhaven site: Harborview Nursing & Rehab of Port Clinton (Bellhaven of Port Clinton) and Harborview Shores of Erie (Bellhaven Shores of Erie). Both a Harborview and a Bellhaven account exist for these.
- Bellhaven of Marietta and Bellhaven of Tiffin are named Bellhaven but sit under the **Cedar Trail** parent. Bellhaven Crossings of Lima sits under **Harborview**.

### Bellhaven-parent accounts not on the website
Bellhaven Care Center of Alliance, Bellhaven of Coldwater, Bellhaven of Sandusky (and Portsmouth, only because of the zip typo).

### Phones
- No two CRM accounts share a phone.
- Of the 24 exact-name pairs (Owosso counts twice), only **12 have the same phone** on both sides. Several differ even when name and address match (Goshen, Defiance, Marion, Tiffin, Marietta, Lima, Findlay, and others). So the phone is not a reliable key. When it does match, though, it can link renamed accounts (Chesterton, Portsmouth).
