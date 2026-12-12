# Map tiers and modifiers

At the Great Library, Alustin folds the page. The force drawn in the margin now stands close enough to cut off your retreat. White Crow points to the loose leaves. If you rush the first leader, where will you turn when the couriers arrive?

> **IV · Folded Chronicle of the Loose Leaves · Hunt · Normal**<br>
> 28 fights in four chapters · 300 planned enemies · One final boss<br>
> Defeat 67 dagger leaders and 171 bola couriers. Spare up to 62 escorts.<br>
> Close, wide groups throughout · Radius 10 m · Spread 4 m<br>
> Leave a gap, then watch for couriers on the flank. Save stamina for Gregor's last thrust.<br>
> Band IV · Higher risk · Reward under review · **Unavailable**

This sample card is a proposal for the Atlas. **All runs are on hold.** The [maintainer](https://github.com/alkimiya-works/celestial-path/issues/13#issuecomment-7651095768) wants at least **300 active seconds** and a minimum scale of 50–100 enemies. Screen every regular offer for **100–300 enemies actually faced**, even on an efficient route. A fast victory still earns full credit.

## Six schedules at every tier

Use [objective schema v2](https://github.com/alkimiya-works/celestial-path/blob/6eabc27280bb4dcf14d84da3d5fba3cb8009ee60/design/data/objectives.json) from [pending PR #28](https://github.com/alkimiya-works/celestial-path/pull/28). In [tiers.json](data/tiers.json) join each `routes` row by `id` and `variant`. `normal` selects `objectives[]` and `encounters`. Each named alternate selects its entire `alternates.routes[]` schedule with `alternates.encounters` added to the recipe lookup. Expand chapters, fights, packs and slots in order. Every repeat creates fresh identities. Never splice schedules. The control fights are diagnostic.

Shape counts give **fights** by packs × members. Elite shares count dagger leaders over **all planned primary slots**, including optional opponents and excluding the boss. Minimum deaths count required work. The last column projects fast / typical contacts.

| Schedule | Fights | 2×3 / 2×4 / 3×3 / 3×4 | Packs | Elites | Roles across the route | Min deaths | Max withdrawals | Faced |
| --- | ---: | ---: | ---: | ---: | --- | ---: | ---: | ---: |
| Purge | 23 | 2 / 2 / 6 / 13 | 65 | 0/238 | 238 bandits | 238 | 0 | 238 / 238 |
| Crossroads | 26 | 3 / 4 / 6 / 13 | 71 | 0/260 | 260 bandits | 260 | 0 | 260 / 260 |
| Hunt | 28 | 0 / 6 / 4 / 18 | 78 | 67/300 | 67 leaders, 171 couriers, 62 escorts | 238 | 62 | 238 / 269 |
| Dispatch | 28 | 0 / 6 / 4 / 18 | 78 | 70/300 | 70 leaders, 192 couriers, 38 escorts | 262 | 38 | 262 / 281 |
| Twisted Chronicle | 28 | 1 / 6 / 2 / 19 | 77 | 0/300 | 176 bandits, 62 soldiers, 62 raiders | 238 | 62 | 238 / 269 |
| Broken Ranks | 28 | 1 / 6 / 2 / 19 | 77 | 0/300 | 220 bandits, 40 soldiers, 40 raiders | 260 | 40 | 260 / 280 |

- **Purge** closes every pocket. Crossroads inserts a `fork`, `shear` and `fork` across the last three chapters. Check whether each changes which flank the player clears first.
- **Hunt** keeps couriers active after their leader falls. Only that leader's living escorts leave. Dispatch trades escorts for exposed targets. In `trio` there are no escorts to dismiss. In the final `court` three leaders can dismiss nine. Hide the courier counter there.
- **Twisted Chronicle** alternates ordinary sweeps with 12 pacts. Broken Ranks keeps eight, two per chapter. Each pact needs all four or six of either side, then confirmed departure of survivors. A split tally cannot close it. Reset the choice per pact. Only pact soldiers turn hostile and only within that encounter.

Count each primary once on its first evidenced live exchange. A fighter who engages before withdrawal counts. An unseen departure, request, binding, attachment or death alone gives no contact. [Confirmed target deaths](https://github.com/alkimiya-works/celestial-path/issues/13#issuecomment-7647002535) count once regardless of killer. Record personal kills only on confirmed player attribution. A fall before contact can advance the goal with neither a contact nor a personal kill.

## What changes across four chapters

Each tier uses the six rows above unchanged to isolate the effect of **distance, formation and boss patterns**. The opening teaches the card. Pressure adds a flank. The turn asks whether the first tactic still works. The final approach leaves the player choosing where to meet one boss. These are decisions to test on the ground, with no forced movement.

| Tier / reward band | Prefix + suffix | Opening | Pressure | Turn | Final approach and provisional boss band |
| --- | --- | --- | --- | --- | --- |
| I | 0 + 0 | Pick one of two groups on the familiar ring. | Turn to find the third group as it arrives. | Try the opposite flank first. | Keep the last target visible. In the opening duel read Sizlek's second blade or cross Walter's firing lane. |
| II | 1 + 0 | Take a gap early on Folded or rush a flank on Unfurled. | Decide how far to chase before turning back. | Test staying put against intercepting a fresh side. | Finish with an exit for the same duel pool. Check whether distance changed commitment. |
| III | 0 + 1 | Circle a cluster or pick off an outer fighter at default radius. | Hold sight of the late group through the first. | Switch from sweeping a pocket to picking a target. | Find a lateral lane for Bradie Gu or keep room to answer Gregor or Satyros* at reach. |
| IV | 1 + 1 | Read both lines before diving through a gap. | Keep an escape while reaching a priority group. | Trade a quick hit for a clearer angle on the next pocket. | Preserve stamina through Gregor's thrusts or wait for Knight of Void* to recover. |
| V | 1 + 1 | Choose a side immediately in a close cluster or isolate a distant flank. | Keep the late arrivals in frame as the first group turns. | Break off a pursuit before losing sight of the next threat. | Leave room to reach Priscus on landing or flank Clockwork White Horn after a charge. |

\* Requires `dlc_01`. Each band retains a base candidate in `RoguelikeField`. Resolve the [exact names per tier](data/tiers.json) against the [shortlist](BOSS_CANDIDATES.md#field-queue). Require the [off-arena pass](BOSS_PLAYTEST.md#disposition) for this content, boss and site. Hold a charge without turning room or a flight without a reachable landing.

All actors keep native **Hp, damage, defence and speed ×1** at every tier. Maximum addition is zero and refill is off. Skip stat calls and leave AI and size unchanged. [PoC 2](../reports/poc2-live-verification-2026-12-12.md#2-stage-results) showed a +3,000 maximum `Hp` addition and current refill on a control that felt harmless. Percentage scaling and the other stats remain unverified.

## Roll once before entry

[Prefixes](data/modifiers.json) set `PackRadius` (R) and suffixes set `MemberSpread` (S) throughout the route. A vacant slot uses the [default](../source/CelestialPath.ini) of R = 12 m or S = 2.5 m. Keep 150 ms between requests as the proposed input. Each request uses the player's current frame. Movement during binding may separate a cluster or bring outside fighters together. Treat metres as settings, never measured clearance.

| Line | Atlas preview | Input | I | II | III | IV | V |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Folded | Packs start closer. Keep an exit as the last group arrives. | R | — | 10 | — | 10 | 9 |
| Unfurled | Packs start farther out. Rush one flank before the others join it. | R | — | 14 | — | 14 | 15 or 16 |
| of the Tight Binding | Each pack starts bunched up. Circle to pick a target or strike the cluster. | S | — | — | 1.5 | 1.5 | 1.5 |
| of the Loose Leaves | Each pack fans out. Watch the edges when you turn on the next group. | S | — | — | 4 | 4 | 4 or 5 |

1. For a selected **site, build, content, tier, objective, variant and boss**, enumerate [schema v2](data/modifiers.json) in prefix then suffix order. Read `values_by_tier` from I to V. Empty means unavailable. Meet both quotas exactly. Never stack, duplicate or clamp. Exclude Unfurled with Tight Binding because a long approach plus a cluster can make the opening trivial.
2. Require 9 ≤ R ≤ 16, 1.5 ≤ S ≤ 5, R − S ≥ 6 and R + S ≤ 20. These bounds screen for crowding and long pursuit. Reject (9, 5) at 4 and (16, 5) at 21. Keep risk `higher` for R = 9, R − S = 6 or R + S = 20, `standard` otherwise. Test the proposed premium for each pair.
3. Before drawing, retain only **whole schedules** approved for that pair, site, exact entry and boss, including the gates below and an eligible reward. Each alternate needs its own evidence even at I. Sort remaining unique pairs by numeric (R, S) ascending. Give each weight one. Use a uniform zero-based ticket. Withhold on an empty list or invalid ticket.
4. Lock the resolved plan. At load and again on Enter, [#36](https://github.com/alkimiya-works/celestial-path/issues/36) must compare build and archives, site and transform, approvals, objective and variant, ordered roster and rules, tier, boss, affix IDs and values, risk, and the exact offer. A ticket alone cannot identify a run. Reject missing, changed or unverified plans before travel or spending. Explain the reason and preserve history. Never silently substitute or reroll.

**Same normal Hunt, I versus IV.** Assume all relevant tests passed. At I the sole ticket gives (12, 2.5), band I standard. Try rushing the guarded leader in `pair`, then tracking the four couriers in `relay`. At IV the ordered list is (10, 1.5), (10, 4), (14, 4). Ticket 1 yields the card above. Leave room for the scattered couriers before taking that leader. In `column` turn toward the guarded leader to open a flank. In `court` wait for all escort departures before Gregor. Both routes require 238 targets. If (10, 4) loses approval, ticket 1 would now mean (14, 4). Refuse the old card.

**V · Unfurled Chronicle of the Loose Leaves · Crossroads.** From (9, 1.5), (15, 4), (15, 5), (16, 4), ticket 2 means (15, 5), band V higher. Compare ticket 1's standard offer. Finish the extra `fork` facing open ground before committing to the final `cross`. Reach Priscus's landing after the last of 260 bandits. Neither example grants anything until a committed boss clear.

## Time and exposure

[PoC 2 control intervals](../reports/poc2-live-verification-2026-12-12.md#2-stage-results) give (25.5 − 2.1) / 12 = 1.95 s per standard death and (28.8 − 3.53) / 12 truncated to 2.10 s per mixed death. Binding is removed conservatively. Two clears of 68.3 and 55.2 s with control bosses lasting 39.7 and 23.3 s cannot establish real boss times. Use [the same projections](https://github.com/alkimiya-works/celestial-path/blob/6eabc27280bb4dcf14d84da3d5fba3cb8009ee60/design/OBJECTIVES.md#timing-model) for I–V until measured. Neither affixes nor boss bands earn assumed seconds.

| Schedule | Fast s | Typical s | Slow s | Combined stress s | Four early deaths s |
| --- | ---: | ---: | ---: | ---: | ---: |
| Purge | 356.08 | 499.40 | 631.83 | 276.12 | 273.78 |
| Crossroads | 388.25 | 542.30 | 685.45 | 301.86 | 299.52 |
| Hunt | 356.08 | 559.85 | 782.95 | 276.12 | 273.78 |
| Dispatch | 391.18 | 583.25 | 782.95 | 304.20 | 301.86 |
| Twisted Chronicle | 356.08 | 573.80 | 806.20 | 276.12 | 273.78 |
| Broken Ranks | 388.25 | 590.30 | 797.95 | 301.86 | 299.52 |

- **Fast** assumes only required targets engage and die. Use 75% of the lower rate for all packs, no traversal credit and one 8 s boss. **Typical** assumes half the optional enemies also engage and die. Use the matching rates, 4 s of purposeful repositioning at each of three chapter changes and one 23.3 s boss. **Slow** clears everything at 125% of matching rates with the same movement and one 39.7 s boss. Round half up to hundredths after testing the floor.
- **Stress** uses the lower rate, required targets only, no movement and an immediate boss fall unless specified. At 65% pack time normal routes take 301.67 s. Two deaths before contact cut this to 299.13. At 60% even an 8 s boss gives 286.46. Combined stress gives (238 − 2) × 1.95 × 0.60 = 276.12 s. The last column loses two more exchanges. Only Dispatch stays above 300 there. No schedule guarantees the floor.
- **Live** measures pack combat, purposeful movement outside combat and boss combat once each. Separate time to first contact, loading, menus, idle time, placement, slot reclamation, receipts and return. A configured attempt clock runs from first pack request through the boss including stalls. [#22](https://github.com/alkimiya-works/celestial-path/issues/22) owns timeout and retries. Never delay, force travel, inflate health, append fights or penalize a quick clear. Withhold a short pairing and separately test another complete pairing before offering it.

## Admission and handoff

**Engine cost.** The [v0 contract](ENGINE_CONTRACT.md) supports the layout inputs. Even a second encounter requires [#37](https://github.com/alkimiya-works/celestial-path/issues/37) and [#17](https://github.com/alkimiya-works/celestial-path/issues/17). Screen identities via [#30](https://github.com/alkimiya-works/celestial-path/issues/30) before spawning. Require [#18](https://github.com/alkimiya-works/celestial-path/issues/18) for cues, dependents and capacity, including the pool benchmark before increasing density. Plan one encounter at a time with 6–12 primaries. A clean route requests 238, 260 or 300 primaries, then one boss. Measure separate peaks for outstanding requests, living primaries, dependents and bodies. Reject plans beyond measured limits. Actual bounds remain unknown.

Recheck placement during binding and after displacement. Track run, attempt, encounter, pack, slot and spawn instance. Require all bindings, local goal, confirmed deaths or [selective departures](https://github.com/alkimiya-works/celestial-path/issues/29), zero outstanding requests, safe reclamation and placement before advancing. Reject stale callbacks. Never reuse an outstanding slot. Block on unsafe ground or unresolved targets, keep Abort available and require [#24 recovery](https://github.com/alkimiya-works/celestial-path/issues/24) and safe return. Preserve stop priority before same-update progress. Only the last settlement allows one boss. Only its confirmed terminal death requests one reward per cleared run. No interim, failed or duplicate payment, including on retry, reload or late receipt.

- **[Rewards #32](https://github.com/alkimiya-works/celestial-path/pull/32)** keeps `tier / reward_band / risk / id`. Add `variant` to approval and timing. Replace `target_s` and handoff budgets with `routes[].active_s` including the boss once. For an equal offer, Crossroads, Dispatch and Broken Ranks retain respectively 92.09%, 95.99% and 97.20% of typical value per active minute. Compare fast clears, failures and full cycle time toward a [rare upgrade](https://github.com/alkimiya-works/celestial-path/issues/15#issuecomment-7651378848) before quoting a destination or premium. No item or amount promised here.
- **[Sites #34](https://github.com/alkimiya-works/celestial-path/pull/34)** supplies hypotheses only. Try Stone Altar for Purge and Red Mountain for Hunt. Replace fixed pack assumptions with every ordered placement, both group counts, changed party sizes, stationary shortcuts, approach choices, retreats and final boss clearance. Verify each schedule independently.
- **[Atlas #16](https://github.com/alkimiya-works/celestial-path/issues/16)** lets the player compare or decline a complete card. Show chapter, fight index, local and map goals, pending departures, next rule and any actual deadline without reopening the Atlas. Record planned counts, contacts, withdrawals, personal kills, clocks, outcome and confirmed delivery separately. Under [#35](https://github.com/alkimiya-works/celestial-path/issues/35), losing a site, a reward family or withdrawal support may leave no route. Explain the hold and keep eligible earlier clears replayable.

## Verification

The [checker](../analysis/design/check_tiers.py) models both archive configurations, every schedule, eight bosses and all 24 radius/spread pairs at each tier. With synthetic approvals, 126 base and 156 DLC cases qualify and 11,238 fail. It tests 792 subsets of approved layouts including empty lists. This establishes no live eligibility.

Run `python -IB -X utf8 analysis/design/check_tiers.py`. It reads local objectives once merged, otherwise the pinned Git object below. To use that exact input, run the first command. If the object is missing, the second streams the draft from GitHub into the same offline checker.

```powershell
git show 6eabc27280bb4dcf14d84da3d5fba3cb8009ee60:design/data/objectives.json | python -IB -X utf8 analysis/design/check_tiers.py -
gh api 'repos/alkimiya-works/celestial-path/contents/design/data/objectives.json?ref=6eabc27280bb4dcf14d84da3d5fba3cb8009ee60' -H "Accept: application/vnd.github.raw+json" | python -IB -X utf8 analysis/design/check_tiers.py -
```

**Maintainer only**, after approval, full backup and a dedicated slot per [AGENTS.md](../AGENTS.md#core-engineering-rules), with grants and progression off.

1. Start with the control, then two successive fights. Compare a two-group opening with a three-group follow-up. Turn during binding, test late arrivals, reuse and living abort. Stop on unsafe placement, missing actors, frame stalls, accumulating bodies, crime, hostility leaks or unsafe return.
2. Run one opening chapter (53 or 73 planned), first at default, then distance and spread alone before combining. Fix site, loadout, build, boss and schedule. Reverse trial order. Track first hit, target and escape. On the way to full runs, compare Folded exits in `fork` and `ring`. Compare an Unfurled rush in `shear` with one in `ring`. Test Tight Binding on `pair` and `net` for visible couriers. Test Loose Leaves on `vow` and `oath` for a readable outer flank. Reject a hit before control, a lost cue or mere extra travel.
3. Test each full schedule at ordinary, focused, burst and slow pace. Repeat the shortest run. Record unique exchanges, disjoint times and changed choices by chapter. Check both lines still matter in the final approach. Reject a supported route below the floor, outside the preferred exposure range, or with unreadable late groups. Hold if one opening solves every formation or fatigue makes the tester abandon the slow sweep. Ask which risk the displayed upgrade offer would justify repeating. Retest any alternate from the start with the same conditions.
