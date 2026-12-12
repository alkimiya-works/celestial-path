# Seven grounds for the Forbidden Chronicles

**Walk the Desolate Stone Altar first.** Its gate destination is 6.3 m across and 0.9 m below a non-town marker. A short Purge tests whether clearing the first group actually buys a retreat. **Try Stonemire next.** Keep the same starting distances and look for three leaders across a broken sight line. Check how long it takes to find a target before adding modifiers. If the surroundings do not support those choices, drop the pairing.

All seven [candidates](data/tilesets.json) are **on hold** for [#14](https://github.com/alkimiya-works/celestial-path/issues/14). The points below are survey leads. Zero entries, layouts, bosses or boundaries have passed here. [PoC 1](../reports/poc1-live-verification-2026-12-11.md) tested travel at Hernand Village. [PoC 2](../reports/poc2-live-verification-2026-12-12.md#2-stage-results) established the request count, two clears and a living abort. Only the maintainer tests new ground.

| Chronicle | Proposed encounter | R / S (m) | Play / survey (m) | First decision | Entries¹ |
| --- | --- | --- | --- | --- | --- |
| [The First Gap](#the-first-gap) | I Purge · Sizlek | 12 / 2.5 | 23 / 46 | Finish the front four or turn into the closing flank? | 13 |
| [Names in the Mire](#names-in-the-mire) | I Hunt · Walter | 12 / 2.5 | 24 / 48 | Follow a visible leader or move sideways to expose another? | 14 |
| [Borrowed Colors](#borrowed-colors) | II Twisted · Walter | 14 / 2.5 | 25 / 50 | Run past a uniform to spare it or switch sides? | 14 |
| [The Empty Watch](#the-empty-watch) | III Purge · Bradie Gu | 12 / 4 | 25 / 53 | Chase the wide fighter or let it return while clearing the middle? | 13 |
| [The Wrong Standard](#the-wrong-standard) | IV Hunt · Gregor | 10 / 4 | 22 / 44 | Open a blocked flank or take the easy leader? | 14 |
| [The Short Way Back](#the-short-way-back) | II Twisted · Sizlek | 10 / 2.5 | 21 / 42 | Turn through the nearer pair or circle to keep both forces in view? | 14 |
| [The Last Landing](#the-last-landing) | V Purge · Priscus | 15 / 5 | 28 / 58 | Rush the distant pack or draw it inward? | 13 |

¹ [Test budget](#maintainer-protocol) for one build and content state if the site advances. Stop at the first failed check. Chronicle names and hooks are original Atlas fiction within the [post-Umbra premise](../PLAN.md#post-umbra-endgame-setting). Terrain and encounter descriptions state **what to look for**. Internal names and position evidence follow separately.

## Entry evidence

[CDMW survey](../analysis/design/survey_tilesets.py) on 2.06.1. Coordinates are world **X, Y, Z** in metres on [shared `rootlevel`](../RESEARCH.md#21-shared-single-world-rootlevel-structure), Y up, distances on XZ unless stated. Decode the CDMW field or member span as three little-endian binary32 values, round each once to the nearest 0.001 m (ties to even). No coordinate swap, recentering, height correction, player offset, yaw or scale applied. This precision describes transcription only. Require a complete observed player transform before admitting a run in `RoguelikeField`.

| Site | Candidate XYZ | Named record and evidence |
| --- | --- | --- |
| Stone Altar | `-4529.298, 660.096, 179.582` | Gate · `abyss_Lv1_0073_back` → `field_cd_0073` |
| Stonemire | `-4796.265, 386.867, -4549.359` | Gate · `abyss_Lv1_0075_back` → `field_dem_0075` |
| Sunrise | `-10659.197, 630.059, -4827.026` | Faction spawn · `stageinfo` / `LevelSequencerSpawn_Faction_m11_m05_12` / `_sequencerDesc._spawnPosition` |
| Icemoor | `-11962.764, 998.534, -3177.135` | Gate · `abyss_Lv1_0099_back` → `field_her_0099` |
| Red Mountain | `-4968.085, 661.967, -1237.539` | Teleport · `levelinfo` / `GameLevel_CastleGrant_Node_Crim_RedMountainFort` / `_teleportTransform` |
| Abyss 0089 | `-12263.437, 2054.222, -3175.810` | Gate · `field_kwe_0089` → `abyss_lv2_0089_back` |
| Abyss 0009 | `-9363.067, 2000.829, -2940.908` | Gate · `field_her_0009` → `abyss_lv2_0009_back` |

- **Gate** means the exact `gimmickgateconnection` name on the left resolves through `_destGateInfo` to the right-hand `gimmickgateinfo` name. Use its `_position`. The destination row's `_fieldInfo` resolves to `MainField`. The arrow matters even for names ending in `_back`. Never activate the source gate or assume its receiving pad places a player on the floor.
- **Sunrise** has `_fieldInfo` resolving to `MainField`. This sequencer position is for a faction. No player destination established. Request a grounded player XYZ and orientation at the open side of this camp, the displayed region and a return landmark before trying that transform. Never start a stage or faction schedule. **Red Mountain** uses the first three floats of the 40-byte teleport transform. The level row supplies no field selector. The nearby node references `MainField`. Do not run a castle grant.
- **Alternatives screened out.** A region name, faction marker or revive point alone cannot establish an entry. In particular `BossRushEntranceRevivePoint` is an [entrance revival reference](../RESEARCH.md#32-garden-of-trials-secondary-hub--dlc_01), with no evidence here of an arena floor. Keep the Library and Garden as hubs.

### Region checks and overrides

B = base `0008/0.pamt`. D = `dlc/dlc_01/0008/0.pamt`, table suffix `.dlc_01`. BD means a named row exists in both. Source columns below are independent. The final two numbers are horizontal separation and signed entry Y minus node Y, computed before rounding and shown to 0.1 m.

| Site | `regioninfo` | `factionnode` | XZ / ΔY (m) |
| --- | --- | --- | --- |
| Stone Altar | B `Region_Node_Crim_DesolateStoneAltar` | B `Node_Crim_DesolateStoneAltar` | 6.3 / −0.9 |
| Stonemire | B `Region_Node_Del_StonemireRuins` | B `Node_Del_StonemireRuins` | 11.8 / +0.9 |
| Sunrise | BD `Region_Sunrise_Plain` | BD `Node_Her_SunrisePlainBanditCamp_I` | 1.0 / +0.1 |
| Icemoor | B `Region_Node_Her_IcemoorCastleRuins` | B `Node_Her_IcemoorCastleRuins` | 11.0 / +0.5 |
| Red Mountain | B `Region_Node_Crim_RedMountainFort` | BD `Node_Crim_RedMountainFort` | 11.4 / −2.0 |
| Abyss 0089 | BD `Region_Node_Abyssone_0089` | BD `Node_Abyssone_0089` | 28.6 / −15.8 |
| Abyss 0009 | BD `Region_Node_Abyssone_0009` | BD `Node_Abyssone_0009` | 59.1 / −50.2 |

Each node is nearest by 3D distance among base `_worldPosition` markers. Six share `_knowledgeInfo` with the named region. **Sunrise has only the name association** between camp and plain. Confirm membership for all seven, especially Stonemire despite the `dem` prefix and both islands with large vertical gaps. None of these distances measures slope. Every selected region row has `_isTown=0`, `_isNonePlayZone=0` and `_isBlocked=0`. Quest activity, access and collision remain open.

| Table | B / D decoded rows | Relevant result |
| --- | --- | --- |
| `fieldinfo` | 8 / 8 | Both `MainField` and `RoguelikeField` change sector and world bounds. The latter's XZ limits expand from (−15359, −9215)…(1023, 5119) to (−18432, −18432)…(11264, 5120). All survey circles fit both rectangles. |
| `gimmickgateconnection` · `gimmickgateinfo` | 242 · 396 / headers only | Five base destination links. No independent DLC body to confirm them. |
| `stageinfo` · `levelinfo` | 53,313 · 333 / 13,561 · 347 | Sunrise spawn only in B. Red Mountain teleport XYZ agree in BD. |
| `regioninfo` · `factionnode` | 1,014 · 1,120 / 603 · 761 | Shared node positions agree. Marker coverage above does not imply runtime precedence. |
| `questinfo` · `characterinfo` | 1,173 · 7,315 / 959 · 7,595 | Four quest warnings below and all five proposed boss names resolve in BD. [Boss screening and override limits](BOSS_CANDIDATES.md#screening-and-exclusions) still apply. |

Zero refused rows in decoded tables. Recheck both active configurations separately. A missing DLC row does not prove a base asset is selected at runtime. For **level evidence**, CDMW lists 24,317 / 11,334 `.palevel` paths under `leveldata/bin__/rootlevel/` in `0015/0.pamt` / `dlc/dlc_01/0015/0.pamt`. The cards give exact stems in that directory. A path suggests a dependency to test. No level geometry, phase activation or navmesh was decoded.

## Layout screen

These are proposed tests for [#17](https://github.com/alkimiya-works/celestial-path/issues/17). The pinned [objectives PR](https://github.com/alkimiya-works/celestial-path/blob/cb4edd65f667b081f565408ea9e7e087b16333ea/design/OBJECTIVES.md), [tiers PR](https://github.com/alkimiya-works/celestial-path/blob/a76c2e24b971349fd4ee8e2a6c3b6cceeef57a7e/design/TIERS.md#what-rolls) and [rewards PR](https://github.com/alkimiya-works/celestial-path/blob/147de3fd7dde819938af5f60d95a4e8d0f4799f3/design/REWARDS.md) supply design inputs only. Each row tests **one** tuple. Leave all offers unavailable until the exact site, entry, content, objective, boss, layout and build pass. Withhold stale or empty choices. Never substitute an easier layout after selection.

**Facing the fight.** Use native stats and three packs of four at 150 ms intervals. In the [player-relative layout](../source/combat_loop.c), the first group forms ahead, the others 120° and 240° around the player. Four members sit a quarter-turn apart about each group center. Use “front”, “right rear” and “left rear” as starting references only. Each request sees the current player frame. Even a spin in place can overlay groups. No fixed world slots or guaranteed leader positions. The [default](../source/CelestialPath.ini) 0.5 m spawn offset applies to actors, never to the entry height.

**On paper.** Radius R and spread S must satisfy 9 ≤ R ≤ 16, 1.5 ≤ S ≤ 5, R − S ≥ 6 and R + S ≤ 20 m, plus the tier quotas and pair exclusions in #31. At a fixed pose the member distances span R − S to R + S. With a **4 m test move** from entry by the last request, survey an opening out to R + S + 4 and leave at least another 4 m for a retreat. Each play radius Q rounds this up for the card's maneuver. Q is a proposed player boundary around entry.

**Beyond the opening.** Test outward movement at Q, including during the delay before a boss request. For initial survey, allow 4 m outside Q for the player, 4 m of extra pack pursuit and a separate boss travel allowance T beyond a 10 m forward spawn. Walk out to the larger of these two radii, rounded up to whole metres.

- Pack request from a displaced player plus runout = Q + 4 + R + S + 4.
- Boss request from a displaced player plus runout = Q + 4 + 10 + T. T is 6 m for Sizlek, 10 for Walter, 14 for Bradie, 8 for Gregor and 16 for Priscus. These are trial allowances for a step, reposition, charge, thrust sequence or landing, respectively.

For Red Mountain the moving opening reaches 18 m. Both outer checks reach 44 m. These estimates define a **search area**. Leash, grace and attack ranges remain unknown. Measure displacement from arrival through every request, actual warning overrun, pursuit, knockback, turn, landing and recovery. Expand the survey and retest if any allowance is exceeded.

Track the farthest **remaining** actor when rushing across the ring. A player 28 m from center opposite a stationary fighter 24 m out is 52 m away, beyond the [50 m despawn distance observed on PoC 2 actors](../RESEARCH.md#51-poc-2-combat-loop-anchors-static-2026-12-12-live-verified-in-poc-2-030-poc2). Check for lost targets at shorter distances too. Test whether an early sprint or turn strands a later spawn. Require an in-bounds way to re-engage every actor. Reject a fight that requires leaving Q even if the outer ground is walkable.

## Field cards

Use each checklist with the [shared protocol](#maintainer-protocol). Once #22 supports a boundary warning, cross Q on each card's walked retreat line and turn back. Require the warning to clear on re-entry. Test staying outside separately on safe ground. Never rely on a warning to prevent a fall. For every card, a pass requires both routes, the specified cue, reachable targets and clean returns. Missing observations mean **hold**. Reject a reproduced obstruction or exploit. Stop immediately on a safety failure.

### The First Gap

*Alustin finds a line of raiders erased from the front of a page. Could that blank space be the way out?* Look for a level circuit in the field beside the altar. `questinfo` has `Quest_Node_Crim_DesolateStoneAltar_Ogre_Boss` in BD. Assume no encounter or unlocking event. No site-specific level path relied on.

- [ ] Enter at Stone Altar. Walk the 23 m loop and its 46 m survey area. Check for altar collision, a phase barrier, water or a drop across either rear diagonal. Leave 4.5 m beyond the moving opening to back out.
- [ ] Spawn the front four. Pull them through center and back. With all three packs, finish the front group to claim its space, then try turning early on the first flanking pair. The cleared pocket should remain visible as a retreat.
- [ ] Test Sizlek facing into that pocket and back toward entry. See the second blade without losing the camera during a backstep. Abort mid-exchange and verify the return.
- [ ] Accept a clear retreat even with eight still moving. Hold if the altar hides the final target. Reject a loop requiring the ogre event or a repeatable edge kill.

### Names in the Mire

*White Crow can read three names through a stain. Each lost name takes its guards with it.* Seek dry intersecting lanes around one low sight break. Neither water nor cover is established by the name. No site-specific level path relied on.

- [ ] Enter at Stonemire and confirm the landmark. Walk both diagonals to 24 m and survey to 48 m. Use the extra 5.5 m to step out of sight and back. Check for water, broken crossings, stairs and camera clipping.
- [ ] Spawn a leader with three escorts. Test a lateral reveal and a straight approach. With all packs, chase the first visible dagger, then sidestep to find another before committing. Return through the cleared pack while both other groups can still reach you.
- [ ] Give Walter a clear lane from each likely finish. Cross it and check reacquisition after smoke. Abort out of his sight and verify all actors leave before return.
- [ ] Accept if the sidestep changes the first target without a search. Hold an uncertain region or invisible dagger. Reject a dry route that strands escorts or lets the player fight through an impassable barrier.

### Borrowed Colors

*In this account the camp wears Hernand colors. White Crow asks how many soldiers can walk away.* Seek open ground without a fence through the ring. Near Sunrise, nine base `stageinfo` names starting with `LevelSequencerSpawn_Faction_` have spawn points within 25 m in 3D, including the lead, with Y from 630.00 to 630.28. That small spread merits a walk. It cannot establish terrain height between samples. B level `levelsequencerspawn_faction_m11_m05` matches the schedule name. BD quest `Quest_Node_Her_SunrisePlainBanditCamp_I_Reoccupation` flags phase risk.

- [ ] Obtain the player transform first. Enter at the confirmed Sunrise point. Walk 25 m out and survey to 50 m. Compare camp access across available phases. Check if the extra 4.5 m permits a turn without crossing a barricade or ditch.
- [ ] Spawn two soldiers and two bandits. Distinguish both sides before closing. With three groups, slip past the front uniform to reach a bandit, then try committing to soldiers instead. Back through center, keeping the two rear groups and surviving allies in view.
- [ ] Try Walter along the long approach and across it. Abort during a survivor departure on a separate entry. Return and check campaign soldiers and camp state.
- [ ] Accept two genuinely different routes with a clean withdrawal. Hold until the player landing and region are documented. Reject a phase-dependent escape or a camp prop that splits the formation.

### The Empty Watch

*The watch has left its post. One scattered bandit can still keep the rift open.* Seek a broad apron outside any quest-controlled interior. BD quest `Quest_Node_Her_IcemoorCastleRuins_Block` and B level `quest_node_her_icemoorcastleruins_block` warrant checking for a barrier.

- [ ] Enter at Icemoor. Trace a 25 m fan and a 53 m survey. Check the outside arc for ledges, water, narrow gates or a broken bridge. Preserve 5 m for a lateral dodge beyond the opening.
- [ ] Spawn one spread pack. Let the outside fighter follow across the fan. With all packs, pursue the widest silhouette first, then try holding center and turning back on it last. Keep a sight line to the trailing pair and retreat across the fan.
- [ ] Test Bradie Gu on both long diagonals. Step off the charge line, turn to see the endpoint and verify a second pass. Abort with the boss alive and check return.
- [ ] Accept a recoverable wide chase. Hold a lost endpoint or search at 11/12. Reject a charge that repeatedly falls or ends across a locked crossing.

### The Wrong Standard

*Three captains claim a fort that no longer recognizes its colors. Which claim blocks your way out?* Seek a single open yard. Both quest tables list `Quest_Node_Crim_RedMountainFort_Reoccupation`. B levels include `castlegrant_node_crim_redmountainfort_0001_phase00_00` and `reblockading_node_crim_redmountainfort`. D adds `castlegrant_node_crim_redmountainfort_0001_phase05_00` and `gate_redmountainfort_0001_phase00_00`. Three base faction spawn samples within 25 m give Y 662.08–662.30. They say nothing about wall or gate state.

- [ ] Enter at Red Mountain. Compare phase and gate state in each available configuration. Walk the yard to 22 m and survey to 44 m. Keep a 4 m retreat inside the same yard. Check for upper floors, closed gates and camera traps.
- [ ] Spawn one leader group facing the suspected exit. Can all four turn away? With all groups, take the guarded leader to release that flank, then rush the isolated one instead. Watch the other two packs stay active and back into the newly vacant lane.
- [ ] Test Gregor from both finishes. See the last thrust against the perimeter and escape sideways without passing a gate. Abort beside the suspect gate and check the saved departure point.
- [ ] Accept two viable openings independent of fort access. Hold unknown phases separately. Reject a reproducible through-wall hit, unreachable leader or mandatory gate transition.

### The Short Way Back

*White Crow sees two armies sharing a way home. Breaking the pact should leave one standing.* Seek a self-contained Abyss floor. B levels `abyssisland_0089_phase00_00` and `abyssbridge_0089_phase00_00` justify a bridge check. The landing marker discrepancy could span different elevations.

- [ ] Confirm the arrival surface at Abyss 0089 before walking. Trace a 21 m inner circuit and inspect out to 42 m. Stop short of drops. Require room for a 4.5 m inward turn without relying on a bridge, lift or jump.
- [ ] Spawn a mixed pack and pull it inward. With three tight approaches, pivot through the nearer pair to pursue one side, then circle for a view of both uniforms and bandits before switching priority. Retreat into the center, never down a bridge.
- [ ] Test Sizlek from the rim facing inward and outward. Require a visible follow-up and an inward counter. Abort during movement, check departure of the spared side on the withdrawal trial and return cleanly.
- [ ] Accept both turns with no forced fall. Hold an uncertain floor or obscured cue. Reject a bridge-only chase or a dependable way to dump one side over the rim.

### The Last Landing

*Alustin's last illustration shows the enemy in the air. The margin leaves no hint where it will land.* Reserve this for the widest uninterrupted island floor. B levels `abyssisland_0009_phase00_00`, `abyssbridge_0009_phase00_00` and `abyssisland_story_0009_phase01_00` raise bridge and story-state questions. The 50.2 m Y discrepancy makes this the last test.

- [ ] Confirm the receiving floor at Abyss 0009. Walk a 28 m circle and inspect to 58 m only on continuous ground. Reject dependence on a second platform. The 4 m reserve beyond a wide spawn must allow a turn while looking up.
- [ ] Spawn a spread pack. Pull it toward entry. With all groups, rush the front while watching the farthest rear member, then draw the front back between the others. Compare the view of stragglers from center with the view on the return from the rim.
- [ ] Test Priscus over each axis. Track the projectile, approach a landing and repeat through another cycle. Back toward center before looking up. Abort airborne if available and verify actor and bar removal before return.
- [ ] Accept a reachable landing on both routes. Hold a blind camera or lost rear actor. Reject repeatable falls, a boss beyond the boundary or a required story bridge.

## Maintainer protocol

Only after approval, a [full save backup, dedicated test slot and cloud sync precautions](../AGENTS.md#core-engineering-rules). Record the build, DLC, phase, loadout, player, camera and `MainField` departure transform. Use an isolated diagnostic session with auto-start, grants and progression off. Observe reward requests only. No story interactions, debug unlocks, edited saves or gate state changes. Do not attempt a step until engine can support and observe it.

1. **One empty entry.** Confirm a grounded landing, correct region, facing and controls. Log requested and settled XYZ, Y change and return orientation. Abort immediately on falling, collision failure or unexpected campaign activity. Under `_disableGamePlayTrigger=1` (CP-Q9), treat every gate, bridge, phase or quest lock as suspect. Walk the center, both loops, eight spokes, diagonals and escape routes in both directions. Use world readings to measure nearest obstructions by bearing, height changes and walkable limits. Never step into a hazard to measure it. Mark an inaccessible sector as failed or unobserved. A new center needs a new measured transform and a fresh screen.
2. **One four-member probe.** Require [identity clearance](https://github.com/alkimiya-works/celestial-path/issues/30) including exclusion of summons, mercenaries and unresolved native types, then the [spawn harness](https://github.com/alkimiya-works/celestial-path/issues/18). Test one pack on its own. Cross each route, break sight, turn and observe every member pursue and return. Log failed bindings, blocked turns, drops, water, navmesh gaps, camera loss and child actors. Abort alive. Walking alone never passes AI pathing.
3. **Four isolated entries.** Follow the [boss sheet](BOSS_PLAYTEST.md#run-order) with the unscaled control and the named candidate, one kill and one living abort each. Test from likely pack finishes and face the risky side. Check room for the attack, player response, camera, HP bar and reacquisition. A fall cannot pass an audition.
4. **One full-pack abort and two route clears.** Require #17 role binding, [credit tracking](https://github.com/alkimiya-works/celestial-path/issues/21) and a boss pass here. Respect #18's pool test before increasing density. Start still, then turn and move during setup. Record actual request poses, last binding, first hit, chosen target, farthest living separation, pursuit and boss pose. Compare both card routes. Include a boundary warning and re-entry where supported. Repeat any missing inward or outward finish on a fresh entry.
5. **Four disrupted entries.** Separately test mid-spawn abort, timeout, player death and declared boundary failure once [#22](https://github.com/alkimiya-works/celestial-path/issues/22) supports them. A warning keeps time and progress active. Same-update stops precede progress in order of abort, player death, timeout, boundary failure. Cancel pending spawns and clear nothing. Leave grace, retries, portals and final forced return to #22. Add **one withdrawal abort** for Hunt or Twisted only after [#29](https://github.com/alkimiya-works/celestial-path/issues/29) can confirm selective departures.

That is **13 or 14 entries** per advancing card, 95 across seven before repeats. Add a new survey for each state, then requalify that configuration independently. Budget extra runs for the modifier comparisons in #31, other headings, an unobserved phase or a changed transform. The first session can stop after two empty surveys.

**Every exit.** Freeze the attempt, account for late bindings, clear scoped hostility and HUD, reconcile all living actors, dependents, bodies and confirmed leaves before return. Check the original `MainField` position, controls, NPCs, soldiers, crime, quests and the next clean entry. Verify save and reload in `MainField` after a clean batch. Stop the batch for an unsafe return, persistent actor, unexpected grant or campaign effect. Record a dated **accept / hold / reject** per exact configuration with evidence timestamps, unresolved checks and the smallest useful repeat. No automatic boundary, navmesh repair or target rescue is assumed in the [v0 contract](ENGINE_CONTRACT.md).

### Counters and terrain exploits

- **Purge** needs all 12 bandits in three original groups of four. **Hunt** needs three dagger leaders. After roster binding, withdraw only the surviving escorts of each dead leader, retaining original membership through overlaps. **Twisted Chronicle** mixes two Hernand soldiers and two bandits per pack. Confirm they attack the player together without crime or infighting. At 3/6 each, keep fighting. At six on either side withdraw the remainder, none if both reach six. Hold Hunt and Twisted until selective departure works. Require all twelve bindings, goal met and every member dead or confirmed withdrawn before requesting one boss.
- [Confirmed deaths](https://github.com/alkimiya-works/celestial-path/issues/13#issuecomment-7647002535) of active designated targets count once regardless of killer, including a fall. Only a confirmed player source adds a personal kill. Eleven player kills and one self-death can make 12/12. A confirmed terminal boss fall still clears once. Never count children, duplicate callbacks, cleanup or withdrawal. Compare a reachable last fighter, leader and boss with any incidents. Distinguish refused spawn, living but unreachable, and disappearance without death. None grants progress or reduces the goal. Hold the transition, keep Abort available, report the exact cause and pose to [#24](https://github.com/alkimiya-works/celestial-path/issues/24). Recovery and costs remain open.
- **Same quote throughout.** Only a committed boss clear requests one reward per run. No second request on return or uncertain delivery. Zero on stops. Keep [delivery](https://github.com/alkimiya-works/celestial-path/issues/19), [receipts](https://github.com/alkimiya-works/celestial-path/issues/33) and [profile writes](https://github.com/alkimiya-works/celestial-path/issues/20) separate. Red Mountain reaches the higher-risk inner limit and Abyss 0009 the higher-risk outer limit. Other cards use standard offers. No terrain bonus.
- **Watch the clock.** Measure packs, withdrawal and handoff, boss, return and search time separately. Compare against the 65 / 70 / 75 / 80 / 85 s tier targets, never as deadlines. Flag repeated overruns of 10 s. Record confirmed falls and survivors separately from clean fights. At equal success, a repeated 5 s boss fall instead of a 40 s duel would cut an 85 s V Purge to 50 s and multiply its expected rate by **1.7**. Honor valid clears and withhold that layout. For [#32's comparison](https://github.com/alkimiya-works/celestial-path/blob/147de3fd7dde819938af5f60d95a4e8d0f4799f3/design/REWARDS.md#can-one-route-crowd-out-the-rest), add two sets of ten attempts per route including failures and hub time. Hold a site beating same-band peers by over 20% twice and inspect shortcuts before changing payouts.

## Reproduce

The first command checks the draft, boss bands and distance arithmetic. For the second, use Python 3.14 with the installed `cd-moding` helper and CDMW `0.12.0-alpha.8`. Set `CRIMSON_DESERT_EXE` only to locate the archive root. The [survey](../analysis/design/survey_tilesets.py) reuses the [boss reader](../analysis/design/survey_bosses.py), follows the [resolver's name checks](../analysis/resolve_keys.py) and reads both table sets and level indexes. It never opens the executable or writes configuration.

```powershell
python -IB -X utf8 analysis/design/survey_tilesets.py
python -IB -X utf8 analysis/design/survey_tilesets.py --archives
```

To check the pending proposals without switching branches, pipe the four pinned drafts as compact JSON lines. Set `$py` to the existing interpreter.

```powershell
$obj = 'cb4edd65f667b081f565408ea9e7e087b16333ea'
$tier = 'a76c2e24b971349fd4ee8e2a6c3b6cceeef57a7e'
$pay = '147de3fd7dde819938af5f60d95a4e8d0f4799f3'
& {
    foreach ($name in 'objectives','tiers','modifiers','rewards') {
        $ref = if ($name -eq 'objectives') { $obj } elseif ($name -eq 'rewards') { $pay } else { $tier }
        gh api "repos/alkimiya-works/celestial-path/contents/design/data/$name.json?ref=$ref" -H 'Accept: application/vnd.github.raw+json' | ConvertFrom-Json | ConvertTo-Json -Depth 20 -Compress
    }
} | & $py -IB -X utf8 analysis/design/survey_tilesets.py --inputs
```
