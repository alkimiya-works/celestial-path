# Starpath tiers and modifiers

## Starpath preview

A courier from the first pack is still circling when White Crow calls out the next direction. Defeat the leader at the front of pack two and his escort can vanish. Lose sight of the courier and the Wound stays open.

> **Converging Starpath of Close Ranks · IV · Hunt**<br>
> R 13 m · S 5.5 m · Higher risk · Band IV<br>
> Packs start closer. Circle the edge to keep the couriers in sight.<br>
> Defeat 67 dagger leaders and 171 bola couriers. Up to 62 escorts can disappear on withdrawal.<br>
> 300 planned primaries in 13 packs · Up to two earlier opponents can stay in play.<br>
> Six marked groups · Rush or Chorus · One ticket · No optional investment<br>
> Test proposal · 1800 s elapsed limit · Aid unverified<br>
> **Open Starpath** unavailable · Placement, recovery and marked effects need proof.

**All six routes are held.** At the Great Library of the Abyss or Garden of Trials, the Celestial Atlas would show the site, objective, variant, actual threats and counters, aid, price, deadline and eligible reward before commitment. The card above illustrates a test draw. Its nickname comes from the two [modifiers](data/modifiers.json). `R` measures distance to a pack centre and `S` measures the radius of its member circle. Keep the original courier visible on the HUD even through the final pack.

## Five choices

[Ordinary tiers](data/tiers.json) keep the same six schedules. Learn how to turn, then change where the next threat appears and how tightly the group arrives. Test whether those changes create different decisions on the **same** route and build. The pressures below are hypotheses. Withhold a line that merely adds walking, is imperceptible or makes every opening easier.

| Tier and reward band | Prefix + suffix | Tickets | Test limit in seconds | Decision, cost in combat and way out |
| --- | --- | ---: | ---: | --- |
| I | 0 + 0 | 0 | 1200 | Learn the rotation. Chasing both survivors can expose your back. Turn to face the new pack from the lane you just cleared. |
| II | 1 + 0 | 1 | 1500 | Choose when to intercept. Converging shortens the approach, Receding tempts a long pursuit. Give up the first hit to keep the old target in view and step back across the cleared side. |
| III | 0 + 1 | 1 | 1500 | Pick a sweep or a precise attack. Close ranks can hide the pact side you want to spare. Open ranks widen the turn. Peel away around the outer edge until both uniforms and raiders are readable. |
| IV | 1 + 1 | 1 | 1800 | In the Hunt above, taking the leader first can save attacks but expose the courier behind the group. Break off into the open flank if the next direction starts to close. |
| V | 1 + 1 | 1 | 1800 | Decide whether to cross the widest approach or defend a short retreat against the closest group. Chasing a distant mark risks losing the near survivor. Drop the chase and circle back before the sector repeats. |

