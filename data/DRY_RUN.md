# Dry run

Every current proposal, run through `executor.apply(..., dry_run=True)` on 2026-12-14. Nothing was written: the client has writes disabled and the executor only sent GETs (stale check and reading the current note). Note `<date>` is filled with the apply date.

| type | count |
|---|---|
| CHOW | 2 |
| LINK_CHOW | 1 |
| REPARENT | 4 |
| FIELD_FIX | 5 |
| MARK_DUPLICATE | 7 |
| CREATE_NEW | 4 |
| NEEDS_REVIEW | 2 |
| CONFIRM_MATCH | 1 |
| PHONE_FIX | 15 |
| **total** | **41** |

## CHOW (2)

### p_09888d77ff9e · 001A34WFSUYHCRBLFT · bellhaven-of-marietta

Status: **dry_run** · sop_path: CHOW

**Before → after**

- `001A34WFSUYHCRBLFT.chow_current_account`: `(empty)` → `$new`
- `001A34WFSUYHCRBLFT.parent_id`: `001FWSQ30SFW6S7604` → `(unchanged)`
- `$new.name`: `(not checked)` → `Bellhaven of Marietta`
- `$new.parent_id`: `(not checked)` → `0015QAPLGS3FVYEEEM`
- `$new.billing_street`: `(not checked)` → `805 Colegate Dr`
- `$new.billing_city`: `(not checked)` → `Marietta`
- `$new.billing_state`: `(not checked)` → `OH`
- `$new.billing_zip`: `(not checked)` → `45750`
- `$new.care_type`: `(not checked)` → `Skilled Nursing`
- `$new.phone`: `(not checked)` → `(614) 337-1967`
- `$new.status`: `(not checked)` → `Active`
- `$new.parent_name`: `(not checked)` → `Bellhaven Senior Living (Parent Account)`

**Requests**

```
POST https://analyst-assessment-production.up.railway.app/api/v1/accounts
{
  "billing_city": "Marietta",
  "billing_state": "OH",
  "billing_street": "805 Colegate Dr",
  "billing_zip": "45750",
  "care_type": "Skilled Nursing",
  "name": "Bellhaven of Marietta",
  "note": "[2026-12-14 bellhaven-sync] chow_from: (empty) -> 001A34WFSUYHCRBLFT. Source: https://analyst-assessment-production.up.railway.app/communities/bellhaven-of-marietta. Reason: CHOW from 001A34WFSUYHCRBLFT (Bellhaven of Marietta, previously under Cedar Trail Communities (Parent Account)). Old account preserved for billing: revenue 51,250, AR 3,800.",
  "parent_id": "0015QAPLGS3FVYEEEM",
  "phone": "(614) 337-1967",
  "status": "Active"
}

PATCH https://analyst-assessment-production.up.railway.app/api/v1/accounts/001A34WFSUYHCRBLFT
{
  "chow_current_account": "<id from POST response>"
}
```

**Note:** [<date> bellhaven-sync] chow_from: (empty) -> 001A34WFSUYHCRBLFT. Source: https://analyst-assessment-production.up.railway.app/communities/bellhaven-of-marietta. Reason: CHOW from 001A34WFSUYHCRBLFT (Bellhaven of Marietta, previously under Cedar Trail Communities (Parent Account)). Old account preserved for billing: revenue 51,250, AR 3,800.

**Evidence:** 001A34WFSUYHCRBLFT: street=exact zip=Y city_state=Y name_sim=100 phone=N ; CHOW from 001A34WFSUYHCRBLFT (Bellhaven of Marietta, previously under Cedar Trail Communities (Parent Account)). Old account preserved for billing: revenue 51,250, AR 3,800

### p_889c5d0ecdba · 001U6RW32TY0WSXZZB · bellhaven-of-tiffin

Status: **dry_run** · sop_path: CHOW

**Before → after**

- `001U6RW32TY0WSXZZB.chow_current_account`: `(empty)` → `$new`
- `001U6RW32TY0WSXZZB.parent_id`: `001FWSQ30SFW6S7604` → `(unchanged)`
- `$new.name`: `(not checked)` → `Bellhaven of Tiffin`
- `$new.parent_id`: `(not checked)` → `0015QAPLGS3FVYEEEM`
- `$new.billing_street`: `(not checked)` → `45 St Lawrence Dr`
- `$new.billing_city`: `(not checked)` → `Tiffin`
- `$new.billing_state`: `(not checked)` → `OH`
- `$new.billing_zip`: `(not checked)` → `44883`
- `$new.care_type`: `(not checked)` → `Skilled Nursing`
- `$new.phone`: `(not checked)` → `(260) 589-2589`
- `$new.status`: `(not checked)` → `Active`
- `$new.parent_name`: `(not checked)` → `Bellhaven Senior Living (Parent Account)`

**Requests**

```
POST https://analyst-assessment-production.up.railway.app/api/v1/accounts
{
  "billing_city": "Tiffin",
  "billing_state": "OH",
  "billing_street": "45 St Lawrence Dr",
  "billing_zip": "44883",
  "care_type": "Skilled Nursing",
  "name": "Bellhaven of Tiffin",
  "note": "[2026-12-14 bellhaven-sync] chow_from: (empty) -> 001U6RW32TY0WSXZZB. Source: https://analyst-assessment-production.up.railway.app/communities/bellhaven-of-tiffin. Reason: CHOW from 001U6RW32TY0WSXZZB (Bellhaven of Tiffin, previously under Cedar Trail Communities (Parent Account)). Old account preserved for billing: revenue 84,000, AR 12,400.",
  "parent_id": "0015QAPLGS3FVYEEEM",
  "phone": "(260) 589-2589",
  "status": "Active"
}

PATCH https://analyst-assessment-production.up.railway.app/api/v1/accounts/001U6RW32TY0WSXZZB
{
  "chow_current_account": "<id from POST response>"
}
```

**Note:** [<date> bellhaven-sync] chow_from: (empty) -> 001U6RW32TY0WSXZZB. Source: https://analyst-assessment-production.up.railway.app/communities/bellhaven-of-tiffin. Reason: CHOW from 001U6RW32TY0WSXZZB (Bellhaven of Tiffin, previously under Cedar Trail Communities (Parent Account)). Old account preserved for billing: revenue 84,000, AR 12,400.

**Evidence:** 001U6RW32TY0WSXZZB: street=exact zip=Y city_state=Y name_sim=100 phone=N ; CHOW from 001U6RW32TY0WSXZZB (Bellhaven of Tiffin, previously under Cedar Trail Communities (Parent Account)). Old account preserved for billing: revenue 84,000, AR 12,400

## LINK_CHOW (1)

### p_473c048cfaf2 · 001SXSF4ELF0Z2LGDM, 0017JP8Z1UQ763BVK3

Status: **dry_run** · sop_path: CHOW

**Before → after**

- `001SXSF4ELF0Z2LGDM.chow_current_account`: `(empty)` → `0017JP8Z1UQ763BVK3`
- `0017JP8Z1UQ763BVK3.parent_id`: `001YRHHXQ5HJ0TCL2U` → `(unchanged)`

**Requests**

```
PATCH https://analyst-assessment-production.up.railway.app/api/v1/accounts/001SXSF4ELF0Z2LGDM
{
  "chow_current_account": "0017JP8Z1UQ763BVK3"
}

PATCH https://analyst-assessment-production.up.railway.app/api/v1/accounts/0017JP8Z1UQ763BVK3
{
  "note": "[2026-12-14 bellhaven-sync] chow_predecessor: (empty) -> 001SXSF4ELF0Z2LGDM (Bellhaven of Sandusky). Source: CRM, same address as 001SXSF4ELF0Z2LGDM: 2715 Columbus Ave, Sandusky OH 44870. Reason: Old account preserved for billing (revenue 130,000, AR 5,200)."
}
```

**Note:** [<date> bellhaven-sync] chow_predecessor: (empty) -> 001SXSF4ELF0Z2LGDM (Bellhaven of Sandusky). Source: CRM, same address as 001SXSF4ELF0Z2LGDM: 2715 Columbus Ave, Sandusky OH 44870. Reason: Old account preserved for billing (revenue 130,000, AR 5,200).

