# What a clear pays

**Choose a material before entry.** Purge for Poison, Hunt for seeds that change with the tier, or take Twisted Chronicle for cacao seeds whichever side survives. Only V Hunt offers Rubber Tree Seed. IV and V Purge guarantee enough Poison for two single-unit recipe inputs. Each [offer](data/rewards.json) pays one vanilla stack on a committed clear. All five items await [grant tests](https://github.com/alkimiya-works/celestial-path/issues/19) and [inventory evidence](https://github.com/alkimiya-works/celestial-path/issues/33). Keep automatic delivery disabled.

## Read the offer

Read **2 + 35%** as two guaranteed units with a 35% chance of three total. Hunt labels abbreviate seed names. The last two columns use listed copper value in Purge / Hunt / Twisted order. No currency is granted.

| Band and risk | Purge · Poison | Hunt · seed | Twisted · Cacao Seed | Target (s) | Mean per clear | Mean per minute |
| --- | ---: | ---: | ---: | ---: | --- | --- |
| I standard | 1 + 25% | Tomato 1 + 45% | 1 + 0% | 65 | 45 / 29 / 40 | 41.54 / 26.77 / 36.92 |
| II standard | 1 + 50% | Tomato 1 + 75% | 1 + 10% | 70 | 54 / 35 / 44 | 46.29 / 30.00 / 37.71 |
| III standard | 1 + 70% | Corn 1 + 0% | 1 + 25% | 75 | 61.2 / 40 / 50 | 48.96 / 32.00 / 40.00 |
| IV standard | 2 + 0% | Corn 1 + 15% | 1 + 40% | 80 | 72 / 46 / 56 | 54.00 / 34.50 / 42.00 |
| IV higher | 2 + 15% | Corn 1 + 30% | 1 + 55% | 80 | 77.4 / 52 / 62 | 58.05 / 39.00 / 46.50 |
| V standard | 2 + 35% | Rubber 1 + 30% | 1 + 60% | 85 | 84.6 / 52 / 64 | 59.72 / 36.71 / 45.18 |
| V higher | 2 + 50% | Rubber 1 + 45% | 1 + 75% | 85 | 90 / 58 / 70 | 63.53 / 40.94 / 49.41 |

The boss contributes one unit to every `floor`. IV and V Purge include one more for the full objective. `odds_pct` gives [floor, floor + 1] probabilities in percent. Zero bonus means a fixed stack. Cap Poison at three, seeds at two. Standard includes required affixes. Higher adds **15 percentage points once**, already included. Never roll per affix, kill or survivor. Ignore `grant_fixtures` in all player offers.

Use the [tier draw](https://github.com/alkimiya-works/celestial-path/blob/a76c2e24b971349fd4ee8e2a6c3b6cceeef57a7e/design/TIERS.md#what-rolls) first. Only legal, site-approved layouts qualify. Higher means radius 9 m, radius minus spread 6 m or their sum 20 m. That gives IV (10, 4) and V (9, 1.5), (15, 5), (16, 4). All other legal pairs are standard. Freeze the quote and delivery mode with the selected objective, boss, band and exact roll. Withhold invalid, unsupported or stale offers. Declining a preview cannot reveal or reroll a bonus.

> **Atlas · IV Hunt · Gregor · Folded, of the Loose Leaves (10 m / 4 m)**
>
> Defeat three dagger leaders, then Gregor. Higher risk raises the bonus from 15% to 30%.
>
> **On clear · Corn Seed ×1 guaranteed · 30% for ×2 total · Automatic**

With all layouts approved, layout ticket 1 selects this pair. On committed clear only, draw one independent uniform integer 0–99. A number below the quoted percentage wins. Here 24 beats 30. Suppose the player kills three leaders and Gregor falls. After exact confirmation show

> **Rift sealed · Gregor defeated · Corn Seed ×2 added (7 → 9)**
>
> Boss ×1 · Higher-risk Hunt bonus ×1 · Your kills 3

In V Twisted against Clockwork White Horn, layout ticket 2 selects (15, 5). Six bandits die, six soldiers withdraw and the boss falls. A 75 misses the 75% bonus. Show **Cacao Seed ×1 added (7 → 8) · No bonus** on confirmation. In V higher Purge a 49 earns **Poison ×3** in one request.

## One clear, one request

1. Follow the [objective rules](https://github.com/alkimiya-works/celestial-path/blob/cb4edd65f667b081f565408ea9e7e087b16333ea/design/OBJECTIVES.md#from-selection-to-clear). Bind every slot, meet the goal, confirm deaths or withdrawals, then require terminal death of the bound active boss. A confirmed fall of a designated target or boss counts once, regardless of killer. Keep personal kills separate. Missing actors, cleanup, phases and adds earn nothing.
2. Apply stops before progress in the same update. Abort, player death, timeout and declared boundary failure each pay zero. A warning alone allows play. [#22](https://github.com/alkimiya-works/celestial-path/issues/22) may authorize a fresh attempt identity. Reject old events. Only the run's first committed clear consumes the request, including across retries.
3. **Before dispatch**, atomically mark the run's request consumed with the attempt, result and aggregate count. Never reopen it on duplicate death, callback, return, crash, reload or profile recovery. Never resume grants from history. Keep Atlas progress and history external under [#20](https://github.com/alkimiya-works/celestial-path/issues/20). A recorded clear cannot establish delivery. Report a profile write failure separately.
4. For #33 correlate the run, request, item, quantity and observed inventory delta. An unrelated pickup proves nothing. A successful call alone is insufficient. Show **No delivery** and the proven reason (such as **Inventory full**) only on final refusal with zero change. Timeout, partial change or ambiguous evidence means **Delivery unconfirmed · Check inventory**. Show only amounts proven attributable. Neither case authorizes another request. Late proof may update the receipt only.
5. If automatic delivery is unavailable, offer a separate **Ground pickup** mode before entry only in lootable `RoguelikeField`. Use the identical roll once instead of the inventory request. Show **At your feet · Pick up before leaving** only for a confirmed drop. Allow pickup before return. Never claim receipt until collected. No ground attempt after dispatch, in `BossRushField` or outside the run.

## Why these materials

The [survey](../analysis/design/survey_rewards.py) checked 2.06.1 base `0008/0.pamt` and `dlc/dlc_01/0008/0.pamt` through CDMW. Each item resolves uniquely and unblocked in both, with matching keys and matching row hashes excluding key and index. Base-only runs use the same table. Linked 2.05.01 records supply English labels, historical player sale prices and uses. Recheck them live.

| Exact item and label | Stack | Listed / historical sale, copper | Why choose it |
| --- | ---: | ---: | --- |
| `Spider_Poison` · [Poison](https://crimsondesert.gaming.tools/items/spider_poison) | 99 | 36 / 14 | Direct material for `Poison_Arrow_0` ×1 per recipe. |
| `Tomato_Seed` · [Tomato Seed](https://crimsondesert.gaming.tools/items/tomato_seed) | 50 | 20 / 8 | Grow [fruit for cooking](https://crimsondesert.gaming.tools/items/tomato). |
| `Corn_seed` · [Corn Seed](https://crimsondesert.gaming.tools/items/corn_seed) | 50 | 40 / 15 | Grow [grain or horse feed](https://crimsondesert.gaming.tools/items/corn). |
| `Rubber_seed` · [Rubber Tree Seed](https://crimsondesert.gaming.tools/items/rubber_seed) | 50 | 40 / 15 | Grow rubber for the [Enhanced Kuku Cooler](https://crimsondesert.gaming.tools/items/item_gimmick_foodstorage_0002). `Item_gimmick_foodstorage_0002_0` takes `Item_Rare_Collect_Rubber` ×3. |
| `cacao_Seed` · [Cacao Seed](https://crimsondesert.gaming.tools/items/cacao_seed) | 50 | 40 / 15 | Grow cacao for [Chocolate](https://crimsondesert.gaming.tools/items/item_chocolate). `Item_Chocolate_0` takes `Cacao` ×5. |

Both copies link the four farm objects through `gimmickinfo._convertItemInfo`. The three named recipes have the indicated fixed inputs in `multichangeinfo` and nonzero knowledge requirements. Grant seeds alone. Planting, yield, other ingredients and recipe unlocks remain vanilla. No verified seed-to-harvest ratio.

- **Screen.** Type 31, discard and reward loot flags on, knowledge 0/0, mission detail, equipment, charge, immediate use and save-on-use off. Base categories are `Category_RefiningMaterials` for Poison and `Category_Materials` for seeds. Every unblocked stackable peer of that type in each category shares the clone and gimmick unlock flags. Reserve slots point to action and vehicle use or `ItemQuickslot_Buff` respectively. No base mercenary recovery cost matches. DLC category, reserve and mercenary tables have headers only. Never invoke use, equip or hiring.
- **Quest limits.** Neither copy has a direct mission `_haveCountItemInfo` or `_popItemInfo` match. CDMW exposes the quest `_popItemInfoList` descriptor only. Indirect references and acquisition side effects remain unresolved. Hold any candidate with quest, progression, special state or access concerns.
- **Exclusions.** [PoC 2](../reports/poc2-live-verification-2026-12-12.md#3-tester-observations-in-game) dropped five Silver Ore on the ground. `SilverOre` links to `Knowledge_SilverOre` with obtain type 3. The same type and nonzero knowledge exclude `IronStone`, `Wood`, `Leather` and all four harvested materials. `SmallAnimal_Poop` has a mission match. DLC-only `Food_JellyFish` stacks to 100 and feeds `Jellyfish_Salad` ×1 but would split the base route.

### Vanilla supply and price direction

- `Animal_Cobra_Wild_31515` (hire off) references `DropSet_Animal_Poison_Common` once. One roll, one entry, weight and total 1,000,000 each, **2–4**. Peak Poison is three. No direct stock match in 441 base or 253 DLC stores.
- Both copies have `DropSet_` plus each exact seed name with the same roll and weight fields, **1** unit. `DropSet_ChestItem_0005` has matching **1–2** lines at raw 50,000. Treat these as quantity comparisons only. Untyped `_keyRaw` can collide across tables, including unrelated drop sets for three seed keys in base and four in DLC. Named sets, farm references and earlier item sources corroborate the matches. Trigger frequency and realized yield remain unknown.
- Use `_priceList` joined through `_itemInfoWrapper` to `Money_Copper`. Exclude Poison's separate 12 `Money_Camp_Money`. Player-buyable lines in `Store_Camp_Seed` in both and base `Store_Her_Grocery` (tomato), `Store_Del_Grocery` (corn, cacao) and `Store_Var_Grocery` (rubber) use copper and min/max shares 1,000,000. Refill caps are two for tomato and corn, one for cacao and rubber. [Hernand lists tomato at 20](https://crimsondesert.gaming.tools/people/ndem_unique_delkin_451). [Camp prices and supply contracts](https://vulkk.com/database/crimson-desert/stores/camp-gardener/) can differ. Treat listed value as a purchase comparison, never as resale proceeds. Preserve contracts and verify ordinary access before admission.

## Can one route crowd out the rest?

For a delivered clear, multiply (floor + bonus probability) by the item's listed price, then by 60 / seconds for rates. The [checker](../analysis/design/check_rewards.py) prints floor / mean / peak per clear and minute for all 21 offers at target, 75% and 125% time and minimum pack deaths. These times are hypotheses. [PoC 2](../reports/poc2-live-verification-2026-12-12.md#2-stage-results) measured 68.3 and 55.2 s with a different boss and all twelve deaths.

Assume repeated access to the best layout. For rushed Hunt charge 3/12 of pack time, for Twisted with survivors 6/12. Hold boss and handoff fixed. Ignore withdrawal, travel and hub costs to favor shortcuts.

| Route | Seconds | Expected units over ten clears | Reference per clear, floor / mean / peak | Per minute, same order |
| --- | ---: | --- | --- | --- |
| I Purge | 65 | 12.5 in 650 s | 36 / 45 / 72 | 33.23 / 41.54 / 66.46 |
| I Hunt | 42.5 | 14.5 in 425 s | 20 / 29 / 40 | 28.24 / 40.94 / 56.47 |
| I Twisted | 50 | 10 in 500 s | 40 / 40 / 40 | 48.00 / 48.00 / 48.00 |
| II Hunt | 43.75 | 17.5 in 437.5 s | 20 / 35 / 40 | 27.43 / 48.00 / 54.86 |
| V higher Purge | 85 | 25 in 850 s | 72 / 90 / 108 | 50.82 / 63.53 / 76.24 |
| V higher Hunt | 55 | 14.5 in 550 s | 40 / 58 / 80 | 43.64 / 63.27 / 87.27 |
| V higher Twisted | 65 | 17.5 in 650 s | 40 / 70 / 80 | 36.92 / 64.62 / 73.85 |

**Reason to climb.** Over 650 seconds ten I Purges project 12.5 Poison. Seven V higher clears fit in 595 seconds and project 17.5. At 15% slower than target, six still fit and project 15. Hunt V trades seed volume for rubber access. No amount of easy Hunt supplies that material directly. At historical sale prices the three V higher routes average only 24.71 / 23.73 / 24.23 copper per minute. Check whether players actually plant the seeds.

**Risk and failure.** V higher Hunt buys 1.45 vs 1.30 seeds, worth up to 11.5% more time at equal success. One 55 s win and one 30 s failure yield 58 reference over 85 s, or 40.94/min. Count zero on failure and include all elapsed time. Assuming repeated boss falls after 5 s instead of 40 cuts that Hunt to 20 s and raises it to 174/min. Honor confirmed falls and hold the site. No success rate or sustainable farm is assumed.

**Test the supply limit.** At these speeds a vanilla route needs two Poison per 68 s to match V higher Purge or two tomato seeds per 50 s to match II Hunt (2.40/min). One V bonus stack can exceed an entire cacao or rubber shop refill. Ten V higher Twisted clears project 17.5 one-unit refills. Hold seed offers until timed vanilla access supports them.

Compare two sets of ten attempts per route on the same build and loadout against equal-time gathering, shop restocks and actual resale. Include failed runs, hub time, native loot and costs. Track use versus sale and ask players to choose again with both offers visible.

- Hold if acquisition skips a gate, acquisition affects campaign state or incidental loot survives abort. If mapping meets or beats dedicated supply on both passes, reduce odds or hold the item if its floor dominates. Do the same if a route beats its same-band peers by over 20% on both passes.
- If V loses its per-minute edge over I twice, players consistently choose I even for the intended use, or risk costs more time than it buys, revisit pacing, material or odds before increasing caps.

## First test for the maintainer

1. **Isolate the fixtures.** Use only `grant_fixtures` for the [#19 starter](https://github.com/alkimiya-works/celestial-path/issues/19#issuecomment-7647695839). In a harness override the quote before entry for I standard Purge, 12 m / 2.5 m, Sizlek after admission in `RoguelikeField`. Freeze 45% for the test. Ticket 45 gives **`Spider_Poison` ×1 (7 → 8)**. Fresh run at seven with ticket 44 gives **×2 (7 → 9)**. The player table uses 25% here. Never combine fixtures with player rolls.
2. **Observe.** After approval back up the whole save folder, isolate cloud sync, use a clean dedicated slot and record build, DLC, counts, capacity, knowledge, quests, contracts, hires and Atlas state. Compare vanilla, empty and partial stacks. Record one request after clear, zero on abort or failure. For each success check normal stacking and use on return, save in `MainField`, reload, close, uninstall and reload. Require the ordinary stack and unchanged campaign state. Repeat for each candidate and cap before admission.
3. **Challenge the receipt.** Test full bag, 98/99 with two requested and no free slot, partial change, unrelated pickup, lost and repeated callbacks. Compare request logs to #33 receipts for exact, denied and unknown outcomes. In a fresh run preselect ground mode for the ×1 fixture and verify one drop, pickup and persistence. Stop on unexpected changes, duplicate, unresolved delivery, unsafe return or reload fault. Preserve evidence and restore the backup.
4. **Implementation cost.** [#17](https://github.com/alkimiya-works/celestial-path/issues/17) needs one frozen lookup and bounded draw. #19 and #33 carry the larger cost of validating a vanilla grant path or complete payload, guarding one dispatch and proving inventory outcomes across return and reload. Require a dated live report.

## Reproduce

From the repository root use Python 3.14 with bytecode disabled. The offline model prefers local drafts, otherwise reads pinned Git objects for [objectives](https://github.com/alkimiya-works/celestial-path/blob/cb4edd65f667b081f565408ea9e7e087b16333ea/design/data/objectives.json), [tiers](https://github.com/alkimiya-works/celestial-path/blob/a76c2e24b971349fd4ee8e2a6c3b6cceeef57a7e/design/data/tiers.json) and [modifiers](https://github.com/alkimiya-works/celestial-path/blob/a76c2e24b971349fd4ee8e2a6c3b6cceeef57a7e/design/data/modifiers.json). With `--stdin`, supply these three compact JSON lines in order. For the separate archive check use the [installed CDMW environment](BOSS_CANDIDATES.md#reproduce-the-survey) and set `CRIMSON_DESERT_EXE` for path resolution only.

```powershell
python -IB -X utf8 analysis/design/check_rewards.py
python -IB -X utf8 analysis/design/survey_rewards.py
```

Offline results on 2026-12-12 with CDMW 0.12.0-alpha.8 and Python 3.14.10 passed for 7,068 base and 8,218 DLC item rows, five candidate materials, 63 base and 78 DLC candidate combinations, 21 offers, 2,100 tickets and simulated receipt, stop and duplicate events. Live results remain open.
