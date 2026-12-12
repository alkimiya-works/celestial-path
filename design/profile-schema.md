# External Atlas profile v3

**Design input to [#20](https://github.com/alkimiya-works/celestial-path/issues/20) and [#42](https://github.com/alkimiya-works/celestial-path/issues/42) · 2026-12-13.** Store versioned JSON under `%LOCALAPPDATA%\CelestialPath\`. Never read a save file to reconstruct a transaction, persist actor handles or write campaign state. A profile grants no proof of story completion, content safety or inventory delivery. The storage backend, production rates and spending choices remain open.

## Snapshot

The [offline examples](../analysis/design/check_atlas_profile.py) start with a **test** balance of 10 and one separate boss opportunity. Neither is a proposed starting grant. A fresh normal profile has no seals or paid tickets. The two unlocked roots still require [access and approval](ATLAS.md#access).

```json
{
  "schema_version": 3,
  "graph_revision": "alpha-3",
  "epoch": "c87562d7-c161-4164-9794-5e86faf111f6",
  "revision": 0,
  "last_id": 0,
  "cleared": [],
  "unlocked": ["stone_altar", "stonemire"],
  "tickets": [0, 0, 0, 0],
  "boss_stock": 1,
  "remnants": 10,
  "build_options": [],
  "plan": null,
  "active": null,
  "history": [],
  "stats": {"sealed": 0, "failed": 0, "abandoned": 0, "interrupted": 0, "personal_kills": 0}
}
```

| Field | Meaning and invariant |
| --- | --- |
| `epoch`, `revision`, `last_id` | Unique profile lineage, compare-and-replace generation, monotone high-water mark shared across mission kinds. Allocate the next ID once when freezing a plan. Never recycle a cancelled ID. The run key is `[kind, epoch, id]`, with `[epoch, id]` denoting #40's run. The seed, attempt and save slot cannot authorize a second result. |
| `cleared`, `unlocked` | Stable site IDs in [chart order](data/atlas.json), unique and reachable from an earned predecessor. Cache the roots and every child of any seal. Recompute and compare at load. A current hold does not erase a seal. |
| `tickets`, `boss_stock` | Counts for II, III, IV, V in order. No I balance. Boss opportunity is an isolated test counter for [#41](https://github.com/alkimiya-works/celestial-path/issues/41). Never exchange them. Stock is spendable only when the exact selection passes. |
| `remnants`, `build_options` | Confirmed Star Remnants net of committed investments, plus stable IDs for separately approved progression in [#39](https://github.com/alkimiya-works/celestial-path/issues/39). Empty options today. Keep ownership separate from equipped, map-scoped effects. Pending amounts cannot fund a spend. |
| `plan`, `active` | One frozen selection and at most one admitted run in this minimal example. With neither, return to the chart. An idle preview reserves no funds. A technical hold cannot open another run. |
| `history`, `stats` | Last 32 terminal summaries in the test, lifetime results and confirmed personal kills. Eviction never lowers the high-water mark, clears, balances or counters. Preserve unresolved receipts and pending earnings outside the display window until reconciled. A history row cannot trigger a transaction. |

Use bounded non-negative integers for counts and amounts, below 2⁵³ in fixtures. Reject boolean counts, overflow, duplicate keys or identities, invalid enums, broken ancestry, a future revision or inconsistent sums. Check balances against the last trusted checkpoint and subsequent accepted events. Quarantine conflicts. The window and single prepared selection are proposals.

## Two checks for each preview

Persist the [rolled plan](ATLAS.md#planning-contract) before displaying it. Rebuild current evidence at load, then again on **Open Starpath** before committing any cost or starting travel. [#36](https://github.com/alkimiya-works/celestial-path/issues/36) compares every visible field and a stable comparison digest covering the full resolved definition. Explain a mismatch, preserve the held preview and all prior results, and require an explicit new choice. A digest alone cannot stand in for current approval.

| Part of `plan` | Compare against current inputs |
| --- | --- |
| Scope | Graph, build, content, region, field, phase, settled transform, boundary, named sources, post-Umbra or isolated sandbox state, eligible site and unlocked tier. |
| Route | Ordinary terminal, objective ID and variant, [v3 route digest](ATLAS.md#review-inputs), current display revision, ordered resolved roster digest, pack and slot roles, hostility, departures, capacity, turnover, placement, pace evidence, return and deadline or null. |
| Draw | Exact ordered legal layout list, zero-based index, selected IDs and values, affix mode, draw revision, seed, ordered six group triples, cue and effect support. The internal `layout.ticket` is an index. It never pays admission. |
| Offer | Edition, tier band, risk, family, mode, three ordered name/count/percentage outcomes, recipe and access proof, item safety and each independent delivery approval. Socket proof is separate. |
| Spend | Display and confirm admission and optional investment independently. Compare cost and build revisions, aid, recovery safety and the proposed award rules. Check actual funds and stock under the same writer lock. |

The checker uses SHA-256 of sorted compact JSON over synthetic current evidence. The fixture pins revisions and uses symbolic proofs. #17 and #20 still need actual durable evidence and comparison rules.

## From preview to receipt

1. Serialize by expected revision. In one durable admission write record the key, frozen plan, ticket debit, separate confirmed investment and initial active state. At I debit zero tickets. At II–V debit exactly one at that tier. Reject insufficient funds, withheld content or a reused key before transfer. A duplicate cannot become a new request.
2. Within the run deduplicate each authorized credit by run and stable source, including encounter, pack, slot, spawn instance and earning rule where applicable. Preserve pending amounts separately. Confirm once, atomically moving the amount from pending into the owned balance and the confirmed event ledger. A withdrawal, disappearance, mere callback or additional life is no source. Show confirmed, pending and available separately.
3. Retain objective counters and ownership, resolved actors, pending departures, effects, revival tokens, remaining aid and earnings. Store durable identities only. [#22](https://github.com/alkimiya-works/celestial-path/issues/22#issuecomment-7654530184) validates the same live encounter and a safe nearby point before consuming aid once. Never recreate the fight from JSON. With aid but no safe point, stop in `technical_hold`, preserve the evidence and arrange safe cleanup. Record `interrupted` only after reconciliation. No automatic refund, restart or player failure.
4. Commit one terminal result under the run key. A successful seal writes the clear, new unlocks, eligible ticket draws and exact outputs, sealing bonus, history, statistics and a **closed** vanilla dispatch intent together. Failure or abandonment leaves the charge and confirmed earnings intact, with zero completion awards and no dispatch. Never evaluate a late terminal against a fresh run. Keep technical interruptions distinct. A missing source acknowledgement stays unresolved, even after a terminal.
5. Dispatch only from the original successful commit path. A new process may see a closed intent before any actual call. Report uncertainty and never replay it. [#19](https://github.com/alkimiya-works/celestial-path/issues/19) and [#33](https://github.com/alkimiya-works/celestial-path/issues/33) need one attributable delta for the promised item. Full confirmation, partial or unknown delivery, proven refusal with zero change and known unsent are separate. Correct only the matching receipt on late evidence. Never issue a second request or ground fallback after an ambiguous grant. A preselected ground mode needs independent lootable-field proof. External balance repair never sends a vanilla request and a receipt never adds Star Remnants.

### Worked records

In a separate test with I and II already sealed and 10 Star Remnants, open III with the last ticket. Invest 4 and confirm 2. The abbreviated `active` fixture after the last available revival retains one personal kill and a designated fall. Its event names are synthetic. The engine must also attest current roster, position and pending work. One aid is a test parameter.

```json
{
  "key": ["ordinary", "c87562d7-c161-4164-9794-5e86faf111f6", 3],
  "status": "running",
  "aid": 0,
  "revived": ["encounter-1/pack-1/slot-2/spawn-2/fall"],
  "debit": 1,
  "investment": 4,
  "credits": {"encounter-1/pack-1/slot-1/spawn-1/test-credit": 2},
  "pending": {},
  "progress": {"deaths": ["bound-1/player", "bound-2/fall"], "withdrawn": [], "personal_kills": 1}
}
```

Each terminal row retains key, site, tier, objective and variant, comparison, result, ticket debit and awards, investment, earned, pending, bonus, personal kills, observed progress and receipt or null. Preserve actual contacts, deaths, withdrawals, outstanding work, active and elapsed times separately when available. Keep unknowns explicit. Review the last result by key, then show the next eligible source on the chart.

Failure or abandonment ends at **8**. In the successful branch, a 240-second synthetic win with a 6-unit bonus ends at **14**. A material test draw of 99 yields this independent receipt. The pending inventory cannot increase or reduce that balance.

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

## Recovery cases for engine

- **Write interruption.** Validate in memory, write and flush a same-directory temporary file, verify it, preserve the previous valid generation, replace atomically and verify again. Never replace the last good backup with corruption. Before durable admission no travel or spawn may occur. Before durable settlement no completion call may occur.
- **Reload.** An identical idle plan must pass both checks. An active reload needs affirmative evidence of the exact live run and progress. On process loss or uncertain ownership, quarantine the run. Keep confirmed balances and reconcile pending work. No free opening, unearned clear, invented death or repeat payment.
- **Rollback.** A valid backup can predate a debit, credit, clear or dispatch. Require independent evidence of the last committed revision and digest before resuming writes. The in-memory check supplies this witness as a test input. Without trustworthy evidence keep suspect generations, show last known history read-only and block spending, admission and dispatch. Reconcile explicitly, retain the ID high-water mark and rotate lineage before resuming after recovery. Epoch rotation alone cannot discover lost transactions. A local profile cannot defeat restoration of every copy or make a game grant atomic with an external write.
- **Migration.** Preserve original bytes and back up first. Validate the source version and map IDs and tiers explicitly on a copy. Recompute unlocks and retire old previews. The only automatic example is an empty unpublished `alpha-2` profile moving once to `alpha-3` with zero balances and a new epoch. Hold populated, ambiguous and future profiles for a reviewed migration that preserves historical identities, counters and uncertain receipts. Never turn a boss-bound preview into a playable Starpath.

Run `python -IB -X utf8 analysis/design/check_atlas_profile.py` with the [pinned Git objects](ATLAS.md#reproduce-offline). The replay models transitions in memory. Engine tests still need filesystem faults, competing writers, stale backups, delivery correlation and live continuity.