**Evidence:** 001SXSF4ELF0Z2LGDM 'Bellhaven of Sandusky' (Bellhaven Senior Living (Parent Account)) has revenue 130,000 and AR 5,200, is not on the Bellhaven website, and 0017JP8Z1UQ763BVK3 'Millstone Care of Sandusky' (Millstone Health Partners (Parent Account)) is live at the same address 2715 Columbus Ave 44870

## REPARENT (4)

### p_c44da147f812 · 001H1JMVZWP46D5VUF · bellhaven-of-zanesville

Status: **dry_run** · sop_path: REPARENT

**Before → after**

- `001H1JMVZWP46D5VUF.parent_id`: `001FWSQ30SFW6S7604` → `0015QAPLGS3FVYEEEM`
- `001H1JMVZWP46D5VUF.name`: `Cedar Trail of Zanesville` → `Bellhaven of Zanesville`
- `001H1JMVZWP46D5VUF.parent_name`: `(not checked)` → `Bellhaven Senior Living (Parent Account)`

**Requests**

```
PATCH https://analyst-assessment-production.up.railway.app/api/v1/accounts/001H1JMVZWP46D5VUF
{
  "name": "Bellhaven of Zanesville",
  "note": "[2026-12-14 bellhaven-sync] parent_id: 001FWSQ30SFW6S7604 (Cedar Trail Communities (Parent Account)) -> 0015QAPLGS3FVYEEEM (Bellhaven Senior Living (Parent Account)); name: Cedar Trail of Zanesville -> Bellhaven of Zanesville. Source: https://analyst-assessment-production.up.railway.app/communities/bellhaven-of-zanesville. Reason: Previously under Cedar Trail Communities (Parent Account); listed in the Bellhaven website directory as 'Bellhaven of Zanesville' at 2680 Maple Ave, Zanesville, OH 43701.",
  "parent_id": "0015QAPLGS3FVYEEEM"
}
```

**Note:** [<date> bellhaven-sync] parent_id: 001FWSQ30SFW6S7604 (Cedar Trail Communities (Parent Account)) -> 0015QAPLGS3FVYEEEM (Bellhaven Senior Living (Parent Account)); name: Cedar Trail of Zanesville -> Bellhaven of Zanesville. Source: https://analyst-assessment-production.up.railway.app/communities/bellhaven-of-zanesville. Reason: Previously under Cedar Trail Communities (Parent Account); listed in the Bellhaven website directory as 'Bellhaven of Zanesville' at 2680 Maple Ave, Zanesville, OH 43701.

**Evidence:** 001H1JMVZWP46D5VUF: street=exact zip=Y city_state=Y name_sim=72 phone=N ; revenue 0, AR 0

### p_ca93345ee21c · 001LGFPBJY4N9MB6KL · bellhaven-crossings-of-lima

Status: **dry_run** · sop_path: REPARENT

**Before → after**

- `001LGFPBJY4N9MB6KL.parent_id`: `001FJZYHR7MLFMNPLL` → `0015QAPLGS3FVYEEEM`
- `001LGFPBJY4N9MB6KL.parent_name`: `(not checked)` → `Bellhaven Senior Living (Parent Account)`

**Requests**

```
PATCH https://analyst-assessment-production.up.railway.app/api/v1/accounts/001LGFPBJY4N9MB6KL
{
  "note": "[2026-12-14 bellhaven-sync] parent_id: 001FJZYHR7MLFMNPLL (Harborview Care Group (Parent Account)) -> 0015QAPLGS3FVYEEEM (Bellhaven Senior Living (Parent Account)). Source: https://analyst-assessment-production.up.railway.app/communities/bellhaven-crossings-of-lima. Reason: Previously under Harborview Care Group (Parent Account); listed in the Bellhaven website directory as 'Bellhaven Crossings of Lima' at 3115 N Cole St, Lima, OH 45801.",
  "parent_id": "0015QAPLGS3FVYEEEM"
}
```

**Note:** [<date> bellhaven-sync] parent_id: 001FJZYHR7MLFMNPLL (Harborview Care Group (Parent Account)) -> 0015QAPLGS3FVYEEEM (Bellhaven Senior Living (Parent Account)). Source: https://analyst-assessment-production.up.railway.app/communities/bellhaven-crossings-of-lima. Reason: Previously under Harborview Care Group (Parent Account); listed in the Bellhaven website directory as 'Bellhaven Crossings of Lima' at 3115 N Cole St, Lima, OH 45801.

**Evidence:** 001LGFPBJY4N9MB6KL: street=exact zip=Y city_state=Y name_sim=100 phone=N ; revenue 47,000, AR 0

### p_8708b5edc6db · 001UKEFGADQ8YCZ4YM · bellhaven-meadows-of-findlay

Status: **dry_run** · sop_path: REPARENT

**Before → after**

- `001UKEFGADQ8YCZ4YM.parent_id`: `(empty)` → `0015QAPLGS3FVYEEEM`
- `001UKEFGADQ8YCZ4YM.parent_name`: `(not checked)` → `Bellhaven Senior Living (Parent Account)`

**Requests**

```
PATCH https://analyst-assessment-production.up.railway.app/api/v1/accounts/001UKEFGADQ8YCZ4YM
{
  "note": "[2026-12-14 bellhaven-sync] parent_id: (empty) -> 0015QAPLGS3FVYEEEM (Bellhaven Senior Living (Parent Account)). Source: https://analyst-assessment-production.up.railway.app/communities/bellhaven-meadows-of-findlay. Reason: Previously independent (no parent); listed in the Bellhaven homepage 'New this year' notice as 'Bellhaven Meadows of Findlay' at 1800 N Blanchard St, Findlay, OH 45840.",
  "parent_id": "0015QAPLGS3FVYEEEM"
}
```

**Note:** [<date> bellhaven-sync] parent_id: (empty) -> 0015QAPLGS3FVYEEEM (Bellhaven Senior Living (Parent Account)). Source: https://analyst-assessment-production.up.railway.app/communities/bellhaven-meadows-of-findlay. Reason: Previously independent (no parent); listed in the Bellhaven homepage 'New this year' notice as 'Bellhaven Meadows of Findlay' at 1800 N Blanchard St, Findlay, OH 45840.

**Evidence:** 001UKEFGADQ8YCZ4YM: street=exact zip=Y city_state=Y name_sim=100 phone=N ; revenue 22,000, AR 0

### p_d928f6760c58 · 001WR41PYNWXCAE2X4 · bellhaven-of-kettering

Status: **dry_run** · sop_path: REPARENT

**Before → after**

- `001WR41PYNWXCAE2X4.parent_id`: `001FJZYHR7MLFMNPLL` → `0015QAPLGS3FVYEEEM`
- `001WR41PYNWXCAE2X4.name`: `Kettering Care Centre` → `Bellhaven of Kettering`
- `001WR41PYNWXCAE2X4.parent_name`: `(not checked)` → `Bellhaven Senior Living (Parent Account)`

**Requests**

```
PATCH https://analyst-assessment-production.up.railway.app/api/v1/accounts/001WR41PYNWXCAE2X4
{
  "name": "Bellhaven of Kettering",
  "note": "[2026-12-14 bellhaven-sync] parent_id: 001FJZYHR7MLFMNPLL (Harborview Care Group (Parent Account)) -> 0015QAPLGS3FVYEEEM (Bellhaven Senior Living (Parent Account)); name: Kettering Care Centre -> Bellhaven of Kettering. Source: https://analyst-assessment-production.up.railway.app/communities/bellhaven-of-kettering. Reason: Previously under Harborview Care Group (Parent Account); listed in the Bellhaven website directory as 'Bellhaven of Kettering' at 3313 Wilmington Pike, Kettering, OH 45429.",
  "parent_id": "0015QAPLGS3FVYEEEM"
}
```

**Note:** [<date> bellhaven-sync] parent_id: 001FJZYHR7MLFMNPLL (Harborview Care Group (Parent Account)) -> 0015QAPLGS3FVYEEEM (Bellhaven Senior Living (Parent Account)); name: Kettering Care Centre -> Bellhaven of Kettering. Source: https://analyst-assessment-production.up.railway.app/communities/bellhaven-of-kettering. Reason: Previously under Harborview Care Group (Parent Account); listed in the Bellhaven website directory as 'Bellhaven of Kettering' at 3313 Wilmington Pike, Kettering, OH 45429.

