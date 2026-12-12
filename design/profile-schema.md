# External Atlas profile v2

Design input to [#20](https://github.com/alkimiya-works/celestial-path/issues/20). Only the external JSON under `%LOCALAPPDATA%\CelestialPath\` owns these facts. Do not query or modify save files, add knowledge, infer delivery from a save or embed live actor handles. Recheck [access](ATLAS.md#access) through #23 even with a valid profile. The example is synthetic and carries no live approval.

## Snapshot

The following is a prepared Stone Altar request before travel. It is the synthetic base example from the [offline checker](../analysis/design/check_atlas.py). No deadline is configured. Each prepared request records a frozen preview. This is a planning record only. How the player qualifies for a new chronicle remains open.

```json
{
  "schema_version": 2,
  "graph_revision": "alpha-2",
  "revision": 1,
  "epoch": "155a125d-03cf-4897-8430-e5f061d8b036",
  "last_id": 1,
  "unlocked": ["stone_altar", "stonemire"],
  "cleared": [],
  "plans": [
    {
      "id": 1,
      "comparison": "14d4ffb95dbe88976aba09a0462ad509838aa95c179a58e0c2a40d02ae84aa58",
      "build": "fixture-2.06.1",
      "content": "base",
      "site": "stone_altar",
      "tier": 1,
      "objective": "purge", "variant": "normal",
      "boss": "MiddleBoss_Sizlek_DualDagger_50801",
      "time_limit_s": null,
      "layout": {
        "ticket": 0, "prefix": null, "suffix": null,
        "radius_m": 12, "spread_m": 2.5
      },
      "quote": {
        "band": "I", "risk": "standard", "mode": "automatic",
        "edition": "material", "family": "scale",
        "outcomes": [
          ["Item_gimmick_snake_boss_scales_01", 1, 93],
          ["Item_gimmick_snake_boss_scales_01", 2, 6],
          ["Item_gimmick_snake_boss_scales_01", 3, 1]
        ]
      }
    }
  ],
  "active": null,
  "history": [],
  "stats": {
    "clears": 0, "failed": 0, "abandoned": 0, "interrupted": 0, "personal_kills": 0
  }
}
```

| Field | Meaning and invariant |
| --- | --- |
| `schema_version` / `graph_revision` | Shape and meaning of node IDs respectively. Each `site` is the [chart](data/atlas.json) ID at that revision's fixed tier. Never reuse an ID for a different site or tier. |
| `revision` / `epoch` / `last_id` | Single-writer snapshot revision, fresh UUID for an identity namespace, highest plan sequence allocated in it. Start a new profile at revision and sequence zero. Increment revision per successful replacement. IDs increase within the epoch and never wrap or recycle. |
| `cleared` / `unlocked` | Unique site IDs in chart order. The durable clear set outlives recent history. Unlocks are the two roots plus all nodes with any cleared parent. Require exact equality and a path of clears to each cleared site. Compute before filtering current approvals. |
| `plans` | Unique per-request previews, including the active one. Allocate the sequence once for a newly authorized request. Reopening uses the same ID. `comparison` identifies the complete definition and evidence revisions below. No cached approval can authorize entry. |
| `active` | Null or e.g. `{"id":1,"attempt":1,"state":"running"}` referring to one plan. At first launch the plan's `(epoch,id)` becomes the run ID. New attempts increment `attempt` under that same ID. State is `running` or `stopped` awaiting #22 disposition. No second active run. |
| `history` | Last 32 terminal runs in commit order, oldest first. Keep one row per run, disjoint from prepared IDs. Retain site, tier, objective, variant, final attempt, result, observed totals and closed reward facts. A declined preview or superseded attempt adds no row. |
| `stats` | Lifetime terminal run counts by result and confirmed player kills in their **final recorded attempts**. Do not sum provisional retries. Interrupted runs contribute zero kills when evidence is lost. A repeat clear adds one to `clears` even if the site is sealed. No counter derives from item delivery. |

Use JSON objects with unique keys, exact required fields, nonempty case-sensitive names, finite distances and nonnegative safe integers through 2⁵³ − 1 for counts and sequences. IDs, attempts and any configured deadline in seconds are positive. Null explicitly means no deadline. Reject booleans as integers, unknown enums and overflows. New profiles start with the two roots and otherwise empty sets, lists, zero totals and null active. Lack of story access must still hide progression.

Check references, unique IDs through `last_id`, active membership, result and receipt consistency, totals covering retained rows, and equality while all history fits. Keep valid history independent of preview eligibility. A held preview cannot launch. Never infer a payout from a historical quote.

## Two checks for each preview

At **load**, and again at **Enter before travel, attempt changes or any spending**, [#36](https://github.com/alkimiya-works/celestial-path/issues/36#issuecomment-7651967141) rebuilds the eligible definition for the saved selection. Ask for fresh evidence at both checks. Reject missing, changed, unknown or revoked inputs. Show which check failed and leave earned clears, existing receipts, counters and the old preview intact. Do not reinterpret a ticket, offer a replacement in place or redraw. A different card needs a separate authorized request.

| Compare from current evidence | What must match |
| --- | --- |
| Scope and access | Graph revision, story gate or isolated sandbox, earned unlocks, running build, active base or `dlc_01` sources, resolved identities, field, region and phase, exact settled player transform, boundary and return. A named site alone cannot establish any of these. |
| Encounter | Objective ID **and variant**, all four ordered chapters, every repeated recipe, ordered packs and slots, exact actor names, role, hostility, withdrawal and credit rules, pacing, native stats, configured deadline or null, boss and last placement. Require current site, cue, boss, capacity, turnover and route evidence including duration and contacts. |
| Draw | Tier, complete ordered eligible layout list, zero-based ticket, selected prefix and suffix IDs and values, risk and band. Rebuild in numeric order. The entire list and selected tuple must match. |
| Reward | Exactly one edition, family, delivery mode and three ordered `[name, quantity, final percent]` outcomes. Check all names and amounts, total 100%, item state, natural acquisition, recipe or service access, safety and independent evidence for each outcome. Require separate equipment review for any socket edition. |

Use the [planning contract](ATLAS.md#planning-contract). `comparison` is an opaque stable value from #17 covering resolved data, approvals and source revisions, **never an approval flag**. Change it if an ordered encounter, transform, eligibility or evidence changes. Require an exact match to all saved visible fields too. The example uses SHA-256 over a compact sorted-key JSON **fixture** with ordered arrays, symbolic transforms and invented report IDs. It illustrates the comparison, without prescribing an engine hash or certifying the content. No runtime authorization exists here.

## From preview to receipt

1. Persist the preview before showing it. Persist `active` before travel or any spawn. Revalidate every launch. Only callbacks for the matching running epoch, ID, attempt, encounter, pack, slot and spawn instance may advance combat. Deduplicate deaths within the attempt. Never reconstruct actors, credits or a retry from history.
2. A stop wins over same-update progress. If #22 needs to decide, persist `stopped` and ignore late combat callbacks. Only its explicit retry authorization can start a fresh attempt with the same plan. Carryover stays with #22. Voluntary abort or final failure closes the run with `abandoned` or `failed` and null `reward`. Reconcile actors and return safely. An unconfirmed target remains a [#24 hold](https://github.com/alkimiya-works/celestial-path/issues/24), never proof of a clear.
3. On the first committed boss success, freeze the run against further events. Resolve the independent [#32 reward draw](https://github.com/alkimiya-works/celestial-path/blob/12d675586ef77a3411da4d810b4f6faf2ed0f300/design/REWARDS.md#one-clear-one-request) once. Record its ticket, edition, chosen name and quantity, and mark the request closed **before** attempting delivery. The request identity is the run ID. In one profile replacement append the terminal row, update totals, union the site into `cleared`, recompute `unlocked`, detach the finished preview and clear `active`. Use the same terminal write for non-success, changing only history, totals and execution records. No new authorization follows from this bookkeeping.
4. Only the live successful writer of that transition may dispatch once after persisting the closed marker and rechecking the item and mode. A second event, return, retry, launch from disk or recovery never dispatches. On a write fault, block dispatch, report **Progress not saved**, keep the in-memory result frozen and prioritize safe cleanup. On a stale item or mode, keep the clear and record no dispatch. Never offer a replacement payout.

For the sample, bind attempt 1 at revision 2. One bandit falls before contact. The player engages and kills 237 more across 23 fights. A confirmed fatal fall of the bound boss commits this **single history row** at revision 3. Reward ticket 93 is the first double outcome. The 295 active seconds prompt a hold for future review. The clear stands.

```json
{
  "epoch": "155a125d-03cf-4897-8430-e5f061d8b036",
  "id": 1, "attempt": 1, "site": "stone_altar", "tier": 1,
  "objective": "purge", "variant": "normal", "result": "clear", "personal_kills": 237,
  "observed": {
    "planned": 238, "contacts": 237, "minimum_deaths": 238,
    "primary_deaths": 238, "withdrawn": 0, "unconfirmed": 0,
    "settled": 23, "boss_defeated": true, "active_ms": 295000, "elapsed_ms": 361000
  },
  "reward": {
    "request_closed": true, "edition": "material", "draw": 93,
    "item": "Item_gimmick_snake_boss_scales_01", "quantity": 2,
    "mode": "automatic", "receipt": "unconfirmed", "confirmed": 0
  }
}
```

Now `plans` is empty, `active` is null, `cleared` holds `stone_altar`, and the two roots plus `sunrise` and `abyss_0089` are unlocked. Totals are one clear and 237 personal kills. The next revision may correct **only** the receipt and attributable count. A second authorized run ending in abort with two player kills adds one abandoned run and two kills, without changing the clear set or initiating a request.

`observed` describes only the final recorded attempt. Keep counts of planned primaries and minimum required deaths separate from evidenced contacts, all confirmed primary deaths, confirmed living departures and unresolved actors. Unrequested slots never count as missing. Exclude boss and dependents from pack totals. Record boss defeat separately. Personal kills include only positively attributed kills, including the boss if applicable. A clear requires every fight settled, deaths plus withdrawals equal to planned primaries, no unresolved bindings, goals satisfied locally, and the active boss defeated. Summary counts alone never prove success. Measure active time separately from elapsed time from field control to terminal result. For an interrupted attempt with lost evidence store null observations and zero credited kills.

| Receipt | Evidence and player feedback |
| --- | --- |
| `unconfirmed` | Unknown, partial, delayed or ambiguous. **Delivery unconfirmed · Check inventory**. Show only attributable units, between zero and the requested quantity. |
| `confirmed` | Exact attributable item and amount on this request. **Aeserion’s Scale ×2 added** only on proof such as a correlated 1 → 3. |
| `refused` | Final refusal with zero change. Show **No delivery** and the established reason. |
| `not_sent` | Known pre-dispatch hold with zero delivered. Show **Reward withheld** and why. |
| `dropped` | Preselected `ground` mode only, confirmed drop in the instance. **At your feet · Pick up before leaving** while present. Zero confirmed received until collection is proven. |

Follow [#33](https://github.com/alkimiya-works/celestial-path/issues/33). Correlate epoch, run, attempt, mode, item and amount. Ignore unrelated changes, stale callbacks and duplicates. Late evidence may advance an unresolved receipt in retained history only. Ignore evicted rows. Never switch to a drop after a grant attempt. Unknown delivery leaves the clear intact.

## Recovery cases for engine

- **Storage.** Serialize writers and reject a stale revision. Validate in memory, write and flush a same-directory temporary file, verify it, preserve the previous valid file as a backup and replace by atomic rename. Never promote a torn temporary file or rotate corruption over the last good backup. Validate again on load. The file and the game inventory have no shared transaction.
- **Normal reload.** A valid idle preview still needs revalidation. A persisted running or stopped attempt lacks trustworthy actors on restart. Quarantine it from execution and record one `interrupted` terminal row once safe to reconcile. Give no clear, dispatch or automatic retry. A committed history row stays closed even if a crash fell between replacement and dispatch or before receipt. This can lose a payout. Explain the uncertainty and never replay it.
- **Corruption.** Preserve suspect files. With a valid backup, warn that recent progress may be missing. Recover durable clears and statistics only with validated history. Retire all restored execution records, including seemingly idle previews that could predate a clear. Mark an orphaned active run interrupted. Before further play, rotate the epoch and retain the sequence high-water mark, history (each row keeps its original epoch) and lifetime counters. Reject old callbacks. Never issue a request from backup. With no valid generation, block play and offer explicit recovery or a new separate profile. Never silently reset.
- **Versioning.** Fail closed on an unknown newer schema or graph, keeping original bytes. For a supported old version back up first, migrate a copy by explicit ID and tier mappings, recompute unlocks and validate before replacement. Preserve counts, closed results and uncertain receipts. Hold ambiguous mappings for review. Invalidate previews whose meaning changes. A second load must be identical.

**Unpublished v1 migration fixture.** There is no shipped predecessor. For `schema_version=1` with `graph_revision=alpha-1` only, validate the original shape first. Map the seven unchanged site IDs at their same tiers into `alpha-2`. Keep valid earned clears, totals, high-water mark and up to 32 terminal rows with their original item facts, marked `legacy: true`. Their missing variant, observations, edition and reward draw stay unknown. Never synthesize those values from today's offer. Retire old previews, close an orphaned active record as interrupted without payout, rotate the epoch and write v2 once. Require the two checks even for a current-format backup. Preserve a backup with unknown mappings for manual recovery.

**Reproduce.** Run `python -IB -X utf8 analysis/design/check_atlas.py`. It round-trips the two examples in memory, changes one dependency at a time at both validation points and checks a synthetic old snapshot. Filesystem durability, crash handling and engine behavior require separate #20 tests.
