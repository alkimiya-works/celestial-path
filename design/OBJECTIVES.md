# Three objectives in Hernand

At the Hernand node, the **Starpath preview** tells you who holds the road. Clear every bandit pocket in Purge, single out leaders and couriers in Hunt or break the pact between raiders and soldiers in Twisted Alliance. Choose **Open Starpath** to reach the [rift left by Umbra's fall](OVERVIEW.md). **Seal the Wound when the final objective resolves and all required survivors have left.** The [ordinary ending](https://github.com/alkimiya-works/celestial-path/issues/40) separates [optional single-boss missions](https://github.com/alkimiya-works/celestial-path/issues/41) from ordinary replay.

**All routes are on hold.** The [owner's direction](https://github.com/alkimiya-works/celestial-path/issues/13#issuecomment-7651095768) calls for at least **300 seconds of meaningful play** per completed map, a minimum scale of **50–100 enemies** and preferably **100–300**. Test every regular offer from I through V against the preferred range, including its efficient route. A quick clear stands. If a site repeatedly plays short, test its [alternate schedule](#alternate-schedules) separately.

| Atlas choice | Fights | Planned primaries | Minimum target deaths | Most survivors withdrawn | Fast active s | Typical active s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [Purge](#purge) | 23 | 238 | 238 | 0 | 348.08 | 476.10 |
| [Hunt](#hunt) | 28 | 300 | 238 | 62 | 348.08 | 536.55 |
| [Twisted Alliance](#twisted-alliance) | 28 | 300 | 238 | 62 | 348.08 | 550.50 |

These are **projections** for a fresh uninterrupted run. Six [marked groups](#reading-marked-groups) are drawn from the existing waves. They add no bodies or assumed seconds. Actual enemies faced and active seconds remain **unmeasured**. [PoC 2](../reports/poc2-live-verification-2026-12-12.md#2-stage-results) demonstrated one three-pack fight of twelve followed by a boss in `RoguelikeField`. Even a second fight needs [sequence support and sustained limits in #37](https://github.com/alkimiya-works/celestial-path/issues/37). The [contract](ENGINE_CONTRACT.md) gives no safe simultaneous or cumulative capacity.

## Playing the route

Each route has four stages ([`chapters` in the draft](data/objectives.json)). Each stage poses a different problem on familiar ground. It adds no gate, forced march or loading screen. In an open space, choose the next angle by finishing a pack near cover or moving back into a clear lane. At a bend, choose whether to keep both approaches in sight or cut across to one group. A stationary player who can handle the pressure may stay put. Test that shortcut too.

The tables give **primaries / minimum deaths** per stage. Fight names such as `fork` refer to specific groups in the draft. They describe intentions for a walked site. The engine still needs to verify that placement relative to a moving player preserves those decisions. No special AI, fixed world spawns or new markers are assumed.

## Purge

**Starpath preview** · *Purge • 23 fights • Clear every bandit pocket • Six marked groups*

| Stage | Primaries / deaths | Choice on the ground |
| --- | ---: | --- |
| Opening | 53 / 53 | Start with two groups of four in `fork`. Finish the exposed side for retreat space or meet the second group before the two mix. The next `ring` adds a third approach. |
| Pressure | 60 / 60 | Three smaller groups in `split` give way to two triples in `shear`. Use the short fight to change the angle from which you meet the next twelve. |
| Turn | 66 / 66 | In `wall`, two groups carry only axes and maces. In `cross`, two groups include paired bola carriers. Turn toward the new pressure before chasing a lone bandit. |
| Final approach | 59 / 59 | Choose between the two bola flanks in the last `cross`. Finish the exposed one or keep a path back through the mace group. Defeat the last bandit to seal the Wound. |

**Fight 1/23 • Opening** · **Bandits 5/8 • Swept 5/238**. All original members count even if their packs mix. The last target closes this pocket. A recurring search for a straggler is a site problem. Success feels like making room and keeping it.

## Hunt

**Starpath preview** · *Hunt • 28 fights • 67 dagger leaders and 171 bola couriers • Six marked groups*

The orders must never reach the next band. Each dagger leader is a designated target even in an unmarked group. Each bola carrier is a courier who remains a target after the leader falls. An axe or mace identifies an escort. Only the fallen leader's surviving escorts withdraw, even when packs cross. The courier role requires no fleeing behavior. Test the [control leader](BOSS_CANDIDATES.md#screening-and-exclusions) and both weapon cues at combat distance. If the player cannot identify a target before attacking, hold the lineup.

| Stage | Primaries / deaths | Choice on the ground |
| --- | ---: | --- |
| Opening | 73 / 59 | In `pair`, one leader has two escorts and the other has one. Reach the better guarded leader first to open a flank, or pick the nearer one and cut across to the couriers. |
| Pressure | 73 / 60 | In `relay`, four couriers form a separate group. A turn to keep them visible can be worth more than rushing the nearest leader. |
| Turn | 81 / 68 | In `column`, two leaders stand among couriers without escorts. Compare the quick opening against them with the space gained by removing the guarded leader first. In `squad`, each leader has one escort. |
| Final approach | 73 / 51 | After the last courier group in `net`, `court` has three leaders and nine escorts. A clean finish needs just the three leaders. Watch the flanks empty one at a time. |

**Fight 1/28 • Opening** · **Leaders 1/2 • Couriers 2/3 • Map 3/238**. Hide a zero-size role in `court`. Escort deaths never advance that counter. A player can leave **62** escorts standing across the route. If killing everyone is always the quickest way to identify the leaders, revise the cue or the roster.

## Twisted Alliance

**Starpath preview** · *Twisted Alliance • 28 fights • 176 bandits and 12 pacts • Defeat either side to break a pact • Six marked groups*

Inside the rift, Hernand soldiers defend the raiders. They fight together against you. Clear the bandit groups. Break each pact by defeating all Hernand soldiers or all raiders. The survivors withdraw. Confirm every departure before advancing. The next pact starts fresh. You can spare **every soldier** or turn against the garrison in one fight without committing to that choice for the map.

| Stage | Primaries / deaths | Choice on the ground |
| --- | ---: | --- |
| Opening | 73 / 57 | Sweep two ordinary groups. In `oath`, the uniform you would usually trust closes beside a raider. Keep both in view and pick a side to finish. |
| Pressure | 70 / 56 | In the two-pack `vow`, choose four of one side. Compare that short crossing with the next three-pack pact. Use the six ordinary foes in `shear` to turn back toward open ground. |
| Turn | 80 / 64 | Two pacts run back to back. Slip past shields to spare the soldiers in the first, then test whether attacking the soldiers buys a safer exit in the second. |
| Final approach | 77 / 61 | Three ordinary bands give way to `oath` and `line`. Stay on the same side through both or switch when the mixed pack with two bola carriers cuts across your route. |

**Fight 2/28 • Opening** · **Hernand 3/6 or raiders 3/6 • Pacts 0/12**. A split of six deaths leaves both sides standing. At 6/6 and 3/6 withdraw the three survivors. At simultaneous 6/6 on both sides, withdraw none and close one pact. Ordinary sweeps show **Swept** against 176. Extra pact deaths cannot replace a later sweep or pact.

Only the three listed Hernand soldier names may be twisted. The mixed actors stay allied to each other and hostile to the player in both directions. Scope this override to the active group and remove it on retirement. [Stage D](../reports/poc2-live-verification-2026-12-12.md#24-stage-d-twisted-run-through-the-atlas-run-2) and the [tester](../reports/poc2-live-verification-2026-12-12.md#3-tester-observations-in-game) support this alliance without crime or infighting in a **single** fight that required all twelve deaths. Selective withdrawal during play still needs [#29](https://github.com/alkimiya-works/celestial-path/issues/29).

## Reading marked groups

**Proposal for [#40](https://github.com/alkimiya-works/celestial-path/issues/40).** Look for the same shape above four enemies. Follow those four as the groups cross. Across the map six groups carry a mark. The player learns one danger in Opening and the other in Pressure. In Turn both can return in either order. The final stage asks whether to keep the same target priority after the second reveal. At least one unmarked group always fights alongside the marked one. At least one whole unmarked fight separates appearances. The opening fight of every stage and the final fight stay ordinary. No unique finisher, stat ramp, extra life, extra spawn or reward for chasing the mark.

**Before investment** show the objective, variant, planned fights, tier, site, #12 layout risk, proposed reward family and prerequisites, attempt terms if known, and both possible threats with counters. Example for the effect test, *Hunt • 28 fights • Six marked groups of four • Rush or Chorus • Drop a leader to scatter its escorts*. Lock the draw before preview. A revival keeps the same draw. Reveal the specific mark on approach, even if the player stays still. A mock caption for the first marked Hunt fight reads **Fight 5 • Group 1 • Rush • Two chevrons • Closing fast**. The other effect reads **Chorus • Linked rings • Stronger hits together**. Also show the four affected silhouettes, role labels, sector and counter. Keep the symbols with the actors when packs cross. Mark the dagger and bola objectives independently. Verify text and shapes without color or sound. Require time to read and act before either side can deal damage, with no forced wait. A pausing menu or a number without an identifiable pack fails this test.

### Two comparisons

Test an unchanged wave first. The **formation** card only exchanges placements among existing members of one group on the same ring. Slots 1, 2, 3 and 4 start at rear, wing, point and opposite wing in a stationary quartet. Motion can invalidate these intentions. The **effect** card keeps the original positions and proposes real changes on the marked primaries. Each mode has its own pair of possible marks. Each group receives exactly one. The modes never stack. Map-wide radius, spread, affix count and risk bands belong to [#12](https://github.com/alkimiya-works/celestial-path/issues/12).

| Mark and scope | What the player sees and what changes | Low-risk response and recovery |
| --- | --- | --- |
| Rear to point · formation | **Inward arrow • Rear to point**. Swap slots 1 and 3. The former rear fighter now blocks the shortest way in. | Open the near lane first. If the gap closes, back into the clear lane and let the point separate. |
| Sidecut · formation | **Hook • Point to wing** marks the flank. Swap the point with the first different name at slot 2, then 4 if needed. The rear stays fixed. | Keep the rear visible and cross the exposed middle as the wing commits. If screened, turn outward and reacquire the wing before following. |
| Rush · effect, unsupported | Two chevrons beside each affected actor light beyond 6 m from the player. Test +15% travel speed while outside, native speed at or inside 6 m. No attack or animation speed change. | Meet the rush from an open lane instead of running straight back. Once the chevrons go dark, turn toward the exposed pack. Sidestep into the cleared side if caught between groups. |
| Chorus · effect, unsupported | Linked rings light on each member within 4 m of at least one other active member of this marked group. Test +20% outgoing hit damage to the player while lit. One bonus regardless of neighbors. | Draw the edge away or take an exposed neighbor first. Commit when the rings split. If they rejoin, disengage sideways into cleared ground. Never require a special item or an optional kill. |

Use horizontal distance and a visible state at the start of the attack for the Chorus test. Never increase damage after the tell. Cancel the bonus if the link breaks or either actor retires. No bonus on an unreadable hit. Require the engine to verify switching, hit attribution and removal, including on cancellation. No changes to the player, ambient actors, attachments, other packs, later fights or the campaign. Reject combinations with blind approaches, unavoidable contact, no lateral escape, unreadable cues, type uncertainty, unsupported stat separation or unsafe removal. Both effects are unapproved hypotheses. Add **zero** seconds for them in every estimate. The [contract](ENGINE_CONTRACT.md) establishes neither effect. Formation trials also require identity, placement, tell and turnover evidence. The live allowlist is empty. An unsupported effect holds the card. A formation card needs separate selection and approval. Never substitute HP, a blank mark or another draw.

### Three decisions on seed 17

These examples use the normal effect fixtures in [schema v3](data/objectives.json). Counters illustrate one possible playthrough. Enemies may move. The marked group has its original objective and can leave alive.

- **Purge, fight 5, group 3.** In `cross`, three mace carriers and one axe carrier share the Chorus mark. Watch which rings light as they converge. Rushing that knot risks linked hits while two other packs approach. Sweep a bola flank first, then pull the outside mace into that gap. If instead a mace falls to its death before contact, the pocket opens at **1/12**. Finish all twelve. Compare the next marked `ring` at fight 8, where Rush rewards meeting group 2 early. Record whether the opening choice reverses.
- **Hunt, fight 5, group 1.** In `file`, Rush marks a dagger, two bolas and an axe. Defeat the advancing leader and let its escort leave. Both couriers remain required. If the second leader falls while the first escort is leaving, the panel reads **Leaders 2/2 • Couriers 0/4**. Confirm both departures, finish the four couriers and continue. Compare cutting the adjacent escort out by reaching the leader against circling a linked group at fight 14.
- **Twisted Alliance, fight 7, group 1.** Chorus can link two soldiers with a bola carrier and an axe carrier in `vow`. To spare the soldiers, pull one raider out and finish all four raiders across the two packs. At **Hernand 0/4 or raiders 4/4** the four soldiers leave, including both marked ones. If the uniformed side is already down three, switching to its last member instead can open the exit earlier. Fight 14 marks another pact with Rush. Test whether keeping every soldier alive still feels deliberate.

### Draw and replay

Use one-based fight, pack and member numbers in the card. Fight numbers span the full route. The checker uses zero-based slots internally.

1. Enumerate fights in stage order, then packs in order. Skip stage openers and the last fight. Require a quartet, different names at rear and point, and at least one wing different from the point so both formation controls visibly move someone. For Hunt require a leader with an escort. Keep all pacts evenly mixed. Exclude failed identities before offering any card.
2. For each stage, form ordered combinations in enumeration order, taking **1 / 1 / 2 / 2** distinct fights and one pack per chosen fight. Leave a gap of at least two fight numbers. In Twisted Alliance require exactly one marked pact per stage, with the extra mark in Turn and Final approach on a sweep. Reject an empty set. Each schedule marks **24** planned primaries, including optional survivors. That is 10.08% of 238, 9.23% of 260 or 8% of 300. Count pack density separately as six over `plan.pack_count`. A dagger identifies a leader whether marked or plain.
3. With a locked unsigned 32-bit seed, compute SHA-256 of compact UTF-8 JSON `[route_sha256,seed,"groups",chapter]`. Interpret the full digest as a big-endian unsigned integer modulo the count of legal combinations and take that zero-based index. This samples combinations, so stages with many eligible packs can favor those fights. It makes no promise of uniform per-actor odds.
4. Pair the six marks in time order. Use the same calculation with `"bag"` and pair number 1–3 modulo two. Select that index from `elite_draw.modes[mode]` then the other index. The first pair spans Opening and Pressure. Compare modes with identical pack selections. The seed 17 effect vectors are `plan.fixture_draw` triples of fight, pack and mark. No in-play selection or adaptive redraw.
5. Resolve swaps before binding identities. Lock the result, labels and support for the **exact combination** including layout. Check at preview, reload and **Open Starpath**. If anything is missing, stale or withdrawn, retain history, explain the hold and spend nothing. In play, a failed reveal or unsafe application interrupts the attempt. Clear the mark and account for every owned actor. Stop offering that combination until retested.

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
- **Typical.** Engage and defeat half the optional enemies too. Count four seconds of purposeful repositioning outside combat between stages. Twisted Alliance projects `176 × 1.95 + 93 × 2.10 + 12 = 550.50` s. **Slow** clears everything at 125% of the corresponding rates with twelve seconds of positioning.
- **Migration from v2.** Subtract **8 / 23.3 / 39.7 s** respectively from fast, typical and slow estimates on every schedule. Zero boss time everywhere. Give no seconds for elite marks, risk, setup or waiting. Round half up to hundredths after checking the unrounded result.

| Scenario, active seconds | Purge | Hunt | Twisted Alliance |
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
| Twisted Alliance | 238 / 269 | 236 | 276.12 | 262.31 | 766.50 |
| Crossroads | 260 / 260 | 258 | 301.86 | 286.77 | 645.75 |
| Dispatch | 262 / 281 | 260 | 304.20 | 288.99 | 743.25 |
| Broken Ranks | 260 / 280 | 258 | 301.86 | 286.77 | 758.25 |

Growth needs at least `ceil(300 / (1.95 × 0.60 × 0.95)) = 270` distinct exchanges under these assumptions or **272 required** to cover two losses. All six schedules miss. For Hunt or Twisted Alliance at 300 primaries that would leave at most 28 optional survivors. Shrinking the choice to spare opponents can undermine the objective. Withhold those combinations. A new schedule would need its own design review. Never add work during an earned clear.

### Clock boundaries

Measure a clean attempt from player control in the ready field to the final resolution, including required departures. Count only pack combat and purposeful movement between fights. Movement under attack belongs to combat. Log time to first contact, loading, menus, idle time, setup, transition and cleanup stalls, delivery and return separately. No credit for watching departures. A separate configured deadline runs from first pack request through resolution including transitions. The five-minute design floor never gates completion.

## Alternate schedules

If a supported build repeatedly clears in under five minutes, withhold that site and schedule together. Try the matching alternate at the **same** site, tier and layout in a separate test. Publish only a pairing that passes the full live checks. Fix the schedule before the Starpath preview and keep it through the clear. Never adjust to a player's speed, add a closing wave, delay progress, force laps or pad health.

| Alternate | Fights | Planned primaries | Minimum target deaths | Most survivors withdrawn | Fast active s | Typical active s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Crossroads | 26 | 260 | 260 | 0 | 380.25 | 519.00 |
| Dispatch | 28 | 300 | 262 | 38 | 383.18 | 559.95 |
| Broken Ranks | 28 | 300 | 260 | 40 | 380.25 | 567.00 |

Each stage shows **primaries / minimum deaths**. The first encounter teaches the same choice and the last keeps the original finish.

| Alternate | Opening | Pressure | Turn | Final approach |
| --- | ---: | ---: | ---: | ---: |
| Crossroads | 53 / 53 | 68 / 68 | 72 / 72 | 67 / 67 |
| Dispatch | 73 / 64 | 73 / 67 | 81 / 74 | 73 / 57 |
| Broken Ranks | 73 / 63 | 70 / 62 | 80 / 70 | 77 / 65 |

- **Purge • Crossroads • 26 fights • Sweep 260 bandits • Six marked groups.** Keep the whole opening. After `ring` in Pressure, use an extra two-pack `fork` to pull clear of one approach before `wall`. In Turn, a six-enemy `shear` lets you reverse direction between two larger groups. The last `fork` asks which flank to leave open for `cross`. Reject a site where all three changes play as the same stationary sweep.
- **Hunt • Dispatch • 28 fights • 70 leaders and 192 couriers • Six marked groups.** **Fight 1/28 • Leaders 1/2 • Couriers 2/3 • Map 3/262**. After `pair` and `relay`, three unguarded trios invite a direct attack on the couriers. In `screen`, only one of three leaders has an escort. Compare rushing that leader with clearing the exposed flank. The smaller `wing` repeats the choice across two packs. In 25 fights, targeting leaders can still drive escorts away. The final three leaders in `court` can cost the bandits nine escorts. Reject the mix if sweeping the couriers first always wins.
- **Twisted Alliance • Broken Ranks • 28 fights • 220 bandits and 8 pacts • Six marked groups.** Trade four pacts for ordinary fights. Keep two pacts per stage. Practice choosing a side in separated four-per-side groups in Pressure, then face consecutive pacts in Turn and again at the end. Spare all 40 soldiers or change sides at each break. Reject the route if ordinary sweeps drown out the alliance or the player loses the two sides in the crowd.

### What the extra work buys

Use the [same model](#timing-model) for all six schedules. At 1.17 seconds per engaged target in the combined test, `ceil(300 / 1.17) + 2 = 259` required deaths would just cover the two lost exchanges. Compare one identical grant per clear using `100 × normal seconds / alternate seconds` for each published pace. These percentages describe modeled value per active minute.

| Alternate | Combined contacts | Combined active s | Slow full sweep s | Fast / typical rate vs normal |
| --- | ---: | ---: | ---: | ---: |
| Crossroads | 258 | 301.86 | 645.75 | 91.54% / 91.73% |
| Dispatch | 260 | 304.20 | 743.25 | 90.84% / 95.82% |
| Broken Ranks | 258 | 301.86 | 758.25 | 91.54% / 97.09% |

Typical clears take an extra 42.90, 23.40 or 16.50 seconds respectively. Purge adds three transitions. Hunt and Twisted Alliance keep the fight count but let fewer enemies withdraw. The smallest modeled margin is only 1.86 seconds. Two more lost exchanges would bring Crossroads and Broken Ranks to 299.52 seconds. Faster combat, overlapping attacks or unreliable placement can erase the margin too. Withhold the site for that objective if neither schedule meets the floor, preserves the decisions and stays enjoyable on the slower sweep.

## From selection to clear

[Schema v3](data/objectives.json) replaces the unpublished v2 card. Each `schedule` names ordered encounters within four stages. Resolve each alias to the exact [reviewed internal name](../data/2.06.1/poc2_keys.json) across base and DLC. Numeric suffixes belong to names. Repeated recipes always create fresh slots. For `rules`, `all` requires all instances of each present target role and `any` one complete side in this encounter. The three `controls` are diagnostic samples only.

1. **Preflight.** Require [identity clearance](https://github.com/alkimiya-works/celestial-path/issues/30) for every name, excluding unresolved types, summons and mercenaries. Verify the site, safe layouts, supported sequence, cues, scoped effects, eligibility of every promised outcome and actual capacity. Keep [#41](https://github.com/alkimiya-works/celestial-path/issues/41) on a separate card with its own terminal rule. Reject foreign or mixed rules before entry.
2. **Bind one encounter.** On entry show **Opening Starpath**, then **Enter the rift**. For each encounter show the stage, fight index, reveal and local counter. Pace requests at roughly 150–250 ms each. Recheck movement, facing, reachable ground, boundaries and escape space per request. Stop queued placement on failure. Account for actors already issued. Every attempt needs an exit.
3. **Resolve.** Keep each escort tied to its original pack. Accept an early confirmed death of a bound actor during setup. Combine all valid deaths in the update before deciding withdrawals. Finish binding every planned slot before issuing them. Remove effects and mark retiring actors before requesting removal. Show **Survivors leaving** until every departure is confirmed. Unaffected groups keep fighting.
4. **Advance once.** Require the local goal, all bindings, each member confirmed dead or withdrawn, no pending requests and safe accounting for dependents. Freeze that encounter's totals. Show **Next** with the next rule. Start only when #37 confirms capacity and safe placement. Track bodies to reclamation. Never reuse an outstanding slot. Hold if cleanup safety is unknown. An intermediate fight or stage never triggers a completion bonus or inventory grant.
5. **Seal the Wound.** Show **Rift sealed** once the last objective is complete and all required departures are confirmed. There is no boss request. Record one ordinary settlement per run and at most one vanilla inventory completion request under [#19](https://github.com/alkimiya-works/celestial-path/issues/19) and [#33](https://github.com/alkimiya-works/celestial-path/issues/33). Show **Your kills** separately. A receipt distinguishes confirmed delivery, refusal and uncertainty. A late receipt can correct the display. Never repeat the request on callback, reload, revival or return. Never substitute a drop. If the commit state is uncertain, preserve it for reconciliation before further claims.

## Death credit

[Count each active designated target's confirmed death once, regardless of killer](https://github.com/alkimiya-works/celestial-path/issues/13#issuecomment-7647002535). Match run, attempt, encounter, pack, slot and spawn instance. A matching death notification or verified living-to-dead status transition can confirm the same terminal event. Deduplicate them. Ignore ambiguous, stale or unbound callbacks. Only a confirmed player source adds a personal kill, including a live escort killed before retirement. Ambient actors, children, extra spawn callbacks, cleanup deaths, corpses and leaves add nothing.

- Eleven player kills and the PoC 2 self-death complete a 12/12 pocket with eleven personal kills. The map continues.
- A confirmed fatal fall by the last leader in `court` gives 3/3 and no personal kill. Confirm every surviving escort has left before the clear. A phase change or disappearance cannot do so.
- A refusal binds nothing. A living unreachable target stays alive. An unexplained loss satisfies neither death nor withdrawal. Keep goals fixed and Abort available. Show **Encounter unresolved** and block advancement on missing evidence, unsafe placement or an outstanding leave. [#24](https://github.com/alkimiya-works/celestial-path/issues/24) owns missing-target recovery.

## Ending an attempt

**A fall can be recoverable.** Show **You fell**. With aid remaining, Alustin and White Crow revive you on safe ground near the current encounter inside the same rift. Their help fades with each revival away from your own world. Continue the same run with its objective progress, defeated enemies, confirmed departures, drawn effects, earnings and investment intact. No portal trip, new ticket, repeated investment or second settlement.

**Verification gap under [#22](https://github.com/alkimiya-works/celestial-path/issues/22#issuecomment-7654530184).** The draft and checker preserve the old `player_death` stop as a control for exhausted aid or failed recovery. They do not implement revival. Test safe placement near the fight in each field, loss of a safe point and recovery during binding or withdrawal. A technical recovery fault stays distinct from final player failure. A player can win after the last revival. The aid limit, exact safe distance and resolution of a recoverable fall simultaneous with the final death or departure remain open.

For all three objectives the **terminal control** applies **abort → player death → timeout → declared boundary failure → interruption** before same-update progress, including at the exact deadline and between encounters. Keep the first applicable result. A committed clear or stop is terminal. Ignore later events for scoring.

| Signal | Overlay and outcome |
| --- | --- |
| Abort or early return | **Run abandoned**. Leave voluntarily and retain confirmed combat earnings. |
| Aid exhausted or recovery failed | **You fell**. Hand the stop to #22. Show **Run failed** only on final failure. |
| Configured timeout | **Attempt ended • Time expired**. Hand the reason to #22. |
| Boundary | **Return to the combat area** while warned. Keep progress active on a warning or correction. Only declared failure shows **Attempt ended • Outside the combat area**. |

An interruption before commitment shows **Attempt interrupted**. After commitment recover the same settlement. On a terminal stop or clear, freeze local and map counters, cancel queued placements, remove marks and scoped hostility and reconcile outstanding binds and leaves, including late arrivals. Retire owned actors, bodies and dependents before safe return. Escalate stalled cleanup to #22. On final failure force return to the saved `MainField` departure point.

## Star Remnants

**Owner decision · 2026-12-13.** Star Remnants are what remains of this particular rift. Keep ordinary loot. Track confirmed combat earnings **E** separately from the once-only bonus **B** for sealing the Wound. An unconfirmed event contributes nothing to E. A forced withdrawal, repeated death notification, reload or late callback cannot create earnings or repeat a bonus. The draft's completion request covers a vanilla item only. Mod currency needs [separate engine support under #42](https://github.com/alkimiya-works/celestial-path/issues/42). Show pending amounts separately from confirmed earnings and the bonus. Production rates, amounts and the grant mechanism remain open.

**Worked example.** Open a Tier IV Starpath with your last ticket. Suppose the first group leaves you with confirmed earnings E. Hold E fixed to isolate each outcome. An unconfirmed amount stays pending. Read the rows as alternative continuations.

| Event | Star Remnants | Vanilla completion requests | Entry and progress |
| --- | --- | ---: | --- |
| Abandon after that group | E | 0 | Run closed. No bonus. |
| Fall with help left | E | 0 | Resume near the encounter with the same draw and progress. No new charge. |
| After revival, exhaust aid and fail | E | 0 | Run closed. Earn another ticket through a lower tier. |
| After revival, resolve the last objective and confirm all departures | E + B | 1 | Seal once. No boss request. Delivery still needs a receipt. |
| Reopen the result after reload and replay the final callback | E + B | 1 total | Restore the same settlement. No additional request. |

## Engine acceptance cases

Run `python -IB -X utf8 analysis/design/check_objectives.py` from the repository root. The [offline checker](../analysis/design/check_objectives.py) tests design arithmetic, synthetic support, deterministic selection and illustrative events. It cannot establish engine support, safety, timing or actual contact.

| Open interface for CHII | Acceptance case |
| --- | --- |
| [#17](https://github.com/alkimiya-works/celestial-path/issues/17), [#36](https://github.com/alkimiya-works/celestial-path/issues/36), #40 | Report the supported terminal rule, card comparison, combination and reason for a hold. Reject missing or changed choices before entry. Use the same seed across reload. A boss mission cannot settle an ordinary run or consume its access. |
| #18, #30, #40 | Establish per-name eligibility and expose the affected members before damage. Compare an untouched pack, a formation and a reversible actor effect. Track the same identities after mixing and remove all state on retirement, death, interruption and return. |
| [#21](https://github.com/alkimiya-works/celestial-path/issues/21), #24, #37 | Separate encounter identity, live contact, observed death, source, loss and refusal. Reuse a slot and replay a delayed event. Preserve a confirmed fall once. Report placement, facing, peaks, elapsed and active intervals. |
| #29 | Have a leader fall during binding, another with its escort. Retire only their surviving escorts after binding. At pact splits 3 and 3, 6 and 3, or simultaneous 6 and 6, respectively stay active, withdraw three, or withdraw none. Confirm children too. |
| #22, #20, #33, #42 | Race each stop with the final target or final departure in both orders. A warning permits progress. A terminal stop wins a tie in the control. A recoverable fall needs a separate test. Interrupt before and after commit, restore and duplicate callbacks. Require zero boss requests, one settlement on success and no completion request on a stopped attempt. Replay the [earnings example](#star-remnants) and verify preserved progress without repeat credit or charges. Prove durable correlation separately. |

## Maintainer playtest

Only the maintainer, after approval, a full backup and a dedicated test slot per [AGENTS.md](../AGENTS.md#core-engineering-rules). Use `RoguelikeField`, with grants and progression disabled. Record build, content configuration, exact names, site, transform, loadout, difficulty, route hash, seed, mode, expected and observed packs, and safety limits.

1. **Controls.** After #30 and [#18](https://github.com/alkimiya-works/celestial-path/issues/18), reproduce the original PoC including its boss separately. Start the ordinary trial with two fights, one unchanged and one selected pack. Repeat with the same seed after reload. Remove support between preview and entry and verify a hold with no spend. Repeat on an unchanged card.
2. **Readability.** Test native slots then each formation separately. Test real effects only after #40 establishes support. Ask the player to name the affected four, the tell, priority and escape route before contact. Log first cue, first possible damage, reaction, counter choice, lost targets and avoidable hits. Check color-independent cues while moving and turning. Fail on confused targeting, surprise damage, persistent effects or a compulsory build.
3. **Turnover and terminal.** Run the [acceptance cases](#engine-acceptance-cases) with synthetic faults distinguished from real observations. Compare a reachable last actor, a living actor beyond a gate, a missed bind, a disappearance and an observed fatal fall. Abort during binding, a selective withdrawal and a transition. Check boundary warning, timeout, loss and return, then a fresh run. Check unmarked actors, later waves, normal soldiers, crime, controls and the saved departure point each time.
4. **Scale gradually.** Test the first stage alone (53, 73 or 73 planned), then the full route. Record cumulative requests and separate peaks for pending requests, living primaries, dependents and bodies. Correlate every extra bandit actor and confirmed departure. Stop on unsafe ground, unexplained losses, accumulating actors, stalls, leakage or failed return. Measure turnover before permitting overlap with corpses. [PoC 2 cleanup](ENGINE_CONTRACT.md#what-worked-in-game) sometimes took over six seconds.
5. **Compare.** Repeat the fastest focused route and the median with identical conditions. Try stationary shortcuts, burst and stronger builds, reversed flanks, leader rushes, all-soldier mercy, switching sides and a slow full sweep. Separate time and evidence per primary. Reproduce a short clear and compare its full alternate at the same site, tier and layout, with its own seed record. Check if the extra pockets, escorted leader and pacts still change decisions. Test fatigue over repeats.
6. **Withhold** a pairing below 300 active seconds or outside 100–300 confirmed contacts on a supported route. Investigate anomalies and rework reproducible misses. Reject unreadable or tedious fights even if the clock passes. Honor earned clears. Record the time breakdown, peak and cumulative totals, outcome, settlement identity and receipt separately.

## What brings the player back

A player misses a short opening in an optional mission. On the Atlas they want parts for a second loadout. Suppose a reviewed Hunt offers Electrical Components. The [crafting survey](https://github.com/alkimiya-works/celestial-path/blob/12d675586ef77a3411da4d810b4f6faf2ed0f300/design/REWARD_RESEARCH.md) identifies three `Item_gimmick_attach_mechanical_powerplant_0001` for `JumpUp_Boots_0` alongside the pot and core. Verify natural access, item sealing and charge first under [#38](https://github.com/alkimiya-works/celestial-path/issues/38). With two valid components in hand, choose the safer available layout for the last one. If several are missing, compare time per successful craft including failed attempts and preparation before investing in a higher-risk offer. For example, starting with one part, two qualifying clears that each deliver one usable part complete the set. A failed run between them adds no completion component and preserves both the first receipt and any confirmed Star Remnants. At typical Hunt pace the two clears alone cost 1,073.10 active seconds. Budget the failure, preparation, travel and crafting separately. Only a confirmed usable receipt advances that material goal. Craft through the existing service and retest the crossing against a fast group, then optionally return to the short opening. Measure whether the loadout changes the decision. No movement bonus is assumed.

A fully equipped player can still develop a build through [Celestial Path's independent ARPG progression](https://github.com/alkimiya-works/celestial-path/issues/39). Compare investing Star Remnants in a harder map, gear refinement or [specialisation](OVERVIEW.md#back-at-the-atlas). In Twisted Alliance, can a changed approach spare every soldier? Compare the first and tenth choice, fatigue and time to the next useful test. Optional boss missions may open a build choice. No named mark pays extra. Specific powers, caps, prices, persistence and use outside maps remain undecided.

**[Entry decision for #16](https://github.com/alkimiya-works/celestial-path/issues/16#issuecomment-7654562482).** Only Tier I offers free basic entry. A blocked preview costs nothing. Starting a valid new higher-tier run spends one ticket, including the last. Keep optional investment separate. If you fail or abandon after spending your last ticket, earn a replacement through a lower tier. A revival stays in the same run. The earlier protected last-ticket comparison is outside the chosen policy.

**Unapproved supply comparison.** The [shared study](https://github.com/alkimiya-works/celestial-path/issues/39#issuecomment-7653639466) found no universal PoE 1 guarantee. Model one higher-tier ticket, one same-tier replacement per success and an independent 20% chance at a usable higher tier. A promotion never consumes the replacement. At 90% final success with no fallback or spare, only `0.9^10 = 34.87%` keep that tier after ten runs. Conditional on ten eligible successes, `0.8^10 = 10.74%` still miss promotion. Duplicate callbacks cannot repeat issuance. For a held destination or Tier V, model no usable higher offer and retain the replacement. Success returns, spares, promotion odds and any backstop still require review with #35.

## Handoff across I–V

**Stable ordinary input.** Join on `(schema_version=3, shared.terminal.kind=ordinary, id, variant, plan.route_sha256)`. Select `objectives[]` for `normal`, otherwise the complete matching `alternates.routes[]` using the union of both encounter dictionaries. Never splice schedules. Each plan exports pack counts, marked groups, projected contacts and revised seconds. Its SHA-256 input is compact UTF-8 JSON with sorted object keys, no spaces between tokens and literal Unicode. Include `schema_version, example_field, actors, admission, elite_draw, shared, rules, chapters` from the root, `id, variant, schedule` from the route and `recipes` as a dictionary of just the referenced rows. This excludes derived totals, title and preview.

**Display compatibility · 2026-12-13.** Keep [the original v3 draft](https://github.com/alkimiya-works/celestial-path/blob/4c5abd722d171acf8f209a5d62d51f08eee897b0/design/data/objectives.json) as the hash baseline. Validate all nine revised strings against the [checker](../analysis/design/check_objectives.py) before use. Only for the route digest, restore the original four HUD values (`setup`, `abort`, `player_death`, `run_failed`) and three group cues (`turnleaf`, `fleet_script`, `chorus`) in a copy. The other two changes are the Twisted Alliance title and preview. Recompute all six hashes and seed 17 draws. Reject stale labels and re-pin the whole file separately. The internal identifiers `twisted_chronicle`, `ink.1`, `turnleaf` and `fleet_script` never appear on the card.

**Saved card versus settlement.** Extend the route comparison with the locked mode, seed, ordered triples and digest of the flat ordered resolved encounter rows. #36 must also compare build, content, site and transform, tier, layout and affixes, approval set, deadlines, price if any and exact reward offer. A current hash alone cannot approve entry. Preserve old history and withhold old previews. Never upconvert a boss-bound card silently. Deduplicate settlement by **(ordinary, run)** across attempts, independently of card or seed reuse. One clear, zero boss requests and one completion intent, even when the receipt is unresolved. An intermediate fight issues no ticket, completion bonus or completion grant.

| Consumer and historical baseline | Integration check |
| --- | --- |
| [#31](https://github.com/alkimiya-works/celestial-path/pull/31) · [tiers v2](https://github.com/alkimiya-works/celestial-path/blob/a249d5ce7d1e8aaf6b775e04354ae6a02f2a4228/design/data/tiers.json) | Replace the mandatory boss and dagger-only elite ratio. Keep leaders as targets. Count six groups and 24 marked slots separately. Recheck layout risk, cues and growth on every whole schedule at I–V. |
| [#32](https://github.com/alkimiya-works/celestial-path/pull/32) · [rewards v3](https://github.com/alkimiya-works/celestial-path/blob/12d675586ef77a3411da4d810b4f6faf2ed0f300/design/data/rewards.json) | The [ordinary v4 comparison](https://github.com/alkimiya-works/celestial-path/blob/dc51ee0a8d7317dc93e3747cbfe450f90ace21ef/analysis/design/check_rewards.py) already removes boss time. Re-pin the display data and verify the original route hashes. Keep one completion receipt separate from combat earnings. |
| [#34](https://github.com/alkimiya-works/celestial-path/pull/34) · [site trials](https://github.com/alkimiya-works/celestial-path/blob/db193044f794e2545f852768b34a4a1ce6d94cf2/design/TILESETS.md) | Remove ordinary boss clearance and count. Retest moving placement, turns, escape, effect visibility, pursuit and final departures for both schedules. |
| [#16](https://github.com/alkimiya-works/celestial-path/issues/16) | Rebuild Starpath previews and verify reachability with #35. Separate contact, kill, duration, outcome, settlement and receipt history. Keep optional #41 access outside this draw. |
