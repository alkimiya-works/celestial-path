# Testing a developed build

**Offline study · 2026-12-13.** Read the [player proposal](PROGRESSION.md) first. Every price, chance, receipt and wall-time budget in this study is hypothetical. There is no measured active time, contact count or earning rate for these builds. Start with the **50% / 75%** credit trial and compare **4/15** against **2/12**. The cheap-reset case still favours quitting and the costlier offer can lose its edge. Neither is a production recommendation.

Run the [checker](../analysis/design/check_progression.py) from a clean checkout with standard-library Python 3.14. The default checks the [proposal data](data/progression.json), negative cases, eight result tables and historical comparisons. `--pins` is a compatible spelling for the same offline checks. `--tables` prints the computations for review instead of comparing Markdown.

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

Compare one illustrative marked **group inside a pack**, independent of the number of packs, its position and the route. The leader has 400 assumed HP, the axe escort 430 and each courier 700. Use expected damage as a deterministic threshold proxy. Compare hitting the leader alone and all four together. Each cell gives **actions / seconds until leader falls / escort outcome**. This isolates action time. Mark effects, approach, acquiring a perfect guard, other groups and finishing both couriers are outside the comparison.

| Build | Leader only | After guard | All four | After guard on four |
| --- | --- | --- | --- | --- |
| Crowd | 5 / 2.50 / leaves | 5 / 2.50 / leaves | 3 / 1.50 / dies | 3 / 1.50 / dies |
| Focus | 4 / 2.08 / leaves | 4 / 2.08 / leaves | 4 / 2.08 / leaves | 4 / 2.08 / dies |
| Guard | 4 / 2.08 / leaves | 3 / 1.56 / leaves | 4 / 2.08 / leaves | 3 / 1.56 / dies |
| Hybrid | 4 / 2.00 / leaves | 4 / 2.00 / leaves | 3 / 1.50 / dies | 3 / 1.50 / dies |

Crowd saves one second by sweeping at the cost of the escort. Guard can isolate after a perfect guard in 1.56 s and still allow withdrawal. Waiting more than 0.52 s wipes out Guard's leader-only speed gain. Focus can let the escort leave even after unguarded overlap. Hybrid benefits from the overlap while retaining its four-hit leader option. Repeat on **Twisted Alliance** with a four-per-side pact. Concentrating on one side can leave four alive. Hitting two per side leaves the pact open. Clearing both in the same update resolves one pact. Test whether Crowd and Hybrid still choose to spare one side.

A confirmed leader fall plus two player courier kills means three objective deaths, two personal kills and one possible departure. Resolve matching deaths in the batch before retiring the escort. A simultaneous player kill of the escort adds one personal kill and removes that departure. Duplicate identities add nothing. A missing leader keeps the encounter open. Count a distinct bound primary from footage at first live exchange only. Keep contact, death, personal source and departure evidence separate.

## Density and measurement

