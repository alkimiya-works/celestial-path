# Testing a developed build

**Offline study · 2026-12-13.** Read the [player proposal](PROGRESSION.md) first. Every price, chance, receipt and wall-time budget in this study is hypothetical. There is no measured active time, contact count or earning rate for these builds. C reduces the cheap-reset incentive at the first three thresholds. It halves the income retained on a halfway failure and still leaves a [possible late exit](#can-a-player-leave-with-two-before-sealing). No payout schedule or offer has approval.

Run the [checker](../analysis/design/check_progression.py) from a clean checkout with standard-library Python 3.14. The default checks the [proposal data](data/progression.json), negative cases, ten computed result tables, the current v4 objective comparison and separate historical controls. `--pins` is a compatible spelling for the same offline checks. `--tables` prints the computations for review instead of comparing Markdown.

```sh
python -I analysis/design/check_progression.py
python -I analysis/design/check_progression.py --pins
python -I analysis/design/check_progression.py --tables
```

No Git objects, network, game, private paths or profile needed. See [review order](#review-order) for the distinction between historical fixtures and supplied checkout drafts.

## Same actions, different choices

Compare six-point builds on a fresh encounter with the technique slot empty. Each direct hit is 100. All four builds add five points to 25% base critical chance. Use 1.50× critical damage. **Three** and **Pair** sum one action across that many distinct targets. **Leader** and **Guarded** use four isolated attacks, the latter immediately after perfect guard. **Evade** sums the **Hits** fitting a 1.50 s opening after perfect evade. An action takes 0.52 s divided by its cadence factor. No movement, animation floor, interruption or mastery resource value is priced here.

| Build | Three | Pair | Leader | Guarded | Evade | Hits |
| --- | --- | --- | --- | --- | --- | --- |
| Crowd | 448.50 | 299.00 | 391.00 | 391.00 | 293.25 | 3 |
| Focus | 300.00 | 200.00 | 524.00 | 564.00 | 200.00 | 2 |
| Guard | 293.25 | 195.50 | 430.10 | 708.40 | 195.50 | 2 |
| Hybrid | 468.75 | 230.00 | 506.00 | 506.00 | 345.00 | 3 |

For Hybrid on three targets, each expected hit including its echo is `100 × (0.70 × 1.30 + 0.30 × 1.50 × 1.45)`. Against two targets Hybrid loses the echo. Crowd keeps it. Guard's four-hit case fits three seconds, but a missed guard falls from 708.4 to 430.1. A 100-unit guard cost would fall to 92. A perfect evade alone leaves Focus one action short. Equipping Counter moves that case from 200 to **424** with the third strike and one evade stack. Compare the same opening before spending. No phase skip is assumed.

**Critical crossover.** Without Certainty, four uninterrupted hits average `440 × (1 + 0.50p)` for total chance p. With exactly five convertible extra points they give `300 + 140 × 1.60 = 524`. The tie is **38.18%**. At 30% take 524 over 506. At 50% prefer 550 over 524. Switching after one, two or three direct hits forfeits 15, 30 or 45 expected damage at 30%, or 25, 50 or 75 at 50%. Only the primary fourth can crit in this trial. The conversion limit and applicability at the native ceiling need measurement.

**Bound.** Exhausting the 53 legal full allocations including mastery alternatives gives maxima of 468.75 on the three-target action and 708.40 on the guarded four hits under these assumptions. One keystone, one technique, no recursion. These bounds exclude the technique slot, future branches, movement and equipment changes. They establish no production power cap.

### Hunt at Stonemire

Match the [v4 seed 17 effect draw](https://github.com/alkimiya-works/celestial-path/blob/9988277d6ee510a8ab6ea6c23e29dfdf5b6d8bef/design/OBJECTIVES.md#matched-build-trials) on normal Hunt pack 6, group 2 (Rush). The leader has 400 assumed HP, the mace escort in slot 3 has 430 and each courier has 700. Use expected damage as a deterministic threshold proxy. Compare hitting the leader alone and all four together. Each cell gives **actions / seconds until leader falls / escort outcome**. This isolates action time. Mark effects, approach, acquiring a perfect guard, other groups and finishing both couriers are outside the comparison.

| Build | Leader only | After guard | All four | After guard on four |
| --- | --- | --- | --- | --- |
| Crowd | 5 / 2.50 / leaves | 5 / 2.50 / leaves | 3 / 1.50 / dies | 3 / 1.50 / dies |
| Focus | 4 / 2.08 / leaves | 4 / 2.08 / leaves | 4 / 2.08 / leaves | 4 / 2.08 / dies |
| Guard | 4 / 2.08 / leaves | 3 / 1.56 / leaves | 4 / 2.08 / leaves | 3 / 1.56 / dies |
| Hybrid | 4 / 2.00 / leaves | 4 / 2.00 / leaves | 3 / 1.50 / dies | 3 / 1.50 / dies |

Crowd saves one second by sweeping at the cost of the escort. Guard can isolate after a perfect guard in 1.56 s and still allow withdrawal. Waiting more than 0.52 s wipes out Guard's leader-only speed gain. Focus can let the escort leave even after unguarded overlap. Hybrid benefits from the overlap while retaining its four-hit leader option. Repeat on normal **Twisted Alliance**, pack 3, groups 2 and 3 (Chorus on 2), with four per side. Concentrating on one side can leave four alive. Hitting two per side leaves the pact open. Clearing both in the same update resolves one pact. Test whether Crowd and Hybrid still choose to spare one side. The other sixteen primaries stay live in the pact replay. On Hunt the checker carries two slots into pack 7, exercises one-use ownership through revival and rejects a stale generation. The action table is an isolated calculation. The scripted choices in #28 do not imply the same damage or survivor outcomes.

A confirmed leader fall plus two player courier kills means three objective deaths, two personal kills and one possible departure. Resolve matching deaths in the batch before retiring the escort. A simultaneous player kill of the escort adds one personal kill and removes that departure. Duplicate identities add nothing. A missing leader keeps the encounter open. Count a distinct bound primary from footage at first live exchange only. Keep contact, death, personal source and departure evidence separate.

## Density and measurement

**Current baseline.** [#27 settings](https://github.com/alkimiya-works/celestial-path/blob/0e5d1361943bb78ec2cd3e00e45e9f8ea75c8873/source/CelestialPath.ini), [gate and sequence](https://github.com/alkimiya-works/celestial-path/blob/0e5d1361943bb78ec2cd3e00e45e9f8ea75c8873/source/combat_loop.c) and [offline report](https://github.com/alkimiya-works/celestial-path/blob/9d82509b8932661ecb21b0e7bc0f00114bb7b51a/reports/density-test-build-2026-12-13.md) agree on these configurable defaults. The later test roster changes leave density unchanged.

- A **pack** brings up to 24 primaries from **one** direction, rotating through six around the player. The nominal centre is 14 m out. Members occupy a 6 m circle around it. A short pack uses the first positions at the full 24-slot spacing. Attempts are sequenced at the configured 150 ms interval. A **group** is a role unit within a pack. The test volumes are 238 = 9 × 24 + 22 and 300 = 12 × 24 + 12. Neither sets the number of objectives.
- Before the next pack, require room for twice its size plus 16 tracker entries. Insufficient space cuts the harness plan. Hold the original offer for review. Wait at least two seconds from the previous pack's last spawn attempt, require at most two live earlier primaries **combined**, then hold only for a positive FPS sample below 15 with live primaries. Zero means no sample. Up to 26 primaries can coexist. Count companions and bodies separately. A gate opening supplies no proof of resolution, departure or engagement.
- Select **[Density] Boss=0** for ordinary trials. The harness defaults to Boss=1. The default density limit is 1,800 s, distinct from [Combat] at 900 s. Neither measures active play. Verify zero boss requests and final departures separately under [#40](https://github.com/alkimiya-works/celestial-path/issues/40).

**Maintainer measurement.** Aim for **300 active seconds and 100–300 actually engaged** on ordinary clears, including fast builds. The [objective direction](https://github.com/alkimiya-works/celestial-path/issues/13#issuecomment-7651095768) and [density follow-up](https://github.com/alkimiya-works/celestial-path/issues/37#issuecomment-7653644241) provide no measured rate for this model. Preserve fast wins, credits, bonuses and ticket outcomes. Investigate future layouts and choices if targets are missed. Never impose time gates, extra kills, idle waits or health padding.

1. Record build, settings, card, seed, character, gear, allocation and outcome. Pair comparable runs. Preserve the density summary and pack-start records for load, peak counts, failures and holds. Do not derive elapsed combat or contacts from a HUD, actor count, kill count or configured gap.
2. From **footage only**, record each bound primary's first live exchange. Repeated contacts count once. Unseen deaths and withdrawals establish none. Merge overlapping bouts of combat and purposeful travel. Exclude loading, setup, idle gaps, menus, revival downtime, cleanup, departures and separate bosses. Keep total elapsed time from preparation through return for economic comparisons. Leave incomplete evidence unknown.
3. For complete observations run `python -I analysis/design/check_progression.py --observations runs.json`. Supply a local JSON object with `"schema_version": 1`, `"source": "footage"` and a nonempty `runs` array. Each row needs unique string `run`, matched cohort label `arm` (include site, build, tier, price and exit threshold), `result` (seal, fail or abandon), positive `elapsed_s`, sorted disjoint `active_intervals_s` as start/end pairs and `engaged_primary_ids` as strings. Also enter confirmed nonnegative integers `earned`, `seal_bonus`, `fee` and ordinary `pickups`. Exclude unresolved receipts. Use the same pickup unit throughout. For an experimental C row, add `marks_per_unit` equal to 4 and supply earnings, bonus and fee in integer quarters. Leave pickups unscaled. The default is 1. Keep trial arms separate. The importer reports sample size, mean active seconds, mean distinct contacts, net units and pickups per total minute, and net units per active hour by arm and outcome. Zero active time leaves that last rate unknown. Include matched failures and retries when combining cohorts. Divide total net by total active hours, including recovery runs. It cannot validate footage or authorise grants.

## Ten openings each

The ten-opening ledgers and fee trials are independent economic examples. [Tier v3](#tier-and-risk-boundaries) has only standard layouts at I–III. These synthetic investments confer no higher layout, reward entitlement or approval. Three prior ordinary seals unlocked III. Start with four Star Remnants, three points, the last III ticket, no II and one independent boss opportunity. Buy Counter or Wake for four before opening 1. Each ledger has ten ordinary starts **plus** a three-minute detour B after start 5. Compare the same Hunt on 1 and 10. Each star (*) adds a half-minute recovery after the first fall with one aid. A second fall ends 2. The last revival still allows 7 to seal.

Read **Funds** after debiting Invest, retaining Earn and adding Seal once. **II/III** shows held tickets after that opening. This trace replaces a higher-tier ticket on each successful seal and promotes only on 5 and 6. These are sample outcomes. Start 2 consumes the last III and leaves no access except I. The voluntary abandon on 3 earns no promotion, point or completion stack. Start 4 misses. Start 5 restores II and 6 restores III. The boss opportunity goes from one to zero on B regardless of result. It contributes no ordinary or external award here.

**Loot** counts assumed ordinary pickups to date, one per ordinary start including losses. **Stack** is the separate single eligible completion request, assuming exact proof in this example. I2 means the second rank I Insight receipt, D3 the third rank I Destruction receipt. Every draw here uses the regular outcome in the selected socket edition. No stack on B or loss. Socket eligibility and delivery remain unverified. No pickup is exchanged or duplicated.

**Minutes** include 0.5 per opening for preparation and return, 8 per basic success, 9 per enhanced success, 4 per loss or abandonment after one earned unit in the 50/75 trial and the indicated revival costs. No extra crafting time assumed. **Points** are cumulative entitlements independent of funds.

### Capped campaign character · Counter

| Start | Site | Result | Invest | Earn | Seal | Funds | II/III | Loot | Stack | Points | Min |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | stonemire | seal | 0 | 2 | 4 | 6 | 0/1 | 1 | I1 | 3 | 8.5 |
| 2 | icemoor | fail* | 4 | 1 | 0 | 3 | 0/0 | 2 | - | 3 | 13.5 |
| 3 | stone_altar | abandon | 0 | 1 | 0 | 4 | 0/0 | 3 | - | 3 | 18.0 |
| 4 | stone_altar | seal | 0 | 2 | 4 | 10 | 0/0 | 4 | D1 | 4 | 26.5 |
| 5 | stone_altar | seal | 0 | 2 | 4 | 16 | 1/0 | 5 | D2 | 4 | 35.0 |
| B | practice | clear | 0 | 0 | 0 | 16 | 1/0 | 5 | - | 4 | 38.5 |
| 6 | sunrise | seal | 0 | 2 | 5 | 23 | 1/1 | 6 | D3 | 5 | 47.0 |
| 7 | icemoor | seal* | 0 | 2 | 6 | 31 | 1/1 | 7 | D4 | 5 | 56.0 |
| 8 | icemoor | seal | 4 | 2 | 12 | 41 | 1/1 | 8 | D5 | 5 | 65.5 |
| 9 | sunrise | seal | 0 | 2 | 5 | 48 | 1/1 | 9 | D6 | 6 | 74.0 |
| 10 | stonemire | seal | 0 | 2 | 4 | 54 | 1/1 | 10 | I2 | 6 | 82.5 |

Start 1 tests the evade stack. After losing the investment on 2, use Stone Altar to recover safely and practise isolating one target. The second Destruction on 5 adds no present power. At four points try Certainty on the rematch. On 6 commit to one side of a pact. Rehearse survival on 7 before investing again on 8. Use 9 to test overlap, then compare all six points on 10. Net increase from initial funds **50 in 82.5 minutes**, including the technique, recovery and practice.

### Building a second set · Wake

| Start | Site | Result | Invest | Earn | Seal | Funds | II/III | Loot | Stack | Points | Min |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | stonemire | seal | 0 | 2 | 4 | 6 | 0/1 | 1 | I1 | 3 | 8.5 |
| 2 | icemoor | fail* | 4 | 1 | 0 | 3 | 0/0 | 2 | - | 3 | 13.5 |
| 3 | stonemire | abandon | 0 | 1 | 0 | 4 | 0/0 | 3 | - | 3 | 18.0 |
| 4 | stonemire | seal | 0 | 2 | 4 | 10 | 0/0 | 4 | I2 | 4 | 26.5 |
| 5 | stonemire | seal | 0 | 2 | 4 | 16 | 1/0 | 5 | I3 | 4 | 35.0 |
| B | practice | loss | 0 | 0 | 0 | 16 | 1/0 | 5 | - | 4 | 38.5 |
| 6 | abyss_0089 | seal | 0 | 2 | 5 | 23 | 1/1 | 6 | I4 | 5 | 47.0 |
| 7 | icemoor | seal* | 0 | 2 | 6 | 31 | 1/1 | 7 | D1 | 5 | 56.0 |
| 8 | icemoor | seal | 0 | 2 | 6 | 39 | 1/1 | 8 | D2 | 5 | 64.5 |
| 9 | abyss_0089 | seal | 4 | 2 | 12 | 49 | 1/1 | 9 | I5 | 6 | 74.0 |
| 10 | stonemire | seal | 0 | 2 | 4 | 55 | 1/1 | 10 | I6 | 6 | 82.5 |

Start 1 uses groups to reach the couriers. Return to Stonemire on 3–5 for Insight. The second copy at 26.5 minutes could make a matching pair. At 47 minutes four copies could supply one rank III through three successful pair operations given eligible services, fees and inputs. The clock excludes those operations. Use the scripted boss loss to test Wake against a lone opponent. Try a different pact on 6, play III unenhanced on 8 and invest on the familiar II formation on 9. Retest Pair versus Resonance on 10. Net **51 in 82.5 minutes**. The one-unit difference comes from enhancing II instead of III. This example cannot establish superior play.

### First and tenth useful choices

- **Fresh profile control.** Ten basic I seals at 8.5 minutes each, no losses. The first point and enough funds for either four-unit option arrive at 8.5 minutes. After buying one, the tenth seal leaves 56 funds and six points at 85 minutes. The checker previews ten distinct legal responses in order, from Cadence to Resonance. Preview ten is a different allocation, never a tenth permanent point. Count a choice as useful only if it changes the action, outcome or subsequent destination in the paired test.
- **Saturation.** With every native slot filled, the first and tenth duplicate each give zero immediate improvement. In the historical V higher distribution 57/35/8, ten receipts average 15.9 rank I equivalents. At most four help a single missing III, leaving 11.9 unused toward it. Once both techniques are learned, further copies also add no power. A different loadout can use a pair, or retain the spare and spend external earnings on a harder encounter.
- **Supply sensitivity for the raw 4/12 trial.** With III stock and a reserve II, count each further III seal as a useful opportunity only while the player has a distinct target. At 20% promotion the first / tenth expected III successes take **12.42 / 124.21 min** basic and **22.65 / 226.47 min** enhanced. At 40% these become **10.25 / 102.50** and **15.37 / 153.68**. Divide each cycle's expected minutes below by its final success probability. A successful recovery restores the II reserve in this arm. An exhausted build has no finite tenth permanent upgrade here.

## When does quitting pay?

In the [historical control](../analysis/design/fixtures/pr46/historical.json), quitting free I with two units in one minute pays **2.000/min**. Playing through with a 90% chance of earning four more pays **0.691/min**. That first earning trigger invites resets.

**Trial C** pays smaller early amounts and keeps half of combat income for the last confirmed goal. The [v4 handoff](https://github.com/alkimiya-works/celestial-path/blob/9988277d6ee510a8ab6ea6c23e29dfdf5b6d8bef/design/OBJECTIVES.md#handoff-across-iv) determines what can be confirmed. These three distributions are experiments.

| Trial | Increments at 25 / 50 / 75 / 100% | Retained totals at those boundaries | Failure at 40% | Failure at 50% |
| --- | --- | --- | ---: | ---: |
| A | 1 / 0 / 1 / 0 | 1 / 1 / 2 / 2 | 1 | 1 |
| B | 0 / 1 / 1 / 0 | 0 / 1 / 2 / 2 | 0 | 1 |
| C | 0.25 / 0.25 / 0.50 / 1 | 0.25 / 0.50 / 1 / 2 | 0.25 | 0.50 |

Only the C experiment counts in integer quarters. Multiply **all** balances, fees, prices and bonuses by four. A balance of 40 marks less 16 for investment leaves 24. Add 1, 1, 2 and 4 as thresholds cross. A loss at halfway leaves 26. A loss after full proof leaves 32. A separate successful seal worth 24 brings that to 56. Divide by four for comparison. This is one currency, with no change to the v2 input or any existing profile.

### Frozen objective predicates

Freeze N equal-weight predicates at valid entry. A payout at q percent needs `100 × confirmed >= q × N`. Resolve the whole evidence batch once and pay all newly crossed thresholds. With N=1, final proof pays all eight C marks together. With N=3, confirmations 1/2/3 pay 1/1/6. The checker tests every count through N=8, out-of-order and duplicate proof, withdrawals, pre-stop evidence reconciled later and new post-stop work. The [receipt model](PROGRESSION.md#from-preview-to-return) retains confirmed earnings even on abandonment.

| v4 route | Pack sizes | Role groups | N | Confirmations for C | Survivors pending in final selective trial |
| --- | --- | --- | --- | --- | --- |
| Purge | 9 × 24 + 22 | 60 | 60 | 15 / 30 / 45 / 60 | 0 |
| Crossroads | 10 × 24 + 20 | 65 | 65 | 17 / 33 / 49 / 65 | 0 |
| Hunt | 12 × 24 + 12 | 75 | 75 | 19 / 38 / 57 / 75 | 9 |
| Dispatch | 12 × 24 + 12 | 75 | 75 | 19 / 38 / 57 / 75 | 9 |
| Twisted Alliance | 12 × 24 + 12 | 75 | 56 | 14 / 28 / 42 / 56 | 6 |
| Broken Ranks | 12 × 24 + 12 | 75 | 63 | 16 / 32 / 48 / 63 | 6 |

Require all bandits in a sweep group, or every leader and courier in a Hunt group. Escaping escorts earn nothing. Combine **all pact groups of one pack into one predicate**. Require deaths of an entire side. Never pool partial sides between packs. Killing both sides together still resolves only one. Keep the separate sweep groups in a pact pack. Equal weight can favour quick groups over costly ones. Measure which groups players leave behind.

### Wall time and exits

Compare independent budgets in minutes. Control uses 0.5 overhead, 8 to win, 4 to lose and 2/4/6 for the three exits. Fast halves all except overhead. Cheap reset uses 0.1 overhead, 8/4 and 0.4/1/2.5. Slow return uses control with overhead 2. A failure reaches the 50% threshold. The path to it can differ from an intentional exit. Setup includes the assumed return cost. These budgets supply no pack timing.

**Play** divides expected retained income at 90% success by expected total minutes. Only a seal adds four. The exit columns use cumulative earnings and total time. **100% tie min** is the break-even time before overhead, assuming an exit is possible. Loot counts one ordinary pickup per start in this stress case, separately per minute for full play and exits at 25/50/75%. No pickup means zero. No exchange rate is assumed.

| Free I | Trial | Seal | Fail | Play | 25% | 50% | 75% | 100% tie min | Play loot | Exit loot |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Control | A | 0.706 | 0.222 | 0.679 | 0.400 | 0.222 | 0.308 | 2.445 | 0.123 | 0.400 / 0.222 / 0.154 |
| Control | B | 0.706 | 0.222 | 0.679 | 0.000 | 0.222 | 0.308 | 2.445 | 0.123 | 0.400 / 0.222 / 0.154 |
| Control | C | 0.706 | 0.111 | 0.673 | 0.100 | 0.111 | 0.154 | 2.472 | 0.123 | 0.400 / 0.222 / 0.154 |
| Fast | A | 1.333 | 0.400 | 1.279 | 0.667 | 0.400 | 0.571 | 1.064 | 0.233 | 0.667 / 0.400 / 0.286 |
| Fast | B | 1.333 | 0.400 | 1.279 | 0.000 | 0.400 | 0.571 | 1.064 | 0.233 | 0.667 / 0.400 / 0.286 |
| Fast | C | 1.333 | 0.200 | 1.267 | 0.167 | 0.200 | 0.286 | 1.078 | 0.233 | 0.667 / 0.400 / 0.286 |
| Cheap reset | A | 0.741 | 0.244 | 0.714 | 2.000 | 0.909 | 0.769 | 2.700 | 0.130 | 2.000 / 0.909 / 0.385 |
| Cheap reset | B | 0.741 | 0.244 | 0.714 | 0.000 | 0.909 | 0.769 | 2.700 | 0.130 | 2.000 / 0.909 / 0.385 |
| Cheap reset | C | 0.741 | 0.122 | 0.708 | 0.500 | 0.455 | 0.385 | 2.726 | 0.130 | 2.000 / 0.909 / 0.385 |
| Slow return | A | 0.600 | 0.167 | 0.573 | 0.250 | 0.167 | 0.250 | 1.491 | 0.104 | 0.250 / 0.167 / 0.125 |
| Slow return | B | 0.600 | 0.167 | 0.573 | 0.000 | 0.167 | 0.250 | 1.491 | 0.104 | 0.250 / 0.167 / 0.125 |
| Slow return | C | 0.600 | 0.083 | 0.568 | 0.062 | 0.083 | 0.125 | 1.523 | 0.104 | 0.250 / 0.167 / 0.125 |

For cheap resets in C, nine seals and one failure give `9 × 6 + 0.5 = 54.5` over `9 × 8.1 + 4.1 = 77` minutes. Exits give `0.25 / 0.5`, `0.5 / 1.1` and `1 / 2.6`. All trail 0.708. A and B still reward some resets. C also halves what a player keeps after an honest halfway loss. Four such losses buy a four-unit option in A or B. C takes eight. At 25%, ordinary pickups alone could still motivate repeated exits.

### Can a player leave with two before sealing?

**Sometimes, in the v4 replay.** The test resolves earlier packs, binds the last pack and compares simultaneous deaths with a selective finish. It consumes confirmed objective evidence before separately testing the seal. No extra update is inserted between them.

- **Purge and Crossroads** resolve and seal together when nothing else is pending. An abort on that update wins before new proof, so it cannot capture the last C mark payment. A later abort cannot undo a seal.
- **Hunt and Dispatch** can kill the last three leaders while nine escorts await confirmed withdrawal. **Twisted Alliance and Broken Ranks** can finish a side with six opponents still present. In those four cases, 100% is banked. Abort before or on confirmation of the last departure retains two with no bonus. Genuine death before removal wins over a simultaneous leave. Killing everyone together closes this particular window.
- **Every route** can reach 100% during a recoverable fall. The v4 trial retains earnings while recovery is pending. Abort before safe recovery keeps them, unsafe recovery interrupts and successful recovery can seal once. Unaccounted dependents can also hold commitment. Outstanding requests are a separate synthetic guard. No frequency, input availability or positive duration is established. Exhausted aid or another terminal stop on the final proof update pre-empts that proof. See [ordering](#replay-and-restoration).

**Hypothetical break-even.** With cheap reset, two units beat full play only if total time to finish the reset is below `2 × 77 / 54.5 = 2.825688…` minutes. With 0.1 overhead that leaves **2.725688… minutes** for play and any other delays combined. At 2.725 it wins, at 2.727 it loses. This is an economic bound. The existence of a pending state cannot tell us whether a player can exit in time. Honour legitimate fast victories and exits. Never delay sealing, block Abort, claw back earnings or change event priority to repair a rate.

### Cost of choosing the harder offer

Use the [III replacement policy](#what-recovery-costs) at raw 40% promotion from I. Keep failures at 50% progress throughout recovery. Fast also halves the enhanced win budget from 9 to 4.5. **Recovered** is expected replacement income. **Basic** and each fee/bonus column give net units per total minute including the fee on loss. **Margin** prices what 4/15 earns beyond basic over the same expected time per III attempt. A and B tie at halfway.

| III from I | Trial | Recovered | Basic | 4/12 | 4/15 | 2/12 | 4/15 margin |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Control | A/B | 37.299 | 0.876 | 0.830 | 0.985 | 0.952 | 1.797 |
| Control | C | 36.983 | 0.872 | 0.823 | 0.978 | 0.944 | 1.736 |
| Fast | A/B | 37.299 | 1.652 | 1.567 | 1.860 | 1.797 | 1.814 |
| Fast | C | 36.983 | 1.645 | 1.553 | 1.846 | 1.783 | 1.753 |
| Cheap reset | A/B | 37.299 | 0.921 | 0.871 | 1.034 | 0.999 | 1.781 |
| Cheap reset | C | 36.983 | 0.917 | 0.864 | 1.026 | 0.991 | 1.720 |
| Slow return | A/B | 37.299 | 0.741 | 0.705 | 0.836 | 0.808 | 1.844 |
| Slow return | C | 36.983 | 0.738 | 0.698 | 0.830 | 0.802 | 1.783 |

Independent mean check with 90% lower success and 40% promotion per success. Expect `n₂ = 1 / (0.9 × 0.4)` starts at II and `n₁ = (1 + 0.1 × n₂) × n₂` at I including restarts. Weight the I and II receipts and durations by those counts. C reduces expected replacement income by `0.5 × 0.1 × (n₁ + n₂)`. A failed 4/15 costs 3.5 net in C versus 3 in A/B. The 4/15 margin falls to 1.736 in control. If the deferred technique is worth more, prefer basic. Ordinary pickup quantities and times are unchanged across arms.

### Handoff to rewards

For [#32](https://github.com/alkimiya-works/celestial-path/pull/32), lock the ordinary run, schema, variant, route and resolved hashes, draw, build, arm, predicate IDs, scale and prices. Deduplicate proof by bound run/pack/group/slot/generation, then each earning by run and threshold. Keep pre-stop pending evidence distinct from new work. Neither a withdrawal nor departure confirmation pays. Commit the bonus once on seal under `(ordinary, run)`. Preserve separate pickup, delivery intent and receipt records. No second grant, migration or approved arm.

Before repricing, collect matched footage and timestamps for each threshold, last death, outstanding binds, dependencies, leave request and proof, recovery, Abort availability and input, terminal decision, settlement and next entry. Report actual active windows, setup and return, failures by achieved fraction, retained and pending amounts, fees, spare tickets, pickup counts and time to the next useful purchase. Separate a reachable input from a merely pending state. Reconsider C if losses or reset incentives dominate.

## What recovery costs

**A/B control only. Conditional comparison with [#45](https://github.com/alkimiya-works/celestial-path/pull/45).** A basic III success gives two combat units and six bonus. Test enhancement fee/bonus pairs 4/12, 4/15 and 2/12. Assume eligible connected routes, sufficient funds and independent final success after aid of 95% basic, 85% enhanced and 90% below III. Spend 0.5 minutes per opening plus 8 per basic win, 9 per enhanced win or 4 per loss, including any revival time. All failures keep one earned unit. First compare **completed and failed attempts separately**, before buying back access. Ordinary pickup rates use the same one-per-start stress case.

| III fee/bonus | Win net/min | Loss net/min | Win pickups/min | Loss pickups/min |
| --- | --- | --- | --- | --- |
| 0/6 | 0.941 | 0.222 | 0.118 | 0.222 |
| 4/12 | 1.053 | -0.667 | 0.105 | 0.222 |
| 4/15 | 1.368 | -0.667 | 0.105 | 0.222 |
| 2/12 | 1.263 | -0.222 | 0.105 | 0.222 |

**Recovering a spent last III.** Start from free I or a reserve II. A lower loss returns to I. A II seal replaces II. Each eligible lower seal may also promote once to the next tier. Use bonuses 4 and 5 at I and II. Test raw 20% and 40%. Separately try **40% fourth** with one external miss counter per source tier, initially zero. Increment once per eligible non-promoting seal, carry both through losses and exits and promote on the fourth eligible seal after three misses in that tier. Reset only the promoting source. Deduplicate by seal receipt. A held card, boss or ineligible seal cannot advance the counter. No ticket refund. This trial cannot guarantee a return time or bypass a blocked route.

Propagate probability over source tier, two counters and elapsed half-minutes until residual mass falls below 10⁻¹³. **Mean, P90, Miss 10 and Earned** describe replacement from the stated reserve until III is usable, excluding the triggering loss. Miss 10 measures the remaining probability after ten lower attempts. A missing intermediate route may mean no finite recovery.

| Promote | From | Mean min | P90 | Miss 10 | Earned | Basic | 4/12 | 4/15 | 2/12 | Margin | Win limit |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 20% | I | 115.00 | 230.5 | 52.27% | 83.09 | 0.840 | 0.789 | 0.887 | 0.866 | 1.22 | 10.71 |
| 20% | II | 70.00 | 171.0 | 27.51% | 52.53 | 0.871 | 0.828 | 0.960 | 0.931 | 1.71 | 11.32 |
| 40% | I | 51.25 | 94.0 | 13.94% | 37.30 | 0.876 | 0.830 | 0.985 | 0.952 | 1.80 | 11.41 |
| 40% | II | 28.75 | 64.0 | 5.67% | 22.02 | 0.899 | 0.869 | 1.064 | 1.022 | 2.16 | 11.83 |
| 40% fourth | I | 43.90 | 72.5 | 6.00% | 31.99 | 0.881 | 0.838 | 1.004 | 0.968 | 1.88 | 11.51 |
| 40% fourth | II | 24.32 | 47.0 | 1.80% | 18.69 | 0.902 | 0.875 | 1.081 | 1.037 | 2.22 | 11.89 |

**Basic and fee/bonus columns** are net Star Remnants per minute for **one III attempt plus replacement after a loss**. For success probability q, fee F, seal award B, win minutes W and recovery income R over D minutes, divide `q × (2 + B) + (1 − q) × (1 + R) − F` by `0.5 + q × W + (1 − q) × (4 + D)`. These are conditional cycle comparisons. A first recovery from I can leave a II reserve, so repeating the I row would misstate long-run play. Estimating a stationary rate requires a policy for retained stock, budgets, counters and route choice.

**Opportunity cost.** Compare 4/15 first against cheaper 2/12 and the 4/12 control. The extra two upfront buy three more on success, so 4/15 beats 2/12 at identical duration and risk only above two-thirds success. It also ties up the entire price of Counter or Wake. **Margin** is the additional value per attempt over playing basic for the same expected minutes. **Win limit** is the 4/15 win duration in minutes at parity with basic, excluding setup. At raw 40% from I, spending four defers a permanent option. If that option is worth over 1.80 per attempt, enhancement loses its margin. At 70% success the offer falls to 0.830/min. At 85% with 12-minute wins it falls to 0.853/min. Both trail 0.876. In the same reserve state, testing the fourth-success rule cuts P90 from 94 to 72.5 minutes but increases ticket supply. Measure repeated purchases and counter recovery after restarts before considering either change.

**Deliberate basic III exits** keep 1/1/2 at 2/4/6 minutes in the respective arms, pay setup and require replacement every time. Divide retained units plus R by elapsed plus setup plus D. A fee further reduces the rate under identical conditions. All six cases trail playing through in this control.

| III basic exit | From | 25% | 50% | 75% |
| --- | --- | --- | --- | --- |
| 20% | I | 0.716 | 0.704 | 0.700 |
| 20% | II | 0.738 | 0.719 | 0.713 |
| 40% | I | 0.713 | 0.687 | 0.681 |
| 40% | II | 0.737 | 0.692 | 0.681 |
| 40% fourth | I | 0.711 | 0.682 | 0.674 |
| 40% fourth | II | 0.734 | 0.683 | 0.671 |

**Historical three-for-two trade.** The [earlier comparison](https://github.com/alkimiya-works/celestial-path/blob/dc51ee0a8d7317dc93e3747cbfe450f90ace21ef/design/REWARD_LOOP.md) priced three V receipts at 23.805 minutes and 4.77 expected rank I equivalents. Two temporary guard uses consumed on start, even on failure, raising success from 85% to 95% add only `2 × 0.10 × 1.59 = 0.318` equivalents. Keep needed gear. For inactive duplicates, compare 0.20 expected avoided losses with a spare for another build. No inventory consumption or current timing follows.

## Replay and restoration

The checker rejects stale price, revision, host, seed, build, layout, aid, frozen objectives, threshold arm and offer. No stock, evidence or funds means no admission. In the [independent receipt case](PROGRESSION.md#from-preview-to-return), start at 10, debit 4 once, confirm one credit to 7 and hold another pending. The second confirmation takes the balance to 8 even if delayed past abandonment. Repeated proof, foreign identities and new post-stop work add nothing. Final loss at 8 keeps 8. A separate seal adds 6 once for 14 even with refused delivery.

**Recoverable fall on the final update.** The v4 replay follows [#28](https://github.com/alkimiya-works/celestial-path/blob/9988277d6ee510a8ab6ea6c23e29dfdf5b6d8bef/design/OBJECTIVES.md#ending-an-attempt). Apply abort, exhausted aid, timeout, boundary failure and interruption in that order before same-update progress. Hold a recoverable tie through safe recovery. A separate synthetic comparison retains the alternative seal-first arm below. Test proof then fall, fall then proof, replay and a prior stop. Verify the final objective, every required departure, ownership and no outstanding work. Unknown ordering or contradictory evidence needs a hold.

| Same update | Spend aid first | Seal first if conclusive |
| --- | --- | --- |
| All final requirements and departures proven, no earlier stop | Consume one aid and recover safely, then seal once | Seal once with aid intact |
| Requirement missing or departure outstanding | Use one aid to continue the same fight, no seal | Same |
| Earlier failure, abandonment or technical hold | Respect stop, no revival or seal | Same |
| Departure status unknown | Technical hold, preserve balance and aid | Same |
| Unsafe recovery where aid is needed | Technical hold, no debit or seal | Same |

Compare player feedback on the alternative without changing the v4 replay. Neither policy is approved. Exhausted aid and uncertain event ordering must not inherit the recoverable exception. Refer terminal conflicts to [#22](https://github.com/alkimiya-works/celestial-path/issues/22).

The restoration model recomputes a 4% contribution from the **current** baseline. A swap from 100 to 120 gives 104 then 124.8. Reapplying after revival stays at 124.8. Removal, changed character, invalid witness, unsupported effect or MainField gives 120. Restoring the external allocation never reactivates the previous run. In-memory copies model replay only. They cannot prove durable writes, a live effect or safe recovery after every backup rolls back. Require independent revision proof before spending again.

## Tier and risk boundaries

The [tier handoff](https://github.com/alkimiya-works/celestial-path/blob/3aaf075e879865d4170570fe2c74aadd1d57bcf7/design/TIERS.md#handoff) uses **tiers v3 + modifiers v3** as a pair. Use both checkout files whenever supplied. Only when both are absent, use the labelled [tier evidence](../analysis/design/fixtures/pr46/tiers_v3.json) with derived v4 routes. Fail on a missing partner, v2 in the checkout, stale risk, approvals or changed records. Compare setup, contacts, ordinary terminal, storage, tickets and all six route projections including both hashes. No other draft is needed. Tier test clocks are elapsed limits, never active-time estimates or production deadlines.

The checker screens the modifier combinations for nominal stationary spacing. Across I–V it finds 1 / 2 / 2 / 3 / 4 layouts. A legal radius at most 13 m or outer reach at least 25 m means **higher**. Only IV at (13, 5.5) and V at (12.5, 5.5), (18, 7.5) and (18, 8) qualify. V at (17, 7.5) is standard. Joining the distinct tier, reward band and risk labels with six objective variants gives 42 held combinations. Geometry cannot establish placement safety.

The hypothetical II and III fees test an independent investment decision. They cannot select a higher layout. For #32, compare matched standard and higher cases only at IV and V after placement, price, ticket supply and receipt support. Retain the complete route and draw, placement and build witness for any future offer. No price or yield follows from a risk label.


## Review order

Always read the checkout’s [progression v2](data/progression.json). For #28 use `design/data/objectives.json` when present, independently of all other drafts. Only absence selects the labelled [v4 fixture](../analysis/design/fixtures/pr46/objectives_v4.json). It contains the inputs required to reproduce the six canonical route hashes, omitting every derived plan. A supplied file must include all plans. The [adapter](../analysis/design/progression_objectives.py) joins ordinary v4 by ID, variant and reviewed route SHA-256, derives each seed 17 effect draw and ordered resolution hash, then compares the full plan. Both hashes use compact sorted UTF-8 JSON and preserve array order. No other seed, formation or launch is certified. Changed vocabulary, stale hashes, timings, live approvals and malformed or v3 objectives fail.

| Input under review | Checked scope and next review |
| --- | --- |
| [#28](https://github.com/alkimiya-works/celestial-path/pull/28) · 9988277 | Current v4, six held schedules and their overlapping group identities. Reverse comparison uses the unchanged v2 build allocations, tab order, targets and unknown measurements. |
| [#31](https://github.com/alkimiya-works/celestial-path/pull/31) · 3aaf075 | Current tier and modifier v3 pair. Check the [five bands and risk labels](#tier-and-risk-boundaries) against objectives v4, even without rewards, sites or Atlas. |
| [#32](https://github.com/alkimiya-works/celestial-path/pull/32) · 1b24415 | Separate rewards v4 control. Compare seven ordinary cards, holds, terminal and single request. The older boss trigger and fusion trade are separate controls. Keep delivery open. |
| [#34](https://github.com/alkimiya-works/celestial-path/pull/34) · 87b6b29 | Historical v2 only. Check site, tier, objective, variants and holds. Rewalk the new footprint and recovery points. |
| [#45](https://github.com/alkimiya-works/celestial-path/pull/45) · 37ddca2 | The star chart changed. Historical Atlas data v3 still refers to objectives v3. Check conditional admission, pending rates, terminal, variants and site editions. Revisit stock policy and revision binding. |

For rewards, sites and Atlas, check supplied files against just the indicated comparison fields or report missing drafts in [historical fixture mode](../analysis/design/fixtures/pr46/historical.json). V2 tier controls, v3 objective totals and the old 1.95 seconds per death have no role in current timing or awards. Never join different versions into a launch card. New schemas require review. Keep [boss access](https://github.com/alkimiya-works/celestial-path/issues/41) independent and [maintainer gates](PROGRESSION.md#implementation-sequence-and-maintainer-tests) closed.