**Evidence:** 0016KTS1UAWBRXS09J: street=exact zip=Y city_state=Y name_sim=58 phone=N ; 001B7XZAA3AFALS9GP: street=exact zip=Y city_state=Y name_sim=62 phone=N ; 001WR41PYNWXCAE2X4: street=exact zip=Y city_state=Y name_sim=60 phone=N ; survivor chosen by: acquired parent priority (Harborview, full acquisition per /about) ; revenue 0, AR 0

## FIELD_FIX (5)

### p_758eac54b85a · 0013NUZQHQUEZ8DXEG · bellhaven-of-chesterton

Status: **dry_run**

**Before → after**

- `0013NUZQHQUEZ8DXEG.name`: `Chesterton Senior Commons` → `Bellhaven of Chesterton`

**Requests**

```
PATCH https://analyst-assessment-production.up.railway.app/api/v1/accounts/0013NUZQHQUEZ8DXEG
{
  "name": "Bellhaven of Chesterton",
  "note": "[2026-12-14 bellhaven-sync] name: Chesterton Senior Commons -> Bellhaven of Chesterton. Source: https://analyst-assessment-production.up.railway.app/communities/bellhaven-of-chesterton. Reason: Listed this way in the Bellhaven website directory at the same street address."
}
```

**Note:** [<date> bellhaven-sync] name: Chesterton Senior Commons -> Bellhaven of Chesterton. Source: https://analyst-assessment-production.up.railway.app/communities/bellhaven-of-chesterton. Reason: Listed this way in the Bellhaven website directory at the same street address.

**Evidence:** 0013NUZQHQUEZ8DXEG: street=exact zip=Y city_state=Y name_sim=61 phone=Y

### p_3f474c24f302 · 0017MN2JYAJBDS8WQZ · bellhaven-willow-creek

Status: **dry_run**

**Before → after**

- `0017MN2JYAJBDS8WQZ.name`: `Sunny Acres Retirement Home` → `Bellhaven Willow Creek`

**Requests**

```
PATCH https://analyst-assessment-production.up.railway.app/api/v1/accounts/0017MN2JYAJBDS8WQZ
{
  "name": "Bellhaven Willow Creek",
  "note": "[2026-12-14 bellhaven-sync] name: Sunny Acres Retirement Home -> Bellhaven Willow Creek. Source: https://analyst-assessment-production.up.railway.app/communities/bellhaven-willow-creek. Reason: Listed this way in the Bellhaven website directory at the same street address."
}
```

**Note:** [<date> bellhaven-sync] name: Sunny Acres Retirement Home -> Bellhaven Willow Creek. Source: https://analyst-assessment-production.up.railway.app/communities/bellhaven-willow-creek. Reason: Listed this way in the Bellhaven website directory at the same street address.

**Evidence:** 0017MN2JYAJBDS8WQZ: street=exact zip=Y city_state=Y name_sim=33 phone=N

### p_8d9d0504decd · 00191H7JR16471SZ34 · bellhaven-at-sycamore-ridge

Status: **dry_run**

**Before → after**

- `00191H7JR16471SZ34.name`: `Bellhaven of Sycamore Ridge` → `Bellhaven at Sycamore Ridge`

**Requests**

```
PATCH https://analyst-assessment-production.up.railway.app/api/v1/accounts/00191H7JR16471SZ34
{
  "name": "Bellhaven at Sycamore Ridge",
  "note": "[2026-12-14 bellhaven-sync] name: Bellhaven of Sycamore Ridge -> Bellhaven at Sycamore Ridge. Source: https://analyst-assessment-production.up.railway.app/communities/bellhaven-at-sycamore-ridge. Reason: Listed this way in the Bellhaven website directory at the same street address."
}
```

**Note:** [<date> bellhaven-sync] name: Bellhaven of Sycamore Ridge -> Bellhaven at Sycamore Ridge. Source: https://analyst-assessment-production.up.railway.app/communities/bellhaven-at-sycamore-ridge. Reason: Listed this way in the Bellhaven website directory at the same street address.

**Evidence:** 00191H7JR16471SZ34: street=exact zip=Y city_state=Y name_sim=94 phone=N

### p_eb4191a36662 · 001CF3LDWVRGL09P4F · bellhaven-of-portsmouth

Status: **dry_run**

**Before → after**

- `001CF3LDWVRGL09P4F.billing_zip`: `45626` → `45662`

**Requests**

```
PATCH https://analyst-assessment-production.up.railway.app/api/v1/accounts/001CF3LDWVRGL09P4F
{
  "billing_zip": "45662",
  "note": "[2026-12-14 bellhaven-sync] billing_zip: 45626 -> 45662. Source: https://analyst-assessment-production.up.railway.app/communities/bellhaven-of-portsmouth. Reason: Listed this way in the Bellhaven website directory at the same street address."
}
```

**Note:** [<date> bellhaven-sync] billing_zip: 45626 -> 45662. Source: https://analyst-assessment-production.up.railway.app/communities/bellhaven-of-portsmouth. Reason: Listed this way in the Bellhaven website directory at the same street address.

**Evidence:** 001CF3LDWVRGL09P4F: street=exact zip=N city_state=Y name_sim=100 phone=Y

### p_a1a6b9040608 · 001RJU1X4NBWC1Q0G7 · bellhaven-of-chagrin-falls

Status: **dry_run**

**Before → after**

- `001RJU1X4NBWC1Q0G7.name`: `Riverbend Manor Care Center` → `Bellhaven of Chagrin Falls`

**Requests**

```
PATCH https://analyst-assessment-production.up.railway.app/api/v1/accounts/001RJU1X4NBWC1Q0G7
{
  "name": "Bellhaven of Chagrin Falls",
  "note": "[2026-12-14 bellhaven-sync] name: Riverbend Manor Care Center -> Bellhaven of Chagrin Falls. Source: https://analyst-assessment-production.up.railway.app/communities/bellhaven-of-chagrin-falls. Reason: Listed this way in the Bellhaven website directory at the same street address."
}
```

**Note:** [<date> bellhaven-sync] name: Riverbend Manor Care Center -> Bellhaven of Chagrin Falls. Source: https://analyst-assessment-production.up.railway.app/communities/bellhaven-of-chagrin-falls. Reason: Listed this way in the Bellhaven website directory at the same street address.

**Evidence:** 001RJU1X4NBWC1Q0G7: street=exact zip=Y city_state=Y name_sim=30 phone=N

## MARK_DUPLICATE (7)

### p_fd1d5f2020fe · 0011AB44D05WLA9HTX · bellhaven-gardens-of-monroe

Status: **dry_run**

**Before → after**

- `0011AB44D05WLA9HTX.duplicate_of_account`: `(empty)` → `001U1750VLVJAGG1S5`
- `0011AB44D05WLA9HTX.status`: `Active` → `Inactive`

**Requests**

```
PATCH https://analyst-assessment-production.up.railway.app/api/v1/accounts/0011AB44D05WLA9HTX
{
  "duplicate_of_account": "001U1750VLVJAGG1S5",
  "note": "[2026-12-14 bellhaven-sync] duplicate_of_account: (empty) -> 001U1750VLVJAGG1S5; status: Active -> Inactive. Source: https://analyst-assessment-production.up.railway.app/communities/bellhaven-gardens-of-monroe. Reason: Same address as 001U1750VLVJAGG1S5 ('Bellhaven Gardens of Monroe'), kept as the record for 'Bellhaven Gardens of Monroe' (survivor chosen by: already under Bellhaven parent); this account was under Cedar Trail Communities (Parent Account) and named 'Cedar Trail of Monroe'.",
  "status": "Inactive"
}
```

**Note:** [<date> bellhaven-sync] duplicate_of_account: (empty) -> 001U1750VLVJAGG1S5; status: Active -> Inactive. Source: https://analyst-assessment-production.up.railway.app/communities/bellhaven-gardens-of-monroe. Reason: Same address as 001U1750VLVJAGG1S5 ('Bellhaven Gardens of Monroe'), kept as the record for 'Bellhaven Gardens of Monroe' (survivor chosen by: already under Bellhaven parent); this account was under Cedar Trail Communities (Parent Account) and named 'Cedar Trail of Monroe'.