**Current baseline.** [#27 settings](https://github.com/alkimiya-works/celestial-path/blob/0e5d1361943bb78ec2cd3e00e45e9f8ea75c8873/source/CelestialPath.ini), [gate and sequence](https://github.com/alkimiya-works/celestial-path/blob/0e5d1361943bb78ec2cd3e00e45e9f8ea75c8873/source/combat_loop.c) and [offline report](https://github.com/alkimiya-works/celestial-path/blob/9d82509b8932661ecb21b0e7bc0f00114bb7b51a/reports/density-test-build-2026-12-13.md) agree on these configurable defaults. The later test roster changes leave density unchanged.

- A **pack** brings up to 24 primaries from **one** direction, rotating through six around the player. The nominal centre is 14 m out. Members occupy a 6 m circle around it. Attempts are sequenced at the configured 150 ms interval. A **group** is a role unit within a pack. The test volumes are 238 = 9 × 24 + 22 and 300 = 12 × 24 + 12. Neither sets the number of objectives.
- Before the next pack, require room for twice its size plus 16 tracker entries. Insufficient space cuts the harness plan. Hold the original offer for review. Wait at least two seconds from the previous pack's last spawn attempt, require at most two live earlier primaries **combined**, then hold only for a positive FPS sample below 15 with live primaries. Zero means no sample. Up to 26 primaries can coexist. Count companions and bodies separately. A gate opening supplies no proof of resolution, departure or engagement.
- Select **[Density] Boss=0** for ordinary trials. The harness defaults to Boss=1. The default density limit is 1,800 s, distinct from [Combat] at 900 s. Neither measures active play. Verify zero boss requests and final departures separately under [#40](https://github.com/alkimiya-works/celestial-path/issues/40).

**Maintainer measurement.** Aim for **300 active seconds and 100–300 actually engaged** on ordinary clears, including fast builds. The [objective direction](https://github.com/alkimiya-works/celestial-path/issues/13#issuecomment-7651095768) and [density follow-up](https://github.com/alkimiya-works/celestial-path/issues/37#issuecomment-7653644241) provide no measured rate for this model. Preserve fast wins, credits, bonuses and ticket outcomes. Investigate future layouts and choices if targets are missed. Never impose time gates, extra kills, idle waits or health padding.

1. Record build, settings, card, seed, character, gear, allocation and outcome. Pair comparable runs. Preserve the density summary and pack-start records for load, peak counts, failures and holds. Do not derive elapsed combat or contacts from a HUD, actor count, kill count or configured gap.
2. From **footage only**, record each bound primary's first live exchange. Repeated contacts count once. Unseen deaths and withdrawals establish none. Merge overlapping bouts of combat and purposeful travel. Exclude loading, setup, idle gaps, menus, revival downtime, cleanup, departures and separate bosses. Keep total elapsed time from preparation through return for economic comparisons. Leave incomplete evidence unknown.
3. For complete observations run `python -I analysis/design/check_progression.py --observations runs.json`. Supply a local JSON object with `"schema_version": 1`, `"source": "footage"` and a nonempty `runs` array. Each row needs unique string `run`, matched cohort label `arm` (include site, build, tier, price and exit threshold), `result` (seal, fail or abandon), positive `elapsed_s`, sorted disjoint `active_intervals_s` as start/end pairs and `engaged_primary_ids` as strings. Also enter confirmed nonnegative integers `earned`, `seal_bonus`, `fee` and ordinary `pickups`. Exclude unresolved receipts. Use the same pickup unit throughout. The importer reports sample size, mean active seconds, mean distinct contacts and separate aggregate net and pickup rates per arm and outcome. It cannot validate footage or authorise grants.

## Ten openings each

Three prior ordinary seals unlocked III. Start with four Star Remnants, three points, the last III ticket, no II and one independent boss opportunity. Buy Counter or Wake for four before opening 1. Each ledger has ten ordinary starts **plus** a three-minute detour B after start 5. Compare the same Hunt on 1 and 10. Each star (*) adds a half-minute recovery after the first fall with one aid. A second fall ends 2. The last revival still allows 7 to seal.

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

**Trial A** pays +1 at 25% and +1 at 75%. **Trial B** pays +1 at 50% and +1 at 75%. Freeze N valid group predicates on entry and require `ceil(N × percentage / 100)` distinct confirmations. The [ledger](PROGRESSION.md#from-preview-to-return) survives overlap, partial evidence, revival and replay. The checker stops at every boundary on one-, seven- and eight-group examples. For eight groups, exiting at 0/2/4/6/8 resolutions before a seal leaves 0/1/1/2/2 in A or 0/0/1/2/2 in B. Resolve two in the same batch if both thresholds are crossed. Each threshold pays once. No withdrawal credit, elapsed requirement, loss penalty or clawback.

Compare separate **wall-minute budgets**, independent of pack timing. Control assumes 0.5 overhead, 8 to win, 4 to lose and exits at 2/4/6. Fast halves all except overhead. Cheap reset assumes 0.1 overhead, 8/4 and exits at 0.4/1/2.5. Slow return uses control with overhead 2. In every arm the failure follows one confirmed credit, before the second. Hold failure progression fixed at 50% even if a batch takes longer. These scenarios do not estimate encounter latency.

| Free I | Seal | Fail | Play | 25% | 50% | 75% | Play loot | Exit loot |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Control | 0.706 | 0.222 | 0.679 | 0.400 | 0.222 | 0.308 | 0.123 | 0.400 / 0.222 / 0.154 |
| Fast | 1.333 | 0.400 | 1.279 | 0.667 | 0.400 | 0.571 | 0.233 | 0.667 / 0.400 / 0.286 |
| Cheap reset | 0.741 | 0.244 | 0.714 | 2.000 | 0.909 | 0.769 | 0.130 | 2.000 / 0.909 / 0.385 |
| Slow return | 0.600 | 0.167 | 0.573 | 0.250 | 0.167 | 0.250 | 0.104 | 0.250 / 0.167 / 0.125 |

All rates are per total minute. **Seal** pays six. **Fail** keeps one. **Play** divides expected earnings at 90% success by expected minutes. **25%** applies to A, **50%** to B and **75%** to both. Quitting at 25% in B pays zero. The last two columns price ordinary pickups separately, assuming one each start even on exit, in 25/50/75 order. Zero collected means zero pickup rate. No conversion to Star Remnants.

**Test B alongside A.** Under control, earning one earlier than 1.47 total minutes or two earlier than 2.95 beats playing through. Cheap resets breach both limits even in B. B also leaves a player who fails at 40% with nothing earned. Record that frequency, pickup value, time to the first useful purchase and quits around each threshold before choosing. If either loop dominates, revisit the distribution of objective effort and future offers. Keep legitimate fast play intact.

## What recovery costs

**Conditional comparison with [#45](https://github.com/alkimiya-works/celestial-path/pull/45).** A basic III success gives two combat units and six bonus. Test enhancement fee/bonus pairs 4/12, 4/15 and 2/12. Assume eligible connected routes, sufficient funds and independent final success after aid of 95% basic, 85% enhanced and 90% below III. Spend 0.5 minutes per opening plus 8 per basic win, 9 per enhanced win or 4 per loss, including any revival time. All failures keep one earned unit. First compare **completed and failed attempts separately**, before buying back access. Ordinary pickup rates use the same one-per-start stress case.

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

**Recoverable fall on the final update.** Compare both policies on a complete batch before making any irreversible decision. Test proof then fall, fall then proof, replay and a prior stop. Verify the final objective, every required departure, ownership and no outstanding work. Unknown ordering or contradictory evidence needs a hold.

| Same update | Spend aid first | Seal first if conclusive |
| --- | --- | --- |
| All final requirements and departures proven, no earlier stop | Consume one aid and recover safely, then seal once | Seal once with aid intact |
| Requirement missing or departure outstanding | Use one aid to continue the same fight, no seal | Same |
| Earlier failure, abandonment or technical hold | Respect stop, no revival or seal | Same |
| Departure status unknown | Technical hold, preserve balance and aid | Same |
| Unsafe recovery where aid is needed | Technical hold, no debit or seal | Same |

Test the conclusive seal first to avoid a needless revival, then compare recovery safety and feedback. Neither policy is approved. Exhausted aid and uncertain event ordering must not inherit the recoverable exception. Refer terminal conflicts to [#22](https://github.com/alkimiya-works/celestial-path/issues/22).

The restoration model recomputes a 4% contribution from the **current** baseline. A swap from 100 to 120 gives 104 then 124.8. Reapplying after revival stays at 124.8. Removal, changed character, invalid witness, unsupported effect or MainField gives 120. Restoring the external allocation never reactivates the previous run. In-memory copies model replay only. They cannot prove durable writes, a live effect or safe recovery after every backup rolls back. Require independent revision proof before spending again.

## Review order

The [small historical fixture](../analysis/design/fixtures/pr46/historical.json) isolates the original 40e53b7 comparison and its earlier inputs. The old 1.95 seconds per death, six schedule totals and boss-bound controls have no role in current timing or payouts. When a draft exists in `design/data/`, all commands read it and check the historical fields below. Otherwise they explicitly report fixture mode. Malformed, incompatible and stale inputs fail the check. These checks cover only the stated comparison fields. They do not certify entire upstream schemas.

| Historical input | Checked scope and next review |
| --- | --- |
| [#28](https://github.com/alkimiya-works/celestial-path/pull/28) · 318fdf9 | Recompute six required and optional totals and check the ordinary terminal. Revisit group identities, overlap and final departures when the replacement lands. |
| [#31](https://github.com/alkimiya-works/celestial-path/pull/31) · fe5400e | Require the tier and modifier pair together. Check variants, historical boss distinction and stale-offer hold. Reprice actual risk. |
| [#32](https://github.com/alkimiya-works/celestial-path/pull/32) · 1b24415 | Compare seven ordinary cards, holds, terminal and single request. The older boss trigger and fusion trade are separate controls. Keep delivery open. |
| [#34](https://github.com/alkimiya-works/celestial-path/pull/34) · 87b6b29 | Check site, tier, objective, variants and holds. Rewalk the new footprint and recovery points. |
| [#45](https://github.com/alkimiya-works/celestial-path/pull/45) · d17b40a | Check conditional admission, pending rates, terminal, variants and site editions. Revisit stock policy and revision binding. |

The coordinator owns integration after these parallel drafts land. A changed schema requires a new comparison or adapter before use. The board, sample group and credit trials do not consume route counts or historical active-time fields. Keep [boss access](https://github.com/alkimiya-works/celestial-path/issues/41) independent and [maintainer gates](PROGRESSION.md#implementation-sequence-and-maintainer-tests) closed.
