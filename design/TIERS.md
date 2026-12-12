# Starpath tiers and modifiers

## Starpath preview

Umbra fell, but the battle left fractures across Pywel and the Abyss. At the Great Library of the Abyss, Alustin and White Crow ask you to seal a Wound of the Firmament before it spreads. The Celestial Astrolabe opens the Celestial Atlas. Choose a node for the location, open a Starpath and enter the rift. The Garden of Trials offers another starting point.

> **Converging Starpath of Open Ranks · IV · Hunt**<br>
> Pack radius 10 m · Member spread 4 m · Higher risk<br>
> Packs start close. Couriers can slip around either side as you chase a leader.<br>
> Defeat 67 leaders and 171 couriers. Up to 62 escorts can leave.<br>
> 28 fights · 300 planned enemies · Six marked groups<br>
> **Open Starpath** (unavailable)

**All six routes are on hold.** This Atlas example shows the action before entry. A compact card can read **Hernand · IV · Twisted Alliance**. Show the possible threats before investment and identify the marked group and its counter before damage. The [maintainer's target](https://github.com/alkimiya-works/celestial-path/issues/13#issuecomment-7651095768) is at least **300 active seconds**. The minimum scale is 50–100 enemies. Screen each full route for **100–300 enemies actually faced**, including an efficient clear. Honor a quick victory.

### Choosing the next tier

**Owner decisions, 2026-12-13.** Celestial Path will have its own [ARPG progression](https://github.com/alkimiya-works/celestial-path/issues/39) so a player with finished vanilla gear can keep developing a build. Fight through the marked groups, resolve the objective and confirm required departures to **seal the Wound**. **Rift sealed** confirms the clear. Recover **Star Remnants** from that rift alongside ordinary loot.

Suppose you can clear a tight group in one attack but lose sight of scattered couriers. Do you invest Star Remnants in a stronger Starpath now, or save them to refine gear or specialise your character before taking the higher-risk Hunt? An optional [single-boss mission](https://github.com/alkimiya-works/celestial-path/issues/41) could open a new build option. Skill-granting Abyss Gear, a passive tree, higher caps, rates, individual costs, storage backend and the reach of powers outside maps remain undecided.

Only Tier I has free basic entry. Each valid new run above Tier I consumes one ticket. Previewing a Starpath costs nothing. Optional investment is separate. After failure or abandonment the ticket stays spent. If it was your last, earn a replacement at a lower tier. There is no protected same-tier return. Supply rates, guarantees and returns on success remain open.

## Six schedules at every tier

Use the [ordinary v3 baseline](https://github.com/alkimiya-works/celestial-path/blob/4c5abd722d171acf8f209a5d62d51f08eee897b0/design/data/objectives.json) from [#28](https://github.com/alkimiya-works/celestial-path/pull/28) for the calculations below. Its display text predates the naming decision. Select by schema, `shared.terminal.kind`, `id`, `variant` and `plan.route_sha256`. For `normal` use `objectives[]` and `encounters`. A named alternate uses its whole `alternates.routes[]` schedule with `alternates.encounters` added to the lookup. Expand chapters, fights, packs and slots in order. Give repeats fresh identities. Never splice schedules.

The [tier draft](data/tiers.json) retains its **v2 structure** for comparison. Reuse the layout, tier quotas, reward bands, unchanged roster sizes and shapes. Its objective version, boss count, candidates, boss bands, leader-based `elites` and `routes[].active_s` describe the [historical v2 fixture](https://github.com/alkimiya-works/celestial-path/blob/6eabc27280bb4dcf14d84da3d5fba3cb8009ee60/design/data/objectives.json) only. **Use the v3 plan for current marks, times and completion.** A leader is a Hunt target whether marked or plain.

Shapes count fights by packs × members. Marks count primary slots in six existing groups of four, including optional survivors. Faced gives fast / typical projections.

| Schedule | Fights | 2×3 / 2×4 / 3×3 / 3×4 | Packs | Marked slots | Roles across the route | Min deaths | Max withdrawals | Faced |
| --- | ---: | --- | ---: | ---: | --- | ---: | ---: | ---: |
| Purge | 23 | 2 / 2 / 6 / 13 | 65 | 24/238 | 238 bandits | 238 | 0 | 238 / 238 |
| Crossroads | 26 | 3 / 4 / 6 / 13 | 71 | 24/260 | 260 bandits | 260 | 0 | 260 / 260 |
| Hunt | 28 | 0 / 6 / 4 / 18 | 78 | 24/300 | 67 leaders, 171 couriers, 62 escorts | 238 | 62 | 238 / 269 |
| Dispatch | 28 | 0 / 6 / 4 / 18 | 78 | 24/300 | 70 leaders, 192 couriers, 38 escorts | 262 | 38 | 262 / 281 |
| Twisted Alliance | 28 | 1 / 6 / 2 / 19 | 77 | 24/300 | 176 bandits, 62 soldiers, 62 raiders | 238 | 62 | 238 / 269 |
| Broken Ranks | 28 | 1 / 6 / 2 / 19 | 77 | 24/300 | 220 bandits, 40 soldiers, 40 raiders | 260 | 40 | 260 / 280 |

- **Purge** clears every bandit group. Crossroads inserts a `fork`, `shear` and `fork` across the last three chapters. Check whether each changes which flank the player clears first.
- **Hunt** keeps couriers active after their leader falls. Only that leader's living escorts leave. Dispatch trades escorts for exposed targets. In `trio` there are no escorts to dismiss. In the final `court` three leaders can dismiss nine. Hide the courier counter there.
- **Twisted Alliance** alternates sweeps with 12 pacts. Broken Ranks keeps eight, two per chapter. Raiders and Hernand soldiers fight together inside the rift. Defeat all four or six on either side to break each pact. Confirm that the survivors leave. A split tally cannot break it. Choose again at the next pact. Only pact soldiers turn hostile and only within that encounter.

Count each primary once on its first evidenced live exchange. A fighter who engages before withdrawal counts. An unseen departure, request, attachment or death alone gives no contact. [Confirmed target deaths](https://github.com/alkimiya-works/celestial-path/issues/13#issuecomment-7647002535) count once regardless of killer. Record personal kills only on confirmed player attribution. A fall before contact can advance the goal with neither a contact nor a personal kill.

## What changes across four chapters

Keep all six rosters fixed across I–V. Vary **distance to packs** and **spacing within packs**. These are choices to test in play. Movement is voluntary.

| Tier / reward band | Prefix + suffix | Opening | Pressure | Turn | Final approach |
| --- | --- | --- | --- | --- | --- |
| I | 0 + 0 | Pick one of two groups at the usual distance. | Find the third group as it arrives. | Try the opposite flank first. | Keep the last target visible. |
| II | 1 + 0 | Take a gap early with Converging or reach a flank first with Receding. | Decide how far to chase. | Try intercepting a fresh side. | Check the distance back to safety. |
| III | 0 + 1 | Circle a cluster or pick off an outer fighter. | Look past the nearest fighters for a late group. | Switch from sweeping a group to picking a target. | Look for survivors on both edges. |
| IV | 1 + 1 | Read both lines before diving through a gap. | Keep an escape while reaching a priority group. | Trade a quick hit for a better view of the next group. | Check the flanks before pursuing the last leader or raider. |
| V | 1 + 1 | Choose a side immediately in a close cluster or isolate a distant flank. | Keep late arrivals in frame as the first group turns. | Break off a pursuit before losing sight of the next threat. | Keep the retreat clear through the last attack. |

Tier and layout leave **Hp, damage, defence and speed ×1**. Maximum addition is zero and refill is off. Skip stat calls and leave AI and size unchanged. [PoC 2](../reports/poc2-live-verification-2026-12-12.md#2-stage-results) demonstrated a +3,000 maximum `Hp` addition and refill on a control that felt harmless. Percentage scaling and other stats remain unverified.

The [v3 draw](https://github.com/alkimiya-works/celestial-path/blob/318fdf9ca6a411fd0dfc7d21fd33b7a0d96b5717/design/OBJECTIVES.md#handoff-across-iv) marks **1 / 1 / 2 / 2** groups across the four chapters. Formation comparisons rearrange existing members. **Rush** would close distance faster beyond 6 m. **Chorus** would strengthen attacks near an ally within 4 m. Both effects need reversible support and clear cues under [#40](https://github.com/alkimiya-works/celestial-path/issues/40). No live combination is approved. Keep unsupported previews unavailable without substituting a formation.

## Roll once before entry

[Prefixes](data/modifiers.json) set `PackRadius` (R) and suffixes set `MemberSpread` (S) throughout the route. A vacant slot uses the [default](../source/CelestialPath.ini) of R = 12 m or S = 2.5 m. Keep 150 ms between requests as the proposed input. Each uses the player's current position and facing. Movement during placement can alter gaps. Metres describe settings, never measured clearance.

| Line | Starpath preview | Input | I | II | III | IV | V |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Converging | Packs start closer to you. Leave a gap to retreat through. | R | — | 10 | — | 10 | 9 |
| Receding | Packs start farther from you. Reach one flank before the others close in. | R | — | 14 | — | 14 | 15 or 16 |
| of Close Ranks | Fighters in each pack stand close together. Circle to reach a guarded target. | S | — | — | 1.5 | 1.5 | 1.5 |
| of Open Ranks | Fighters in each pack spread out. Watch both sides as you turn. | S | — | — | 4 | 4 | 4 or 5 |

1. For a selected site, build, content, tier, objective and variant, enumerate [schema v2 modifiers](data/modifiers.json) in prefix then suffix order. Read `values_by_tier` from I to V. Empty means unavailable. Meet both quotas exactly. Never stack, duplicate or clamp. Exclude the pair **Receding** + **of Close Ranks** because a long approach plus a cluster can make the opening trivial.
2. Require 9 ≤ R ≤ 16, 1.5 ≤ S ≤ 5, R − S ≥ 6 and R + S ≤ 20. Reject (9, 5) at 4 and (16, 5) at 21. Keep risk `higher` for R = 9, R − S = 6 or R + S = 20, `standard` otherwise. Any premium needs testing.
3. Retain only **whole schedules** approved for that pair, site, exact entry, draw and offer. Each alternate needs its own evidence even at I. Sort unique pairs by numeric (R, S) ascending. Give each weight one. Draw a uniform zero-based index. Withhold on an empty list or invalid index.
4. At load and again before entry, [#36](https://github.com/alkimiya-works/celestial-path/issues/36) must compare build and archives, site and transform, approvals, full route identity, mode, seed, ordered marks and resolved roster digest, tier, affix IDs and values, risk, deadline, investment and reward offer. Refuse stale, missing or unsupported plans before travel or spending. Preserve history. Never silently substitute or reroll.

**Same normal Hunt, I versus IV.** For comparison, assume the layouts pass. I gives (12, 2.5), band I standard. Try rushing the guarded leader in `pair`, then tracking the four couriers in the centre pack of `relay`. At IV the list is (10, 1.5), (10, 4), (14, 4). Index 1 gives the preview above. Leave room for scattered couriers before taking that leader. In `column` turn toward the guarded leader to open a flank. In `court` confirm the final escort departures. Both routes require 238 targets. If (10, 4) loses approval, index 1 would mean (14, 4). Refuse the old card.

**Receding Starpath of Open Ranks · V · Purge** uses the Crossroads alternate. From (9, 1.5), (15, 4), (15, 5), (16, 4), index 2 means (15, 5), band V higher. Compare index 1's standard offer. The wider spread can leave a bandit behind you as you cross the longer gap. Finish the extra `fork` facing open ground before committing to the final `cross`.

## Time and exposure

[PoC 2 intervals](../reports/poc2-live-verification-2026-12-12.md#2-stage-results) give (25.5 − 2.1) / 12 = 1.95 s per standard death and (28.8 − 3.53) / 12 truncated to 2.10 s per mixed death. The two clears lasted 68.3 and 55.2 s, including control bosses lasting 39.7 and 23.3 s. They supply rough rates only.

**Active seconds, projected for I–V.** Compare the [old tier input](https://github.com/alkimiya-works/celestial-path/blob/a249d5ce7d1e8aaf6b775e04354ae6a02f2a4228/design/data/tiers.json) with [#28 v3](https://github.com/alkimiya-works/celestial-path/blob/4c5abd722d171acf8f209a5d62d51f08eee897b0/design/OBJECTIVES.md#timing-model). The fast / typical / slow columns differ by **8 / 23.3 / 39.7 s** of historical boss time. Read the ordinary values directly. The stress cases already exclude boss time.

| Schedule | Historical v2 fast / typical / slow | Ordinary v3 fast / typical / slow | Combined | Four early deaths | Growth |
| --- | --- | --- | ---: | ---: | ---: |
| Purge | 356.08 / 499.40 / 631.83 | 348.08 / 476.10 / 592.13 | 276.12 | 273.78 | 262.31 |
| Crossroads | 388.25 / 542.30 / 685.45 | 380.25 / 519.00 / 645.75 | 301.86 | 299.52 | 286.77 |
| Hunt | 356.08 / 559.85 / 782.95 | 348.08 / 536.55 / 743.25 | 276.12 | 273.78 | 262.31 |
| Dispatch | 391.18 / 583.25 / 782.95 | 383.18 / 559.95 / 743.25 | 304.20 | 301.86 | 288.99 |
| Twisted Alliance | 356.08 / 573.80 / 806.20 | 348.08 / 550.50 / 766.50 | 276.12 | 273.78 | 262.31 |
| Broken Ranks | 388.25 / 590.30 / 797.95 | 380.25 / 567.00 / 758.25 | 301.86 | 299.52 | 286.77 |

- **Fast** projects required deaths only at 75% of the lower rate and no traversal. **Typical** includes half the optional deaths at the matching rates and 4 s of purposeful repositioning at each of three chapter changes. **Slow** clears everything at 125% of matching rates with the same movement. Round half up to hundredths after testing the floor. No assumed time for affixes, marks or waits.
- **Stress** uses required targets only at the lower rate without movement. At 65% pack time normal routes take 301.67 s. Two deaths before contact cut this to 299.13. **Combined** gives (238 − 2) × 1.95 × 0.60 = 276.12 s. At four early deaths only Dispatch exceeds 300 s. **Growth** keeps combined contacts and cuts combat time another 5%. All six fall short.
- **Live timing** must count combat and purposeful movement outside combat once each. Separate time to first contact, loading, menus, idle time, placement, reclamation, receipts and return. An optional attempt clock starts with the first pack request and includes stalls. Never delay, force travel, inflate health, append fights or penalize a quick clear. Hold short pairings for review.

## Completion and revival

The [v0 contract](ENGINE_CONTRACT.md) supports the layout inputs. Even a second encounter requires [#37](https://github.com/alkimiya-works/celestial-path/issues/37) and [#17](https://github.com/alkimiya-works/celestial-path/issues/17). Screen identities via [#30](https://github.com/alkimiya-works/celestial-path/issues/30) before spawning. Require [#18](https://github.com/alkimiya-works/celestial-path/issues/18) for dependents and capacity, including the pool benchmark before increasing density. Plan one encounter at a time with 6–12 primaries. Measure separate peaks for outstanding requests, living primaries, dependents and bodies. The sustained limits remain unknown.

Recheck placement during setup and after displacement. Track run, attempt, encounter, pack, slot and spawn instance. Before advancing require all slots resolved, the local goal, confirmed deaths or [selective departures](https://github.com/alkimiya-works/celestial-path/issues/29), zero outstanding requests, safe reclamation and placement. Block on unsafe ground or [unresolved targets](https://github.com/alkimiya-works/celestial-path/issues/24). Keep Abort available. The [ordinary ending](https://github.com/alkimiya-works/celestial-path/issues/37#issuecomment-7653644241) settles once per run after the final objective and required departures, with zero boss requests.

**A fall can be recoverable.** If a revival remains, Alustin and White Crow return you to a safe point near the current encounter in the same rift. Their help fades with each revival away from your world. Keep the run, objective progress, defeated enemies, drawn effects and one settlement. No portal exit, new ticket, repeated investment or payout. [#22](https://github.com/alkimiya-works/celestial-path/issues/22) must verify safe placement and continuation. The pinned death stop takes priority over progress in the control. It establishes neither revival support nor final failure on every fall.

On **Run failed** or **Run abandoned**, keep confirmed Star Remnants earned during combat. Only the once-per-clear sealing bonus is lost. Show unresolved earnings separately. Repeated deaths, forced withdrawals, reloads and late callbacks cannot duplicate earnings or settlement. [Currency tracking under #42](https://github.com/alkimiya-works/celestial-path/issues/42) is separate from the single completion request for a vanilla grant. Neither is enabled here.

## Handoff

- **[Rewards #32](https://github.com/alkimiya-works/celestial-path/pull/32)** compares ordinary offers by tier, band, risk, objective and variant. At equal value per clear, Crossroads, Dispatch and Broken Ranks retain respectively 91.73%, 95.82% and 97.09% of typical value per active minute. The historical figures are 92.09%, 95.99% and 97.20%. Compare failures and full cycles toward a [rare upgrade](https://github.com/alkimiya-works/celestial-path/issues/15#issuecomment-7651378848) before proposing a premium.
- **[Sites #34](https://github.com/alkimiya-works/celestial-path/pull/34)** supplies hypotheses only. Try Stone Altar for Purge and Red Mountain for Hunt. Verify every placement, both group counts, member spacing, stationary shortcuts, cues, retreats, safe revival and final departures independently.
- **[Atlas #16](https://github.com/alkimiya-works/celestial-path/issues/16)** shows the Starpath preview before commitment and tracks the run separately. Show fight index, chapter, local and map goals, pending departures and any actual deadline. Separate planned counts, contacts, withdrawals, personal kills, clocks, outcome and confirmed delivery. Under [#35](https://github.com/alkimiya-works/celestial-path/issues/35) explain holds and keep eligible earlier routes available.

## Verification

The [offline checker](../analysis/design/check_tiers.py) compares all six ordered schedules. It checks the original v2 controls separately, including eight provisional [boss candidates](BOSS_CANDIDATES.md#field-queue) subject to [off-arena testing](BOSS_PLAYTEST.md#disposition). Synthetic ordinary cases cover 24 radius/spread pairs at each tier for both content sets. The **1 / 2 / 2 / 3 / 4** legal layouts per tier yield 144 of 1,440 structural cases before site and capability checks. No combination has live approval.

Use `python -IB -X utf8 analysis/design/check_tiers.py` with the three pinned Git objects. For a checkout without those objects, stream the named inputs in order from PowerShell.

```powershell
$refs = '6eabc27280bb4dcf14d84da3d5fba3cb8009ee60', '4c5abd722d171acf8f209a5d62d51f08eee897b0', '318fdf9ca6a411fd0dfc7d21fd33b7a0d96b5717'
$OutputEncoding = [Console]::OutputEncoding = [Text.UTF8Encoding]::new($false)
$refs | ForEach-Object { gh api "repos/alkimiya-works/celestial-path/contents/design/data/objectives.json?ref=$_" -H "Accept: application/vnd.github.raw+json" } | python -IB -X utf8 analysis/design/check_tiers.py -
```

**Internal identifiers only.** Keep `twisted_chronicle`, `withhold_chronicle`, `ink.1`, `fleet_script` and the modifier IDs `folded`, `unfurled`, `tight_binding`, `loose_leaves` stable. Use current display labels. The [original modifier draft](https://github.com/alkimiya-works/celestial-path/blob/a249d5ce7d1e8aaf6b775e04354ae6a02f2a4228/design/data/modifiers.json) and tier fixture differ from these drafts only in modifier names, preview text and historical band labels.

**Display comparison.** The [display snapshot](https://github.com/alkimiya-works/celestial-path/blob/318fdf9ca6a411fd0dfc7d21fd33b7a0d96b5717/design/data/objectives.json) changes four HUD messages, three group cues and the Twisted Alliance title and preview. Its sorted JSON SHA-256 starts with `fa2e858f` (previously `2cd90701`). Check those nine strings and require equality everywhere else. Only the HUD and cue changes affect the hash input, so calculate route hashes from the original v3 baseline. All six hashes and 36 seed 17 selections stay fixed. Re-pin any later #28 revision explicitly and revalidate #32 and #34 against the final tier and modifier digests. Preserve history and withhold stale cards.

**Maintainer only**, after approval, full backup and a dedicated slot per [AGENTS.md](../AGENTS.md#core-engineering-rules), with grants and progression off.

1. Start with the control, then two successive fights. Compare a two-group opening with a three-group follow-up. Turn during placement, test late arrivals, reuse and living abort. Stop on unsafe placement, missing actors, frame stalls, accumulating bodies, crime, hostility leaks or unsafe return.
2. Test an opening chapter (53 or 73 planned) at default, then distance and spread alone before combining. Fix site, loadout, build, draw and schedule. Reverse trial order. Compare Converging exits in `fork` and `ring`, Receding approaches in `shear` and `ring`, courier visibility with **of Close Ranks** in `pair` and `net`, and outer flanks with **of Open Ranks** in `vow` and `oath`. Reject a hit before control, a lost cue or mere extra travel.
3. Compare ordinary, focused, burst and slow runs. Repeat the shortest after upgrades. Record unique exchanges, active time and changed choices by chapter. Reject fatigue, unreadable groups or one opening that solves every formation. Retest each alternate from the start.
4. For a capped build, compare **net Star Remnants per active hour** by tier and risk after entry investment and retries. Include active time on failures and abandoned runs. Count confirmed earnings once and the bonus only on a seal. Track ticket replacement separately. Use scenarios until rates and support exist. Recheck the five-minute floor and whether an upgrade changes the next decision.