**Evidence:** 0011AB44D05WLA9HTX: street=exact zip=Y city_state=Y name_sim=60 phone=N ; 00159PL81N38KM4FHM: street=exact zip=Y city_state=Y name_sim=70 phone=N ; 001U1750VLVJAGG1S5: street=exact zip=Y city_state=Y name_sim=100 phone=N ; survivor chosen by: already under Bellhaven parent ; loser revenue 0, AR 0

### p_0433f0fb6ba4 · 00159PL81N38KM4FHM · bellhaven-gardens-of-monroe

Status: **dry_run**

**Before → after**

- `00159PL81N38KM4FHM.duplicate_of_account`: `(empty)` → `001U1750VLVJAGG1S5`
- `00159PL81N38KM4FHM.status`: `Active` → `Inactive`

**Requests**

```
PATCH https://analyst-assessment-production.up.railway.app/api/v1/accounts/00159PL81N38KM4FHM
{
  "duplicate_of_account": "001U1750VLVJAGG1S5",
  "note": "[2026-12-14 bellhaven-sync] duplicate_of_account: (empty) -> 001U1750VLVJAGG1S5; status: Active -> Inactive. Source: https://analyst-assessment-production.up.railway.app/communities/bellhaven-gardens-of-monroe. Reason: Same address as 001U1750VLVJAGG1S5 ('Bellhaven Gardens of Monroe'), kept as the record for 'Bellhaven Gardens of Monroe' (survivor chosen by: already under Bellhaven parent); this account was under Harborview Care Group (Parent Account) and named 'Monroe Gardens Care Center'.",
  "status": "Inactive"
}
```

**Note:** [<date> bellhaven-sync] duplicate_of_account: (empty) -> 001U1750VLVJAGG1S5; status: Active -> Inactive. Source: https://analyst-assessment-production.up.railway.app/communities/bellhaven-gardens-of-monroe. Reason: Same address as 001U1750VLVJAGG1S5 ('Bellhaven Gardens of Monroe'), kept as the record for 'Bellhaven Gardens of Monroe' (survivor chosen by: already under Bellhaven parent); this account was under Harborview Care Group (Parent Account) and named 'Monroe Gardens Care Center'.

**Evidence:** 0011AB44D05WLA9HTX: street=exact zip=Y city_state=Y name_sim=60 phone=N ; 00159PL81N38KM4FHM: street=exact zip=Y city_state=Y name_sim=70 phone=N ; 001U1750VLVJAGG1S5: street=exact zip=Y city_state=Y name_sim=100 phone=N ; survivor chosen by: already under Bellhaven parent ; loser revenue 0, AR 0

### p_3fa2b97ef537 · 0016KTS1UAWBRXS09J · bellhaven-of-kettering

Status: **dry_run**

**Before → after**

- `0016KTS1UAWBRXS09J.duplicate_of_account`: `(empty)` → `001WR41PYNWXCAE2X4`
- `0016KTS1UAWBRXS09J.status`: `Active` → `Inactive`

**Requests**

```
PATCH https://analyst-assessment-production.up.railway.app/api/v1/accounts/0016KTS1UAWBRXS09J
{
  "duplicate_of_account": "001WR41PYNWXCAE2X4",
  "note": "[2026-12-14 bellhaven-sync] duplicate_of_account: (empty) -> 001WR41PYNWXCAE2X4; status: Active -> Inactive. Source: https://analyst-assessment-production.up.railway.app/communities/bellhaven-of-kettering. Reason: Same address as 001WR41PYNWXCAE2X4 ('Kettering Care Centre'), kept as the record for 'Bellhaven of Kettering' (survivor chosen by: acquired parent priority (Harborview, full acquisition per /about)); this account was under no parent and named 'Kettering Nursing & Rehabilitation'.",
  "status": "Inactive"
}
```

**Note:** [<date> bellhaven-sync] duplicate_of_account: (empty) -> 001WR41PYNWXCAE2X4; status: Active -> Inactive. Source: https://analyst-assessment-production.up.railway.app/communities/bellhaven-of-kettering. Reason: Same address as 001WR41PYNWXCAE2X4 ('Kettering Care Centre'), kept as the record for 'Bellhaven of Kettering' (survivor chosen by: acquired parent priority (Harborview, full acquisition per /about)); this account was under no parent and named 'Kettering Nursing & Rehabilitation'.

**Evidence:** 0016KTS1UAWBRXS09J: street=exact zip=Y city_state=Y name_sim=58 phone=N ; 001B7XZAA3AFALS9GP: street=exact zip=Y city_state=Y name_sim=62 phone=N ; 001WR41PYNWXCAE2X4: street=exact zip=Y city_state=Y name_sim=60 phone=N ; survivor chosen by: acquired parent priority (Harborview, full acquisition per /about) ; loser revenue 0, AR 0

### p_3e351a77387f · 001B7XZAA3AFALS9GP · bellhaven-of-kettering

Status: **dry_run**

**Before → after**

- `001B7XZAA3AFALS9GP.duplicate_of_account`: `(empty)` → `001WR41PYNWXCAE2X4`
- `001B7XZAA3AFALS9GP.status`: `Active` → `Inactive`

**Requests**

```
PATCH https://analyst-assessment-production.up.railway.app/api/v1/accounts/001B7XZAA3AFALS9GP
{
  "duplicate_of_account": "001WR41PYNWXCAE2X4",
  "note": "[2026-12-14 bellhaven-sync] duplicate_of_account: (empty) -> 001WR41PYNWXCAE2X4; status: Active -> Inactive. Source: https://analyst-assessment-production.up.railway.app/communities/bellhaven-of-kettering. Reason: Same address as 001WR41PYNWXCAE2X4 ('Kettering Care Centre'), kept as the record for 'Bellhaven of Kettering' (survivor chosen by: acquired parent priority (Harborview, full acquisition per /about)); this account was under Cedar Trail Communities (Parent Account) and named 'Kettering Senior Campus'.",
  "status": "Inactive"
}
```

**Note:** [<date> bellhaven-sync] duplicate_of_account: (empty) -> 001WR41PYNWXCAE2X4; status: Active -> Inactive. Source: https://analyst-assessment-production.up.railway.app/communities/bellhaven-of-kettering. Reason: Same address as 001WR41PYNWXCAE2X4 ('Kettering Care Centre'), kept as the record for 'Bellhaven of Kettering' (survivor chosen by: acquired parent priority (Harborview, full acquisition per /about)); this account was under Cedar Trail Communities (Parent Account) and named 'Kettering Senior Campus'.

**Evidence:** 0016KTS1UAWBRXS09J: street=exact zip=Y city_state=Y name_sim=58 phone=N ; 001B7XZAA3AFALS9GP: street=exact zip=Y city_state=Y name_sim=62 phone=N ; 001WR41PYNWXCAE2X4: street=exact zip=Y city_state=Y name_sim=60 phone=N ; survivor chosen by: acquired parent priority (Harborview, full acquisition per /about) ; loser revenue 0, AR 0

### p_6488d825be6b · 001BLYF02K97SZLZHH · bellhaven-shores-of-erie

Status: **dry_run**

**Before → after**

- `001BLYF02K97SZLZHH.duplicate_of_account`: `(empty)` → `001CVBBCSDM7YHN220`
- `001BLYF02K97SZLZHH.status`: `Active` → `Inactive`

**Requests**

```
PATCH https://analyst-assessment-production.up.railway.app/api/v1/accounts/001BLYF02K97SZLZHH
{
  "duplicate_of_account": "001CVBBCSDM7YHN220",
  "note": "[2026-12-14 bellhaven-sync] duplicate_of_account: (empty) -> 001CVBBCSDM7YHN220; status: Active -> Inactive. Source: https://analyst-assessment-production.up.railway.app/communities/bellhaven-shores-of-erie. Reason: Same address as 001CVBBCSDM7YHN220 ('Bellhaven Shores of Erie'), kept as the record for 'Bellhaven Shores of Erie' (survivor chosen by: already under Bellhaven parent); this account was under Harborview Care Group (Parent Account) and named 'Harborview Shores of Erie'.",
  "status": "Inactive"
}
```

**Note:** [<date> bellhaven-sync] duplicate_of_account: (empty) -> 001CVBBCSDM7YHN220; status: Active -> Inactive. Source: https://analyst-assessment-production.up.railway.app/communities/bellhaven-shores-of-erie. Reason: Same address as 001CVBBCSDM7YHN220 ('Bellhaven Shores of Erie'), kept as the record for 'Bellhaven Shores of Erie' (survivor chosen by: already under Bellhaven parent); this account was under Harborview Care Group (Parent Account) and named 'Harborview Shores of Erie'.

