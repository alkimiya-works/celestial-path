# External Atlas profile v5

**Proposed for [storage](https://github.com/alkimiya-works/celestial-path/issues/20) and [settlement](https://github.com/alkimiya-works/celestial-path/issues/42).** No format has shipped. Keep tickets, points, Star Remnants, builds, previews, seals and history in one external JSON profile under `%LOCALAPPDATA%\CelestialPath\`. Never read or change campaign saves. Do not serialize actor handles. Keep the sandbox in a different test lineage with no normal awards or transfers of value.

## Scope and failure policy for review

**First comparison.** Use one local Windows-user profile independent of character, campaign slot and Steam account. Assume no Steam Cloud sync. Show “Local Atlas progress is shared on this Windows account” before first use and after recovery. Recheck current story and equipment evidence on each opening. A previous character's proof never carries over. Switching devices or Windows accounts may start empty.

| Choice | Benefit | Cost or abuse case |
| --- | --- | --- |
| Shared local profile | No slot discovery or save access. A second loadout can use earned progression. | Two players sharing a login share spending power and can consume each other's tickets. Restoring a campaign save can diverge from the Atlas. |
| Independent slot or character profiles | Would isolate spends. | No reliable binding or reload signal is established. Guessing from names risks charging the wrong player. Creating fresh identities invites repeated starter grants. Defer. |
| Charge at the durable, confirmed start | Prevents free exits after seeing an unfavorable fight. Recovery needs one known commit point. | A crash or entry fault just after commit can consume the last ticket before control. Show that risk before confirmation. Keep the charge and flag the fault. |
| Automatic refund on interruption | Would avoid some false charges. | A forced exit after confirmed income would recover the stake and retain income. Do not use this rule in the first comparison. |

A pre-commit crash leaves the old balance intact. After a confirmed start retain the ticket debit, optional commitment and every **confirmed** earning. With lost continuity, close as interrupted after safe cleanup. Award no guessed income, clear, point, replacement ticket, sealing bonus or item. A durable terminal already committed remains final. Show pending evidence separately. This policy accepts occasional false charges and external versus campaign divergence. It requires maintainer review.

## Snapshot

The [in-memory replay](../analysis/design/check_atlas_profile.py) starts with **test** funds of 10 and one separate boss opportunity. A fresh normal profile should have zero paid stock, no seals and no inferred grants. Unlocking the roots still requires [admission](ATLAS.md#access).

```json
{
  "schema_version": 5,
  "graph_revision": "alpha-5",
  "epoch": "c87562d7-c161-4164-9794-5e86faf111f6",
  "revision": 0,
  "last_id": 0,
  "cleared": [],
  "unlocked": ["stone_altar", "stonemire"],
  "tickets": [0, 0, 0, 0],
  "boss_stock": 1,
  "remnants": 10,
  "points": 0,
  "build_options": [],
  "offers": {},
  "accepted": {},
  "plan": null,
  "active": null,
  "history": [],
  "unresolved": [],
  "stats": {"sealed": 0, "failed": 0, "abandoned": 0, "interrupted": 0, "personal_kills": 0}
}
```

| Field | Meaning and invariant |
| --- | --- |
| `epoch`, `revision`, `last_id` | Profile lineage UUID, compare-and-replace generation and increasing high-water mark shared by mission kinds. On explicit selection allocate the next ID. Never reuse a cancelled ID. The settlement key is `[kind, epoch, id]`. A draw seed, revival or save reload never creates a second result. |
| `cleared`, `unlocked` | Unique stable site IDs in [chart order](data/atlas.json). Recompute roots plus children of any seal. Validate ancestry. A current hold preserves prior progress. |
| `tickets`, `boss_stock` | II, III, IV and V counts. No I balance. The [boss mission](https://github.com/alkimiya-works/celestial-path/issues/41) comparison uses independent stock. |
| `remnants`, `points`, `build_options` | Spendable net confirmed income, lifetime Constellation points earned and approved choices. The comparison awards one point after ordinary seals 1, 2, 3, 5, 7 and 10, repeats included. Derive available points by subtracting committed allocations. Test allocations stay empty. Production awards, refunds, prices and effects remain open. Never spend campaign skill points. |
| `offers`, `accepted`, `plan` | Frozen offers keyed by site, each with its original selection digest in `accepted[site]`. An explicit selection copies one into `plan`. Focusing another star preserves each offer. Cancel releases selection and reserves nothing. After settlement retire only the used offer and its digest. Preserve stale previews as held until explicit review. |
| `active` | One committed run, including debit, investment, aid, credit ledger, pending evidence and objective progress. States are `transferring`, `running` and `technical_hold`. |
| `history`, `stats`, `unresolved` | Last 32 terminal rows in the example, lifetime counts and evicted rows with pending income or uncertain delivery. Never prune unresolved work, high-water marks or earned seals with the display window. History cannot authorize another request. |

Use nonnegative integers below 2⁵³ for counts. Reject duplicate keys, boolean counts, invalid ancestry, unknown versions and conflicting ownership. Quarantine unexplained balances. The test ledger is illustrative. Engine persistence still needs a durable reconciliation log.

## Two checks for each preview

Under [#36](https://github.com/alkimiya-works/celestial-path/issues/36), first validate the envelope and restore the profile. Then rebuild the full current evidence on load and immediately before **Open Starpath** under the writer lock. Compare the original selection digest, current approval evidence and visible fields. Reject a missing value, a stale offer or a revoked approval before transfer or spending. Display the failing reason and keep other offers, stock and seals. Never silently draw another.

| Identity | Include in the comparison |
| --- | --- |
| Scope | Graph revision, game build, content, phase, field, named sources, story and hub eligibility, site revision, independently settled transform, boundary, placement, recovery, crime isolation and return proof. An anchor or proposed offset cannot fill the transform. |
| Route | Generation and density settings, objective, variant, title, full schedule digest, resolved roster digest, marked groups, mode, seed, effect support, departures, replacement ownership, capacity, terminal and clock. Timing review is a separate evidence ID. Active time and contacts may be unknown. |
| Roll | Copy the site's exact risk-filtered `radius_spread_m` to `ordered_pairs`. Bind zero-based `layout_index`, selected `layout` with both affixes, radius, spread and risk, and the quote edition. The retired `layout.ticket` was a draw index. Only the tier determines ticket cost. |
| Value | Reward revision, family, band, every ordered item/count/percentage outcome, access and delivery evidence, socket approval if relevant, build revision, investment, aid, ticket cost and award rules. Recheck actual funds and equipped support. |

### Canonical comparison bytes

Use the [checker](../analysis/design/check_atlas.py) as a reference for offline consumers. Hash the **complete current comparison object** (`fixture(card, content)` in the test) before adding `comparison`. Exclude the stored digest itself. The profile envelope has exactly `profile` and `sha256`, with the latter computed over the profile object alone. Both digests are lowercase SHA-256 hex. Require UTF-8 without BOM, leading or trailing whitespace or newline in the **canonical bytes**. Input files may be pretty printed.

1. Parse JSON with unique string keys. Reject unpaired surrogates, non-finite numbers and invalid UTF-8. Preserve Unicode code points without normalization. Sort object keys recursively by Unicode scalar value. Preserve array order, including marks and probabilities.
2. Use CPython 3.14 `json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode("utf-8")`. Use lowercase JSON literals, standard JSON string escapes and CPython's shortest round-tripping binary64 float spelling, including `.0` for integral floats. Integer `1`, float `1.0` and boolean `true` differ. A native implementation must reproduce these bytes or withhold comparison.
3. The [vectors](../analysis/design/fixtures/pr45/digests.json) supply byte hex and digests for empty, reordered Unicode/escape and decimal encoding cases. The v5 route and resolved identities use the same encoding with their own [payloads](ATLAS.md#planning-contract). The offline generation digest covers the Atlas object and the six reviewed content digests as `{"atlas": atlas, "inputs": REVIEWED}`. The same review generation applies when a missing file uses its checked excerpt.
4. The Sunrise vector uses the base test topology, normal route, material edition, index 1, no investment and a synthetic evidence bundle. Hash that bundle into `comparison`. Hash the complete returned preview including `comparison` into `accepted[site]` on first selection. Keep it independently of the editable confirmation copy until retirement. At both gates require exact agreement with the stored offer, this acceptance record and today's independently approved catalogue. A fresh, internally valid 15/10 offer cannot replace the saved 18/10 choice. A fixture digest grants no permission.

A checksum detects damage. It cannot authenticate the writer or prove freshness.

## From preview to receipt

1. On explicit confirmation commit the frozen plan, key, ticket debit and separate investment together before travel. Reject duplicate starts and insufficient funds. Until safe control is verified, suppress spawns. A failed entry consumes no aid. Preserve the committed costs, arrange safe return and reject a late control callback.
2. Deduplicate authorized earnings by run and source. Keep pending evidence unspendable. Move a confirmed amount to both the ledger and net balance together. For the separate unapproved reward trial in #32 use `[kind, run, threshold_pct]`, retaining the supporting group or pact and slot generations. A withdrawal, replacement or missing actor creates no credit. Do not combine that trial with the illustrative #42 amounts below.
3. A safe nearby revival preserves the same key, enemies, goals, deaths, withdrawals, pending replacements, build and earnings. Deduplicate falls. No safe point means technical hold and cleanup. No new opening, fabricated fight or automatic refund. Keep the first committed terminal immutable. Simultaneous unresolved fall and seal events require ordering evidence before settlement.
4. In one successful terminal write record the seal, links, eligible ticket awards, point change, bonus, history, statistics and a **closed** vanilla intent. Failure or abandonment keeps confirmed earnings and costs, with zero seal awards. Record interrupted play separately. No later terminal may pay again.
5. Permit at most one request on the original commit path. A crash before the call can leave an unsent closed intent. Report uncertainty and never replay it. [#19](https://github.com/alkimiya-works/celestial-path/issues/19) and [#33](https://github.com/alkimiya-works/celestial-path/issues/33) need independent proof of the promised item. Record confirmed, refused, unsent or unconfirmed including partial quantity. Update only the matching receipt on late evidence. Inventory versus ground remains open. Never issue both or retry a grant through another path.

### Worked records

With I and II sealed, open III on the last ticket. From 10 invest 4, confirm 2 and use the last available aid. This shortened test record preserves one player kill and a designated fall. It does not prove live continuity.

```json
{
  "key": ["ordinary", "c87562d7-c161-4164-9794-5e86faf111f6", 3],
  "status": "running",
  "aid": 0,
  "revived": ["pack-1/group-1/slot-2/spawn-2/fall"],
  "debit": 1,
  "investment": 4,
  "credits": {"pack-1/group-1/slot-1/spawn-1/test-credit": 2},
  "pending": {},
  "progress": {"deaths": ["1/1/1/1/player", "1/1/2/2/fall"], "withdrawn": [], "personal_kills": 1}
}
```

Failure, abandonment or interruption after confirmation leaves **8**. On a separate seal the illustrative bonus of 6 brings the balance to **14**. A material draw of 99 yields this independent receipt.

```json
{
  "item": "Item_gimmick_snake_boss_scales_01",
  "quantity": 3,
  "draw": 99,
  "status": "unconfirmed",
  "confirmed": 0,
  "closed": true
}
```

The example uses `pack/group/slot/generation/source`. The second slot fell after replacement. Reject the retired first generation, duplicates, cleanup, disappearance and confirmed withdrawal as kill evidence. Count the current designated death once, with positive player attribution required for a personal kill.

Each terminal summary retains the key, site, tier, objective, variant, layout index, comparison and acceptance digests, result, debit, awards, investment, earned and pending amounts, bonus, personal kills, observed progress and receipt. Track elapsed and active time, contacts, deaths, withdrawals and unresolved work separately. Missing measurements stay null. A short legitimate run stays sealed.

## Recovery cases for engine

- **Write interruption.** Serialize writers. Check expected revision, flush and validate a same-directory temporary file, preserve the previous valid generation, replace atomically and verify. Never replace a good backup with corruption. An incomplete temporary file cannot authorize travel or payout.
- **Restart.** An intact active record without affirmative same-process continuity enters technical hold. Reconcile and record interruption. JSON cannot restore a fight. No reliable vanilla reload detector is assumed. Reloading a different save may leave a different inventory and the same external balance. Do not scan saves or infer a compensating grant.
- **Rollback.** Retain damaged or conflicting copies for review. Offer explicit restore of a validated backup with a warning about lost credits, resurrected tickets or duplicate-looking balances. Preserve known high-water marks, retire active work and stale previews, close uncertain deliveries, then start a new lineage while retaining old receipt identities. No automatic dispatch on restore. Rolling back all local copies together can look valid. The test accepts that stale envelope on its own. No local witness survives such a rollback reliably.
- **Migration.** Preserve original bytes. The only automatic fixture is an empty unpublished v2 profile moving once to v5 with zero funds, no boss stock and a new epoch. Hold populated legacy profiles, v3, v4, ambiguous and future data for explicit ID mapping. Preserve seals, balances, history and uncertain receipts. Never promote an old preview to a ready card.

[Reproduce offline](ATLAS.md#reproduce-offline). Engine tests still need real filesystem faults, competing writers, receipt correlation, continuity and removal checks.
