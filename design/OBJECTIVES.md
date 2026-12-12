# Three Forbidden Chronicles of Hernand

Alustin finds three accounts of the same fight after Umbra's fall. In one the bandits hold every approach. In another they are carrying orders between their leaders. In the third, White Crow recognizes the soldiers protecting them. The Atlas lets you choose which account to enter. Each ends with **one map boss**.

**All routes are on hold.** The [owner's direction](https://github.com/alkimiya-works/celestial-path/issues/13#issuecomment-7651095768) calls for at least **300 seconds of meaningful play** per completed map, a minimum scale of **50–100 enemies** and preferably **100–300**. Test every regular offer from I through V against the preferred range, including its efficient route. A quick clear stands. If a site repeatedly plays short, test its [alternate schedule](#alternate-schedules) separately.

| Atlas choice | Fights | Planned primaries | Minimum target deaths | Most survivors withdrawn | Fast active s | Typical active s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [Purge](#purge) | 23 | 238 | 238 | 0 | 356.08 | 499.40 |
| [Hunt](#hunt) | 28 | 300 | 238 | 62 | 356.08 | 559.85 |
| [Twisted Chronicle](#twisted-chronicle) | 28 | 300 | 238 | 62 | 356.08 | 573.80 |

These are **projections** for a fresh uninterrupted run. Counts exclude the boss. Time includes it once. Actual enemies faced and active seconds remain **unmeasured**. [PoC 2](../reports/poc2-live-verification-2026-12-12.md#2-stage-results) demonstrated one three-pack fight of twelve followed by a boss in `RoguelikeField`. Even a second fight needs [sequence support and sustained limits in #37](https://github.com/alkimiya-works/celestial-path/issues/37). The [contract](ENGINE_CONTRACT.md) gives no safe simultaneous or cumulative capacity.

## Playing the route

The [draft](data/objectives.json) orders each route into four chapters. A chapter changes the problem on familiar ground. It adds no gate, forced march or loading screen. In an open space, choose the next angle by finishing a pack near cover or moving back into a clear lane. At a bend, choose whether to keep both approaches in sight or cut across to one group. A stationary player who can handle the pressure may stay put. Test that shortcut too.

The tables give **primaries / minimum deaths** per chapter. Fight names such as `fork` refer to specific groups in the draft. They describe intentions for a walked site. The engine still needs to verify that placement relative to a moving player preserves those decisions. No special AI, fixed world spawns or new markers are assumed.

## Purge

**Atlas** · *Purge • 23 fights • Clear every bandit pocket • One boss*

| Chapter | Primaries / deaths | Choice on the ground |
| --- | ---: | --- |
| Opening | 53 / 53 | Start with two groups of four in `fork`. Finish the exposed side for retreat space or meet the second group before the two mix. The next `ring` adds a third approach. |
| Pressure | 60 / 60 | Three smaller groups in `split` give way to two triples in `shear`. Use the short fight to change the angle from which you meet the next twelve. |
| Turn | 66 / 66 | In `wall`, two groups carry only axes and maces. In `cross`, two groups include paired bola carriers. Turn toward the new pressure before chasing a lone bandit. |
| Final approach | 59 / 59 | Leave the last `cross` on ground where you have room to evade the boss. Try the reverse order on replay. |

**Fight 1/23 • Opening** · **Bandits 5/8 • Swept 5/238**. All original members count even if their packs mix. The last target closes this pocket. A recurring search for a straggler is a site problem. Success feels like making room and keeping it.

## Hunt

**Atlas** · *Hunt • 28 fights • 67 dagger leaders and 171 bola couriers • One boss*

The orders must never reach the next band. Each dagger leader is a designated elite at native stats. Each bola carrier is a courier who remains a target after the leader falls. An axe or mace identifies an escort. Only the fallen leader's surviving escorts withdraw, even when packs cross. The courier role requires no fleeing behavior. Test the [control leader](BOSS_CANDIDATES.md#screening-and-exclusions) and both weapon cues at combat distance. If the player cannot identify a target before attacking, hold the lineup.

| Chapter | Primaries / deaths | Choice on the ground |
| --- | ---: | --- |
| Opening | 73 / 59 | In `pair`, one leader has two escorts and the other has one. Reach the better guarded leader first to open a flank, or pick the nearer one and cut across to the couriers. |
| Pressure | 73 / 60 | In `relay`, four couriers form a separate group. A turn to keep them visible can be worth more than rushing the nearest leader. |
| Turn | 81 / 68 | In `column`, two leaders stand among couriers without escorts. Compare the quick opening against them with the space gained by removing the guarded leader first. In `squad`, each leader has one escort. |
| Final approach | 73 / 51 | After the last courier group in `net`, `court` has three leaders and nine escorts. A clean finish needs just the three leaders. Watch the flanks empty one at a time. |

**Fight 1/28 • Opening** · **Leaders 1/2 • Couriers 2/3 • Map 3/238**. Hide a zero-size role in `court`. Escort deaths never advance that counter. A player can leave **62** escorts standing across the route. If killing everyone is always the quickest way to identify the leaders, revise the cue or the roster.

## Twisted Chronicle

**Atlas** · *Twisted Chronicle • 28 fights • 176 bandits and 12 pacts • Break either side of each pact • One boss*

The raiders have written Hernand's soldiers into their own ranks. Defeat one side of a mixed formation and the other vanishes from the account. The next pact starts fresh. You can spare **every soldier** or turn against the garrison in one fight without committing to that choice for the map.

| Chapter | Primaries / deaths | Choice on the ground |
| --- | ---: | --- |
| Opening | 73 / 57 | Sweep two ordinary groups. In `oath`, the uniform you would usually trust closes beside a raider. Keep both in view and pick a side to finish. |
| Pressure | 70 / 56 | In the two-pack `vow`, choose four of one side. Compare that short crossing with the next three-pack pact. Use the six ordinary foes in `shear` to turn back toward open ground. |
| Turn | 80 / 64 | Two pacts run back to back. Slip past shields to spare the soldiers in the first, then test whether attacking the soldiers buys a safer exit in the second. |
| Final approach | 77 / 61 | Three ordinary bands give way to `oath` and `line`. Stay on the same side through both or switch when the mixed pack with two bola carriers cuts across your route. |

**Fight 2/28 • Opening** · **Hernand 3/6 or raiders 3/6 • Pacts 0/12**. A split of six deaths leaves both sides standing. At 6/6 and 3/6 withdraw the three survivors. At simultaneous 6/6 on both sides, withdraw none and close one pact. Ordinary sweeps show **Swept** against 176. Extra pact deaths cannot replace a later sweep or pact.

Only the three listed Hernand soldier names may be twisted. The mixed actors stay allied to each other and hostile to the player in both directions. Scope this override to the active group and remove it on retirement. [Stage D](../reports/poc2-live-verification-2026-12-12.md#24-stage-d-twisted-run-through-the-atlas-run-2) and the [tester](../reports/poc2-live-verification-2026-12-12.md#3-tester-observations-in-game) support this alliance without crime or infighting in a **single** fight that required all twelve deaths. Selective withdrawal during play still needs [#29](https://github.com/alkimiya-works/celestial-path/issues/29).

## What counts as a full map

Count a **faced enemy** once at its first live exchange with the player. Require a bound primary that attacked or closed on the player within a playable lane, or that the player engaged while alive. Use correlated observations and timecoded footage. A visual pop-in, request, successful bind, death, corpse, attachment, repeat aggro or withdrawal alone supplies no evidence. An escort who actually fought before leaving still counts once. An unseen escort contributes zero. Exclude the boss and separate attempts. If evidence cannot distinguish actors, record the gap and hold the test.

If every required target engages and every optional survivor leaves unseen, the player faces **238** enemies on each efficient route. If half the optional enemies also engage, the projections are **238 / 269 / 269**. These are hypotheses. A leader falling before engagement still advances Hunt but reduces that estimate by one. Audit requests, bindings, distinct contacts, confirmed deaths by source, personal kills, confirmed withdrawals and unresolved identities separately.

### Timing model

| PoC 2 observation | Pack interval | Roster bound by | Boss fight | Total |
| --- | ---: | ---: | ---: | ---: |
| [Standard](../reports/poc2-live-verification-2026-12-12.md#23-stage-c-standard-run-run-1) | 25.5 s | 2.1 s | 39.7 s | 68.3 s |
| [Mixed](../reports/poc2-live-verification-2026-12-12.md#24-stage-d-twisted-run-through-the-atlas-run-2) | 28.8 s | 3.53 s | 23.3 s | 55.2 s |

Both bosses were the HP-scaled control. The mixed binding interval comes from 14:11:54.566 to 14:11:58.096. Subtract the entire setup interval even if combat overlapped it. Divide by twelve and truncate to hundredths for **1.95 s** per standard death and **2.10 s** per mixed death. These two samples give rough planning rates. They say little about a particular build, a courier or a new boss. Ten full standard intervals and the longer boss would still give only 294.7 s.

- **Fast.** Focus exclusively on required targets. Take the lower rate for every fight, cut pack time by 25%, use no traversal credit and allow eight seconds for one boss. All three routes give `238 × 1.95 × 0.75 + 8 = 356.075` s.
- **Typical.** Defeat half the optional enemies too. Allow four seconds of active repositioning at each of three chapter changes, only outside combat, plus one 23.3 s boss. Purge uses 238 standard deaths. Hunt uses 269. Twisted uses 176 standard and 93 mixed. Its estimate is `176 × 1.95 + 93 × 2.10 + 12 + 23.3 = 573.8` s.
- **Sensitivity.** Shortcuts remove all separate movement. The fall case removes boss time entirely. The burst case pairs an eight-second boss with still quicker pack clears. For the slow case, clear everything at 125% of the corresponding rate with twelve seconds of positioning and the longer observed boss. Round totals half up to hundredths for reproducibility.

| Scenario, active seconds | Purge | Hunt | Twisted Chronicle |
| --- | ---: | ---: | ---: |
| Fast pack combat alone | 348.08 | 348.08 | 348.08 |
| Shortcut, 30% shorter packs, boss fall | 324.87 | 324.87 | 324.87 |
| Burst, 35% shorter packs, quick boss | 309.67 | 309.67 | 309.67 |
| Burst, 35% shorter packs, boss fall | 301.67 | 301.67 | 301.67 |
| Same fall with two deaths before contact | 299.13 | 299.13 | 299.13 |
| Extreme, 40% shorter packs, quick boss | 286.46 | 286.46 | 286.46 |
| Combined, 40% shorter packs, two deaths before contact, boss fall | 276.12 | 276.12 | 276.12 |
| Slow full sweep | 631.83 | 782.95 | 806.20 |

**Why 238?** At 35% shorter pack times with no separate movement or boss time, the first whole number of targets above 300 seconds is `ceil(300 / (1.95 × 0.65)) = 237`. Allow one extra target in case a self-death costs an entire exchange. PoC 2 recorded a self-death, but its effect on combat time is unknown. Earlier plans with 223 / 222 / 222 required deaths missed even with an eight-second boss (290.65 / 289.39 / 289.39 s). The revision adds two small pockets in Purge, varies guarded and exposed leaders with more couriers in Hunt, and rebalances ordinary groups and pacts in Twisted. The latter two still let 62 opponents leave alive.

**The margin is thin.** Keep the three misses as regression cases. In the combined test two required targets die before contact, all other required targets fight at the faster rate, all optional enemies leave unseen and the boss falls immediately. With no movement credit the normal routes give `(238 − 2) × 1.95 × 0.60 = 276.12` s. Both early deaths still advance their encounter. Neither supplies a contact or personal kill.

### Clock boundaries

Measure a clean attempt from player control in the ready field to the committed final death. Split the timeline into disjoint pack combat, purposeful movement between fights, boss combat, transition stalls and other idle time. Count only the first three. Movement under attack belongs to combat. Log loading, menus, time to first contact, cleanup stalls, post-clear delivery and return separately. No credit for waiting on placement, spawning or removal. No minimum timer or slow-route penalty. If #17 provides a deadline, start that separate clock on the first pack request and apply it through the boss including transitions.

## Alternate schedules

If a supported build repeatedly clears in under five minutes, withhold that site and schedule together. Try the matching alternate at the **same** site, tier, layout and boss in a separate test. Publish only a pairing that passes the full live checks. Fix the schedule before the Atlas preview and keep it through the clear. Never adjust to a player's speed, add a closing wave, delay progress, force laps or pad health.

| Alternate | Fights | Planned primaries | Minimum target deaths | Most survivors withdrawn | Fast active s | Typical active s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Crossroads | 26 | 260 | 260 | 0 | 388.25 | 542.30 |
| Dispatch | 28 | 300 | 262 | 38 | 391.18 | 583.25 |
| Broken Ranks | 28 | 300 | 260 | 40 | 388.25 | 590.30 |

Each chapter shows **primaries / minimum deaths**. The first encounter teaches the same choice and the last keeps the original finish.

| Alternate | Opening | Pressure | Turn | Final approach |
| --- | ---: | ---: | ---: | ---: |
| Crossroads | 53 / 53 | 68 / 68 | 72 / 72 | 67 / 67 |
| Dispatch | 73 / 64 | 73 / 67 | 81 / 74 | 73 / 57 |
| Broken Ranks | 73 / 63 | 70 / 62 | 80 / 70 | 77 / 65 |

- **Purge • Crossroads • 26 fights • Sweep 260 bandits • One boss.** Keep the whole opening. After the pressure chapter's `ring`, use an extra two-pack `fork` to pull clear of one approach before `wall`. In the turn, a six-enemy `shear` lets you reverse direction between two larger groups. The last `fork` asks which flank to leave open for `cross`. Reject a site where all three changes play as the same stationary sweep.
- **Hunt • Dispatch • 28 fights • 70 leaders and 192 couriers • One boss.** After `pair` and `relay`, three unguarded trios invite a direct attack on the couriers. In `screen`, only one of three leaders has an escort. Compare rushing that leader with clearing the exposed flank. The smaller `wing` repeats the choice across two packs. In 25 fights, targeting leaders can still drive escorts away. The final three leaders in `court` can cost the bandits nine escorts. Reject the mix if sweeping the couriers first always wins.
- **Twisted Chronicle • Broken Ranks • 28 fights • 220 bandits and 8 pacts • One boss.** Trade four pacts for ordinary fights. Keep two pacts per chapter. Practice choosing a side in separated four-per-side groups in Pressure, then face consecutive pacts in Turn and again at the end. Spare all 40 soldiers or change sides at each break. Reject the route if ordinary sweeps drown out the alliance or the player loses the two sides in the crowd.

### What the extra work buys

Use the [same model](#timing-model) for all six schedules. At 1.17 seconds per engaged target in the combined test, `ceil(300 / 1.17) + 2 = 259` required deaths would just cover the two lost exchanges. Compare one identical grant per clear using `100 × normal seconds / alternate seconds` for each published pace. These percentages describe modeled value per active minute.

| Alternate | Combined contacts | Combined active s | Slow full sweep s | Fast / typical rate vs normal |
| --- | ---: | ---: | ---: | ---: |
| Crossroads | 258 | 301.86 | 685.45 | 91.71% / 92.09% |
| Dispatch | 260 | 304.20 | 782.95 | 91.03% / 95.99% |
| Broken Ranks | 258 | 301.86 | 797.95 | 91.71% / 97.20% |

Typical clears take an extra 42.90, 23.40 or 16.50 seconds respectively. Purge adds three transitions. Hunt and Twisted keep the fight count but let fewer enemies withdraw. The smallest modeled margin is only 1.86 seconds. Two more lost exchanges would bring Crossroads and Broken Ranks to 299.52 seconds. Faster combat, overlapping attacks or unreliable placement can erase the margin too. Withhold the site for that objective if neither schedule meets the floor, preserves the decisions and stays enjoyable on the slower sweep.

## From selection to clear

[Schema v2](data/objectives.json) supersedes the single-encounter draft. Select `objectives[].id`, expand `schedule` by chapter in array order and look up each entry in `encounters`. Each pack is an ordered list of actor aliases. Resolve the exact [reviewed internal names](../data/2.06.1/poc2_keys.json) across base and DLC. Numeric suffixes belong to names. A reused recipe always creates fresh slots. `rules` assigns roles, target sets and withdrawal policy. `all` requires every instance of every present target role, `any` one complete side in that encounter. The three `controls` are diagnostic samples only.

Normal inputs remain unchanged. For a separate trial match `alternates.routes[]` by `id` and `variant`, use that **whole** schedule and plan, and include the three extra Hunt recipes in `alternates.encounters`. Keep the same rules, counters and boss. For example, Dispatch opens with **Fight 1/28 • Leaders 1/2 • Couriers 2/3 • Map 3/262**. The variant identifies a draft schedule for review. It requires no new in-game selection or runtime adjustment.

1. **Preflight.** Require [identity clearance](https://github.com/alkimiya-works/celestial-path/issues/30) for every name, excluding unresolved actors, summons and mercenaries. Verify the site's layouts, cue readability, [boss eligibility](BOSS_PLAYTEST.md#disposition) and all measured engine limits before offering the run. The [shortlist](BOSS_CANDIDATES.md) alone admits nobody. A fall may count for a player even if it fails a site test.
2. **Bind one encounter.** Show **Entering the chronicle**, then chapter, fight index and local counter in existing panel text. Use the run's approved player-relative radius and spread. Pace requests at roughly 150–250 ms each. Recheck the moving player's position and facing, reachable ground, boundary and room at each placement. No blind placement after a turn. Test the combat display without reopening the pausing Atlas.
3. **Resolve.** Keep each escort tied to its original pack. Accept an early confirmed death of an already bound actor during setup. Combine all valid deaths in the update before deciding withdrawals. Finish binding every planned slot before issuing them. Mark retiring actors before requesting removal. Show **Survivors leaving** until departure is confirmed. Unaffected groups keep fighting.
4. **Advance once.** Require the local goal, all bindings, each member confirmed dead or withdrawn, no outstanding requests and safe cleanup of dependents. Freeze that encounter's totals. Show **Next** with the next rule. Start only when #37 confirms capacity and safe placement. Track bodies until reclaimed. Never reuse a slot while it or a dependent is outstanding. Hold if cleanup safety is unknown. A fight or chapter pays nothing.
5. **Finish.** After the final settlement only, show **Boss approaching** and issue one request for the validated boss. Show **Defeat the map boss** on binding. Only its confirmed terminal death commits **Rift sealed**. Request one completion reward per cleared run. Show **Your kills** separately. [#19](https://github.com/alkimiya-works/celestial-path/issues/19) and [#33](https://github.com/alkimiya-works/celestial-path/issues/33) distinguish confirmed delivery, refusal and uncertainty. A late receipt may correct the display. Never repay on callback, load, retry or return, or substitute a second drop.

## Death credit

[Count each active designated target's confirmed death once, regardless of killer](https://github.com/alkimiya-works/celestial-path/issues/13#issuecomment-7647002535). Match run, attempt, encounter, pack, slot and spawn instance. A matching death notification or verified living-to-dead status transition can confirm the same terminal event. Deduplicate them. Ignore ambiguous, stale or unbound callbacks. Only a confirmed player source adds a personal kill, including a live escort killed before retirement. Ambient actors, children, extra spawn callbacks, cleanup deaths, corpses and leaves add nothing.

- Eleven player kills and the PoC 2 self-death complete a 12/12 pocket with eleven personal kills. The map continues.
- A confirmed fatal fall by the last leader in `court` gives 3/3 and no personal kill. A confirmed boss fall clears once even with no player kill. A phase change or disappearance cannot do so.
- A refusal binds nothing. A living unreachable target stays alive. An unexplained loss satisfies neither death nor withdrawal. Keep goals fixed and Abort available. Show **Encounter unresolved** and block advancement on missing evidence, unsafe placement or an outstanding leave. [#24](https://github.com/alkimiya-works/celestial-path/issues/24) owns missing-target recovery.

## Ending an attempt

For all three objectives apply **abort → player death → timeout → declared boundary failure** before same-update progress, including at the exact deadline and between encounters. Keep the first applicable result. A committed clear or stop is terminal. Ignore later events for scoring.

| Signal | Overlay and outcome |
| --- | --- |
| Abort or early return | **Chronicle abandoned**. Close voluntarily and return without payment. |
| Death or configured timeout | **Attempt ended • You fell** or **Attempt ended • Time expired**. Hand the reason to #22. |
| Boundary | **Return to the combat area** while warned. Keep progress active on a warning or correction. Only declared failure shows **Attempt ended • Outside the combat area**. |

Freeze local and map counters, cancel queued placements and pending boss work, disable scoped hostility and reconcile outstanding binds and leaves, including late arrivals. Retire owned actors, bodies and dependents before safe return. Escalate stalled cleanup to [#22](https://github.com/alkimiya-works/celestial-path/issues/22). Apply the same cleanup on clear. No stopped attempt pays. Show **Chronicle failed** and force return to the saved `MainField` departure point when #22 declares final failure. Any authorized retry needs fresh identity. Retry costs, carryover and chronicle acquisition remain open.

## Engine acceptance cases

Run `python -IB -X utf8 analysis/design/check_objectives.py` from the repository root. The [offline checker](../analysis/design/check_objectives.py) tests design arithmetic and illustrative events. It cannot measure contact, engine limits or play time.

| Owner | Case | Expected result |
| --- | --- | --- |
| [#17](https://github.com/alkimiya-works/celestial-path/issues/17) / #37 | Reuse a pack and slot in fight two, then deliver the first death again | Second target alive. No early boss, clear or grant. |
| #29 | Leader falls during binding, another falls with its escort | Count both leaders. Withdraw only their surviving escorts after binding. Other targets remain. |
| #29 | Pact splits 3 and 3, finishes 6 and 3 or reaches 6 and 6 together | Respectively stay active, withdraw three or withdraw none. Settle once. |
| [#21](https://github.com/alkimiya-works/celestial-path/issues/21) | Repeat the self-death, leader fall, boss fall and status callbacks | One credit per victim. No personal kills for those falls. Only one final request. |
| #37 / #24 | Binding fails, a leave is pending, next placement lies outside the site or boss disappears | No advancement through the gap. Permit safe abort. |
| #22 | Pair each stop with the last target or boss death in either order, or abort during transition | Stop wins. Cancel future work, no payout. A warning alone permits success. |

## Maintainer playtest

Only the maintainer, after approval, a full backup and a dedicated test slot per [AGENTS.md](../AGENTS.md#core-engineering-rules). Use `RoguelikeField`, log reward requests with grants and progression disabled, and record build, DLC, exact names, site, start position, facing, loadout and difficulty.

1. **Controls.** After #30 and [#18](https://github.com/alkimiya-works/celestial-path/issues/18), verify the PoC control and a living abort. Replay the logged self-death with eleven player kills, then substitute a last leader and the active boss. Record actual falls separately. Synthetic events cannot verify live behavior.
2. **Turnover.** Start with two fights. Turn and move during paced placement, change sight lines, abort during binding, withdrawal and transition, then try a fresh entry. Test timeout, warning with re-entry, declared failure, death and living boss abort separately with #22. Include the DLC field in death tests when available. Verify cleanup, ordinary soldiers, no crime, controls and the return point each time.
3. **Scale gradually.** Test the first chapter alone (53, 73 or 73 planned), then the full route. Record cumulative requests and separate peaks for pending requests, live primaries, dependents and bodies. Correlate every extra bandit actor and confirmed departure. Stop on unexplained loss, unsafe ground, accumulating actors, frame stalls, persistent hostility or failed return. Measure turnover before permitting overlap with corpses. [PoC 2 cleanup](ENGINE_CONTRACT.md#what-worked-in-game) sometimes took over six seconds.
4. **Compare routes.** Per admitted pairing, run ordinary, fastest focused and burst builds from the same start. Reverse pocket order, rush leaders past escorts, and try both pact sides and a mid-map switch. Include the stationary shortcut and a quick boss. Time the fastest valid clear separately from the median. Repeat the shortest route and check the slower full sweep for fatigue, stalls and target readability.
5. **Retest a short pairing.** Freeze the loadout, start, geometry and boss. Run the matching alternate from the opening, repeating the chapter and turnover checks. Compare the same focused, ordinary and slow routes. Count lost exchanges and isolate pack time from boss time. Record observed falls separately from the offline two-death stress test. Check whether players still turn in the extra pockets, pick the guarded leader and recognize the next pact without prompting.
6. **Withhold** any regular pairing below 300 active seconds or outside 100–300 evidenced contacts on a supported route. Investigate isolated anomalies and rework reproducible misses. Reject stalled turnover, fatigue or unreadable priorities even if the clock passes. Never withhold an earned clear. Record the exact schedule, changed decision, timing breakdown, actor totals, stop reason and receipt evidence in the live report before admission.

## Handoff across I–V

Use the same three reference schedules at **each** tier, including I, as a comparison baseline until tested. Join by objective ID and schema version. The ordered schedule, `plan` totals, timing assumptions and `admission` gates travel together. Recompute every affected value on a change.

| Consumer | Next check |
| --- | --- |
| [#12 / PR #31](https://github.com/alkimiya-works/celestial-path/pull/31) | Teach the opening on the default ring first, then test distance and spread separately before combining them. Screen each complete schedule against the layout, tier and boss before rolling. An alternate needs its own admission even at I. Never substitute after preview. |
| [#15 / PR #32](https://github.com/alkimiya-works/celestial-path/pull/32) | Keep reading normal `objectives[].plan.fast_active_s` and `typical_active_s`. Before adding an alternate, compare its own plan at the same tier and reward band using the [rate ratios](#what-the-extra-work-buys), then time full cycles. Check the first offer and repeat earnings. One grant per clear regardless of survivors. |
| [#14 / PR #34](https://github.com/alkimiya-works/celestial-path/pull/34) | Walk the full sequence and both approach choices. Verify placement after displacement, retreat room, pursuit, sight lines, turnover and the last boss. |
| [#16](https://github.com/alkimiya-works/celestial-path/issues/16) | Preview the planned fights, targets and one boss. Keep actual contacts, kills, duration, terminal outcome and receipt distinct in history. |