**Evidence:** 001BLYF02K97SZLZHH: street=exact zip=Y city_state=Y name_sim=78 phone=N ; 001CVBBCSDM7YHN220: street=exact zip=Y city_state=Y name_sim=100 phone=N ; survivor chosen by: already under Bellhaven parent ; loser revenue 0, AR 0

### p_bdd064de311a · 001JD2MWRA74LTSN24 · bellhaven-of-port-clinton

Status: **dry_run**

**Before → after**

- `001JD2MWRA74LTSN24.duplicate_of_account`: `(empty)` → `001UELXDAKFRKB8932`
- `001JD2MWRA74LTSN24.status`: `Active` → `Inactive`

**Requests**

```
PATCH https://analyst-assessment-production.up.railway.app/api/v1/accounts/001JD2MWRA74LTSN24
{
  "duplicate_of_account": "001UELXDAKFRKB8932",
  "note": "[2026-12-14 bellhaven-sync] duplicate_of_account: (empty) -> 001UELXDAKFRKB8932; status: Active -> Inactive. Source: https://analyst-assessment-production.up.railway.app/communities/bellhaven-of-port-clinton. Reason: Same address as 001UELXDAKFRKB8932 ('Bellhaven of Port Clinton'), kept as the record for 'Bellhaven of Port Clinton' (survivor chosen by: already under Bellhaven parent); this account was under Harborview Care Group (Parent Account) and named 'Harborview Nursing & Rehab of Port Clinton'.",
  "status": "Inactive"
}
```

**Note:** [<date> bellhaven-sync] duplicate_of_account: (empty) -> 001UELXDAKFRKB8932; status: Active -> Inactive. Source: https://analyst-assessment-production.up.railway.app/communities/bellhaven-of-port-clinton. Reason: Same address as 001UELXDAKFRKB8932 ('Bellhaven of Port Clinton'), kept as the record for 'Bellhaven of Port Clinton' (survivor chosen by: already under Bellhaven parent); this account was under Harborview Care Group (Parent Account) and named 'Harborview Nursing & Rehab of Port Clinton'.

**Evidence:** 001JD2MWRA74LTSN24: street=exact zip=Y city_state=Y name_sim=75 phone=N ; 001UELXDAKFRKB8932: street=exact zip=Y city_state=Y name_sim=100 phone=N ; survivor chosen by: already under Bellhaven parent ; loser revenue 0, AR 0

### p_0733ab5f6668 · 001QU150PM4Z15UA71 · bellhaven-of-owosso

Status: **dry_run**

**Before → after**

- `001QU150PM4Z15UA71.duplicate_of_account`: `(empty)` → `001EGU7BMJ942ZTRE6`
- `001QU150PM4Z15UA71.status`: `Active` → `Inactive`

**Requests**

```
PATCH https://analyst-assessment-production.up.railway.app/api/v1/accounts/001QU150PM4Z15UA71
{
  "duplicate_of_account": "001EGU7BMJ942ZTRE6",
  "note": "[2026-12-14 bellhaven-sync] duplicate_of_account: (empty) -> 001EGU7BMJ942ZTRE6; status: Active -> Inactive. Source: https://analyst-assessment-production.up.railway.app/communities/bellhaven-of-owosso. Reason: Same address as 001EGU7BMJ942ZTRE6 ('Bellhaven of Owosso'), kept as the record for 'Bellhaven of Owosso' (survivor chosen by: administrator contact match); this account was under Bellhaven Senior Living (Parent Account) and named 'Bellhaven of Owosso'.",
  "status": "Inactive"
}
```

**Note:** [<date> bellhaven-sync] duplicate_of_account: (empty) -> 001EGU7BMJ942ZTRE6; status: Active -> Inactive. Source: https://analyst-assessment-production.up.railway.app/communities/bellhaven-of-owosso. Reason: Same address as 001EGU7BMJ942ZTRE6 ('Bellhaven of Owosso'), kept as the record for 'Bellhaven of Owosso' (survivor chosen by: administrator contact match); this account was under Bellhaven Senior Living (Parent Account) and named 'Bellhaven of Owosso'.

**Evidence:** 001EGU7BMJ942ZTRE6: street=exact zip=Y city_state=Y name_sim=100 phone=Y ; 001QU150PM4Z15UA71: street=exact zip=Y city_state=Y name_sim=100 phone=N ; survivor chosen by: administrator contact match ; loser revenue 0, AR 0

## CREATE_NEW (4)

### p_e1b8f67dfc3e · (new account) · amberly-manor

Status: **dry_run**

**Before → after**

- `$new.name`: `(not checked)` → `Amberly Manor`
- `$new.parent_id`: `(not checked)` → `0015QAPLGS3FVYEEEM`
- `$new.billing_street`: `(not checked)` → `4390 Darrow Rd`
- `$new.billing_city`: `(not checked)` → `Hudson`
- `$new.billing_state`: `(not checked)` → `OH`
- `$new.billing_zip`: `(not checked)` → `44236`
- `$new.care_type`: `(not checked)` → `Assisted Living`
- `$new.phone`: `(not checked)` → `(330) 228-4392`
- `$new.status`: `(not checked)` → `Active`
- `$new.parent_name`: `(not checked)` → `Bellhaven Senior Living (Parent Account)`

**Requests**

```
POST https://analyst-assessment-production.up.railway.app/api/v1/accounts
{
  "billing_city": "Hudson",
  "billing_state": "OH",
  "billing_street": "4390 Darrow Rd",
  "billing_zip": "44236",
  "care_type": "Assisted Living",
  "name": "Amberly Manor",
  "note": "[2026-12-14 bellhaven-sync] account: (empty) -> created under Bellhaven Senior Living. Source: https://analyst-assessment-production.up.railway.app/communities/amberly-manor. Reason: Listed in the Bellhaven website directory at 4390 Darrow Rd, Hudson, OH 44236 and no live CRM account exists at this address.",
  "parent_id": "0015QAPLGS3FVYEEEM",
  "phone": "(330) 228-4392",
  "status": "Active"
}
```

**Note:** [<date> bellhaven-sync] account: (empty) -> created under Bellhaven Senior Living. Source: https://analyst-assessment-production.up.railway.app/communities/amberly-manor. Reason: Listed in the Bellhaven website directory at 4390 Darrow Rd, Hudson, OH 44236 and no live CRM account exists at this address.

**Evidence:** name lookalike elsewhere: 0015D74ZLRY810RGY5 'Amberly Manor' 918 S Nevada Ave, Colorado Springs CO 80903 (Juniper Point Healthcare (Parent Account))

### p_b8eb85c4618b · (new account) · bellhaven-at-union-square

Status: **dry_run**

**Before → after**

- `$new.name`: `(not checked)` → `Bellhaven at Union Square`
- `$new.parent_id`: `(not checked)` → `0015QAPLGS3FVYEEEM`
- `$new.billing_street`: `(not checked)` → `118 Union Square Dr`
- `$new.billing_city`: `(not checked)` → `New Albany`
- `$new.billing_state`: `(not checked)` → `OH`
- `$new.billing_zip`: `(not checked)` → `43054`
- `$new.care_type`: `(not checked)` → `Assisted Living`
- `$new.phone`: `(not checked)` → `(330) 519-9639`
- `$new.status`: `(not checked)` → `Active`
- `$new.parent_name`: `(not checked)` → `Bellhaven Senior Living (Parent Account)`

**Requests**

```
POST https://analyst-assessment-production.up.railway.app/api/v1/accounts
{
  "billing_city": "New Albany",
  "billing_state": "OH",
  "billing_street": "118 Union Square Dr",
  "billing_zip": "43054",
  "care_type": "Assisted Living",
  "name": "Bellhaven at Union Square",
  "note": "[2026-12-14 bellhaven-sync] account: (empty) -> created under Bellhaven Senior Living. Source: https://analyst-assessment-production.up.railway.app/communities/bellhaven-at-union-square. Reason: Listed in the Bellhaven website directory at 118 Union Square Dr, New Albany, OH 43054 and no live CRM account exists at this address.",
  "parent_id": "0015QAPLGS3FVYEEEM",
  "phone": "(330) 519-9639",
  "status": "Active"
}
```

