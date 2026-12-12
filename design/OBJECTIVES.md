# Three Forbidden Chronicles of Hernand

Alustin finds three accounts of the same fight after Umbra's fall. In one the bandits hold every approach. In another they are carrying orders between their leaders. In the third, White Crow recognizes the soldiers protecting them. The Atlas lets you choose which account to enter. **Seal the rift when the final objective resolves and all required survivors have left.** The [new terminal rule](https://github.com/alkimiya-works/celestial-path/issues/40) separates [optional single-boss missions](https://github.com/alkimiya-works/celestial-path/issues/41) from ordinary replay.

**All routes are on hold.** The [owner's direction](https://github.com/alkimiya-works/celestial-path/issues/13#issuecomment-7651095768) calls for at least **300 seconds of meaningful play** per completed map, a minimum scale of **50–100 enemies** and preferably **100–300**. Test every regular offer from I through V against the preferred range, including its efficient route. A quick clear stands. If a site repeatedly plays short, test its [alternate schedule](#alternate-schedules) separately.

| Atlas choice | Fights | Planned primaries | Minimum target deaths | Most survivors withdrawn | Fast active s | Typical active s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [Purge](#purge) | 23 | 238 | 238 | 0 | 348.08 | 476.10 |
| [Hunt](#hunt) | 28 | 300 | 238 | 62 | 348.08 | 536.55 |
| [Twisted Chronicle](#twisted-chronicle) | 28 | 300 | 238 | 62 | 348.08 | 550.50 |

These are **projections** for a fresh uninterrupted run. Six [marked groups](#reading-the-ink) are drawn from the existing waves. They add no bodies or assumed seconds. Actual enemies faced and active seconds remain **unmeasured**. [PoC 2](../reports/poc2-live-verification-2026-12-12.md#2-stage-results) demonstrated one three-pack fight of twelve followed by a boss in `RoguelikeField`. Even a second fight needs [sequence support and sustained limits in #37](https://github.com/alkimiya-works/celestial-path/issues/37). The [contract](ENGINE_CONTRACT.md) gives no safe simultaneous or cumulative capacity.

## Playing the route

The [draft](data/objectives.json) orders each route into four chapters. A chapter changes the problem on familiar ground. It adds no gate, forced march or loading screen. In an open space, choose the next angle by finishing a pack near cover or moving back into a clear lane. At a bend, choose whether to keep both approaches in sight or cut across to one group. A stationary player who can handle the pressure may stay put. Test that shortcut too.

The tables give **primaries / minimum deaths** per chapter. Fight names such as `fork` refer to specific groups in the draft. They describe intentions for a walked site. The engine still needs to verify that placement relative to a moving player preserves those decisions. No special AI, fixed world spawns or new markers are assumed.

## Purge

**Atlas** · *Purge • 23 fights • Clear every bandit pocket • Six marked groups*

| Chapter | Primaries / deaths | Choice on the ground |
| --- | ---: | --- |
| Opening | 53 / 53 | Start with two groups of four in `fork`. Finish the exposed side for retreat space or meet the second group before the two mix. The next `ring` adds a third approach. |
| Pressure | 60 / 60 | Three smaller groups in `split` give way to two triples in `shear`. Use the short fight to change the angle from which you meet the next twelve. |
| Turn | 66 / 66 | In `wall`, two groups carry only axes and maces. In `cross`, two groups include paired bola carriers. Turn toward the new pressure before chasing a lone bandit. |
| Final approach | 59 / 59 | Choose between the two bola flanks in the last `cross`. Finish the exposed one or keep a path back through the mace group. The last bandit closes the rift. |

**Fight 1/23 • Opening** · **Bandits 5/8 • Swept 5/238**. All original members count even if their packs mix. The last target closes this pocket. A recurring search for a straggler is a site problem. Success feels like making room and keeping it.

## Hunt

**Atlas** · *Hunt • 28 fights • 67 dagger leaders and 171 bola couriers • Six marked groups*

The orders must never reach the next band. Each dagger leader is a designated target even in an unmarked group. Each bola carrier is a courier who remains a target after the leader falls. An axe or mace identifies an escort. Only the fallen leader's surviving escorts withdraw, even when packs cross. The courier role requires no fleeing behavior. Test the [control leader](BOSS_CANDIDATES.md#screening-and-exclusions) and both weapon cues at combat distance. If the player cannot identify a target before attacking, hold the lineup.

| Chapter | Primaries / deaths | Choice on the ground |
| --- | ---: | --- |
| Opening | 73 / 59 | In `pair`, one leader has two escorts and the other has one. Reach the better guarded leader first to open a flank, or pick the nearer one and cut across to the couriers. |
| Pressure | 73 / 60 | In `relay`, four couriers form a separate group. A turn to keep them visible can be worth more than rushing the nearest leader. |
| Turn | 81 / 68 | In `column`, two leaders stand among couriers without escorts. Compare the quick opening against them with the space gained by removing the guarded leader first. In `squad`, each leader has one escort. |
| Final approach | 73 / 51 | After the last courier group in `net`, `court` has three leaders and nine escorts. A clean finish needs just the three leaders. Watch the flanks empty one at a time. |

**Fight 1/28 • Opening** · **Leaders 1/2 • Couriers 2/3 • Map 3/238**. Hide a zero-size role in `court`. Escort deaths never advance that counter. A player can leave **62** escorts standing across the route. If killing everyone is always the quickest way to identify the leaders, revise the cue or the roster.

## Twisted Chronicle

**Atlas** · *Twisted Chronicle • 28 fights • 176 bandits and 12 pacts • Break either side of each pact • Six marked groups*

The raiders have written Hernand's soldiers into their own ranks. Defeat one side of a mixed formation and the other vanishes from the account. The next pact starts fresh. You can spare **every soldier** or turn against the garrison in one fight without committing to that choice for the map.

| Chapter | Primaries / deaths | Choice on the ground |
| --- | ---: | --- |
| Opening | 73 / 57 | Sweep two ordinary groups. In `oath`, the uniform you would usually trust closes beside a raider. Keep both in view and pick a side to finish. |
| Pressure | 70 / 56 | In the two-pack `vow`, choose four of one side. Compare that short crossing with the next three-pack pact. Use the six ordinary foes in `shear` to turn back toward open ground. |
| Turn | 80 / 64 | Two pacts run back to back. Slip past shields to spare the soldiers in the first, then test whether attacking the soldiers buys a safer exit in the second. |
| Final approach | 77 / 61 | Three ordinary bands give way to `oath` and `line`. Stay on the same side through both or switch when the mixed pack with two bola carriers cuts across your route. |

**Fight 2/28 • Opening** · **Hernand 3/6 or raiders 3/6 • Pacts 0/12**. A split of six deaths leaves both sides standing. At 6/6 and 3/6 withdraw the three survivors. At simultaneous 6/6 on both sides, withdraw none and close one pact. Ordinary sweeps show **Swept** against 176. Extra pact deaths cannot replace a later sweep or pact.

Only the three listed Hernand soldier names may be twisted. The mixed actors stay allied to each other and hostile to the player in both directions. Scope this override to the active group and remove it on retirement. [Stage D](../reports/poc2-live-verification-2026-12-12.md#24-stage-d-twisted-run-through-the-atlas-run-2) and the [tester](../reports/poc2-live-verification-2026-12-12.md#3-tester-observations-in-game) support this alliance without crime or infighting in a **single** fight that required all twelve deaths. Selective withdrawal during play still needs [#29](https://github.com/alkimiya-works/celestial-path/issues/29).

## Reading the ink

**Proposal for [#40](https://github.com/alkimiya-works/celestial-path/issues/40).** A fresh blot on a page of the chronicle singles out one four-person group. Across each map six groups carry ink. The player learns one danger in Opening and the other in Pressure. In Turn both can return in either order. The last chapter asks whether to keep the same target priority after the second reveal. A plain group always fights alongside the marked one. At least one whole unmarked fight separates appearances. The opening fight of every chapter and the final fight stay ordinary. No unique finisher, stat ramp, extra life, extra spawn or reward for chasing the mark.

**Before investment** show the objective, variant, planned fights, tier, site, #12 layout risk, proposed reward family and prerequisites, attempt terms if known, and both possible threats with counters. Example for the effect test, *Hunt • 28 fights • Six marked groups of four • Closing speed or linked hits • Drop a leader to scatter its escorts*. Lock the draw before preview. A retry uses the same card. Reveal the specific mark on approach, even if the player stays still. A mock caption for the first marked Hunt fight reads **Fight 5 • Group 1 • Two strokes • Closing fast**. Also show the four affected silhouettes, role labels, sector and counter. Keep the symbols with the actors when packs cross. Mark the dagger and bola objectives independently. Verify text and shapes without color or sound. Require time to read and act before either side can deal damage, with no forced wait. A pausing menu or a number without an identifiable pack fails this test.

### Two comparisons

Test an unchanged wave first. The **formation** card only exchanges placements among existing members of one group on the same ring. Slots 1, 2, 3 and 4 start at rear, wing, point and opposite wing in a stationary quartet. Motion can invalidate these intentions. The **effect** card keeps the original positions and proposes real changes on the marked primaries. Each mode has its own pair of possible marks. Each group receives exactly one. The modes never stack. Map-wide radius, spread, affix count and risk bands belong to [#12](https://github.com/alkimiya-works/celestial-path/issues/12).

| Mark and scope | What the player sees and what changes | Low-risk response and recovery |
| --- | --- | --- |
| Turnleaf · formation | A folded corner points inward. Swap slots 1 and 3. The former rear fighter now blocks the shortest way in. | Open the near lane first. If the gap closes, back into the clear lane and let the point separate. |
| Sidecut · formation | A hook points at the marked wing. Swap the point with the first different name at slot 2, then 4 if needed. The rear stays fixed. | Keep the rear visible and cross the exposed middle as the wing commits. If screened, turn outward and reacquire the wing before following. |
| Fleet Script · effect, unsupported | Two strokes next to each affected actor light beyond 6 m from the player. Test +15% travel speed while outside, native speed at or inside 6 m. No attack or animation speed change. | Meet the rush from an open lane instead of running straight back. Once the strokes go dark, turn toward the exposed pack. Sidestep into the cleared side if caught between groups. |
| Chorus · effect, unsupported | Joined rings light on each member within 4 m of at least one other active member of this marked group. Test +20% outgoing hit damage to the player while lit. One bonus regardless of neighbors. | Draw the edge away or take an exposed neighbor first. Commit when the rings split. If they rejoin, disengage sideways into cleared ground. Never require a special item or an optional kill. |

Use horizontal distance and a visible state at the start of the attack for the Chorus test. Never increase damage after the tell. Cancel the bonus if the link breaks or either actor retires. No bonus on an unreadable hit. Require the engine to verify switching, hit attribution and removal, including on cancellation. No changes to the player, ambient actors, attachments, other packs, later fights or the campaign. Reject combinations with blind approaches, unavoidable contact, no lateral escape, unreadable cues, type uncertainty, unsupported stat separation or unsafe removal. Both effects are unapproved hypotheses. Add **zero** seconds for them in every estimate. The [contract](ENGINE_CONTRACT.md) establishes neither effect. Formation trials also require identity, placement, tell and turnover evidence. The live allowlist is empty. An unsupported effect holds the card. A formation card needs separate selection and approval. Never substitute HP, a blank mark or another draw.

### Three decisions on seed 17

These examples use the normal effect fixtures in [schema v3](data/objectives.json). Counters illustrate one possible playthrough. Enemies may move. The marked group has its original objective and can leave alive.

- **Purge, fight 5, group 3.** In `cross`, Three mace carriers and one axe carrier share the Chorus mark. Watch which rings light as they converge. Rushing that knot risks linked hits while two other packs approach. Sweep a bola flank first, then pull the outside mace into that gap. If instead a mace falls to its death before contact, the pocket opens at **1/12**. Finish all twelve. Compare the next marked `ring` at fight 8, where Fleet Script rewards meeting group 2 early. Record whether the opening choice reverses.
- **Hunt, fight 5, group 1.** In `file`, Fleet Script marks a dagger, two bolas and an axe. Face the advancing dagger and let its escort leave. Both couriers remain required. If the second leader falls while the first escort is leaving, the panel reads **Leaders 2/2 • Couriers 0/4**. Confirm both departures, finish the four couriers and continue. Compare cutting the adjacent escort out by reaching the leader against circling a linked group at fight 14.
- **Twisted Chronicle, fight 7, group 1.** Chorus can link two soldiers with a bola carrier and an axe carrier in `vow`. For a merciful reading, pull one raider out and finish all four raiders across the two packs. At **Hernand 0/4 or raiders 4/4** the four soldiers leave, including both marked ones. If the uniformed side is already down three, switching to its last member instead can open the exit earlier. Fight 14 marks another pact with Fleet Script. Test whether keeping every soldier alive still feels deliberate.

### Draw and replay

Use one-based fight, pack and member numbers in the card. Fight numbers span the full route. The checker uses zero-based slots internally.

1. Enumerate fights in chapter order, then packs in order. Skip chapter openers and the last fight. Require a quartet, different names at rear and point, and at least one wing different from the point so both formation controls visibly move someone. For Hunt require a leader with an escort. Keep all pacts evenly mixed. Exclude failed identities before offering any card.
2. For each chapter form ordered combinations in enumeration order, taking **1 / 1 / 2 / 2** distinct fights and one pack per chosen fight. Leave a gap of at least two fight numbers. In Twisted require exactly one marked pact per chapter, with the extra mark in Turn and Final approach on a sweep. Reject an empty set. Each schedule marks **24** planned primaries, including optional survivors. That is 10.08% of 238, 9.23% of 260 or 8% of 300. Count pack density separately as six over `plan.pack_count`. A dagger identifies a leader whether marked or plain.
3. With a locked unsigned 32-bit seed, compute SHA-256 of compact UTF-8 JSON `[route_sha256,seed,"groups",chapter]`. Interpret the full digest as a big-endian unsigned integer modulo the count of legal combinations and take that zero-based index. This samples combinations, so chapters with many eligible packs can favor those fights. It makes no promise of uniform per-actor odds.
4. Pair the six marks in time order. Use the same calculation with `"bag"` and pair number 1–3 modulo two. Select that index from `elite_draw.modes[mode]` then the other index. The first pair spans Opening and Pressure. Compare modes with identical pack selections. The seed 17 effect vectors are `plan.fixture_draw` triples of fight, pack and mark. No in-play selection or adaptive redraw.
5. Resolve swaps before binding identities. Lock the result, labels and support for the **exact combination** including layout. Check at preview, reload and Enter. If anything is missing, stale or withdrawn, retain history, explain the hold and spend nothing. In play, a failed reveal or unsafe application interrupts the attempt. Clear the mark and account for every owned actor. Stop offering that combination until retested.

## What counts as a full map

Count a **faced enemy** once at its first live exchange with the player. Require a bound primary that attacked or closed on the player within a playable lane, or that the player engaged while alive. Use correlated observations and timecoded footage. A visual pop-in, request, successful bind, death, corpse, attachment, repeat aggro or withdrawal alone supplies no evidence. An escort who actually fought before leaving still counts once. An unseen escort contributes zero. Keep attempts separate. Exclude the PoC boss. If evidence cannot distinguish actors, record the gap and hold the test.

If every required target engages and every optional survivor leaves unseen, the player faces **238** enemies on each efficient route. If half the optional enemies also engage, the projections are **238 / 269 / 269**. These are hypotheses. A leader falling before engagement still advances Hunt but reduces that estimate by one. Audit requests, bindings, distinct contacts, confirmed deaths by source, personal kills, confirmed withdrawals and unresolved identities separately.

### Timing model

| PoC 2 observation | Pack interval | Roster bound by | Boss fight | Total |
| --- | ---: | ---: | ---: | ---: |
| [Standard](../reports/poc2-live-verification-2026-12-12.md#23-stage-c-standard-run-run-1) | 25.5 s | 2.1 s | 39.7 s | 68.3 s |
| [Mixed](../reports/poc2-live-verification-2026-12-12.md#24-stage-d-twisted-run-through-the-atlas-run-2) | 28.8 s | 3.53 s | 23.3 s | 55.2 s |

Both bosses were the HP-scaled control. The mixed binding interval comes from 14:11:54.566 to 14:11:58.096. Subtract setup even if combat overlapped it. Divide by twelve and truncate to hundredths for **1.95 s** per standard death and **2.10 s** per mixed death. These are rough rates from two observations. They cannot establish build performance, contact counts or the cost of an elite.

- **Fast.** Assume all required targets exchange once or more. Spare every optional opponent unseen. Use the lower rate everywhere, reduce combat time by 25% and credit no separate traversal. The three primary schedules give `238 × 1.95 × 0.75 = 348.075` s.
- **Typical.** Engage and defeat half the optional enemies too. Count four seconds of purposeful repositioning outside combat at each chapter change. Twisted projects `176 × 1.95 + 93 × 2.10 + 12 = 550.50` s. **Slow** clears everything at 125% of the corresponding rates with twelve seconds of positioning.
- **Migration from v2.** Subtract **8 / 23.3 / 39.7 s** respectively from fast, typical and slow estimates on every schedule. Zero boss time everywhere. Give no seconds for elite marks, risk, setup or waiting. Round half up to hundredths after checking the unrounded result.

| Scenario, active seconds | Purge | Hunt | Twisted Chronicle |
| --- | ---: | ---: | ---: |
| Shortcut, 30% shorter combat | 324.87 | 324.87 | 324.87 |
| Burst, 35% shorter | 301.67 | 301.67 | 301.67 |
| Burst with two deaths before contact | 299.13 | 299.13 | 299.13 |
| Extreme, 40% shorter | 278.46 | 278.46 | 278.46 |
| Combined, 40% shorter and two deaths before contact | 276.12 | 276.12 | 276.12 |
| Slow full sweep | 592.13 | 743.25 | 766.50 |

**Why 238?** At 35% shorter pack times the first whole number of exchanges reaching 300 seconds is `ceil(300 / (1.95 × 0.65)) = 237`. One extra covers a single lost exchange. Two pre-contact falls still count for the objective, but give no player kills or contacts and take that projection below the floor. At 40% shorter, even 238 clean exchanges fail. The prior quick-boss estimate of 286.46 s becomes 278.46 s. No elite adjustment rescues it.

### Six route stress test

The [shared study](https://github.com/alkimiya-works/celestial-path/issues/39#issuecomment-7653639466) asks what happens when a better build cuts another 5% off **combined** combat time. Hold contacts constant between combined and growth. Keep movement at zero. Fast and typical counts assume one distinct engagement per primary that dies. The slow column assumes contact with every planned primary.

| Route | Fast / typical faced | Combined and growth faced | Combined s | Growth s | Slow s |
| --- | ---: | ---: | ---: | ---: | ---: |
| Purge | 238 / 238 | 236 | 276.12 | 262.31 | 592.13 |
| Hunt | 238 / 269 | 236 | 276.12 | 262.31 | 743.25 |
| Twisted Chronicle | 238 / 269 | 236 | 276.12 | 262.31 | 766.50 |
| Crossroads | 260 / 260 | 258 | 301.86 | 286.77 | 645.75 |
| Dispatch | 262 / 281 | 260 | 304.20 | 288.99 | 743.25 |
| Broken Ranks | 260 / 280 | 258 | 301.86 | 286.77 | 758.25 |

Growth needs at least `ceil(300 / (1.95 × 0.60 × 0.95)) = 270` distinct exchanges under these assumptions or **272 required** to cover two losses. All six schedules miss. For Hunt or Twisted at 300 primaries that would leave at most 28 optional survivors. Shrinking the choice to spare opponents can undermine the objective. Withhold those combinations. A new schedule would need its own design review. Never add work during an earned clear.

### Clock boundaries

Measure a clean attempt from player control in the ready field to the final resolution, including required departures. Count only pack combat and purposeful movement between fights. Movement under attack belongs to combat. Log time to first contact, loading, menus, idle time, setup, transition and cleanup stalls, delivery and return separately. No credit for watching departures. A separate configured deadline runs from first pack request through resolution including transitions. The five-minute design floor never gates completion.

## Alternate schedules

If a supported build repeatedly clears in under five minutes, withhold that site and schedule together. Try the matching alternate at the **same** site, tier and layout in a separate test. Publish only a pairing that passes the full live checks. Fix the schedule before the Atlas preview and keep it through the clear. Never adjust to a player's speed, add a closing wave, delay progress, force laps or pad health.

| Alternate | Fights | Planned primaries | Minimum target deaths | Most survivors withdrawn | Fast active s | Typical active s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Crossroads | 26 | 260 | 260 | 0 | 380.25 | 519.00 |
| Dispatch | 28 | 300 | 262 | 38 | 383.18 | 559.95 |
| Broken Ranks | 28 | 300 | 260 | 40 | 380.25 | 567.00 |

Each chapter shows **primaries / minimum deaths**. The first encounter teaches the same choice and the last keeps the original finish.

| Alternate | Opening | Pressure | Turn | Final approach |
| --- | ---: | ---: | ---: | ---: |
| Crossroads | 53 / 53 | 68 / 68 | 72 / 72 | 67 / 67 |
| Dispatch | 73 / 64 | 73 / 67 | 81 / 74 | 73 / 57 |
| Broken Ranks | 73 / 63 | 70 / 62 | 80 / 70 | 77 / 65 |

- **Purge • Crossroads • 26 fights • Sweep 260 bandits • Six marked groups.** Keep the whole opening. After the pressure chapter's `ring`, use an extra two-pack `fork` to pull clear of one approach before `wall`. In the turn, a six-enemy `shear` lets you reverse direction between two larger groups. The last `fork` asks which flank to leave open for `cross`. Reject a site where all three changes play as the same stationary sweep.
- **Hunt • Dispatch • 28 fights • 70 leaders and 192 couriers • Six marked groups.** **Fight 1/28 • Leaders 1/2 • Couriers 2/3 • Map 3/262**. After `pair` and `relay`, three unguarded trios invite a direct attack on the couriers. In `screen`, only one of three leaders has an escort. Compare rushing that leader with clearing the exposed flank. The smaller `wing` repeats the choice across two packs. In 25 fights, targeting leaders can still drive escorts away. The final three leaders in `court` can cost the bandits nine escorts. Reject the mix if sweeping the couriers first always wins.
- **Twisted Chronicle • Broken Ranks • 28 fights • 220 bandits and 8 pacts • Six marked groups.** Trade four pacts for ordinary fights. Keep two pacts per chapter. Practice choosing a side in separated four-per-side groups in Pressure, then face consecutive pacts in Turn and again at the end. Spare all 40 soldiers or change sides at each break. Reject the route if ordinary sweeps drown out the alliance or the player loses the two sides in the crowd.

### What the extra work buys

Use the [same model](#timing-model) for all six schedules. At 1.17 seconds per engaged target in the combined test, `ceil(300 / 1.17) + 2 = 259` required deaths would just cover the two lost exchanges. Compare one identical grant per clear using `100 × normal seconds / alternate seconds` for each published pace. These percentages describe modeled value per active minute.

| Alternate | Combined contacts | Combined active s | Slow full sweep s | Fast / typical rate vs normal |
| --- | ---: | ---: | ---: | ---: |
| Crossroads | 258 | 301.86 | 645.75 | 91.54% / 91.73% |
| Dispatch | 260 | 304.20 | 743.25 | 90.84% / 95.82% |
| Broken Ranks | 258 | 301.86 | 758.25 | 91.54% / 97.09% |

Typical clears take an extra 42.90, 23.40 or 16.50 seconds respectively. Purge adds three transitions. Hunt and Twisted keep the fight count but let fewer enemies withdraw. The smallest modeled margin is only 1.86 seconds. Two more lost exchanges would bring Crossroads and Broken Ranks to 299.52 seconds. Faster combat, overlapping attacks or unreliable placement can erase the margin too. Withhold the site for that objective if neither schedule meets the floor, preserves the decisions and stays enjoyable on the slower sweep.

## From selection to clear

[Schema v3](data/objectives.json) replaces the unpublished v2 card. Each `schedule` names ordered encounters within four chapters. Resolve each alias to the exact [reviewed internal name](../data/2.06.1/poc2_keys.json) across base and DLC. Numeric suffixes belong to names. Repeated recipes always create fresh slots. For `rules`, `all` requires all instances of each present target role and `any` one complete side in this encounter. The three `controls` are diagnostic samples only.

1. **Preflight.** Require [identity clearance](https://github.com/alkimiya-works/celestial-path/issues/30) for every name, excluding unresolved types, summons and mercenaries. Verify the site, safe layouts, supported sequence, cues, scoped effects, eligibility of every promised outcome and actual capacity. Keep [#41](https://github.com/alkimiya-works/celestial-path/issues/41) on a separate card with its own terminal rule. Reject foreign or mixed rules before entry.
2. **Bind one encounter.** Show **Entering the chronicle**, then chapter, fight index, reveal and local counter. Pace requests at roughly 150–250 ms each. Recheck movement, facing, reachable ground, boundaries and escape space per request. Stop queued placement on failure. Account for actors already issued. Every attempt needs an exit.
3. **Resolve.** Keep each escort tied to its original pack. Accept an early confirmed death of a bound actor during setup. Combine all valid deaths in the update before deciding withdrawals. Finish binding every planned slot before issuing them. Remove effects and mark retiring actors before requesting removal. Show **Survivors leaving** until every departure is confirmed. Unaffected groups keep fighting.
4. **Advance once.** Require the local goal, all bindings, each member confirmed dead or withdrawn, no pending requests and safe accounting for dependents. Freeze that encounter's totals. Show **Next** with the next rule. Start only when #37 confirms capacity and safe placement. Track bodies to reclamation. Never reuse an outstanding slot. Hold if cleanup safety is unknown. A fight or chapter pays nothing.
5. **Seal the rift.** The last resolution commits **Rift sealed** once. There is no boss request. Record one ordinary settlement per run and at most one completion reward request under [#19](https://github.com/alkimiya-works/celestial-path/issues/19) and [#33](https://github.com/alkimiya-works/celestial-path/issues/33). Show **Your kills** separately. A receipt distinguishes confirmed delivery, refusal and uncertainty. A late receipt can correct the display. Never repay on callback, reload, retry or return, or substitute a drop. If the commit state is uncertain, preserve it for reconciliation before further claims.

## Death credit

[Count each active designated target's confirmed death once, regardless of killer](https://github.com/alkimiya-works/celestial-path/issues/13#issuecomment-7647002535). Match run, attempt, encounter, pack, slot and spawn instance. A matching death notification or verified living-to-dead status transition can confirm the same terminal event. Deduplicate them. Ignore ambiguous, stale or unbound callbacks. Only a confirmed player source adds a personal kill, including a live escort killed before retirement. Ambient actors, children, extra spawn callbacks, cleanup deaths, corpses and leaves add nothing.

- Eleven player kills and the PoC 2 self-death complete a 12/12 pocket with eleven personal kills. The map continues.
- A confirmed fatal fall by the last leader in `court` gives 3/3 and no personal kill. Confirm every surviving escort has left before the clear. A phase change or disappearance cannot do so.
- A refusal binds nothing. A living unreachable target stays alive. An unexplained loss satisfies neither death nor withdrawal. Keep goals fixed and Abort available. Show **Encounter unresolved** and block advancement on missing evidence, unsafe placement or an outstanding leave. [#24](https://github.com/alkimiya-works/celestial-path/issues/24) owns missing-target recovery.

## Ending an attempt

For all three objectives apply **abort → player death → timeout → declared boundary failure → interruption** before same-update progress, including at the exact deadline and between encounters. Keep the first applicable result. A committed clear or stop is terminal. Ignore later events for scoring.

| Signal | Overlay and outcome |
| --- | --- |
| Abort or early return | **Chronicle abandoned**. Close voluntarily and return without payment. |
| Death or configured timeout | **Attempt ended • You fell** or **Attempt ended • Time expired**. Hand the reason to #22. |
| Boundary | **Return to the combat area** while warned. Keep progress active on a warning or correction. Only declared failure shows **Attempt ended • Outside the combat area**. |

An interruption before commitment shows **Attempt interrupted**. After commitment recover the same settlement. Freeze local and map counters, cancel queued placements, remove all marks and scoped hostility and reconcile outstanding binds and leaves, including late arrivals. Retire owned actors, bodies and dependents before safe return. Escalate stalled cleanup to [#22](https://github.com/alkimiya-works/celestial-path/issues/22). Apply the same cleanup on clear. No stopped attempt pays. Show **Chronicle failed** and force return to the saved `MainField` departure point when #22 declares final failure. Any authorized retry needs fresh identity. Retry costs, carryover and chronicle acquisition remain open.

## Engine acceptance cases

Run `python -IB -X utf8 analysis/design/check_objectives.py` from the repository root. The [offline checker](../analysis/design/check_objectives.py) tests design arithmetic, synthetic support, deterministic selection and illustrative events. It cannot establish engine support, safety, timing or actual contact.

| Open interface for CHII | Acceptance case |
| --- | --- |
| [#17](https://github.com/alkimiya-works/celestial-path/issues/17), [#36](https://github.com/alkimiya-works/celestial-path/issues/36), #40 | Report the supported terminal rule, card comparison, combination and reason for a hold. Reject missing or changed choices before entry. Use the same seed across reload. A boss mission cannot settle an ordinary run or consume its access. |
| #18, #30, #40 | Establish per-name eligibility and expose the affected members before damage. Compare an untouched pack, a formation and a reversible actor effect. Track the same identities after mixing and remove all state on retirement, death, interruption and return. |
| [#21](https://github.com/alkimiya-works/celestial-path/issues/21), #24, #37 | Separate encounter identity, live contact, observed death, source, loss and refusal. Reuse a slot and replay a delayed event. Preserve a confirmed fall once. Report placement, facing, peaks, elapsed and active intervals. |
| #29 | Have a leader fall during binding, another with its escort. Retire only their surviving escorts after binding. At pact splits 3 and 3, 6 and 3, or simultaneous 6 and 6, respectively stay active, withdraw three, or withdraw none. Confirm children too. |
| #22, #20, #33 | Race each stop with the final target or final departure in both orders. A warning permits progress. A stop wins a tie. Interrupt before and after commit, restore and duplicate callbacks. Require zero boss requests, one settlement on success, no payout on a stopped attempt and no second request on recovery. Prove durable correlation separately. |

## Maintainer playtest

Only the maintainer, after approval, a full backup and a dedicated test slot per [AGENTS.md](../AGENTS.md#core-engineering-rules). Use `RoguelikeField`, with grants and progression disabled. Record build, content configuration, exact names, site, transform, loadout, difficulty, route hash, seed, mode, expected and observed packs, and safety limits.

1. **Controls.** After #30 and [#18](https://github.com/alkimiya-works/celestial-path/issues/18), reproduce the original PoC including its boss separately. Start the ordinary trial with two fights, one unchanged and one selected pack. Repeat with the same seed after reload. Remove support between preview and entry and verify a hold with no spend. Repeat on an unchanged card.
2. **Readability.** Test native slots then each formation separately. Test real effects only after #40 establishes support. Ask the player to name the affected four, the tell, priority and escape route before contact. Log first cue, first possible damage, reaction, counter choice, lost targets and avoidable hits. Check color-independent cues while moving and turning. Fail on confused targeting, surprise damage, persistent effects or a compulsory build.
3. **Turnover and terminal.** Run the [acceptance cases](#engine-acceptance-cases) with synthetic faults distinguished from real observations. Compare a reachable last actor, a living actor beyond a gate, a missed bind, a disappearance and an observed fatal fall. Abort during binding, a selective withdrawal and a transition. Check boundary warning, timeout, loss and return, then a fresh attempt. Check unmarked actors, later waves, normal soldiers, crime, controls and the saved departure point each time.
4. **Scale gradually.** Test the first chapter alone (53, 73 or 73 planned), then the full route. Record cumulative requests and separate peaks for pending requests, living primaries, dependents and bodies. Correlate every extra bandit actor and confirmed departure. Stop on unsafe ground, unexplained losses, accumulating actors, stalls, leakage or failed return. Measure turnover before permitting overlap with corpses. [PoC 2 cleanup](ENGINE_CONTRACT.md#what-worked-in-game) sometimes took over six seconds.
5. **Compare.** Repeat the fastest focused route and the median with identical conditions. Try stationary shortcuts, burst and stronger builds, reversed flanks, leader rushes, all-soldier mercy, switching sides and a slow full sweep. Separate time and evidence per primary. Reproduce a short clear and compare its full alternate at the same site, tier and layout, with its own seed record. Check if the extra pockets, escorted leader and pacts still change decisions. Test fatigue over repeats.
6. **Withhold** a pairing below 300 active seconds or outside 100–300 confirmed contacts on a supported route. Investigate anomalies and rework reproducible misses. Reject unreadable or tedious fights even if the clock passes. Honor earned clears. Record the time breakdown, peak and cumulative totals, outcome, settlement identity and receipt separately.

## What brings the player back

A player misses a short opening in an optional mission. On the Atlas they want parts for a second loadout. Suppose a reviewed Hunt offers Electrical Components. The [crafting survey](https://github.com/alkimiya-works/celestial-path/blob/12d675586ef77a3411da4d810b4f6faf2ed0f300/design/REWARD_RESEARCH.md) identifies three `Item_gimmick_attach_mechanical_powerplant_0001` for `JumpUp_Boots_0` alongside the pot and core. Verify natural access, sealing and charge first under [#38](https://github.com/alkimiya-works/celestial-path/issues/38). With two valid components in hand, choose the safer available layout for the last one. If several are missing, compare time per successful craft including failed attempts and preparation before investing in a higher-risk offer. For example, starting with one part, two qualifying clears that each deliver one usable part complete the set. A failed run between them adds nothing and preserves the first receipt. At typical Hunt pace the two clears alone cost 1,073.10 active seconds. Budget the failure, preparation, travel and crafting separately. Only a confirmed usable receipt advances that material goal. Craft through the existing service and retest the crossing against a fast group, then optionally return to the short opening. Measure whether the loadout changes the decision. No movement bonus is assumed.

A fully equipped player may prefer a Twisted run to test whether a different approach can spare every soldier. An extra component may have no value to them. Compare the first and tenth choice, fatigue and time to the next useful test under [#39](https://github.com/alkimiya-works/celestial-path/issues/39). No named mark is a jackpot. No added permanent power, custom equipment, affix pricing or mandatory boss access follows from this example.

**Access hypothesis for #16.** The [shared comparison](https://github.com/alkimiya-works/celestial-path/issues/39#issuecomment-7653639466) found no universal PoE 1 guarantee. Start with one hypothetical ticket. A final success replaces the same tier once plus an independent 20% chance at a usable higher tier. A promotion never consumes the replacement. At 90% final success with no fallback or spare, only `0.9^10 = 34.87%` keep that tier after ten attempts. Conditional on ten eligible successes, `0.8^10 = 10.74%` still miss promotion. Count a retry inside a run separately. Duplicate callbacks cannot repeat issuance. For a held destination or Tier V, model no usable higher offer and retain the replacement. Compare a basic last-ticket fallback with #35 before deciding access. Failure recovery, ticket cost, spare supply and issuance are open.

## Handoff across I–V

**Stable ordinary input.** Join on `(schema_version=3, shared.terminal.kind=ordinary, id, variant, plan.route_sha256)`. Select `objectives[]` for `normal`, otherwise the complete matching `alternates.routes[]` using the union of both encounter dictionaries. Never splice schedules. Each plan exports pack counts, marked groups, projected contacts and revised seconds. Its SHA-256 input is compact UTF-8 JSON with sorted object keys, no spaces between tokens and literal Unicode. Include `schema_version, example_field, actors, admission, elite_draw, shared, rules, chapters` from the root, `id, variant, schedule` from the route and `recipes` as a dictionary of just the referenced rows. This excludes derived totals. See `route_hash` and `card` in the [checker](../analysis/design/check_objectives.py).

**Saved card versus settlement.** Extend the route comparison with the locked mode, seed, ordered triples and digest of the flat ordered resolved encounter rows. #36 must also compare build, content, site and transform, tier, layout and affixes, approval set, deadlines, price if any and exact reward offer. A current hash alone cannot approve entry. Preserve old history and withhold old previews. Never upconvert a boss-bound card silently. Deduplicate settlement by **(ordinary, run)** across attempts, independently of card or seed reuse. One clear, zero boss requests and one completion intent, even when the receipt is unresolved. No ticket or reward for an intermediate fight.

| Consumer and pinned former input | Migration |
| --- | --- |
| [#31](https://github.com/alkimiya-works/celestial-path/pull/31) · [tiers v2](https://github.com/alkimiya-works/celestial-path/blob/a249d5ce7d1e8aaf6b775e04354ae6a02f2a4228/design/data/tiers.json) | Replace the mandatory boss and dagger-only elite ratio. Keep leaders as targets. Count six groups and 24 marked slots separately. Recheck layout risk, cues and growth on every whole schedule at I–V. |
| [#32](https://github.com/alkimiya-works/celestial-path/pull/32) · [rewards v3](https://github.com/alkimiya-works/celestial-path/blob/12d675586ef77a3411da4d810b4f6faf2ed0f300/design/data/rewards.json) | Replace boss-indexed offers with reviewed ordinary destinations. Recompute value per minute from the new times and failure costs. Require one receipt regardless of marks or survivors. |
| [#34](https://github.com/alkimiya-works/celestial-path/pull/34) · [site trials](https://github.com/alkimiya-works/celestial-path/blob/db193044f794e2545f852768b34a4a1ce6d94cf2/design/TILESETS.md) | Remove ordinary boss clearance and count. Retest moving placement, turns, escape, effect visibility, pursuit and final departures for both schedules. |
| [#16](https://github.com/alkimiya-works/celestial-path/issues/16) | Rebuild ordinary previews and verify reachability with #35. Separate contact, kill, duration, outcome, settlement and receipt history. Keep optional #41 access outside this draw. |
