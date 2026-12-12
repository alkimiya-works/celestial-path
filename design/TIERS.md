# Starpath tiers and modifiers

## Starpath preview

A bola courier from pack one is still circling when White Crow calls the next direction. Chase that courier, or turn on the new dagger leader to release his escorts? Both targets must fall before you can seal the Wound.

> **Converging Starpath of Close Ranks · IV · Hunt**<br>
> Red Mountain · R 14 m · S 9 m · Higher risk · Band IV<br>
> Cut across the cleared flank to keep the courier in sight.<br>
> Defeat 72 dagger leaders and 184 bola couriers. Up to 64 escorts can withdraw. Survivors may vanish when released.<br>
> 320 planned primaries in 8 packs · Up to 20 earlier occupants at each turn<br>
> Six marked groups · Meet Rush in an open lane. Pull Chorus apart.<br>
> One ticket · No optional investment · Reward and aid unverified<br>
> Test proposal · 1800 s elapsed limit including required cleanup<br>
> **Open Starpath** unavailable · Unsafe overlap possible even with one survivor.

**All offers are held.** This example uses the [Hunt seed 17 effect draw](https://github.com/alkimiya-works/celestial-path/blob/4ff4631426b5c0d7a7c5ef054f14ee65c076f1a6/design/OBJECTIVES.md#draw-and-replay). At the Great Library of the Abyss or Garden of Trials, show the actual site, variant, effects and counters, deadline if any, aid, costs and eligible reward before confirmation. Keep the older courier visible through the last pack. The [prefix](data/modifiers.json) sets the distance R from the player to a pack centre. The suffix sets the member ring radius S around that centre.

## Five choices

The [five tiers](data/tiers.json) keep the same six ordinary schedules. Compare each change on the same site, route, build and draw. The proposed limit is elapsed time from run start, in seconds. No production deadline is set.

| Tier and reward band | Prefix + suffix | Tickets | Test limit | Decision and cost |
| --- | --- | ---: | ---: | --- |
| I | 0 + 0 | 0 | 1200 | Learn the six directions. Chasing an old target can expose your back. Turn from a lane you just cleared. |
| II | 1 + 0 | 1 | 1500 | Intercept a close pack or cross to a distant flank. Risk a lost first hit to keep the old target in view. |
| III | 0 + 1 | 1 | 1500 | Sweep a tight group or pick off a separated target. A blind sweep can kill the side you meant to spare. Circle until the uniforms are visible. |
| IV | 1 + 1 | 1 | 1800 | On the Hunt above, decide whether releasing escorts is worth losing sight of the courier. Back out into the open flank before turning. |
| V | 1 + 1 | 1 | 1800 | Guard a short retreat or cut across a wide ring. A long pursuit can strand the player between directions. Break off before the first sector repeats. |

**Entry.** [Basic I is free](https://github.com/alkimiya-works/celestial-path/issues/16#issuecomment-7654562482). Charge one ticket once on a valid new II–V opening. Confirm any optional Star Remnant investment separately. Higher risk has no additional tier fee. Blocked or stale cards cost nothing. Failure and abandonment never refund the last ticket. Show a lower eligible tier to earn another, down to free I. If supply is unavailable, explain the [hold](https://github.com/alkimiya-works/celestial-path/issues/35). Preserve earned history.

**Power.** Every tier leaves Hp, damage, defence and speed at ×1, maximum HP addition zero and refill off. No changes to scale or AI. The [contract](ENGINE_CONTRACT.md#field-properties-and-candidate-eligibility) covers player-relative placement. [PoC 2](ENGINE_CONTRACT.md#what-worked-in-game) tested a much smaller encounter. Ordinary routes have **no boss band and zero boss requests**. [Single-boss missions](https://github.com/alkimiya-works/celestial-path/issues/41) have a separate entry and result.

## Six routes at every tier

[Objective v5](https://github.com/alkimiya-works/celestial-path/blob/4ff4631426b5c0d7a7c5ef054f14ee65c076f1a6/design/data/objectives.json) uses four chapters of two packs. Each pack contains ten groups of four. Mark six existing groups, or **7.5%** of original primaries. Minimum deaths and maximum confirmed withdrawals describe the same finish. All 320 may also die. Proof for [#32](https://github.com/alkimiya-works/celestial-path/pull/32) counts one unit per sweep or pursuit group and one per whole pack pact. No rate follows from the totals.

| Route | Pack sizes | Groups | Marked / planned | Min deaths | Max withdrawals | Pacts | Proof units |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Purge | 8 × 40 | 80 | 24/320 | 320 | 0 | 0 | 80 |
| Crossroads | 8 × 40 | 80 | 24/320 | 320 | 0 | 0 | 80 |
| Hunt | 8 × 40 | 80 | 24/320 | 256 | 64 | 0 | 80 |
| Dispatch | 8 × 40 | 80 | 24/320 | 280 | 40 | 0 | 80 |
| Twisted Alliance | 8 × 40 | 80 | 24/320 | 256 | 64 | 7 | 55 |
| Broken Ranks | 8 × 40 | 80 | 24/320 | 280 | 40 | 5 | 65 |

- **Purge** requires every bandit. Crossroads puts bola carriers on both flanks. Compare crossing pack 4 between groups 1, 6 and 9 with chasing around the ring.
- **Hunt** requires the leaders and couriers above. Dispatch has 76 leaders and 204 couriers. A leader releases only surviving escorts in that group. In pack 8 both routes can release nine escorts across groups 1, 5 and 10. An old courier still blocks the seal.
- **Twisted Alliance** needs 192 sweep deaths and one whole side in each of seven pacts. Broken Ranks needs 240 and five pacts. Count soldiers and raiders separately within a pack, never across packs. Keep hostility scoped to bound actors.

The held `ink.3` draw excludes only pack 1. Select 1 / 1 / 2 / 2 groups across Opening, Pressure, Turn and Final approach. Include pack 8. In Hunt require an escort in the selected group. In a pact pack mark only a pact group. Use the [v5 eligibility and replay rules](https://github.com/alkimiya-works/celestial-path/blob/4ff4631426b5c0d7a7c5ef054f14ee65c076f1a6/design/OBJECTIVES.md#draw-and-replay), including both distinct swap pairs. Compare plain, formation and effect trials separately. A leader has no automatic elite status. Rush would accelerate an approach beyond 6 m. Chorus would link attacks within 4 m. Both need [#40](https://github.com/alkimiya-works/celestial-path/issues/40) support, a readable cue and counter before damage, and reliable removal. No extra actors, time or payout. Withhold unsupported effects.

## Roll once before entry

These four [affixes](data/modifiers.json) set `[Density] Radius` or `Spread` for the whole route. Each listed number is a discrete proposal in metres. Empty slots keep **R 16, S 10**. Per-card configuration needs [#17](https://github.com/alkimiya-works/celestial-path/issues/17).

| Affix | Preview | Sets | I | II | III | IV | V |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Converging | The next pack starts closer. Keep the cleared side open. | R | — | 15 | — | 14 | 13 |
| Receding | The next pack starts farther out. Cut across its flank before chasing. | R | — | 18 | — | 17 | 18 or 19 |
| of Close Ranks | Fighters stand closer together. Circle the edge to see past them. | S | — | — | 9 | 9 | 9 |
| of Open Ranks | Fighters spread out. Check the far flank before you turn. | S | — | — | 11 | 11 or 12 | 11 or 12 |

Build the 20 exact prefix and suffix combinations across the five tiers. Do not stack, clamp or duplicate. Exclude Receding with Close Ranks, which offers a distant compact sweep (IV 17/9 and V 18/9, 19/9). Keep the proposed player reach between 4 and 30 m. IV 14/11 and 14/12 and V 13/11 and 13/12 start too near. V 19/12 reaches too far. These exploratory bounds bracket the 6–26 m control. Withhold any choice that adds only travel, hides the counter or cannot be distinguished in a matched comparison.

### Risk by pair

Read `risk.standard` and `risk.higher` as exhaustive lists of `[tier, R, S]`. Each legal tuple occurs once. Reject missing, duplicate or extra classifications. The 16/10 control is **standard**. Higher is a proposed combat comparison for the two closest pack centres and the two widest 30 m reaches. A placement hazard vetoes either class. No risk label or reward can authorize it.

| Tier | R/S | Risk | Player reach (m) | Chord (m) | Closest slots | Across packs (m) | Pairs below 1.4 m |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| I | 16/10 | standard | 6–26 | 1.569 | 10/32 | 0.4571 | 8 |
| II | 15/10 | standard | 5–25 | 1.569 | 19/23 | 0.1371 | 4 |
| II | 18/10 | standard | 8–28 | 1.569 | 17/25 | 0.2709 | 5 |
| III | 16/9 | standard | 7–25 | 1.412 | 11/31 | 0.4115 | 9 |
| III | 16/11 | standard | 5–27 | 1.726 | 19/23 | 0.3492 | 5 |
| IV | 14/9 | higher | 5–23 | 1.412 | 10/32 | 0.0114 | 5 |
| IV | 17/11 | standard | 6–28 | 1.726 | 10/32 | 0.0972 | 2 |
| IV | 17/12 | standard | 5–29 | 1.883 | 19/23 | 0.8355 | 2 |
| V | 13/9 | higher | 4–22 | 1.412 | 19/23 | 0.3766 | 7 |
| V | 18/11 | standard | 7–29 | 1.726 | 18/24 | 0.4508 | 3 |
| V | 18/12 | higher | 6–30 | 1.883 | 19/23 | 0.1645 | 2 |
| V | 19/11 | higher | 8–30 | 1.726 | 11/31 | 0.0526 | 3 |

**IV** compares how quickly a tighter centre crowds a retreat. Compare 14/9 against 17/12 at the same nearest distance of 5 m. **V** compares a 4 m nearest approach against two 30 m pursuits. At 18/12 and 19/11 the nearest members differ by 2 m. Use 18/11 as a control for changing one variable at a time. Measure pursuit, lost targets and escape choices. Reject a premium if the player sees no extra decision.

Require exact approval for the whole site, build, route, draw, offer and layout, including Tier I alternatives. Sort eligible tuples numerically by R then S and give each weight one. Draw one uniform zero-based index. Withhold an empty list or invalid index. Losing IV 14/9 could make an old index point at 17/11. [#36](https://github.com/alkimiya-works/celestial-path/issues/36) must refuse that saved card at load and before spending or travel.

## Spacing and overlap

With a fixed player pose, pack `p` (one-based) takes direction `a = 60° × ((p − 1) mod 6)` from forward. Place the centre R metres out. Offset member `m` by S at `a + 360° × (m − 1) / 40`. Every pack uses a full circle.

1. **Player reach** spans R − S to R + S. A moving player can push the next request beyond a surveyed edge.
2. **Within a pack**, the adjacent chord is `2S sin(π/40)`. All rows clear the proposed 1.4 m screen for stationary points. None establishes actor clearance. Moving one chord against the next request can make two points coincide.
3. **Across packs**, compare all 1,600 member pairs between packs 1 and 2. The closest slots above are one-based. Every row has a conflict. At [16/10](https://github.com/alkimiya-works/celestial-path/issues/37#issuecomment-7657221098), one survivor at member 10 lies just 0.4571 m from incoming member 32. At **IV 14/9** those same slots are **0.0114 m** apart. All 40 matching slots coincide when pack 7 repeats pack 1 or pack 8 repeats pack 2. Turning back 60° can align consecutive packs immediately.

**Dynamic occupancy holds all twelve layouts.** Before every request, including a replacement, check actual occupants from all packs, reserved positions, player pose, terrain, footing, travel, sight lines, camera, escape and revival space. Compare holding the initial centre with following movement and turns. If [#37](https://github.com/alkimiya-works/celestial-path/issues/37) cannot establish safe placement, withhold before entry. If safety fails inside, stop issuance, account for earlier actors, show **Encounter unresolved** and keep Abort available. Never shrink a plan or erase an inconvenient survivor.

## Admission and clocks

The [pacing reference](https://github.com/alkimiya-works/celestial-path/blob/4ff4631426b5c0d7a7c5ef054f14ee65c076f1a6/design/DENSITY.md) records the owner’s December 13 change. Local engine snapshot `ea355c859d0d71e33777934f9dab3c8c43c57427` documents it in `PLAN.md`, `reports/density-test-build-2026-12-13.md` and `source/CelestialPath.ini`. The configurable **0.4.0-dev.7** profile was deployed for testing. No live result at 60 is claimed.

| Profile | Slots | Nominal first to last request | Free trackers after originals | After 48 more attempts |
| --- | --- | ---: | ---: | ---: |
| Ordinary | 8 × 40 = 320 | 60.80 s | 384 | 288 |
| Stress only | 10 × 40 = 400 | 76.50 s | 224 | 128 |

- **Count.** Before every later pack, including pack 8, add living primaries across all earlier packs (including unconfirmed withdrawals) and queued replacements. At 19 + 1 or 20 + 0 the count passes. At 20 + 1 it waits. With 20 living and a new 40 the scheduled upper bound is 60. Count bodies and companions separately. A pending bind, unsafe placement or recovery still holds admission.
- **Capacity.** Require `2 × 40 + 16 = 96` free tracker entries out of 1024 before each full pack. The table budgets two per attempt, no reuse. Check actual capacity on every replacement. The arithmetic provides no performance guarantee. Stress has no tier or reward.
- **Cadence.** At 150 ms nominal spacing, 39 intervals span 5.85 s. Wait at least 2000 ms after the **last prior request**. The table assumes seven gaps for ordinary runs or nine for stress, with no additional delays. A positive sample below 15 FPS holds while occupied, even if every remaining slot awaits replacement. Zero means no sample. If the field is empty and the queue is clear, low FPS alone cannot block a pack. Issuance spans measure neither elapsed combat nor active time.
- **Harness.** `[Density] MaxRunSeconds=1800` covers density and stress. `[Combat] MaxRunSeconds=900` covers the separate combat control. Zero disables the configured limit. Density defaults to `Boss=1`. Explicitly choose **`[Density] Boss=0`** and independently disable payouts and progression. Verify suppression and stop ordering before testing objectives. Skipping a boss does not prove the reward step is disabled.

**Proposed tier trials.** First compare all layouts at the same 1800 s density setting. Then try the [tier limits](#five-choices) separately with verified controls. Allow 1200 s for the introductory test plus 300 s per active affix slot for additional search and recognition. IV and V share 1800 s to isolate the layout change. These round trial cutoffs are independent of historical kill speeds. `shared.setup.run_limit_s` stays null.

Start one elapsed clock at run start. Include issuance, stalls, pauses, recovery, queued work, departures and **all cleanup required to settle**. No reset at chapter or revival. Apply abort, exhausted aid, timeout, declared boundary failure and interruption in that order before same-update progress. At elapsed ≥ limit, an unsealed run fails even when the last cleanup proof arrives in that update. Proof 1 ms earlier can seal. Freeze one terminal result. Continue safe teardown and return even after timeout. Delivery and post-result return never reopen the decision.

**Historical controls only.** The 24/2 runs peaked at 26 living primaries. The 238 control took 328.3 s before its boss and 360.0 s total. In the 300 control, 294 died and six disappeared. The last primary was gone at 514.4 s and the run ended at 535.3 s. Neither control supplies active time, contact count, clearance or approval for these offers.

## From a fall to a seal

- Bind each primary to run, pack, group, slot and generation. Count the first confirmed death of an active designated target, including a fall before contact. Record player kills separately on positive attribution. Process the whole death batch before selecting survivors and finish binding that pack before withdrawal. A genuine death before removal wins over departure proof. Disappearance, withdrawal, replacement, duplicate evidence and cleanup never earn a kill.
- The [#48 guard](https://github.com/alkimiya-works/celestial-path/issues/48) can intervene before pack 8. Compare 5 s settling, 20 s without progress or 8 s with height difference over 4 m. Pause the stall clock in menus. Check resets on a 2 m approach, 6 m movement, engagement within 6 m or a player kill of a run actor. Check a breadcrumb 6–20 m away or the 5 m fallback independently from the original ring. Keep reachable indoor fights. Test refusal and the 48-replacement limit.
- Carry the original obligation, mark and spent triggers to a fresh generation. Retire its predecessor and account for dependents. Ignore stale callbacks. Cancel unissued replacements for a true death or lawful release. Reconcile in-flight binds. Require departure proof for released slots. Under [#24](https://github.com/alkimiya-works/celestial-path/issues/24) and [#29](https://github.com/alkimiya-works/celestial-path/issues/29), an unresolved loss blocks success.
- With [aid left](https://github.com/alkimiya-works/celestial-path/issues/22#issuecomment-7654530184), Alustin and White Crow would revive the player on safe ground near the same fight. Preserve enemies, marks, progress, costs, pending obligations and earnings. Defer a simultaneous seal and new packs until safe recovery. Spend aid once on recovery. No repeat opening. Unsafe recovery interrupts. Aid count and placement remain open.
- **Rift sealed** requires all packs bound, every goal met, every primary confirmed dead or withdrawn, all requests and replacements resolved, safe recovery and owned dependents accounted for. Finish required cleanup under the test clock. Commit once by `(ordinary, run)`. Cancel queued work on stop, reconcile late binds and departures, retire effects and track bodies through safe return to the original MainField position. The 1500 ms return cleanup timeout proves no departure.
- [External profile only](https://github.com/alkimiya-works/celestial-path/issues/20) for tickets, points, Star Remnants and progression. Retain [earned Star Remnants](https://github.com/alkimiya-works/celestial-path/issues/42) through failure and abandonment. Only success adds the seal bonus once. Ordinary drops stay unchanged. At most one eligible vanilla delivery intent on success. Inventory versus ground remains unresolved under [#19](https://github.com/alkimiya-works/celestial-path/issues/19). Reconcile ambiguous receipts without another grant.

Use [one Atlas star chart](https://github.com/alkimiya-works/celestial-path/issues/44#issuecomment-7656268262), without terrain or campaign pins. Test Skills → Kliff → Damiane → Oongka → **Constellation** as the fourth subtab. Preserve original graphs and points. Keep the same preview, prices, confirmation and cancel flow through the Atlas overlay until each native flow is proven independently with overlay rendering off. The matching overlay Constellation page remains a proposal.

## Handoff

- **Objectives → tiers.** Both [tier](data/tiers.json) and [modifier](data/modifiers.json) schemas are **4**. Read [v5](https://github.com/alkimiya-works/celestial-path/blob/4ff4631426b5c0d7a7c5ef054f14ee65c076f1a6/design/OBJECTIVES.md#handoff-across-iv) `objectives[]` plus `alternates.routes[]`, `shared.setup`, `shared.guard`, `shared.contacts`, `shared.terminal` and `admission.contact_ceiling=null`. Join `(ordinary, id, variant)` with **both** `plan.route_sha256` and `plan.resolved_sha256`. The tier rows store both digests for `ink.3` effect seed 17. Recompute the roster digest for other draws. Reject stale or mixed versions.
- **[Rewards](https://github.com/alkimiya-works/celestial-path/pull/32) and [progression](https://github.com/alkimiya-works/celestial-path/pull/46).** Join [exact triples](#risk-by-pair) to tier, band, risk and route. Seven proposed band/risk groups cover eight standard and four higher layouts. Compare net Star Remnants per active hour after costs and retries including failures. Rates, supply, effects and returns stay open.
- **[Sites](https://github.com/alkimiya-works/celestial-path/pull/34).** Use the proposed site trials below. Keep IV and V standard as comparison controls. Each site needs independent evidence for moving placements and safe return.
- **[Atlas](https://github.com/alkimiya-works/celestial-path/pull/45).** Revalidate revisions, content, build, site, field, transform, phase, loadout, approvals, both hashes, mode, seed, ordered marks, affix identities and values, risk, band, clock, limit, aid, costs and actual offer. Preserve historical results and earned balances. Never reinterpret a saved v3 card as v4.

### Proposed site trials

The seven sites retain their existing objectives. Both variants use each listed pair. That gives 16 standard and eight higher site, route and layout combinations before splitting by edition or content. All remain held.

| Site ID | Routes | Band | Risk | R/S pairs |
| --- | --- | --- | --- | --- |
| stone_altar | Purge / Crossroads | I | standard | 16/10 |
| stonemire | Hunt / Dispatch | I | standard | 16/10 |
| sunrise | Twisted Alliance / Broken Ranks | II | standard | 15/10, 18/10 |
| icemoor | Purge / Crossroads | III | standard | 16/9, 16/11 |
| red_mountain | Hunt / Dispatch | IV | higher | 14/9 |
| abyss_0089 | Twisted Alliance / Broken Ranks | II | standard | 15/10, 18/10 |
| abyss_0009 | Purge / Crossroads | V | higher | 13/9, 18/12, 19/11 |

## Offline verification

```powershell
python -IB -X utf8 -m json.tool design/data/tiers.json
python -IB -X utf8 -m json.tool design/data/modifiers.json
python -IB -X utf8 -m json.tool analysis/design/fixtures/pr31/objectives.json
python -IB -X utf8 analysis/design/check_tiers.py
```

The [checker](../analysis/design/check_tiers.py) uses `design/data/objectives.json` when present. Only an absent file selects the [PR-local fixture](../analysis/design/fixtures/pr31/objectives.json). This excerpt of [v5](https://github.com/alkimiya-works/celestial-path/blob/4ff4631426b5c0d7a7c5ef054f14ee65c076f1a6/design/data/objectives.json) omits the six derived plans. Rebuild every draw, role count, plan and hash. Compare complete plans in checkout mode. No Git, network, archive, profile or game access. The [name record](../data/2.06.1/poc2_keys.json) covers seven internal names in both archives. Engine still owns actor eligibility, companion screening and binding.

Across base and DLC the 12 layouts and six routes give 144 structural cards. Test all 408 synthetic approval subsets, stale cards, moving placements, cross-pack pairs, deadlines and invalid inputs. No synthetic approval can enable a real card.

### Import observations

Use `python -IB -X utf8 analysis/design/check_tiers.py --observations trial.json` with a local object containing exactly `tier` (integer 1–5), `radius_m`, `spread_m`, `risk`, `site` (non-empty label) and `observation`. The last field holds one [#28 seed 17 effect annotation](https://github.com/alkimiya-works/celestial-path/blob/4ff4631426b5c0d7a7c5ef054f14ee65c076f1a6/design/OBJECTIVES.md#import-observations).

- Include `run`, `build` (Crowd, Focus, Guard or Hybrid), `footage`, `route_sha256`, `resolved_sha256`, `elapsed_ms`, `active_ms` and `exchanges`.
- From player control to resolution, enter positive elapsed milliseconds and ordered, disjoint `[start, end)` windows of combat and purposeful movement. Exclude setup, menus, idle gates, recovery, cleanup, delivery and return. This differs from the run deadline.
- Record `[time_ms, pack, group, slot, generation]` once per original slot’s first live exchange on timecoded footage. Use one-based identities. Count a reachable attack or approach, or engaging the opponent alive. A replacement can supply the slot’s first exchange. Never count that slot twice.

Review identity, build, site, timer and footage manually. Missing evidence stays unknown. Never infer contacts from spawns, deaths or departures, or active time from elapsed logs.

## Maintainer playtest

Only the maintainer runs these tests after approval, a full backup and a dedicated slot under [AGENTS.md](../AGENTS.md#core-engineering-rules). Disable grants and progression independently. Use **`[Density] Boss=0`** for ordinary trials.

1. Verify entry, grounded control and safe return separately from revival. Try one pack and living abort, then two plain packs at 16/10. Test 0, 1, 19, 20 and 21 earlier occupants, including 19+1 and 20+1 queued. Check 95/96 free entries, 1999/2000 ms, low FPS and missing samples. Repeat with survivors across several packs and in pack 8. Record every player pose, aim, landing, movement and reserve.
2. Replay the two member 10/32 conflicts and repeated directions offline first. Require a safe veto. Never force a collision. Compare radius and spread separately before combining. Lock site, build, gear, route and draw. Reverse comparison order. Test earlier survivors, delayed binds, a moving crowd, pending withdrawals and guard replacements. Stop for unsafe placement, missing ownership, unreadable cues, stalls, crime, leakage or failed recovery.
3. Check a recoverable fall during binding, withdrawal and final proof. Test exhausted aid, an unreachable actor, refusal, abort, duplicate events and late cleanup at the exact deadline. Verify zero boss requests, no cleanup credit, at most one seal, retained earnings, no duplicate charge or dispatch and safe return.
4. Advance through all eight packs only after safe turnover. Test ten separately as stress if safe. Log counts by actor type, tracker room, queued work, refusals, delays, frame rate, pump time and cleanup. Compare typical and efficient routes across builds and tiers. Target **at least 300 active seconds**. Count actual contacts independently from footage without a 300-enemy ceiling. Honour valid fast victories. Rework future offers without waiting, extra packs or health inflation.
