# Seven sites for Starpaths

**Design review · 2026-12-13 · All seven sites held from first arrival.** The [site draft](data/tilesets.json) contains no approved player transform. Test Stone Altar first. [Entry evidence](#entry-evidence) tells the maintainer where to investigate. [Field cards](#field-cards) give each Starpath a different choice. [The route matrix](#availability-and-rewards) shows which choices disappear together.

> **The First Gap · I · Purge**<br>
> Desolate Stone Altar, Pywel<br>
> Clear a lane through the first band. When White Crow signals the next approach, finish the two stragglers or turn to meet the newcomers.<br>
> **Open Starpath** unavailable · Landing unverified

After Umbra, Alustin and White Crow ask you to seal each Wound of the Firmament. Use the Celestial Astrolabe to open the Celestial Atlas. Choose an unlocked star and review its Starpath before committing. Show unlock links and choices on **one star chart**. Pywel and Abyss appear as setting text in the selected preview only. Keep coordinates, gate names and the survey below out of player navigation. No pins, waypoints or travel cues.

Keep the [working Atlas overlay](../reports/poc1-5-live-verification-2026-12-12.md) while native flows remain unverified. Propose the same chart in a native tab and a matching Constellation page for the overlay. The native Skills goal is **Kliff → Damiane → Oongka → Constellation**. Preserve vanilla points and graphs. No additional skill graph or third-party dependency. Test both native surfaces with overlay rendering off under [#44](https://github.com/alkimiya-works/celestial-path/issues/44#issuecomment-7656268262). Focus, preview and Back must leave offers, travel and balances untouched.

## What the evidence covers

- [PoC 1](../reports/poc1-live-verification-2026-12-11.md) switched fields at the player's current coordinate near Hernand Village (`−10626.70, 619.02, −3823.02`) and returned to `MainField`. It supplies no Abyss entry evidence. [PoC 2](../reports/poc2-live-verification-2026-12-12.md#2-stage-results) demonstrated a smaller fight, scoped hostility, a whole-run abort and ground loot. Keep [boss auditions](BOSS_PLAYTEST.md) and [single-boss missions](https://github.com/alkimiya-works/celestial-path/issues/41) separate.
- **Hernand control, different build.** The local 2026-12-13 live addendum in `reports/density-test-build-2026-12-13.md` at `142725fb1b2ef20eb2456d02407092a9050174a6` records one `0.4.0-dev.2` density clear in `RoguelikeField`. Run 3 took **328.3 s elapsed for 238 kills** across ten packs, **360.0 s total** including a boss and reward. Peaks were 26 living primaries, 27 companions and 17 bodies, with a minimum of 23 fps. All 298 observed companions left with their parents. Neither selective withdrawal nor 300 actors were tested here.
- **Separate stall.** In run 1, three actors remained alive after 45 kills. Pack three never came. The owner reported closed rooms or underground positions. Abort at 321.8 s ended a 197.2 s stall. A property-damage notice was also reported in the field. The penalty is unknown. See [#48](https://github.com/alkimiya-works/celestial-path/issues/48) and [#47](https://github.com/alkimiya-works/celestial-path/issues/47).
- **Unknown for every proposed route** are active seconds, distinct exchanges, floor, reachability, safe recovery and return. The [design targets](https://github.com/alkimiya-works/celestial-path/issues/13#issuecomment-7651095768) are 300 active seconds and 100–300 actually engaged primaries. The former 1.95 s per death was a historical assumption. Never estimate active time from kill totals, elapsed purge time or nominal request spacing. Honor valid fast clears. Revisit a short route without adding waits, travel, health or a boss.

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

**Five off-gate candidates.** Each offset is a proposed inspection point in world XZ relative to its anchor. Six metres separates the probe from the gate centre by one default member radius. This is a repeatable test distance. No evidence establishes pad extent, a safe direction or walkable ground. The signed axes below are sampling choices. Inspect the opposite direction as a control if safely observable. Reject a pad overlap, a locked approach or any point without independent footing and return evidence. **Never transfer to an offset with the anchor's Y.** Record a complete observed player transform and repeat the entire survey before proposing admission.

| Site | ΔX, ΔZ (m) | Candidate X, Z (m) | What to compare |
| --- | --- | --- | --- |
| Stone Altar | +6, 0 | −4523.298, 179.582 | A sideways start beside the altar against a retreat through the pad. |
| Stonemire | 0, +6 | −4796.265, −4543.359 | A second sight line that avoids a crossing through the gate. |
| Icemoor | −6, 0 | −11968.764, −3177.135 | Room to turn on an exterior apron without relying on an opening event. |
| Abyss 0089 | 0, −6 | −12263.437, −3181.810 | A self-contained turn clear of the receiving point and any bridge. |
| Abyss 0009 | +6, 0 | −9357.067, −2940.908 | A retreat on the same level, independent of a story platform. |

**Sunrise** needs an independently observed position, facing and region. **Red Mountain** retains the original rotation components in stored order `[0.0, 0.9404116272926331, 0.0, 0.3400382399559021]` and scale `[1, 1, 1]`. The narrow read-only CDMW `0.12.0-alpha.8` recheck of `levelinfo` decoded 333 base and 347 DLC rows, zero refused. The ten floats matched between copies. Preserve the raw orientation without deriving a player facing. No other archive survey was repeated.

## Ordinary runs

[Objective v4](https://github.com/alkimiya-works/celestial-path/blob/7a955c8743fe9712c4b546e8f11fbd684457803a/design/data/objectives.json) keeps continuous pack numbers through Opening, Pressure, Turn and Final approach. A pack admits up to 24 primaries from **one direction**. A group is a smaller role or effect unit. These are test volumes. Each normal and alternate route has its own identity.

| Route | Packs | Groups | Required targets at minimum | Selective withdrawal owners | Maximum leaving |
| --- | --- | ---: | --- | --- | ---: |
| Purge | 9 × 24 + 22 | 60 | 238 bandits | None | 0 |
| Crossroads | 10 × 24 + 20 | 65 | 260 bandits | None | 0 |
| Hunt | 12 × 24 + 12 | 75 | 67 leaders + 171 couriers | 50 groups with escorts | 62 |
| Dispatch | 12 × 24 + 12 | 75 | 70 leaders + 192 couriers | 28 groups with escorts | 38 |
| Twisted Alliance | 12 × 24 + 12 | 75 | 176 bandits + one side of each pact (62) | 12 pack pacts | 62 |
| Broken Ranks | 12 × 24 + 12 | 75 | 220 bandits + one side of each pact (40) | 8 pack pacts | 40 |

**Purge** keeps even the earliest survivor required. **Hunt** releases surviving escorts of the defeated dagger's original group only. **Twisted Alliance** joins all pact groups in one pack. Defeat all Hernand soldiers or all bola raiders of that pact. Never pool across packs. At 3/6 each keep fighting, at 6/6 and 3/6 confirm three departures, and at simultaneous 6/6 on both sides retire none. Track four-per-side pacts separately. The two sides fight the player together without infighting or crime.

**Marked groups.** Seed 17 selects six existing groups of four, distributed 1/1/2/2. Compare unmarked and formation controls separately from Rush and Chorus. Test whether an open lane counters a faster approach and whether the player can break a link by drawing a member away. Require readable cues before damage, effect support and cleanup under [#40](https://github.com/alkimiya-works/celestial-path/issues/40). No approved effect, substitution, extra actor or assumed time.

### Pack admission

The [reviewed configuration](https://github.com/alkimiya-works/celestial-path/blob/0e5d1361943bb78ec2cd3e00e45e9f8ea75c8873/source/CelestialPath.ini) and [combat loop](https://github.com/alkimiya-works/celestial-path/blob/0e5d1361943bb78ec2cd3e00e45e9f8ea75c8873/source/combat_loop.c) describe configurable harness defaults. They do not implement these six objectives.

1. Before a pack of `n` require `2n + 16` free tracker entries out of 1024. A full pack needs 64, tails of 22/20/12 need 60/56/40. Budget companions and reserve. Track counts accumulate within a run. An ordinary plan cannot silently shorten on capacity loss.
2. Pace requests at a nominal 150 ms. The full pack spans 23 intervals or 3.45 s from first to last request without stalls. Wait at least 2000 ms after the previous pack's **last request**. No timing assumption about binding or contact follows.
3. Count **all earlier live primaries together**, including pending withdrawals. Two allow admission, three block. With one from each of two older packs, up to 26 primaries can be alive. Count pending binds, companions and bodies separately. Only a positive FPS sample below 15 with live primaries triggers the FPS hold. Zero means no sample. At 15 or with no live primaries this check passes.
4. For ordinary trials also require safe placement, available control, resolved binds and reconciliation of [replacement debt](#withdrawal-and-replacement). Keep unfinished earlier goals through overlap. `[Combat] MaxRunSeconds=900` and `[Density] MaxRunSeconds=1800` are separate. Override the default `[Density] Boss=1` with **`Boss=0`** for ordinary tests. Independently disable rewards and verify suppression. The harness still checks its boss delay and can reach reward handling. Tier elapsed test limits are 1200/1500/1500/1800/1800 s from run start, subject to [#17](https://github.com/alkimiya-works/celestial-path/issues/17). The production limit remains open.

## Layout screen

Use [tier v3 and modifier limits](https://github.com/alkimiya-works/celestial-path/blob/94b89fea701c76689d5a84dab28c9e0ecee43686/design/TIERS.md#spacing-and-overlap). All seven previous spreads fell below 5.5 m. For zero-based pack `p`, take angle `a = 60° × (p mod 6)` from current forward. At each request, rotate with the current facing and translate with the current player. Add `R × (sin a, cos a)` and `S × (sin b, cos b)` in local XZ where `b = a + 15° × j` for zero-based slot `j`. Keep the denominator **24** even on a tail. Twelve slots end at 165°. The 0.5 m actor offset says nothing about entry height.

Start with R/S = 14/6 m. Take the tier's prefix and suffix quotas once per card. Exclude Receding with Close Ranks. Require R within 12.5–18 m, S within 5.5–8 m, R−S ≥ 7 m, R+S ≤ 26 m, member chord `2S sin(π/24) ≥ 1.4 m` and stationary adjacent circle gap `R−2S ≥ 1.5 m`. Higher risk means R ≤ 13 or R+S ≥ 25. Only higher IV and V match their cards. Exclude otherwise legal standard IV `16/6.5`, `16/7` and standard V `17/7.5`. These are proposed screens. No hitbox clearance has been measured.

**How much ground to inspect.** Measure distance `d` from the eventual settled landing to the player at the start of each pack. Q is the proposed playable radius for the player. Allow 4 m of movement during issuance and an additional 4 m for pursuit. For any heading, inspect through `d + 4 + R + S + 4`. Start the next pack anywhere through Q. Keep at least 4 m to retreat beyond the moving opening. Also screen a [#48 replacement](https://github.com/alkimiya-works/celestial-path/issues/48) at up to 20 m with a further 2 m landing-error probe. W rounds `Q + 4 + max(largest R+S, 22) + 4` up to whole metres. These assumptions define a survey extent only. A moving survivor can exceed it. Recheck actual positions, swept paths and attack clearance continuously.

| Site in test order | Card R/S (m) | Moving opening, max R+S+4 | Q | Pack at Q with pursuit, in pair order | W incl. replacement |
| --- | --- | ---: | ---: | --- | ---: |
| Stone Altar | 14/6 | 24 | 28 | 56 | 58 |
| Stonemire | 14/6 | 24 | 29 | 57 | 59 |
| Sunrise | 13.5/6, 16/6 | 26 | 31 | 58.5, 61 | 61 |
| Icemoor | 14/5.5, 14/6.25 | 24.25 | 30 | 57.5, 58.25 | 60 |
| Red Mountain | 13/5.5 | 22.5 | 27 | 53.5 | 57 |
| Abyss 0089 | 13.5/6, 16/6 | 26 | 31 | 58.5, 61 | 61 |
| Abyss 0009 | 12.5/5.5, 18/7.5, 18/8 | 30 | 34 | 60, 67.5, 68 | 68 |

**Counterexamples for [#37](https://github.com/alkimiya-works/celestial-path/issues/37#issuecomment-7656839718).** All are offline. With a default chord of 1.566 m, a 0.2 m step toward the previous slot leaves 1.366 m. A −60° turn between packs can put the next first member on an earlier survivor. Staying still can do the same six packs later. At Stone Altar, drifting 8 m instead of 4 at Q raises 56 to 60 m, beyond W. At the opposite edge a straggler could be 56 + 28 = 84 m away. The [50 m observation](../RESEARCH.md#51-poc-2-combat-loop-anchors-static-2026-12-12-live-verified-in-poc-2-030-poc2) gives no guaranteed pursuit or despawn threshold here.

Across 24 site-layout schedules before editions, the checker replays **282 packs and 6,588 slots**. For each pack it tests a stationary frame and two synthetic traces starting at Q/2 and Q, advancing 4 m along +Z while turning 90° and 180° respectively. Hold earlier occupants fixed at selected points, two from pack one at the first transition and one each from the preceding two packs thereafter. Keep earlier requests fixed for the spacing screen. **548 of 564** moving traces contain at least one pair closer than 1.4 m. This measures constructed conflicts, never their frequency in play. Every one of the 258 transitions also has a forced overlap under the separate −60° test.

### Which movement changes spacing?

Repeat the same 564 traces per row. Change only how the planner would place the current pack. A fixed value uses the player's pose at the first request of that pack. The player can still move and turn. Each trace counts once if any pair falls below 1.4 m.

| Origin used for placement | Heading used for placement | Traces below the spacing threshold |
| --- | --- | ---: |
| Current | Current | 548 |
| Current | Initial | 462 |
| Initial | Current | 552 |
| Initial | Initial | 48 |

**Test a fixed origin and heading together.** All 48 remaining conflicts involve an earlier survivor. The check verifies spacing within the incoming pack and within the surviving pair separately. A frozen formation could preserve an escape lane while the player turns, but an old enemy can occupy that lane or the player can move into it. For [#37](https://github.com/alkimiya-works/celestial-path/issues/37#issuecomment-7656839718), compare both moving and fixed placement with the same player movement and zero, one or two survivors. Record the first obstruction and whether the player can still see and avoid the incoming group. No live support for fixed placement is assumed.

**Hold at every request** unless position, facing, pending placements, older opponents, props, camera, connected ground and escape space are safe. Record the first rejected pack/group/slot, pose, obstruction and last safe state. Cancel unsafe queued work, account for earlier actors, preserve Abort and require explicit reconciliation. Never project across a wall, recenter, drop a goal or turn a rejected placement into a seal.

## Field cards

Only the maintainer runs the [protocol](#maintainer-protocol). Each card starts with empty entry, a walk through Q and inspection toward W on verified ground only. Follow with one pack and a living abort to the saved departure. Test both variants and headings separately. Every route below is hypothetical.

### The First Gap

*White Crow needs one lane left open beside the altar.* Both quest tables contain `Quest_Node_Crim_DesolateStoneAltar_Ogre_Boss`. Require a level circuit independent of its event.

- [ ] **Stone Altar · field.** Check collision, water and both rear diagonals. Compare clearing the `fork` group and backing out against turning toward the next approach with two survivors. In Crossroads, reverse direction at the extra Pressure pack. Abort behind the altar and verify return. Reject an ogre lock or a stationary sweep that erases the choice.

### Names in the Mire

*Every fallen leader opens a gap. Which one puts the couriers in reach?* Find two dry lines of approach in the ruins. Water and cover remain unconfirmed.

- [ ] **Stonemire · ruins.** Verify the region despite the gate prefix. Walk both diagonals and check stairs and broken crossings. Take the first guarded dagger up close, then sidestep on replay to reveal a courier. Compare Dispatch's exposed leaders. In the last three `court` groups check up to nine escorts leave under the right owners. Abort out of sight and verify return. Reject through-wall hits or a stranded escort.

### Borrowed Colors

*White Crow asks how many soldiers you can spare.* Nine base `LevelSequencerSpawn_Faction_` samples within 25 m in 3D span Y 630.00–630.28. They leave the ground between samples unknown. Check `levelsequencerspawn_faction_m11_m05` and both copies of `Quest_Node_Her_SunrisePlainBanditCamp_I_Reoccupation`.

- [ ] **Sunrise · field.** Require the player transform first. Inspect camp phases, ditches, fences and props. Start with the bandit sweep, then identify both sides in pack two before choosing an approach. Alternate which side to spare. Compare the two sweep packs at the start of Pressure in Broken Ranks. Abort during withdrawal and check camp state on return. Reject a hidden side, crime or phase-dependent exit.

### The Empty Watch

*One bandit beyond the fallen watch can keep the Wound open.* Seek a broad exterior apron. Both copies of `Quest_Node_Her_IcemoorCastleRuins_Block` and base `quest_node_her_icemoorcastleruins_block` flag a possible barrier.

- [ ] **Icemoor · ruins.** Inspect gates, bridge gaps, water and ledges. Chase the widest silhouette or let it close while keeping the next sector visible. Change diagonals for Crossroads. Compare tighter and wider groups, then abort with the last bandit alive and verify return. Reject a locked crossing, a reproducible plunge or repeated searches for a lost target.

### The Wrong Standard

*Three captains rally in the final approach. Which guard blocks the retreat?* Check both copies of `Quest_Node_Crim_RedMountainFort_Reoccupation`. Base includes `castlegrant_node_crim_redmountainfort_0001_phase00_00` and `reblockading_node_crim_redmountainfort`. DLC adds `castlegrant_node_crim_redmountainfort_0001_phase05_00` and `gate_redmountainfort_0001_phase00_00`. Three nearby base faction samples span Y 662.08–662.30.

- [ ] **Red Mountain · stronghold.** Compare phases and active content in one open yard. Test rooms, gates, upper floors and camera traps. Clear one guarded flank or slip across to the couriers. Compare Dispatch at the same higher-risk spacing. Abort beside a closed door and verify return. Reject an unreachable room, a required gate transition or a prop-damage notice.

### The Short Way Back

*Break the pact without chasing the spared side across the void.* Base `abyssisland_0089_phase00_00` and `abyssbridge_0089_phase00_00` suggest a bridge check.

- [ ] **Abyss 0089 · held before transfer.** After [arrival safeguards](#maintainer-protocol), verify one continuous floor and the 15.8 m height discrepancy. Pivot inward or circle a flank on safe ground. Spare alternating sides and compare the longer sweep stretch in Broken Ranks. Abort on the turn and verify return. Reject a bridge-only chase or repeatable rim shortcut.

### The Last Landing

*Alustin warns that chasing the last bandit may cost the retreat.* Base `abyssisland_0009_phase00_00`, `abyssbridge_0009_phase00_00` and `abyssisland_story_0009_phase01_00` raise bridge and phase risks.

- [ ] **Abyss 0009 · held before transfer.** Verify the 50.2 m height discrepancy and widest circuit last. Compare intercepting the close layout with drawing the two distant layouts inward. Reverse during the extra Pressure pack in Crossroads. Abort at the widest safe turn and verify return. Reject a blind landing, mandatory story platform or repeated loss of pursuit.

## Availability and rewards

All combinations are **held**, even where a column shows no dependency. Each row covers two mutually exclusive editions. The [reward cards](https://github.com/alkimiya-works/celestial-path/blob/4c601e040aa48283bb80d39170209c6646ef101b/design/data/rewards.json) use revision `overlap.1`. Odds apply to either material quantity 1/2/3 or one socket item of rank I/II/III. Higher risk is already priced in. M denotes material, S denotes socket. Loss columns isolate each missing dependency under otherwise hypothetical approvals.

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

- **Withdrawal loss.** Stonemire and Red Mountain each need Hunt and Dispatch. Sunrise and Abyss 0089 each need Twisted Alliance and Broken Ranks. Across one run of each route at each site in one edition, withdrawal maxima sum to `2 × (62 + 38) + 2 × (62 + 40) = 404`. Counting each permitted layout separately gives 608. These are scenario totals, never simultaneous actors.
- **Electrical Component** means `Item_gimmick_attach_mechanical_powerplant_0001` on exactly those four sites. A component hold removes only their material editions. Lose 16 of 28 choices without #29, 8 without the item and **16 with both** because all eight overlap. At layout level the same counts are 24, 12 and 24 of 48. Repeat independently for base and active DLC. A site-specific failure removes its own affected cards only.
- **Fresh path under [#35](https://github.com/alkimiya-works/celestial-path/issues/35).** Without #29, Stone Altar remains a hypothetical root but neither II is reachable in either edition. The same stop applies to materials alone without Component. If withdrawals work, independently approved Sunrise Destruction or 0089 Insight can reopen II, then Icemoor reaches III. IV also needs Red Mountain Insight to reach V while Component is held. Never switch a saved choice. Preserve earlier seals. Changing the variant alone repairs neither dependency.

### Profile handoff

For [Atlas](https://github.com/alkimiya-works/celestial-path/pull/45), join on site, objective, variant, edition and exact R/S pair. The reviewed `37ddca2` node names and edition families agree. Its objective v3 reference and old single-pair layouts cannot authorize these v4 previews. Consume `anchor` as evidence only, require a separately approved `landing.confirmed_transform`, and enumerate `trial.radius_spread_m` before drawing. Keep [#20](https://github.com/alkimiya-works/celestial-path/issues/20) and [#42](https://github.com/alkimiya-works/celestial-path/issues/42) responsible for durable state.

1. Store tickets, points, Star Remnants, progression, builds, choices and history only under `%LOCALAPPDATA%\CelestialPath\`. No campaign save changes. Freeze the site revision, build, content, phase, field, verified transform, boundary, both v4 hashes, resolved roster, ordered marks and seed, affixes, risk, costs, clocks, aid, family, outcomes, delivery and approvals. Recheck at load and before opening under [#36](https://github.com/alkimiya-works/celestial-path/issues/36). Reject stale or unsupported inputs before travel or spend.
2. Basic I is free. A valid new opening above I consumes one ticket once. Confirm any optional investment separately. Earn another lost last ticket from below. Never reroll or recharge on revival. Deduplicate by ordinary kind and run (profile lineage plus ID). Keep confirmed combat earnings and ordinary drops on failure or abandonment. No withdrawal earnings. Reserve the sealing bonus for success.
3. **Rift sealed** requires every pack bound, all goals resolved, every primary confirmed dead or departed, dependents accounted for and zero pending requests or replacement debt. Zero boss requests. Commit one result and at most one vanilla delivery intent. [#19](https://github.com/alkimiya-works/celestial-path/issues/19) leaves inventory versus ground open. The [owner's CP-Q16 note](https://github.com/alkimiya-works/celestial-path/blob/0e5d1361943bb78ec2cd3e00e45e9f8ea75c8873/PLAN.md#6-open-questions) reports hard-to-see or floating drops. Ground is a test path only. Never promise fallback, dispatch both ways or retry an ambiguous receipt. Reconcile under [#33](https://github.com/alkimiya-works/celestial-path/issues/33).

## Maintainer protocol

**Maintainer only.** Require approval, a [full backup and dedicated test slot](../AGENTS.md#core-engineering-rules), cloud-sync precautions, diagnostics and safe return. Disable auto-start, grants and real progression. Record build, field, content, phase, loadout, camera, difficulty and original `MainField` departure transform. No quest, faction, campaign or gate changes. Repeat each qualified configuration independently.

1. **Before control.** Replay [#22 arrival and return](https://github.com/alkimiya-works/celestial-path/issues/22#issuecomment-7656840576) offline first. Separate transfer request, observed arrival and grounded control. Simulate late floor load, a fall before control, abort during transfer, delayed arrival after abort and failed return. Suppress the first pack. An entry fault costs no aid and records no combat defeat. Preserve the opening record for reconciliation, with no repeat debit, automatic ticket or completion grant. Stop on unverified return. **Both Abyss sites stay closed even to first arrival until safe recovery is demonstrated.**
2. **Empty walk.** Advance in order Stone Altar → Stonemire → Sunrise → Icemoor → Red Mountain → Abyss 0089 → Abyss 0009. With a safe entry candidate verify settled XYZ and yaw, region, movement, menu and return. With gameplay triggers disabled check gates, bridges, locked phases, props, water, cliffs, navmesh gaps and exits on eight bearings in both directions. Walk Q and inspect W only where safe. Hold unseen sectors. A changed transform requires a new screen.
3. **Combat ladder.** After [actor screening](https://github.com/alkimiya-works/celestial-path/issues/18) and [placement proof](https://github.com/alkimiya-works/celestial-path/issues/37#issuecomment-7656839718), probe one suitable actor, then a full pack and living abort. Try two packs with 0/1/2 earlier primaries, prove three block, then try three packs (72 planned). No interim seals. Test each full route, layout and edition separately, including the partial tail, an earlier survivor at the last goal, stationary burst, fast focused, repeated fastest, ordinary and slow sweeps. Stop on a hazard or missing diagnostic.
4. **Failure and exit.** Test abort during bind and withdrawal, exhausted aid, elapsed timeout, boundary warning/re-entry, declared failure and technical interruption. Resolve stops before same-update progress. Cancel queued work. Account for late bindings, owned companions and bodies. Check HUD and hostility reset, original position and facing, controls, NPCs, merchant, soldiers, crime, quest state, clean reload and next entry. Under [#47](https://github.com/alkimiya-works/celestial-path/issues/47), isolate destructible props until scoped protection is proven. Verify no instance notice or carried bounty and unchanged campaign behavior. A missing notice alone cannot prove save safety.

### Withdrawal and replacement

[Selective withdrawal](https://github.com/alkimiya-works/celestial-path/issues/29#issuecomment-7656840108) retires a resolved survivor. [Replacement](https://github.com/alkimiya-works/celestial-path/issues/48) preserves the original goal. The local `reports/spawn-guard-build-2026-12-13.md` at `142725f` describes offline checks of `0.4.0-dev.5` only. CHII still needs to demonstrate each of these cases.

- Reproduce a reachable indoor fight, a blocked room, vertical separation, moving pursuit, a waiting crowd and a 30 s pause in the Atlas, inventory and other menus. Check long hitches. Pauses should add no stall evidence. Compare 5 s settling, 20 s without progress and 8 s when over 4 m vertically displaced. A reachable indoor path remains eligible. Measure actual positions against both a prior player point 6–20 m away and the 5 m fallback ring. Neither proves reachability. Reject unsafe placements.
- Keep the run, pack, group, slot, goal, affiliation, marks and owner across a change of actor generation. Retire the old instance and account for dependents. A queued substitute counts toward the earlier budget. The ordinary proposal additionally holds new admission and settlement until retirement and rebind or lawful cancellation are confirmed, even with only one queued. Refusal, exhaustion or disappearance leaves a required goal unresolved under [#24](https://github.com/alkimiya-works/celestial-path/issues/24). Show **Encounter unresolved**, preserve Abort and return safely. Never credit guard removal.
- Replace a Hunt leader between two mixed groups. Only a real confirmed death releases its own surviving escorts. Break a pact with another pack alive. Cancel any queued replacement of a spared slot and verify it stays gone. Require per-owner departure proof. Under [#21](https://github.com/alkimiya-works/celestial-path/issues/21) apply confirmed designated deaths once regardless of killer, including a real fall before removal. Batch deaths and finish binding that pack before withdrawing survivors. Record player kills separately. Duplicate leaves, cleanup and stale generations give no credit or extra settlement.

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

Run `python -IB -X utf8 analysis/design/survey_tilesets.py --observations trial.json` with one manually annotated seed-17 effect trial. Add `edition` (`material` or `socket`) to the [tier annotation](https://github.com/alkimiya-works/celestial-path/blob/94b89fea701c76689d5a84dab28c9e0ecee43686/analysis/design/check_tiers.py). Keep `site`, `tier`, `risk`, `radius_m`, `spread_m` and a nested `observation` with these fields.

| Fields | Required evidence |
| --- | --- |
| `run`, `build`, `footage`, `route_sha256`, `resolved_sha256` | Unique run label, comparison build, timecoded footage reference and both reviewed hashes. |
| `elapsed_ms`, `active_ms` | Positive elapsed milliseconds from control to resolution and ordered disjoint integer `[start, end)` windows. Count combat and purposeful movement once. Exclude menus, idle, stalls, loading, recovery, cleanup, dispatch and return. |
| `exchanges` | One `[time_ms, pack, group, slot, generation]` per first live exchange. Use one-based identity values. Count a reachable approach, attack or player engagement while alive, once per original slot across replacements. |

Use **footage only** for contacts. A bind, kill, withdrawal, companion or harness counter alone supplies none. Manually correlate timestamps and generations with the logs. Record peak primaries, pending requests, companions, bodies, refusals, FPS and pump stalls separately. Missing evidence stays unknown. Import checks structure and totals only. No write-back, live approval or automatic penalty for a fast clear.
