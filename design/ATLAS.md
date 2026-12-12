# The Celestial Atlas

At the Great Library of the Abyss, Alustin traces a break in the sky. The battle with Umbra left a **Wound of the Firmament**. White Crow can guide you back if you fall, but their strength fades inside the rift. Choose a star and press **Open Starpath**. Seal that Wound in one run. Bring home the Star Remnants you earned, even if the rift stays open.

**[Owner decision](https://github.com/alkimiya-works/celestial-path/issues/16#issuecomment-7654562482).** Basic I is free. Each confirmed new II–V opening consumes one ticket at its own tier. A lost last ticket must be [earned from below](ATLAS_SUPPLY.md). A seal unlocks links. It does not guarantee a new ticket.

**Transition on 2026-12-13.** The owner changed the target to **320 primaries in eight packs of 40**, with the next pack eligible at **20 or fewer** earlier occupants in aggregate, including queued replacements. The [Atlas draft](data/atlas.json) separates this target from the historical 24/2 comparison. **No live offers.** The new formation, sites, pacing and rewards need a matching design set and separate verification. Never launch a comparison card, scale its rewards or mix generations.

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

**Conditional proposal.** If native Constellation fails or conflicts with another tab, compare an Atlas overlay page using the same board, node detail, cost preview, staged edits, cancel, confirm, Back, focus restoration and profile. No active switch, third-party implementation, extra skill graph or second balance. A matching board in the overlay remains unbuilt. Lock the chosen build for the run and revival. Compare Crowd, Focus, Guard and Hybrid using [#46](https://github.com/alkimiya-works/celestial-path/pull/46). Hold unsupported effects until [#43](https://github.com/alkimiya-works/celestial-path/issues/43) verifies measurement, reversal and cleanup.

## Planning contract

1. Check the story, origin, earned link and current build. A ticket permits an eligible new start at that tier. It never selects a site on its own. Freeze one offer per selected star. Confirm any Star Remnant commitment separately.
2. Join the stable site and region to a verified field, phase, settled transform, boundary, arrival, recovery and return proof. The historical site anchor and proposed X/Z probe identify a survey point only. Neither proves a landing. Withhold both Abyss sites until safe footing and fall recovery work independently.
3. Match **one coherent generation** across objective, tier, modifiers, site, reward and build inputs. Bind the exact objective and variant. Expand chapters, packs, groups and named actors in order. In the historical v4 replay, hash shared objective data with the selected row excluding its derived plan and only its referenced group recipes. Draw six marked groups using seed 17 and `ink.2` in effect mode. Hash the resolved pack array including chapter, direction, ordered roles, members and marks. Check both hashes and counts against tiers. This verifies reproducibility only.
4. Apply prefix and suffix quotas once per whole schedule. Sort legal tuples by radius then spread. Filter by the site's exact `trial.radius_spread_m`, risk, schedule approval, supported roster and reward edition. Require all three outcomes and any equipment proof. Each surviving tuple has equal test weight. Save the whole ordered list and selected index. A changed list or empty pool holds the preview. Never infer approval from another schedule, layout or edition.
5. Show the selected offer without drawing a payout. For a seal, the test uses one integer in [0, 100) against cumulative, ordered outcome weights. No grant for a missing outcome. The mode remains undecided. Do not auto-switch between material and socket or between ground and inventory.
6. [Revalidate](profile-schema.md#two-checks-for-each-preview) on load and immediately before **Open Starpath**. Verify the site and reward evidence, exact cost, stock, balance, build and continuation safety. On mismatch preserve the held preview, seals and tickets. Commit a valid opening once before travel. Only a verified return to player control can release the first pack.

## Current density target

The local `feature/pack-pacing` snapshot `12d29212614bf94b5baab9d40b0c24107880257b` records the owner change in PLAN and the density report. The INI and combat defaults agree. These are configurable harness parameters. The later local report at `ea355c8` records deployment of 0.4.0-dev.7. Its new limits have offline evidence only.

| Parameter | Owner target | Historical comparison only |
| --- | --- | --- |
| Density / stress volume | 320 = 8 × 40 / 400 = 10 × 40 | 238 = 9 × 24 + 22 / 300 = 12 × 24 + 12 |
| Full pack / earlier live threshold / nominal peak | 40 / 20 / 60 | 24 / 2 / 26 |
| Nominal radius / member circle | 16 m / 10 m | 14 m / 6 m |

One pack approaches from **one** of six rotating directions. Smaller role units are groups. Nominal requests are 150 ms apart. A subsequent pack needs the aggregate survivor gate, at least `2 × incoming count + 16` free tracker entries and 2 s since the preceding spawn sequence ended. The historical FPS gate holds only with a live primary and a positive sample below 15. The new gate adds queued replacements to the living count for both thresholds. For example, 19 alive plus one queued permits the pack at 15 FPS, while 20 plus one blocks it. Track companions, bodies and pending work separately. If the harness cuts a plan for lack of room, withhold the seal. Recheck actual placement for every request, including motion, turning and earlier survivors. A ready pack never proves a safe spot.

`[Combat]` defaults to 900 s and `[Density]` to 1800 s. Neither is a player promise. The harness defaults to `Boss=1`. Explicitly select `Boss=0` for ordinary tests and disable grants independently. The new nominal 16/10 formation has a 6 m inner reach and overlapping adjacent circles. It fails the **old** 7 m inner and 1.5 m adjacent gap screens. In a stationary probe, pack 1 member 10 and pack 2 member 32 come within 0.457 m. Pack 7 repeats the first direction. Rebuild geometry, schedules, risk pricing and admission as one set before any offer.

### Evidence and timing

- The local `142725fb1b2ef20eb2456d02407092a9050174a6` density addendum and [#37](https://github.com/alkimiya-works/celestial-path/issues/37#issuecomment-7656839718) record **238 deaths in 328.3 elapsed purge seconds** in Hernand, 360.0 s including a boss, peak 26 live primaries, 27 companions and 17 bodies, minimum 23 FPS. A separate run stalled about 197 s with three unreachable primaries.
- The later `12d2921` addendum records a **historical** stress run of 300 spawns, 294 deaths, six vanished and 535.3 s including a boss. Two stalls cleared after removals. The owner saw minimap dots and looked for a cave. The disappearance cause remains unproven. A harness completion with missing actors cannot prove an ordinary seal.
- Active time and distinct contacts for these sites and the new defaults remain **unknown**. Aim for **300 active seconds and 100–300 distinct primaries actually engaged**. A request, bind, kill or disappearance alone proves no exchange. Credit contacts from timecoded footage only. Exclude menus, stalls, loading, idle, cleanup, revival and return. Compare fast and ordinary builds. Honor every legitimate quick win immediately. Never pad time, health or kills.
- Historical serial Dispatch estimates from `318fdf9` were **383.18 fast / 559.95 typical** seconds in the primary columns, **304.20 combined stress** and **288.99 growth stress**. Retire those estimates and the 1.95 s per death assumption. No current duration or price follows from them.

## Inside the run

Count each confirmed designated death once regardless of killer. Track personal kills separately. Never credit cleanup, withdrawal, replacement or disappearance. Bind run, pack, group, slot and generation. A Hunt leader releases its own escorts. Couriers remain required. For a pack pact, defeat one entire side, then confirm the other side's departures. Resolve all sweep goals too. Continue past earlier survivors only under the density and placement gates. Seal once after every pack is bound, goals are complete, all primaries dead or confirmed departed, no requests or replacement debt remain and dependents are accounted for. Zero ordinary boss requests.

[Recovery](https://github.com/alkimiya-works/celestial-path/issues/22#issuecomment-7654530184) uses limited aid near the same encounter without resetting enemies, credits, choices or costs. The last revival may still lead to a seal. Hold an unsafe recovery as a technical fault. A committed failure or abandonment keeps confirmed income and forfeits the seal bonus. Never infer a seal from vanished actors. [#48](https://github.com/alkimiya-works/celestial-path/issues/48) replacement must retain the original goal and reject old generations. Keep indoor tests in scope. [#47](https://github.com/alkimiya-works/celestial-path/issues/47) records a prop-damage notice, with penalty unknown. Require crime isolation and safe return before approval.

The owner reports hard-to-see or floating ground items. [#19](https://github.com/alkimiya-works/celestial-path/issues/19) still owns the inventory versus ground choice. Test one explicitly selected mode only. Never promise fallback or send two requests. The local inventory, crime and replacement reports describe offline builds, with live verification outstanding.

## Historical comparison matrix

**24/2 controls only.** Seven sites × two schedules = **14 schedules**. Two mutually exclusive editions give **28 schedule/edition pairs**. Counting each listed comparison tuple separately gives **24 layout schedules** and **48 layout/edition choices**, all on hold. Both variants in a row use its stated test odds. No live approvals transfer between configurations.

| Site | Normal / alternate | Radius / spread in metres | Risk | Material / socket | Weights (%) |
| --- | --- | --- | --- | --- | --- |
| Stone Altar | Purge / Crossroads | 14/6 | Standard | Scale / Destruction | 93/6/1 |
| Stonemire | Hunt / Dispatch | 14/6 | Standard | Component / Insight | 88/10/2 |
| Sunrise | Twisted Alliance / Broken Ranks | 13.5/6, 16/6 | Standard | Component / Destruction | 79/18/3 |
| Abyss 0089 | Twisted Alliance / Broken Ranks | 13.5/6, 16/6 | Standard | Component / Insight | 79/18/3 |
| Icemoor | Purge / Crossroads | 14/5.5, 14/6.25 | Standard | Scale / Destruction | 79/18/3 |
| Red Mountain | Hunt / Dispatch | 13/5.5 | Higher | Component / Insight | 59/33/8 |
| Abyss 0009 | Purge / Crossroads | 12.5/5.5, 18/7.5, 18/8 | Higher | Scale / Destruction | 57/35/8 |

Weights price material quantities 1/2/3 or a single socket item at rank I/II/III. Higher risk already applies at radius ≤13 m or outer reach ≥25 m. Exclude standard IV 16/6.5 and 16/7 and standard V 17/7.5. The [site study](https://github.com/alkimiya-works/celestial-path/blob/d8e8530f4d67a42ac8112cdffcfc3ed7d17155c6/design/TILESETS.md) counted **548/564** moving and **48/564** fixed-pose traces below 1.4 m. These were constructed collisions. Neither ratio measures live risk or certifies fixed placement.

## Where the chart stops

[Executable outages](../analysis/design/check_supply.py) assume independently eligible test cards and a satisfied story gate for topology only. For each configuration and each material, socket and combined pool, test all 128 site subsets with selective withdrawal and Component independently present or absent. Preserve past seals and earlier replays. No eligible root means no start. [#35](https://github.com/alkimiya-works/celestial-path/issues/35) owns independent alternatives.

| Missing dependency | Highest reachable tier from scratch, all other evidence assumed |
| --- | --- |
| Either individual I or II site | V through the other site |
| Icemoor / Red Mountain / Abyss 0009 | II / III / IV respectively |
| Selective departure, with or without Component | I in every pool. Both II choices require it. |
| Electrical Component alone | I in material. A separately chosen eligible II socket opens III. An eligible IV socket also restores V. |
| Scale in material / Destruction in socket / Insight in socket | II / II / III respectively |

## Review inputs

The coherent **historical** review set uses [objectives v4](https://github.com/alkimiya-works/celestial-path/blob/7a955c8743fe9712c4b546e8f11fbd684457803a/design/data/objectives.json), [tiers and modifiers v3](https://github.com/alkimiya-works/celestial-path/blob/94b89fea701c76689d5a84dab28c9e0ecee43686/design/data/tiers.json), [rewards v4 overlap.1](https://github.com/alkimiya-works/celestial-path/blob/4c601e040aa48283bb80d39170209c6646ef101b/design/data/rewards.json), [tilesets v3](https://github.com/alkimiya-works/celestial-path/blob/d8e8530f4d67a42ac8112cdffcfc3ed7d17155c6/design/data/tilesets.json) and [progression v2](https://github.com/alkimiya-works/celestial-path/blob/37bb8f7dcf655d2b1e14f8c9b892157917b3cae5/design/data/progression.json). [Harness defaults at #27](https://github.com/alkimiya-works/celestial-path/blob/0e5d1361943bb78ec2cd3e00e45e9f8ea75c8873/source/CelestialPath.ini) predate the local owner change. The #46 checker at this revision expects tilesets v2 and Atlas v3. Its reverse integration remains blocked.

### Maintainer handoff

Only the maintainer runs live tests, after backup on a dedicated slot. Check unknown and completed story states, hub access and both native pages independently. With grants off, test safe control before spawning, abort and late arrival, then movement, turns, survivors, marked groups, replacement ownership, property damage and safe return. Test revival in fields 200 and 300 separately. Verify no duplicate costs or credits across restart, defeat, cancellation, interrupted delivery and removal. Stop on unsafe placement, unresolved ownership, leakage or uncertain return. Measure the new load before approving schedules.

### Reproduce offline

Use CPython 3.14 with assertions enabled. The [fixtures](../analysis/design/fixtures/pr45/README.md) cover absent drafts. Supplied incompatible data fails closed. No Git history, network, game, local configuration or external checkout is needed.

```text
python -IB -X utf8 analysis/design/check_atlas.py
python -IB -X utf8 analysis/design/check_atlas_profile.py
python -IB -X utf8 analysis/design/check_supply.py
python -IB -X utf8 analysis/design/check_supply_loop.py
python -IB -X utf8 analysis/design/check_recovery.py
```

To inspect a historical seed-17 trial, add `--observations trial.json` to the first command. Use the [site annotation](https://github.com/alkimiya-works/celestial-path/blob/d8e8530f4d67a42ac8112cdffcfc3ed7d17155c6/design/TILESETS.md#import-observations) with site, tier, risk, radius, spread, edition and both hashes. Provide a build, run, footage reference, elapsed milliseconds, ordered disjoint half-open active windows and first exchanges as `[time_ms, pack, group, slot, generation]`. Use one-based identities and count each original slot once across replacements. The import only checks structure and totals. It never writes or authorizes a card. A new generation needs its own matched annotation.