**Note:** [<date> bellhaven-sync] account: (empty) -> created under Bellhaven Senior Living. Source: https://analyst-assessment-production.up.railway.app/communities/bellhaven-at-union-square. Reason: Listed in the Bellhaven website directory at 118 Union Square Dr, New Albany, OH 43054 and no live CRM account exists at this address.

**Evidence:** 001GNU41AVXZRLLJ9P: street=none zip=Y city_state=Y name_sim=67 phone=N 'Union Square Senior Living' 240 Market St

### p_58e4f490ad6f · (new account) · bellhaven-of-batavia

Status: **dry_run**

**Before → after**

- `$new.name`: `(not checked)` → `Bellhaven of Batavia`
- `$new.parent_id`: `(not checked)` → `0015QAPLGS3FVYEEEM`
- `$new.billing_street`: `(not checked)` → `2000 Hospital Dr`
- `$new.billing_city`: `(not checked)` → `Batavia`
- `$new.billing_state`: `(not checked)` → `OH`
- `$new.billing_zip`: `(not checked)` → `45103`
- `$new.care_type`: `(not checked)` → `Skilled Nursing`
- `$new.phone`: `(not checked)` → `(231) 698-3092`
- `$new.status`: `(not checked)` → `Active`
- `$new.parent_name`: `(not checked)` → `Bellhaven Senior Living (Parent Account)`

**Requests**

```
POST https://analyst-assessment-production.up.railway.app/api/v1/accounts
{
  "billing_city": "Batavia",
  "billing_state": "OH",
  "billing_street": "2000 Hospital Dr",
  "billing_zip": "45103",
  "care_type": "Skilled Nursing",
  "name": "Bellhaven of Batavia",
  "note": "[2026-12-14 bellhaven-sync] account: (empty) -> created under Bellhaven Senior Living. Source: https://analyst-assessment-production.up.railway.app/communities/bellhaven-of-batavia. Reason: Listed in the Bellhaven website directory at 2000 Hospital Dr, Batavia, OH 45103 and no live CRM account exists at this address.",
  "parent_id": "0015QAPLGS3FVYEEEM",
  "phone": "(231) 698-3092",
  "status": "Active"
}
```

**Note:** [<date> bellhaven-sync] account: (empty) -> created under Bellhaven Senior Living. Source: https://analyst-assessment-production.up.railway.app/communities/bellhaven-of-batavia. Reason: Listed in the Bellhaven website directory at 2000 Hospital Dr, Batavia, OH 45103 and no live CRM account exists at this address.

**Evidence:** no CRM account at this address, zip, or city

### p_916c01c9595c · (new account) · bellhaven-of-carlisle

Status: **dry_run**

**Before → after**

- `$new.name`: `(not checked)` → `Bellhaven of Carlisle`
- `$new.parent_id`: `(not checked)` → `0015QAPLGS3FVYEEEM`
- `$new.billing_street`: `(not checked)` → `640 Walnut Bottom Rd`
- `$new.billing_city`: `(not checked)` → `Carlisle`
- `$new.billing_state`: `(not checked)` → `PA`
- `$new.billing_zip`: `(not checked)` → `17015`
- `$new.care_type`: `(not checked)` → `Skilled Nursing`
- `$new.phone`: `(not checked)` → `(260) 386-7765`
- `$new.status`: `(not checked)` → `Active`
- `$new.parent_name`: `(not checked)` → `Bellhaven Senior Living (Parent Account)`

**Requests**

```
POST https://analyst-assessment-production.up.railway.app/api/v1/accounts
{
  "billing_city": "Carlisle",
  "billing_state": "PA",
  "billing_street": "640 Walnut Bottom Rd",
  "billing_zip": "17015",
  "care_type": "Skilled Nursing",
  "name": "Bellhaven of Carlisle",
  "note": "[2026-12-14 bellhaven-sync] account: (empty) -> created under Bellhaven Senior Living. Source: https://analyst-assessment-production.up.railway.app/communities/bellhaven-of-carlisle. Reason: Listed in the Bellhaven website directory at 640 Walnut Bottom Rd, Carlisle, PA 17015 and no live CRM account exists at this address.",
  "parent_id": "0015QAPLGS3FVYEEEM",
  "phone": "(260) 386-7765",
  "status": "Active"
}
```

**Note:** [<date> bellhaven-sync] account: (empty) -> created under Bellhaven Senior Living. Source: https://analyst-assessment-production.up.railway.app/communities/bellhaven-of-carlisle. Reason: Listed in the Bellhaven website directory at 640 Walnut Bottom Rd, Carlisle, PA 17015 and no live CRM account exists at this address.

**Evidence:** name lookalike elsewhere: 001AQGPZ5G5VRES536 'Bellhaven of New Carlisle' 875 Elm St, New Carlisle OH 45344 (Bellhaven Senior Living (Parent Account))

## NEEDS_REVIEW (2)

### p_d24c15c5ae5f · 00116ETS45BL7DTQP7

Status: **dry_run**

**Before → after**

- `00116ETS45BL7DTQP7.status`: `Active` → `Needs Review`

**Requests**

```
PATCH https://analyst-assessment-production.up.railway.app/api/v1/accounts/00116ETS45BL7DTQP7
{
  "note": "[2026-12-14 bellhaven-sync] status: Active -> Needs Review. Source: https://analyst-assessment-production.up.railway.app/communities. Reason: Under Bellhaven Senior Living but not listed on the Bellhaven website directory or homepage.",
  "status": "Needs Review"
}
```

**Note:** [<date> bellhaven-sync] status: Active -> Needs Review. Source: https://analyst-assessment-production.up.railway.app/communities. Reason: Under Bellhaven Senior Living but not listed on the Bellhaven website directory or homepage.

**Evidence:** no website location matches 1785 Freshley Ave, Alliance 44601 ; revenue 0, AR 0

### p_f39243f27e93 · 0016PVXH4B25HWR7QE

Status: **dry_run**

**Before → after**

- `0016PVXH4B25HWR7QE.status`: `Active` → `Needs Review`

**Requests**

```
PATCH https://analyst-assessment-production.up.railway.app/api/v1/accounts/0016PVXH4B25HWR7QE
{
  "note": "[2026-12-14 bellhaven-sync] status: Active -> Needs Review. Source: https://analyst-assessment-production.up.railway.app/communities. Reason: Under Bellhaven Senior Living but not listed on the Bellhaven website directory or homepage.",
  "status": "Needs Review"
}
```

**Note:** [<date> bellhaven-sync] status: Active -> Needs Review. Source: https://analyst-assessment-production.up.railway.app/communities. Reason: Under Bellhaven Senior Living but not listed on the Bellhaven website directory or homepage.

**Evidence:** no website location matches 90 N Michigan Ave, Coldwater 49036 ; revenue 0, AR 0

## CONFIRM_MATCH (1)

### p_a28ee6df1f9b · 001NXP9X46CWEPSLSV · bellhaven-of-ashtabula

Status: **dry_run**

**Before → after**

- `match_override.website_slug`: `(not checked)` → `bellhaven-of-ashtabula`
- `match_override.account_id`: `(not checked)` → `001NXP9X46CWEPSLSV`

**Requests**

```
LOCAL decisions.db match_overrides
{
  "account_id": "001NXP9X46CWEPSLSV",
  "website_slug": "bellhaven-of-ashtabula"
}
```

**Note:** (none)

**Evidence:** street_not_comparable: 001NXP9X46CWEPSLSV: street=no_street zip=Y city_state=Y name_sim=100 phone=Y 'Bellhaven of Ashtabula' PO Box 517

## PHONE_FIX (15)

### p_68b761f4aa38 · 0010KJFP601YNTZVDA · the-arbors-at-bellhaven-dayton

Status: **dry_run**

**Before → after**

- `0010KJFP601YNTZVDA.phone`: `(216) 659-9837` → `(260) 254-7592`

**Requests**

```
PATCH https://analyst-assessment-production.up.railway.app/api/v1/accounts/0010KJFP601YNTZVDA
{
  "note": "[2026-12-14 bellhaven-sync] phone: (216) 659-9837 -> (260) 254-7592. Source: https://analyst-assessment-production.up.railway.app/communities/the-arbors-at-bellhaven-dayton. Reason: The Bellhaven website directory lists a different phone number for this facility.",
  "phone": "(260) 254-7592"
}
```