**Entry decision.** [Basic I is free](https://github.com/alkimiya-works/celestial-path/issues/16#issuecomment-7654562482). A valid new opening above I consumes one ticket once. Optional Star Remnant investment is separate. A blocked or stale preview costs nothing. A spent ticket stays spent through failure or abandonment. Show an eligible lower tier to earn another, all the way back to I if necessary. If the supply path is unavailable, explain the [hold](https://github.com/alkimiya-works/celestial-path/issues/35). Keep earlier eligible runs and earned history. No free replacement, silent substitution or promised yield.

**No tier stat calls.** Leave `Hp`, damage, defence and speed at ×1, maximum addition zero and refill off. Leave scale and AI alone. The [v0 contract](ENGINE_CONTRACT.md#field-properties-and-candidate-eligibility) describes player-relative ring placement. Its [PoC 2 evidence](ENGINE_CONTRACT.md#what-worked-in-game) covers a smaller fight and one HP-adjusted opponent. The historical per-death extrapolation and boss bands are retired. There is **no ordinary boss band**. [Single-boss missions](https://github.com/alkimiya-works/celestial-path/issues/41) use a separate entry and result.

## Six routes at every tier

[Objective v4](https://github.com/alkimiya-works/celestial-path/blob/9988277d6ee510a8ab6ea6c23e29dfdf5b6d8bef/design/data/objectives.json) defines four chapters with continuous pack numbers. A **pack** admits up to 24 primaries together from one direction, with requests paced inside that admission. A **group** is a smaller role or effect unit. These volumes are test inputs. **Actual active time and contacts are unknown.**

| Route | Pack sizes | Groups | Marked / planned | Min target deaths | Max withdrawals | Pacts |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Purge | 9 × 24 + 22 | 60 | 24/238 | 238 | 0 | 0 |
| Crossroads | 10 × 24 + 20 | 65 | 24/260 | 260 | 0 | 0 |
| Hunt | 12 × 24 + 12 | 75 | 24/300 | 238 | 62 | 0 |
| Dispatch | 12 × 24 + 12 | 75 | 24/300 | 262 | 38 | 0 |
| Twisted Alliance | 12 × 24 + 12 | 75 | 24/300 | 238 | 62 | 12 |
| Broken Ranks | 12 × 24 + 12 | 75 | 24/300 | 260 | 40 | 8 |

- **Purge** requires every bandit, including a survivor from the first pack. Crossroads adds a pack in Pressure. Compare turning across its three `cross` groups with holding a cleared lane.
- **Hunt** requires leaders and couriers. A leader releases only the surviving escorts in that group. Dispatch trades escorts for exposed targets, with 70 leaders and 192 couriers. The last three `court` groups can release nine escorts. Any older courier still blocks the seal.
- **Twisted Alliance** needs 176 sweep targets and one complete side in each pact. Broken Ranks has 220 sweep targets and eight pacts. All pact groups in one pack share a tally. Defeat either every Hernand soldier or every bola raider in that pact. Do not combine partial sides across packs. Keep hostility scoped to bound actors.

The held [elite draw](https://github.com/alkimiya-works/celestial-path/blob/9988277d6ee510a8ab6ea6c23e29dfdf5b6d8bef/design/OBJECTIVES.md#reading-marked-groups) selects 1 / 1 / 2 / 2 existing groups of four across Opening, Pressure, Turn and Final approach. The marked ratio uses planned primaries, including optional survivors. Leaders are targets without automatic elite status. Compare unmarked controls and formation swaps separately. **Rush** would speed the approach outside 6 m. Meet it in the cleared lane. **Chorus** would strengthen linked attacks within 4 m. Pull one member away. Both require [#40](https://github.com/alkimiya-works/celestial-path/issues/40) support, a readable group and counter before first damage, and reliable removal. No extra spawns, time or rewards. Never replace an unsupported effect with a formation.

## Roll once before entry

Both prefixes set `[Density] Radius` and both suffixes set `[Density] Spread` for the whole route. An empty slot retains the default, R = 14 m or S = 6 m. These settings use the [harness inputs](https://github.com/alkimiya-works/celestial-path/blob/0e5d1361943bb78ec2cd3e00e45e9f8ea75c8873/source/CelestialPath.ini). Runtime selection of per-card values remains open under [#17](https://github.com/alkimiya-works/celestial-path/issues/17).

| Affix | Preview | Sets | I | II | III | IV | V |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Converging | The next pack starts closer. Keep the cleared side open. | R | — | 13.5 | — | 13 | 12.5 |
| Receding | The next pack starts farther out. Cut across its flank before chasing. | R | — | 16 | — | 16 | 17 or 18 |
| of Close Ranks | Fighters stand closer together. Circle the edge to see past them. | S | — | — | 5.5 | 5.5 | 5.5 |
| of Open Ranks | Fighters spread out. Check the far flank before you turn. | S | — | — | 6.25 | 6.5 or 7 | 7.5 or 8 |

Build the cross product of the exact tier slots and listed values. Never stack, clamp or duplicate. Exclude Receding with Close Ranks because a distant cluster invites the same easy sweep. Apply the [geometry tests](#spacing-and-overlap) next. A star below means `higher` for R ≤ 13 m or R + S ≥ 25 m. All other legal layouts use `standard`. Test these short approaches and wide flanks independently before attaching any premium.

| Tier | Structural choices in ascending (R, S) order |
| --- | --- |
| I | `(14, 6)` |
| II | `(13.5, 6), (16, 6)` |
| III | `(14, 5.5), (14, 6.25)` |
| IV | `(13, 5.5)*, (16, 6.5), (16, 7)` |
| V | `(12.5, 5.5)*, (17, 7.5), (18, 7.5)*, (18, 8)*` |

Require explicit approval for the **whole** site, build, route, draw, offer and layout, even for a Tier I alternate. Sort surviving pairs numerically and give each weight one. Draw a uniform zero-based index once. Block empty lists and invalid indices. With all three IV layouts hypothetically approved, index 0 gives the Hunt above. If clearance is revoked, the new index 0 would change both affixes and risk. Refuse the saved card.

At load and again before spending or travel, [#36](https://github.com/alkimiya-works/celestial-path/issues/36) must compare the complete card with current eligibility. Include draft revisions, base/DLC configuration, build, field, site and transform, character loadout, approvals, both route hashes, mode, seed and ordered marks, affix IDs and values, tier, clock and limit, aid, costs, band, risk and actual offer. A valid digest alone grants nothing.

## Spacing and overlap

For zero-based pack `p`, use **one** direction `a = 360° × (p mod 6) / 6` in the player's frame, initially forward. Set the centre R metres out. For zero-based member `m`, offset that centre by S at `a + 360° × m / 24`, including the partial last pack. Hunt's 12-member tail uses angles 0° through 165° relative to the sector. The [combat loop](https://github.com/alkimiya-works/celestial-path/blob/0e5d1361943bb78ec2cd3e00e45e9f8ea75c8873/source/combat_loop.c) uses the configured wave size as denominator throughout.

**Proposed nominal screens.** Require 12.5 ≤ R ≤ 18, 5.5 ≤ S ≤ 8, R − S ≥ 7 and R + S ≤ 26 m. Keep adjacent member centres at least 1.4 m apart using `2S sin(π/24)`. Keep at least 1.5 m between consecutive stationary circles using `2R sin(π/6) − 2S`. These trial margins let us flag crowding before terrain tests. They establish no safe hitbox or engine clearance.

- Default 14/6 spans 8–20 m with about 1.57 m between neighbours and a 2 m gap between successive circles. At 5 m spread the chord drops to 1.31 m. Reject it.
- IV at 13/6.5 makes adjacent circles touch. V at 17/8 leaves just 1 m. Reject both even if a site has room for the outer edge. At 18/8 the stationary gap is 2 m, but the outer reach is 26 m.
- One healthy survivor can occupy the first slot again six packs later. Turning −60° can immediately align two consecutive packs. Even within one pack, moving by one chord in the opposite direction can place the next member on the previous one. A step outward can push a later request beyond a surveyed edge.

Require current spacing against **all** earlier occupants and pending placements, including within a pack. Verify terrain, travel, sight lines, camera, escape and revival space at each request. If [#37](https://github.com/alkimiya-works/celestial-path/issues/37) cannot establish those bounds, withhold before entry. If safety fails mid-sequence, cancel queued work, account for earlier actors, show **Encounter unresolved** and keep Abort available. Never shrink the plan, teleport a survivor or grant a clear for lost actors.

## Admission and clocks

The [density report](https://github.com/alkimiya-works/celestial-path/blob/9d82509b8932661ecb21b0e7bc0f00114bb7b51a/reports/density-test-build-2026-12-13.md) documents offline verification and deployment. The harness uses its bandit roster. These configurable defaults do not establish sustained capacity or support for the six role schedules.

1. Before a pack of `n`, require `2n + 16` free tracker entries out of 1024. That is 64 for a full pack and 40 for the 12-member tail. Count a possible companion per primary and keep the reserve. Reclamation does not guarantee a free entry. The harness can cut a plan on capacity loss. An ordinary objective must hold or interrupt instead.
2. Requests use a nominal 150 ms interval. Require at least 2000 ms since the **last request of the previous pack**. Count at most two live earlier primaries **in aggregate**, including pending withdrawals. One from pack 1 and two from pack 2 block pack 3. Two total allow up to 26 live primaries with a full new pack. Count companions, bodies and outstanding binds separately.
3. With a live primary, a positive FPS sample below 15 holds admission. Zero means no sample. At 15 or with no living primary the FPS gate allows admission. Also hold for unresolved binds, recovery or unsafe placement. These additional objective rules need proof.

**Harness clocks.** The run uses elapsed ticks from run start. `[Combat] MaxRunSeconds=900` applies to the standard and twisted profiles. Density and stress select `[Density] MaxRunSeconds=1800` instead. Zero disables the configured limit. The default is `[Density] Boss=1`. Explicitly select **`[Density] Boss=0`** for ordinary tests. The harness still checks its boss delay before skipping the spawn and can reach the reward step. Its phase work can run before the timeout check. CHII must verify grant suppression and terminal ordering independently. Exclude harness overhead from active time.

**Trial limits, pending #17.** First compare all tiers at the same 1800 s density setting. Then test one elapsed limit per row in separately configured trials. No per-tier control is assumed. I uses 1200 s, four times the 300 s active target, as a generous stop for learning rotation. II and III each allow another 300 s to test pursuit or group recognition. IV combines those two demands. V holds IV's 1800 s ceiling to isolate the wider range without extending a stalled run. These are proposed test cutoffs. No duration, waiting time or production deadline is inferred. `shared.setup.run_limit_s` stays null.

**Ordinary proposal.** Start the clock once when the run starts. Include spawning, load holds, pauses, recovery, pending binds and withdrawals. Never reset it at a chapter or revival. Stop on one terminal commitment. At elapsed time ≥ limit an unsealed run fails, including when the last proof arrives in that update. Apply abort, exhausted aid, timeout, declared boundary failure and technical interruption in that order ahead of same-update progress. Preserve an earlier commitment. Do not wait for post-result cleanup or delivery to stop the clock.

## From a fall to a seal

- Bind each primary to run, pack, group, slot and generation. Apply [confirmed target deaths](https://github.com/alkimiya-works/celestial-path/issues/13#issuecomment-7647002535) once regardless of killer. Record personal kills only on positive attribution. Apply a whole batch of true deaths before withdrawals. A real death before removal wins a tie with departure proof. A missing actor, cleanup death or leave request proves no progress.
- With [aid left](https://github.com/alkimiya-works/celestial-path/issues/22#issuecomment-7654530184), Alustin and White Crow would revive the player safely near combat in the same rift. Block new packs, keep processing attributable events, and defer a simultaneous seal until safe recovery. Keep enemies, marks, progress, costs, earnings and pending departures. No second opening. An unsafe recovery is a technical interruption. Aid count and placement remain open.
- Require every pack bound, goals met, all primaries confirmed dead or withdrawn, no pending requests and dependents accounted for. Commit at most one **Rift sealed** result per ordinary run with [zero boss requests](https://github.com/alkimiya-works/celestial-path/issues/37#issuecomment-7653644241). Missing or refused placements and unconfirmed leaves block success under [#24](https://github.com/alkimiya-works/celestial-path/issues/24) and [#29](https://github.com/alkimiya-works/celestial-path/issues/29).
- On stop, cancel pending placement, reconcile late binds, deaths and departures against their original identities, retire effects and remove surviving actors. The harness targets dead bodies after 4000 ms and an attached companion 1000 ms after its tracked parent is removed. Its separate 1500 ms return cleanup timeout proves no departure. Log refusals and cleanup deaths separately. Track bodies and dependents through safe return to the original MainField position. Verify retirement and no leakage before another attempt.
- **External profile only** for tickets, points, Star Remnants and progression under [#20](https://github.com/alkimiya-works/celestial-path/issues/20) and [#42](https://github.com/alkimiya-works/celestial-path/issues/42). Keep confirmed combat earnings on failure or abandonment. Only success adds one sealing bonus. Reconcile uncertain credits separately. A withdrawal alone earns nothing. Keep at most one eligible vanilla delivery intent on success. The [maintainer reports floating or hard-to-see drops](https://github.com/alkimiya-works/celestial-path/blob/0e5d1361943bb78ec2cd3e00e45e9f8ea75c8873/PLAN.md#7-decision-log). Inventory versus ground remains open under [#19](https://github.com/alkimiya-works/celestial-path/issues/19). No promised fallback. Never issue a second grant for an uncertain receipt.

The [#44 milestone](https://github.com/alkimiya-works/celestial-path/issues/44) is native Skills → Kliff → Damiane → Oongka → **Constellation** as the fourth subtab with the overlay disabled. Preserve the original pages, graphs and points. No third-party technique or additional skill graph. Keep the working Atlas overlay available while native navigation is unverified. Use [one star chart](https://github.com/alkimiya-works/celestial-path/issues/44#issuecomment-7656268262) and the same tier, risk and costs on both paths. The matching overlay page for Constellation remains a proposal. Test each native page independently with overlay rendering off.

## Handoff

- **#28 → #31.** [Tier](data/tiers.json) and [modifier](data/modifiers.json) schemas are now **3**. Read `shared.setup`, `shared.terminal` and `shared.contacts` against objective **4**. Join each complete route on `(ordinary, id, variant, route_sha256)`. Expand chapter → pack → group → member. Match the [v4 draw](https://github.com/alkimiya-works/celestial-path/blob/9988277d6ee510a8ab6ea6c23e29dfdf5b6d8bef/design/OBJECTIVES.md#draw-and-replay). The row's `resolved_sha256` is the seed 17 effect comparison only. Recompute it for other draws. Preserve historical results and reject stale offers. No boss candidates, encounter shapes or projected times carry forward.
- **[Rewards](https://github.com/alkimiya-works/celestial-path/pull/32) and [progression](https://github.com/alkimiya-works/celestial-path/pull/46).** Join tier, reward band, `standard` or `higher`, objective and variant. Keep prices, supply, effects and returns unapproved. Compare net Star Remnants per active hour after investment and retries, including failures. Leave rates unknown until measured.
- **[Sites](https://github.com/alkimiya-works/celestial-path/pull/34) and [Atlas](https://github.com/alkimiya-works/celestial-path/pull/45).** Rebuild old trial pairs and risk labels from the tables above. Require six sectors, truncated tails, lingering targets, moving placements and a safe exit. Keep test limits separate from actual card deadlines. Revalidate saved offers and record outcome, earnings, bonus and receipt separately. Older consumers that require a boss or projected times need migration.

## Offline verification

```powershell
python -IB -X utf8 -m json.tool design/data/tiers.json
python -IB -X utf8 -m json.tool design/data/modifiers.json
python -IB -X utf8 -m json.tool analysis/design/fixtures/pr31/objectives.json
python -IB -X utf8 analysis/design/check_tiers.py
```

The [checker](../analysis/design/check_tiers.py) prefers `design/data/objectives.json`. Only if absent, it prints **FIXTURE** and uses the [PR-local source recipes](../analysis/design/fixtures/pr31/objectives.json). This excerpt omits all six derived plans. Every other field contributes to the v4 route hashes. Recompute the plans in both modes and compare all fields when supplied. A malformed or incompatible checkout never falls back. The [local name record](../data/2.06.1/poc2_keys.json) cross-checks seven internal names in both archives. [Current screening](https://github.com/alkimiya-works/celestial-path/blob/0e5d1361943bb78ec2cd3e00e45e9f8ea75c8873/analysis/resolve_keys.py) remains engine-owned. Require unblocked eligible actors with no hire, mercenary, owned-mercenary or vehicle links in either copy.

Across base and DLC the 12 layouts and six routes give 144 structural cards. The checker tests 408 synthetic approval subsets, changed approvals, stale previews, pending events, geometry, deadlines and invalid inputs. No site or effect is live-approved.

### Import observations

Use `python -IB -X utf8 analysis/design/check_tiers.py --observations trial.json` with a local JSON object containing exactly `tier` (integer 1–5), `radius_m`, `spread_m`, `risk`, `site` (non-empty label) and `observation`. The last field holds one [#28 seed 17 effect annotation](https://github.com/alkimiya-works/celestial-path/blob/9988277d6ee510a8ab6ea6c23e29dfdf5b6d8bef/design/OBJECTIVES.md#import-observations).

- Include `run`, `build` (Crowd, Focus, Guard or Hybrid), `footage`, `route_sha256`, `resolved_sha256`, `elapsed_ms`, `active_ms` and `exchanges` inside `observation`.
- From player control to resolution, enter positive elapsed milliseconds and ordered, disjoint `[start, end)` windows of combat and purposeful movement. Exclude setup, menus, idle gates, recovery, cleanup, delivery and return. This observation clock differs from the run timeout.
- Record `[time_ms, pack, group, slot, generation]` once per bound primary's first live exchange on timecoded footage. Use one-based identities. Count a reachable attack or approach, or engaging the opponent alive. A pre-contact fall can earn objective credit without contact. Spawn, bind, death, companion and withdrawal counts cannot supply contacts.

The importer checks membership, windows and duplicates. Review identity, build, site, timer and footage manually. Missing evidence stays unknown. Never fill active time from a harness summary or death rate.

## Maintainer playtest

Only the maintainer runs these tests after approval, a full backup and a dedicated slot under [AGENTS.md](../AGENTS.md#core-engineering-rules). Verify grants and progression are disabled separately. Keep the historical PoC control separate. Use **[Density] Boss=0** for ordinary trials.

1. Check names, entry, return and two packs at 14/6. Carry survivors across packs. Test a late bind, a pending withdrawal, low FPS and a moving or turning player. Repeat through sector reuse only after safe turnover. Stop on unsafe clearance, missing ownership, untracked companions, stalls, crime or leakage.
2. Test radius and spread alone before combining. Lock site, build, gear, route and draw. Reverse comparison order. Compare detection and escape for each row, including older targets, partial tails and visible withdrawals. Withhold if players cannot read the counter before damage or a site only adds travel.
3. Verify recovery, exhausted aid, timeout during pending work, simultaneous final proof, abandonment, repeated callbacks and safe return. Check zero ordinary boss requests, at most one seal, no cleanup credit and no duplicate spending or delivery.
4. Scale through 50–100 primaries to full test volumes. Record load, waits, outstanding requests, peak live primaries, companions and bodies separately. Compare efficient and typical clears after upgrades against [300 active seconds and 100–300 actually engaged primaries](https://github.com/alkimiya-works/celestial-path/issues/13#issuecomment-7651095768). Honour legitimate fast clears. Revisit future offers without padding, health inflation or a minimum-time gate.
