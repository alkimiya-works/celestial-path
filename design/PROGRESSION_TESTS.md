# Testing a developed build

**Offline study · 2026-12-13.** Read the [player proposal](PROGRESSION.md) first. Every price, chance, receipt and wall-time budget in this study is hypothetical. There is no measured active time, contact count or earning rate for these builds. C reduces the cheap-reset incentive at the first three thresholds. It halves the income retained on a halfway failure and still leaves a [possible late exit](#can-a-player-leave-with-two-before-sealing). No payout schedule or offer has approval.

Run the [checker](../analysis/design/check_progression.py) from a clean checkout with standard-library Python 3.14. The default checks the [proposal data](data/progression.json), negative cases, ten computed result tables, six held routes and the complete [draft set](#review-order). `--pins` is a compatible spelling for the same offline checks. `--tables` prints the computations for review instead of comparing Markdown.

```sh
python -I analysis/design/check_progression.py
python -I analysis/design/check_progression.py --pins
python -I analysis/design/check_progression.py --tables
```

No Git objects, network, game, private paths or profile needed. See [review order](#review-order) for the fixture and checkout rules.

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

Match the [v5 seed 17 effect draw](https://github.com/alkimiya-works/celestial-path/blob/4ff4631426b5c0d7a7c5ef054f14ee65c076f1a6/design/OBJECTIVES.md#matched-build-trials) on normal Hunt pack 6, group 2 (Rush). The leader has 400 assumed HP, the mace escort in slot 3 has 430 and each courier has 700. Use expected damage as a deterministic threshold proxy. Compare hitting the leader alone and all four together. Each cell gives **actions / seconds until leader falls / escort outcome**. This isolates action time. Mark effects, approach, acquiring a perfect guard, other groups and finishing both couriers are outside the comparison.

| Build | Leader only | After guard | All four | After guard on four |
| --- | --- | --- | --- | --- |
| Crowd | 5 / 2.50 / leaves | 5 / 2.50 / leaves | 3 / 1.50 / dies | 3 / 1.50 / dies |
| Focus | 4 / 2.08 / leaves | 4 / 2.08 / leaves | 4 / 2.08 / leaves | 4 / 2.08 / dies |
| Guard | 4 / 2.08 / leaves | 3 / 1.56 / leaves | 4 / 2.08 / leaves | 3 / 1.56 / dies |
| Hybrid | 4 / 2.00 / leaves | 4 / 2.00 / leaves | 3 / 1.50 / dies | 3 / 1.50 / dies |

Crowd saves one second by sweeping at the cost of the escort. Guard can isolate after a perfect guard in 1.56 s and still allow withdrawal. Waiting more than 0.52 s wipes out Guard's leader-only speed gain. Focus can let the escort leave even after unguarded overlap. Hybrid benefits from the overlap while retaining its four-hit leader option. Repeat on normal **Twisted Alliance**, pack 3, groups 2 and 3 (Chorus on 2), with four per side. Concentrating on one side can leave four alive. Hitting two per side leaves the pact open. Clearing both in the same update resolves one pact. Test whether Crowd and Hybrid still choose to spare one side. The other 32 primaries stay live in the pact replay.

**What changes after growth?** Hold the seed, route and missing effect support constant. In the [matched #28 replay](https://github.com/alkimiya-works/celestial-path/blob/4ff4631426b5c0d7a7c5ef054f14ee65c076f1a6/design/OBJECTIVES.md#matched-build-trials) the actions below stipulate which deaths occur in each update. The separate damage table above helps choose what to try. It cannot predict these outcomes.

| Build | Hunt P6 G2, Rush | Twisted P3 G2–G3, Chorus on G2 |
| --- | --- | --- |
| Crowd | Sweep all four. Lose the chance to spare the escort. | Two deaths per side leave the pact intact. Finish the other two raiders. Two soldiers can leave. |
| Focus | Isolate the leader and let the escort go. Switching between couriers costs the early criticals. | Defeat four raiders individually. Spare all four soldiers. |
| Guard | Take a courier first to set up the reply, then leader and second courier. One escort can leave. | Counter the soldiers. Four raiders can leave. Compare missed and successful guards. |
| Hybrid | Hit both couriers and the leader together. Retain the escort if the attack is precise. | Three raiders then one. Four soldiers can leave, but two isolated targets would lose Resonance. |

Those choices leave 36 other Hunt primaries or 32 other Twisted primaries fighting. No local victory seals the map. Test Rush beyond 6 m and Chorus with a linked living ally from the same group at most 4 m away. Check loss of the link on release and stale effects after replacement. These cues and combat effects remain unverified.

**Recovery under overlap.** Leave a leader and courier from P6 G2 as pack 7 enters, for 42 occupied slots. A guard can replace that leader earlier in the fight. Ignore the previous generation even on the fall update. Resolving pack 7 brings Hunt to **69/80**. Safe revival preserves that count, the used technique, the cost and the draw. Confirming the new leader twice and the courier once produces **70/80**. Trial C retains four marks at either count, with no seal bonus. Exhausted aid or Abort keeps that one unit. Measure actual decision time again with the completed build, especially when the player can skip the marked interaction.

A confirmed leader fall plus two player courier kills means three objective deaths, two personal kills and one possible departure. Resolve matching deaths in the batch before retiring the escort. A simultaneous player kill of the escort adds one personal kill and removes that departure. Duplicate identities add nothing. A missing leader keeps the encounter open. Count a distinct bound primary from footage at first live exchange only. Keep contact, death, personal source and departure evidence separate.

## Density and measurement

**13 December reference.** The [owner change](https://github.com/alkimiya-works/celestial-path/issues/37#issuecomment-7657221098), [density study](https://github.com/alkimiya-works/celestial-path/blob/4ff4631426b5c0d7a7c5ef054f14ee65c076f1a6/design/DENSITY.md) and [boundary examples](https://github.com/alkimiya-works/celestial-path/blob/4ff4631426b5c0d7a7c5ef054f14ee65c076f1a6/analysis/design/check_density_reference.py) describe the configurable 0.4.0-dev.7 profile. The local engine snapshot ea355c8 records deployment in the density report addendum. No later measurement for that build was found in the reviewed reports and issue updates. All six routes remain on hold.

- Schedule **320 original primary slots, eight full packs of 40**. Rotate one direction per pack through six. Pack 7 returns to the first direction. The default centre is 16 m out and members form a ring of radius 10 m. A 150 ms interval spans 5.85 s from first to last request. A single earlier occupant can still block a landing. At fixed pose, pack 1 member 10 and pack 2 member 32 are just 0.457 m apart. Check occupancy, player movement and retreat at every actual request. Ten packs of 40 are a separate 400-slot stress control with no progression.
- Before **each** later pack, including pack 8, count earlier living primaries across every pack, including those waiting to leave, plus queued replacements. **19 + 1 passes, 20 + 1 waits**. Require previous binds, safe recovery, 96 free tracker slots (2 × 40 + 16), and at least 2,000 ms since the previous pack's last request. While occupied, hold on a positive FPS sample below 15. Zero gives no sample. At most 60 primaries can be living. Count companions, bodies and replacement attempts separately. A guard may replace a stranded actor before pack 8. A cut or refusal holds the offer without lowering its denominator.
- For maintainer tests use **[Density] Boss=0** instead of the harness default 1. **Disable payouts independently** and verify zero requests for both a boss and a payout before proceeding. Stop if this isolation cannot be verified. The 1,800 s density limit, 900 s combat limit and tier test clocks are separate elapsed controls. Complete all pending objectives, departures, dependent accounting, binds, replacements and recovery before one settlement. Test delivery separately under [#19](https://github.com/alkimiya-works/celestial-path/issues/19).

**Historical controls only.** The former 24/2 runs peaked at 26 living primaries. The 238 run took 328.3 s before the boss and 360.0 s total. Of 300, 294 were slain and six disappeared. The last was gone at 514.4 s, total 535.3 s. Those elapsed times establish neither active duration nor load at 60. Do not project seconds per death.

**Maintainer measurement.** The current objective and Atlas agree on `minimum_active_s = 300` and `contact_ceiling = null`. Aim for at least 300 active seconds with each build. Count contacts independently. The fixed progression v2 field `targets.engaged = [100, 300]` survives only for historical comparison. The importer exercises a synthetic fast victory with 320 distinct contacts. Honour fast clears, credits, bonuses and ticket outcomes. Revisit the encounter for future offers after growth if choices disappear or pacing misses. Never add a time gate, idle padding, forced kills or extra health to withhold a victory.

1. Record build, settings, card, seed, character, gear, allocation and outcome. Pair comparable runs. Preserve the density summary and pack-start records for load, peak counts, failures and holds. Do not derive elapsed combat or contacts from a HUD, actor count, kill count or configured gap.
2. From **footage only**, record each bound primary's first live exchange. Repeated contacts count once. Unseen deaths and withdrawals establish none. Merge overlapping bouts of combat and purposeful travel. Exclude loading, setup, idle gaps, menus, revival downtime, cleanup, departures and separate bosses. Keep total elapsed time from preparation through return for economic comparisons. Leave incomplete evidence unknown.
3. For complete observations run `python -I analysis/design/check_progression.py --observations runs.json`. Supply a local JSON object with `"schema_version": 1`, `"source": "footage"` and a nonempty `runs` array. Each row needs unique string `run`, matched cohort label `arm` (include site, build, tier, price and exit threshold), `result` (seal, fail or abandon), positive `elapsed_s`, sorted disjoint `active_intervals_s` as start/end pairs and `engaged_primary_ids` as strings. Also enter confirmed nonnegative integers `earned`, `seal_bonus`, `fee` and ordinary `pickups`. Exclude unresolved receipts. Use the same pickup unit throughout. For an experimental C row, add `marks_per_unit` equal to 4 and supply earnings, bonus and fee in integer quarters. Leave pickups unscaled. The default is 1. Keep trial arms separate. The importer reports sample size, mean active seconds, mean distinct contacts, net units and pickups per total minute, and net units per active hour by arm and outcome. Zero active time leaves that last rate unknown. Include matched failures and retries when combining cohorts. Divide total net by total active hours, including recovery runs. It cannot validate footage or authorise grants.

## Ten openings each

Both ledgers use the normal variant, socket edition and layout index 0 of the [held choices](#tier-and-risk-boundaries). They illustrate a hypothetical eligible pool. The actual pool is empty. [Tier v4](#tier-and-risk-boundaries) has only standard layouts at I–III. These synthetic investments confer no higher layout, reward entitlement or approval. Three prior ordinary seals unlocked III. Start with four Star Remnants, three points, the last III ticket, no II and one independent boss opportunity. Buy Counter or Wake for four before opening 1. Each ledger has ten ordinary starts **plus** a three-minute detour B after start 5. Compare the same Hunt on 1 and 10. Each star (*) adds a half-minute recovery after the first fall with one aid. A second fall ends 2. The last revival still allows 7 to seal.

**Proof** counts confirmed goals on that opening's resolved roster. **Earn** and **Funds** use B, which matches A for these outcomes. Debit Invest, retain Earn and add Seal once. **C funds** repeats the same trace using integer quarter units internally. It retains 0.5 instead of 1 on starts 2 and 3. At minute 18 the B player can afford another four-unit technique. The C player has three and must continue. Both bank the balance here. **II/III** shows held tickets after that opening. This trace replaces a higher-tier ticket on each successful seal and promotes only on 5 and 6. These are sample outcomes. Start 2 consumes the last III and leaves no access except I. The voluntary abandon on 3 earns no promotion, point or completion stack. Start 4 misses. Start 5 restores II and 6 restores III. The boss opportunity goes from one to zero on B regardless of result. It contributes no ordinary or external award here.

**Loot** counts assumed ordinary pickups to date, one per ordinary start including losses. **Stack** is the separate single eligible completion request, assuming exact proof in this example. I2 means the second rank I Insight receipt, D3 the third rank I Destruction receipt. Every draw here uses the regular outcome in the selected socket edition. No stack on B or loss. Socket eligibility and delivery remain unverified. No pickup is exchanged or duplicated.

**Minutes** include 0.5 per opening for preparation and return, 8 per basic success, 9 per enhanced success, 4 per loss or abandonment after one earned unit in the 50/75 trial and the indicated revival costs. No extra crafting time assumed. **Points** are cumulative entitlements independent of funds.

### Capped campaign character · Counter

| Start | Site | Result | Proof | Invest | Earn | Seal | Funds | C funds | II/III | Loot | Stack | Points | Min |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | stonemire | seal | 80/80 | 0 | 2 | 4 | 6 | 6 | 0/1 | 1 | I1 | 3 | 8.5 |
| 2 | icemoor | fail* | 40/80 | 4 | 1 | 0 | 3 | 2.5 | 0/0 | 2 | - | 3 | 13.5 |
| 3 | stone_altar | abandon | 40/80 | 0 | 1 | 0 | 4 | 3 | 0/0 | 3 | - | 3 | 18.0 |
| 4 | stone_altar | seal | 80/80 | 0 | 2 | 4 | 10 | 9 | 0/0 | 4 | D1 | 4 | 26.5 |
| 5 | stone_altar | seal | 80/80 | 0 | 2 | 4 | 16 | 15 | 1/0 | 5 | D2 | 4 | 35.0 |
| B | practice | clear | - | 0 | 0 | 0 | 16 | 15 | 1/0 | 5 | - | 4 | 38.5 |
| 6 | sunrise | seal | 55/55 | 0 | 2 | 5 | 23 | 22 | 1/1 | 6 | D3 | 5 | 47.0 |
| 7 | icemoor | seal* | 80/80 | 0 | 2 | 6 | 31 | 30 | 1/1 | 7 | D4 | 5 | 56.0 |
| 8 | icemoor | seal | 80/80 | 4 | 2 | 12 | 41 | 40 | 1/1 | 8 | D5 | 5 | 65.5 |
| 9 | sunrise | seal | 55/55 | 0 | 2 | 5 | 48 | 47 | 1/1 | 9 | D6 | 6 | 74.0 |
| 10 | stonemire | seal | 80/80 | 0 | 2 | 4 | 54 | 53 | 1/1 | 10 | I2 | 6 | 82.5 |

Start 1 tests the evade stack. After losing the investment on 2, use Stone Altar to recover safely and practise isolating one target. The second Destruction on 5 adds no present power. At four points try Certainty on the rematch. On 6 commit to one side of a pact. Rehearse survival on 7 before investing again on 8. Use 9 to test overlap, then compare all six points on 10. Net increase from initial funds **50 in B or 49 in C over 82.5 minutes**, including the technique, recovery and practice.

### Building a second set · Wake

| Start | Site | Result | Proof | Invest | Earn | Seal | Funds | C funds | II/III | Loot | Stack | Points | Min |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | stonemire | seal | 80/80 | 0 | 2 | 4 | 6 | 6 | 0/1 | 1 | I1 | 3 | 8.5 |
| 2 | icemoor | fail* | 40/80 | 4 | 1 | 0 | 3 | 2.5 | 0/0 | 2 | - | 3 | 13.5 |
| 3 | stonemire | abandon | 40/80 | 0 | 1 | 0 | 4 | 3 | 0/0 | 3 | - | 3 | 18.0 |
| 4 | stonemire | seal | 80/80 | 0 | 2 | 4 | 10 | 9 | 0/0 | 4 | I2 | 4 | 26.5 |
| 5 | stonemire | seal | 80/80 | 0 | 2 | 4 | 16 | 15 | 1/0 | 5 | I3 | 4 | 35.0 |
| B | practice | loss | - | 0 | 0 | 0 | 16 | 15 | 1/0 | 5 | - | 4 | 38.5 |
| 6 | abyss_0089 | seal | 55/55 | 0 | 2 | 5 | 23 | 22 | 1/1 | 6 | I4 | 5 | 47.0 |
| 7 | icemoor | seal* | 80/80 | 0 | 2 | 6 | 31 | 30 | 1/1 | 7 | D1 | 5 | 56.0 |
| 8 | icemoor | seal | 80/80 | 0 | 2 | 6 | 39 | 38 | 1/1 | 8 | D2 | 5 | 64.5 |
| 9 | abyss_0089 | seal | 55/55 | 4 | 2 | 12 | 49 | 48 | 1/1 | 9 | I5 | 6 | 74.0 |
| 10 | stonemire | seal | 80/80 | 0 | 2 | 4 | 55 | 54 | 1/1 | 10 | I6 | 6 | 82.5 |

Start 1 uses groups to reach the couriers. Return to Stonemire on 3–5 for Insight. The second copy at 26.5 minutes could make a matching pair. At 47 minutes four copies could supply one rank III through three successful pair operations given eligible services, fees and inputs. The clock excludes those operations. Use the scripted boss loss to test Wake against a lone opponent. Try a different pact on 6, play III unenhanced on 8 and invest on the familiar II formation on 9. Retest Pair versus Resonance on 10. Net **51 in B or 50 in C over 82.5 minutes**. The one-unit difference comes from enhancing II instead of III. This example cannot establish superior play.

### First and tenth useful choices

- **Fresh profile control.** Ten basic I seals at 8.5 minutes each, no losses. The first point and enough funds for either four-unit option arrive at 8.5 minutes. After buying one, the tenth seal leaves 56 funds and six points at 85 minutes. The checker previews ten distinct legal responses in order, from Cadence to Resonance. Preview ten is a different allocation, never a tenth permanent point. Count a choice as useful only if it changes the action, outcome or subsequent destination in the paired test.
- **Saturation.** With every native slot filled, the first and tenth duplicate each give zero immediate improvement. In the held V higher distribution 57/35/8, ten receipts average 15.9 rank I equivalents. At most four help a single missing III, leaving 11.9 unused toward it. Once both techniques are learned, further copies also add no power. A different loadout can use a pair, or retain the spare and spend external earnings on a harder encounter.
- **Supply sensitivity for the raw 4/12 trial.** With III stock and a reserve II, count each further III seal as a useful opportunity only while the player has a distinct target. At 20% promotion the first / tenth expected III successes take **12.42 / 124.21 min** basic and **22.65 / 226.47 min** enhanced. At 40% these become **10.25 / 102.50** and **15.37 / 153.68**. Divide each cycle's expected minutes below by its final success probability. A successful recovery restores the II reserve in this arm. An exhausted build has no finite tenth permanent upgrade here.

## When does quitting pay?

In the [historical control](../analysis/design/fixtures/pr46/historical.json), quitting free I with two units in one minute pays **2.000/min**. Playing through with a 90% chance of earning four more pays **0.691/min**. That first earning trigger invites resets.

**Trial C** pays smaller early amounts and keeps half of combat income for the last confirmed goal. The [v5 handoff](https://github.com/alkimiya-works/celestial-path/blob/4ff4631426b5c0d7a7c5ef054f14ee65c076f1a6/design/OBJECTIVES.md#handoff-across-iv) determines what can be confirmed. These three distributions are experiments.

| Trial | Increments at 25 / 50 / 75 / 100% | Retained totals at those boundaries | Failure at 40% | Failure at 50% |
| --- | --- | --- | ---: | ---: |
| A | 1 / 0 / 1 / 0 | 1 / 1 / 2 / 2 | 1 | 1 |
| B | 0 / 1 / 1 / 0 | 0 / 1 / 2 / 2 | 0 | 1 |
| C | 0.25 / 0.25 / 0.50 / 1 | 0.25 / 0.50 / 1 / 2 | 0.25 | 0.50 |

Only the C experiment counts in integer quarters. Multiply **all** balances, fees, prices and bonuses by four. A balance of 40 marks less 16 for investment leaves 24. Add 1, 1, 2 and 4 as thresholds cross. A loss at halfway leaves 26. A loss after full proof leaves 32. A separate successful seal worth 24 brings that to 56. Divide by four for comparison. This is one currency, with no change to the v2 input or any existing profile.

### Frozen objective predicates

Freeze N equal-weight predicates at valid entry. A payout at q percent needs `100 × confirmed >= q × N`. Resolve the whole evidence batch once and pay all newly crossed thresholds. With N=1, final proof pays all eight C marks together. With N=3, confirmations 1/2/3 pay 1/1/6. The checker tests every count through N=8, out-of-order and duplicate proof, withdrawals, pre-stop evidence reconciled later and new post-stop work. The [receipt model](PROGRESSION.md#from-preview-to-return) retains confirmed earnings even on abandonment.

| v5 route | Pack sizes | Role groups | N | Confirmations for C | Selective deaths | Final only | With carry |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Purge | 8 × 40 | 80 | 80 | 20 / 40 / 60 / 80 | 80 / 160 / 240 / 320 | 0 | 0 |
| Crossroads | 8 × 40 | 80 | 80 | 20 / 40 / 60 / 80 | 80 / 160 / 240 / 320 | 0 | 0 |
| Hunt | 8 × 40 | 80 | 80 | 20 / 40 / 60 / 80 | 63 / 127 / 192 / 256 | 9 | 29 |
| Dispatch | 8 × 40 | 80 | 80 | 20 / 40 / 60 / 80 | 71 / 142 / 213 / 280 | 9 | 29 |
| Twisted Alliance | 8 × 40 | 80 | 55 | 14 / 28 / 42 / 55 | 58 / 122 / 194 / 256 | 6 | 26 |
| Broken Ranks | 8 × 40 | 80 | 65 | 17 / 33 / 49 / 65 | 70 / 134 / 206 / 280 | 6 | 26 |

**Selective deaths** follows the [#32 schedule-order trial](https://github.com/alkimiya-works/celestial-path/blob/749801194ce28414e628f72652a84cdc42ce84e4/design/REWARD_LOOP.md#when-is-it-worth-stopping). Process the groups in order. At the first pact group resolve one entire side of that pack. Spare every eligible survivor. The four numbers are cumulative deaths when 25/50/75/100% proof is crossed in that example. **Final only** gives pending withdrawals if earlier ones are confirmed. **With carry** retains 20 earlier departures on selective routes. The first pack yields ten predicates and zero income in all three arms. Releasing 64 survivors can still earn two units, the same as killing all 320. Neither time nor contact count follows from those numbers.

Require all bandits in a sweep group, or every leader and courier in a Hunt group. Escaping escorts earn nothing. Combine **all pact groups of one pack into one predicate**. Require deaths of an entire side. Never pool partial sides between packs. Killing both sides together still resolves only one. Keep the separate sweep groups in a pact pack. Equal weight can favour quick groups over costly ones. Measure which groups players leave behind.

### Wall time and exits

Compare independent budgets in minutes. Control uses 0.5 overhead, 8 to win, 4 to lose and 2/4/6 for the three exits. Fast halves all except overhead. Cheap reset uses 0.1 overhead, 8/4 and 0.4/1/2.5. Slow return uses control with overhead 2. A failure reaches the 50% threshold. The path to it can differ from an intentional exit. Setup includes the assumed return cost. These budgets supply no pack timing.

**Play** divides expected retained income at 90% success by expected total minutes. Only a seal adds four. The exit columns use cumulative earnings and total time. Display half up to three places as in #32, including 0.0625 → 0.063. **100% tie min** is the break-even time before overhead, assuming an exit is possible. Loot counts one ordinary pickup per start in this stress case, separately per minute for full play and exits at 25/50/75%. No pickup means zero. No exchange rate is assumed.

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
| Slow return | C | 0.600 | 0.083 | 0.568 | 0.063 | 0.083 | 0.125 | 1.523 | 0.104 | 0.250 / 0.167 / 0.125 |

For cheap resets in C, nine seals and one failure give `9 × 6 + 0.5 = 54.5` over `9 × 8.1 + 4.1 = 77` minutes. Exits give `0.25 / 0.5`, `0.5 / 1.1` and `1 / 2.6`. All trail 0.708. A and B still reward some resets. C also halves what a player keeps after an honest halfway loss. Four such losses buy a four-unit option in A or B. C takes eight. At 25%, ordinary pickups alone could still motivate repeated exits.

### Can a player leave with two before sealing?

**Sometimes, in the v5 replay.** The test resolves earlier packs, binds the last pack and compares simultaneous deaths with a selective finish. It consumes confirmed objective evidence before separately testing the seal. No extra update is inserted between them.

- **Purge and Crossroads** resolve and seal together when nothing else is pending. An abort on that update wins before new proof, so it cannot capture the last C mark payment. A later abort cannot undo a seal.
- **Hunt and Dispatch** can kill the last three leaders while nine escorts await confirmed withdrawal. **Twisted Alliance and Broken Ranks** can finish a side with six opponents still present. In those four cases, 100% is banked. Abort before or on confirmation of the last departure retains two with no bonus. Genuine death before removal wins over a simultaneous leave. Killing everyone together closes this particular window.
- **Carry 20 earlier departures.** At full proof there can be 29 pending for Hunt or Dispatch and 26 for Twisted Alliance or Broken Ranks. Confirm pack 8 first. The remaining 20 block all three arms. Abort on the last confirmation leaves two earned, zero bonus and no item request. Confirm without a stop and seal once.
- **Every route** can reach 100% during a recoverable fall. The v5 trial retains earnings while recovery is pending. Abort before safe recovery keeps them, unsafe recovery interrupts and successful recovery can seal once. Unaccounted dependents can also hold commitment. Outstanding requests are a separate synthetic guard. No frequency, input availability or positive duration is established. Exhausted aid or another terminal stop on the final proof update pre-empts that proof. See [ordering](#replay-and-restoration).

**Hypothetical break-even.** With cheap reset, A/B tie at 2.800 total minutes or 2.700 before overhead. In C two units beat full play only if total time to finish the reset is below `2 × 77 / 54.5 = 2.825688…` minutes. With 0.1 overhead that leaves **2.725688… minutes** for play and any other delays combined. At 2.725 it wins, at 2.727 it loses. An exit after 2.71 plus 0.1 overhead beats C but trails A/B. This is an economic bound. The existence of a pending state cannot tell us whether a player can exit in time. Honour legitimate fast victories and exits. Never delay sealing, block Abort, claw back earnings or change event priority to repair a rate.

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

The [overlap.2 draft](https://github.com/alkimiya-works/celestial-path/blob/749801194ce28414e628f72652a84cdc42ce84e4/design/data/rewards.json) carries C as an unapproved trial. Its seal value and delivery mode are unset. For comparison lock the ordinary run, schema, variant, route and resolved hashes, draw, build, arm, predicate IDs, scale and prices. Deduplicate proof by bound run/pack/group/slot/generation, then each earning by run and threshold. Keep pre-stop pending evidence distinct from new work. Neither a withdrawal nor departure confirmation pays. Commit the bonus once on seal under `(ordinary, run)`. Preserve separate pickup, delivery intent and receipt records. No second grant, migration or approved arm.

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

**Deliberate basic III exits in A** keep 1/1/2 at 2/4/6 minutes, pay setup and require replacement every time. Divide retained units plus recovery income by elapsed time plus setup and recovery. B would keep zero at 25% and match A at the other two thresholds. C would keep 0.25/0.5/1 and would also reduce recovery income on halfway losses. A fee further reduces the rate under identical conditions. All six cases below trail playing through in A.

| III basic exit | From | 25% | 50% | 75% |
| --- | --- | --- | --- | --- |
| 20% | I | 0.716 | 0.704 | 0.700 |
| 20% | II | 0.738 | 0.719 | 0.713 |
| 40% | I | 0.713 | 0.687 | 0.681 |
| 40% | II | 0.737 | 0.692 | 0.681 |
| 40% fourth | I | 0.711 | 0.682 | 0.674 |
| 40% fourth | II | 0.734 | 0.683 | 0.671 |

**Three rewards for two stronger attempts.** Use the V higher Purge socket quote at Abyss 0009. Three receipts at 57/35/8 cost 28.5 budgeted minutes with 9 per success and 0.5 overhead before any failures. At 1/2/4 rank I equivalents this forgoes 4.77 in expectation. Two temporary guard uses consumed on start, even on failure, raising success from 85% to 95% add only `2 × 0.10 × 1.59 = 0.318` equivalents. Keep needed gear. For inactive duplicates, compare 0.20 expected avoided losses with a spare for another build. No inventory consumption or current timing follows.

## Replay and restoration

The checker rejects stale price, revision, host, seed, build, layout, aid, frozen objectives, threshold arm and offer. No stock, evidence or funds means no admission. In the [independent receipt case](PROGRESSION.md#from-preview-to-return), start at 10, debit 4 once, confirm one credit to 7 and hold another pending. The second confirmation takes the balance to 8 even if delayed past abandonment. Repeated proof, foreign identities and new post-stop work add nothing. Final loss at 8 keeps 8. A separate seal adds 6 once for 14 even with refused delivery.

**Recoverable fall on the final update.** The v5 replay follows [#28](https://github.com/alkimiya-works/celestial-path/blob/4ff4631426b5c0d7a7c5ef054f14ee65c076f1a6/design/OBJECTIVES.md#ending-an-attempt). Apply abort, exhausted aid, timeout, boundary failure and interruption in that order before same-update progress. Hold a recoverable tie through safe recovery. A separate synthetic comparison retains the alternative seal-first arm below. Test proof then fall, fall then proof, replay and a prior stop. Verify the final objective, every required departure, ownership and no outstanding work. Unknown ordering or contradictory evidence needs a hold.

| Same update | Spend aid first | Seal first if conclusive |
| --- | --- | --- |
| All final requirements and departures proven, no earlier stop | Consume one aid and recover safely, then seal once | Seal once with aid intact |
| Requirement missing or departure outstanding | Use one aid to continue the same fight, no seal | Same |
| Earlier failure, abandonment or technical hold | Respect stop, no revival or seal | Same |
| Departure status unknown | Technical hold, preserve balance and aid | Same |
| Unsafe recovery where aid is needed | Technical hold, no debit or seal | Same |

Compare player feedback on the alternative without changing the v5 replay. Neither policy is approved. Exhausted aid and uncertain event ordering must not inherit the recoverable exception. Refer terminal conflicts to [#22](https://github.com/alkimiya-works/celestial-path/issues/22).

The restoration model recomputes a 4% contribution from the **current** baseline. A swap from 100 to 120 gives 104 then 124.8. Reapplying after revival stays at 124.8. Removal, changed character, invalid witness, unsupported effect or MainField gives 120. Restoring the external allocation never reactivates the previous run. In-memory copies model replay only. They cannot prove durable writes, a live effect or safe recovery after every backup rolls back. Require independent revision proof before spending again.

## Tier and risk boundaries

The [v4 tier and modifier drafts](https://github.com/alkimiya-works/celestial-path/blob/a715170cda0c68c0053b6a02f31088ee01f5ccd9/design/TIERS.md#risk-by-pair) give 1 / 2 / 2 / 3 / 4 legal pairs across I–V. Rebuild both axes, apply the excluded pair, check reach and chord, then require exact membership in one risk list. IV at (14, 9) and V at (13, 9), (18, 12) and (19, 11) are higher. V at (18, 11) is standard. A paid II or III comparison still uses standard item odds. The hypothetical fee never changes an affix or buys a higher layout.

For every site compare the complete ordered risk-filtered list with both `trial.radius_spread_m` and its Atlas node. Join every pair to the exact band, risk, objective, edition, family and all three weighted outcomes. For example, Sunrise has standard II at (15, 10) or (18, 10). Both quote 79/18/3 on Twisted, yet swapping their indices invalidates the saved offer. A valid stationary tuple cannot clear placement, landing or delivery holds.

**Atlas check.** Seven stars and eight links give 14 schedules, 28 schedule-editions and 48 choices of `(site, variant, edition, layout_index)`. Of those, 32 are standard and 16 higher. Count the debit on a hypothetical valid start.

| Layout index | Free | One ticket |
| --- | ---: | ---: |
| 0 | 8 | 20 |
| 1 | 0 | 16 |
| 2 | 0 | 4 |

Preserve each star's accepted selection separately from visible offers. Compare it on load and before opening. Replacing both visible copies still fails for all 48 ordered layout substitutions. Match the edition, quote, effects, roster, both route hashes, site and build revision. A stale plan spends nothing.

**Check both free starts before pricing recovery.** The [retreat screen](https://github.com/alkimiya-works/celestial-path/issues/35#issuecomment-7657986160) subtracts 26 m of reach and a proposed 4 m retreat from each site's estimated radius. Stone Altar has 28 m, leaving a 2 m shortfall even at rest. Stonemire has 29 m, short by 1 m. At 0/1/2/3/4 m outward drift, 7/4/3/1/1 of the twelve site-layout pairs pass this one screen. Check actual footing, turn, retreat, earlier occupants and replacement paths at both roots. Keep both held.

Each free root has four possible choices. With Stone Altar withheld only Stonemire can start the chain. With Stonemire withheld only Stone Altar can. With both withheld there is no start, even for a fully explored chart depleted at V. This applies equally to fresh stock at I. The finite [replacement estimates](#what-recovery-costs) assume an eligible source and destination at every step. Withhold unavailable offers. Preserve all balances and unlocked links. Never invent an approved fallback, free higher entry or refund.

## Review order

Always use the checkout's [progression v2](data/progression.json). Keep its exact keys, builds, unmeasured fields and empty allowlist. The [join](../analysis/design/progression_drafts.py) accepts all six upstream JSON files in `design/data/` together. If all six are absent it uses [tracked excerpts and drafts](../analysis/design/fixtures/pr46/README.md). Use `--require-checkout` to forbid fallback. Missing partners, malformed files, unsupported generations, changed gates and false approvals fail. No Git metadata or network is required. Canonical checks cover JSON content, including numeric types, independently of formatting.

| Reviewed input | What must match before comparing a build |
| --- | --- |
| [#28 objectives v5](https://github.com/alkimiya-works/celestial-path/blob/4ff4631426b5c0d7a7c5ef054f14ee65c076f1a6/design/data/objectives.json) | Recompute six canonical route hashes from the actual text, rules and used recipes. Draw six marks in effect mode with ink.3 and seed 17. Exclude only pack 1. Hash the resolved ordered roster including marks, roles and directions. Compare both hashes and every plan field. |
| [#31 tiers and modifiers v4](https://github.com/alkimiya-works/celestial-path/blob/a715170cda0c68c0053b6a02f31088ee01f5ccd9/design/TIERS.md) | Compare the six projections, admission, clocks, guard, tickets, band, risk and legal pairs. |
| [#32 rewards v4 overlap.2](https://github.com/alkimiya-works/celestial-path/blob/749801194ce28414e628f72652a84cdc42ce84e4/design/REWARDS.md) | Compare C's identity and increments, ordinary terminal, single intent, item outcomes, no withdrawal penalty and no elite premium. |
| [#34 tilesets v4](https://github.com/alkimiya-works/celestial-path/blob/7836634c62d7850deb131b05a7260259eb7c8114/design/data/tilesets.json) | Hold floor clearance, safe return and arrival. Require null transforms, schedule holds and absent proof for both editions on every site. |
| [#45 Atlas v5 alpha-5](https://github.com/alkimiya-works/celestial-path/blob/eb37ef0ced39118d279fc70c5512a25676f1a3a1/design/ATLAS.md) | Require `offline_trials_only`, correct references, zero ordinary bosses, no live approvals and unresolved ticket yield and aid. Recheck the two roots and all accepted selections. |

Revisit #28 after testing growth. At matched site, seed, layout and route compare capped control with Crowd, Focus, Guard and Hybrid, both with and without the technique. Compare approach, spared enemies, meaningful choices, contacts, active time and earnings. Hold any route with unreadable threats, unsafe recovery or poor pacing. Preserve completed fast victories. Repeat the tier, reward, site and Atlas checks after any design change. The [maintainer plan](PROGRESSION.md#implementation-sequence-and-maintainer-tests) owns all live verification.
