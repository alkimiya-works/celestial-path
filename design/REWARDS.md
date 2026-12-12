# What a clear pays

**One stack of Poison for sealing a rift.** Defeat the boss for one unit and take a chance at a second. Purge pays the best odds for finishing all twelve. Hunt trades some of that chance for a faster route through the leaders. Twisted Chronicle sits between them, with the same reward whichever side survives. This [draft](data/rewards.json) awaits [grant validation and live evidence](https://github.com/alkimiya-works/celestial-path/issues/19). No automatic delivery has been demonstrated.

## Read the offer

| Reward band and risk | Purge | Hunt | Twisted Chronicle | Target (s) | Expected copper reference per clear, in column order | Per minute at target |
| --- | ---: | ---: | ---: | ---: | --- | --- |
| I standard | 45% | 0% | 15% | 65 | 52.2 / 36 / 41.4 | 48.18 / 33.23 / 38.22 |
| II standard | 55% | 5% | 25% | 70 | 55.8 / 37.8 / 45 | 47.83 / 32.40 / 38.57 |
| III standard | 65% | 10% | 35% | 75 | 59.4 / 39.6 / 48.6 | 47.52 / 31.68 / 38.88 |
| IV standard | 75% | 15% | 40% | 80 | 63 / 41.4 / 50.4 | 47.25 / 31.05 / 37.80 |
| IV higher | 90% | 30% | 55% | 80 | 68.4 / 46.8 / 55.8 | 51.30 / 35.10 / 41.85 |
| V standard | 85% | 25% | 50% | 85 | 66.6 / 45 / 54 | 47.01 / 31.76 / 38.12 |
| V higher | 100% | 40% | 65% | 85 | 72 / 50.4 / 59.4 | 50.82 / 35.58 / 41.93 |

Percentages are the **final chance of two**. Each JSON pair gives `[chance of one, chance of two]` in percent. Every admitted boss contributes one guaranteed unit, including base-only choices. Standard odds include the tier's required affixes. Higher risk shifts **15 percentage points** from one to two, once, already included. No additional rolls per affix, target, kill or survivor. Cap at two. I Hunt always gives one and V higher Purge always gives two.

Use the [tier draw](https://github.com/alkimiya-works/celestial-path/blob/a76c2e24b971349fd4ee8e2a6c3b6cceeef57a7e/design/TIERS.md#what-rolls) first. Only legal, site-approved layouts qualify. Higher means radius 9 m, radius minus spread 6 m or their sum 20 m. That gives IV (10, 4) and V (9, 1.5), (15, 5), (16, 4). All other legal pairs are standard. Freeze the quote and delivery mode with the selected objective, boss, band and exact roll. Withhold invalid, unsupported or stale offers. Declining a preview cannot reveal or reroll a bonus.

> **Atlas · IV Hunt · Gregor · Folded, of the Loose Leaves (10 m / 4 m)**
>
> Rush three dagger leaders, then defeat Gregor. Higher risk raises the extra unit from 15% to 30%.
>
> **On clear · Poison ×1 guaranteed · 30% for ×2 total · Automatic**

With all layouts approved, layout ticket 1 selects that pair. Only on committed clear, draw one independent uniform integer 0–99. A roll below the quoted percentage wins. Here 24 beats 30, yielding one stack of two. Show this receipt only after observing the exact delivery.

> **Rift sealed · Gregor defeated · Poison ×2 added (7 → 9)**
>
> Boss ×1 · Higher-risk Hunt bonus ×1 · Your kills 3

That could be three leaders and a confirmed boss fall. In V Twisted Chronicle against Clockwork White Horn, layout ticket 2 selects (15, 5). Six bandits die, six soldiers withdraw and the boss falls. A 65 misses the 65% chance. Show **Poison ×1 added (7 → 8) · No bonus** on confirmation.

## One clear, one request

1. Follow the [objective rules](https://github.com/alkimiya-works/celestial-path/blob/cb4edd65f667b081f565408ea9e7e087b16333ea/design/OBJECTIVES.md#from-selection-to-clear). Bind every slot, meet the goal, confirm deaths or withdrawals, then require terminal death of the bound active boss. A confirmed fall of a designated target or boss counts once, regardless of killer. Keep personal kills separate. Missing actors, cleanup, phases and adds earn nothing.
2. Apply stops before progress in the same update. Abort, player death, timeout and declared boundary failure each pay zero. A warning alone allows play. [#22](https://github.com/alkimiya-works/celestial-path/issues/22) may authorize a fresh attempt identity. Reject old events. Only the run's first committed clear consumes the request, including across retries.
3. **Before dispatch**, atomically mark the run's request consumed with the attempt, result and aggregate count. Never reopen it on duplicate death, callback, return, crash, reload or profile recovery. Never resume grants from history. Keep Atlas progress and history external under [#20](https://github.com/alkimiya-works/celestial-path/issues/20). A recorded clear cannot establish delivery. Report a profile write failure separately.
4. Require a matching, attributable inventory delta. A successful call alone is insufficient. Show **No delivery** and the proven reason (such as **Inventory full**) only on final refusal with zero change. Timeout, partial change or ambiguous evidence means **Delivery unconfirmed · Check inventory**. Show the observed count if known. Neither case authorizes another request. Late proof may update the receipt only.
5. If automatic delivery is unavailable, offer a separate **Ground pickup** mode before entry only in lootable `RoguelikeField`. Use the identical roll once instead of the inventory request. Show **At your feet · Pick up before leaving** only for a confirmed drop. Allow pickup before return. Never claim receipt until collected. No ground attempt after dispatch, in `BossRushField` or outside the run.

## Why this material

The [read-only survey](../analysis/design/survey_rewards.py) checked 2.06.1 base `0008/0.pamt` and `dlc/dlc_01/0008/0.pamt`. Both resolve one unblocked `Spider_Poison` with the same identity and matching row apart from the table index. `_maxStackCount=99`, `_isRewardLootDrop=1`, `_knowledgeInfo=0`, `_knowledgeObtainType=0`. Equipment type, mission detail, charge type and immediate use are zero.

The base category is `Category_RefiningMaterials`. All 43 base and 52 DLC unblocked stackables of that category and type share `_deleteByGimmickUnlock=1` and `_enableEquipInCloneActor=1`. Base reserve slots reference action and vehicle use. No base mercenary recovery cost matches. DLC category, reserve and mercenary tables have headers only. Grant plain material with no use, equip, hiring, special state or quest action. Check indirect effects on acquisition live.

| Evidence in both copies | Interpretation |
| --- | --- |
| `Animal_Cobra_Wild_31515` (hire flag off) → `_characterRewardDataList` → `DropSet_Animal_Poison_Common` → `Spider_Poison` | Repeat and roll counts 1, one matching `_keyRaw`, `_percent` 1,000,000 millionths, range **2–4**. Even a peak clear equals only the low end of one such roll. Trigger, time to find a source and realized yield remain unmeasured. |
| `_priceList` via `_itemInfoWrapper` | 36 `Money_Copper` per unit. Exclude the separate 12 `Money_Camp_Money`. Zero direct stock matches among 441 base and 253 DLC store rows. Use 36 as a comparison index only. The [earlier English item record](https://crimsondesert.gaming.tools/items/spider_poison) supplies the label **Poison** and a historical player sale price of 14 copper. Verify both live. |
| `SilverOre` comparison only | Stack 100, linked to `Knowledge_SilverOre`, obtain type 3. Exclude from the grant pool. `DropSet_SilverOre` gives a 1–3 range. `Store_Her_Ore` lists player-buyable stock, refill cap 2, raw price shares 1,000,000 each and a 135 copper item price. [Purchase](https://crimsondesert.th.gl/guides/Silver%20Mineral) and [resale](https://crimsondesert.gaming.tools/items/silverore) references distinguish 135 from 51 copper. |

[PoC 2](../reports/poc2-live-verification-2026-12-12.md#3-tester-observations-in-game) showed five Silver Ore on the ground (675 reference), beyond that shop line or one set roll. It did not test this item, automatic grants or uninstall after a grant. The new ceiling is 72 reference, with no ore, currency, equipment, knowledge or unlock awarded.

## Can one route crowd out the rest?

For a delivered clear with bonus probability p, expected units = 1 + p. Multiply by 36 for the table and by 60 / seconds for rates. **Guaranteed / peak** are 36 / 72 per clear, except I Hunt (36 / 36) and V higher Purge (72 / 72). At 65 / 70 / 75 / 80 / 85 s, one unit is 33.23 / 30.86 / 28.80 / 27.00 / 25.41 per minute. Double for two. The [checker](../analysis/design/check_rewards.py) prints all three values for every offer, also at 75% and 125% of target time. These are pacing assumptions. [PoC 2](../reports/poc2-live-verification-2026-12-12.md#2-stage-results) measured 68.3 and 55.2 s with a different boss and all twelve deaths.

**Stress test.** Let players repeatedly choose their best legal layout. Charge only 3/12 of pack time for rushing leaders and 6/12 for sparing one side. Keep handoff and boss fixed. Ignore extra travel, withdrawal delays and hub time to favor shortcuts.

| Repeated clear | Seconds | Units/min, floor / mean / peak | Mean reference/min |
| --- | ---: | --- | ---: |
| I Hunt, no modifiers | 42.5 | 1.41 / 1.41 / 1.41 | 50.82 |
| IV higher Hunt, nine escorts leave | 50 | 1.20 / 1.56 / 2.40 | 56.16 |
| IV higher Twisted, six leave | 60 | 1.00 / 1.55 / 2.00 | 55.80 |
| IV higher Purge, all twelve | 80 | 0.75 / 1.43 / 1.50 | 51.30 |
| V higher Purge, maximum per clear | 85 | 1.41 / 1.41 / 1.41 | 50.82 |

Ten rushed IV higher Hunts project 13 units in 500 s, up to 20. At the historical sale price that averages 21.84 copper/min. If a fatal fall cuts the boss from 35 to 5 s every time, that Hunt jumps to 3.9 units/min. Hold the site for review and honor committed clears. With failures, divide expected units from clears alone by **all** elapsed minutes. One 50 s clear and a 30 s failure yield 0.975 expected units/min. No success rate is assumed.

**Tune before admission.** Compare ten back-to-back attempts per route on the same build and loadout, including hub time, failures, native drops and consumable costs. Time an equal-length vanilla gathering circuit, check shop buy and sell quotes, and repeat the comparison. Hold if mapping matches or beats dedicated gathering in both samples, incidental loot survives an abort, or one route exceeds its same-band peers by over 20% on both passes. Reduce its bonus odds or withdraw that layout. If the guaranteed floor alone dominates, hold the item. IV Hunt's premium buys 13% more expected units per clear (1.30 vs 1.15). Extra time above 13% erases that advantage at equal success. Retest the layout or odds if players consistently decline it.

## First test for the maintainer

- **Cost.** [#17](https://github.com/alkimiya-works/celestial-path/issues/17) needs one lookup and a bounded draw. The larger work in #19 is proving a vanilla grant path or the entire payload, correlating inventory evidence, guarding dispatch and displaying the receipt. Keep automatic offers off until these checks and a dated live report pass.
- **Start small.** After approval, back up the whole save folder, isolate cloud sync and use a clean dedicated slot. Record build, DLC, counts, slot capacity, knowledge, quests, hires and Atlas state. Use a cleared base-only lineup in `RoguelikeField` (Purge I, Sizlek after admission, test bonus ticket 45). Expect **`Spider_Poison` ×1** once. Compare a vanilla stack. Check empty and existing stacks, then ×2 with ticket 44. Verify counts and normal stacking on return. Save in `MainField`, reload, close the game, uninstall the mod and reload again. Require the same ordinary usable stack and normal campaign state.
- **Separate trials.** Abort and fail with zero requests. Exercise a full inventory with no room and a stack at 98 with no spare slot for two. Distinguish refusal from partial or unknown. Simulate lost and repeated callbacks in the harness. On a fresh entry preselect ground mode, use ticket 45 and verify one drop, one pickup and the same persistence sequence. Stop on any unexpected delta, side effect, unsafe return, duplicate, unresolved grant or reload fault. Preserve the evidence and revert to the backup before further play.

## Reproduce

From the repository root use Python 3.14 with bytecode disabled. The offline model prefers local drafts, otherwise reads pinned Git objects for [objectives](https://github.com/alkimiya-works/celestial-path/blob/cb4edd65f667b081f565408ea9e7e087b16333ea/design/data/objectives.json), [tiers](https://github.com/alkimiya-works/celestial-path/blob/a76c2e24b971349fd4ee8e2a6c3b6cceeef57a7e/design/data/tiers.json) and [modifiers](https://github.com/alkimiya-works/celestial-path/blob/a76c2e24b971349fd4ee8e2a6c3b6cceeef57a7e/design/data/modifiers.json). With `--stdin`, supply these three compact JSON lines in order. For the separate archive check use the [installed CDMW environment](BOSS_CANDIDATES.md#reproduce-the-survey) and set `CRIMSON_DESERT_EXE` for path resolution only.

```powershell
python -IB -X utf8 analysis/design/check_rewards.py
python -IB -X utf8 analysis/design/survey_rewards.py
```

Offline results on 2026-12-12 with CDMW 0.12.0-alpha.8 and Python 3.14.10 passed for 7,068 base and 8,218 DLC item rows, 63 base and 78 DLC candidate combinations, 21 offers, 2,100 tickets and simulated stop and duplicate events. Live results remain open.
