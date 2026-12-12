# Rewards for sealing a rift

**Design direction · 2026-12-13.** The battle with Umbra left fractures across Pywel and the Abyss. At the Great Library of the Abyss or the Garden of Trials, Alustin and White Crow ask you to seal a **Wound of the Firmament** before it spreads. The Celestial Astrolabe opens the Celestial Atlas. Choose a node for the location, open a Starpath and enter the rift. Fight through the marked groups and seal the Wound. The **Star Remnants** you recover are what remains of that very rift.

Keep ordinary drops. The owner chose [independent ARPG progression](https://github.com/alkimiya-works/celestial-path/issues/39) so that even a hero with finished vanilla equipment can develop a build. Invest in a harder map now, or save for gear refinement or character specialisation. A [single-boss mission](https://github.com/alkimiya-works/celestial-path/issues/41) could open another build option. Ordinary runs finish once after the final objective and all required departures, with **zero boss requests**.

**All offers remain on hold.** [Draft v4](data/rewards.json) models one possible vanilla completion stack and keeps the live allowlist empty. A player one scale short of refining a helm can target **The Last Landing**. For boots, try **The Wrong Standard** and let the escorts leave. [Archive findings](REWARD_RESEARCH.md) cover two materials and nine conditional socket pieces. Review materials first with #19, #33 and #38. Equipment needs separate review. Seeds and engineering controls stay out of the player pool.

The [ten-start study](REWARD_LOOP.md#ten-starts-at-the-library) compares the vanilla options. Celestial Path tracks Star Remnants separately in the design. Their value, rates, costs, storage and delivery remain open. There is no currency item or grant in v4.

**[Entry](https://github.com/alkimiya-works/celestial-path/issues/16#issuecomment-7654562482).** Only basic Tier I is free. A valid new run above Tier I consumes one ticket, even the last. Investing Star Remnants for extra risk is a separate choice. A blocked preview costs nothing. On failure or abandonment the ticket stays spent. If it was the last, earn another through a lower tier. The [supply experiments](REWARD_LOOP.md#entry-and-revival) set no rates.

## Choose before entry

For the **Starpath preview**, match the exact site, tier and objective in `ordinary_cards` with a separately reviewed edition. Freeze the schedule, legal layout, marked groups and delivery mode. Show the single family before travel. Two Tier II Starpaths can offer different socket families for the same objective. These proposed associations leave native drops alone.

| [Site trials](https://github.com/alkimiya-works/celestial-path/blob/db193044f794e2545f852768b34a4a1ce6d94cf2/design/data/tilesets.json) | Tier and objective | Material | Socket |
| --- | --- | --- | --- |
| The First Gap | I Purge | Scale | Destruction |
| Names in the Mire | I Hunt | Component | Insight |
| Borrowed Colors | II Twisted Alliance | Component | Destruction |
| The Short Way Back | II Twisted Alliance | Component | Insight |
| The Empty Watch | III Purge | Scale | Destruction |
| The Wrong Standard | IV higher Hunt | Component | Insight |
| The Last Landing | V higher Purge | Scale | Destruction |

Both schedule variants of each trial need their own evidence for each edition. All 28 combinations are withheld. Only these seven pairings have draft cards. Other odds rows are comparisons, including V standard Purge. Fortification remains a research family without a site. The [v3 boss table and short grant fixtures](https://github.com/alkimiya-works/celestial-path/blob/12d675586ef77a3411da4d810b4f6faf2ed0f300/design/data/rewards.json) are pinned controls only. Invalidate every old preview, even where the family remains the same. The values `twisted_chronicle` and `withhold_chronicle` are internal identifiers only. Display **Twisted Alliance** for the objective and explain the reason for a hold.

A material roll chooses **×1 / ×2 / ×3** of Aeserion's Scale or Electrical Component. A conditional socket roll chooses **I / II / III** of the named family, always ×1. Each row gives final regular / double / rare percentages. The [pinned layout pool](https://github.com/alkimiya-works/celestial-path/blob/a249d5ce7d1e8aaf6b775e04354ae6a02f2a4228/design/data/modifiers.json) determines the risk adjustment once.

| Band | Purge | Hunt | Twisted Alliance |
| --- | --- | --- | --- |
| I standard | 93/6/1 | 88/10/2 | 86/12/2 |
| II standard | 86/12/2 | 81/16/3 | 79/18/3 |
| III standard | 79/18/3 | 74/22/4 | 72/24/4 |
| IV standard | 72/24/4 | 67/28/5 | 65/30/5 |
| IV higher | 64/29/7 | 59/33/8 | 57/35/8 |
| V standard | 65/30/5 | 60/34/6 | 58/36/6 |
| V higher | 57/35/8 | 52/39/9 | 50/41/9 |

Higher moves eight points out of regular, five into double and three into rare, once. Use IV (10, 4) and V (9, 1.5), (15, 5), (16, 4) in radius/spread metres. These meet radius 9, difference 6 or sum 20. Other legal pairs are standard. No stacking by affix, actor, encounter, survivor or stage. Longer Hunt and Twisted Alliance routes get modestly better odds. Retest if rushing reverses that trade.

### Starpath preview

Suppose the full trial and all outcomes later pass review. At the higher layout (15, 5), a player with normal access, a +9 Visione and an Abyss Artifact could target a scale. Here is the alternative socket preview.

> **The Last Landing · V · Purge**
>
> **Receding · of Open Ranks** — Packs start farther out and spread wide. Clear a flank before the groups converge.
>
> Sweep 238 bandits in 23 fights. Six marked groups can close fast or strike harder together. Estimated active time 7 min 56 s.
>
> **On clear** · One Destruction Abyss Gear · I 57% · II 35% · III 8%
>
> **Open Starpath**

On commitment show **Opening Starpath**, then **Enter the rift**. For comparison, **Converging** brings the packs closer. Keep an exit clear. With **of Close Ranks**, enemies bunch up within each pack. Circle until you can pick out a target.

The [seed 17 baseline](https://github.com/alkimiya-works/celestial-path/blob/4c5abd722d171acf8f209a5d62d51f08eee897b0/design/data/objectives.json) marks six existing groups of four across four stages. Select eligible packs and compatible effects reproducibly. Show possible threats before investment. Identify the group, effect and counter before first damage. In Purge fight 5, **Chorus** links group 3. Split them up before attacking. In fight 8, **Rush** brings group 2 in quickly. Meet them in the open lane. Both effects lack support under [#40](https://github.com/alkimiya-works/celestial-path/issues/40). Neither a visible composition nor a layout affix establishes an actor effect. Hold unsupported or unreadable combinations. No HP substitute, reward per elite or hidden change in odds.

### Rift sealed

For the held vanilla offer, draw a uniform integer 0–99 once at committed completion. Here 0–56 gives I, 57–91 gives II and 92–99 gives III. A 74 gives II. Suppose the player kills 237 bandits, the last bandit falls and one loose II is already in stock. After all required departures, the proposed completion screen pairs the ordinary loot with the source of the currency. The example assumes exact proof for the stack. The currency fields illustrate the proposed display. Neither delivery is enabled.

> **Rift sealed · 238/238 · Your kills 237**
>
> **Ordinary loot** · View pickups
>
> **Completion** · Destruction II ×1 added (1 → 2). Two II can make one III at the witch.
>
> **Star Remnants** · You recovered what remained of this rift when you sealed the Wound.
>
> Earned in combat · Sealing bonus · Pending confirmation · Available balance

No automatic crafting. On the separate material offer a 92 gives **Aeserion's Scale ×3 added (0 → 3)** after verification. At **The Wrong Standard**, IV higher Hunt, a 59 gives two components. A regular repeat supplies the third. No intermediate completion payout on any of the 28 encounters, including a leader death.

### Combat earnings and the sealing bonus

Let **E** be Star Remnants already earned and confirmed in combat, and **B** the single bonus for sealing this Wound. An unconfirmed event contributes nothing to the displayed total until verified. A missing actor, forced withdrawal or cleanup alone proves no earnings. The table follows the same run after the first group, assuming no further confirmed earnings. Each ending is an alternative.

| Event | Star Remnants | Vanilla completion requests if eligible |
| --- | --- | --- |
| First group resolved, then survivors withdraw | E | 0 |
| Character falls and revives near the current encounter | E | 0 |
| **Run abandoned** after the first group | E | 0 |
| **Run failed** after revival | E | 0 |
| **Rift sealed** after revival | E + B | 1 |
| Duplicate final event, reload or late callback | Keep the confirmed result once | No additional request |

Final failure and voluntary abandonment forfeit only B from Star Remnants. A recoverable fall preserves the run and its investment. Repeated deaths cannot pay E twice.

**[Maintainer example](https://github.com/alkimiya-works/celestial-path/issues/15#issuecomment-7654562968), test values only.** Start with 10, invest 4 and confirm E = 2. The available balance is 8 through a revival, a repeated earning event and a final failure or abandonment. In a separate replay, seal the Wound for B = 6 and finish at 14 once. Show unresolved amounts separately from the available balance.

[Currency verification and recovery](https://github.com/alkimiya-works/celestial-path/issues/42) need engine evidence. Count each authorised source once across revivals and restarts. Interrupted currency recording cannot trigger another vanilla request, and a missing inventory receipt cannot repeat a credit. No rates, new drop rules or storage protocol follow from this example.

## One clear, one request

- **Before travel.** Join objective schema v3 by ordinary kind, objective ID, variant and `plan.route_sha256`. Freeze the resolved roster digest, mode, seed, ordered marked groups and draw revision, plus terminal, edition, ordered names, counts, odds, layout, delivery and content revision. [#36](https://github.com/alkimiya-works/celestial-path/issues/36) checks load and entry including roster, site transform, content, recipe access and every outcome approval. Withhold on missing or changed values, unsupported effects, revoked rows or a remapped layout. Show the reason before spending. Preserve history. Never reroll or expose the payout draw in previews.
- **Preserve choice.** Removing components blocks both II material cards and the only IV material trial. Removing [selective departure](https://github.com/alkimiya-works/celestial-path/issues/29) blocks the II and IV trials across editions. For [#35](https://github.com/alkimiya-works/celestial-path/issues/35), compare separately approved II and IV Purges for scales. No site or edition inherits approval. Point to an eligible lower tier for replacement tickets. If none is reachable, explain the block and test the gap under #35.
- **During play.** Count the first confirmed death of each active designated target regardless of killer, including a fall. Count verified player kills separately. Deduplicate by run, attempt, encounter, pack, slot and spawn instance. A bind, disappearance, cleanup or withdrawal grants no death credit. A Hunt leader's defeat can release escorts. In **Twisted Alliance**, raiders and Hernand soldiers fight together inside the rift. Defeat one side to break that pact. Confirm the survivors have left before advancing. An interim withdrawal never triggers settlement. [#24](https://github.com/alkimiya-works/celestial-path/issues/24) holds missing targets.
- **On a fall.** If a revival remains, Alustin and White Crow bring the player back safely near the current encounter inside the same rift. Their help fades with each revival away from the player's own world. Keep the run, objective progress, defeated enemies, drawn effects and investment. No exit, new ticket, repeat charge or payout. The pinned control prioritises abort, player death, timeout, declared boundary failure and interruption over same-update progress, in that order. Its stop and retry checks cannot establish revival. [#22](https://github.com/alkimiya-works/celestial-path/issues/22#issuecomment-7654530184) must verify safe placement, continuity and final failure. Report a technical recovery fault separately from player failure. Ignore stale events after recovery.
- **At the ordinary terminal.** Resolve the final objective, required departures and outstanding requests. Account for owned dependents. Commit once per `(ordinary, run)` across attempts under [#37](https://github.com/alkimiya-works/celestial-path/issues/37) as amended by #40. Seal dispatch before calling out, including the attempt as evidence only, plus result, count and draw. An earned quick clear stands. Return, callback, retry, load, crash or restored backup must never reopen dispatch. [#20](https://github.com/alkimiya-works/celestial-path/issues/20) needs a durable external record. If identity or recovery is uncertain, hold and report it. Never pay from history or from a boss mission.
- **Receipt.** [#33](https://github.com/alkimiya-works/celestial-path/issues/33) needs an exact attributable delta. A profile clear, API success or unrelated pickup proves nothing. Final refusal with zero change gives **No delivery · Inventory full** if confirmed full. Partial, delayed or contradictory evidence gives **Delivery unconfirmed · Check inventory**. Show only proven amounts. Late proof may correct the receipt. Neither outcome permits another grant.
- **Ground pickup.** Only when selected before entry in lootable `RoguelikeField` and independently validated for the entire family. Make one drop in place of the inventory call. Confirm appearance before prompting pickup, allow collection before return and confirm receipt separately. Never drop in `BossRushField` or after a grant attempt.

## Time to an upgrade

[Objectives v2](https://github.com/alkimiya-works/celestial-path/blob/6eabc27280bb4dcf14d84da3d5fba3cb8009ee60/design/data/objectives.json) and [tiers v2](https://github.com/alkimiya-works/celestial-path/blob/a249d5ce7d1e8aaf6b775e04354ae6a02f2a4228/design/data/tiers.json) supply **historical schedules**. Rebuild both variants from the ordered packs. Compare all six route hashes, marked quartets, projections and times against [the updated ordinary draft](https://github.com/alkimiya-works/celestial-path/blob/4c5abd722d171acf8f209a5d62d51f08eee897b0/design/data/objectives.json). Check the published totals as controls, then exclude the 8 / 23.3 / 39.7 s boss allowances for fast / typical / slow. [PoC 2](../reports/poc2-live-verification-2026-12-12.md#2-stage-results) measured short encounters and ground drops only. The following estimates exclude setup, loading, idle time, shopping, crafting and any speculative elite cost.

| Route | Planned primaries / minimum deaths | Fast / typical / slow active s | Alternate | Alternate fast / typical / slow s | Combined stress s, original → alternate |
| --- | --- | --- | --- | --- | --- |
| Purge | 238 / 238 | 348.08 / 476.10 / 592.13 | Crossroads | 380.25 / 519.00 / 645.75 | 276.12 → 301.86 |
| Hunt | 300 / 238 | 348.08 / 536.55 / 743.25 | Dispatch | 383.18 / 559.95 / 743.25 | 276.12 → 304.20 |
| Twisted Alliance | 300 / 238 | 348.08 / 550.50 / 766.50 | Broken Ranks | 380.25 / 567.00 / 758.25 | 276.12 → 301.86 |

Fast Hunt still needs 67 leaders and 171 couriers. Up to 62 escorts can leave. Twisted Alliance requires 176 bandits plus one side per pact, leaving up to 62 survivors. Typical assumes half the optional enemies die too. At 1.95 s per standard and 2.10 per mixed death, typical Twisted Alliance gives 176 × 1.95 + 93 × 2.10 + 12 seconds of purposeful movement. Record distinct live exchanges separately. Aim for **100–300 actually faced** and **at least 300 active seconds** on efficient and typical ordinary clears. Spawn counts cannot prove either.

The stress test shortens combat by 40%, gives no movement credit and loses two contacts to early confirmed deaths. All originals miss the floor at 236 × 1.95 × 0.60. Alternates require 260 / 262 / 260 deaths with 258 / 260 / 258 projected contacts under stress. Five percent less time gives 262.31 s for originals and 286.77 / 288.99 / 286.77 s for alternates. Honor the win and withhold repeatably short schedules for redesign. No enforced wait, HP padding, mid-run extension or extra grant.

The same V higher odds yield the following rank-I equivalents per typical active hour. Hunt and Twisted Alliance at V are sensitivity cases only.

| Route | Added time per clear | Normal → alternate |
| --- | ---: | ---: |
| Purge · Crossroads | 42.90 s | 12.02 → 11.03 |
| Hunt · Dispatch | 23.40 s | 11.14 → 10.67 |
| Twisted Alliance · Broken Ranks | 16.50 s | 10.99 → 10.67 |

Assume successful delivery each time, repeated access to the same family, no starting stock and all other requirements met. Compare both family types at each distribution even when the site lacks that offer. **Parts** gives mean clears for three components. **III** gives mean clears to own or make one rank III. Last column is mean active minutes for III.

| Route | No rare in 10 | Parts | III | III median/p90 clears | Fast / typical / slow / alternate typical min |
| --- | ---: | ---: | ---: | --- | --- |
| I standard Purge | 90.4% | 2.85 | 3.77 | 4/4 | 21.88/29.92/37.21/32.62 |
| I standard Hunt | 81.7% | 2.75 | 3.61 | 4/4 | 20.95/32.30/44.74/33.71 |
| I standard Twisted Alliance | 81.7% | 2.72 | 3.56 | 4/4 | 20.66/32.68/45.51/33.66 |
| V higher Purge | 43.4% | 2.24 | 2.83 | 3/4 | 16.41/22.45/27.92/24.47 |
| V higher Hunt | 38.9% | 2.18 | 2.73 | 3/4 | 15.82/24.38/33.78/25.45 |
| V higher Twisted Alliance | 38.9% | 2.16 | 2.69 | 3/4 | 15.63/24.73/34.43/25.47 |

The [model](../analysis/design/check_rewards.py) enumerates 100 draws per card. It propagates exact probabilities until three parts or four rank-I equivalents, using gains 1/2/3 or 1/2/4. Keep surplus. The probability of no direct rare after n clears is (1 − rare chance)ⁿ. At 8%, median and p90 for the first direct rare are 9 and 28 clears. Four regular drops can already cover III. No new counter or pity grant.

### Pressure tests

- **Choose a destination.** Ten typical I Purges at The First Gap project 10.9 Destruction I equivalents in 79.35 active min. The Last Landing at V higher projects 15.9 in the same time. This saves 7.47 minutes on average to the first III, but a fast I still beats typical V. The latter could displace up to 15.9 Cells, gems and group ingredients each on average if crafted from scratch. The material edition projects **15.1 reusable scales** in ten clears. Compare existing stocks and expeditions before enabling it.
- **Price the risk.** At V Purge the standard comparison gives 1.45 equivalents and higher 1.59. The [independent comparison](REWARD_LOOP.md#supply-failure-and-the-first-useful-result) gives 3.037125 versus 2.829093 mean verified successes to own or make III. The higher option loses at more than 7.35% extra time per success. With losses and setup it can take longer even with better odds. Track the first matching fusion separately from a direct rare.
- **Look beyond the grant.** Record every native drop, resale, cost, skill gain and rare source per session. Even one incidental component per 100 defeated primaries as a sensitivity case adds 2.38 expected units on a minimum route, more than the entire final grant. Hold if partial runs, restores, fusion, resale or extraction produce an unchecked loop. Never deduct incidental drops from a frozen quote.

## First test for the maintainer

1. **Engineering controls only.** [#19](https://github.com/alkimiya-works/celestial-path/issues/19#issuecomment-7647695839) and #33 use the isolated v3 `grant_fixtures` in the short harness in `RoguelikeField`. Exclude these from the planner. At a fixed 45% threshold, draw 45 requests `Spider_Poison` ×1 (7 → 8). On a fresh run draw 44 requests ×2 (7 → 9). Check one request per committed clear. Never read those odds from a player card.
2. **Only after approval**, back up the whole save folder, isolate cloud sync, use a clean dedicated slot. Log build, DLC, natural comparison stacks, slots, knowledge, quests, hires, campaign and profile before entry. Check empty and existing stacks, full bag, 98/99 with two requested and no spare slot, unrelated pickup, partial, delayed and repeated results. Verify denied versus unknown receipts. Separately preselect ground mode for ×1. Require correct count and behavior on return, save in `MainField`, reload, close, uninstall and reload. Stop on unexpected change, missing proof, unsafe return, duplicate or load fault. Preserve logs and restore backup.
3. **Test candidates separately.** Demand [item-specific evidence](REWARD_RESEARCH.md) for each name and count, including 49/50 pressure and the same persistence sequence. With grants disabled, stage the reference encounter, two encounters, 50–100 primaries, then full schedules. Test falls, stale previews, abort mid-route, death at the final target, departure and late callbacks. Compare live contacts and meaningful play to the floor. Run two sets of ten attempts per tested route and matching vanilla circuits, including dispatch time, losses and return. Hold if either campaign access changes or costs disappear. Reduce premium or retire the card if both sets beat dedicated acquisition or a shortcut wins by over 20%. If the minimum dominates, withhold the family. Require a second comparison after reaching the build cap. If players no longer use duplicates, prefer a different pursuit to raising quantities.
4. **Ordinary terminal.** Compare one affected pack and a control in two encounters before scaling up. Require a cue before incoming damage, correct effect scope, zero boss requests, no completion payout between groups and one clear at most. Replay delayed departures, unresolved binds, a valid fall and duplicate final deaths with different killers. Interrupt immediately before and after commit. Confirm no inventory request before commitment and no repeat on recovery. A tactical withdrawal changes neither odds nor credit. Repeat with a separate boss fixture. Confirm no ordinary payout, ordinary entry charge or effect leak to later groups, return or reload.
5. **Revival and currency.** With grants off, compare the [symbolic cases](#combat-earnings-and-the-sealing-bonus) after #22 and #42 support are available. Abandon after the first group, revive near a later fight, fail after revival and separately seal the Wound. Verify safe placement, unchanged run and effects, retained progress, no respawn of defeated enemies and one investment. Force a withdrawal, repeat death notifications, delay proof, reload and replay the final callback. Verify E once, B only on a seal, and no additional vanilla request. Treat missing proof as unresolved. Check both fields separately, including a fall on the last objective. Spend the last higher-tier ticket once and check lower-tier recovery down to free basic Tier I. Interrupt currency recording and inventory delivery separately and verify neither repeats the other.
6. **After saturation.** Compare the [ten-start ledger](REWARD_LOOP.md#ten-starts-at-the-library) with a second loadout and a complete one. Record active and wall time, first usable pair, crafting rejects, actual changes in the next opening, kept duplicates and chosen destination on starts five and ten. Compare the fastest valid route with typical play. Compare spending now with saving for a build change. Include failures, duplicates and reacquiring entry in the time cost. Test map choices on paper only. CHII needs to resolve the terminal and effect handoff, exact evidence on recovery and a separate approval for every outcome.
7. **Cost.** [#17](https://github.com/alkimiya-works/celestial-path/issues/17) needs a frozen lookup and a bounded draw. The larger work is item and prerequisite admission, #37 sequencing, #36 revalidation, #19/#33 delivery and #42 currency verification. Require dated live evidence for all of them.

## Reproduce

Use Python 3.14 from the repository root. The [ingredient survey](../analysis/design/survey_rewards.py) is historical evidence. These commands use no game files.

```powershell
git fetch origin 6eabc27280bb4dcf14d84da3d5fba3cb8009ee60 db193044f794e2545f852768b34a4a1ce6d94cf2 a249d5ce7d1e8aaf6b775e04354ae6a02f2a4228 12d675586ef77a3411da4d810b4f6faf2ed0f300 4c5abd722d171acf8f209a5d62d51f08eee897b0
python -IB -X utf8 analysis/design/check_rewards.py
python -IB -X utf8 analysis/design/check_reward_loop.py
```

With `--stdin` the first checker accepts six compact JSON lines in objectives v2, tilesets, tiers, modifiers, legacy rewards, objectives v3 order. Both paths compare the sorted JSON digests with the pinned inputs. The second checker reads local weights independently. Offline checks cover six historical schedules projected without a boss, all 28 held combinations, 21 distributions, invalid plans, replays and study arithmetic.

### Display comparison on 2026-12-13

Keep the six inputs above intact. Compare the [nine objective strings](https://github.com/alkimiya-works/celestial-path/blob/318fdf9ca6a411fd0dfc7d21fd33b7a0d96b5717/design/data/objectives.json), [five historical boss labels](https://github.com/alkimiya-works/celestial-path/blob/fe5400e6f5b850e651f14173b49183e8c4d4cafc/design/data/tiers.json), [eight modifier strings](https://github.com/alkimiya-works/celestial-path/blob/fe5400e6f5b850e651f14173b49183e8c4d4cafc/design/data/modifiers.json) and [seven site hold reasons](https://github.com/alkimiya-works/celestial-path/blob/87b6b29b44c58b1489ccd02972ca8cac3164c42b/design/data/tilesets.json) separately.

```powershell
git fetch origin 318fdf9ca6a411fd0dfc7d21fd33b7a0d96b5717 fe5400e6f5b850e651f14173b49183e8c4d4cafc 87b6b29b44c58b1489ccd02972ca8cac3164c42b
python -IB -X utf8 analysis/design/check_rewards.py --check-displays
```

The checker verifies the full revised digests first. In comparison copies only, it restores the listed fields and requires an exact match to the historical digests. Four HUD strings and three group cues enter the original [route hash](https://github.com/alkimiya-works/celestial-path/blob/318fdf9ca6a411fd0dfc7d21fd33b7a0d96b5717/design/OBJECTIVES.md#handoff-across-iv). Title and preview do not. All six route fingerprints and 36 seed 17 selections must match. The older labels are never player copy.

CHII must re-pin the reviewed #28, #31 and #34 revisions with this v4 table before integration. Recheck the ordinary terminal, timing, layouts and site evidence, then revalidate saved previews under #36. Display equivalence grants no approval. No archive rescan or live result is claimed here.
