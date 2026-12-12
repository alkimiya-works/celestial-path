# Three objectives in Hernand

White Crow recognises the soldiers at the gate. They have let the raiders through. In [this rift](OVERVIEW.md), both sides turn on you. Can you seal the Wound and leave every soldier alive?

**Objective v5 · 2026-12-13 · All six routes held for testing.** [The owner’s new pacing](DENSITY.md) gives each ordinary Starpath 320 original opponents. Choose **Open Starpath** after checking the objective, site, tier, variant, role cues, possible elite effects, entry cost, deadline if any and available aid. Seal once after the last objective and confirmed departures. Ordinary runs request **zero bosses**. [Single-boss missions](https://github.com/alkimiya-works/celestial-path/issues/41) have their own entry and result.

## Six test routes

Each [schedule](data/objectives.json) has four chapters of two packs. Each pack has ten ordered groups of four. The 80 groups give 320 original slots regardless of replacements. The volumes below describe the **fewest true deaths** that can seal the Wound and the corresponding **most withdrawals**. At the other extreme 320 genuine deaths and zero withdrawals can also resolve each route. An efficient route may finish with fewer player kills because falls count. Elapsed time, active play and contact count are independent observations.

| Choice | Required work | Minimum deaths | Most withdrawn | Proof units for #32 |
| --- | --- | ---: | ---: | ---: |
| Purge | 320 bandits | 320 | 0 | 80 |
| Crossroads | 320 bandits, more bola carriers | 320 | 0 | 80 |
| Hunt | 72 leaders and 184 couriers | 256 | 64 | 80 |
| Dispatch | 76 leaders and 204 couriers | 280 | 40 | 80 |
| Twisted Alliance | 192 bandits and 7 pacts | 256 | 64 | 55 |
| Broken Ranks | 240 bandits and 5 pacts | 280 | 40 | 65 |

For reward comparisons, a unit is one sweep group, one pursuit group or one whole pack pact. Keep all alternatives under the same pact identity. A group with four couriers still supplies one unit. No rate or payout follows from these counts.

### How pressure changes across chapters

Read each cell left to right for the two packs in that chapter. Counts describe the role that changes the decision. They also let a tester rebuild the bounds without reading the checker. For instance, Twisted Alliance pack 6 has 14 per side and 12 sweep targets. Its minimum is 26 deaths with 14 confirmed withdrawals.

| Route and count per pack | Opening 1–2 | Pressure 3–4 | Turn 5–6 | Final approach 7–8 |
| --- | --- | --- | --- | --- |
| Purge · bola carriers | 3 / 5 | 3 / 5 | 2 / 6 | 2 / 6 |
| Crossroads · bola carriers | 3 / 6 | 6 / 8 | 5 / 8 | 6 / 8 |
| Hunt · escorts | 8 / 9 | 7 / 9 | 7 / 8 | 7 / 9 |
| Dispatch · escorts | 5 / 4 | 3 / 6 | 5 / 4 | 4 / 9 |
| Twisted Alliance · members per side | 0 / 6 | 4 / 12 | 10 / 14 | 12 / 6 |
| Broken Ranks · members per side | 0 / 6 | 4 / 0 | 12 / 0 | 12 / 6 |

Read the first group without an elite cue, then try one marked group in each of the first two chapters. In the last two chapters, expect one per pack. When the directions repeat in packs 7 and 8, check an older obligation before committing to the new cue. The chapter label changes with the incoming pack. It never clears a previous objective.

### Purge

Clear every bandit. In pack 1, open a lane through the axe and mace carriers or close on the bola carriers in `cross`. At **Clear bandits | Swept 20/320** another direction can open if the other gates pass. Turn toward it or finish the enemies behind you. The quieter starts to chapters 3 and 4 let you try regrouping before the next six bola carriers arrive.

**Crossroads** splits the threat around the ring. Pack 4 puts `cross` at groups 1, 6 and 9, with two more bola carriers in `shear`. Try moving across the centre instead of following the ring. Compare how long the player spends searching for the last opponent, especially on the third high-pressure finish. Retest the composition if switching lanes stops being useful.

### Hunt

Dagger leaders command their own axe and mace escorts. Bola couriers still carry orders when a leader dies. In pack 1, `pair` puts two escorts with one leader and `file` puts one with another. Going straight for the first leader can release two escorts while the neighbouring group keeps fighting. A broad attack through `relay` can instead reach four couriers. The HUD tracks **Defeat leaders 1/72 | Couriers 2/184** across packs. A leader never counts as a boss or automatically as an elite.

**Dispatch** trades many escorts for exposed targets. Compare prioritising the guarded leader with sweeping `column`, `trio` and `screen`, each with a leader in a different slot among three couriers. After the crowded courier lines in the middle chapters, both routes finish with three `court` groups at 1, 5 and 10 in pack 8. Three leader deaths can release nine escorts. The other seven groups still have required targets. Check **Still fighting | Pack 1 | Group 1 | Courier** even after the last leader falls.

### Twisted Alliance

The Wound turns the garrison’s duty against Hernand. Only the three named Hernand soldier types in the draft can be twisted. They and the raiders fight together against the player. Keep run hostility scoped to their identities and restore it on retirement. [PoC 2](../reports/poc2-live-verification-2026-12-12.md#24-stage-d-twisted-run-through-the-atlas-run-2) tested one mixed roster without crime or infighting. Mixing, overlap and selective withdrawal together still need verification.

Clear every ordinary axe and mace carrier. In each pact pack, all `oath`, `line` and `vow` groups share **one** pact. Finish either all uniformed soldiers or all bola raiders in that pack. Spare the other side’s survivors. Switch sides freely at the next pact. Keep a separate counter for every open pact and a map-wide sweep counter. Do not pool partial sides across packs.

- **Break pact 2 | Hernand 3/6 or raiders 3/6 | Pacts 0/7** still leaves both sides standing. Six raider deaths with three soldier deaths release three soldiers. A simultaneous 6/6 on both sides resolves one pact with no survivors.
- Pack 3 has four per side across groups 2 and 3. Killing two of each leaves the pact open. Its 32 ordinary bandits remain required in every outcome.
- **Broken Ranks** puts straight sweeps at packs 4 and 6. Compare the mental break from tracking two sides with the extra clearing work. In pack 8 the shorter pact leaves more sweep targets. Watch whether players still notice a survivor from pack 7.

**Fatigue test.** In each chapter compare the intended switch with the player's actual choice. Log missed cues, accidental escort deaths, repeated searches, breaks in control and stretches of unchanged attacks. Ask whether the second pass through a familiar direction still offers a decision. Compare the shorter target lists with the sweep controls at the same site. Hold pairings that depend on chasing a hidden survivor or that turn into repeated cleanup. Reorder a future proposal if needed. Never lengthen an admitted run.

## Pack admission

The [reference and historical controls](DENSITY.md) use local engine snapshot `ea355c859d0d71e33777934f9dab3c8c43c57427` on 13 December, including the density report addenda, `PLAN.md` CP-Q19 and CP-Q21 and `source/CelestialPath.ini`. Version `0.4.0-dev.7` is a configurable harness profile. Deployment supplies no live proof for these objectives. The older [#27](https://github.com/alkimiya-works/celestial-path/pull/27) counters cannot establish death credit. The following design needs [#17](https://github.com/alkimiya-works/celestial-path/issues/17) and [#37](https://github.com/alkimiya-works/celestial-path/issues/37#issuecomment-7657221098).

- A **pack** is one admission of 40 primaries. A **group** is a role or effect unit inside it. For one-based pack `p`, take direction `(p - 1) % 6` in the player’s frame. Put the centre 16 m out. Member `m` (zero-based) lies 10 m from that centre at the direction angle plus `360 * m / 40` degrees. Compare holding the initial pose with following a turn. Recheck terrain, facing, reserved positions, line of sight, spacing, reachable ground and escape per request. A stationary survivor at pack 1 member 10 can be just 0.457 m from pack 2 member 32. Pack 7 repeats direction 0.
- At 150 ms nominal spacing, the first to last request spans 39 intervals or 5.85 s. Require at least 96 free tracker entries of 1024 at admission, allowing two per original and 16 reserve. Count replacement attempts against capacity too. Retain the full roster on the card. Reject or interrupt an unsafe plan without shrinking the goal.
- Before **each** later pack, including pack 8, require 2,000 ms since the last prior request, resolved binding and at most 20 earlier occupants **across all packs**. Count living primaries including pending withdrawals, plus queued replacements. A positive sample below 15 fps holds while occupied. Zero means a missing sample. Low fps alone cannot block an empty field. The upper bound is 60 living primaries. Count companions, bodies, requests, replacements and tracker use separately.
- `[Combat] MaxRunSeconds=900` and `[Density] MaxRunSeconds=1800` are different harness limits. Density defaults to `Boss=1`. Explicitly select **`[Density] Boss=0`** for ordinary tests and disable payouts separately. Production deadline remains unset. If configured, measure from run start including stalls. Keep the 400-slot ten-pack stress control out of all offers.

## Death credit and overlap

[Owner rule](https://github.com/alkimiya-works/celestial-path/issues/13#issuecomment-7647002535) for [#21](https://github.com/alkimiya-works/celestial-path/issues/21) and [#29](https://github.com/alkimiya-works/celestial-path/issues/29#issuecomment-7656840108).

1. Bind the run, pack, group, local slot and generation to exactly one primary. Retain the request identity while binding lags. Buffer only attributable early evidence and consume it once after an exact bind. An unresolved bind holds further pack admission. Repeating a recipe, reusing a handle or starting the next pack cannot take over a living slot. Track child ownership separately.
2. Count the first confirmed true death of an active designated target regardless of killer, including falls before contact. A matching notification and state transition count once. Increment **Your kills 1** only for a confirmed player kill, including a genuinely slain escort. A phase change, disappearance, replacement, dismissal, cleanup death or duplicate proves neither. Ignore foreign generations. Hold ambiguous evidence.
3. Apply the whole update’s true deaths before deciding survivors. Wait for all slots in that pack to bind before withdrawing anyone. Retire only living escorts of the dead leader in that group or the remaining pact side in that pack. Stop their effects. Include **Survivors may vanish when released.** in the preview. Show **Withdrawal pending 2** then **Withdrawn 2** on confirmation. No walking animation is assumed.
4. A pending survivor still occupies the live budget. A proven real death before removal wins even if departure confirmation arrives in the same update. A confirmed departure closes that slot without a kill. Ignore later events for it. A leave request alone proves nothing.
5. **Pack 8/8 | Final approach** still admits earlier obligations. Seal only when every pack has bound, all goals have proof, each original is confirmed dead or legitimately withdrawn, all requests and replacements are resolved, owned dependents are accounted for and any recovery is safe. Freeze one outcome per `(ordinary, run)`. Track bodies to cleanup and restore all scoped changes before safe return.

### Stranded targets

The [#48 guard](https://github.com/alkimiya-works/celestial-path/issues/48) can act before the last pack. After 5 s to settle, test 20 s without progress, or 8 s when the absolute height gap exceeds 4 m. Coming within 6 m, closing by 2 m, moving 6 m or a player kill of any run actor counts as progress. Exclude time in the Atlas or a menu. Keep indoor locations in testing. Compare a reachable control with an underground target and a patient crowd.

- Show **Unreachable 1 (respawned 0)** and **Replacement pending 1**. A stranded actor may disappear and return nearby. Replace its live occupancy with one reservation. Require departure proof for the old instance. Do not release a leader’s escorts or debit the ticket again. Try a spot the player stood on this run 6–20 m away, otherwise test the 5 m fallback ring. Neither distance certifies a safe landing.
- Keep the original obligation, role, side, mark and any spent group trigger. Bind a fresh generation. Reject late callbacks from the old one. If the old actor genuinely dies before removal, count that death once and cancel the queued work. If the leader dies or the opposite pact side falls first, cancel unissued replacements for spared slots. Keep old departure proof. Reconcile any in-flight bind, retire that survivor and confirm its departure and dependents.
- After 48 replacements in a run the harness can classify another loss as vanished. An unproven death still blocks the objective. For [#24](https://github.com/alkimiya-works/celestial-path/issues/24), hold on refusal, unsafe placement, failed bind, disappearance without proof, exhausted recovery or unconfirmed removal. Show **Encounter unresolved** and keep Abort available. Record a technical interruption if safe resolution fails. Preserve confirmed earnings without a bonus, fabricated death or automatic ticket refund.

### Sample trace

These synthetic cases use the actual rosters. Each admission also needs safe placement and the other gates above.

| Evidence | Decision |
| --- | --- |
| Purge pack 1 leaves one healthy actor. Death proof arrives before the last bind. | Wait for that bind. Credit it once. From a nominal first request at 0 ms, hold at 7,849 ms and admit at 7,850 ms if ready. |
| Pack 2 leaves twenty alive. | One old plus twenty new holds pack 3. After another death, admit with one old and nineteen new. Peak in the replay is 60. |
| Pack 3 and the last pack 2 actors die. A stale generation reports the first target dead. | Keep it live at 119/320. Its own confirmed fall takes the tally to 120/320 with 119 personal kills. |
| In another replay twenty remain at every gate. The pack 1 target survives all eight arrivals. | Hold at 319/320 until that original target falls. Seal once with 319 personal kills. |
| Hunt leaves a leader queued for replacement. | 20 living plus one queued holds. 19 plus one passes. Only the replacement’s confirmed death releases its two escorts. |
| An early pact breaks during another pack. A spared soldier is queued. | Cancel the replacement and require that soldier’s departure proof. The newer pact stays open. |
| The final required courier is stranded. | Even an empty field cannot seal. A genuine death after the 48th replacement can finish. Loss without death cannot. |

## Reading marked groups

Test the unmodified roster first. The held draw marks six existing groups of four in ordinary packs. It adds no actors, time allowance or payout. Each affected group keeps its normal objectives. The [#27 HUD](https://github.com/alkimiya-works/celestial-path/pull/27) has aggregate diagnostic counters. Its remaining count can subtract refusals and vanished actors. Never use that number as completion proof.

**Readability without a required marker.** Preview the visible equipment and action, then show pack number, direction of arrival, relevant role counts and any older open goal on the HUD. Test the actual silhouettes at combat distance. Allow cues to fail. If identical groups cross and players cannot tell who is affected, withhold the combination. No world projection, tracking symbol, extra AI or automatic safe lane is assumed. A version that needs tracking through a crowd stays held for [#40](https://github.com/alkimiya-works/celestial-path/issues/40).

For the formation control, **Reverse ends** exchanges slots 1 and 4 and **Switch middle** exchanges slots 2 and 3 within the same group. Check the outer or inner pair respectively. For the separate effect trial, show the cue **before the first damaging interaction**, including when the player stays still. Test both with colour and sound unavailable.

- `Pack 6 | Group 2 | Rush | Closing fast | Meet them in an open lane.` Test +15% travel speed only outside 6 m. Sidestep into the cleared space when the group closes. Keep attack and animation speeds unchanged.
- `Pack 3 | Group 2 | Chorus | Stronger together | Pull one away.` Test +20% outgoing hit damage to the player if another live member of this marked group is within 4 m at attack start. Require the link to persist through impact. Break the group or defeat an exposed neighbour. Never stack links.

Both numerical effects are unsupported hypotheses. Test horizontal distance, readability, cancellation, and removal on death, withdrawal, interruption and return. An unmarked neighbour or the next pack cannot inherit an effect. No HP substitution, adaptive redraw or hidden downgrade. Every live allowlist is empty.

## Matched build trials

Use the [four proposed allocations](https://github.com/alkimiya-works/celestial-path/blob/37bb8f7dcf655d2b1e14f8c9b892157917b3cae5/design/PROGRESSION.md) with seed 17 and normal variants. Lock site, tier, gear, facing, approach, roster and draw across builds. Compare with an unequipped control. The [checker](../analysis/design/check_objectives.py) supplies scripted confirmed-death batches for these **alternative outcomes**. It cannot predict damage, the number of attacks, timing or whether a passive works.

| Build hypothesis | Hunt pack 6, group 2, Rush | Twisted Alliance pack 3, groups 2–3, Chorus on 2 |
| --- | --- | --- |
| Crowd | Take the four together to try Pair. Simultaneous deaths leave no escort. | Sweep two per side. The pact stays open. Finish the remaining raiders and spare two soldiers. |
| Focus | Evade into repeated attacks on the leader. Release the escort, then take each courier. Check whether Fourth ever triggers. | Isolate one raider at a time. Keep the same target through direct attacks and spare all four soldiers. |
| Guard | Meet a courier first, attempt a perfect guard and use the reply window on the leader. Release the escort and finish the other courier. Test the cost of a missed guard. | Turn the front soldier's attack back on the uniformed side. Finish that side to spare four raiders. |
| Hybrid | Line up the two couriers and leader for Echo, avoiding the escort. If one survives, switch to focused attacks. | Seek three raiders across the groups for Resonance, then isolate the fourth. Spare all soldiers if the angle exists. |

In the Hunt example the escort is group 2 slot 3. All four paths leave 36 other primaries in the pack. In the pact example 32 sweep targets remain. Compare effort to identify the right target, accidental kills and missed triggers. An efficient decision can fail if overlapping attacks always erase both sides. [#43](https://github.com/alkimiya-works/celestial-path/issues/43) must prove real effects and attribution first.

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

Keep confirmed combat earnings on failure, abandonment and recovery. Only a seal adds the once-only bonus. A withdrawal never issues earnings. [#20](https://github.com/alkimiya-works/celestial-path/issues/20) and [#42](https://github.com/alkimiya-works/celestial-path/issues/42) own external-profile accounting for tickets, points, Star Remnants and progression. No campaign writes. Basic Tier I is free. A valid Tier II–V opening spends one ticket once. Blocked previews cost nothing. There is no last-ticket refund. Earn a new ticket through lower tiers.

Ordinary drops remain unchanged. The [maintainer reports](https://github.com/alkimiya-works/celestial-path/blob/0e5d1361943bb78ec2cd3e00e45e9f8ea75c8873/PLAN.md#6-open-questions) that ground items can float or be hard to see. Inventory versus ground remains open under [#19](https://github.com/alkimiya-works/celestial-path/issues/19). Keep at most one eligible vanilla delivery intent per successful run. Never promise fallback or issue a second grant when a receipt is uncertain. [#33](https://github.com/alkimiya-works/celestial-path/issues/33) owns reconciliation. No amounts or rates are chosen here.

### Constellation

The [native milestone](https://github.com/alkimiya-works/celestial-path/issues/44) is Skills → Kliff → Damiane → Oongka → **Constellation** as the fourth subtab. Test with the overlay disabled. Preserve the original pages, skill graphs and points. No third-party technique or extra skill graph is proposed. Both Atlas views use the [same star chart](https://github.com/alkimiya-works/celestial-path/issues/44#issuecomment-7656268262). Use no terrain map or campaign pins. Keep the same flow in the Atlas overlay until [each native flow is proven](https://github.com/alkimiya-works/celestial-path/issues/44#issuecomment-7655797062). The proposed overlay Constellation page uses the same external balance, preview and confirm/cancel actions. Test each native page independently with overlay rendering off.

## Handoff across I–V

Use the complete `objectives[]` or `alternates.routes[]` row. Join on `(schema_version=5, shared.terminal.kind=ordinary, id, variant, plan.route_sha256)`. Preserve historical results and reject stale previews. Keep all six semantic pairs. Rebuild v4 previews from scratch. The new schedules, HUD, guard, `ink.3` draw policy and digests must travel together. Use `admission.minimum_active_s` and `contact_ceiling=null`. Retire `preferred_faced` and old projections.

| Seed 17 effect trial | Route SHA-256 | Resolved SHA-256 |
| --- | --- | --- |
| Purge | `eb2590223aa61158ffaec85b313847a5e9c5276b72d5e00104f5a92221ec5de1` | `a166ce590c7dc40ad1c32ceaa5d096046e342f20e6015199fcf16c44396fda80` |
| Hunt | `0f02b90ff9325801590cce8e71e5ea4dc8e36691f712d8d3cca5629bdc9c71d9` | `8a002e6ef6136a0cb542d73ff24dcf87463b83a921b25ff4494757b024a67923` |
| Twisted Alliance | `848b5f1af1842db480547d9acd648e180b2d2ef1801064d08116dade80a4b888` | `fd7d4cb5c59b3e2dbb80cbc88ac6383d77a508b128b3e6e066ec2d19db5a2422` |
| Crossroads | `97b93544000d263f612c12a0665795c83a19e8a0fa47774a4d5a8661720c26f8` | `2927a13b76746988b3e15c69c530c458be64fdc916f22394cd3cba131186f027` |
| Dispatch | `0623d3d7285f5bdd3ebb7283d253593cc0cb064edcb71651416f407295392603` | `fa730f20b2627ef4940eeea5d6eae4cce78114ac324709da6022541b07a6fc25` |
| Broken Ranks | `68fe0373003d880f3ae33c244d8a378aecedaf41e1edfbef309cb9bc616365c9` | `954d76f98f8b101a88916545ccba1f02d9449e41593412382367dd6daa427165` |

### Draw and replay

1. Flatten `schedule` in chapter order into packs. Each pack lists ordered group names from `groups`. Expand each group's `members` through `actors` and resolve the role from `rules[group.rule].roles`. Slots are one-based inside a group. Groups start again at 1 in each pack. Pack numbers span chapters. A repeated name creates a fresh unit.
2. For `plan.route_sha256`, take the root except `objectives` and `alternates`, restrict `groups` to the referenced names, then add the row's `id`, `variant`, `title`, `preview` and `schedule` at the top level. Hash sorted-key compact UTF-8 JSON with literal Unicode and no trailing newline. Preserve arrays, actual HUD terms and ASCII separators verbatim. Exclude `plan`. All hashes below use the same encoding.
3. Visit packs 2–8 in order. Only pack 1 is excluded. Eligible groups have four members and distinct names at both swap pairs (1,4) and (2,3). In Hunt require an escort. In a pact pack use only pact groups. Draw one group per selected pack with chapter quotas 1, 1, 2, 2. Reject an insufficient pool.
4. Use unsigned 32-bit `seed`. Interpret SHA-256 of `[route_sha256, seed, label, n]` as an unsigned big-endian integer modulo pool length. Index from zero. For label `pack`, n is the global one-based draw number. Remove that pack from the ordered chapter pool. For `group`, n is its pack number. Sort the six choices by pack. For `bag`, n is the one-based pair number. Choose one of the two `elite_draw.modes[mode]` entries, then the other. `plan.fixture_draw` lists seed 17 effect triples `[pack, group, mark]`.
5. Apply formation swaps before binding. Hash the ordered output of [`resolve`](../analysis/design/check_objectives.py) for the seed 17 effect draw as `plan.resolved_sha256`. Each pack has one-based `chapter`, zero-based `direction` and ordered `groups`. Each group has `name`, `rule`, `mark` (null when plain) and `members` with full `actor` name and `role`. For other draws recompute this digest. Compare mode, seed, triples and both hashes on preview, reload and entry. Keep build, tier, site, transform, costs, approvals, deadline and offer in the wider card under [#36](https://github.com/alkimiya-works/celestial-path/issues/36). A valid hash confers no approval.

| Consumer | Inputs and follow-up |
| --- | --- |
| [#31 tiers](https://github.com/alkimiya-works/celestial-path/pull/31) | Use `shared.setup`, `shared.guard`, eight full `plan.pack_sizes`, `group_count=80`, `marked_groups=6` and `marked_primaries=24`. Retest every modifier with overlap. Leaders are a role. |
| [#32 rewards](https://github.com/alkimiya-works/celestial-path/pull/32) | Use the proof units above. Require every target in a sweep or pursuit group, or either complete side in a pack pact. Keep one proof per original unit across generations. Separate earned credits and settlement. Value per active minute is unknown. |
| [#34 sites](https://github.com/alkimiya-works/celestial-path/pull/34) | Test every direction, full circle, moving frame, lingering targets, the close pair, the direction repeat, guard landings, escape and revival. No ordinary boss clearance. |
| [#45 Atlas](https://github.com/alkimiya-works/celestial-path/pull/45) | Revalidate the whole locked card before charging, including both digests and the exact draw. Preserve history by run. Store distinct outcome, settlement, receipt and evidence fields. |
| [#46 progression](https://github.com/alkimiya-works/celestial-path/pull/46) | Keep both matched groups. With two older survivors, pack 7 can bring the total to 42. Seven Hunt packs contain 70 proof units. Retest one-use triggers across replacements, overlap and revival. The v2 comparison checks allocation and menu compatibility. It grants no engine support. |

## Offline verification

```powershell
python -IB -X utf8 -m json.tool design/data/objectives.json
python -IB -X utf8 analysis/design/check_density_reference.py
python -IB -X utf8 analysis/design/check_objectives.py
python -IB -X utf8 analysis/design/check_objectives.py --trace
```

Use Python 3.14 with only the checkout. The checker prefers `design/data/progression.json` and verifies the four allocations, tab order, v2 schema, targets and unmeasured status. Only if absent, it prints **FIXTURE** and reads the [minimal #46 excerpt](../analysis/design/fixtures/pr28/progression.json) from the [reviewed comparison](https://github.com/alkimiya-works/celestial-path/blob/37bb8f7dcf655d2b1e14f8c9b892157917b3cae5/design/data/progression.json). The v2 `engaged` interval is a historical input fingerprint only. It imposes no ceiling. The #46 consumer and economics require separate migration. All five downstream readers must be retested. A malformed or incompatible supplied input fails. [Local name evidence](../data/2.06.1/poc2_keys.json) only cross-checks the seven names. Engine still owns current screening. The replay uses synthetic events and no game inputs.

The checker compares the JSON gate with the unmodified reference across 1,056 boundary combinations. For each route it checks 128 seeds per mode and replays both seed 17 modes with each side spared, all deaths, minimum deaths under overlap and twenty occupants at every gate. For pacts the break predicate depends only on the two side counts. For each real pact enumerate every pair of counts in forward and reverse slot order, comparing the exact survivor set while sweep targets remain. This avoids enumerating every subset of a 28-person pact. Separate tests cover mixed generations, queued and in-flight replacements, timeout, final ties, vetoes and late callbacks. The matched overlap trial checks the proposed 6 m and 4 m cue conditions, replacement ownership, and 69 then 70 Hunt proof units across a recovery. Failure and abandonment retain resolved proof without a seal. The test never grants currency.

### Import observations

Run `python -IB -X utf8 analysis/design/check_objectives.py --observations trial.json` with one manually annotated seed 17 effect trial. Use a local JSON object containing exactly these fields. No measured example is available.

| Keys | Evidence |
| --- | --- |
| `run`, `build`, `footage` | Unique run label, one of the four comparison builds and a timecoded footage reference. |
| `route_sha256`, `resolved_sha256` | Both matching values from that route's plan. |
| `elapsed_ms`, `active_ms` | Positive integer elapsed time from player control to resolution and ordered disjoint integer `[start, end)` windows inside it. Count combat and purposeful movement once. Exclude setup, idle, gates, menus, recovery, cleanup, delivery and return. |
| `exchanges` | One `[time_ms, pack, group, slot, generation]` row per distinct bound primary's first live exchange on footage. Use positive one-based identity values. A fight before withdrawal can count. A request, bind, death, attachment or withdrawal alone cannot. |

Count the first exchange when a bound primary attacks or closes on the player in a reachable lane, or when the player engages it alive. The importer checks shape, membership, uniqueness and windows, then totals active milliseconds and distinct exchanges. Review generation, source footage and correlation manually. Missing or ambiguous evidence stays unknown. The harness summary can describe load or elapsed time only. It cannot populate these fields. Never convert a death count or a harness elapsed time into active play. A replacement still belongs to the same original slot, so enter its first exchange only if the original never engaged.

## Maintainer playtest

Only the maintainer runs live tests after approval, a full backup and a dedicated slot. Set **`[Density] Boss=0`** and independently disable payouts and progression. Keep the historical PoC control separate. Confirm clean return and reload at each stage. All sites, effects, routes and live approvals remain on hold.

1. Verify [#30 screening](https://github.com/alkimiya-works/celestial-path/issues/30), safe arrival and player control before the first request. Treat a fall before control as an entry fault. Preserve the opening record and return path without consuming aid or charging twice. Verify safe return to the saved MainField position.
2. For [#37](https://github.com/alkimiya-works/celestial-path/issues/37), start with two plain packs and an abort. Try 0, 1, 19, 20 and 21 earlier occupants, then distribute them across packs. Include 19+1 and 20+1 queued cases, 95/96 free entries, 1,999/2,000 ms from the last request, slow frames and missing samples. Compare turning through a pack with holding the initial pose. Record every actual pose, landing and retreat lane, including the close pair and direction reuse. Exercise delayed binding, a fall during binding, refusal, a blocked approach, abort between packs and duplicate callbacks.
3. For [#48](https://github.com/alkimiya-works/celestial-path/issues/48), compare the reachable control, a stalled village room, height gap, crowd with continuing kills and a 30 s menu pause. Check both replacement positions against requested spots, including the proposed 2 m tolerance. Try an early leader, a spared side, a missing courier, late old deaths, cap exhaustion and abort with a queue. Confirm visible removal, selective departure, dependents, counter text and zero false credit.
4. Compare formations and supported effect trials separately. Verify the cue before damage, ownership and removal. Try a revival during binding, withdrawal and final proof in each field separately. Include exhausted aid, unsafe recovery, timeout, simultaneous stops and duplicate outcomes. Check zero boss requests, at most one seal and no leakage into later runs or MainField. Test retained earnings with simulated receipts only.
5. Scale through the eight packs only after safe turnover. Test ten packs separately as stress if safe. Log original slots, attempts, binds, live and queued counts at each gate, peaks by actor type, stalls, frame rate, pump cost, first contact, active windows, deaths by source, withdrawals, unresolved actors, cleanup and return. Stop on unsafe positions, lost identity, unreadable cues, failed recovery, accumulating actors, stalls, crime, infighting or leakage.
6. Compare efficient and typical routes across I–V and all four builds. Target **at least 300 active seconds**. Count actual exchanges independently from footage without an upper bound of 300. Honour every legitimate fast clear. Rework future offers if the fit is poor. Never add a clock gate, extra wave, forced lap, waiting or inflated health to rescue a short trial.