**Note:** [<date> bellhaven-sync] phone: (216) 659-9837 -> (260) 254-7592. Source: https://analyst-assessment-production.up.railway.app/communities/the-arbors-at-bellhaven-dayton. Reason: The Bellhaven website directory lists a different phone number for this facility.

**Evidence:** CRM (216) 659-9837 vs website (260) 254-7592 ; area_code_state_mismatch (website area code 260 is IN, facility is in OH)

### p_dc1662b3f9e5 · 0015L38R1Z5947ZZP7 · bellhaven-of-marion

Status: **dry_run**

**Before → after**

- `0015L38R1Z5947ZZP7.phone`: `(330) 314-3109` → `(517) 847-7948`

**Requests**

```
PATCH https://analyst-assessment-production.up.railway.app/api/v1/accounts/0015L38R1Z5947ZZP7
{
  "note": "[2026-12-14 bellhaven-sync] phone: (330) 314-3109 -> (517) 847-7948. Source: https://analyst-assessment-production.up.railway.app/communities/bellhaven-of-marion. Reason: The Bellhaven website directory lists a different phone number for this facility.",
  "phone": "(517) 847-7948"
}
```

**Note:** [<date> bellhaven-sync] phone: (330) 314-3109 -> (517) 847-7948. Source: https://analyst-assessment-production.up.railway.app/communities/bellhaven-of-marion. Reason: The Bellhaven website directory lists a different phone number for this facility.

**Evidence:** CRM (330) 314-3109 vs website (517) 847-7948 ; area_code_state_mismatch (website area code 517 is MI, facility is in OH)

### p_739e08c04a0e · 0017MN2JYAJBDS8WQZ · bellhaven-willow-creek

Status: **dry_run**

**Before → after**

- `0017MN2JYAJBDS8WQZ.phone`: `(216) 898-7925` → `(419) 394-5494`

**Requests**

```
PATCH https://analyst-assessment-production.up.railway.app/api/v1/accounts/0017MN2JYAJBDS8WQZ
{
  "note": "[2026-12-14 bellhaven-sync] phone: (216) 898-7925 -> (419) 394-5494. Source: https://analyst-assessment-production.up.railway.app/communities/bellhaven-willow-creek. Reason: The Bellhaven website directory lists a different phone number for this facility.",
  "phone": "(419) 394-5494"
}
```

**Note:** [<date> bellhaven-sync] phone: (216) 898-7925 -> (419) 394-5494. Source: https://analyst-assessment-production.up.railway.app/communities/bellhaven-willow-creek. Reason: The Bellhaven website directory lists a different phone number for this facility.

**Evidence:** CRM (216) 898-7925 vs website (419) 394-5494 ; area_code_state_mismatch (website area code 419 is OH, facility is in MI)

### p_51e07212969d · 00191H7JR16471SZ34 · bellhaven-at-sycamore-ridge

Status: **dry_run**

**Before → after**

- `00191H7JR16471SZ34.phone`: `(419) 982-7764` → `(260) 365-6510`

**Requests**

```
PATCH https://analyst-assessment-production.up.railway.app/api/v1/accounts/00191H7JR16471SZ34
{
  "note": "[2026-12-14 bellhaven-sync] phone: (419) 982-7764 -> (260) 365-6510. Source: https://analyst-assessment-production.up.railway.app/communities/bellhaven-at-sycamore-ridge. Reason: The Bellhaven website directory lists a different phone number for this facility.",
  "phone": "(260) 365-6510"
}
```

**Note:** [<date> bellhaven-sync] phone: (419) 982-7764 -> (260) 365-6510. Source: https://analyst-assessment-production.up.railway.app/communities/bellhaven-at-sycamore-ridge. Reason: The Bellhaven website directory lists a different phone number for this facility.

**Evidence:** CRM (419) 982-7764 vs website (260) 365-6510 ; area_code_state_mismatch (website area code 260 is IN, facility is in OH)

### p_206dd1716bb9 · 001CVBBCSDM7YHN220 · bellhaven-shores-of-erie

Status: **dry_run**

**Before → after**

- `001CVBBCSDM7YHN220.phone`: `(419) 495-1741` → `(614) 792-9343`

**Requests**

```
PATCH https://analyst-assessment-production.up.railway.app/api/v1/accounts/001CVBBCSDM7YHN220
{
  "note": "[2026-12-14 bellhaven-sync] phone: (419) 495-1741 -> (614) 792-9343. Source: https://analyst-assessment-production.up.railway.app/communities/bellhaven-shores-of-erie. Reason: The Bellhaven website directory lists a different phone number for this facility.",
  "phone": "(614) 792-9343"
}
```

**Note:** [<date> bellhaven-sync] phone: (419) 495-1741 -> (614) 792-9343. Source: https://analyst-assessment-production.up.railway.app/communities/bellhaven-shores-of-erie. Reason: The Bellhaven website directory lists a different phone number for this facility.

**Evidence:** CRM (419) 495-1741 vs website (614) 792-9343 ; area_code_state_mismatch (website area code 614 is OH, facility is in PA)

### p_efe764c22f02 · 001H1JMVZWP46D5VUF · bellhaven-of-zanesville

Status: **dry_run**

**Before → after**

- `001H1JMVZWP46D5VUF.phone`: `(517) 817-8191` → `(814) 599-2533`

**Requests**

```
PATCH https://analyst-assessment-production.up.railway.app/api/v1/accounts/001H1JMVZWP46D5VUF
{
  "note": "[2026-12-14 bellhaven-sync] phone: (517) 817-8191 -> (814) 599-2533. Source: https://analyst-assessment-production.up.railway.app/communities/bellhaven-of-zanesville. Reason: The Bellhaven website directory lists a different phone number for this facility.",
  "phone": "(814) 599-2533"
}
```

**Note:** [<date> bellhaven-sync] phone: (517) 817-8191 -> (814) 599-2533. Source: https://analyst-assessment-production.up.railway.app/communities/bellhaven-of-zanesville. Reason: The Bellhaven website directory lists a different phone number for this facility.

**Evidence:** CRM (517) 817-8191 vs website (814) 599-2533 ; area_code_state_mismatch (website area code 814 is PA, facility is in OH)

### p_0407aca89e18 · 001JQER1RMYKNRLNME · bellhaven-of-goshen

Status: **dry_run**

**Before → after**

- `001JQER1RMYKNRLNME.phone`: `(517) 409-8156` → `(330) 405-6040`

**Requests**

```
PATCH https://analyst-assessment-production.up.railway.app/api/v1/accounts/001JQER1RMYKNRLNME
{
  "note": "[2026-12-14 bellhaven-sync] phone: (517) 409-8156 -> (330) 405-6040. Source: https://analyst-assessment-production.up.railway.app/communities/bellhaven-of-goshen. Reason: The Bellhaven website directory lists a different phone number for this facility.",
  "phone": "(330) 405-6040"
}
```

**Note:** [<date> bellhaven-sync] phone: (517) 409-8156 -> (330) 405-6040. Source: https://analyst-assessment-production.up.railway.app/communities/bellhaven-of-goshen. Reason: The Bellhaven website directory lists a different phone number for this facility.

**Evidence:** CRM (517) 409-8156 vs website (330) 405-6040 ; area_code_state_mismatch (website area code 330 is OH, facility is in IN)

### p_bfc29df9bebe · 001LGFPBJY4N9MB6KL · bellhaven-crossings-of-lima

Status: **dry_run**

**Before → after**

- `001LGFPBJY4N9MB6KL.phone`: `(734) 872-9575` → `(231) 539-3617`

**Requests**

```
PATCH https://analyst-assessment-production.up.railway.app/api/v1/accounts/001LGFPBJY4N9MB6KL
{
  "note": "[2026-12-14 bellhaven-sync] phone: (734) 872-9575 -> (231) 539-3617. Source: https://analyst-assessment-production.up.railway.app/communities/bellhaven-crossings-of-lima. Reason: The Bellhaven website directory lists a different phone number for this facility.",
  "phone": "(231) 539-3617"
}
```

**Note:** [<date> bellhaven-sync] phone: (734) 872-9575 -> (231) 539-3617. Source: https://analyst-assessment-production.up.railway.app/communities/bellhaven-crossings-of-lima. Reason: The Bellhaven website directory lists a different phone number for this facility.

