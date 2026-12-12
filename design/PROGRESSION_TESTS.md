# Testing a developed build

**Offline study, 2026-12-13.** Read the [player proposal and implementation sequence](PROGRESSION.md) first. The [inputs](data/progression.json) are illustrative. All effects, stack receipts, ticket outcomes and combat times below are synthetic. The [checker](../analysis/design/check_progression.py) compares the six tables with its own output. Run from the repository root.

```sh
python -I analysis/design/check_progression.py
python -I analysis/design/check_progression.py --tables
```

The optional cross-check reads local Git objects without switching branches. Fetch missing review objects first. If a head has moved, use the exact hashes in the fixture and record the drift. Never treat a moving head as the recorded experiment.

```sh
git fetch --no-write-fetch-head --no-tags origin refs/pull/28/head refs/pull/31/head refs/pull/32/head refs/pull/34/head refs/pull/45/head
python -I analysis/design/check_progression.py --pins
```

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

Hold [the marked file](https://github.com/alkimiya-works/celestial-path/blob/318fdf9ca6a411fd0dfc7d21fd33b7a0d96b5717/design/data/objectives.json) fixed at fight 5, group 1, Rush. The leader has 400 assumed HP, the axe escort 430 and each courier 700. Use expected damage as a deterministic threshold proxy. Compare hitting the leader alone and all four together. Each cell gives **actions / seconds until leader falls / escort outcome**. The model grants zero time for the mark and excludes approach, obtaining a perfect guard and finishing both couriers.

| Build | Leader only | After guard | All four | After guard on four |
| --- | --- | --- | --- | --- |
| Crowd | 5 / 2.50 / leaves | 5 / 2.50 / leaves | 3 / 1.50 / dies | 3 / 1.50 / dies |
| Focus | 4 / 2.08 / leaves | 4 / 2.08 / leaves | 4 / 2.08 / leaves | 4 / 2.08 / dies |
| Guard | 4 / 2.08 / leaves | 3 / 1.56 / leaves | 4 / 2.08 / leaves | 3 / 1.56 / dies |
| Hybrid | 4 / 2.00 / leaves | 4 / 2.00 / leaves | 3 / 1.50 / dies | 3 / 1.50 / dies |

Crowd saves one second by sweeping at the cost of the escort. Guard can isolate after a perfect guard in 1.56 s and still allow withdrawal. Waiting more than 0.52 s wipes out Guard's leader-only speed gain. Focus can let the escort leave even after unguarded overlap. Hybrid benefits from the overlap while retaining its four-hit leader option. Repeat on **Twisted Alliance** with a four-per-side pact. Concentrating on one side can leave four alive. Hitting two per side leaves the pact open. Clearing both in the same update resolves one pact. Test whether Crowd and Hybrid still choose to spare one side.

A confirmed leader fall plus two player courier kills means three objective deaths, two personal kills and one possible departure. Resolve matching deaths in the batch before retiring the escort. A simultaneous player kill of the escort adds one personal kill and removes that departure. Duplicate identities add nothing. A missing leader keeps the encounter open. Count a distinct bound primary at first live exchange only. Keep contact, death, personal source and departure evidence separate.

## Does growth leave five minutes?

Use the [pacing test](https://github.com/alkimiya-works/celestial-path/issues/39#issuecomment-7654852938). Two designated deaths before contact count for the objective. Assume every remaining required enemy engages and every optional survivor leaves unseen. Stress seconds equal faced × 1.95 × 0.60. Growth multiplies by 0.95. As a separate sensitivity test for Crowd and Hybrid, divide growth by 1.04 if the entire exchange scales with cadence. Do not infer whole-map speed from single-hit damage. Guard and Focus also need measured times.

| Schedule | Need | May leave | Faced | Stress s | Growth s | With cadence s | Gap per mark s |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Purge | 238 | 0 | 236 | 276.12 | 262.31 | 252.22 | 6.29 |
| Hunt | 238 | 62 | 236 | 276.12 | 262.31 | 252.22 | 6.29 |
| Twisted Alliance | 238 | 62 | 236 | 276.12 | 262.31 | 252.22 | 6.29 |
| Crossroads | 260 | 0 | 258 | 301.86 | 286.77 | 275.74 | 2.21 |
| Dispatch | 262 | 38 | 260 | 304.20 | 288.99 | 277.87 | 1.84 |
| Broken Ranks | 260 | 40 | 258 | 301.86 | 286.77 | 275.74 | 2.21 |

The final column divides the **growth** shortfall by six marked groups and rounds upward. Credit zero unmeasured time for marks or movement. Measure combat and purposeful travel once. Exclude setup, idle time, menus, recovery, departures and loading. Aim for **100–300 actually engaged** and **300 active seconds** on fast builds. The test projects enough contacts and misses time on every route. Preserve legitimate fast seals, grants and ticket outcomes.

Count alone would require 272 designated deaths including the two falls. Within 300 bodies that leaves 28 optional. Hunt's opening and court already use twelve escorts, leaving sixteen other one-escort fights at most. Four opponents per side elsewhere and six per side in the first and last pact leave at most six pacts. Compare readable flank changes and different approach decisions against the control before sacrificing withdrawals. Rework future offers if shortcuts persist. No waits, forced kills, health padding, extra waves or clock gate.

## Ten openings each

Three prior ordinary seals unlocked III. Start with four Star Remnants, three points, the last III ticket, no II and one independent boss opportunity. Buy Counter or Wake for four before opening 1. Each ledger has ten ordinary starts **plus** a three-minute detour B after start 5. Compare the same Hunt on 1 and 10. Each star (*) adds a half-minute recovery after the first fall with one aid. A second fall ends 2. The last revival still allows 7 to seal.

Read **Funds** after debiting Invest, retaining Earn and adding Seal once. **II/III** shows held tickets after that opening. This trace replaces a higher-tier ticket on each successful seal and promotes only on 5 and 6. These are sample outcomes. Start 2 consumes the last III and leaves no access except I. The voluntary abandon on 3 earns no promotion, point or completion stack. Start 4 misses. Start 5 restores II and 6 restores III. The boss opportunity goes from one to zero on B regardless of result. It contributes no ordinary or external award here.

**Loot** counts assumed ordinary pickups to date, one per ordinary start including losses. **Stack** is the separate single eligible completion request, assuming exact proof in this example. I2 means the second rank I Insight receipt, D3 the third rank I Destruction receipt. Every draw here uses the regular outcome in the selected socket edition. No stack on B or loss. Socket eligibility and delivery remain unverified. No pickup is exchanged or duplicated.

**Minutes** include 0.5 per opening for preparation and return, 8 per basic success, 9 per enhanced success, 4 per loss, 0.5 of play on abandon and the indicated revival costs. No extra crafting time assumed. **Points** are cumulative entitlements independent of funds.

### Capped campaign character · Counter

| Start | Site | Result | Invest | Earn | Seal | Funds | II/III | Loot | Stack | Points | Min |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | stonemire | seal | 0 | 2 | 4 | 6 | 0/1 | 1 | I1 | 3 | 8.5 |
| 2 | icemoor | fail* | 4 | 2 | 0 | 4 | 0/0 | 2 | - | 3 | 13.5 |
| 3 | stone_altar | abandon | 0 | 2 | 0 | 6 | 0/0 | 3 | - | 3 | 14.5 |
| 4 | stone_altar | seal | 0 | 2 | 4 | 12 | 0/0 | 4 | D1 | 4 | 23.0 |
| 5 | stone_altar | seal | 0 | 2 | 4 | 18 | 1/0 | 5 | D2 | 4 | 31.5 |
| B | practice | clear | 0 | 0 | 0 | 18 | 1/0 | 5 | - | 4 | 35.0 |
| 6 | sunrise | seal | 0 | 2 | 5 | 25 | 1/1 | 6 | D3 | 5 | 43.5 |
| 7 | icemoor | seal* | 0 | 2 | 6 | 33 | 1/1 | 7 | D4 | 5 | 52.5 |
| 8 | icemoor | seal | 4 | 2 | 12 | 43 | 1/1 | 8 | D5 | 5 | 62.0 |
| 9 | sunrise | seal | 0 | 2 | 5 | 50 | 1/1 | 9 | D6 | 6 | 70.5 |
| 10 | stonemire | seal | 0 | 2 | 4 | 56 | 1/1 | 10 | I2 | 6 | 79.0 |

Start 1 tests the evade stack. After losing the investment on 2, use Stone Altar to recover safely and practise isolating one target. The second Destruction on 5 adds no present power. At four points try Certainty on the rematch. On 6 commit to one side of the wider pact. Rehearse survival on 7 before investing again on 8. Use 9 to test overlap, then compare all six points on 10. Net increase from initial funds **52 in 79 minutes**, including the technique, recovery and practice.

### Building a second set · Wake

| Start | Site | Result | Invest | Earn | Seal | Funds | II/III | Loot | Stack | Points | Min |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | stonemire | seal | 0 | 2 | 4 | 6 | 0/1 | 1 | I1 | 3 | 8.5 |
| 2 | icemoor | fail* | 4 | 2 | 0 | 4 | 0/0 | 2 | - | 3 | 13.5 |
| 3 | stonemire | abandon | 0 | 2 | 0 | 6 | 0/0 | 3 | - | 3 | 14.5 |
| 4 | stonemire | seal | 0 | 2 | 4 | 12 | 0/0 | 4 | I2 | 4 | 23.0 |
| 5 | stonemire | seal | 0 | 2 | 4 | 18 | 1/0 | 5 | I3 | 4 | 31.5 |
| B | practice | loss | 0 | 0 | 0 | 18 | 1/0 | 5 | - | 4 | 35.0 |
| 6 | abyss_0089 | seal | 0 | 2 | 5 | 25 | 1/1 | 6 | I4 | 5 | 43.5 |
| 7 | icemoor | seal* | 0 | 2 | 6 | 33 | 1/1 | 7 | D1 | 5 | 52.5 |
| 8 | icemoor | seal | 0 | 2 | 6 | 41 | 1/1 | 8 | D2 | 5 | 61.0 |
| 9 | abyss_0089 | seal | 4 | 2 | 12 | 51 | 1/1 | 9 | I5 | 6 | 70.5 |
| 10 | stonemire | seal | 0 | 2 | 4 | 57 | 1/1 | 10 | I6 | 6 | 79.0 |

Start 1 uses groups to reach the couriers. Return to Stonemire on 3–5 for Insight. The second copy at 23 minutes could make a matching pair. At 43.5 minutes four copies could supply one rank III through three successful pair operations given eligible services, fees and inputs. The clock excludes those operations. The boss loss shows Wake's isolation problem. Try a tighter pact on 6, play III unenhanced on 8 and invest on the familiar II formation on 9. Retest Pair versus Resonance on 10. Net **53 in 79 minutes**. The one-unit difference comes from enhancing II instead of III. This example cannot establish superior play.

### First and tenth useful choices

- **Fresh profile control.** Ten basic I seals at 8.5 minutes each, no losses. The first point and enough funds for either four-unit option arrive at 8.5 minutes. After buying one, the tenth seal leaves 56 funds and six points at 85 minutes. The checker previews ten distinct legal responses in order, from Cadence to Resonance. Preview ten is a different allocation, never a tenth permanent point. Count a choice as useful only if it changes the action, outcome or subsequent destination in the paired test.
- **Saturation.** With every native slot filled, the first and tenth duplicate each give zero immediate improvement. At the proposed V higher distribution 57/35/8, ten receipts average 15.9 rank I equivalents. At most four help a single missing III, leaving 11.9 unused toward it. Once both techniques are learned, further copies also add no power. A different loadout can use a pair, or retain the spare and spend external earnings on a harder encounter.
- **Supply sensitivity.** With III stock and a reserve II, count each further III seal as a useful opportunity only while the player has a distinct target. At 20% promotion the first / tenth expected III successes take **12.42 / 124.21 min** basic and **22.65 / 226.47 min** enhanced. At 40% these become **10.25 / 102.50** and **15.37 / 153.68**. Divide each cycle's expected minutes below by its final success probability. A successful recovery restores the II reserve in this arm. An exhausted build has no finite tenth permanent upgrade here.

## What recovery costs

Reproduce the [Atlas recovery arms](https://github.com/alkimiya-works/celestial-path/blob/d17b40a07d68e47f2b485899f2592dd333e4f6b5/design/ATLAS_SUPPLY.md) for a lost last III. Start with a reserve II or no stock at I. Assume eligible connected cards and independent 90% final success below III. Failure returns to I. A II seal replaces II in this control. A separate promotion on each lower seal moves up one tier. No spare or pity rule. Propagate probability in half-minute increments until residual mass falls below 10⁻¹³. An unavailable intermediate card has no finite recovery while held.

**Mean, P90, Miss 10 and Earned** cover lower starts until III is usable, excluding the failed III itself. Miss 10 is the probability still missing III after ten lower starts. Earned includes lower bonuses. **Basic, Enhanced and Quit** are net Star Remnants per total minute for one III attempt plus any required recovery. The tie bonus is the enhanced sealing award needed to equal basic. The row from I describes a single cycle without an initial reserve.

| Promote | From | Mean min | P90 | Miss 10 | Earned | Basic | Enhanced | Quit | Tie bonus |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 20% | I | 115.00 | 230.5 | 52.27% | 84.51 | 0.849 | 0.803 | 0.746 | 13.40 |
| 20% | II | 70.00 | 171.0 | 27.51% | 53.40 | 0.879 | 0.842 | 0.780 | 12.83 |
| 40% | I | 51.25 | 94.0 | 13.94% | 37.93 | 0.883 | 0.845 | 0.764 | 12.74 |
| 40% | II | 28.75 | 64.0 | 5.67% | 22.38 | 0.906 | 0.885 | 0.819 | 12.32 |

For final success q, compare `(2 − investment + q × bonus + (1 − q) × recovery earnings) / (0.5 + q × win minutes + (1 − q) × (4 + recovery minutes))`. Use 95% at 8 minutes and bonus 6 against 85% at 9 minutes with 4 invested and bonus 12. Final rates include death risk after aid. These elapsed budgets absorb any revival time. Assume a successful III replaces itself and enough funds for the selected arm. Loss here follows a profitable first group. Lower-tier bonuses are 4 and 5. No price assigned to ordinary loot. A III quit takes one minute including setup and always needs recovery.

**Adverse case.** Despite twice the bonus, enhancement loses on net rate in all four rows. With no reserve, 20% promotion leaves over half still recovering at ten starts. Test a stronger completion offer around the measured tie, or a cheaper investment, before choosing a price. Ask CHII how long recovery should remain attractive. No same-tier rescue or guaranteed award follows.

**Free I changes the answer.** A two-unit first group followed by immediate abandonment in one minute earns **2.000/min** against **0.691/min** sealing at 90% success. Test a prospective first credit of one at a resolved chapter, a second later and the same completion award. At 1.5 minutes to the first credit plus 0.5 overhead the exit rate is **0.500/min**. Below about 0.95 active minutes it overtakes the basic control again. Reprice if fast paths or ordinary pickups still dominate. No minimum timer, fee for basic I or clawback of any confirmed amount.

**Three rewards for two attempts.** The [earlier comparison](https://github.com/alkimiya-works/celestial-path/blob/dc51ee0a8d7317dc93e3747cbfe450f90ace21ef/design/REWARD_LOOP.md) values three V receipts at 23.805 active minutes at 476.10 s each and 4.77 expected rank I equivalents. Consider two temporary guard uses consumed on start, even on failure. Raising final success from 85% to 95% adds only `2 × 0.10 × 1.59 = 0.318` expected equivalents. Reject the exchange for needed gear. For inactive duplicates, compare 0.20 expected avoided losses across the two starts with keeping a spare for another build. At ten wins the three-then-two cycle sacrifices six receipts for four uses. No actual inventory consumption, conversion service or V recovery estimate is assumed.

## Replay and restoration

The checker rejects stale price, revision, host, seed, build, layout, aid and offer, and refuses missing stock, funds or evidence. Starting from 10, debit 4 once, leave 2 pending, confirm to 8. Replay across revival, final loss or abandonment leaves 8. An alternative seal adds 6 once to reach 14 even with refused inventory. A late authorised earning can resolve its own pending record. Duplicate and foreign events cannot dispatch. Compare both orders of a recoverable fall and final proof. One uses aid, one does not. Each settles once. Unsafe revival stays on hold.

The restoration model recomputes a 4% contribution from the **current** baseline. A swap from 100 to 120 gives 104 then 124.8. Reapplying after revival stays at 124.8. Removal, changed character, invalid witness, unsupported effect or MainField gives 120. Restoring the external allocation never reactivates the previous run. In-memory copies model replay only. They cannot prove durable writes, a live effect or safe recovery after every backup rolls back. Require independent revision proof before spending again.

## Review order

Checked against dev `fef72d5` on 2026-12-13. These are staged comparison inputs. Each PR was open with no submitted reviews or checks reported at inspection. Historical controls remain useful for detecting accidental reuse.

| Input | Comparison and remaining gate |
| --- | --- |
| [#28 · 318fdf9](https://github.com/alkimiya-works/celestial-path/blob/318fdf9ca6a411fd0dfc7d21fd33b7a0d96b5717/design/OBJECTIVES.md) | Review the matched builds and six recomputed schedules first. Keep ordinary objective resolution, six draws and stable `twisted_chronicle` for **Twisted Alliance**. Its older death stop covers terminal loss only. #22 owns the simultaneous recovery question. |
| [#31 · fe5400e](https://github.com/alkimiya-works/celestial-path/blob/fe5400e6f5b850e651f14173b49183e8c4d4cafc/design/TIERS.md) | Recheck layout and price against those timings. v2 still carries a historical boss and eight extra fast seconds. Use v3 ordinary times. Do not apply the higher layout premium twice. |
| [#32 · 1b24415](https://github.com/alkimiya-works/celestial-path/blob/1b2441585526a710aa921ad63423b5b33da2d953/design/REWARDS.md) | Check the seven v4 site families against the ordinary finish. Keep [v3 boss-bound delivery](https://github.com/alkimiya-works/celestial-path/blob/12d675586ef77a3411da4d810b4f6faf2ed0f300/design/data/rewards.json) and the earlier fusion study as controls. No specialisation credit in a vanilla request. |
| [#34 · 87b6b29](https://github.com/alkimiya-works/celestial-path/blob/87b6b29b44c58b1489ccd02972ca8cac3164c42b/design/TILESETS.md) | Rewalk each site for movement, threat readability, selective departures and safe revival. Historical boss footprints supply no timing or ordinary exit requirement. |
| [#16 via #45 · d17b40a](https://github.com/alkimiya-works/celestial-path/blob/d17b40a07d68e47f2b485899f2592dd333e4f6b5/design/ATLAS.md) | Reprice connected routes, stock recovery and preview invalidation. Keep admission, graph and profile ownership with #16. Test character revision binding independently. |

Keep [the separate boss mission](https://github.com/alkimiya-works/celestial-path/issues/41) independent. Refer the recovery tail, enhancement trade-off, first earning trigger, simultaneous fall order and any expansion beyond reversible run effects to CHII. [Maintainer gates](PROGRESSION.md#implementation-sequence-and-maintainer-tests) stay closed.
