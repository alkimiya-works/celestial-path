# Rewards for sealing a rift

**Design review · 2026-12-13.** At the Great Library of the Abyss, choose a Starpath for the upgrade you want. If you need an Electrical Component for the boots, try the Hunt at **The Wrong Standard**. Kill the dagger leaders to send their escorts away. Keep track of the couriers left behind as the next pack arrives. If you have already finished the boots, you might prefer a second loadout or save Star Remnants for a change to your build.

**Decided.** Keep ordinary loot and confirmed combat earnings on a failed or abandoned run. Only sealing the Wound earns the bonus. A revival stays in the same run. [Basic I is free](https://github.com/alkimiya-works/celestial-path/issues/16#issuecomment-7654562482). Opening above I spends one ticket once, including the last one. Optional investment is separate. Replace a spent last ticket through a lower tier. All tickets, points, Star Remnants, progression, offers and receipts belong exclusively in the external profile. Never put them in the campaign save.

**On hold.** The [v4 reward draft](data/rewards.json) uses revision `overlap.2` with objectives v5 and tiers and modifiers v4. Withhold stale previews and preserve historical earnings under their original run IDs. Its live allowlist is empty. All 28 combinations, all prices, ticket yields, aid limits, actor effects, item delivery and receipt recovery need further evidence. The [engine contract](ENGINE_CONTRACT.md) describes an earlier milestone. The [December 13 decision on CP-Q16](https://github.com/alkimiya-works/celestial-path/blob/0e5d1361943bb78ec2cd3e00e45e9f8ea75c8873/PLAN.md#6-open-questions) leaves inventory versus ground open pending #19.

## Choose before entry

The [site names](https://github.com/alkimiya-works/celestial-path/blob/d8e8530f4d67a42ac8112cdffcfc3ed7d17155c6/design/data/tilesets.json) are provisional references only. Do not inherit #34's old placements, bosses or clearance assumptions. Each row covers two [ordinary schedules](https://github.com/alkimiya-works/celestial-path/blob/4ff4631426b5c0d7a7c5ef054f14ee65c076f1a6/design/OBJECTIVES.md) and two mutually exclusive editions. A player choosing a material sees one family and a quantity roll. A socket edition offers one loose item with a rank roll. Neither changes ordinary drops.

| Site | Tier | Objective | Required risk | Material | Socket |
| --- | --- | --- | --- | --- | --- |
| The First Gap | I | Purge | standard | Scale | Destruction |
| Names in the Mire | I | Hunt | standard | Component | Insight |
| Borrowed Colors | II | Twisted Alliance | standard | Component | Destruction |
| The Short Way Back | II | Twisted Alliance | standard | Component | Insight |
| The Empty Watch | III | Purge | standard | Scale | Destruction |
| The Wrong Standard | IV | Hunt | higher | Component | Insight |
| The Last Landing | V | Purge | higher | Scale | Destruction |

**One prospective stack per eligible seal.** Read each cell as percentages for ×1 / ×2 / ×3 material or rank I / II / III of one socket family. Guaranteed targeting assumes approval, successful dispatch and an actual receipt. Unmatched distributions such as standard V Purge are comparisons only. Fortification has no card. No seed, Poison, knowledge, quest item, custom item, boss or elite bonus enters this pool. [A single-boss mission](https://github.com/alkimiya-works/celestial-path/issues/41) needs its own separate design.

| Band | Purge | Hunt | Twisted Alliance |
| --- | --- | --- | --- |
| I standard | 93/6/1 | 88/10/2 | 86/12/2 |
| II standard | 86/12/2 | 81/16/3 | 79/18/3 |
| III standard | 79/18/3 | 74/22/4 | 72/24/4 |
| IV standard | 72/24/4 | 67/28/5 | 65/30/5 |
| IV higher | 64/29/7 | 59/33/8 | 57/35/8 |
| V standard | 65/30/5 | 60/34/6 | 58/36/6 |
| V higher | 57/35/8 | 52/39/9 | 50/41/9 |

Use [#31's legal geometries](https://github.com/alkimiya-works/celestial-path/blob/a715170cda0c68c0053b6a02f31088ee01f5ccd9/design/TIERS.md#roll-once-before-entry) after all exclusions and spacing checks. A star means higher risk. R is distance to pack centre, S is circle radius, both in metres.

| Tier | Legal (R, S) |
| --- | --- |
| I | (16, 10) |
| II | (15, 10), (18, 10) |
| III | (16, 9), (16, 11) |
| IV | (14, 9)★, (17, 11), (17, 12) |
| V | (13, 9)★, (18, 11), (18, 12)★, (19, 11)★ |

Match each legal integer triple `[tier, R, S]` exactly once in [modifiers](https://github.com/alkimiya-works/celestial-path/blob/a715170cda0c68c0053b6a02f31088ee01f5ccd9/design/data/modifiers.json). The eight `risk.standard` and four `risk.higher` entries are exhaustive. Reject gaps, duplicates, conflicts and extras. There is no default. The higher rows already include the single −8/+5/+3 percentage point adjustment. Paying on II or III cannot change risk. Never combine editions or stack bonuses. Dynamic placement can still veto any pair.

**Offer identity.** Keep 28 logical keys `(site, variant, edition)`. The site fixes the objective. Filter by tier and card risk before drawing a layout with equal weight in numeric R/S order. The seven rows in the site table admit 1, 1, 2, 2, 2, 1 and 3 candidate pairs respectively. Across both routes that gives **24 site/route/layout combinations** (16 standard, eight higher), or **48 with edition**. Of those, 24 need selective withdrawal and 12 offer components. No layout adds a roll. No approved pair means no opening.

**Restoring a preview.** Borrowed Colors (`sunrise`) II 15/10 and 18/10 share odds. Substituting one for the other invalidates the saved preview even with both hashes unchanged. Reject at load and before debit. Preserve the original run ID, spend, earnings and any seal. A changed index cannot repair the substitution. Check 48 ordered swaps (three two-pair sites × four offers × two swaps plus one three-pair site × four offers × six swaps).

### Starpath preview

> **The Wrong Standard · IV · Hunt · Higher risk**<br>
> Converging · of Close Ranks · 14 m / 9 m<br>
> Defeat 72 leaders and 184 couriers. Up to 64 escorts can withdraw.<br>
> Six marked groups · Separate linked enemies or meet a rush in an open lane.<br>
> One ticket · No additional investment · Test limit 1,800 s elapsed<br>
> **On seal** · Electrical Component ×1 59% · ×2 33% · ×3 8%<br>
> **Open Starpath unavailable** · Placement, marked effects and item eligibility need verification.

Use the [single Atlas star chart](https://github.com/alkimiya-works/celestial-path/blob/8c9089e8bacd05d9d9f446f1f2c754f34335791b/design/ATLAS_MAP.md). Show no terrain or campaign pins. Previewing or returning spends nothing. Show effect cues and counters before damage. A mark belongs to its group through overlap. Rush and Chorus remain unsupported. No extra reward for fighting them.

The [#44 goal](https://github.com/alkimiya-works/celestial-path/issues/44) is a native **Constellation** page as the fourth Skills subtab after Kliff, Damiane and Oongka. Check it with overlay rendering off. Keep the original graphs and points intact. No third-party technique or extra skill graph. Keep the [working Atlas overlay](https://github.com/alkimiya-works/celestial-path/issues/44#issuecomment-7655797062) available until the native flows pass independently. Until then, the Atlas overlay should offer the same Constellation preview, confirmation and cancellation with the same external balance. Switching views must preserve the offer and cannot spend or pay twice.

## Combat earnings and the sealing bonus

**Proposal for testing.** Freeze N equal-weight goals on valid entry. In the C trial, earn a quarter, a quarter, a half and one Star Remnant when the count of proven goals first reaches 25%, 50%, 75% and 100%. This moves half the income to final proof while preserving earlier earnings. It pays less for honest halfway losses. Compare [#46's controls](https://github.com/alkimiya-works/celestial-path/blob/37bb8f7dcf655d2b1e14f8c9b892157917b3cae5/design/PROGRESSION_TESTS.md#frozen-objective-predicates) before choosing a rule. No production rate is set.

| Trial | Increment at 25 / 50 / 75 / 100% | Retained on failure at 40% | At 50% | At full proof before seal |
| --- | --- | ---: | ---: | ---: |
| A | 1 / 0 / 1 / 0 | 1 | 1 | 2 |
| B | 0 / 1 / 1 / 0 | 0 | 1 | 2 |
| C | 0.25 / 0.25 / 0.50 / 1 | 0.25 | 0.50 | 2 |

Use integer quarters for C. Multiply balances, prices, investments and seal amounts by four for the comparison. No new currency. Test `100 × proven ≥ threshold × N` without rounding down or paying by kill count.

Each route has 320 original slots in eight packs of 40, with ten groups of four per pack. The minimum deaths and maximum withdrawals go together. All 320 could also die. **Pack 8 pending** assumes earlier packs are resolved and every eligible survivor of the last pack is still awaiting departure at full proof.

| Route | Minimum deaths | Max withdrawals | N | First proof at 25 / 50 / 75 / 100% | Pack 8 pending |
| --- | ---: | ---: | ---: | --- | ---: |
| Purge | 320 | 0 | 80 | 20 / 40 / 60 / 80 | 0 |
| Hunt | 256 | 64 | 80 | 20 / 40 / 60 / 80 | 9 |
| Twisted Alliance | 256 | 64 | 55 | 14 / 28 / 42 / 55 | 6 |
| Crossroads | 320 | 0 | 80 | 20 / 40 / 60 / 80 | 0 |
| Dispatch | 280 | 40 | 80 | 20 / 40 / 60 / 80 | 9 |
| Broken Ranks | 280 | 40 | 65 | 17 / 33 / 49 / 65 | 6 |

Twisted Alliance has 48 sweeps and seven pacts. Broken Ranks has 60 sweeps and five pacts. On every route the first ten goals fall short of the first threshold. [Compare the paths to each threshold](REWARD_LOOP.md#when-is-it-worth-stopping).

1. **Freeze identity.** Bind each slot by ordinary run, pack, group, slot and spawn generation. Never reuse a run ID. A new pack, recovery or restarted application cannot create a second version of the same earning. Hold early evidence until the original request binds. Ignore foreign, duplicate, retired and stale evidence.
2. **Resolve goals.** Count each designated true death once regardless of killer, even a fall before contact. Player kills are a separate statistic. A sweep goal needs every bandit in its group. A Hunt goal needs every leader and courier in its group. A leader can release only that group's escorts. All pact groups within **one pack** share a goal. Defeat every Hernand soldier or every raider across those groups. Partial sides never combine across packs. Both sides dying together still give one goal. Separate sweeps in that pack still count.
3. **Process a whole update.** Before a committed seal, abort, exhausted aid, timeout, declared boundary failure and interruption take priority in that order over new proof. Otherwise apply true deaths first, then confirmed departures. Wait for the whole pack to bind before requesting withdrawals. Real death before removal wins a simultaneous leave. Mere disappearance, cleanup, withdrawal, an escort, companion, body or failed spawn cannot earn. Keep a refused or missing slot unresolved. Never shrink N after a plan cut.
4. **Bank all crossed thresholds once.** Settle each goal by run, pack and group, using one pact identity in that pack. Sum across overlapping packs in any order. Record each crossing as `(ordinary, run, threshold_pct)` against the immutable trial, plan and supporting slots. In Hunt, 19 goals plus one courier still alive in a partial group pays zero in C. A different group can reach 20 first and bank one quarter. The older courier later makes 21 without repeating that payment. Abort before 20 leaves zero, abort just after keeps one quarter. The first pack alone never earns. Separate uncertain evidence from spendable funds. Reconcile only matching pre-stop pending events, even after abandonment. New post-stop work never earns or seals.
5. **Recover or stop.** A recoverable fall blocks new packs and sealing. Preserve enemies, defeated slots, withdrawals, costs, effects and earned credits. Continue accounting for real evidence. Alustin and White Crow would revive the player near the current fight inside the same rift. Spend aid once on safe recovery. Unsafe recovery interrupts. A simultaneous recoverable fall and last objective holds the seal until safe recovery. This ordering needs #22 and CHII review.
6. **Seal once.** All packs must bind, all goals resolve and every primary die or verifiably depart. Account for owned dependents and clear all requests, queued replacements and recovery holds. Finish cleanup before safe return. Commit under `(ordinary, run)` with zero boss requests. Without pending work a final sweep seals in the proof update. With a pending departure or recovery, even 100% proof can precede a late abort. Keep both earned units, pay no bonus and issue no completion request. A later abort cannot undo a committed seal. Never introduce an extra delay.

**Replacement during overlap.** The [guard](https://github.com/alkimiya-works/celestial-path/issues/48) can act before the last pack. Reserve the original slot and keep its role, pact, mark and spent triggers. A genuine death before removal cancels the replacement and counts once. Confirmed guard removal earns nothing and cannot release a leader’s escorts. Bind the new generation to the same obligation. Reject late evidence from the retired actor. Cancel an unissued replacement for a now-spared slot with confirmed departure. Resolve any in-flight bind, withdrawal and dependents. After 48 replacements, disappearance without proof still blocks success. Keep Abort and all earnings available.

### Rift sealed

[Independent receipt test](https://github.com/alkimiya-works/celestial-path/issues/42) with illustrative amounts only. Start at 10, invest 4 once and earn 2. A revival, duplicate callback, abandonment or final failure leaves **8**. In a separate outcome add 6 only on sealing for **14**. In C the halfway loss leaves **6.5**, compared with **7** for A and B.

> **Rift sealed** · Earned 2 · Sealing bonus 6 · Available 14<br>
> Ordinary loot · View pickups<br>
> Completion item · Delivery unconfirmed · Check inventory

The external balance cannot prove an item arrived. An uncertain balance write holds new spending for reconciliation under #20 and #42. Keep prior earnings and history. Never repeat a debit, credit, bonus or vanilla dispatch to repair a different record.

## One clear, one request

**Before travel.** Under #17 and #36 match objective v5 by ordinary kind, ID, variant, route and resolved roster hashes. Freeze actual draw revision, mode, seed and ordered marks, content/build, field, site and transform, tier and affixes, geometry, test limit, aid, prices, credit trial, goal identities and unit scale. Bind reward revision, risk, edition, ordered names, counts, odds, delivery mode and approvals. Revalidate on load and entry. Any changed, unknown or unsupported outcome blocks the whole offer before spending. Removing components blocks material offers at Stonemire, both II sites and Red Mountain. Missing selective departure blocks both editions for those four sites. Explain any gap in the route back from free I under #35. Never substitute or reroll.

**At commitment.** Only a separately eligible seal could draw one uniform integer 0–99. For higher IV Hunt, 0–58 gives one component, 59–91 gives two and 92–99 gives three. Journal the outcome and close dispatch durably before making the single call. A crash between those steps could forfeit the stack. Keep pickup, delivery intent and receipt records separate. Never pay from history, restored backups, reloads, callbacks or retries. This needs durable evidence across profile and save rollback. Without a surviving independent record, a rollback that erased all traces may be undetectable. No recovery guarantee.

| Evidence from the selected mode | Player receipt | What remains |
| --- | --- | --- |
| Exact attributable inventory gain | Received this session · show item and confirmed count | Verify persistence separately |
| Final refusal and zero change | No delivery · Inventory full, if that cause is known | No retry |
| Delayed, missing, conflicting or partial evidence | Delivery unconfirmed · Check inventory | Show only proven quantities. Correct the original receipt on reliable late proof |
| Ground object created | Awaiting collection, if visible and reachable | Creation alone proves no pickup |
| Inventory 7 → 8, process exits before the next MainField save, old save reloads with 7 | Session gain may be lost | External seal can survive. No automatic replacement |

[#19](https://github.com/alkimiya-works/celestial-path/issues/19) must resolve automatic inventory versus ground. Neither path is approved. The maintainer reports floating and hard-to-see drops. Test ground only in lootable `RoguelikeField`, separately selected before entry. Check visibility, height, collection and safe return. Never issue both grants or promise a fallback. [#33](https://github.com/alkimiya-works/celestial-path/issues/33) needs exact attribution. A successful call, total count, unrelated pickup or profile entry cannot establish receipt alone. In the unsaved example a real player may also have spent the item. A lower count by itself cannot diagnose loss.

### Item review

The [existing archive research](REWARD_RESEARCH.md) and [survey assertions](../analysis/design/survey_rewards.py) distinguish three cases. Knowledge 0/0, a stack limit and even a future successful engineering control cannot prove safe equipment, charge, usability, access, receipt or persistence. The local engine plan at `ea355c8` records a change to stage-chart GiveItem in dev.4, included in dev.7. The old CreateItem payload is retired. A build and deployment provide no proof of item state or persistence. The configured `Spider_Poison` is a test control only.

| Scope | Item type | Stack | Charge type | Equipment hash | Next evidence |
| --- | ---: | ---: | ---: | --- | --- |
| `Spider_Poison` control only | 31 | 99 | 0 | zero | One request and exact receipt |
| Electrical Component and Aeserion's Scale | 103 | 50 | 2 | zero | Independent natural and granted state, sealing, crafting, extraction and unlock checks |
| Nine loose Abyss Gear candidates | 74 | 50 | 2 | nonzero | Separate equipment review of every rank, fitting, removal, stack and fusion |

Keep all candidates held. #38 must verify acquisition, recipe and service prerequisites, charge and indirect quest or knowledge effects. A single rank cannot clear a family. No equipment instance creation, blueprint, missing ingredient or new knowledge grant. [PoC 2](../reports/poc2-live-verification-2026-12-12.md#3-tester-observations-in-game) showed Silver Ore on the ground. It did not verify automatic inventory, persistence of a granted item or a safe fallback.

## Time to an upgrade

On higher V Purge one Destruction III takes **2.829093** expected verified receipts with fusion available, versus **3.037125** for the standard comparison. The advantage disappears above 7.35% extra time per receipt. After ten higher receipts, a player needing one III has 11.90 expected spare rank-I equivalents. A capped player can get no useful gain at all. Compare [losses, retries, recovery and crafting](REWARD_LOOP.md#supply-failure-and-the-first-useful-result) against dedicated vanilla routes. Even one ordinary component per 100 deaths would give an expected 2.56 for Hunt with all 64 withdrawals or 3.20 with none. Either exceeds the mean higher IV completion grant of 1.49. That sensitivity example establishes no drop rate.

**Actual time, engagement and value per active hour are unknown.** The [pacing record](https://github.com/alkimiya-works/celestial-path/blob/4ff4631426b5c0d7a7c5ef054f14ee65c076f1a6/design/DENSITY.md) and [placement follow-up](https://github.com/alkimiya-works/celestial-path/issues/37#issuecomment-7657221098) supersede the 24/2 controls. The local `ea355c859d0d71e33777934f9dab3c8c43c57427` plan, density report addenda and INI document the configurable 0.4.0-dev.7 deployment. No live measurement for this build was found in those reports or subsequent issue updates. The old 238 control took 328.3 s before its boss and 360.0 s total. The 300 control had 294 deaths and six gone by 514.4 s, then finished at 535.3 s. Both peaked at 26. Neither predicts active time or performance at 60. Retire seconds-per-death estimates. Aim for at least 300 active seconds and record actual contacts independently without a 300-enemy ceiling. Honour fast victories without delays, extra kills or HP padding.

## First test for the maintainer

Only the maintainer runs live tests, after approval, full save backup, cloud isolation and a dedicated test slot. Record build, content, profile, inventory and campaign state. Stop on unsafe placement, unknown ownership, lost evidence, state leakage, duplicate payment or return failure.

1. **Start with grants and progression independently disabled.** Verify zero dispatches even on success. The density harness defaults to `Boss=1`. Explicitly select `Boss=0` and verify zero boss requests. Stop unless suppression and safe return work. Test the last proof, departure and settlement just before, at and after the deadline. Abort, exhausted aid or timeout must prevent a same-update seal. Combat and Density have separate configurable 900 s and 1,800 s limits. Tier limits are experiments.
2. **Check overlap.** Start with two packs and an abort. Use one of six rotating directions per pack, centre 16 m out and ring radius 10 m. Forty requests at 150 ms intervals span 5.85 s nominally. Recheck movement, landings and retreat throughout. Packs 2 through 8 require resolved binds, 96 free tracker entries of 1,024, 2,000 ms since the last prior request and at most 20 earlier occupants combined. Include living primaries awaiting departure and queued replacements without counting the same slot twice. Test 19+1 vs 20+1, 95/96 entries, 1,999/2,000 ms, and a positive sample below 15 fps holding only while occupied. Zero is a missing sample. Test up to 60 living primaries, logging dependents, bodies, refusals and replacement load separately. Try ten full packs (400) separately as stress only, with no earning or admission entitlement.
3. **Verify the ledger.** Test a lingering courier, mixed partial pact sides, late bind, death before leave, withdrawal, missing actor, duplicate and foreign evidence. Abort just before and after each threshold, at full proof pending departure and during recovery. Repeat after restart with the original layout, then a different legal pair of the same risk. Test a guard replacement before and after withdrawal and ignore stale callbacks. Compare successful revival near the same fight with exhausted aid and unsafe recovery. Check free I, one ticket on II–V, one possible investment, original earnings and at most one bonus. Keep boss missions separate. Require safe MainField return.
4. **Run the [isolated controls](../analysis/design/fixtures/pr32/historical_grant.json)** only after #19 clears the delivery test path. Use fresh runs in RoguelikeField with seven units each. The historical `ticket` field is a 0–99 draw, unrelated to admission. Draw 45 at 45% requests ×1 for eight, draw 44 requests ×2 for nine. Check full bag, 98/99 with two requested and no free slot, unrelated pickup, delayed, partial and repeated evidence. Compare visible, obscured and airborne ground results in separate runs. Test exit before save, then a separate save in MainField, reload, uninstall and reload. Require normal item use, no quest or knowledge change and no retry. Repeat separately for authorized materials at 49/50 and every approved rank before considering an offer.
5. **Measure payoff.** Compare two sets of ten starts per tested route with native acquisition, a second loadout and a capped one. Include faster builds, failures, ordinary pickups, ticket recovery, duplicate items, extraction, crafting fees and actual time to a useful change. Timecode each crossing, final death, pending binds and dependents, leave request and confirmation, recovery, Abort availability and input, terminal, settlement and next entry. Distinguish a pending state from a usable exit. Hold dominant shortcuts, unreadable effects and inaccessible sites for redesign. CHII owns joint review of site, layout, build, plan and reward.

## Reproduce

Use standard-library Python 3.14 from the checkout root. No archive access, Git history or network is needed.

```powershell
python -IB -X utf8 -m json.tool design/data/rewards.json
python -IB -X utf8 analysis/design/check_rewards.py
python -IB -X utf8 analysis/design/check_reward_loop.py
python -IB -X utf8 analysis/design/survey_rewards.py
```

The checks prefer each actual file in `design/data`. Missing drafts print **FIXTURE** and use [the local excerpts](../analysis/design/fixtures/pr32/README.md). Stale or invalid supplied inputs fail. The survey command above checks recorded criteria only. A new archive survey requires an explicit game path and is outside these checks.

**Optional observations.** Run `python -IB -X utf8 analysis/design/check_reward_loop.py --observations runs.json` with a local file using the [#46 format](https://github.com/alkimiya-works/celestial-path/blob/37bb8f7dcf655d2b1e14f8c9b892157917b3cae5/design/PROGRESSION_TESTS.md#density-and-measurement). Supply `schema_version` 1, `source` "footage" and a nonempty `runs` list. Each row needs a unique string `run`, cohort `arm` (site, route, build, risk, price, exit), `result` (seal, fail or abandon), positive `elapsed_s`, ordered disjoint `active_intervals_s` pairs and `engaged_primary_ids` as strings. Enter confirmed nonnegative integers `earned`, `seal_bonus`, `fee` and ordinary `pickups`. For C specify `marks_per_unit` 4 and enter currency in quarters. Other rows default to 1. Never scale pickups.

Use timecoded footage only. Count each bound primary's first reachable live exchange once, including before withdrawal. A spawn, death or load log alone proves no contact. Exclude loading, idle, recovery downtime and setup from active intervals. Report elapsed cost separately. Exclude ambiguous evidence, keep unknown samples unknown and group results by arm and outcome. The importer cannot verify the footage. Include failed and replacement runs when comparing total costs.
