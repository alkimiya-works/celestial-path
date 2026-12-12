# Rewards for sealing a rift

**Design review · 2026-12-13.** At the Great Library of the Abyss, choose a Starpath for the upgrade you want. If you need an Electrical Component for the boots, try the Hunt at **The Wrong Standard**. Kill the dagger leaders to send their escorts away. Keep track of the couriers left behind as the next pack arrives. If you have already finished the boots, you might prefer a second loadout or save Star Remnants for a change to your build.

**Decided.** Keep ordinary loot and confirmed combat earnings on a failed or abandoned run. Only sealing the Wound earns the bonus. A revival stays in the same run. [Basic I is free](https://github.com/alkimiya-works/celestial-path/issues/16#issuecomment-7654562482). Opening above I spends one ticket once, including the last one. Optional investment is separate. Replace a spent last ticket through a lower tier. All tickets, points, Star Remnants, progression, offers and receipts belong exclusively in the external profile. Never put them in the campaign save.

**On hold.** The [v4 reward draft](data/rewards.json) adds revision `overlap.1`, explicit card risk and a trial earning schedule. Its live allowlist is empty. All 28 combinations, all prices, ticket yields, aid limits, actor effects, item delivery and receipt recovery need further evidence. The [engine contract](ENGINE_CONTRACT.md) describes an earlier milestone. The [December 13 decision on CP-Q16](https://github.com/alkimiya-works/celestial-path/blob/0e5d1361943bb78ec2cd3e00e45e9f8ea75c8873/PLAN.md#6-open-questions) leaves inventory versus ground open pending #19.

## Choose before entry

The [site names](https://github.com/alkimiya-works/celestial-path/blob/87b6b29b44c58b1489ccd02972ca8cac3164c42b/design/data/tilesets.json) are provisional references only. Do not inherit #34's old placements, bosses or clearance assumptions. Each row covers two [ordinary schedules](https://github.com/alkimiya-works/celestial-path/blob/9988277d6ee510a8ab6ea6c23e29dfdf5b6d8bef/design/OBJECTIVES.md) and two mutually exclusive editions. A player choosing a material sees one family and a quantity roll. A socket edition offers one loose item with a rank roll. Neither changes ordinary drops.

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

Use [#31's legal geometries](https://github.com/alkimiya-works/celestial-path/blob/3aaf075e879865d4170570fe2c74aadd1d57bcf7/design/TIERS.md#roll-once-before-entry) after all exclusions and spacing checks. A star means higher risk. R is distance to pack centre, S is circle radius, both in metres.

| Tier | Legal (R, S) |
| --- | --- |
| I | (14, 6) |
| II | (13.5, 6), (16, 6) |
| III | (14, 5.5), (14, 6.25) |
| IV | (13, 5.5)★, (16, 6.5), (16, 7) |
| V | (12.5, 5.5)★, (17, 7.5), (18, 7.5)★, (18, 8)★ |

Only R ≤ 13 or R + S ≥ 25 earns the single −8/+5/+3 percentage point adjustment. The table already includes it. An experimental investment on II or III cannot change item risk. Reject a risk mismatch, even when the geometry would be legal for a different card. Never choose both editions or stack bonuses.

### Starpath preview

> **The Wrong Standard · IV · Hunt · Higher risk**<br>
> Converging · of Close Ranks · 13 m / 5.5 m<br>
> Defeat 67 leaders and 171 couriers. Up to 62 escorts can disappear on withdrawal.<br>
> Six marked groups · Separate linked enemies or meet a rush in an open lane.<br>
> One ticket · No additional investment · Test limit 1,800 s elapsed<br>
> **On seal** · Electrical Component ×1 59% · ×2 33% · ×3 8%<br>
> **Open Starpath unavailable** · Placement, marked effects and item eligibility need verification.

Use the [single Atlas star chart](https://github.com/alkimiya-works/celestial-path/blob/37ddca2803f0629e4510b01b3c33ac0b00f7f63b/design/ATLAS_MAP.md). Previewing or returning spends nothing. Show effect cues and counters before damage. A mark belongs to its group through overlap. Rush and Chorus remain unsupported. No extra reward for fighting them.

The [#44 goal](https://github.com/alkimiya-works/celestial-path/issues/44) is a native **Constellation** page as the fourth Skills subtab after Kliff, Damiane and Oongka. Check it with overlay rendering off. Keep the original graphs and points intact. No third-party technique or extra skill graph. Keep the [working Atlas overlay](https://github.com/alkimiya-works/celestial-path/issues/44#issuecomment-7655797062) available until the native flows pass independently. The proposed Constellation page in the overlay reads the same external balance and offers the same preview, confirmation and cancellation. Switching views must preserve the offer and cannot spend or pay twice.

## Combat earnings and the sealing bonus

**Proposal for testing.** Freeze N equal-weight goals on valid entry. In the C trial, earn a quarter, a quarter, a half and one Star Remnant when the count of proven goals first reaches 25%, 50%, 75% and 100%. This moves half the income to final proof while preserving earlier earnings. It pays less for honest halfway losses. Compare [#46's controls](https://github.com/alkimiya-works/celestial-path/blob/37bb8f7dcf655d2b1e14f8c9b892157917b3cae5/design/PROGRESSION_TESTS.md#frozen-objective-predicates) before choosing a rule. No production rate is set.

| Trial | Increment at 25 / 50 / 75 / 100% | Retained on failure at 40% | At 50% | At full proof before seal |
| --- | --- | ---: | ---: | ---: |
| A | 1 / 0 / 1 / 0 | 1 | 1 | 2 |
| B | 0 / 1 / 1 / 0 | 0 | 1 | 2 |
| C | 0.25 / 0.25 / 0.50 / 1 | 0.25 | 0.50 | 2 |

Use integer quarters for C. Multiply balances, prices, investments and seal amounts by four for the comparison. No new currency. Test `100 × proven ≥ threshold × N` without rounding down or paying by kill count.

| Route | Packs | Role groups | N | Required counts at 25 / 50 / 75 / 100% | Possible final departures pending |
| --- | --- | ---: | ---: | --- | ---: |
| Purge | 9 × 24 + 22 | 60 | 60 | 15 / 30 / 45 / 60 | 0 |
| Crossroads | 10 × 24 + 20 | 65 | 65 | 17 / 33 / 49 / 65 | 0 |
| Hunt | 12 × 24 + 12 | 75 | 75 | 19 / 38 / 57 / 75 | 9 |
| Dispatch | 12 × 24 + 12 | 75 | 75 | 19 / 38 / 57 / 75 | 9 |
| Twisted Alliance | 12 × 24 + 12 | 75 | 56 | 14 / 28 / 42 / 56 | 6 |
| Broken Ranks | 12 × 24 + 12 | 75 | 63 | 16 / 32 / 48 / 63 | 6 |

1. **Freeze identity.** Bind each slot by ordinary run, pack, group, slot and spawn generation. Never reuse a run ID. A new pack, recovery or restarted application cannot create a second version of the same earning. Hold early evidence until the original request binds. Ignore foreign, duplicate, retired and stale evidence.
2. **Resolve goals.** Count each designated true death once regardless of killer, even a fall before contact. Player kills are a separate statistic. A sweep goal needs every bandit in its group. A Hunt goal needs every leader and courier in its group. A leader can release only that group's escorts. All pact groups within **one pack** share a goal. Defeat every Hernand soldier or every raider across those groups. Partial sides never combine across packs. Both sides dying together still give one goal. Separate sweeps in that pack still count.
3. **Process a whole update.** Before a committed seal, abort, exhausted aid, timeout, declared boundary failure and interruption take priority in that order over new proof. Otherwise apply true deaths first, then confirmed departures. Wait for the whole pack to bind before requesting withdrawals. Real death before removal wins a simultaneous leave. Mere disappearance, cleanup, withdrawal, an escort, companion, body or failed spawn cannot earn. Keep a refused or missing slot unresolved. Never shrink N after a plan cut.
4. **Bank all crossed thresholds once.** Settle each goal by run, pack and group, using one pact identity in that pack. Sum across overlapping packs in any order. Record each crossing as `(ordinary, run, threshold_pct)` against the immutable trial, plan and supporting slots. In Hunt, 18 goals plus one courier still alive in a partial group pays zero in C. A different group can reach 19 first and bank one quarter. The older courier later makes 20 without repeating that payment. Abort before 19 leaves zero, abort just after keeps one quarter. The first pack alone never earns. Separate uncertain evidence from spendable funds. Reconcile only matching pre-stop pending events, even after abandonment. New post-stop work never earns or seals.
5. **Recover or stop.** A recoverable fall blocks new packs and sealing. Preserve enemies, defeated slots, withdrawals, costs, effects and earned credits. Continue accounting for real evidence. Alustin and White Crow would revive the player near the current fight inside the same rift. Spend aid once on safe recovery. Unsafe recovery interrupts. A simultaneous recoverable fall and last objective holds the seal until safe recovery. This ordering needs #22 and CHII review.
6. **Seal once.** All packs must bind, all goals resolve and every primary die or verifiably depart. Account for dependents and clear all requests and recovery holds. Commit under `(ordinary, run)` with zero boss requests. Without pending work a final sweep seals in the proof update. With a pending departure or recovery, even 100% proof can precede a late abort. Keep both earned units, pay no bonus and issue no completion request. A later abort cannot undo a committed seal. Never introduce an extra delay.

### Rift sealed

[Independent receipt test](https://github.com/alkimiya-works/celestial-path/issues/42) with illustrative amounts only. Start at 10, invest 4 once and earn 2. A revival, duplicate callback, abandonment or final failure leaves **8**. In a separate outcome add 6 only on sealing for **14**. In C the halfway loss leaves **6.5**, compared with **7** for A and B.

> **Rift sealed** · Earned 2 · Sealing bonus 6 · Available 14<br>
> Ordinary loot · View pickups<br>
> Completion item · Delivery unconfirmed · Check inventory

The external balance cannot prove an item arrived. An uncertain balance write holds new spending for reconciliation under #20 and #42. Keep prior earnings and history. Never repeat a debit, credit, bonus or vanilla dispatch to repair a different record.

## One clear, one request

**Before travel.** Under #17 and #36 match objective v4 by ordinary kind, ID, variant, route and resolved roster hashes. Freeze actual draw revision, mode, seed and ordered marks, content/build, field, site and transform, tier and affixes, geometry, test limit, aid, prices, credit trial, goal identities and unit scale. Bind reward revision, risk, edition, ordered names, counts, odds, delivery mode and approvals. Revalidate on load and entry. Any changed, unknown or unsupported outcome blocks the whole offer before spending. Removing components blocks both II material choices and the IV material choice. Missing selective departure also blocks both editions for those sites. Explain any gap in the route back from free I under #35. Never substitute or reroll.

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

The [existing archive research](REWARD_RESEARCH.md) and [survey assertions](../analysis/design/survey_rewards.py) distinguish three cases. Knowledge 0/0, a stack limit and even a future successful engineering control cannot prove safe equipment, charge, usability, access, receipt or persistence. CP-Q16 still identifies a partly inferred 369-byte inventory payload. Require #19 validation of the full item state or an independently validated native reward path before testing.

| Scope | Item type | Stack | Charge type | Equipment hash | Next evidence |
| --- | ---: | ---: | ---: | --- | --- |
| `Spider_Poison` control only | 31 | 99 | 0 | zero | One request and exact receipt |
| Electrical Component and Aeserion's Scale | 103 | 50 | 2 | zero | Independent natural and granted state, sealing, crafting, extraction and unlock checks |
| Nine loose Abyss Gear candidates | 74 | 50 | 2 | nonzero | Separate equipment review of every rank, fitting, removal, stack and fusion |

Keep all candidates held. #38 must verify acquisition, recipe and service prerequisites, charge and indirect quest or knowledge effects. A single rank cannot clear a family. No equipment instance creation, blueprint, missing ingredient or new knowledge grant. [PoC 2](../reports/poc2-live-verification-2026-12-12.md#3-tester-observations-in-game) showed Silver Ore on the ground. It did not verify automatic inventory, persistence of a granted item or a safe fallback.

## Time to an upgrade

On higher V Purge one Destruction III takes **2.829093** expected verified receipts with fusion available, versus **3.037125** for the standard comparison. The advantage disappears above 7.35% extra time per receipt. After ten higher receipts, a player needing one III has 11.90 expected spare rank-I equivalents. A capped player can get no useful gain at all. Compare [losses, retries, recovery and crafting](REWARD_LOOP.md#supply-failure-and-the-first-useful-result) against dedicated vanilla routes. Even one ordinary component per 100 deaths would add 2.38 on a 238-death test, more than the mean IV completion grant. That sensitivity example establishes no drop rate.

**Actual time, engagement and value per active hour are unknown.** The [density report](https://github.com/alkimiya-works/celestial-path/blob/9d82509b8932661ecb21b0e7bc0f00114bb7b51a/reports/density-test-build-2026-12-13.md) covers offline tests and deployment. Neither #13 nor #37 supplies measured ordinary routes. Retire the historical 1.95 seconds per death. The 238 and 300 volumes test load. Aim for at least 300 active seconds and 100–300 distinct primary opponents actually engaged on efficient and typical clears. Honour every legitimate fast win. Review future layouts without waits, extra kills or HP padding.

## First test for the maintainer

Only the maintainer runs live tests, after approval, full save backup, cloud isolation and a dedicated test slot. Record build, content, profile, inventory and campaign state. Stop on unsafe placement, unknown ownership, lost evidence, state leakage, duplicate payment or return failure.

1. **Start with grants independently disabled.** Verify zero dispatches on every path including success. The [harness](https://github.com/alkimiya-works/celestial-path/blob/0e5d1361943bb78ec2cd3e00e45e9f8ea75c8873/source/CelestialPath.ini) defaults to `Boss=1`. Explicitly test ordinary runs with `Boss=0`. The [reward step](https://github.com/alkimiya-works/celestial-path/blob/0e5d1361943bb78ec2cd3e00e45e9f8ea75c8873/source/combat_loop.c#L2011-L2047) can call payout before checking death and timeout. Skipping a boss proves neither suppression nor success. If grant-off cannot be demonstrated, stop. Test last proof, last departure and reward work exactly at the deadline and on either side. Demand zero premature dispatches, including when abort or exhausted aid wins. The configurable defaults are 900 s for Combat and 1,800 s for Density. Tier limits are separate experiments.
2. **Check overlap.** Compare one pack, two overlapping packs, 50–100 primaries and the larger trials. A density pack admits up to 24 primaries together from **one** of six rotating directions. Default R/S is 14/6 m with 150 ms between requests. Use a 24-position circle even for the tail. A group is a smaller role unit. Before the next pack require tracker room for twice its actual size plus 16, at least two seconds since the previous sequence finished spawning and at most two live earlier primaries combined. With live primaries, only a positive FPS sample below 15 delays for frame rate. Zero means no sample. Test 26 live primaries, counting companions and bodies separately. These are configurable harness conditions. No pack admission proves credit, contact or departure.
3. **Verify the ledger.** Test a lingering courier, mixed partial pact sides, late bind, death before leave, withdrawal, missing actor, duplicate and foreign evidence. Abort just before and after each threshold, at full proof pending departure and during recovery. Repeat after restart. Compare successful revival near the same fight with exhausted aid and unsafe recovery. Check one ticket, one possible investment, original earnings and at most one bonus. Keep boss missions separate. Require safe MainField return.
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
