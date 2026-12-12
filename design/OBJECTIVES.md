# Three objectives in Hernand

**Pacing update · 2026-12-13.** [Eight packs of 40](DENSITY.md) supersede the older counts below. The v4 roster remains a historical comparison during migration. Withhold any mixed-generation preview.

White Crow recognises the soldiers at the gate. They have let the raiders through. In [this rift](OVERVIEW.md), both sides turn on you. Can you seal the Wound and leave every soldier alive?

**Proposal for #13, 2026-12-13. All six routes are withheld.** Choose **Open Starpath** after checking the objective, site, tier, variant, role cues, possible elite effects, entry cost, deadline if any and available aid. Seal once after the last objective and confirmed departures. Ordinary runs request **zero bosses**. [Single-boss missions](https://github.com/alkimiya-works/celestial-path/issues/41) have their own entry and result.

## Six test routes

The [v4 draft](data/objectives.json) fixes the roster before entry. Each chapter changes the mix without closing the previous pack. These are test volumes. Deaths and withdrawals bound possible outcomes. **Active seconds and actual contacts are unknown.**

| Choice | Pack sizes | Required work | Minimum deaths | Most withdrawn |
| --- | --- | --- | ---: | ---: |
| Purge | 9 × 24 + 22 | 238 bandits | 238 | 0 |
| Crossroads | 10 × 24 + 20 | 260 bandits | 260 | 0 |
| Hunt | 12 × 24 + 12 | 67 leaders and 171 couriers | 238 | 62 |
| Dispatch | 12 × 24 + 12 | 70 leaders and 192 couriers | 262 | 38 |
| Twisted Alliance | 12 × 24 + 12 | 176 bandits and 12 pacts | 238 | 62 |
| Broken Ranks | 12 × 24 + 12 | 220 bandits and 8 pacts | 260 | 40 |

### Purge

Clear every bandit. In the first pack, open a lane through the axe and mace carriers or close on the bola carriers in `cross`. At **Clear bandits | Swept 22/238** another direction can open. Turn toward it or finish the last two before they close behind you. Either way they still count. **Crossroads** adds a pack in Pressure with three `cross` groups. Compare holding the open lane against changing position to keep those groups in sight. If the site repeatedly turns the last enemy into a search, withhold the pairing.

### Hunt

Dagger leaders command their own escorts. Bola couriers still carry orders when a leader dies. An axe or mace identifies an escort. In pack 1, `pair` puts two escorts with one leader and `file` puts one with another. Going straight for the first leader can release two escorts while the neighbouring group keeps fighting. A broad attack through `relay` can instead reach four couriers. The HUD tracks **Defeat leaders 1/67 | Couriers 2/171** across packs. A leader never counts as a boss or automatically as an elite.

**Dispatch** trades many escorts for exposed targets. Compare prioritising the guarded leader with sweeping `column`, `trio` and `screen`, each with a leader in a different slot among three couriers. Both variants end with three `court` groups. Three leader deaths can release nine escorts. A courier left alive from any earlier pack still blocks the seal.

### Twisted Alliance

The Wound turns the garrison's duty against Hernand. Only the three named Hernand soldier types in the draft can be twisted. They and the raiders fight together against the player. Keep run hostility scoped to their identities and restore it on retirement. [PoC 2](../reports/poc2-live-verification-2026-12-12.md#24-stage-d-twisted-run-through-the-atlas-run-2) tested one mixed roster without crime or infighting. Mixing, overlap and selective withdrawal together still need verification.

Clear every ordinary axe and mace carrier. In each pact pack, all `oath`, `line` and `vow` groups share **one** pact. Finish either all uniformed soldiers or all bola raiders in that pack. Spare the other side's survivors. Switch sides freely at the next pact. Keep a separate counter for every open pact and a map-wide sweep counter. Do not pool partial sides across packs.

