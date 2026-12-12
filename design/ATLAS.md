# The Celestial Atlas

At the Great Library of the Abyss, Alustin traces a break in the sky. The battle with Umbra left a **Wound of the Firmament**. White Crow can guide you back if you fall, but their strength fades inside the rift. Select a place on the Atlas and choose **Open Starpath**. Fight through the marked groups and seal that Wound in **one run**. Bring back **Star Remnants** from it. What lies beyond the fracture remains open.

**[Owner decision, 2026-12-13](https://github.com/alkimiya-works/celestial-path/issues/16#issuecomment-7654562482).** Basic I entry is free. Each valid new II–V opening spends one ticket at the selected tier. No same-tier rescue on losing the last one. The [chart](data/atlas.json) is a proposal. **Zero routes have live approval.** The [engine contract](ENGINE_CONTRACT.md) documents the much smaller PoC 2 control.

## From the Library to the last landing

A seal belongs to a site. One seal opens every outgoing link. The next tier may be unlocked while the player has no ticket or while every destination is on hold. The lines show unlocks across Pywel and the Abyss. They do not require travel through campaign regions.

```text
 I                      II                   III           IV              V
 Stone Altar ─┐      ┌─ Sunrise ────┐
              ├─ OR ─┤              ├─ OR ── Icemoor ──── Red Mountain ── Abyss 0009
 Stonemire ───┘      └─ Abyss 0089 ─┘
```

| Tier and region | Name and site | Objective / alternate | Radius / spread (m) | Material | Socket | Test odds (%) |
| --- | --- | --- | --- | --- | --- | --- |
| I · Pywel field | The First Gap · Stone Altar | Purge / Crossroads | 12 / 2.5 | Scale | Destruction | 93 / 6 / 1 |
| I · Pywel ruins | Names in the Mire · Stonemire | Hunt / Dispatch | 12 / 2.5 | Component | Insight | 88 / 10 / 2 |
| II · Pywel field | Borrowed Colors · Sunrise | Twisted Alliance / Broken Ranks | 14 / 2.5 | Component | Destruction | 79 / 18 / 3 |
| II · Abyss | The Short Way Back · Abyss 0089 | Twisted Alliance / Broken Ranks | 10 / 2.5 | Component | Insight | 79 / 18 / 3 |
| III · Pywel ruins | The Empty Watch · Icemoor | Purge / Crossroads | 12 / 4 | Scale | Destruction | 79 / 18 / 3 |
| IV · Pywel fort | The Wrong Standard · Red Mountain | Hunt / Dispatch | 10 / 4 | Component | Insight | 59 / 33 / 8 |
| V · Abyss | The Last Landing · Abyss 0009 | Purge / Crossroads | 15 / 5 | Scale | Destruction | 57 / 35 / 8 |

Each row represents four held cards. Test the entire normal and alternate schedules separately with each reward edition. The last column comes from [#32 v4](https://github.com/alkimiya-works/celestial-path/blob/1b2441585526a710aa921ad63423b5b33da2d953/design/REWARDS.md#choose-before-entry). In the material edition it gives the final weights for ×1 / ×2 / ×3 of Aeserion's Scale or Electrical Component. The socket test instead targets one piece at rank I / II / III. Higher layout risk at IV and V is already included. These are proposed vanilla outcomes. They set no ticket odds, prices or Star Remnant rates.

### Access

[Post-Umbra evidence](../RESEARCH.md#33-post-umbra-completion-keys-cp-q11-resolved) names `Quest_Caliburn_Boss_MyurdinUmbra`, `Knowledge_Unique_MyurdinUmbra` and `Knowledge_Umbra_Boss`. Require confirmed completion from [#23](https://github.com/alkimiya-works/celestial-path/issues/23) when opening the Atlas and again before departure. Unknown, conflicting or incomplete evidence keeps it locked. A single known name proves no completion. An explicit sandbox override bypasses only this story gate. Label it visibly and isolate its test profile. Never alter quest or knowledge flags.

The Great Library is primary. DLC adds the Garden of Trials. The Celestial Astrolabe also opens the same chart. Return to the original `MainField` departure point. PoC 1.5 demonstrated the overlay and item. Hub proximity and the story check still need live verification. Use `RoguelikeField` for ordinary trials. Resolve named rows for base and active DLC sources, check the local phase including Red Mountain, and require independent evidence per configuration. Prior clears survive a content change. Do not transfer approvals.

### The first five seals

For this walkthrough assume approved normal material cards and an eligible promotion on every seal. A player missing a scale can start at Stone Altar. For a component, chase Stonemire's leaders to open a flank. Either unlocks both II choices. Choose the wider approach at Sunrise or turn inward through a tighter pact on Abyss 0089. Defeat one side and let the other go. Then sweep the Icemoor ruins, leave a retreat lane while hunting Red Mountain's couriers and draw the distant packs inward at the last landing.

Stone Altar → Abyss 0089 → Icemoor → Red Mountain → Abyss 0009 projects **2,515.35 active seconds** at typical pace before loading, return, missed promotions and losses. A repeated seal adds history, never an extra link. A fully equipped player may save Star Remnants for a build option under [#39](https://github.com/alkimiya-works/celestial-path/issues/39) or invest in a tougher route now. Test whether a different choice changes the approach to the next leader or a separate boss. Keep ordinary drops. No skill, equipment system, power cap or campaign effect is established here.

Under **Skills**, place **Constellation** in the fourth native subtab immediately after Oongka. The row is **Kliff · Damiane · Oongka · Constellation**. Preserve the three original character pages, their skill graphs and points. [#39](https://github.com/alkimiya-works/celestial-path/issues/39) owns progression. Verify the native passive board and Atlas star chart separately under [#44](https://github.com/alkimiya-works/celestial-path/issues/44), with overlay rendering off. Until each is proven, keep the Atlas overlay fallback and the same external profile. Browsing the chart does not bypass hub access.

Keep character points separate from first seals, tickets and spendable Star Remnants. Lock the chosen build revision for the full run including revival. The [build study](https://github.com/alkimiya-works/celestial-path/issues/39#issuecomment-7655057267) proposes comparing Crowd, Focus, Guard and a hybrid on the same route before fixing pacing. [#43](https://github.com/alkimiya-works/celestial-path/issues/43) still has to establish whether player effects can be measured and reversed.

## Reading a node

The [Atlas star chart](ATLAS_MAP.md) is the only view for choosing a Starpath. Each star names a challenge. Lines show which options a seal unlocks. A geographic marker would invite the player to travel to a campaign entrance. Keep the world map free of Starpath markers and routing.

On the chart show tier, Starpath name, seal, links and ordinary stock. Select a star to see the battlefield and region in the preview, along with prerequisites, schedules, risk and holds. Distinguish **Locked** (name the missing seal), **Out of tickets** (show a usable source below), **On hold** (identify missing evidence), **Ready**, and **Sealed** as a history badge that can coexist with any hold. At zero stock the user can inspect options without buying an opening.

> **Starpath preview · II · Borrowed Colors**<br>
> Twisted Alliance · Broken Ranks · 28 fights · 300 planned enemies<br>
> Break eight pacts. Defeat all soldiers or all raiders in each. Survivors leave.<br>
> Receding · Six marked groups · Watch for Rush and Chorus<br>
> Electrical Component ×1 / ×2 / ×3 · Test odds 79 / 18 / 3%<br>
> II tickets 1 → 0 · No extra investment selected<br>
> **Open Starpath** unavailable · Safe revival point unverified. Your ticket stays with you.

A ready card shows the exact investment, balance after spending, aid available, consequences of final loss and potential ticket sources. Confirm any risk spend separately. During combat show the current chapter and local goal, threat and counter before first damage, confirmed earnings, pending amount and remaining aid. On return show **Rift sealed**, **Run failed**, **Run abandoned** or **Recovery on hold**, then ticket changes, earned amount, bonus, available balance, ordinary receipt and next choice. A fully spent tier points to the [lower-tier recovery example](ATLAS_SUPPLY.md#losing-the-last-iii-ticket).

## Planning contract

1. **Choose a request.** Select an unlocked site, its tier, one complete schedule and one independently eligible reward edition. Roll the plan through the Atlas. The old chronicle is the saved selection. It introduces no additional item. Keep stable IDs including `twisted_chronicle` for **Twisted Alliance**, and retain historical labels only in old records.
2. **Join the exact content.** Match site ID, named region, settled transform and phase to #34. Expand all four chapters and repeated recipes in order by #28 objective and variant. Use primary recipes for `normal` and the combined lookup for alternates. Freeze every ordered pack and slot, rule and named actor. A missing identity or safety proof holds that card.
3. **Roll the layout.** Take #31's tier quotas and defaults. Expand legal prefix and suffix values, remove excluded pairs, require radius 9–16 m, spread 1.5–5 m, inner radius at least 6 m and outer at most 20 m. Filter by full-schedule approval, sort unique tuples by numeric radius then spread and give each equal test weight. Store the list, index and exact values. The fort trial has only (10, 4). In a separate ordering test, removing that pair from [(10, 1.5), (10, 4), (14, 4)] changes index 1. Reject the old preview.
4. **Draw readable affixes.** Bind #28's approved effect set, exclusions, seed and revision to existing packs. Select 1 / 1 / 2 / 2 eligible groups over Opening, Pressure, Turn and Final approach. Six groups of four give 24 marked slots. Freeze fight, pack and effect triples. A formation control cannot replace an unsupported effect. Withhold on failed cues, eligibility or an empty draw. No elite payout or extra time credit.
5. **Quote the offer.** Join #32 `ordinary_cards` by site, tier and objective, then edition and family. Join final weights by tier, band, objective and layout risk (radius 9, inner 6 or outer 20 means higher). Validate all outcomes, item state, natural access, recipe or service, safety and delivery. No boss lookup. A hidden integer 0–99 selects one cumulative interval only on a committed seal.
6. **Persist and compare.** Save the preview before showing it. Closing, reopening, comparing, declining and changing hubs never redraw that selection. Revalidate [at load and on opening](profile-schema.md#two-checks-for-each-preview). Reject stale inputs without spending, substitution or transfer. Admit a valid new run once with a fresh key and a durable debit. A new roll after a terminal needs a new request. Repeated preview cancellation must not serve as a free affix reroll.

## Inside the run

[Objective rules](https://github.com/alkimiya-works/celestial-path/blob/318fdf9ca6a411fd0dfc7d21fd33b7a0d96b5717/design/OBJECTIVES.md#death-credit) count a confirmed designated death once, including falls. Record a personal kill only with confirmed player attribution. Count a contact once on the first live exchange with a bound primary. A death before contact can advance the goal without increasing either counter. A surviving fighter who engaged still counts toward contacts.

- Purge requires all designated bandits. Hunt needs all leaders and couriers. Only the fallen leader's surviving escorts leave. In Twisted Alliance each pact needs all of either side. At 3/6 and 3/6 keep fighting. At 6/6 and 3/6 confirm the three departures. A simultaneous complete defeat leaves nobody to withdraw. A departure supplies no death, personal kill or credit.
- Track run, encounter, pack, slot and spawn instance. Advance after the local goal, confirmed departures and safe turnover. Hold missing targets under [#24](https://github.com/alkimiya-works/celestial-path/issues/24). Resolve outstanding requests and dependents before settlement. On the last objective and required departures, **zero boss requests** and one seal. [#40](https://github.com/alkimiya-works/celestial-path/issues/40) supersedes the older boss clauses in #29 and #37. [#41](https://github.com/alkimiya-works/celestial-path/issues/41) owns separate boss admission, end conditions and rewards.
- With aid remaining, Alustin and White Crow revive the player safely near the current encounter. Keep the same run, enemies, progress, effects, investment and earned Star Remnants. No new attempt, entry, reroll or reward. A win after the last revival stands. Withhold unsafe recovery before entry. If it becomes unsafe during play, preserve the record, stop safely and report a technical fault separately.
- Final failure or abandonment keeps all confirmed earnings. Spent tickets and investments stay spent. Only the sealing bonus is forfeited. No clear-linked ticket draw or inventory request. A committed seal wins over any later event. For a simultaneous recoverable fall and final objective, [#22](https://github.com/alkimiya-works/celestial-path/issues/22#issuecomment-7654530184) still needs a precedence decision. Compare securing confirmed progress then resuming against immediate sealing when every terminal condition already holds. Hold ambiguous combinations, never pay and fail together.

### Offline pace estimates

| Schedule | Fights | Planned / minimum deaths / possible withdrawals | Fast / typical active seconds | Combined stress / 5% faster |
| --- | ---: | ---: | ---: | ---: |
| Purge | 23 | 238 / 238 / 0 | 348.08 / 476.10 | 276.12 / 262.31 |
| Crossroads | 26 | 260 / 260 / 0 | 380.25 / 519.00 | 301.86 / 286.77 |
| Hunt | 28 | 300 / 238 / 62 | 348.08 / 536.55 | 276.12 / 262.31 |
| Dispatch | 28 | 300 / 262 / 38 | 383.18 / 559.95 | 304.20 / 288.99 |
| Twisted Alliance | 28 | 300 / 238 / 62 | 348.08 / 550.50 | 276.12 / 262.31 |
| Broken Ranks | 28 | 300 / 260 / 40 | 380.25 / 567.00 | 301.86 / 286.77 |

Read ordinary v3 seconds directly. Combined stress assumes two pre-contact deaths, then 1.95 × 0.60 seconds per required exchange without travel credit. With another 5% reduction all six projections miss 300 seconds. Screen future offers for **100–300 distinct enemies actually engaged and at least 300 active seconds** on fast builds. Count combat and purposeful movement once. Exclude loading, menus, idle, binding, cleanup, recovery and return. Honor a quick win immediately. Review short routes for later offers without padding time, health or fights.

## Where the chart stops

These are structural ceilings for a fresh player assuming eligible cards and successful ticket draws. Existing clear history remains intact. Across material, socket and combined hypothetical pools in both base and DLC, withholding Stone Altar, Stonemire, Sunrise or Abyss 0089 individually still allows V. Holding Icemoor stops after II, Red Mountain after III and Abyss 0009 after IV. Holding both roots leaves no entry. For each pool the 128 site subsets yield 32 / 24 / 36 / 18 / 9 / 9 cases reaching at most none / I / II / III / IV / V respectively.

| Missing evidence | Highest reachable under other hypothetical approvals |
| --- | --- |
| Electrical Component, materials only | I. Both II material sites and IV need it. |
| Same hold, plus Sunrise Destruction **or** Abyss 0089 Insight independently available | III. Either normal or alternate needs its own proof. |
| Same hold, plus that II socket and Red Mountain Insight | V. The two replacements would need separate choices. |
| Selective withdrawal, with or without component | I. Both II objectives need [#29](https://github.com/alkimiya-works/celestial-path/issues/29), including every socket alternative. |
| Scale, materials only | II via Stonemire, then Icemoor is held. |
| No live approvals, as today | None. The zero cost of basic I cannot make a site safe. |

For [#35](https://github.com/alkimiya-works/celestial-path/issues/35), compare a Tier II Purge with a scale reward on a retuned site against a new II pairing. Test an independent IV route too. Neither is in this graph. No implicit edition, objective, site or tier switch. A player who already owns a ticket and an unlock may still use an eligible upper card across a later gap. Losing that stock can strand them. Show the missing link and retain earlier choices.

## Review inputs

At review, `origin/dev` was `fef72d58c28384f9462bfb3943732425522f2194`. The four open proposals target `dev` independently. Use read-only Git objects. No upstream merge is required.

| Review input | Applied here |
| --- | --- |
| [#28 · 318fdf9](https://github.com/alkimiya-works/celestial-path/blob/318fdf9ca6a411fd0dfc7d21fd33b7a0d96b5717/design/OBJECTIVES.md#handoff-across-iv) | Validate the nine display edits since [4c5abd7](https://github.com/alkimiya-works/celestial-path/blob/4c5abd722d171acf8f209a5d62d51f08eee897b0/design/data/objectives.json). Restore only four HUD and three group cues in a hash copy. Verify six hashes and seed 17 draws. Include current display in preview comparisons. |
| [#31 · fe5400e](https://github.com/alkimiya-works/celestial-path/blob/fe5400e6f5b850e651f14173b49183e8c4d4cafc/design/TIERS.md#six-schedules-at-every-tier) | Use v2 layouts, quotas, shapes and bands. Names changed since a249d5c. Historical leader counts, boss fields and times stay controls. The checker adds 8 / 23.3 / 39.7 seconds to ordinary fast / typical / slow solely to compare with v2. Stress has no adjustment. |
| [#32 · 1b24415](https://github.com/alkimiya-works/celestial-path/blob/1b2441585526a710aa921ad63423b5b33da2d953/design/REWARDS.md#one-clear-one-request) | v4 now aligns scope, trigger and settlement identity with #28, replacing 13412a4's older spelling. The v3 boss join is retired. |
| [#34 · 87b6b29](https://github.com/alkimiya-works/celestial-path/blob/87b6b29b44c58b1489ccd02972ca8cac3164c42b/design/TILESETS.md#ordinary-runs) | Updated site holds since db19304. Use seven trials and 14 full schedules. Ignore the historical boss envelopes for ordinary play. |

### Maintainer handoff

Only the maintainer tests live. Back up the entire save directory and use a dedicated slot. Verify gate rejection and both entrances first. With grants off test identity, placement and effects in two encounters before sustained trials. Measure actual contacts, active time, cue visibility and safe departures on efficient and ordinary builds. Exercise falls in both fields separately, technical holds, abort, stale load, final-event races, last-ticket loss and recovery. Stop on unsafe recovery, missing actors, leaks or duplicate results. Check safe return and clean removal. The [profile](profile-schema.md) separates inventory evidence from external credits.

### Reproduce offline

From a full clone obtain the review objects without checking out another branch. For moving heads use the exact hashes linked above. The older controls are ancestors of these pins.

```text
git fetch --no-write-fetch-head --no-tags origin refs/pull/28/head refs/pull/31/head refs/pull/32/head refs/pull/34/head
python -IB -X utf8 analysis/design/check_atlas.py
python -IB -X utf8 analysis/design/check_atlas_profile.py
python -IB -X utf8 analysis/design/check_recovery.py
python -IB -X utf8 analysis/design/check_supply.py
python -IB -X utf8 analysis/design/check_supply_loop.py
```

The first three check the current proposal. The last two reproduce [historical counterfactuals](ATLAS_SUPPLY.md#historical-counterfactuals). No script accesses a game, save or installed profile.
