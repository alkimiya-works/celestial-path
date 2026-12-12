# Map tiers and modifiers

At the Great Library, Alustin unfolds a page and the three groups in its illustration draw apart. White Crow points to the loose leaves. Even the fighters within each group have spread out. **Do you cross the open ground to reach a leader, or take a different chronicle?**

Before entry, show the tier, [objective](https://github.com/alkimiya-works/celestial-path/pull/28), boss and cue, rolled lines, layout and reward offer together on the Atlas. Let the player compare and decline. The [tiers](data/tiers.json) and [modifiers](data/modifiers.json) for [#12](https://github.com/alkimiya-works/celestial-path/issues/12) await live tests.

## Five steps

Every tier keeps **3 packs × 4, then one boss** in `RoguelikeField`. This preserves all three rosters within the tested request count. The concurrent ceiling remains unknown. Elite shares count designated leaders among pack slots only. Times cover packs + handoff + boss.

| Tier | Prefix + suffix | Purge / Hunt / Twisted elites | Provisional boss band | Target (s) | Reward band | What changes, cost and warning sign |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 0 + 0 | 0/12 · 3/12 · 0/12 | Opening duel · Sizlek or Walter | 30 + 5 + 30 = 65 | I | Learn a fixed ring and read the second blade or cross the firing lane. Bind roles and show goals. Hold if the player loses the last target. |
| 2 | 1 + 0 | 0/12 · 3/12 · 0/12 | Same duel pool | 35 + 5 + 30 = 70 | II | Pick a gap or a group to rush. Set one radius and retest approach. Watch for hits before a turn or time spent simply running. |
| 3 | 0 + 1 | 0/12 · 3/12 · 0/12 | Reach and pursuit · Bradie Gu, Gregor or Satyros* | 35 + 5 + 35 = 75 | III | Restore the familiar radius to teach spacing. Test one spread and longer attacks. Hold if the leader blends in or a charge leaves the site. |
| 4 | 1 + 1 | 0/12 · 3/12 · 0/12 | Sustained duel · Gregor or Knight of Void* | 40 + 5 + 35 = 80 | IV | Read both cues, then save stamina for the last thrust or recovery. Check pairs together. Watch for one compulsory opening. |
| 5 | 1 + 1 | 0/12 · 3/12 · 0/12 | Air or charge · Priscus or Clockwork White Horn | 40 + 5 + 40 = 85 | V | Commit to an opening under pressure. Later, reach a landing or flank a charge. Retest the extremes and camera. Hold if either response is cut off. |

\* Requires `dlc_01`. Each band keeps a base-game candidate. Resolve the [internal names per tier](data/tiers.json) against the [boss shortlist](BOSS_CANDIDATES.md#field-queue).

**All actors keep native Hp, damage, defence and speed (×1)**. Skip stat calls entirely. Maximum addition is zero and refill is off. AI and size stay native. [PoC 2](../reports/poc2-live-verification-2026-12-12.md#2-stage-results) tested +3,000 maximum `Hp` and a 100% current refill on the bandit control. Its longer bar offered little threat. Arbitrary multipliers remain unverified.

**Pacing estimate.** Two clears took 68.3 and 55.2 s. Round the slower pack time (25.5 / 28.8 s) up to 30, the mean control fight (39.7 / 23.3 s) to the nearest five at 30, and allow five for the remaining 3.1 s. Add five per affix for repositioning and five per harder boss read at T3 and T5. Measure first request to goal, then to boss binding, then to clear. Neither run measured real bosses or selective withdrawal. These targets impose no delay or deadline. A faster Hunt is welcome.

## What rolls

Use the [v0 pack layout](ENGINE_CONTRACT.md#field-properties-and-candidate-eligibility) and [PoC 2 defaults](../source/CelestialPath.ini). Prefixes set `PackRadius` (**R**, initially 12 m), suffixes set `MemberSpread` (**S**, initially 2.5 m) across all packs. Keep `IntervalMs` at 150. Each request uses the player's current frame. Moving or turning can shift later arrivals. No distance between actors is guaranteed.

| Line | Atlas preview | Input in metres | T1 | T2 | T3 | T4 | T5 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Folded | Packs start closer. Pick a gap before they close in. | R | — | 10 | — | 10 | 9 |
| Unfurled | Packs start farther out. Rush one group before the others join it. | R | — | 14 | — | 14 | 15 or 16 |
| of the Tight Binding | Each pack starts bunched up. Circle to expose a target or hit the group together. | S | — | — | 1.5 | 1.5 | 1.5 |
| of the Loose Leaves | Each pack fans out. Watch the outer fighters before you commit to the middle. | S | — | — | 4 | 4 | 4 or 5 |

1. **Screen the encounter.** Check every name against [#30](https://github.com/alkimiya-works/celestial-path/issues/30) before any spawn. Hold unknown types, dependents or cues for [#18](https://github.com/alkimiya-works/celestial-path/issues/18). Benchmark the pool before increasing spawn density. Require a [boss pass](BOSS_PLAYTEST.md#disposition) on the exact build, archives and [walked site](https://github.com/alkimiya-works/celestial-path/issues/14). Verify visibility, lateral escape and room to pursue, land and recover even from likely pack finishes.
2. **Enumerate.** For the chosen objective and boss, meet both quotas exactly. Read `values_by_tier` from T1 to T5. Empty means unavailable. Iterate prefix then suffix in file order, values ascending. A zero quota keeps its baseline. Never stack or clamp. Exclude Unfurled with Tight Binding because extra approach time plus an easy group hit can erase the threat.
3. **Filter.** Require 9 ≤ R ≤ 16, 1.5 ≤ S ≤ 5, R − S ≥ 6 and R + S ≤ 20. The last two screen for crowding and long pursuit against baseline 9.5 and 14.5. These design limits cannot establish actual clearance. Only offer layouts tested for this objective and site with every advertised effect intact.
4. **Draw.** Give each surviving pair weight one. [#16](https://github.com/alkimiya-works/celestial-path/issues/16) supplies a uniform zero-based ticket into this ordered list. Keep the result through entry. Withhold the chronicle on an empty list, invalid ticket or stale plan. Never silently reroll.
5. **Quote the reward.** Pass band, objective, boss, affix IDs and values to [#15](https://github.com/alkimiya-works/celestial-path/issues/15). Propose **higher risk** for the nearest ring (R = 9) or either combined limit (R − S = 6 or R + S = 20), **standard** otherwise. Test whether the extra exposure warrants a premium. #15 sets the offer.

## Play the draw

Assume all needed trials pass for these examples.

- **IV · Folded Chronicle of the Loose Leaves · Hunt · Gregor.** Legal pairs in order are (10, 1.5), (10, 4), (14, 4). Ticket 1 gives the close, fanned opening, **IV higher risk**. Slip past an outer escort and take the exposed dagger leader. At 1/3 only that leader's surviving escorts leave. Repeat for the other two. At 3/3 wait for departures, then evade Gregor's thrust sequence and answer the last thrust.
- **V · Unfurled Chronicle of the Loose Leaves · Twisted Chronicle · Clockwork White Horn.** Pairs are (9, 1.5), (15, 4), (15, 5), (16, 4). Ticket 2 gives long crossings and wide flanks, **V higher risk** against ticket 1's **V standard**. Track the outside bandits to spare soldiers. At 3/6 on each side keep fighting. At six bandits withdraw the remaining soldiers. After they leave, step across the charge when the horns drop.
- **Reject (9, 5).** The inner check gives 4, two below the floor. At (9, 1.5) a close group should still leave an exit around its edge. At (16, 5) the outer check reaches 21. Test (16, 4) for pursuit and (15, 5) for blind flanks. Remove any pair that strands a target or denies a response.

**Fixed goals.** Layout leaves every slot intact. Purge needs 12/12 across 3/3 packs. Hunt keeps one leader and three original escorts per pack. Only Twisted turns soldiers hostile, two alongside two bandits per pack. Six deaths on either side break the pact. Require all bindings and every member dead or confirmed withdrawn before one boss ([#17](https://github.com/alkimiya-works/celestial-path/issues/17), [#29](https://github.com/alkimiya-works/celestial-path/issues/29)).

Keep [confirmed death credit](https://github.com/alkimiya-works/celestial-path/issues/13#issuecomment-7647002535) once per active target regardless of killer, personal kills separate. Disappearance and cleanup earn nothing. Preserve the objective stop order and [#22](https://github.com/alkimiya-works/celestial-path/issues/22) failure rules. Only a committed boss clear requests one reward from [#19](https://github.com/alkimiya-works/celestial-path/issues/19).

## Verification

Run the [offline checker](../analysis/design/check_tiers.py) from the repository root with [#28](https://github.com/alkimiya-works/celestial-path/pull/28) available locally. Once `design/data/objectives.json` lands, run `python -IB -X utf8 analysis/design/check_tiers.py` directly.

```powershell
git show cb4edd65f667b081f565408ea9e7e087b16333ea:design/data/objectives.json | python -IB -X utf8 analysis/design/check_tiers.py -
```

**Offline result.** Of 18 layout tuples, 1 / 2 / 2 / 3 / 4 survive by tier. Three fail the pair rule, two the inner limit and one the outer limit. Across three objectives and compatible candidate names that gives 63 base and 78 DLC cases before live screening.

**Maintainer only.** After approval, a full save backup and a dedicated slot per [AGENTS.md](../AGENTS.md#core-engineering-rules), start with Hunt at (10, 4). Compare with (12, 2.5), (10, 2.5) and (12, 4) to isolate each effect. Repeat in reverse order. Fix site, build, content, loadout, objective and passed boss. Log requests with grants and progression disabled. Repeat on each proposed layout and objective before admission.

- Predict the first move from the card. Record applied settings, first hostile action, first hit, chosen target and escape. Require the cue and a usable response in both attempts, one stationary start and one turning start. Hold on clipping, a hit before control, or a change that only adds travel time.
- Record all three times and counters, withdrawals and reward requests. Review repeated overruns above target by ten seconds or more for searching and stalls. Require one matching band request per clear and zero on abort. Ask which card the tester would replay for the displayed offer and why. If risk buys no meaningful choice, remove the value and retest. Stop on unsafe cleanup, crime or leakage into `MainField`.
