# Seven sites for Starpaths

**Design draft · 2026-12-13 · All sites withheld**

The battle with Umbra left fractures across Pywel and the Abyss. Each [rift](../PLAN.md#post-umbra-endgame-setting) is a **Wound of the Firmament**. Alustin and White Crow ask you to seal the Wound before it spreads. At the Great Library of the Abyss or the Garden of Trials, use the Celestial Astrolabe to open the Celestial Atlas. A node marks a place. Open a Starpath to reach it, enter the rift and fight through the marked groups. When the objective is complete and all required departures are confirmed, the Wound has been sealed. Recover Star Remnants from that rift.

> **Starpath preview** · The First Gap<br>
> **Desolate Stone Altar · I · Purge**<br>
> Two groups close from opposite sides. Clear the front four for a way out or turn before the others reach you.<br>
> **Open Starpath** · Unavailable pending a safe landing

The preview describes the proposed opening formation. The landing and terrain still need a walk.

**Walk the Desolate Stone Altar first.** Its gate destination is 6.3 m across and 0.9 m below a non-town marker. Try carving out a retreat, then starting the next fight on that flank. **Try Stonemire next.** At the same pack distances, test whether stepping sideways reveals the right target before an escort leaves. These Tier I pilots compare two choices without adding a modifier. Neither requires a bridge in the proposed route. Verify that assumption first.

All seven [candidates](data/tilesets.json) for [#14](https://github.com/alkimiya-works/celestial-path/issues/14) are **on hold**. [PoC 1](../reports/poc1-live-verification-2026-12-11.md) tested travel at Hernand Village. [PoC 2](../reports/poc2-live-verification-2026-12-12.md#2-stage-results) tested a single encounter before a boss, two clears and a living abort. No entry, boundary, sequence, boss or offer here has passed live. Only the maintainer tests new ground.

| Starpath | Tier · objective | R / S (m) | Play / survey (m) | First choice |
| --- | --- | --- | --- | --- |
| [The First Gap](#the-first-gap) | I · Purge | 12 / 2.5 | 23 / 46 | Finish the front four or turn to the rear? |
| [Names in the Mire](#names-in-the-mire) | I · Hunt | 12 / 2.5 | 24 / 48 | Chase the first dagger or expose the better guarded one? |
| [Borrowed Colors](#borrowed-colors) | II · Twisted Alliance | 14 / 2.5 | 25 / 50 | Meet both packs or stretch the pursuit before choosing a side? |
| [The Empty Watch](#the-empty-watch) | III · Purge | 12 / 4 | 25 / 53 | Chase the widest fighter or let it come back? |
| [The Wrong Standard](#the-wrong-standard) | IV · Hunt | 10 / 4 | 22 / 44 | Break the guarded flank or slip through for couriers? |
| [The Short Way Back](#the-short-way-back) | II · Twisted Alliance | 10 / 2.5 | 21 / 42 | Pivot through the nearer group or circle to see both? |
| [The Last Landing](#the-last-landing) | V · Purge | 15 / 5 | 28 / 58 | Rush the distant pack or draw it inward? |

These original Starpath names identify proposals. R is the pack ring radius and S the spread within a pack. Play and survey radii are design estimates. The [field cards](#field-cards) describe what to look for on a walk.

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
| `questinfo` · `characterinfo` | 1,173 · 7,315 / 959 · 7,595 | Four quest warnings below and all five historical boss candidates and all seven pack names resolve in BD. [Boss screening and override limits](BOSS_CANDIDATES.md#screening-and-exclusions) still apply. |

Zero refused rows in decoded tables. Recheck both active configurations separately. A missing DLC row does not prove a base asset is selected at runtime. For **level evidence**, CDMW lists 24,317 / 11,334 `.palevel` paths under `leveldata/bin__/rootlevel/` in `0015/0.pamt` / `dlc/dlc_01/0015/0.pamt`. The cards give exact stems in that directory. A path suggests a dependency to test. No level geometry, phase activation or navmesh was decoded.

## Ordinary runs

The [owner's scale](https://github.com/alkimiya-works/celestial-path/issues/13#issuecomment-7651095768) is five minutes of meaningful play, at least 50–100 enemies and preferably 100–300 actually faced. Test Opening as an intermediate step. For **every** offered pairing require **300 active seconds and 100–300 distinct contacts**, even on an efficient clear. Honor the win if the player finishes sooner. Hold the pairing for investigation.

Use [#28 objectives v3](https://github.com/alkimiya-works/celestial-path/blob/4c5abd722d171acf8f209a5d62d51f08eee897b0/design/data/objectives.json) and the [ordinary finish in #40](https://github.com/alkimiya-works/celestial-path/issues/40). Test **normal and its named alternate separately** from Opening through Pressure, Turn and Final approach. Freeze the schedule, roster, layout and marked groups before the Starpath preview. No mid-run switch, silent reroll, extra fights, health padding, forced travel or minimum wait. **Rift sealed** follows the last resolved objective and confirmed departures, once per run. [Single-boss missions](https://github.com/alkimiya-works/celestial-path/issues/41) are separate.

| Objective · variant | Fights | Primaries | Min deaths / max withdrawals | Fast / typical active s | Combined contacts / s |
| --- | ---: | ---: | ---: | ---: | ---: |
| Purge · normal | 23 | 238 | 238 / 0 | 348.08 / 476.10 | 236 / 276.12 |
| Purge · Crossroads | 26 | 260 | 260 / 0 | 380.25 / 519.00 | 258 / 301.86 |
| Hunt · normal | 28 | 300 | 238 / 62 | 348.08 / 536.55 | 236 / 276.12 |
| Hunt · Dispatch | 28 | 300 | 262 / 38 | 383.18 / 559.95 | 260 / 304.20 |
| Twisted Alliance · normal | 28 | 300 | 238 / 62 | 348.08 / 550.50 | 236 / 276.12 |
| Twisted Alliance · Broken Ranks | 28 | 300 | 260 / 40 | 380.25 / 567.00 | 258 / 301.86 |

These are **projections** for uninterrupted ordinary runs. No boss or extra time for marks enters the calculation. In #28's combined stress case, two targets die before contact, other required targets take 1.95 × 0.60 s each, survivors leave unseen and movement adds nothing. Every normal route misses. Alternates have only 1.86 or 4.20 s to spare. Two more lost exchanges put Crossroads and Broken Ranks below 300. Even Dispatch misses with four more. A further 5% reduction puts every schedule below 300 s. Track shortcuts and fatigue independently of structural validity.

- **Purge** sweeps every bandit. **Hunt** needs every dagger leader and every bola courier. A fallen leader releases only that pack's surviving axe and mace escorts. Original membership persists through overlaps. Dispatch changes 67 leaders and 171 couriers to 70 and 192.
- **Twisted Alliance** alternates ordinary sweeps with mixed pacts. Raiders and Hernand soldiers fight together inside the rift. Defeating one side breaks the pact. Confirm that the survivors leave before moving on. Expect four per side in `vow` or six in `oath` and `line`. At 3/6 each keep fighting, at 6/6 and 3/6 withdraw three, at simultaneous 6/6 withdraw none. Check mutual hostility toward the player, no infighting and no crime. Broken Ranks changes 176 sweep targets and twelve pacts to 220 and eight. Both Hunt and Twisted Alliance require [selective withdrawal](https://github.com/alkimiya-works/celestial-path/issues/29).

**Marked groups.** Six existing groups of four carry marks in each proposed schedule. In the seed 17 effect test, spot **Rush** before the group closes and move into a clear lane. For **Chorus**, draw one member away until the links break. Require visible cues and a usable escape before first damage. Test formation changes separately. No effect, formation or combination has live approval. A failed reveal or unsupported effect holds the variant.

### Historical controls

Keep the exact [#28 objectives v2](https://github.com/alkimiya-works/celestial-path/blob/6eabc27280bb4dcf14d84da3d5fba3cb8009ee60/design/data/objectives.json), [#31 tiers v2](https://github.com/alkimiya-works/celestial-path/blob/a249d5ce7d1e8aaf6b775e04354ae6a02f2a4228/design/data/tiers.json), [modifiers v2](https://github.com/alkimiya-works/celestial-path/blob/a249d5ce7d1e8aaf6b775e04354ae6a02f2a4228/design/data/modifiers.json) and [#32 rewards v3](https://github.com/alkimiya-works/celestial-path/blob/12d675586ef77a3411da4d810b4f6faf2ed0f300/design/data/rewards.json) for regression tests. Those runs included one boss. The old fast, typical and slow models added 8, 23.3 and 39.7 s respectively. Combined stress added zero. For example, a fall that skipped 23.3 s of a 499.4 s typical Purge raised equal-value clears per active hour by about 4.9%. Ordinary Purge already projects 476.10 s.

The geometry comparison uses the same pack order and layout constraints. Compare the six route identities and all fourteen site variants against the ordinary drafts separately. Tier v2 still references objective v2. Matching geometry alone cannot verify a v3 run. Never display the older labels from pinned inputs. Re-pin the reviewed #28, #31 and #32 data together before integration and invalidate stale previews.

## Layout screen

Use direct cues on the Starpath preview. **Converging** brings packs closer, so keep room to turn. **Receding** places them farther out, giving time to rush one flank. **of Close Ranks** bunches each pack together. **of Open Ranks** spreads its members out, so watch for a straggler at the edge. Only test legal combinations for the selected tier.

In the [player-relative layout](../source/combat_loop.c), pack p of N starts at angle a = 360° × p/N from current forward. Member j of M adds a smaller offset at b = a + 360° × j/M. Count both from zero. XZ offsets are R × (sin a, cos a) + S × (sin b, cos b) in that request's frame. Two packs oppose, three start 120° apart. A triple spans √(R² + S² − RS) to R + S from the player, a quartet R − S to R + S. Those bearings describe a still player only. The [0.5 m spawn offset](../source/CelestialPath.ini) applies to actors, never to entry height.

Keep one active encounter with 6, 8, 9 or 12 primaries. Respect 9 ≤ R ≤ 16, 1.5 ≤ S ≤ 5, R − S ≥ 6, R + S ≤ 20 m, tier quotas and exclusions. At 150 ms per request (test to 250 ms), first to last takes 0.75–2.75 s across those sizes before stalls. Measure actual time and binding. The entry ring is just a control. Allow at least 4 m of retreat beyond the moving opening. Each card sets Q to test its own maneuver.

**A moving start.** Center the survey on the settled player landing. Q is the proposed player radius. W is the radius to inspect for actors, attacks and escapes. For each next fight measure horizontal distance d from the landing at handoff. Test up to D = 4 m additional displacement at **any** request, including during separate boss probes. Budget 4 m beyond pack placement for pursuit. Keep the historical allowance T beyond a 10 m boss request for separate tests of a step, reposition, charge, thrust or landing. These are design probes. They give no speed limit, safe overrun or collision guarantee.

- Start inside Q. Require d + D + R + S + 4 ≤ W for a pack. The separate boss fixture checks d + D + 10 + T ≤ W. Take W as the ceiling of the larger estimate at d = Q. Never assume recentering. Separately measure warning overrun, path, camera, attack and knockback. If actual travel exceeds the allowance, hold and resurvey.
- At every request check the actual pose and swept space against the observed connected floor. Require access from within Q to every target and exit, even when an actor starts beyond Q. A hole, gate, height break, lost sight line or stranding can veto a radial pass. An unwalked sector stays unverified.
- Replay every ordered shape still at entry, at Q/2 moving outward 4 m with a quarter-turn, then at Q moving outward 4 m with a half-turn. Replay the historical boss probe from both displaced finishes facing out and in. These are offline stress traces. Never steer the player over an edge to reproduce one.

| Site | Moving opening R + S + D | Pack at Q incl. pursuit | T | Historical boss at Q incl. travel | Opposite player after opening / later start¹ |
| --- | ---: | ---: | ---: | ---: | ---: |
| Stone Altar | 18.5 | 45.5 | 6 | 43 | 41.5 / 64.5 |
| Stonemire | 18.5 | 46.5 | 10 | 48 | 42.5 / 66.5 |
| Sunrise | 20.5 | 49.5 | 10 | 49 | 45.5 / 70.5 |
| Icemoor | 20 | 49 | 14 | 53 | 45 / 70 |
| Red Mountain | 18 | 44 | 8 | 44 | 40 / 62 |
| Abyss 0089 | 16.5 | 41.5 | 6 | 41 | 37.5 / 58.5 |
| Abyss 0009 | 24 | 56 | 16 | 58 | 52 / 80 |

¹ Metres on XZ. A stationary straggler at d + D + R + S and a player who later reaches the opposite side at Q could be Q + d + D + R + S apart before pursuit or vertical separation. Use d = 0 and Q respectively. The **52 m** example at Abyss 0009 already exceeds the [50 m despawn distance observed in PoC 2](../RESEARCH.md#51-poc-2-combat-loop-anchors-static-2026-12-12-live-verified-in-poc-2-030-poc2). All seven later extremes exceed it. That value predicts neither retention below 50 nor loss above. Measure actual XZ and 3D separation, farthest living identity, visibility, chase, return and any loss at shorter distances too. Repeat separately for a #41 candidate.

**Placement holds for engine review.** Suppose a walk at Stone Altar found only 44 m clear in the travel direction. A moving opening plus pursuit needs 22.5 m, yet a second fight starting at 23 m needs 45.5 m. Hold it. Even with all 46 m clear, a handoff 4 m outside Q with another 4 m of movement needs 49.5 m. [#37](https://github.com/alkimiya-works/celestial-path/issues/37) requests a current-pose viability check that should flag this before starting. A start at Q also fails at 49.5 m if drift reaches 8 m during binding. A stationary turn of −180° between two packs or −120° between three can also stack their first members. Hold these traces. A handoff check alone cannot bound later requests. Engine needs to demonstrate a conservative bound through issuance or recheck before each request and stop unsafe work. Treat that as an open detail of #37. No automatic terrain repair, forced pose or new placement mode assumed.

## Field cards

Use the [shared protocol](#maintainer-protocol) on each card. Try both decisions from the same start and compare footage across all four stages. Fight names refer to #28 in order. A route is a choice of approach on whatever connected surface the walk reveals. No cover, marker, fixed heading or return to center is required. Cross Q only on a walked escape with [#22](https://github.com/alkimiya-works/celestial-path/issues/22) available. Check warning and re-entry, then declared failure separately. A warning cannot prevent a fall.

### The First Gap

*Alustin spots a gap between the two bands. Can you keep it open long enough to turn?* Look for a level circuit in the field beside the altar. `questinfo` has `Quest_Node_Crim_DesolateStoneAltar_Ogre_Boss` in BD. Assume no encounter or unlocking event. No site-specific level path relied on.

- [ ] **Opening.** Enter at Stone Altar. Walk the 23 m loop and survey to 46 m. Check altar collision, water, quest barriers and both rear diagonals. Keep 4.5 m beyond the moving opening to back out. Probe four bandits. In `fork` a build that hits a whole group can clear the front four and retreat through the gap. On a return run, try a mobile build. Turn on the rear four first and see whether you can meet `ring` from the other flank without being surrounded.
- [ ] **Pressure.** Finish `shear` off center. Watch both rear approaches of `ring` from the cleared flank, then retreat along it. Does the last pack appear behind the altar? In Crossroads use the extra `fork` to change the angle before `wall`.
- [ ] **Turn.** Contrast the axe and mace groups in `wall` with the paired bolas of `cross`. Reverse the circuit at the extra `shear` in Crossroads. Try sweeping from one spot. Hold if the pressure still feels unchanged during Turn.
- [ ] **Final approach.** Leave the last `cross` with the cleared flank behind you. Test whether the extra `fork` changes which way you finish. Confirm the last bandit resolves the sweep once. On replay abort before that death and verify return. Accept a reusable exit. Reject an ogre lock, repeatable fall or stationary sweep that erases the flank choice.

### Names in the Mire

*White Crow watches the guards. When a leader falls, only that leader’s escorts scatter.* Seek dry intersecting lanes around one low sight break. Neither water nor cover is established by the name. No site-specific level path relied on.

- [ ] **Opening.** Enter at Stonemire and confirm the landmark. Walk both diagonals to 24 m and survey to 48 m. Look for water, stairs or broken crossings. Use the 5.5 m reserve for a lateral reveal. Probe one leader group. In `pair` a close-range build can strike the nearest dagger first to clear a way out. On a return run, try a ranged build. Sidestep for a view of the leader with two escorts. Removing that leader first could expose the couriers before the other flank closes.
- [ ] **Pressure.** In `relay` keep the four-courier pack in sight while the leader's flank empties. Cut back along the dry diagonal to collect the last courier. In Dispatch compare that scan with finding the lone guarded leader in `screen`.
- [ ] **Turn.** Use `column` to test whether an unguarded dagger still reads through bolas. Reverse the diagonal before another `relay`. Compare `trio` in Dispatch where the leader changes slot. Hold if the same perch solves every reveal or repeated target searches outlast the fights.
- [ ] **Final approach.** Turn from `net` couriers to three daggers in `court`. End with a crosswise escape along the diagonal after up to nine escorts leave. Confirm each departure and check that the last leader cannot trigger a second clear. Abort out of sight and verify return. Accept a clear second angle. Reject a dry path that strands an escort or allows attacks through a barrier.

### Borrowed Colors

*A raider and a Hernand soldier close ranks. White Crow asks how many soldiers you can spare.* Seek open ground without a fence through the ring. Near Sunrise, nine base `stageinfo` names starting with `LevelSequencerSpawn_Faction_` have spawn points within 25 m in 3D, including the lead, with Y from 630.00 to 630.28. That small spread merits a walk. It cannot establish terrain height between samples. B level `levelsequencerspawn_faction_m11_m05` matches the schedule name. BD quest `Quest_Node_Her_SunrisePlainBanditCamp_I_Reoccupation` flags phase risk.

- [ ] **Opening.** Obtain the grounded player transform and region first. Enter at Sunrise. Walk to 25 m and survey to 50 m across available phases. Check fences, ditches and a 4.5 m turning reserve. Probe two soldiers and two raiders. In `fork` meet both groups or draw one across the plain. Carry the angle into `oath` and identify a side before contact.
- [ ] **Pressure.** Cut across `vow` to spare the soldiers, then withdraw across the previous approach and choose the opposite side in the next `vow`. Compare ending Pressure on `line` with the all-bandit `cross` in Broken Ranks. Check for a uniform hidden among late bindings.
- [ ] **Turn.** Move from `oath` to the smaller `vow` on a new heading. Have the tester call out four versus six before closing. Try standing still through the following sweeps. Hold if ordinary fights in Broken Ranks make the next pact a surprise with no readable choice.
- [ ] **Final approach.** Take opposite sides in `oath` and `line`. Finish facing along the longest observed lane with both sides in sight until departures resolve. Abort during withdrawal and verify camp state and return. Accept two readable choices without crime. Reject a phase-dependent escape or a camp prop splitting either side.

### The Empty Watch

*The watch has fallen silent. One scattered bandit can still keep the rift open.* Seek a broad apron outside any quest-controlled interior. BD quest `Quest_Node_Her_IcemoorCastleRuins_Block` and B level `quest_node_her_icemoorcastleruins_block` warrant checking for a barrier.

- [ ] **Opening.** Enter at Icemoor. Trace a 25 m fan and survey to 53 m. Check gates, bridge gaps, water and ledges. Keep 5 m for a lateral dodge. Probe one spread pack. Chase the widest silhouette in `fork` or let it close and watch the opposite four.
- [ ] **Pressure.** Pull a trailing member of `split` back across the fan. Can the player still see the far group when turning into the two triples of `shear`? Use Crossroads' extra `fork` to finish on the other diagonal before `wall`.
- [ ] **Turn.** Alternate chasing the paired bolas of `cross` and meeting `wall` closer in. In Crossroads let the extra `shear` draw the camera back to the short side. Compare waiting at the apex. Hold repeated searches for a single missing outline or a tiring out-and-back after every pack.
- [ ] **Final approach.** Pull the last `cross` inward, leaving a long clear diagonal and space to step off it. Check both finishes after the extra `fork`. Confirm a distant bandit can return to the fight from either side. Abort alive and verify return. Accept a recoverable wide chase. Reject a reproducible plunge or a target stranded beyond a locked crossing.

### The Wrong Standard

*Three captains rally under the wrong standard. Whose guards block your way out?* Seek a single open yard. Both quest tables list `Quest_Node_Crim_RedMountainFort_Reoccupation`. B levels include `castlegrant_node_crim_redmountainfort_0001_phase00_00` and `reblockading_node_crim_redmountainfort`. D adds `castlegrant_node_crim_redmountainfort_0001_phase05_00` and `gate_redmountainfort_0001_phase00_00`. Three base faction spawn samples within 25 m give Y 662.08–662.30. They say nothing about wall or gate state.

- [ ] **Opening.** Enter at Red Mountain. Walk to 22 m and survey to 44 m in each available phase. Keep a 4 m retreat inside one yard. Test upper floors, camera traps and gate state. Probe a leader pack facing the suspected exit. In `pair` release the guarded flank or slip through for a courier while escorts close.
- [ ] **Pressure.** In `relay` back into a vacated lane while tracking the independent couriers. Does the perimeter hide a bola behind a departing escort? Try the two-pack `wing` in Dispatch from the tightest observed turn. Verify the opposite leader stays active.
- [ ] **Turn.** Compare clearing a guarded exit in `column` with turning on the exposed leaders. In Dispatch find the single escort in `screen`, then attack the three exposed daggers in `trio`. Hold if repeated close turns force blind swings or waiting by a gate wins every time.
- [ ] **Final approach.** Leave `net` clear of the perimeter. In `court` remove the captain blocking lateral movement last, then first on replay. Verify the escorts leave on each side without a gate transition. Abort near the gate and check return. Accept both finishes across tested phases. Reject through-wall hits or a mandatory gate transition.

### The Short Way Back

*White Crow sees old enemies protecting each other. Break the pact and let the survivors go.* Seek a self-contained Abyss floor. B levels `abyssisland_0089_phase00_00` and `abyssbridge_0089_phase00_00` justify a bridge check. The landing marker discrepancy could span different elevations.

- [ ] **Opening.** Confirm the receiving floor at Abyss 0089. Trace 21 m and inspect to 42 m, stopping short of drops. Keep 4.5 m for an inward turn. Probe a mixed pack pulled inward. Pivot through the nearer four of `fork` or circle both groups before choosing a side in `oath`.
- [ ] **Pressure.** In `vow` try sparing the side nearest the suspected edge. Back inward without losing the other side behind the camera. Compare `line` with Broken Ranks' closing `cross`. Neither choice should require crossing a bridge.
- [ ] **Turn.** Finish `oath` facing away from the suspected bridge, then switch priority in `vow`. Can the player see the remaining pair after turning? Compare a stationary inward pull through the long sweep stretch of Broken Ranks. Hold if every choice becomes the same edge defense.
- [ ] **Final approach.** Break `oath` and `line` in quick succession, finishing with a clear inward dodge after withdrawals. Face both ways on verified floor and check whether departing soldiers hide a raider. Abort on the turn and check return. Accept both turns. Reject a bridge-only chase or a reliable way to dump a side over the rim.

### The Last Landing

*Alustin warns you to keep the farthest bandit in sight. Lose that one and the whole group can draw you away from safety.* Reserve this for the widest uninterrupted island floor. B levels `abyssisland_0009_phase00_00`, `abyssbridge_0009_phase00_00` and `abyssisland_story_0009_phase01_00` raise bridge and story-state questions. The 50.2 m Y discrepancy makes this the last test.

- [ ] **Opening.** Confirm the receiving floor at Abyss 0009. Trace 28 m and inspect to 58 m only on continuous ground. Reserve 4 m for a turn while tracking the far side. Probe one spread group. Rush `fork` while tracking the opposite silhouette or draw the distant group inward.
- [ ] **Pressure.** Finish `shear` away from entry and turn through the next `ring`. Record the farthest rear member before and after the chase. On Crossroads' extra `fork` reverse toward that member's former side. Test pursuit without relying on a story bridge.
- [ ] **Turn.** Use `cross` to switch attention between two wide bola groups. Try drawing all approaches to one spot instead. On Crossroads reverse during the additional `shear`. Hold any distant disappearance, or repeated long retrievals that make the slow route feel empty.
- [ ] **Final approach.** Keep the final `cross` in view on the way inward. Leave open ground behind for a retreat without losing the farthest group. Compare a wide finish after the extra `fork`. Track the last bandit from both approaches. Abort at the widest turn and verify return. Accept reachable landings. Reject dependence on another platform, forced falls or a blind exit.

### Separate boss fixtures

Keep these historical movement and abort tests for [#41](https://github.com/alkimiya-works/celestial-path/issues/41) only. The [site draft](data/tilesets.json) retains `boss`, `boss_runout_m` and `boss_forward_m` for reproducibility. None selects a boss, reward, entry condition or clock for an ordinary run. Each pairing needs its own review.

| Site | Candidate and test on confirmed ground |
| --- | --- |
| Stone Altar | Give Sizlek room for both blades, a backstep and a counter. Abort mid-pair. |
| Stonemire | Cross Walter’s aim and check reacquisition through smoke. Abort out of sight. |
| Sunrise | Check lateral room to cross Walter’s aim along the longest lane. |
| Icemoor | Track Bradie Gu’s charge through a second pass. Reject an endpoint beyond a drop or locked crossing. |
| Red Mountain | Dodge Gregor’s final thrust across the yard without passing a gate. Abort near the gate. |
| Abyss 0089 | Test Sizlek facing both ways. Read the second blade before countering. Abort on the turn. |
| Abyss 0009 | Track Priscus’s projectile and landing over two cycles. Abort airborne if possible. Verify bar removal and reject a blind exit. |

## Maintainer protocol

Only after approval, a [full save backup, dedicated slot and cloud sync precautions](../AGENTS.md#core-engineering-rules). Record build, DLC, phase, loadout, camera, difficulty and `MainField` departure transform. Disable auto-start, grants and progression. No campaign interactions, unlocks or gate changes. Stop whenever a capability or measurement is missing. Follow [#17](https://github.com/alkimiya-works/celestial-path/issues/17) and the [engine contract](ENGINE_CONTRACT.md). No live tests are part of this survey.

**Order.** Spend the first two entries on empty Stone Altar and Stonemire walks. Advance Stone Altar first for a clean sweep baseline. Hold Stonemire combat until departures work. Then compare Sunrise's wider faction fight with the tight turn at 0089 once both landings are known. Try Icemoor before the fort's phase matrix. Leave 0009 for last. Advance independently if a transform is missing.

| Stage | Entries | What must work before continuing |
| --- | ---: | --- |
| Empty | 1 per site | Confirm grounded player XYZ, yaw, region, controls and return. Under `_disableGamePlayTrigger=1` (CP-Q9), inspect gates, bridges, ledges, water, quest locks and phases. Walk both directions, eight spokes, both radii and escape lines. Log height changes and nearest obstructions by bearing. Stop short of hazards. Hold unseen sectors. A new landing needs a fresh survey. |
| Probe | 1 per site | After [#30 identity clearance](https://github.com/alkimiya-works/celestial-path/issues/30) and [#18](https://github.com/alkimiya-works/celestial-path/issues/18), test the card's four-member probe. Exclude native type 4 and unresolved actors before requesting. Break sight, observe each path back, test turns and camera. Abort alive. Walking cannot establish AI pathing. |
| Reference | 1 per site | Reproduce the single 3×4 pack control. Keep the separate boss tests outside this sequence. |
| Turnover | 2 per variant | After #37 offline replays and capacity checks, run the first two fights. Finish off center, change heading during issuance and verify the last bind. Repeat toward the edge on verified ground and abort between fights. Test unsafe starts offline. |
| Intermediate | 1 per variant | Run Opening only, 53 or 73 planned primaries. Compare each new angle with the control. Include a boundary warning and safe re-entry. Verify zero boss requests and no completion in this diagnostic slice. |
| Full runs | 5 per variant | Ordinary, fastest focused, burst, repeat the shortest and slow full sweep. Try staying still on the burst pass. Reverse priority on replay where compatible. Check all three stage changes and both finishes. Add runs for an untested heading, stance or withdrawal choice. |
| Stops | 4 per variant, plus 1 for Hunt or Twisted Alliance | Separate mid-bind abort, timeout, terminal death and declared boundary failure. Add an abort during pending withdrawal where applicable. Cancel queued work, verify safe return and a clean next entry. Check a recoverable fall separately. |

**Test budget.** For the stages above, count 3 shared entries + 2 × (12 or 13) = **27 or 29** per site. Stop at the first failed gate. Test the alternate from Opening with the same site, loadout, tier and layout. Never inherit the normal result. Budget extra tests for revival, build comparisons, additional phases and modifiers.

**Historical budget.** The old plan added four [boss tests](BOSS_PLAYTEST.md#run-order) per site, bringing it to 31 or 33 entries, 225 per build and state across all seven and 450 for two configurations. Preserve the unscaled control and candidate kill and living abort cases separately. Try both finishes. Require readable attacks, counterplay, HP bar, recovery and cleanup. A fall cannot pass an audition.

### Repeat visits and revival

- **Build comparison.** Keep the variant, start, draw and layout fixed. At [Stone Altar](#the-first-gap) compare clearing the front with a wide attack against turning early with a mobile build. Record which flank remains free as the third group arrives in `ring`. At [Stonemire](#names-in-the-mire) compare closing on the near leader with taking a ranged angle on the guarded one. Record when the couriers become visible and how many escorts withdraw. Repeat each choice. Hold if the terrain makes one approach impossible or the same stationary tactic always wins. These are loadout comparisons, with no new powers enabled.
- **Recoverable fall.** With a revival left, Alustin and White Crow bring the player back near the current encounter in the same rift. Their help fades with each revival away from the player's world. [#22](https://github.com/alkimiya-works/celestial-path/issues/22) must verify safe nearby ground, a usable route back, no immediate hazard and no shortcut past a gate, pack or boundary. Test both field policies separately. With no verified safe point, hold the site, stop the test safely and record the unresolved recovery case. Never infer a spawn from the entry XYZ or move the player across unverified ground.
- **Continuity.** Compare before and after a fall during a marked fight and a pending withdrawal. Preserve the same run, objective progress, defeated actors, confirmed earnings, drawn effects and one settlement identity. No reset, portal exit, new ticket, repeat investment or duplicate credit. Test repeated falls, forced withdrawals, reload and late callbacks. No revival count, coordinate or runtime support is established.

### Record each attempt

1. **Trace the route.** Log each request pose, settled slot, time to first contact, last bind, chosen target, retreat, farthest living separation, lost sight and recovery. Record each stage's new decision and ask when the player started repeating one solution. Count stalled transitions, searches, shortcuts, abandoned slow sweeps, exits from Q, failed landings, reacquisitions and available player exits. Compare both final headings. Escalate missing diagnostics.
2. **Reconcile actors.** Separate cumulative requests from peaks for pending, living primaries, dependents and bodies. Record failed requests, bindings, deaths by source, personal kills, withdrawals and unresolved actors. Keep unique run, attempt, encounter, pack, slot and spawn instance through reuse. Under [#21](https://github.com/alkimiya-works/celestial-path/issues/21), [confirmed deaths](https://github.com/alkimiya-works/celestial-path/issues/13#issuecomment-7647002535) of active designated targets count once regardless of killer, including falls during binding of later slots. Only confirmed player kills add personal credit. Ignore stale or duplicate events, dependents, cleanup and withdrawals.
3. **Gate each transition.** Combine same-update deaths before choosing survivors. Finish binding all planned slots before selective retirement. Confirm each survivor's departure. Other groups stay active. Require the local goal, every slot dead or confirmed withdrawn, no pending requests, safe cleanup, capacity and placement before advancing. Track bodies through reclamation. Never reuse an outstanding slot. After the last objective and all required departures, account for dependents and settle once with zero boss requests. Verify a duplicate final event cannot pay again. The [PoC 2 loop](../source/combat_loop.c) can test payout on a refused boss request. Block that path before any map test.
4. **Stop safely.** Preserve abort → player death → timeout → declared boundary failure before same-update progress as a historical stop control. A recoverable fall needs the [separate continuity test](#repeat-visits-and-revival). Distinguish **Run abandoned** and **Run failed** from a revival. A warning alone leaves time and credit running. For a last fighter, courier or leader, compare a reachable control with refusal, live stranding or disappearance without a confirmed death. None of the latter advances the counter. Keep the goal, block the next request, show **Encounter unresolved** and leave Abort available. Record the exact pose and cause for [#24](https://github.com/alkimiya-works/celestial-path/issues/24). Recovery for missing targets, grace and costs remain open.
5. **Verify every exit.** Freeze the attempt, cancel queued work, account for late bindings and departures, retire all owned actors, dependents and bodies, remove hostility and HUD. Verify departure point, orientation, controls, NPCs, soldiers, crime and quest state in `MainField`. Check save and reload there after a clean batch. Stop on failed return, accumulation, frame stalls, leakage, unexpected grant or campaign effects.

**Time and exposure.** Count a bound primary once on its first live exchange, including an observed attack, playable approach or player engagement while alive. Use timecoded footage and identity logs. Exclude boss, children, repeated aggro, unseen survivors and bind or death alone. Measure from player control through final objective resolution and confirmed departures. Sum pack combat and purposeful movement outside combat once. Time placement, revival, departure waits, cleanup, search stalls, menus, idle, loading and return separately. Credit no waiting or boss time. A configured deadline runs from first pack request through resolution including stalls.

**Verdict.** Record a dated site decision for each exact build, content state, phase, settled transform, layout, objective, variant and marked group draw. Accept for further review only after both routes, all transitions, meaningful choices, readable threats, minimum exposure and time, safe nearby revival and clean exits pass. Hold an unmeasured result, any clear under 300 active seconds or outside 100–300 contacts, and investigate the shortest run. Keep repeatably short layouts withheld. Reject a reproduced obstruction, exploit, stationary solution erasing all decisions, or fatigue that makes the player abandon the route. Preserve every valid quick clear.

## Availability and rewards

**Owner decisions · 2026-12-13.** Celestial Path will have its own ARPG progression so players with finished vanilla equipment can keep developing a build. Regular drops still matter. The design lets them invest Star Remnants in harder maps, gear refinement or character specialisation to change the next fight. An optional boss mission could open a new build option. [#39](https://github.com/alkimiya-works/celestial-path/issues/39) covers mechanisms. Skill-granting Abyss Gear, a passive tree, raised caps, rates, individual costs, storage and effects outside maps remain unapproved.

Only basic Tier I entry is free. Opening a new higher-tier Starpath spends one ticket. After final failure on the last ticket, earn a replacement at a lower tier. No same-tier protection, upgrade odds, guarantee or return table is implied. A revival continues the same run.

On final failure or voluntary abandonment, keep confirmed Star Remnants earned in combat and forfeit only the completion bonus. Sealing the Wound earns that bonus once per run. Unconfirmed events establish no earnings. Recording currency needs separate engine support. The vanilla completion request is independent.

[#32 rewards v4](https://github.com/alkimiya-works/celestial-path/blob/dc51ee0a8d7317dc93e3747cbfe450f90ace21ef/design/data/rewards.json) maps each site, tier and objective to the two proposed editions below. Both variants need separate evidence. The [endgame direction](https://github.com/alkimiya-works/celestial-path/issues/15#issuecomment-7651378848) keeps earlier grant fixtures out of player offers. Higher risk follows R − S = 6 or R + S = 20 here. No terrain premium.

| Sites | Risk | Material edition | Socket edition |
| --- | --- | --- | --- |
| Stone Altar, Icemoor | Standard | Aeserion's Scale | Destruction |
| Stonemire | Standard | Electrical Component | Insight |
| Sunrise | Standard | Electrical Component | Destruction |
| Abyss 0089 | Standard | Electrical Component | Insight |
| Red Mountain | Higher | Electrical Component | Insight |
| Abyss 0009 | Higher | Aeserion's Scale | Destruction |

- **Structure.** [Schema v2](data/tilesets.json) replaces the fixed pack shape with `trial.schedules`. Join `trial.objective` to #28's `id` plus the exact `variant`, then expand its four stages in order. The internal ID `twisted_chronicle` displays as **Twisted Alliance**. Reject unknown, stale or incomplete inputs. The offline screen checks 14 trials, 371 fights, 1,028 packs, 3,894 slots and 14 separate historical boss envelopes. Geometry runs without the reward draft.
- **Evidence.** Each `site_approval` is held. Each separate `reward_proof` slot is null. Even a passing geometry review needs independent proof for the exact site, settled transform, build, content, ID, variant, tier, band, risk, marked groups, layout including affixes, edition, ordered outcomes, quantities, odds, access and delivery mode. Require socket equipment review separately. **All 28 combinations are withheld.** The live allowlist is empty.
- **Atlas handoff.** [#16](https://github.com/alkimiya-works/celestial-path/issues/16) needs the resolved plan, roster and evidence revisions, visible hold reason and actual counters. [#36](https://github.com/alkimiya-works/celestial-path/issues/36) must compare at load and again before entry or spending. Preserve history and reject changes. For [#35](https://github.com/alkimiya-works/celestial-path/issues/35), removing Electrical Component blocks **both Tier II material routes**. Removing #29 blocks both sites across editions. Never substitute another edition or presume alternate approval.
- **Shortcut audit.** Measure pre-contact falls, failed attempts, incidental drops and full cycle time. For #32 budget two additional sets of ten attempts per tested route and comparable vanilla circuits. Flag repeated advantages above 20% for review. For vanilla rewards, observe at most one request per committed clear, zero on stops. [Delivery](https://github.com/alkimiya-works/celestial-path/issues/19) and [receipt](https://github.com/alkimiya-works/celestial-path/issues/33) are separate. Never repeat an uncertain grant.

## Reproduce

Run these offline checks from the repository root with Python 3.14 and the six pinned Git blobs available locally. The [survey](../analysis/design/survey_tilesets.py) checks each exact Git blob ID. First replay the historical controls with and without the old reward fixture. Then append the ordinary objective and reward drafts for comparison. Never relabel the older tier baseline or substitute a branch tip.

```powershell
$py = "python"
$OutputEncoding = [System.Text.UTF8Encoding]::new($false)
& $py -IB -X utf8 -m json.tool design/data/tilesets.json > $null
& $py -IB -X utf8 analysis/design/survey_tilesets.py --negative
$obj = '6eabc27280bb4dcf14d84da3d5fba3cb8009ee60'
$tier = 'a249d5ce7d1e8aaf6b775e04354ae6a02f2a4228'
$pay = '12d675586ef77a3411da4d810b4f6faf2ed0f300'
$ordinary = '4c5abd722d171acf8f209a5d62d51f08eee897b0'
$cards = 'dc51ee0a8d7317dc93e3747cbfe450f90ace21ef'
$refs = "${obj}:design/data/objectives.json", "${tier}:design/data/tiers.json",
        "${tier}:design/data/modifiers.json", "${pay}:design/data/rewards.json",
        "${ordinary}:design/data/objectives.json", "${cards}:design/data/rewards.json"
$blobs = & $py -IB -X utf8 -c "import base64, subprocess, sys
for ref in sys.argv[1:]:
    print(base64.b64encode(subprocess.check_output(['git', 'show', ref])).decode())" $refs
if ($LASTEXITCODE -ne 0) { throw 'Missing pinned Git objects' }
$blobs[0..2] | & $py -IB -X utf8 analysis/design/survey_tilesets.py --inputs --negative
$blobs[0..3] | & $py -IB -X utf8 analysis/design/survey_tilesets.py --inputs --rewards --negative
$blobs | & $py -IB -X utf8 analysis/design/survey_tilesets.py --inputs --rewards --ordinary --negative
```

The earlier [archive survey](#entry-evidence) used the [boss reader](../analysis/design/survey_bosses.py), [resolver](../analysis/resolve_keys.py) and CDMW `0.12.0-alpha.8` on both table sets and level indexes. Its optional `--archives` mode is outside this offline naming pass. No archive or live result was refreshed.
