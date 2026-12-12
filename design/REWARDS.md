# What a full map pays

After Umbra, choose which lost page Alustin should restore. An account of Priscus can supply the last scale for a refinement. Another leads to a socket upgrade. The [owner's brief](https://github.com/alkimiya-works/celestial-path/issues/15#issuecomment-7651378848) calls for a reason to return even after missing the rare result. [Mapping inspiration](https://www.pathofexile.com/siege) informs the choice of destination and boss. The Great Library offers one known pursuit per chronicle.

**Everything is on hold.** The [schema v3 draft](data/rewards.json) has an empty live allowlist. Test **materials** first with #19 and #33. **Socket** offers require an additional equipment review. [Archive evidence, exact names, restrictions and options for finished builds](REWARD_RESEARCH.md) explain why. No cheap replacement, partial pool or automatic fallback to another family. Chronicle acquisition remains open in #16.

## Choose before entry

The planner binds one approved site, objective, boss, edition and layout. Each edition is a separate proposed chronicle. Only its named family can roll. These are design associations, independent of native drops. Each row reads **Purge / Hunt / Twisted Chronicle**. See [boss names and cues](BOSS_CANDIDATES.md) and exact `boss_cards` in the draft.

| Final boss | Material edition | Socket edition |
| --- | --- | --- |
| Sizlek, Bradie Gu or Priscus | Scale / Scale / Component | Destruction / Fortification / Insight |
| Walter Lanford, Gregor or Clockwork White Horn | Component / Component / Component | Fortification / Insight / Destruction |
| Satyros or Knight of Void, DLC only | Scale / Component / Scale | Insight / Destruction / Fortification |

Each material roll chooses **×1 / ×2 / ×3** of Aeserion's Scale or Electrical Component. A socket roll chooses **I / II / III** of the displayed Abyss Gear family, always ×1. Rank II replaces two rank I inputs. Rank III replaces four. The boss supplies the whole stack, including the guaranteed first unit. The [tier rules](https://github.com/alkimiya-works/celestial-path/blob/a249d5ce7d1e8aaf6b775e04354ae6a02f2a4228/design/TIERS.md#roll-once-before-entry) contribute the band and layout risk. Percentages below are final, in regular / double / rare order.

| Band | Purge | Hunt | Twisted Chronicle |
| --- | --- | --- | --- |
| I standard | 93/6/1 | 88/10/2 | 86/12/2 |
| II standard | 86/12/2 | 81/16/3 | 79/18/3 |
| III standard | 79/18/3 | 74/22/4 | 72/24/4 |
| IV standard | 72/24/4 | 67/28/5 | 65/30/5 |
| IV higher | 64/29/7 | 59/33/8 | 57/35/8 |
| V standard | 65/30/5 | 60/34/6 | 58/36/6 |
| V higher | 57/35/8 | 52/39/9 | 50/41/9 |

Higher moves eight points out of regular, five into double and three into rare, once. Use IV (10, 4) and V (9, 1.5), (15, 5), (16, 4) in radius/spread metres. These meet radius 9, difference 6 or sum 20. Other legal pairs are standard. No stacking by affix, actor, encounter, survivor or chapter. Longer Hunt and Twisted routes get modestly better odds. Retest if rushing reverses that trade.

### A page from the Atlas

Assume the [site trial](https://github.com/alkimiya-works/celestial-path/blob/f7991a365ed2220210b16bd448231e27fded1176/design/TILESETS.md), full route and all outcomes later pass independently. With all four V layouts approved, zero-based layout draw 2 selects (15, 5). A player with normal access, a +9 Visione and an Abyss Artifact could choose the material edition here and refine after one successful delivery. A player building attack sockets could instead select this separately approved page.

> **The Last Landing · V Purge · Priscus the Ancient**
>
> Unfurled · of the Loose Leaves · 15 m / 5 m · Higher risk
>
> Sweep 23 encounters across four chapters, 238 required bandits. Defeat Priscus after the last pocket. About 8 min 19 s of active play in the model.
>
> **Automatic · One Destruction Abyss Gear on clear**
>
> I 57% · II 35% · III 8% (standard 65% / 30% / 5%). No clear reward on failure.

Draw a uniform integer 0–99 once on committed clear. Here 0–56 gives I, 57–91 gives II and 92–99 gives III. A 74 gives II. Suppose the player kills 238 bandits, Priscus falls to his death and the player already owns one loose II. Only on attributable confirmation show

> **Rift sealed · Priscus defeated · Your kills 238**
>
> Destruction II ×1 added (1 → 2). Two II can make one III at the witch.

No automatic crafting. The same layout on a separately approved material page would quote 57% ×1, 35% ×2 and 8% ×3 scales. A 92 gives **Aeserion's Scale ×3 added (0 → 3)** after verification. For boots, target Gregor at **The Wrong Standard**, IV higher Hunt. A 59 gives two components. A regular repeat supplies the third. No intermediate payout on any of the 28 encounters.

## One clear, one request

- **Before travel.** Freeze edition, exact ordered names, counts, odds, layout, route variant, boss, delivery mode and content revision with the resolved plan. [#36](https://github.com/alkimiya-works/celestial-path/issues/36) compares it on load and again at entry including roster, site, DLC, recipe access and every required approval. Invalidate older drafts, missing values, changed odds, revoked rows or a remapped layout. Show the reason before entry or spending, preserve history, never silently reroll. Never expose the payout draw in previews.
- **Preserve choice.** Both II Twisted site trials depend on components for the material edition. For [#35](https://github.com/alkimiya-works/celestial-path/issues/35), disable that family and then selective withdrawal independently. Test II Purge with Sizlek for scales as a separate candidate. Neither an alternative site nor an edition inherits approval. Keep prior eligible maps replayable and explain any blocked tier.
- **During play.** Follow [full objectives](https://github.com/alkimiya-works/celestial-path/blob/6eabc27280bb4dcf14d84da3d5fba3cb8009ee60/design/OBJECTIVES.md) and [#37](https://github.com/alkimiya-works/celestial-path/issues/37). Settle every encounter and outstanding request. A confirmed terminal death of an active target or boss counts once regardless of killer. A fall counts, disappearance and withdrawal do not. Keep personal kills separate. Abort, player death, timeout and boundary failure win ties in that order. No reward on stops or failure. Ignore stale events after any authorized new attempt.
- **At the final boss only.** Commit the first confirmed active boss death once. Seal the run's dispatch before calling out, including run and attempt identity, item, count and draw. A return, callback, retry, load, crash or restored backup never reopens it. Never pay from history. Keep [#20 Atlas state](https://github.com/alkimiya-works/celestial-path/issues/20) external and report storage faults separately.
- **Receipt.** [#33](https://github.com/alkimiya-works/celestial-path/issues/33) needs an exact attributable delta. A profile clear, API success or unrelated pickup proves nothing. Final refusal with zero change gives **No delivery · Inventory full** if confirmed full. Partial, delayed or contradictory evidence gives **Delivery unconfirmed · Check inventory**. Show only proven amounts. Late proof may correct the receipt. Neither outcome permits another grant.
- **Ground pickup.** Only when selected before entry in lootable `RoguelikeField` and independently validated for the entire family. Make one drop in place of the inventory call. Confirm appearance before prompting pickup, allow collection before return and confirm receipt separately. Never drop in `BossRushField` or after a grant attempt.

## Time to an upgrade

Use [#28's schedules](https://github.com/alkimiya-works/celestial-path/blob/6eabc27280bb4dcf14d84da3d5fba3cb8009ee60/design/OBJECTIVES.md#alternate-schedules) across all bands. #31 supplies risk and bosses and cross-checks the route summaries. #34 supplies candidate settings only. [PoC 2](../reports/poc2-live-verification-2026-12-12.md#2-stage-results) measured single encounters and a ground drop. All map times below are **projections**, excluding setup, loading, idle time, shopping and crafting.

| Route | Primaries / minimum deaths | Fast / typical / slow active s | Separate pre-entry alternate | Alternate typical s | Combined stress s, original → alternate |
| --- | --- | --- | --- | ---: | --- |
| Purge | 238 / 238 | 356.08 / 499.40 / 631.83 | Crossroads | 542.30 | 276.12 → 301.86 |
| Hunt | 300 / 238 | 356.08 / 559.85 / 782.95 | Dispatch | 583.25 | 276.12 → 304.20 |
| Twisted | 300 / 238 | 356.08 / 573.80 / 806.20 | Broken Ranks | 590.30 | 276.12 → 301.86 |

Fast Hunt still needs 67 leaders and 171 couriers. Up to 62 escorts can leave. Twisted requires 176 ordinary bandits plus one full side per pact, leaving up to 62 survivors. Typical removes half the optional actors by death. Track distinct live contacts separately. With 40% shorter pack fights, two pre-contact deaths and a boss fall, all originals miss 300 seconds. Honor the clear and withhold repeatably short routes. Test alternates independently at 260 / 262 / 260 required deaths. No added fights after entry, enforced wait or extra payment.

Use [route durations](https://github.com/alkimiya-works/celestial-path/blob/a249d5ce7d1e8aaf6b775e04354ae6a02f2a4228/design/data/tiers.json) by objective ID and exact variant. They already include the boss. The same V higher offer yields these rank-I equivalents per typical active hour when switching from normal to its separately approved alternate.

| Route | Added time per clear | Normal → alternate |
| --- | ---: | ---: |
| Purge · Crossroads | 42.90 s | 11.46 → 10.56 |
| Hunt · Dispatch | 23.40 s | 10.67 → 10.25 |
| Twisted · Broken Ranks | 16.50 s | 10.54 → 10.25 |

Assume successful delivery each time, repeated access to the same family, no starting stock and all other requirements met. **Parts** gives mean clears for three components. **III** gives mean clears to own or make one rank III. Last column is mean active minutes for III. A direct rare still matters when the player wants to keep lower ranks.

| Route | No rare in 10 | Parts | III | III median/p90 clears | Fast / typical / slow / alternate typical min |
| --- | ---: | ---: | ---: | --- | --- |
| I standard Purge | 90.4% | 2.85 | 3.77 | 4/4 | 22.38/31.39/39.71/34.08 |
| I standard Hunt | 81.7% | 2.75 | 3.61 | 4/4 | 21.44/33.70/47.13/35.11 |
| I standard Twisted | 81.7% | 2.72 | 3.56 | 4/4 | 21.14/34.07/47.86/35.04 |
| V higher Purge | 43.4% | 2.24 | 2.83 | 3/4 | 16.79/23.55/29.79/25.57 |
| V higher Hunt | 38.9% | 2.18 | 2.73 | 3/4 | 16.18/25.44/35.58/26.50 |
| V higher Twisted | 38.9% | 2.16 | 2.69 | 3/4 | 15.99/25.77/36.21/26.51 |

The [model](../analysis/design/check_rewards.py) enumerates 100 draws per card. It propagates exact probabilities until three parts or four rank-I equivalents, using gains 1/2/3 or 1/2/4. Keep surplus. Every repeat helps even without a rare. The probability of no direct rare after n clears is (1 − rare chance)ⁿ. At 8%, median and p90 for the first direct rare are 9 and 28 clears. Four regular drops already cover III. This uses vanilla inventory with no new counter or pity grant.

### Pressure tests

- **Choose a destination.** Ten typical I Purges at The First Gap project 10.9 Destruction I equivalents in 83.23 min. The Last Landing at V higher projects 15.9 in the same time. This saves 7.84 min on average to the first III. A fast I route can still beat typical V. The latter displaces up to 15.9 Cells, 15.9 gems and 15.9 group ingredients on average if the player would craft all those equivalents from scratch. The material version at V would issue **15.1 reusable scales** in ten clears, potentially exhausting demand. Compare existing stocks and expeditions before enabling it.
- **Price the risk.** V Purge standard gives 1.45 equivalents, higher 1.59. Over 9.7% extra time erases the rate gain. For just the first III the break-even is 7.4% (3.037 versus 2.829 mean clears). One higher win plus a 300 s failure gives 1.59 in 799.4 s, below standard's 1.45 in 499.4 s. Count all elapsed time and only confirmed wins. No assumed success rate. A repeatable V higher Twisted shortcut at 356.08 s could supply 16.98 equivalents/hour against 11.46 for typical V higher Purge.
- **Look beyond the grant.** Inventory every kept native drop, resale, cost, skill gain, recipe and rare source per session. Even one incidental component per 100 defeated primaries as a sensitivity case adds 2.38 expected units on a minimum route, more than the entire final grant. Hold if farming partial runs, rerolling via restore, fusion, resale or extraction produces an unchecked loop. Never deduct incidental drops from a frozen quote.

## First test for the maintainer

1. **Engineering controls only.** [#19](https://github.com/alkimiya-works/celestial-path/issues/19#issuecomment-7647695839) and #33 use isolated `grant_fixtures` in the short harness in `RoguelikeField`. Exclude these from the planner. At a fixed 45% threshold, draw 45 requests `Spider_Poison` ×1 (7 → 8). On a fresh run draw 44 requests ×2 (7 → 9). Check one request per committed clear. Never read those odds from a player card.
2. **Only after approval**, back up the whole save folder, isolate cloud sync, use a clean dedicated slot. Log build, DLC, natural comparison stacks, slots, knowledge, quests, hires, campaign and profile before entry. Check empty and existing stacks, full bag, 98/99 with two requested and no spare slot, unrelated pickup, partial, delayed and repeated results. Verify denied versus unknown receipts. Separately preselect ground mode for ×1. Require correct count and behavior on return, save in `MainField`, reload, close, uninstall and reload. Stop on unexpected change, missing proof, unsafe return, duplicate or load fault. Preserve logs and restore backup.
3. **Test candidates separately.** Demand [item-specific evidence](REWARD_RESEARCH.md) for each name and count, including 49/50 pressure and the same persistence sequence. With grants disabled, stage the reference encounter, two encounters, 50–100 primaries, then full schedules. Test falls, stale previews, abort mid-route, death at boss, departure and late callbacks. Compare live contacts and meaningful play to the floor. Run two sets of ten attempts per tested route and matching vanilla circuits, including dispatch time, losses and return. Hold if either campaign access changes or costs disappear. Reduce premium or retire the card if both sets beat dedicated acquisition or a shortcut wins by over 20%. If the minimum dominates, withhold the family. Require a second comparison after reaching the build cap. If players no longer use duplicates, prefer a different pursuit to raising quantities.
4. **Cost.** [#17](https://github.com/alkimiya-works/celestial-path/issues/17) needs a frozen lookup and a bounded draw. The larger work is item and prerequisite admission, #37 sequencing, #36 revalidation and #19/#33 delivery. Require dated live evidence for all of them.

## Reproduce

Use Python 3.14 from the repository root with the [existing CDMW setup](BOSS_CANDIDATES.md#reproduce-the-survey). Set `CRIMSON_DESERT_EXE` for archive location only. Load the pending inputs once without checking them out. The checker reads pinned Git objects offline. With `--stdin` it accepts four compact JSON lines in objectives, tilesets, tiers, modifiers order instead.

```powershell
git fetch origin refs/pull/28/head refs/pull/31/head refs/pull/34/head
python -IB -X utf8 analysis/design/check_rewards.py
python -IB -u -X utf8 analysis/design/survey_rewards.py
```

Offline on 2026-12-12, Python 3.14.10 and CDMW 0.12.0-alpha.8 checked both copies, six schedules, 126 base and 156 DLC route/layout/boss cases per edition, 21 distributions, 56,400 draws across the two editions, invalid plans and simulated receipts. The timing alternatives reuse the distributions. No live verification.