**Evidence:** CRM (734) 872-9575 vs website (231) 539-3617 ; area_code_state_mismatch (website area code 231 is MI, facility is in OH)

### p_960e21561c22 · 001R4PXTUD9R6FNN8V · bellhaven-of-defiance

Status: **dry_run**

**Before → after**

- `001R4PXTUD9R6FNN8V.phone`: `(231) 238-4862` → `(330) 691-2711`

**Requests**

```
PATCH https://analyst-assessment-production.up.railway.app/api/v1/accounts/001R4PXTUD9R6FNN8V
{
  "note": "[2026-12-14 bellhaven-sync] phone: (231) 238-4862 -> (330) 691-2711. Source: https://analyst-assessment-production.up.railway.app/communities/bellhaven-of-defiance. Reason: The Bellhaven website directory lists a different phone number for this facility.",
  "phone": "(330) 691-2711"
}
```

**Note:** [<date> bellhaven-sync] phone: (231) 238-4862 -> (330) 691-2711. Source: https://analyst-assessment-production.up.railway.app/communities/bellhaven-of-defiance. Reason: The Bellhaven website directory lists a different phone number for this facility.

**Evidence:** CRM (231) 238-4862 vs website (330) 691-2711

### p_db9266dee2d3 · 001RJ0D7Z5MAZN5HX5 · bellhaven-healthcare-centre-of-ashland

Status: **dry_run**

**Before → after**

- `001RJ0D7Z5MAZN5HX5.phone`: `(734) 319-7813` → `(517) 314-5115`

**Requests**

```
PATCH https://analyst-assessment-production.up.railway.app/api/v1/accounts/001RJ0D7Z5MAZN5HX5
{
  "note": "[2026-12-14 bellhaven-sync] phone: (734) 319-7813 -> (517) 314-5115. Source: https://analyst-assessment-production.up.railway.app/communities/bellhaven-healthcare-centre-of-ashland. Reason: The Bellhaven website directory lists a different phone number for this facility.",
  "phone": "(517) 314-5115"
}
```

**Note:** [<date> bellhaven-sync] phone: (734) 319-7813 -> (517) 314-5115. Source: https://analyst-assessment-production.up.railway.app/communities/bellhaven-healthcare-centre-of-ashland. Reason: The Bellhaven website directory lists a different phone number for this facility.

**Evidence:** CRM (734) 319-7813 vs website (517) 314-5115 ; area_code_state_mismatch (website area code 517 is MI, facility is in OH)

### p_cbee6152bc62 · 001RJU1X4NBWC1Q0G7 · bellhaven-of-chagrin-falls

Status: **dry_run**

**Before → after**

- `001RJU1X4NBWC1Q0G7.phone`: `(517) 457-9548` → `(231) 283-7448`

**Requests**

```
PATCH https://analyst-assessment-production.up.railway.app/api/v1/accounts/001RJU1X4NBWC1Q0G7
{
  "note": "[2026-12-14 bellhaven-sync] phone: (517) 457-9548 -> (231) 283-7448. Source: https://analyst-assessment-production.up.railway.app/communities/bellhaven-of-chagrin-falls. Reason: The Bellhaven website directory lists a different phone number for this facility.",
  "phone": "(231) 283-7448"
}
```

**Note:** [<date> bellhaven-sync] phone: (517) 457-9548 -> (231) 283-7448. Source: https://analyst-assessment-production.up.railway.app/communities/bellhaven-of-chagrin-falls. Reason: The Bellhaven website directory lists a different phone number for this facility.

**Evidence:** CRM (517) 457-9548 vs website (231) 283-7448 ; area_code_state_mismatch (website area code 231 is MI, facility is in OH)

### p_a65fb024328c · 001U1750VLVJAGG1S5 · bellhaven-gardens-of-monroe

Status: **dry_run**

**Before → after**

- `001U1750VLVJAGG1S5.phone`: `(814) 291-2902` → `(814) 412-2218`

**Requests**

```
PATCH https://analyst-assessment-production.up.railway.app/api/v1/accounts/001U1750VLVJAGG1S5
{
  "note": "[2026-12-14 bellhaven-sync] phone: (814) 291-2902 -> (814) 412-2218. Source: https://analyst-assessment-production.up.railway.app/communities/bellhaven-gardens-of-monroe. Reason: The Bellhaven website directory lists a different phone number for this facility.",
  "phone": "(814) 412-2218"
}
```

**Note:** [<date> bellhaven-sync] phone: (814) 291-2902 -> (814) 412-2218. Source: https://analyst-assessment-production.up.railway.app/communities/bellhaven-gardens-of-monroe. Reason: The Bellhaven website directory lists a different phone number for this facility.

**Evidence:** CRM (814) 291-2902 vs website (814) 412-2218 ; area_code_state_mismatch (website area code 814 is PA, facility is in MI)

### p_a9e0841e5da3 · 001UELXDAKFRKB8932 · bellhaven-of-port-clinton

Status: **dry_run**

**Before → after**

- `001UELXDAKFRKB8932.phone`: `(614) 512-8712` → `(330) 733-6423`

**Requests**

```
PATCH https://analyst-assessment-production.up.railway.app/api/v1/accounts/001UELXDAKFRKB8932
{
  "note": "[2026-12-14 bellhaven-sync] phone: (614) 512-8712 -> (330) 733-6423. Source: https://analyst-assessment-production.up.railway.app/communities/bellhaven-of-port-clinton. Reason: The Bellhaven website directory lists a different phone number for this facility.",
  "phone": "(330) 733-6423"
}
```

**Note:** [<date> bellhaven-sync] phone: (614) 512-8712 -> (330) 733-6423. Source: https://analyst-assessment-production.up.railway.app/communities/bellhaven-of-port-clinton. Reason: The Bellhaven website directory lists a different phone number for this facility.

**Evidence:** CRM (614) 512-8712 vs website (330) 733-6423

### p_c5c5c16f1436 · 001UKEFGADQ8YCZ4YM · bellhaven-meadows-of-findlay

Status: **dry_run**

**Before → after**

- `001UKEFGADQ8YCZ4YM.phone`: `(330) 975-2492` → `(231) 533-2969`

**Requests**

```
PATCH https://analyst-assessment-production.up.railway.app/api/v1/accounts/001UKEFGADQ8YCZ4YM
{
  "note": "[2026-12-14 bellhaven-sync] phone: (330) 975-2492 -> (231) 533-2969. Source: https://analyst-assessment-production.up.railway.app/communities/bellhaven-meadows-of-findlay. Reason: The Bellhaven homepage 'New this year' notice lists a different phone number for this facility.",
  "phone": "(231) 533-2969"
}
```

**Note:** [<date> bellhaven-sync] phone: (330) 975-2492 -> (231) 533-2969. Source: https://analyst-assessment-production.up.railway.app/communities/bellhaven-meadows-of-findlay. Reason: The Bellhaven homepage 'New this year' notice lists a different phone number for this facility.

**Evidence:** CRM (330) 975-2492 vs website (231) 533-2969 ; area_code_state_mismatch (website area code 231 is MI, facility is in OH)

### p_48eb584f104c · 001WR41PYNWXCAE2X4 · bellhaven-of-kettering

Status: **dry_run**

**Before → after**

- `001WR41PYNWXCAE2X4.phone`: `(419) 600-2603` → `(231) 269-5449`

**Requests**

```
PATCH https://analyst-assessment-production.up.railway.app/api/v1/accounts/001WR41PYNWXCAE2X4
{
  "note": "[2026-12-14 bellhaven-sync] phone: (419) 600-2603 -> (231) 269-5449. Source: https://analyst-assessment-production.up.railway.app/communities/bellhaven-of-kettering. Reason: The Bellhaven website directory lists a different phone number for this facility.",
  "phone": "(231) 269-5449"
}
```

**Note:** [<date> bellhaven-sync] phone: (419) 600-2603 -> (231) 269-5449. Source: https://analyst-assessment-production.up.railway.app/communities/bellhaven-of-kettering. Reason: The Bellhaven website directory lists a different phone number for this facility.

**Evidence:** CRM (419) 600-2603 vs website (231) 269-5449 ; area_code_state_mismatch (website area code 231 is MI, facility is in OH)
