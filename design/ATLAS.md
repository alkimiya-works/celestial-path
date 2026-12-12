# The Celestial Atlas

At the Great Library of the Abyss, Alustin traces a break in the sky. The battle with Umbra left a **Wound of the Firmament**. White Crow can guide you back if you fall, but their strength fades inside the rift. Choose a star and press **Open Starpath**. Seal that Wound in one run. Bring home the Star Remnants you earned, even if the rift stays open.

**[Owner decision](https://github.com/alkimiya-works/celestial-path/issues/16#issuecomment-7654562482).** Basic I is free. Each confirmed new II–V opening consumes one ticket at its own tier. A lost last ticket must be [earned from below](ATLAS_SUPPLY.md). A seal unlocks links. It does not guarantee a new ticket.

**13 December 2026 · [Atlas v5](data/atlas.json).** All seven stars are on hold. The current drafts agree on eight packs of forty. Their matching data establishes no landing, safety, pacing or reward approval. Both free roots still need space for retreat. A new player and a returning player with no tickets can both see the chart and neither can open a Starpath today.

## From the Library to the last landing

The [single star chart](ATLAS_MAP.md) arranges seven Starpaths by tier. Eight directed links show unlocks. A seal at either I opens both II stars. A seal at either II opens III. Then follow one link per tier. Each seal belongs to a site. Repeat seals add history without duplicating a link.

| Tier | Starpath | Unlock with any listed seal | Selected preview only |
| --- | --- | --- | --- |
| I | The First Gap | Root | Stone Altar · Pywel |
| I | Names in the Mire | Root | Stonemire · Pywel |
| II | Borrowed Colors | Either I | Sunrise · Pywel |
| II | The Short Way Back | Either I | Abyss 0089 |
| III | The Empty Watch | Either II | Icemoor · Pywel |
| IV | The Wrong Standard | The Empty Watch | Red Mountain · Pywel |
| V | The Last Landing | The Wrong Standard | Abyss 0009 |

In a hypothetical approved pool, seal Names in the Mire by targeting leaders and couriers. Spend a II ticket on Borrowed Colors and defeat one side of each pact. If the next promotion misses, use another II ticket or recover from I. A player with full gear can bank Star Remnants for a build choice or invest separately in a tougher opening. Neither path requires [a boss mission](https://github.com/alkimiya-works/celestial-path/issues/41).

### Access

[Research section 3.3](../RESEARCH.md#33-post-umbra-completion-keys-cp-q11-resolved) locates the quest in `questinfo.dlc_01`. A named row establishes availability only. [#23](https://github.com/alkimiya-works/celestial-path/issues/23) requests a completion check and leaves the exact logic to verify. For build 2.06.1 propose this conservative first comparison.

| Configuration | Provisional story predicate |
| --- | --- |
| Base only | **Blocked.** No verified base source for the required quest. Neither knowledge entry alone nor the pair substitutes for it. Test base topology separately under isolated synthetic proof. |
| Active `dlc_01` | A resolved, **completed** `Quest_Caliburn_Boss_MyurdinUmbra` from `questinfo.dlc_01` **AND** acquired `Knowledge_Unique_MyurdinUmbra` **AND** acquired `Knowledge_Umbra_Boss`. Resolve both knowledge names in the active `knowledgeinfo` sources. Missing, conflicting, ambiguous or unknown state blocks. |
| Other builds | Hold until names, sources and completion semantics are verified for that build. Never carry forward a row key or an old profile's story state. |

Require that predicate **AND** one eligible origin. The proposed origins are proximity to the Great Library (`Region_Node_Abyssone_0002`) **OR** proximity to the active DLC Garden of Trials (`Region_Node_Abyssone_GardenofTrials`) **OR** a valid Celestial Astrolabe invocation in MainField. Check at opening and again at confirmation. The [PoC overlay](../RESEARCH.md) and item demonstrate an entry surface only. Hub proximity, story reads and false negatives on legitimate completed campaigns need live proof. An explicit sandbox override may bypass story alone in an isolated test profile. Never read save files, write story flags or infer victory from the item.

## Reading a node

Use the [owner's chart](https://github.com/alkimiya-works/celestial-path/issues/44#issuecomment-7656268262) alone. Show name, tier, links, seal badge and stock. Keep setting text in the selected preview. Leave campaign terrain, markers, navigation, camera, waypoints and fast travel untouched. A native World Map tab may host the chart on its own background. Browsing never bypasses admission. Explain **Locked**, **Out of tickets**, **On hold** and **Ready** separately. Show earned seals through holds. Give the first usable lower-tier source or the exact break.

> **Borrowed Colors · II · Sunrise, Pywel**<br>
> **On hold** · New pack layout and safe landing unverified.<br>
> Twisted Alliance · Defeat one side of each pact. Wait for confirmed departures.<br>
> II tickets 1 · Optional investment off · Delivery undecided<br>
> **Open Starpath** disabled · Your ticket stays with you.

A ready preview must specify the chosen variant, pack and group threats, counters, exact affixes, risk, outcome odds, delivery, available aid, loss consequences and balance after each cost. On return show confirmed and pending earnings, available funds, seal bonus, ticket changes, item receipt and next action. Keep the saved offer on focus, Back and reopen.

### Constellation

The native goal under Skills is **Kliff → Damiane → Oongka → Constellation**. Preserve the three character pages, graphs and skill points. Use the external point balance and one board. Test each native page independently under [#44](https://github.com/alkimiya-works/celestial-path/issues/44) with overlay rendering off. Keep the existing Atlas overlay available until each corresponding native flow works. Native support and tab coexistence remain unverified.

**Overlay fallback.** Until each native flow passes, provide the same flow through the Atlas overlay. The proposed Constellation page needs the same board, node detail, cost preview, staged edits, cancel, confirm, Back, focus restoration and profile. Keep one balance and one set of choices. A matching board in the overlay remains unbuilt. Lock the chosen build for the run and revival. Compare Crowd, Focus, Guard and Hybrid using [#46](https://github.com/alkimiya-works/celestial-path/pull/46). Hold unsupported effects until [#43](https://github.com/alkimiya-works/celestial-path/issues/43) verifies measurement, reversal and cleanup.

## Planning contract

1. Check the story, origin, earned link and current build. A ticket permits an eligible new start at that tier. It never selects a site on its own. Freeze one offer per selected star. Confirm any Star Remnant commitment separately.
2. Join the stable site and region to a verified field, phase, settled transform, boundary, arrival, recovery and return proof. The site anchor and proposed X/Z probe identify a survey point only. Neither proves a landing. Withhold both Abyss sites until safe footing and fall recovery work independently.
3. Match **one coherent generation** across objective, tier, modifiers, site, reward and build inputs. Bind the exact objective and variant. Expand chapters, packs, groups and named actors in order. In the v5 replay, hash shared objective data with the selected row excluding its derived plan and only its referenced group recipes. Draw six marked groups using seed 17 and `ink.3` in effect mode. Exclude pack 1. The final pack has a mark. Chapter quotas are 1, 1, 2 and 2. Hash the resolved pack array including chapter, direction, ordered roles, members and marks. Check both hashes and counts against tiers. This verifies reproducibility only.
4. Apply prefix and suffix quotas once per whole schedule. Price every legal `(tier, radius_m, spread_m)` by exact membership in one modifier risk list. Sort by radius then spread, filter by the site's risk and require equality with both `trial.radius_spread_m` and the Atlas node. Each candidate has equal test weight. Freeze that ordered list and a zero-based index. A changed list or empty pool holds the preview. Verify the exact pair, affixes, roster, support, schedule, reward edition, all three outcomes and any equipment proof. Never infer approval from a neighboring choice.
5. Show the selected offer without drawing a payout. For a seal, the test uses one integer in [0, 100) against cumulative, ordered outcome weights. No grant for a missing outcome. The mode remains undecided. Do not auto-switch between material and socket or between ground and inventory.
6. [Revalidate](profile-schema.md#two-checks-for-each-preview) on load and immediately before **Open Starpath**. Verify the site and reward evidence, exact cost, stock, balance, build and continuation safety. On mismatch preserve the held preview, seals and tickets. Commit a valid opening once before travel. Only a verified return to player control can release the first pack.

## Current density target

The local engine snapshot `ea355c859d0d71e33777934f9dab3c8c43c57427` records the owner change in `PLAN.md`, the live controls and deployment in `reports/density-test-build-2026-12-13.md` and configurable defaults in `source/CelestialPath.ini`. The [density reference](https://github.com/alkimiya-works/celestial-path/blob/7492016262e43c931f19d0395ac0849c0b4a5728/design/DENSITY.md) and [placement replay](https://github.com/alkimiya-works/celestial-path/issues/37#issuecomment-7657221098) describe the offline test. No published live measurement for the deployed 0.4.0-dev.7 profile was found in this review.

| Measure | Ordinary | Stress only |
| --- | --- | --- |
| Original primary slots | 320 in 8 full packs | 400 in 10 full packs |
| Earlier occupants at next issue | At most 20 in aggregate | Same |
| Maximum scheduled living primaries | 60 | 60 |
| Default formation | One direction per pack, rotating through six. Centre 16 m from player and member circle radius 10 m | Same |

Forty requests at 150 ms nominal spacing span 5.85 s, first to last. Before **every** later pack, including the last, require at least 2,000 ms since the last prior request, 96 free trackers (40 × 2 + 16), prior binds resolved and no recovery hold. Count living primaries across all earlier packs including pending departures, plus queued replacements. At 19 living and one queued the count passes. At 20 and one queued it fails. While occupied, a positive sample below 15 FPS holds issuance. Zero supplies no low-FPS signal. Count companions and bodies separately. The guard may replace an unreachable actor before the last pack. Never shrink the promised schedule after a refusal or cut. Stress gives no progression or entitlement.

Recheck actual placement on each request. A single surviving member can block a safe arrival. At fixed pose in the reference layout, pack 1 member 10 and pack 2 member 32 are only 0.457 m apart even with 1.569 m spacing inside each pack. Pack 7 reuses the first direction. Check motion, turns, occupied and reserved points, indoor paths, escape lanes and replacement destinations. Require independent evidence for every variation below.

### Evidence and timing

- The historical 24/2 controls peaked at 26. The first recorded 238 deaths in 328.3 elapsed seconds before its boss and 360.0 s total. The second recorded 294 slain and six gone out of 300, the last primary gone by 514.4 s and 535.3 s total. Neither establishes performance at 60, active duration or contact count. Do not extrapolate from the old seconds-per-death assumption.
- Target **at least 300 active seconds**. Measure active windows and first live exchanges from timecoded footage independently. No contact ceiling. A request, bind, kill, departure or disappearance alone proves no exchange. Exclude menus, stalls, loading, idle, cleanup, revival and return. Keep a legitimate fast victory. Never pad time, health or kills.
- The harness defaults to 900 seconds for Combat and 1,800 for Density. The tier experiments instead use 1,200 / 1,500 / 1,500 / 1,800 / 1,800 s from run start including recovery and required cleanup, with no clock reset. Reaching the test deadline before or alongside completion blocks the seal. Production limits remain open. The harness defaults to `Boss=1`. Set `Boss=0` for ordinary tests and suppress payouts separately.

## Inside the run

Count the first confirmed death of an active designated target once, including a fall before contact. Track personal kills separately. Never credit cleanup, withdrawal, replacement or disappearance. Bind run, pack, group, slot and generation. Process the death batch before withdrawals. A real death before removal takes priority. After that pack has bound, a Hunt leader's death releases its own escorts. Couriers remain required. For a pack pact, defeat one entire side, then confirm the other side's departures. Resolve all sweep goals too. Continue past earlier survivors only under the density and placement gates. Seal once after every pack is bound, goals are complete, all primaries dead or confirmed departed, no requests or replacement debt remain and dependents are accounted for. Zero ordinary boss requests. An abort, exhausted aid, timeout, boundary failure or interruption preempts new proof in the same update. A committed result stays final. Leave ordinary drops unchanged.

[Recovery](https://github.com/alkimiya-works/celestial-path/issues/22#issuecomment-7654530184) uses limited aid near the same encounter without resetting enemies, credits, choices or costs. The last revival may still lead to a seal. Hold an unsafe recovery as a technical fault. A committed failure or abandonment keeps confirmed income and forfeits the seal bonus. Never infer a seal from vanished actors. [#48](https://github.com/alkimiya-works/celestial-path/issues/48) replacement must retain the original goal and reject old generations. Keep indoor tests in scope. [#47](https://github.com/alkimiya-works/celestial-path/issues/47) records a prop-damage notice, with penalty unknown. Require crime isolation and safe return before approval.

The owner reports hard-to-see or floating ground items. [#19](https://github.com/alkimiya-works/celestial-path/issues/19) still owns the inventory versus ground choice. Test one explicitly selected mode only. Never promise fallback or send two requests. The local inventory, crime and replacement reports describe offline builds, with live verification outstanding.

## Current trial matrix

Seven sites × two variants give **14 schedules**. Two mutually exclusive reward editions give **28 schedule/edition choices**. Across the 12 site pairs, count **24 layout schedules** before editions, 16 standard and eight higher. These span 192 packs and 7,680 original slots. The **48 layout/edition choices** are alternatives, never additional rewards. All remain pending.

| Site | Normal / alternate | Ordered radius / spread in metres | Risk | Material / socket | Weights (%) |
| --- | --- | --- | --- | --- | --- |
| Stone Altar | Purge / Crossroads | 16/10 | Standard | Scale / Destruction | 93/6/1 |
| Stonemire | Hunt / Dispatch | 16/10 | Standard | Component / Insight | 88/10/2 |
| Sunrise | Twisted Alliance / Broken Ranks | 15/10, 18/10 | Standard | Component / Destruction | 79/18/3 |
| Abyss 0089 | Twisted Alliance / Broken Ranks | 15/10, 18/10 | Standard | Component / Insight | 79/18/3 |
| Icemoor | Purge / Crossroads | 16/9, 16/11 | Standard | Scale / Destruction | 79/18/3 |
| Red Mountain | Hunt / Dispatch | 14/9 | Higher | Component / Insight | 59/33/8 |
| Abyss 0009 | Purge / Crossroads | 13/9, 18/12, 19/11 | Higher | Scale / Destruction | 57/35/8 |

Weights price material quantities 1/2/3 or a single socket item at rank I/II/III. Standard IV 17/11 and 17/12 and standard V 18/11 are legal tier tuples outside these higher-risk offers. All six routes can resolve all 320 through deaths. Hunt and Twisted Alliance can each finish with 256 deaths plus 64 confirmed departures. Dispatch and Broken Ranks allow 280 plus 40. Both Purge variants need all 320. A missed courier, unresolved pact side or vanished slot still blocks the seal.

### Saved selection

For #20 and #46 use `schema_version=5`, `graph_revision=alpha-5`, `route.scope=offline_trials_only` and `live_approvals=[]`. Join `nodes[].site` to the site's `id`, require its `region`, `tier`, `objective`, exact `risk`, ordered `radius_spread_m`, `variants` and `editions`. Preserve `after_any`. The held catalogue key is `(site, variant, edition, layout_index)`. Read `route.plan.route_sha256` and `route.plan.resolved_sha256` from the expanded card and compare to the objective plan and tier route. Bind `route.revision`, `route.mode`, `route.seed`, `route.marks`, `ordered_pairs`, `layout_index`, `layout`, `cost`, `reward_revision` and `quote` to the [profile comparison](profile-schema.md#canonical-comparison-bytes).

For Sunrise the first and second choices share the same risk and odds. Substituting the entire second preview for the first still fails against the original acceptance digest. Across all 48 choices there are **48 ordered substitutions** within the same site, variant and edition. The [supply replay](../analysis/design/check_supply_loop.py) checks both directions and verifies every refusal costs zero.

## Where the chart stops

[Executable outages](../analysis/design/check_supply.py) assume independently eligible test cards and a satisfied story gate for topology only. For each configuration and each material, socket and combined pool, test all 128 site subsets with selective withdrawal and Component independently present or absent. Preserve past seals and earlier replays. No eligible root means no start. [#35](https://github.com/alkimiya-works/celestial-path/issues/35) owns independent alternatives.

**Both roots.** [The retreat screen](https://github.com/alkimiya-works/celestial-path/issues/35#issuecomment-7657986160) subtracts radius, spread and outward movement from estimated playable radius. At rest Stone Altar leaves 2 m, Stonemire 3 m. Both miss the proposed 4 m escape allowance. With 4 m drift they leave −2 and −1 m. Across 12 pairs, only 7 / 4 / 3 / 1 / 1 meet the screen at 0 / 1 / 2 / 3 / 4 m drift. These estimates cannot establish walkability. Show **No verified free start** on a fresh profile and **Recovery on hold at Tier I** after full depletion. Keep existing links, stock and investments. The [replay](../analysis/design/check_supply_loop.py) restores each free choice alone with synthetic proof.

| Missing dependency | Highest reachable tier from scratch, other evidence assumed |
| --- | --- |
| Both free roots | None. Keep prior progress and refuse the opening. |
| Either individual I or II site | V through the other site |
| Icemoor / Red Mountain / Abyss 0009 | II / III / IV respectively |
| Selective departure, with or without Component | I in every pool. Both II choices require it. |
| Electrical Component alone | I in material. A separately chosen eligible II socket opens III. An eligible IV socket also restores V. |
| Scale in material / Destruction in socket / Insight in socket | II / II / III respectively |

Selective departures under #29 affect **24 of 48** choices, including **all 12** Component choices. The union therefore blocks 24. Never transfer a socket or neighboring route's approval.

## Review inputs

| Draft | Read-only input and boundary |
| --- | --- |
| #28 | [Objectives v5](https://github.com/alkimiya-works/celestial-path/blob/4ff4631426b5c0d7a7c5ef054f14ee65c076f1a6/design/data/objectives.json) with `ink.3` effect, seed 17 and both hashes |
| #31 | [Tiers](https://github.com/alkimiya-works/celestial-path/blob/a715170cda0c68c0053b6a02f31088ee01f5ccd9/design/data/tiers.json) and [modifiers](https://github.com/alkimiya-works/celestial-path/blob/a715170cda0c68c0053b6a02f31088ee01f5ccd9/design/data/modifiers.json) v4 with the shared guard, exact risk lists and tier experiments |
| #32 | [Rewards v4](https://github.com/alkimiya-works/celestial-path/blob/749801194ce28414e628f72652a84cdc42ce84e4/design/data/rewards.json) revision `overlap.2`. Its C trial is a proposal, separate from the #42 settlement examples. |
| #34 | [Tilesets v4](https://github.com/alkimiya-works/celestial-path/blob/7836634c62d7850deb131b05a7260259eb7c8114/design/TILESETS.md#profile-handoff) with floor, safe return, first arrival and schedule approvals on hold. All transforms and reward proofs remain null. |
| #46 | [Progression v2](https://github.com/alkimiya-works/celestial-path/blob/37bb8f7dcf655d2b1e14f8c9b892157917b3cae5/design/data/progression.json) supplies comparison builds, tab order and proposed milestones. Ignore its historical engagement range. The reverse checker at this revision expects objectives v4 and older joins. Test it again after its separate update. |

### Maintainer handoff

Only the maintainer runs live tests, after a full backup on a dedicated slot with cloud precautions. Stop for unsafe placement, unresolved ownership, leakage or uncertain return.

1. Test absent, conflicting and complete story signals, both hubs, the Astrolabe and sandbox isolation. Verify the single chart and fourth Skills page independently with overlay rendering disabled. Check focus, Back, cancellation and reopening without travel, charge or reroll. Revoke a layout and a reward between load and Enter.
2. With progression and grants disabled, set `Boss=0`. Prove grounded control, pre-control abort, late arrival and return before spawning. Measure Stone Altar then Stonemire out to 30 m at rest and 34 m with movement. If the larger radius holds, repeat the outer survey out to 68 m. Hold both Abyss arrivals pending recovery evidence.
3. Check two packs, abort, then eight, then a separate ten only if safe. Test 0, 1, 19, 20 and 21 earlier occupants, queued replacements, 95/96 free trackers, 1,999/2,000 ms and FPS holds. Log live positions, turns, companions, deaths, crime, refusal, delays, pump load and cleanup. Annotate time and contacts from footage. Check marked groups, indoor escapes, withdrawal and guard ownership.
4. Verify revival near the fight separately in fields 200 and 300. Race the final death, departure, aid, replacement, abort and deadline. Check one immutable result, earned income on loss and zero ordinary boss requests. Interrupt writes and restore stale evidence. Lose the last paid ticket, hold both roots, reopen each independently and break II through #29 or Component. Confirm no charge on any refusal.
5. Only after separate approval, test one delivery mode at a time. Include full bags, uncertain or late receipts and hard-to-see drops. Check save, reload, removal and reload. Stop on duplicate spend, grant or bonus.

### Reproduce offline

Use CPython 3.14 with assertions enabled. The [fixtures](../analysis/design/fixtures/pr45/README.md) cover absent drafts. No Git history, network, game, local configuration or external checkout is needed.

```text
python -IB -X utf8 analysis/design/check_atlas.py
python -IB -X utf8 analysis/design/check_atlas_profile.py
python -IB -X utf8 analysis/design/check_supply.py
python -IB -X utf8 analysis/design/check_supply_loop.py
python -IB -X utf8 analysis/design/check_recovery.py
```

Use `--require-checkout` on the Atlas checker to require all six full working-tree files. In ordinary mode each absent upstream input uses a labeled fixture. Invalid, truncated, stale and mixed inputs fail.

Add `--observations trial.json` to the Atlas checker for one annotated seed-17 effect trial. Use the [site envelope](https://github.com/alkimiya-works/celestial-path/blob/7836634c62d7850deb131b05a7260259eb7c8114/design/TILESETS.md#import-observations) with site, tier, risk, radius, spread, edition and a nested observation. Provide both hashes, build, run, footage reference, elapsed milliseconds, ordered disjoint half-open active windows and first exchanges as `[time_ms, pack, group, slot, generation]`. Use one-based identities and count each original slot once across replacements. The parser derives `layout_index`, reward `revision` and `family`. It checks structure and totals only. It cannot authenticate a selection, write progress or authorize entry. A new generation needs its own matched annotation.
