# Seven sites for Starpaths

**Tilesets v4 · 2026-12-13 · All seven sites held from first arrival.** The [site draft](data/tilesets.json) contains no approved player transform. Test Stone Altar first. [Entry evidence](#entry-evidence) tells the maintainer where to investigate. [Field cards](#field-cards) give each Starpath a different choice. [The route matrix](#availability-and-rewards) shows which choices disappear together.

> **The First Gap · I · Purge**<br>
> Desolate Stone Altar, Pywel<br>
> Clear a lane through the first band. When White Crow signals the next approach, finish the remaining bandits or turn to meet the newcomers.<br>
> **Open Starpath** unavailable · Landing unverified

After Umbra, Alustin and White Crow ask you to seal each Wound of the Firmament. Use the Celestial Astrolabe to open the Celestial Atlas. Choose an unlocked star and review its Starpath before committing. Show unlock links and choices on **one star chart**. Pywel and Abyss appear as setting text in the selected preview only. Keep coordinates, gate names and the survey below out of player navigation. No terrain map, campaign pins, waypoints or travel cues.

Keep the [working Atlas overlay](../reports/poc1-5-live-verification-2026-12-12.md) as the fallback for each flow until that native flow is proven. Propose the same chart in a native tab and a matching Constellation page for the overlay. The native Skills goal is **Kliff → Damiane → Oongka → Constellation**. Preserve vanilla points and graphs. No additional skill graph or third-party dependency. Test both native surfaces with overlay rendering off under [#44](https://github.com/alkimiya-works/celestial-path/issues/44#issuecomment-7656268262). Focus, preview and Back must leave offers, travel and balances untouched.

## What the evidence covers

- [PoC 1](../reports/poc1-live-verification-2026-12-11.md) switched fields at the player's current coordinate near Hernand Village (`−10626.70, 619.02, −3823.02`) and returned to `MainField`. It supplies no Abyss entry evidence. [PoC 2](../reports/poc2-live-verification-2026-12-12.md#2-stage-results) demonstrated a smaller fight, scoped hostility, a whole-run abort and ground loot. Keep [boss auditions](BOSS_PLAYTEST.md) and [single-boss missions](https://github.com/alkimiya-works/celestial-path/issues/41) separate.
- **Historical controls.** The December 13 addenda in `reports/density-test-build-2026-12-13.md` at local engine snapshot `ea355c859d0d71e33777934f9dab3c8c43c57427` record two `0.4.0-dev.2` completions in `RoguelikeField`. Both used 24 per pack, threshold two, with a peak of 26 living primaries. The 238 control took **328.3 s elapsed** for 238 deaths before the boss, **360.0 s total**. In the 300 control, 294 died and six vanished. The last primary was gone at **514.4 s**, with **535.3 s total** including a boss. A different attempt stalled for 197.2 s at three inaccessible actors. See [#48](https://github.com/alkimiya-works/celestial-path/issues/48) and the [prop crime report](https://github.com/alkimiya-works/celestial-path/issues/47).
- **Current test.** The snapshot's `PLAN.md`, later addenda and `source/CelestialPath.ini` give the owner's configurable `0.4.0-dev.7` profile. Deployment is documented. No live result for this profile or clearance at these sites is claimed. Use [the new reference](https://github.com/alkimiya-works/celestial-path/blob/4ff4631426b5c0d7a7c5ef054f14ee65c076f1a6/design/DENSITY.md) and [placement case](https://github.com/alkimiya-works/celestial-path/issues/37#issuecomment-7657221098).
- **Target at least 300 active seconds.** Measure first exchanges independently from footage without a 300-enemy ceiling. Prior elapsed times, historical time per death and issuance spans supply no active-time estimate or performance approval at 60. Honor valid fast victories. Test changes in a future offer without delaying a clear.

## Entry evidence

The [earlier CDMW survey](https://github.com/alkimiya-works/celestial-path/blob/87b6b29b44c58b1489ccd02972ca8cac3164c42b/design/TILESETS.md#entry-evidence) supplies the 2.06.1 anchors, region associations and level leads. World XYZ uses metres on [shared rootlevel](../RESEARCH.md#21-shared-single-world-rootlevel-structure), Y up. Transcribe the first three little-endian binary32 components to 0.001 m, ties to even. Horizontal measurements use XZ. **No automatic projection**, inferred height, yaw, valid path or certified terrain follows from a table row.

| Site | Source anchor XYZ | Named record and evidence |
| --- | --- | --- |
| Stone Altar | `-4529.298, 660.096, 179.582` | Gate · `abyss_Lv1_0073_back` → `field_cd_0073` |
| Stonemire | `-4796.265, 386.867, -4549.359` | Gate · `abyss_Lv1_0075_back` → `field_dem_0075` |
| Sunrise | `-10659.197, 630.059, -4827.026` | Faction spawn · `stageinfo` / `LevelSequencerSpawn_Faction_m11_m05_12` / `_sequencerDesc._spawnPosition` |
| Icemoor | `-11962.764, 998.534, -3177.135` | Gate · `abyss_Lv1_0099_back` → `field_her_0099` |
| Red Mountain | `-4968.085, 661.967, -1237.539` | Teleport · `levelinfo` / `GameLevel_CastleGrant_Node_Crim_RedMountainFort` / `_teleportTransform` |
| Abyss 0089 | `-12263.437, 2054.222, -3175.810` | Gate · `field_kwe_0089` → `abyss_lv2_0089_back` |
| Abyss 0009 | `-9363.067, 2000.829, -2940.908` | Gate · `field_her_0009` → `abyss_lv2_0009_back` |

- **Gate** means the exact `gimmickgateconnection` name on the left resolves through `_destGateInfo` to the right-hand `gimmickgateinfo` name. Read its `_position` as a reference only. The destination row's `_fieldInfo` resolves to `MainField`. The arrow matters even for names ending in `_back`. Never activate the source gate or assume its receiving pad places a player on the floor.
- **Sunrise** has `_fieldInfo` resolving to `MainField`. This sequencer position is for a faction. No player destination established. Request a grounded player XYZ and orientation at the open side of this camp, the displayed region and a return landmark before trying that transform. Never start a stage or faction schedule. **Red Mountain** uses the first three floats of the 40-byte teleport transform. The level row supplies no field selector. The nearby node references `MainField`. Do not run a castle grant.
- **Alternatives screened out.** A region name, faction marker or revive point alone cannot establish an entry. In particular `BossRushEntranceRevivePoint` is an [entrance revival reference](../RESEARCH.md#32-garden-of-trials-secondary-hub--dlc_01), with no evidence here of an arena floor. Keep the Library and Garden as hubs.

### Region checks and overrides

B = base `0008/0.pamt`. D = `dlc/dlc_01/0008/0.pamt`, table suffix `.dlc_01`. BD means a named row exists in both. Source columns below are independent. The final two numbers are horizontal separation and signed anchor Y minus node Y, computed before rounding and shown to 0.1 m.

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
| `stageinfo` · `levelinfo` | 53,313 · 333 / 13,561 · 347 | Sunrise spawn only in B. Red Mountain transform components agree in BD. |
| `regioninfo` · `factionnode` | 1,014 · 1,120 / 603 · 761 | Shared node positions agree. Marker coverage above does not imply runtime precedence. |
| `questinfo` · `characterinfo` | 1,173 · 7,315 / 959 · 7,595 | Four quest warnings below and the seven actor names resolve in BD. [Boss screening and override limits](BOSS_CANDIDATES.md#screening-and-exclusions) still apply. |

Zero refused rows in decoded tables. Recheck both active configurations separately. A missing DLC row does not prove a base asset is selected at runtime. For **level evidence**, CDMW lists 24,317 / 11,334 `.palevel` paths under `leveldata/bin__/rootlevel/` in `0015/0.pamt` / `dlc/dlc_01/0015/0.pamt`. The cards give exact stems in that directory. A path suggests a dependency to test. No level geometry, phase activation or navmesh was decoded.

### Landing probes

**Five off-gate candidates.** Each offset is a proposed inspection point in world XZ relative to its anchor. Keep the same six-metre probe for comparison, independent of pack spread. No evidence establishes pad extent, a safe direction or walkable ground. The signed axes below are sampling choices. Inspect the opposite direction as a control if safely observable. Reject a pad overlap, a locked approach or any point without independent footing and return evidence. **Never transfer to an offset with the anchor's Y.** Record a complete observed player transform and repeat the entire survey before proposing admission.

| Site | ΔX, ΔZ (m) | Candidate X, Z (m) | What to compare |
| --- | --- | --- | --- |
| Stone Altar | +6, 0 | −4523.298, 179.582 | A sideways start beside the altar against a retreat through the pad. |
| Stonemire | 0, +6 | −4796.265, −4543.359 | A second sight line that avoids a crossing through the gate. |
| Icemoor | −6, 0 | −11968.764, −3177.135 | Room to turn on an exterior apron without relying on an opening event. |
| Abyss 0089 | 0, −6 | −12263.437, −3181.810 | A self-contained turn clear of the receiving point and any bridge. |
| Abyss 0009 | +6, 0 | −9357.067, −2940.908 | A retreat on the same level, independent of a story platform. |

**Sunrise** needs an independently observed position, facing and region. **Red Mountain** retains the original rotation components in stored order `[0.0, 0.9404116272926331, 0.0, 0.3400382399559021]` and scale `[1, 1, 1]`. The earlier read-only CDMW `0.12.0-alpha.8` recheck of `levelinfo` decoded 333 base and 347 DLC rows, zero refused. The ten floats matched between copies. Preserve the raw orientation without deriving a player facing. This revision reuses the recorded values without archive access.

## Ordinary runs

[Objective v5](https://github.com/alkimiya-works/celestial-path/blob/4ff4631426b5c0d7a7c5ef054f14ee65c076f1a6/design/data/objectives.json) gives each route **320 original primary slots in eight packs of 40**. Each chapter has two packs. Each pack has ten groups of four. Each row is a held proposal with its own route and resolved roster hashes.

| Route | Minimum required deaths | Selective departure owners | Maximum withdrawals | Pending at full proof, pack 8 alone / with 20 earlier |
| --- | --- | --- | ---: | --- |
| Purge | 320 bandits | None | 0 | 0 / inapplicable |
| Crossroads | 320 bandits | None | 0 | 0 / inapplicable |
| Hunt | 72 leaders + 184 couriers | 43 groups with escorts | 64 | 9 / 29 |
| Dispatch | 76 leaders + 204 couriers | 30 groups with escorts | 40 | 9 / 29 |
| Twisted Alliance | 192 bandits + one side per pact (64) | 7 pack pacts | 64 | 6 / 26 |
| Broken Ranks | 240 bandits + one side per pact (40) | 5 pack pacts | 40 | 6 / 26 |

**Full proof can precede the last departure.** Purge keeps every earlier survivor required. Hunt releases only the escorts of that group's defeated leader. Couriers remain required. In each pact pack, defeat all Hernand soldiers or all bola raiders across that pack's pact groups. Never combine partial sides across packs. At 3/6 each keep fighting, at 6/6 and 3/6 confirm three exits, and with simultaneous 6/6 on both sides retire none. Keep the separate sweeps. Verify both sides fight the player together without infighting or crime.

**Marked groups.** `ink.3` excludes pack 1. Seed 17 selects six groups across Opening, Pressure, Turn and Final approach with quotas 1/1/2/2, including pack 8. Compare unmarked and formation controls separately from Rush and Chorus. Test an open lane against a faster approach and drawing a member away to break a link. Require readable cues before damage, effect support and cleanup under [#40](https://github.com/alkimiya-works/celestial-path/issues/40). No approved effect, extra actor or assumed time. All new rates and mechanics remain proposals.

### Pack admission

1. Reserve **96 free tracker entries** out of 1024 before each full pack, two per primary plus 16 reserve. At 95 hold. Track allocations cumulatively, including replacements. Never silently shorten the plan.
2. Pace requests 150 ms apart. The first to last nominal span is 39 intervals or 5.85 s. Require at least **2000 ms since the last prior request**. Eight packs without extra delays span 60.8 s. The ten-pack, 400-slot stress control spans 76.5 s and has no card or reward.
3. For every later pack **including pack 8**, count all earlier living primaries across packs, including unconfirmed withdrawals, plus queued replacements. At 19 + 1 or 20 + 0 the count passes. At 20 + 1 it waits. A queue alone can hold a pack for low FPS. Apply the hold at a positive sample below 15 while occupied. Zero means no sample. Keep companions, bodies and pending binds separate. Up to **60 living primaries** can overlap.
4. Require resolved binding, safe control and [clearance](#layout-screen) independently. The [guard](#withdrawal-and-replacement) can act before the final pack. Keep all earlier goals until resolved. Test with **`[Density] Boss=0`** overriding the default of 1, **disable payouts separately** and verify both. Keep the `[Combat]` 900 s and `[Density]` 1800 s controls separate. Proposed tier trials use 1200/1500/1500/1800/1800 elapsed seconds from run start under [#17](https://github.com/alkimiya-works/celestial-path/issues/17). No production limit has been selected.

## Layout screen

Use [tier and modifier v4](https://github.com/alkimiya-works/celestial-path/blob/a715170cda0c68c0053b6a02f31088ee01f5ccd9/design/TIERS.md). R is the distance to the pack centre, S the radius of the member ring. Default to 16/10 m. Apply the tier's prefix and suffix quotas once. From 20 candidate tuples exclude Receding with Close Ranks, require R in 13–19, S in 9–12, R−S ≥ 4, R+S ≤ 30 and `2S sin(π/40) ≥ 1.4` metres. Use the exact `(tier, R, S)` risk lists. Dynamic occupancy checks are compulsory. The three legal standard layouts IV 17/11, IV 17/12 and V 18/11 lack a matching site card. Do not downgrade the higher cards.

**Fixed-pose test.** For one-based pack p and member j, use one direction per pack, `a = heading + 60° × ((p−1) mod 6)` and `b = a + 9° × (j−1)`. In XZ add `R × (sin a, cos a) + S × (sin b, cos b)` to the origin. Compare all 1,600 pairs between packs 1 and 2 per layout. The last column counts point pairs below the proposed 1.4 m screen. No measured hitbox, height or floor follows.

| Tier | R/S | Risk | Closest members 1 / 2 | Gap (m) | Below 1.4 m |
| --- | --- | --- | --- | ---: | ---: |
| 1 | 16/10 | standard | 10/32 | 0.4571 | 8 |
| 2 | 15/10 | standard | 19/23 | 0.1371 | 4 |
| 2 | 18/10 | standard | 17/25 | 0.2709 | 5 |
| 3 | 16/9 | standard | 11/31 | 0.4115 | 9 |
| 3 | 16/11 | standard | 19/23 | 0.3492 | 5 |
| 4 | 14/9 | higher | 10/32 | 0.0114 | 5 |
| 4 | 17/11 | standard | 10/32 | 0.0972 | 2 |
| 4 | 17/12 | standard | 19/23 | 0.8355 | 2 |
| 5 | 13/9 | higher | 19/23 | 0.3766 | 7 |
| 5 | 18/11 | standard | 18/24 | 0.4508 | 3 |
| 5 | 18/12 | higher | 19/23 | 0.1645 | 2 |
| 5 | 19/11 | higher | 11/31 | 0.0526 | 3 |

At 16/10, the nearest and farthest members are 6 and 26 m from the player. One 0.2 m translation against the chord reduces adjacent spacing from 1.569 to 1.369 m. Even standing still, **pack 1 member 10** (group 3 slot 2) can be just **0.457 m** from **pack 2 member 32** (group 8 slot 4). At Red Mountain the same pair is about **0.0114 m** apart. A stalled exit still occupies that position. So could a reservation. All 40 matching slots in packs 1 and 7 coincide with unchanged pose. A −60° turn can align the next first member with a prior survivor on all 168 transitions.

### Opening retreat and survey radius

Keep the estimated playable radius **Q** from the eventual settled landing. At a centred opening, reserve 4 m beyond the farthest point. The signed margin is `Q − (R + S + outward drift + 4)`. A negative value flags insufficient estimated space even before checking obstacles. The inspection radius **W** separately covers a pack starting at Q, up to 4 m movement, another 4 m pursuit and a replacement probe at 20 m plus 2 m uncertainty. Use `ceil(Q + 8 + max(largest R+S, 22))`. Inspect only verified ground. Neither the player nor survivors are constrained to the synthetic traces.

| Site in test order | R/S by zero-based index | Q | Margin at rest | Margin after 4 m | Reach from Q incl. drift and pursuit | W |
| --- | --- | ---: | --- | --- | --- | ---: |
| Stone Altar | 16/10 | 28 | -2 | -6 | 62 | 62 |
| Stonemire | 16/10 | 29 | -1 | -5 | 63 | 63 |
| Sunrise | 15/10, 18/10 | 31 | 2, -1 | -2, -5 | 64, 67 | 67 |
| Icemoor | 16/9, 16/11 | 30 | 1, -1 | -3, -5 | 63, 65 | 65 |
| Red Mountain | 14/9 | 27 | 0 | -4 | 58 | 58 |
| Abyss 0089 | 15/10, 18/10 | 31 | 2, -1 | -2, -5 | 64, 67 | 67 |
| Abyss 0009 | 13/9, 18/12, 19/11 | 34 | 8, 0, 0 | 4, -4, -4 | 64, 72, 72 | 72 |

The previous W estimates fell short by 4, 4, 6, 5, 1, 6 and 4 m in table order. At **0 / 1 / 2 / 3 / 4 m** outward drift, **7 / 4 / 3 / 1 / 1** of the twelve site pairs retain the proposed retreat. The only 4 m survivor is Abyss 0009 at 13/9, still held before arrival. At Stone Altar an 8 m sprint at Q could reach 66 m including pursuit, beyond W. Recheck actual paths continuously.

**Both free starts fail at rest.** Stone Altar and Stonemire leave [2 and 3 m at rest](https://github.com/alkimiya-works/celestial-path/issues/35#issuecomment-7657986160), respectively. After 4 m outward movement their projected edges exceed Q by 2 and 1 m. The table subtracts the additional 4 m retreat allowance in both columns. After [entry safeguards](#maintainer-protocol), measure clear connected floor and usable retreat out to **30 m stationary and 34 m with 4 m movement** at each. Keep players free to move and measure the paths they take. Only propose Q34 on evidence and then repeat the entire W68 survey. Keep current Q and the clearance threshold until then. See [the progression impact](#availability-and-rewards).

### Which movement changes spacing?

For each of 24 site/route/layout schedules, replay all eight packs (192 packs, 7,680 original slots before editions). Test two constructed movement traces starting at Q/2 and Q, advancing 4 m along +Z while turning 90° and 180° respectively in 39 equal increments. At each request hold or update the placement origin and heading independently. The player always moves. Previously issued points stay fixed.

- Test an empty opening and 0, 1, 19 and 20 earlier occupants on every later pack. For one, keep member 10 from the previous pack or the repeated sector six packs earlier when available. For 19 or 20, take members 1 through N in order, cycling backwards over prior packs from the latest. Put earlier points at the starting pose. In the 20 case reserve the final position for a queued replacement. A separate 20 + 1 case blocks before placement.
- Each row has 1,392 traces. Count a trace once if an incoming point falls below 1.4 m from another incoming point or an earlier occupant or reservation. Ignore distances between two old points. The player column separately checks for any request closer than 4 m to the moving player. Categories overlap. Continue hypothetical traces past a veto only to screen all requests.

| Origin | Heading | 0 earlier / 384 | 1 / 336 | 19 / 336 | 20 / 336 | Any pair / 1392 | Player / 1392 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Current | Current | 380 | 334 | 336 | 336 | 1386 | 0 |
| Current | Initial | 96 | 204 | 320 | 320 | 940 | 0 |
| Initial | Current | 384 | 336 | 336 | 336 | 1392 | 178 |
| Initial | Initial | 0 | 256 | 292 | 292 | 840 | 208 |

Fixing both keeps the incoming formation spaced, yet all **840** remaining conflicts involve older occupants. A moving player can also enter the frozen formation. These examples measure possible failure modes only. They establish neither live frequency nor support for a fixed pose.

**Hold at every request** unless pose, pending placements, older opponents, props, camera, connected floor, sight lines, escape and revival space are safe. Record the first rejected pack/group/slot, pose, obstruction and last safe state. Cancel unsafe work, account for earlier actors, preserve Abort and require explicit reconciliation. Never project across a wall, recenter, drop a goal or turn rejection into a seal.

## Field cards

Only the maintainer runs the [protocol](#maintainer-protocol). Each card starts with empty entry, a walk through Q and inspection toward W on verified ground only. Follow with one pack and a living abort to the saved departure. Test both variants and headings separately. Every route below is hypothetical.

### The First Gap

*White Crow needs one lane left open beside the altar.* Both quest tables contain `Quest_Node_Crim_DesolateStoneAltar_Ogre_Boss`. Require a level circuit independent of its event.

- [ ] **Stone Altar · field.** Check collision, water and both rear diagonals. Compare clearing the `fork` group and backing out against turning toward the next approach while twenty remain. In Crossroads, cut across pack 4 to compare its eight bola carriers. Abort behind the altar and verify return. Reject an ogre lock or a stationary sweep that erases the choice.

### Names in the Mire

*Every fallen leader opens a gap. Which one puts the couriers in reach?* Find two dry lines of approach in the ruins. Water and cover remain unconfirmed.

- [ ] **Stonemire · ruins.** Verify the region despite the gate prefix. Walk both diagonals and check stairs and broken crossings. Take the first guarded dagger up close, then sidestep on replay to reveal a courier. Compare Dispatch's exposed leaders. At pack 8 groups 1, 5 and 10 check up to nine escorts leave under the right owners. Abort out of sight and verify return. Reject through-wall hits or a stranded escort.

### Borrowed Colors

*White Crow asks how many soldiers you can spare.* Nine base `LevelSequencerSpawn_Faction_` samples within 25 m in 3D span Y 630.00–630.28. They leave the ground between samples unknown. Check `levelsequencerspawn_faction_m11_m05` and both copies of `Quest_Node_Her_SunrisePlainBanditCamp_I_Reoccupation`.

- [ ] **Sunrise · field.** Require the player transform first. Inspect camp phases, ditches, fences and props. Start with the bandit sweep, then identify both sides in pack two before choosing an approach. Alternate which side to spare. Compare the straight sweeps in packs 4 and 6 of Broken Ranks. Abort during withdrawal and check camp state on return. Reject a hidden side, crime or phase-dependent exit.

### The Empty Watch

*One bandit beyond the fallen watch can keep the Wound open.* Seek a broad exterior apron. Both copies of `Quest_Node_Her_IcemoorCastleRuins_Block` and base `quest_node_her_icemoorcastleruins_block` flag a possible barrier.

- [ ] **Icemoor · ruins.** Inspect gates, bridge gaps, water and ledges. Chase the widest silhouette or let it close while keeping the next sector visible. Change diagonals for Crossroads. Compare tighter and wider groups, then abort with the last bandit alive and verify return. Reject a locked crossing, a reproducible plunge or repeated searches for a lost target.

### The Wrong Standard

*Three captains rally in the final approach. Which guard blocks the retreat?* Check both copies of `Quest_Node_Crim_RedMountainFort_Reoccupation`. Base includes `castlegrant_node_crim_redmountainfort_0001_phase00_00` and `reblockading_node_crim_redmountainfort`. DLC adds `castlegrant_node_crim_redmountainfort_0001_phase05_00` and `gate_redmountainfort_0001_phase00_00`. Three nearby base faction samples span Y 662.08–662.30.

- [ ] **Red Mountain · stronghold.** Compare phases and active content in one open yard. Test rooms, gates, upper floors and camera traps. Clear one guarded flank or slip across to the couriers. Compare Dispatch at the same higher-risk spacing. Abort beside a closed door and verify return. Reject an unreachable room, a required gate transition or a prop-damage notice.

### The Short Way Back

*Break the pact without chasing the spared side across the void.* Base `abyssisland_0089_phase00_00` and `abyssbridge_0089_phase00_00` suggest a bridge check.

- [ ] **Abyss 0089 · held before transfer.** After [arrival safeguards](#maintainer-protocol), verify one continuous floor and the 15.8 m height discrepancy. Pivot inward or circle a flank on safe ground. Spare alternating sides and compare the sweep in pack 6 of Broken Ranks. Abort on the turn and verify return. Reject a bridge-only chase or repeatable rim shortcut.

### The Last Landing

*Alustin warns that chasing the last bandit may cost the retreat.* Base `abyssisland_0009_phase00_00`, `abyssbridge_0009_phase00_00` and `abyssisland_story_0009_phase01_00` raise bridge and phase risks.

- [ ] **Abyss 0009 · held before transfer.** Verify the 50.2 m height discrepancy and widest circuit last. Compare intercepting the close layout with drawing the two distant layouts inward. Reverse during pack 4 in Crossroads. Abort at the widest safe turn and verify return. Reject a blind landing, mandatory story platform or repeated loss of pursuit.

## Availability and rewards

All combinations are **held**, even where a column shows no dependency. Each row covers two mutually exclusive editions. The [reward cards](https://github.com/alkimiya-works/celestial-path/blob/749801194ce28414e628f72652a84cdc42ce84e4/design/data/rewards.json) use revision `overlap.2`. Odds apply to either material quantity 1/2/3 or one socket item of rank I/II/III. Higher risk is already priced in. M denotes material, S denotes socket. Loss columns isolate each missing dependency under otherwise hypothetical approvals.

| Site | Tier · route | Material | Socket | Odds (%) | Without #29 | Without Component |
| --- | --- | --- | --- | --- | --- | --- |
| Stone Altar | I · Purge | Scale | Destruction | 93/6/1 | — | — |
| Stone Altar | I · Crossroads | Scale | Destruction | 93/6/1 | — | — |
| Stonemire | I · Hunt | Component | Insight | 88/10/2 | M + S | M |
| Stonemire | I · Dispatch | Component | Insight | 88/10/2 | M + S | M |
| Sunrise | II · Twisted Alliance | Component | Destruction | 79/18/3 | M + S | M |
| Sunrise | II · Broken Ranks | Component | Destruction | 79/18/3 | M + S | M |
| Icemoor | III · Purge | Scale | Destruction | 79/18/3 | — | — |
| Icemoor | III · Crossroads | Scale | Destruction | 79/18/3 | — | — |
| Red Mountain | IV higher · Hunt | Component | Insight | 59/33/8 | M + S | M |
| Red Mountain | IV higher · Dispatch | Component | Insight | 59/33/8 | M + S | M |
| Abyss 0089 | II · Twisted Alliance | Component | Insight | 79/18/3 | M + S | M |
| Abyss 0089 | II · Broken Ranks | Component | Insight | 79/18/3 | M + S | M |
| Abyss 0009 | V higher · Purge | Scale | Destruction | 57/35/8 | — | — |
| Abyss 0009 | V higher · Crossroads | Scale | Destruction | 57/35/8 | — | — |

- **Withdrawal loss.** Stonemire and Red Mountain each need Hunt and Dispatch. Sunrise and Abyss 0089 each need Twisted Alliance and Broken Ranks. Across one run of each route at each site in one edition, withdrawal maxima sum to `4 × (64 + 40) = 416`. Counting each permitted layout separately gives 624. These are scenario totals, never simultaneous actors.
- **Electrical Component** means `Item_gimmick_attach_mechanical_powerplant_0001` on exactly those four sites. A component hold removes only their material editions. Lose 16 of 28 choices without #29, 8 without the item and **16 with both** because all eight overlap. At layout level the same counts are 24, 12 and 24 of 48. Repeat independently for base and active DLC. A site-specific failure removes its own affected cards only.
- **Both roots held.** With the [current retreat estimates](#opening-retreat-and-survey-radius), even the free I choices at Stone Altar and Stonemire are unavailable. A new profile cannot start. A player who spent the last ticket and has no usable lower opening cannot recover through free I. Show the reason, preserve prior progress and keep the cost blocked. No substitute, automatic ticket or refund.
- **After separate site approvals under [#35](https://github.com/alkimiya-works/celestial-path/issues/35).** Without #29, Stone Altar remains a hypothetical root but neither II is reachable in either edition. The material path also stops there without Component. If withdrawals work, independently approved Sunrise Destruction or 0089 Insight can reopen II, then Icemoor reaches III. IV also needs Red Mountain Insight to reach V while Component is held. Never switch a saved choice. Preserve earlier seals. Changing the variant alone repairs neither dependency.

### Profile handoff

For [Atlas](https://github.com/alkimiya-works/celestial-path/pull/45), replace the v3 site reference. At [the reviewed Atlas head](https://github.com/alkimiya-works/celestial-path/blob/8c9089e8bacd05d9d9f446f1f2c754f34335791b/analysis/design/check_atlas.py), the pacing target coexists with obsolete `preferred_faced` and `overlap.1` checks. Read `tilesets.schema_version=4`. In `admission` expect objective v5, tier and modifier v4, reward v4 `overlap.2`, `contact_ceiling=null` and an empty allowlist. Keep `survey.floor_clearance` and `survey.safe_return` on hold. Treat `anchor` and `landing.probe_xz_offset_m` as evidence only. Require a proven `landing.confirmed_transform` and `first_arrival` approval. Each `trial.schedules[]` retains `variant`, `site_approval=hold` and both `reward_proof` entries null.

**Selection contract.** Join `(site, objective, variant, edition)` to the [risk-matched pairs](#opening-retreat-and-survey-radius). Freeze `ordered_pairs = trial.radius_spread_m` sorted numerically after tier and risk filtering, with equal candidate weights. Bind zero-based `layout_index` to **both** `radius_m` and `spread_m`. Require the same ordered list, index, pair, `route_sha256`, `resolved_sha256` and exact [reward](#availability-and-rewards) at load and before debit. The older Atlas `layout.ticket` denotes the draw index, distinct from a consumable entry ticket. A valid alternative index and pair together still cannot replace the frozen choice. Sunrise 15/10 and 18/10 demonstrate this with identical odds. The offline checker rejects 48 ordered same-risk substitutions. With no approvals the actual draw pool remains empty.

**Counts.** Seven sites × two schedules × two editions give 28 logical choices. The 24 site/route/layout combinations split into 16 standard and eight higher before editions, or 48 choices with editions. Never add rolls for layout count. Keep [#20](https://github.com/alkimiya-works/celestial-path/issues/20) and [#42](https://github.com/alkimiya-works/celestial-path/issues/42) responsible for durable state.

1. Store tickets, points, Star Remnants, progression, builds, choices and history only under `%LOCALAPPDATA%\CelestialPath\`. No campaign save changes. Freeze the site revision, build, content, phase, field, verified transform, boundary, both objective v5 hashes, resolved roster, ordered marks and seed, affixes, risk, costs, clocks, aid, family, outcomes, delivery and approvals. Recheck at load and before opening under [#36](https://github.com/alkimiya-works/celestial-path/issues/36). Reject stale or unsupported inputs before travel or spend.
2. Basic I is free. A valid new II–V opening consumes one ticket once. Confirm any optional investment separately. After failure or abandonment, keep the spend and earn a replacement through an eligible lower tier down to free I. Never reroll or recharge on revival. Deduplicate by ordinary kind and run (profile lineage plus ID). Keep earned Star Remnants through failure and abandonment. Leave ordinary drops unchanged. No withdrawal earnings. Reserve the sealing bonus for success.
3. **Rift sealed** requires every pack bound, all goals resolved, every primary confirmed dead or departed, dependents accounted for and zero pending requests or replacement debt. Zero boss requests. Commit one result and at most one vanilla delivery intent. [#19](https://github.com/alkimiya-works/celestial-path/issues/19) leaves inventory versus ground open. The [owner's CP-Q16 note](https://github.com/alkimiya-works/celestial-path/blob/0e5d1361943bb78ec2cd3e00e45e9f8ea75c8873/PLAN.md#6-open-questions) reports hard-to-see or floating drops. Ground is a test path only. Never promise fallback, dispatch both ways or retry an ambiguous receipt. Reconcile under [#33](https://github.com/alkimiya-works/celestial-path/issues/33).

## Maintainer protocol

**Maintainer only.** Require approval, a [full backup and dedicated test slot](../AGENTS.md#core-engineering-rules), cloud-sync precautions, diagnostics and safe return. Disable auto-start, grants and real progression. Record build, field, content, phase, loadout, camera, difficulty and original `MainField` departure transform. No quest, faction, campaign or gate changes. Repeat each qualified configuration independently.

1. **Before control.** Replay [#22 arrival and return](https://github.com/alkimiya-works/celestial-path/issues/22#issuecomment-7656840576) offline first. Separate transfer request, observed arrival and grounded control. Simulate late floor load, a fall before control, abort during transfer, delayed arrival after abort and failed return. Suppress the first pack. An entry fault costs no aid and records no combat defeat. Preserve the opening record for reconciliation, with no repeat debit, automatic ticket or completion grant. Stop on unverified return. **Both Abyss sites stay closed even to first arrival until safe recovery is demonstrated.**
2. **Empty walk.** Advance in order Stone Altar → Stonemire → Sunrise → Icemoor → Red Mountain → Abyss 0089 → Abyss 0009. With a safe entry candidate verify settled XYZ and yaw, region, movement, menu and return. With gameplay triggers disabled check gates, bridges, locked phases, props, water, cliffs, navmesh gaps and exits on eight bearings in both directions. Walk Q and inspect W only where safe. Hold unseen sectors. A changed transform requires a new screen.
3. **Combat ladder.** After [actor screening](https://github.com/alkimiya-works/celestial-path/issues/18), [placement proof](https://github.com/alkimiya-works/celestial-path/issues/37#issuecomment-7657221098) and [site measurements](#opening-retreat-and-survey-radius), probe one suitable actor, then 40 and a living abort. Compare two packs with 0/1/19/20 earlier occupants and prove 21 waits. Log 19+1 versus 20+1, 95/96 free tracks, 1999/2000 ms and 0/14/15 fps. Record per-request pose and actual positions. Veto both 10/32 conflicts and sector reuse in packs 1 and 7. Never force a collision. Mix delayed exits and queued replacements across several packs. Advance to eight only after safe turnover, then ten separately as stress if safe. No interim seals. Compare stationary burst, fastest repeat, ordinary and slow routes per layout and edition. Stop on a hazard or missing diagnostic.
4. **Failure and exit.** Test abort during bind and withdrawal, exhausted aid, elapsed timeout, boundary warning/re-entry, declared failure and technical interruption. Resolve stops before same-update progress. Cancel queued work. Account for late bindings, owned companions and bodies. Check HUD and hostility reset, original position and facing, controls, NPCs, merchant, soldiers, crime, quest state, clean reload and next entry. Under [#47](https://github.com/alkimiya-works/celestial-path/issues/47), isolate destructible props until scoped protection is proven. Verify no instance notice or carried bounty and unchanged campaign behavior. A missing notice alone cannot prove save safety.

### Withdrawal and replacement

[Selective withdrawal](https://github.com/alkimiya-works/celestial-path/issues/29#issuecomment-7656840108) retires a resolved survivor. [Replacement](https://github.com/alkimiya-works/celestial-path/issues/48) preserves the original goal. Test both under the new 40/20 profile, including before the last pack. Retain the original threat and progress through a replacement. The thresholds below are configurable test settings.

- Reproduce a reachable indoor fight, a blocked room, vertical separation, moving pursuit, a waiting crowd and a 30 s pause in the Atlas, inventory and other menus. Check long hitches. Pauses should add no stall evidence. Compare 5 s settling, 20 s without progress and 8 s when over 4 m vertically displaced. A reachable indoor path remains eligible. Measure actual positions against both a prior player point 6–20 m away and the 5 m fallback ring. Neither proves reachability. Reject unsafe placements.
- Keep the run, pack, group, slot, goal, affiliation, marks and owner across a change of actor generation. Retire the old instance and account for dependents. Count one queued reservation in the earlier budget in place of a retired primary. Never spawn the replacement before old departure proof. A reservation can pass the pack count gate. An unresolved bind or unsafe location still blocks issuance, and an outstanding reservation always blocks settlement. Refusal, exhaustion or disappearance leaves a required goal unresolved under [#24](https://github.com/alkimiya-works/celestial-path/issues/24). Show **Encounter unresolved**, preserve Abort and return safely. Never credit guard removal.
- Replace a Hunt leader between two mixed groups. Only a real confirmed death releases its own surviving escorts. Break a pact with another pack alive. Cancel any queued replacement of a spared slot and verify it stays gone. Require per-owner departure proof. Under [#21](https://github.com/alkimiya-works/celestial-path/issues/21) apply confirmed designated deaths once regardless of killer, including a real fall before removal. Batch deaths and finish binding that pack before withdrawing survivors. Record player kills separately. Duplicate leaves, cleanup and stale generations give no credit or extra settlement.
- At full proof in pack 8, delay all nine eligible escorts or six spared pact members. Repeat with 20 earlier unconfirmed exits across packs for **29 or 26 outstanding**. Separately hold a spared replacement reservation until lawful cancellation. Delay one remaining exit, then one dependent, a bind and a safe revival in turn. None may seal. After cleanup, duplicate the final proof and require exactly one settlement. Test a late abort before seal with earned Remnants retained and no sealing bonus.

### Repeat visits and revival

Compare [Crowd, Focus, Guard and Hybrid](https://github.com/alkimiya-works/celestial-path/blob/37bb8f7dcf655d2b1e14f8c9b892157917b3cae5/design/data/progression.json) as held hypotheses. Fix the start, heading, draw and route. At Stone Altar record the lane left open. At Stonemire record when the courier becomes visible. Reverse priorities and compare shortcuts, repeated searches, fatigue and abandoned runs. Do not assume working build effects.

After control, test a fall during binding, withdrawal and final proof. With aid left, Alustin and White Crow would revive the player near that fight in the same run. Require verified footing, a route back, no immediate hazard and no shortcut. Block new packs and defer the seal until recovery. Preserve opponents, marks, deaths, earnings, pending departures and one settlement identity. Stop for reconciliation if no safe point exists. Test `RoguelikeField` and the instant-revive restriction in `BossRushField` independently under [#22](https://github.com/alkimiya-works/celestial-path/issues/22#issuecomment-7654530184). Only the former is proposed here. Aid limits and recovery support remain open.

## Reproduce

Run from the checkout root with standard-library Python 3.14. The [survey](../analysis/design/survey_tilesets.py) reads the local site draft and each present upstream draft under `design/data/`. Only absent upstream files use [review fixtures](../analysis/design/fixtures/pr34/README.md). Each source prints **CHECKOUT** or **FIXTURE pr34**. No Git history, network, game files or profile required.

```powershell
python -IB -X utf8 analysis/design/survey_tilesets.py
python -IB -X utf8 analysis/design/survey_tilesets.py --negative
```

For integrated review add `--data-dir PATH` pointing to a directory containing all five current upstream JSON files. Missing, malformed or incompatible inputs fail. The local tileset file is always required.

### Import observations

Run `python -IB -X utf8 analysis/design/survey_tilesets.py --observations trial.json` with one manually annotated seed-17 effect trial. Add `edition` (`material` or `socket`) to the [tier annotation](https://github.com/alkimiya-works/celestial-path/blob/a715170cda0c68c0053b6a02f31088ee01f5ccd9/analysis/design/check_tiers.py). Keep `site`, `tier`, `risk`, `radius_m`, `spread_m` and a nested `observation` with these fields.

| Fields | Required evidence |
| --- | --- |
| `run`, `build`, `footage`, `route_sha256`, `resolved_sha256` | Unique run label, comparison build, timecoded footage reference and both reviewed hashes. |
| `elapsed_ms`, `active_ms` | Positive elapsed milliseconds from control to resolution and ordered disjoint integer `[start, end)` windows. Count combat and purposeful movement once. Exclude menus, idle, stalls, loading, recovery, cleanup, dispatch and return. |
| `exchanges` | One `[time_ms, pack, group, slot, generation]` per first live exchange. Use one-based identity values. Count a reachable approach, attack or player engagement while alive, once per original slot across replacements. |

Use **footage only** for contacts. A bind, kill, withdrawal, companion or harness counter alone supplies none. Manually correlate timestamps and generations with the logs. Record peak primaries, pending requests, companions, bodies, refusals, FPS and pump stalls separately. Missing evidence stays unknown. The footage envelope keeps the tier fields plus edition. The survey derives the index, reward revision and family from that pair and both plan hashes. It checks structure and totals only. A footage annotation cannot authenticate a saved choice. No write-back, live approval or automatic penalty for a fast clear.