- **Break pact 2 | Hernand 3/6 or raiders 3/6 | Pacts 0/12** still leaves both sides standing. Six raider deaths with three soldier deaths release three soldiers. A simultaneous 6/6 on both sides resolves one pact with no survivors.
- Pack 3 has four per side across groups 2 and 3. Killing two of each leaves the pact open. Its sixteen ordinary bandits remain required in every outcome.
- **Broken Ranks** replaces four pacts with straight sweeps. Packs 6–8 still ask for repeated side choices. Compare the relief of a sweep against losing the opportunity to spare opponents.

## Pack admission

[Harness configuration](https://github.com/alkimiya-works/celestial-path/blob/0e5d1361943bb78ec2cd3e00e45e9f8ea75c8873/source/CelestialPath.ini) and [combat loop](https://github.com/alkimiya-works/celestial-path/blob/0e5d1361943bb78ec2cd3e00e45e9f8ea75c8873/source/combat_loop.c) agree with the [density build report](https://github.com/alkimiya-works/celestial-path/blob/9d82509b8932661ecb21b0e7bc0f00114bb7b51a/reports/density-test-build-2026-12-13.md) on these defaults. The report covers offline checks and deployment. It supplies no live objective timing. Density uses the ordinary bandit roster. The rules below request additional support from [#17](https://github.com/alkimiya-works/celestial-path/issues/17) and [#37](https://github.com/alkimiya-works/celestial-path/issues/37).

- A **pack** is one admission of up to 24 primaries. A **group** is a role or effect unit inside it. Send the pack from one direction. For one-based pack `p`, use sector `(p - 1) % 6` in the player's frame. The nominal centre is 14 m out. Members follow a 6 m circle about it. For zero-based member `m`, add `360 * m / 24` degrees to the sector angle, even in the partial last pack. Use the first slots of the full circle. Movement and turning can change actual positions. Recheck terrain, facing, spacing, line of sight, escape and reachability per request.
- Requests are paced by `[Spawn] IntervalMs=150`. At a pack boundary with `n` planned requests, require at least `2*n + 16` free tracker entries out of 1024. Reserve room for one companion per primary and retain tracked entries through the run. The harness can cut its plan on capacity loss. The objective must reject or interrupt an unsafe plan without shrinking the goal.
- Require at least 2,000 ms since the **last request** of the previous pack, at most two live earlier primaries **in aggregate**, and no positive FPS sample below 15 while a primary is alive. Zero means a missing sample. Low FPS alone cannot block an empty field. These configurable defaults allow up to 26 live primaries with full binding. Count companions, bodies, outstanding requests and retained entries separately. This gives no performance guarantee.
- `[Combat] MaxRunSeconds=900` and `[Density] MaxRunSeconds=1800` are different harness limits. Density defaults to `Boss=1`. Explicitly select **`[Density] Boss=0`** for ordinary tests. Production deadline remains unset. If configured, measure the deadline from run start, including stalls. Keep it separate from the active-play target.

## Death credit and overlap

[Owner rule](https://github.com/alkimiya-works/celestial-path/issues/13#issuecomment-7647002535) for [#21](https://github.com/alkimiya-works/celestial-path/issues/21) and [#29](https://github.com/alkimiya-works/celestial-path/issues/29).

1. Bind the run, pack, group, local slot and generation to exactly one primary. Retain the request identity while binding lags. Buffer only attributable early evidence and consume it once after an exact bind. An unresolved bind holds further pack admission. Repeating a recipe, reusing an actor handle or starting the next pack cannot take over a living slot. Track child ownership separately.
2. Count the first confirmed true death of a designated target regardless of killer, including falls before contact. A matching notification and state transition count once. Count a personal kill only for a confirmed player source, including an escort genuinely killed. A phase change, disappearance, dismissal, cleanup death or duplicate proves neither. Ignore foreign generations. Hold ambiguous evidence.
3. Apply the whole update's true deaths before deciding survivors. Wait for all slots in that pack to bind before withdrawing anyone. Retire only living escorts of the dead leader in that group or the remaining pact side in that pack. Stop their effects. **RequestLeave can make them disappear immediately in view.** Warn what will happen in the preview and show **Withdrawal pending 2** then **Withdrawn 2** on confirmation. No walking animation is assumed.
4. A pending survivor still occupies the live budget. A proven real death before removal wins even if departure confirmation arrives in the same update. A confirmed departure closes that slot without a kill. Ignore later events for it. A leave request alone proves nothing. [#24](https://github.com/alkimiya-works/celestial-path/issues/24) must block refusal, missing evidence, failed placement, unreachable actors or unconfirmed removal. Show **Encounter unresolved** and keep Abort available.
5. Admit the next pack when safe even with two prior live targets. Preserve their HUD objectives and ownership. Seal only when every pack has bound, every goal is met, all primaries are confirmed dead or withdrawn, no requests remain and owned dependents are accounted for. Freeze one outcome per `(ordinary, run)`. Track bodies to cleanup and restore all scoped changes before safe return.

### Sample trace

This synthetic Purge excerpt uses the same roster as the first three packs. No contact or elapsed-time claim follows.

| Evidence | Decision |
| --- | --- |
| Pack 1, group 1, slot 1 stays healthy. The last slot has death proof before binding. | Hold the request identity. Once it binds, credit it once. Pack 1 has one survivor. |
| Pack 2 leaves two alive. | Three earlier primaries block pack 3 even though pack 2 alone has only two. |
| Another pack 2 death arrives. Capacity, gap and FPS allow admission. | Admit pack 3 with two older survivors. Keep both original generations. Peak in the replay is 26. |
| Pack 3 and the last pack 2 actor die. A stale generation also reports the first target dead. | Keep that target live at 71/238. Its own confirmed fall takes the tally to 72/238 with 71 personal kills. The run continues. |
| One pack 4 target survives through the last 22 arrivals. All other targets die. | Hold at 237/238. Only the old target's confirmed fall completes Purge with 236 personal kills. |

## Reading marked groups

Test the unmodified roster first. The held draw marks six existing groups of four in ordinary packs. It adds no actors, time allowance or payout. Each affected group keeps its normal objectives. The [#27 HUD](https://github.com/alkimiya-works/celestial-path/pull/27) has aggregate diagnostic counters. Its remaining count can subtract refusals and vanished actors. Never use that number as completion proof.

**Readability without a required marker.** Preview the visible equipment and action, then show pack number, direction of arrival, relevant role counts and any older open goal on the HUD. Test the actual silhouettes at combat distance. Allow cues to fail. If identical groups cross and players cannot tell who is affected, withhold the combination. No world projection, tracking symbol, extra AI or automatic safe lane is assumed. A version that needs tracking through a crowd stays held for [#40](https://github.com/alkimiya-works/celestial-path/issues/40).

For the formation control, **Reverse ends** exchanges slots 1 and 4 and **Switch middle** exchanges slots 2 and 3 within the same group. Check the outer or inner pair respectively. For the separate effect trial, show the cue **before the first damaging interaction**, including when the player stays still. Test both with colour and sound unavailable.

- `Pack 6 | Group 2 | Rush | Closing fast | Meet them in an open lane.` Test +15% travel speed only outside 6 m. Sidestep into the cleared space when the group closes. Keep attack and animation speeds unchanged.
- `Pack 3 | Group 2 | Chorus | Stronger together | Pull one away.` Test +20% outgoing hit damage to the player if another live member of this marked group is within 4 m at attack start. Require the link to persist through impact. Break the group or defeat an exposed neighbour. Never stack links.

Both numerical effects are unsupported hypotheses. Test horizontal distance, readability, cancellation, and removal on death, withdrawal, interruption and return. An unmarked neighbour or the next pack cannot inherit an effect. No HP substitution, adaptive redraw or hidden downgrade. Every live allowlist is empty.

## Matched build trials

Use the [four proposed allocations](https://github.com/alkimiya-works/celestial-path/blob/701c231a20571c97b4ce78b56945b030b29daea4/design/PROGRESSION.md) with seed 17 and normal variants. Lock site, tier, gear, facing, approach, roster and draw across builds. Compare with an unequipped control. The [checker](../analysis/design/check_objectives.py) supplies scripted confirmed-death batches for these **alternative outcomes**. It cannot predict damage, the number of attacks, timing or whether a passive works.

| Build hypothesis | Hunt pack 6, group 2, Rush | Twisted Alliance pack 3, groups 2–3, Chorus on 2 |
| --- | --- | --- |
| Crowd | Take the four together to try Pair. Simultaneous deaths leave no escort. | Sweep two per side. The pact stays open. Finish the remaining raiders and spare two soldiers. |
| Focus | Evade into repeated attacks on the leader. Release the escort, then take each courier. Check whether Fourth ever triggers. | Isolate one raider at a time. Keep the same target through direct attacks and spare all four soldiers. |
| Guard | Meet a courier first, attempt a perfect guard and use the reply window on the leader. Release the escort and finish the other courier. Test the cost of a missed guard. | Turn the front soldier's attack back on the uniformed side. Finish that side to spare four raiders. |
| Hybrid | Line up the two couriers and leader for Echo, avoiding the escort. If one survives, switch to focused attacks. | Seek three raiders across the groups for Resonance, then isolate the fourth. Spare all soldiers if the angle exists. |

In the Hunt example the escort is group 2 slot 3. All four paths leave twenty other primaries in the pack. In the pact example sixteen sweep targets remain. Compare effort to identify the right target, accidental kills and missed triggers. An efficient decision can fail if overlapping attacks always erase both sides. [#43](https://github.com/alkimiya-works/celestial-path/issues/43) must prove real effects and attribution first.

## Ending an attempt

**You fell** can mean a recovery. With aid left, Alustin and White Crow bring you back safely near the fight in the same rift. Keep the same living enemies, deaths, pending departures, marks, draw, build, progress, investment and earnings. Block new packs during recovery and continue accounting for real events. Spend aid once per successful recovery. Replay no charge. The last revival can still lead to a seal.

For [#22](https://github.com/alkimiya-works/celestial-path/issues/22#issuecomment-7654530184), the synthetic tie rule holds a simultaneous final death or departure through a recoverable fall until safe recovery is confirmed. Failure to establish a safe point is a technical interruption. Aid count, distance, safe placement and this ordering need maintainer approval. Never invent a return or a second ticket.

| Signal | Proposed HUD and result |
| --- | --- |
| Voluntary abort or early return | **Run abandoned** |
| Fall with aid exhausted | **Run failed** |
| Configured deadline reached | **Run failed \| Time expired** |
| Boundary warning then declared failure | **Return to the combat area** while recoverable. **Run failed \| Outside the combat area** only on failure. |
| Technical fault | **Attempt interrupted**. Preserve uncertain state for reconciliation. |

Before a commitment, apply the first terminal stop in table order ahead of same-update progress. After commitment, duplicate callbacks, reload and late stops cannot change the result. Cancel queued placement, reconcile late binds and leaves, clean up and return to the saved MainField departure position. A successful clear shows **Rift sealed**.

### Star Remnants

Keep confirmed combat earnings on failure, abandonment and recovery. Only a seal adds the once-only bonus. A withdrawal never issues earnings. [#20](https://github.com/alkimiya-works/celestial-path/issues/20) and [#42](https://github.com/alkimiya-works/celestial-path/issues/42) own external-profile accounting for tickets, points, Star Remnants and progression. No campaign writes. Basic Tier I is free. A valid higher-tier opening consumes one ticket once. Blocked previews cost nothing. Recover a lost last ticket through a lower tier.

Ordinary drops still matter. The [maintainer reports](https://github.com/alkimiya-works/celestial-path/blob/0e5d1361943bb78ec2cd3e00e45e9f8ea75c8873/PLAN.md#6-open-questions) that ground items can float or be hard to see. Inventory versus ground remains open under [#19](https://github.com/alkimiya-works/celestial-path/issues/19). Keep at most one eligible vanilla delivery intent per successful run. Never promise fallback or issue a second grant when a receipt is uncertain. [#33](https://github.com/alkimiya-works/celestial-path/issues/33) owns reconciliation. No amounts or rates are chosen here.

### Constellation

The [native milestone](https://github.com/alkimiya-works/celestial-path/issues/44) is Skills → Kliff → Damiane → Oongka → **Constellation** as the fourth subtab. Test with the overlay disabled. Preserve the original pages, skill graphs and points. No third-party technique or extra skill graph is proposed. Keep the working Atlas overlay available while [native navigation is unverified](https://github.com/alkimiya-works/celestial-path/issues/44#issuecomment-7655797062). Both Atlas views use the [same star chart](https://github.com/alkimiya-works/celestial-path/issues/44#issuecomment-7656268262). A matching Constellation page in the overlay is proposed with the same external balance, preview and confirm/cancel actions. Test each native page independently with overlay rendering off.

## Handoff across I–V

Use the complete `objectives[]` or `alternates.routes[]` row. Join on `(schema_version=4, shared.terminal.kind=ordinary, id, variant, plan.route_sha256)`. Preserve historical results and reject stale previews. The six semantic pairs survive v3. Schedule, display text, draw and both hashes change. No old projected contacts or seconds carry over.

### Draw and replay

1. Flatten `schedule` in chapter order into packs. Each pack lists ordered group names from `groups`. Expand each group's `members` through `actors` and resolve the role from `rules[group.rule].roles`. Slots are one-based inside a group. Groups start again at 1 in each pack. Pack numbers span chapters. A repeated name creates a fresh unit.
2. For `plan.route_sha256`, take the root except `objectives` and `alternates`, restrict `groups` to the referenced names, then add the row's `id`, `variant`, `title`, `preview` and `schedule` at the top level. Hash sorted-key compact UTF-8 JSON with literal Unicode and no trailing newline. Preserve arrays, actual HUD terms and ASCII separators verbatim. Exclude `plan`. All hashes below use the same encoding.
3. Visit full interior packs in order. Eligible groups have four members and distinct names at both swap pairs (1,4) and (2,3). In Hunt require an escort. In a pact pack use only pact groups. Draw one group per selected pack with chapter quotas 1, 1, 2, 2. Reject an insufficient pool.
4. Use unsigned 32-bit `seed`. Interpret SHA-256 of `[route_sha256, seed, label, n]` as an unsigned big-endian integer modulo pool length. Index from zero. For label `pack`, n is the global one-based draw number. Remove that pack from the ordered chapter pool. For `group`, n is its pack number. Sort the six choices by pack. For `bag`, n is the one-based pair number. Choose one of the two `elite_draw.modes[mode]` entries, then the other. `plan.fixture_draw` lists seed 17 effect triples `[pack, group, mark]`.
5. Apply formation swaps before binding. Hash the ordered output of [`resolve`](../analysis/design/check_objectives.py) for the seed 17 effect draw as `plan.resolved_sha256`. Each pack has one-based `chapter`, zero-based `direction` and ordered `groups`. Each group has `name`, `rule`, `mark` (null when plain) and `members` with full `actor` name and `role`. For other draws recompute this digest. Compare mode, seed, triples and both hashes on preview, reload and entry. Keep build, tier, site, transform, costs, approvals, deadline and offer in the wider card under [#36](https://github.com/alkimiya-works/celestial-path/issues/36). A valid hash confers no approval.

| Consumer | Inputs and follow-up |
| --- | --- |
| [#31 tiers](https://github.com/alkimiya-works/celestial-path/pull/31) | Use `shared.setup`, `plan.pack_sizes`, `group_count`, `marked_groups` and `marked_primaries`. Retest every modifier with overlap. Leaders are a role. |
| [#32 rewards](https://github.com/alkimiya-works/celestial-path/pull/32) | Separate confirmed earnings and successful settlement. Leave value per active minute unknown until measured. |
| [#34 sites](https://github.com/alkimiya-works/celestial-path/pull/34) | Test each sector, truncated circle, moving frame, lingering targets, escape and recovery. No ordinary boss clearance. |
| [#45 Atlas](https://github.com/alkimiya-works/celestial-path/pull/45) | Revalidate the whole locked card. Preserve history by run. Store distinct outcome, settlement, receipt and evidence fields. |
| [#46 progression](https://github.com/alkimiya-works/celestial-path/pull/46) | Use the matched groups above. Keep build and effect ownership across overlap. A new pack cannot reset an older target's identity. Scope one-use triggers to the original group through overlap and revival. Test this before trusting any effect. |

## Offline verification

```powershell
python -IB -X utf8 -m json.tool design/data/objectives.json
python -IB -X utf8 analysis/design/check_objectives.py
python -IB -X utf8 analysis/design/check_objectives.py --trace
```

Use Python 3.14 with only the checkout. The checker prefers `design/data/progression.json` and verifies the four allocations, tab order, v2 schema, targets and unmeasured status. Only if absent, it prints **FIXTURE** and reads the [minimal #46 excerpt](../analysis/design/fixtures/pr28/progression.json) from the [reviewed comparison](https://github.com/alkimiya-works/celestial-path/blob/701c231a20571c97b4ce78b56945b030b29daea4/design/data/progression.json). Other growth data and economics are outside this interface. A malformed or incompatible supplied input fails. [Local name evidence](../data/2.06.1/poc2_keys.json) only cross-checks the seven names. Engine still owns current screening. The replay uses arbitrary test events and no game inputs.

### Import observations

Run `python -IB -X utf8 analysis/design/check_objectives.py --observations trial.json` with one manually annotated seed 17 effect trial. Use a local JSON object containing exactly these fields. No measured example is available.

| Keys | Evidence |
| --- | --- |
| `run`, `build`, `footage` | Unique run label, one of the four comparison builds and a timecoded footage reference. |
| `route_sha256`, `resolved_sha256` | Both matching values from that route's plan. |
| `elapsed_ms`, `active_ms` | Positive integer elapsed time from player control to resolution and ordered disjoint integer `[start, end)` windows inside it. Count combat and purposeful movement once. Exclude setup, idle, gates, menus, recovery, cleanup, delivery and return. |
| `exchanges` | One `[time_ms, pack, group, slot, generation]` row per distinct bound primary's first live exchange on footage. Use positive one-based identity values. A fight before withdrawal can count. A request, bind, death, attachment or withdrawal alone cannot. |

Count the first exchange when a bound primary attacks or closes on the player in a reachable lane, or when the player engages it alive. The importer checks shape, membership, uniqueness and windows, then totals active milliseconds and distinct exchanges. Review generation, source footage and correlation manually. Missing or ambiguous evidence stays unknown. The harness summary can describe load or elapsed time only. It cannot populate these fields. The former 1.95 seconds per death was a historical projection from [PoC 2](../reports/poc2-live-verification-2026-12-12.md). It has no role in v4.

## Maintainer playtest

Only the maintainer runs live tests after approval, a full backup and a dedicated slot. Start with grants and progression disabled. Keep the historical PoC control separate from the boss-disabled density trial. Confirm clean return and reload at each stage.

1. Verify [#30 screening](https://github.com/alkimiya-works/celestial-path/issues/30), preflight and every placement. Compare unmarked primaries and role cues in two packs before scaling. Carry one healthy target forward. Repeat with two from different packs, a late bind, a fall, a refused request and a blocked approach. Test pending withdrawal, visible disappearance and abort. Stop on missing actors, untracked children or unsafe return.
2. Compare formation and supported effect trials separately. Record approach footage, readability before damage, target attribution, withdrawals, persistent groups and cleanup. Test a revival during binding, during withdrawal and at final proof in each field, including exhausted aid, no safe point, timeout, simultaneous stop and duplicate callbacks. Verify zero boss requests, at most one seal and no leakage into later runs or MainField.
3. Scale through 50–100 primaries to the density and stress volumes only after safe turnover. Log attempts, outstanding binds, cumulative and peak primaries, companions, bodies, stalls, FPS, pump cost, first contact, active windows, true deaths by source, personal kills, departures and result. Compare efficient and typical routes across I–V and all four builds. Stop on stalls, unreadable objectives, crime, infighting, unsafe revival or state leakage.
4. Target [300 active seconds and 100–300 actually engaged primaries](https://github.com/alkimiya-works/celestial-path/issues/13#issuecomment-7651095768) even on efficient routes. Honour every legitimate fast clear. Rework future offers if the fit is poor. Never add a clock gate, extra wave, forced lap, waiting or inflated health to rescue a short trial.
