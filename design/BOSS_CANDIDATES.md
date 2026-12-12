# Map boss candidates

Start with **Sizlek** and **Walter Lanford** on the same patch of open ground. A player facing Sizlek should have to decide when a blade exchange is over. Against Walter, standing at a comfortable distance should expose the player to a shot. Either encounter earns its place only if the maintainer can see a cue, try a response and reproduce the advantage. The HP-scaled bandit leader lasted 39.7 seconds in a 68.3-second clear with little pressure. Use its unscaled row as the control. [PoC 2 observations](../reports/poc2-live-verification-2026-12-12.md#3-tester-observations-in-game) · [Test protocol and recording sheet](BOSS_PLAYTEST.md)

## Field queue

The table gives the exact name to resolve. Tier bands are hypotheses about the decisions the player faces. They do not set multipliers or admit a boss to the Atlas. The character and knowledge rows for the six **both** entries exist in each archive. Both DLC-only characters require `dlc_01` for this test. Every listed copy has **`_spawnActorType=3` and `_isBlocked=0`**. The [data draft](data/bosses.json) records the source labels, exact knowledge names and shared safety fields.

| Test | Internal character name | Archive | Trial tiers | Reason to spend a run |
| --- | --- | --- | --- | --- |
| [Sizlek the Insatiable](#sizlek-the-insatiable) | `MiddleBoss_Sizlek_DualDagger_50801` | Both | 1–2 | Small target and a short-range timing test |
| [Walter Lanford](#walter-lanford) | `MiddleBoss_Walter_Lanford_OneHandShotgun_54101` | Both | 1–2 | A ranged enemy changes when it is safe to close |
| [Bradie Gu](#bradie-gu) | `MiddleBoss_KarzulDeathchime_TwoHandGiantAxe_54151` | Both | 2–3 | A charging troll tests the player's choice of escape lane |
| [Satyros](#satyros) | `Boss_Satyros` | DLC only | 2–3 | Test whether stepping *inside* spear reach buys a turn |
| [Gregor, the Halberd of Carnage](#gregor-the-halberd-of-carnage) | `MiddleBoss_Gregor_TwoHandHalberd_50807` | Both | 2–4 | A thrust sequence can tax stamina even without the fort's traps |
| [Knight of Void](#knight-of-void) | `Boss_Void_Knight_1` | DLC only | 3–4 | Test whether reading a greatsword recovery can buy a heavy attack |
| [Priscus the Ancient](#priscus-the-ancient) | `Boss_AncientPriscus_60014` | Both | 4–5 | Switch from ranged pressure to melee when a flying target grounds |
| [Clockwork White Horn](#clockwork-white-horn) | `Boss_GearhornRENW_55510` | Both | 4–5 | An Abyss machine tests lateral space, camera and safe re-entry |

## What to try

The linked sources identify the character or describe the original encounter. English names come from the linked English character records, each indexed by the same internal name as the local row. Those public records cover earlier game versions. CDMW supplies the patch 2.06.1 identity and screening evidence. Each **Trial** below predicts what might carry into `RoguelikeField`. No candidate has an off-arena result yet.

### Sizlek the Insatiable

This Hernand goblin leads the Fundamentalist Goblins. The editor identifies a goblin with paired blades, and the English equipment listing shows a blade in each hand. [Character and equipment](https://crimsondesert.gaming.tools/bosses/middleboss_sizlek_dualdagger_50801)

**Trial.** Let him close. Counter after the first blade on one exchange and wait for the second blade before countering on the next. Record whether his follow-up interrupts the early counter and whether your delayed counter lands cleanly twice. Hold if he seeks chapel actors, loses the player after one sidestep, or offers only the control's low-pressure exchange.

### Walter Lanford

The Bleed Bandits' leader carries a shotgun in Hernand. The Fort Warspike encounter guide describes bursts and a smoke reposition. [Character and equipment](https://crimsondesert.gaming.tools/bosses/middleboss_walter_lanford_onehandshotgun_54101) · [Native encounter](https://allthings.how/how-to-beat-walter-lanford-in-crimson-desert/)

**Trial.** Give him a clear firing lane. Compare retreating along it with crossing it on aim and closing after the blast. Log whether the shot threatens the straight retreat and whether he can find and fire at the player again after smoke. Hold if he retreats to an absent fort marker, fires at empty ground, or never resumes after smoke.

### Bradie Gu

The internal name says KarzulDeathchime, while the same row links to `Knowledge_Bridie_Gu`. The English record identifies Bradie Gu, commander of the Blinding Arrows in Demeniss. The editor identifies a troll. His greataxe's iron wheel is described as rolling along the ground during a charge. [Character identity](https://crimsondesert.gaming.tools/bosses/middleboss_karzuldeathchime_twohandgiantaxe_54151) · [Weapon description](https://crimsondesert.th.gl/db/equipment/item_legendary_bridiegu_twohandgiantaxe)

**Trial.** If he lowers the wheel and drives forward, leave the lane sideways. Turn back when he passes and try one hit while he recovers. Mark his endpoint on two passes. Hold if he can track the dodge without a readable turn or carries on past the walkable area. A fall or disappearance earns no passing kill.

### Satyros

The guardian of a Great Ocean island leads the satyrs and carries a spear. His link to the island makes starting the fight away from its challenge the first unknown. [Character, quest and spear](https://crimsondesert.gaming.tools/bosses/boss_satyros)

**Trial.** Show a target at spear-tip range. If he commits to a thrust, step across its tip and inside the shaft. Compare the time for a reply with backing straight away. Repeat facing the opposite direction. Hold if he waits for an island event, thrusts at the original spawn point, or resets before he can turn to the player.

### Gregor, the Halberd of Carnage

Bastier sent Gregor to Fort Ironclad in Demeniss. The native encounter combines a series of stabs with arrows from the walls. That gives the tester two possible sources of pressure to distinguish. [Character and fort](https://crimsondesert.gaming.tools/bosses/middleboss_gregor_twohandhalberd_50807) · [Story encounter, Gregor](https://www.powerpyx.com/crimson-desert-boss-guide-all-bosses/)

**Trial.** On a floor without wall arrows, attempt one quick counter between thrusts. On the next sequence, save stamina, evade through the last thrust and counter at the end. Record the number of thrusts and the opening. Hold if his sequence ends after one stab every time, or he pauses indefinitely for a trap. A repeatable sequence with pressure of its own can pass without the traps.

### Knight of Void

This knight made a pact with Antumbra and carries the Longsword of Void. In the Crimson Desert region, a lever opens the route to his chamber in the Buried Corridor. The lever establishes an access dependency in the original site. Whether combat itself needs that event is open. [Character and weapon](https://crimsondesert.gaming.tools/bosses/boss_void_knight_1) · [Dungeon access](https://showgamer.com/en/guides/7147-crimson-desert-gde-nayti-polnyy-komplekt-broni-rycarya-pustoty)

**Trial.** Watch the sword through the end of an exchange. Compare a heavy counter during the wind-up with one after the blade passes and the knight plants his feet. Record the cue and whether the latter lands before he can turn. Hold if he stays passive, invulnerable or fixed in a doorway stance, or if he recovers so quickly that the two choices always have the same outcome.

### Priscus the Ancient

Priscus is an Artifact-awakened Ancient associated with Five-Finger Mountain. The Spire of Ringing Truth encounter in Pailune features airborne projectiles and melee openings after a stagger. [Character and lore](https://crimsondesert.gaming.tools/bosses/boss_ancientpriscus_60014) · [Spire encounter](https://thegameswiki.com/crimson-desert/wiki/priscus-the-ancient)

**Trial.** Aim while Priscus is airborne, evade the projectile and use the control loadout's bow to build stagger. On grounding, close for a melee hit. Record whether you can reach the landing before takeoff and whether a second cycle stays in bounds. Hold if he hovers above a missing platform, relocates beyond reach, or a grounded opening requires the spire's geometry.

### Clockwork White Horn

Marni built this machine in the likeness of Pailune's White Horn. The English character record groups it under Delesyia. Its original fight takes place at the **Clockwork Heart in the Abyss**, where its lowered horns signal a charge. Those are separate facts about journal grouping and encounter location. [Character and origin](https://crimsondesert.gaming.tools/bosses/boss_gearhornrenw_55510) · [Clockwork Heart encounter](https://gamingpromax.com/crimson-desert-clockwork-white-horn-clockwork-heart-boss-guide/)

**Trial.** Frame the head at mid-range. Move off the charge line when it lowers its horns and follow to the flank on recovery. Test once from each side of the arena. Record whether the head stays visible, the hit misses and the machine can turn for another pass. Hold if the camera hides the tell, it collides with an invisible edge or it keeps running toward the absent island.

## Screening and exclusions

The read-only survey decoded **7,315 base and 7,595 DLC character rows**, with **6,839 and 7,582 knowledge rows** respectively and zero refusals. Discovery included `Boss_` (60/76 rows), `MiddleBoss_` (54/55), the editor's `_Elite_` tag (229/250) and internal names containing `Abyss` (15/15). These counts overlap. The eight picks offer separate encounters with identifiable opponents, a player response to compare, and an opportunity to check basic combat on ordinary terrain.

For each pick in every listed archive, the editor role ends in `Boss_Monster_A`. The character is not hirable (`_isHirable=0`), has no owned mercenary character or vehicle reference (both zero), and has `_mercenaryInfo=255`. The latter byte matches no profile in the base mercenary table. The DLC archive has a `mercenaryinfo.dlc_01.staticinfoheader` without its corresponding body, so it cannot independently confirm profile membership. The named hostile encounter, editor role and character references jointly screen for mounts, summons and mercenaries. `characterinfo` supplies no decoded `nativeType` on these rows. Its value is `null` in the draft. Engine must establish its independent type-4 exclusion for any name it exercises. [Engine contract](ENGINE_CONTRACT.md#field-properties-and-candidate-eligibility)

| Internal name | Archive · spawn type / blocked | Disposition |
| --- | --- | --- |
| `NGM_Bandit_Leader_OneHandDagger_50011` | Both · 3 / 0 | **Control only.** This ordinary bandit leader anchors comparison with the PoC 2 clear. |
| `Riding_Wolf_Boss` | Both · 5 / 0 | **Cut.** A Pywel riding wolf has a vehicle reference, a mercenary profile reference and the hire flag. The boss tag would admit a mount. English UI label unverified. |
| `Boss_Forgotten_General_Summon_1` | Both · 3 / 0 | **Cut.** Explicit summon with an NPC editor role. Its hire and vehicle fields match the shortlist's values, illustrating why the role check matters. English UI label unverified. |
| `Boss_Matthias_EP` | DLC only · 3 / 0 | **Cut.** The editor classifies this row as a mercenary-band boss NPC. Matthias joins the Greymanes in the DLC story. His precise native type remains unknown. [DLC encounters](https://www.crimsondesert.app/en/dlc/bosses) |
| `MON_Desert_Abyss_Wraith_1` | Both · 3 / 0 | **Reserve.** The editor identifies an Abyss small-golem elite and the row links to `Knowledge_Abyss_Wraith`. A player-facing English name and an independent boss move remain unresolved. |
| `Boss_CrowCaller_DualDagger_53183_1` | Both · 3 / 0 | **Cut.** The neutral variant shares `Knowledge_Draven` with `Boss_CrowCaller_DualDagger_53183`. Counting the two rows would double-count one encounter. [English neutral-variant record](https://crimsondesert.gaming.tools/bosses/boss_crowcaller_dualdagger_53183_1) |
| `Boss_ReedDevil_DualSword_55504` | Both · 3 / 0 | **Defer.** The Reed Devil fight at Reedwind Valley uses clones and totems between phases. A plain-field test would first have to establish how that transition completes. [Original encounter](https://www.pcgamer.com/games/action/crimson-desert-reed-devil-boss-guide/) |
| `Boss_WhiteHorn_55506` | Both · 3 / 0 | **Defer.** White Horn, Shepherd of Souls fights near Snowhaven Hearth and another monster intervenes on the final bar. Test the mechanical encounter first to cover a large body without requiring a second combatant. [White Horn encounter](https://www.powerpyx.com/crimson-desert-all-new-power-boss-locations/) |

## Reproduce the survey

Use the existing Python 3.14 environment with the CDMW dependencies. Set `CRIMSON_DESERT_EXE` to the game's executable path or pass `--game` with the installation root. The script uses only the path to locate the archives. It activates the installed CDMW through `cdmw_env` and checks its version. `CD_MODING_SCRIPTS` and `CDMW_ROOT` can override the helper and unpacked package locations.

```powershell
python -IB -X utf8 analysis/design/survey_bosses.py
python -IB -X utf8 analysis/design/survey_bosses.py --inspect Riding_Wolf_Boss Boss_Forgotten_General_Summon_1
```

The [survey script](../analysis/design/survey_bosses.py) reads `0008/0.pamt` and `dlc/dlc_01/0008/0.pamt` independently. It joins each character's knowledge reference in the same archive, checks name and row-key ambiguity in memory, and compares the full CDMW-delimited character row across copies. All six shared names resolve to the same identity and screening values. Eight additional fields agree, covering the AI script reference, gameplay data, trigger zone, two HUD flags, scale, stat group and equipment references. The **full row bytes differ** for all six. Override precedence and the behavior of referenced assets remain unresolved. Record the active content configuration in every field result. Digit suffixes in the exact character names are part of their spelling.
