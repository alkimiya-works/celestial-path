# Can the player start the next chronicle?

**Study v1 · 2026-12-13 · [#16](https://github.com/alkimiya-works/celestial-path/issues/16#issuecomment-7653644473) · offline only.** No issuance rule, price, permanent benefit, profile format or live route is approved. The [Atlas v2 chart](ATLAS.md) and [v2 profile example](profile-schema.md) remain intact as earlier fixtures. Their required boss, completion evidence, times and reward joins are obsolete for ordinary maps under [#40](https://github.com/alkimiya-works/celestial-path/issues/40).

**Recommendation for comparison.** Start the design review with free basic replay of an eligible unlocked map as the control. If players value carrying a scarce attempt, compare a guaranteed same-tier replacement on success, an additional independent promotion opportunity, a plain recovery run at zero and a visible limit on eligible misses. Drop the spare roll from the first protected comparison. It changes how often players need recovery but buys no faster promotion at equal success and duration. Test optional investment separately. No choice here should bind #20.

The first question for the maintainer is **what does a seal buy?** It could open basic play immediately or open the destination for a separate ticket. A second decision is whether losing the last ticket protects the attained tier or only a lower starting tier. The latter can cost several complete maps just to return to a failed fight. The [shared study](https://github.com/alkimiya-works/celestial-path/issues/39#issuecomment-7653639466) motivates this test. It supplies illustrative inputs, not observed rates.

## What PoE 1 establishes

| Version and first-party source | Evidence | Consequence for this comparison |
| --- | --- | --- |
| [3.28.0, Endgame Changes](https://www.pathofexile.com/forum/view-thread/3913392) · [3.28.0e, Atlas highlighting](https://www.pathofexile.com/forum/view-thread/3924293) | An ordinary tiered map item can be used at a chosen Atlas location. The example allows a possible tier 11 drop from a tier 10 run and lets the player revisit the layout or change it. Even a usable item can miss bonus criteria. A magic tier 7 item highlights unfinished bonus nodes only through tier 5 in the example. | Keep tier supply, location selection, permission to enter and bonus credit distinct. A remembered destination is not evidence of a replacement item. |
| [3.28.0, special access and Voidstones](https://www.pathofexile.com/forum/view-thread/3913392) · [3.29.0, Atlas Anomalies](https://www.pathofexile.com/forum/view-thread/3985332) | Unique, Shaper Guardian, Nightmare and Vaal Temple locations have specific inputs. Some locations require fragments. The 3.28 ordinary Voidstone raises a quadrant's minimum to 16, promotes drops and converts lower maps to gold. In 3.29 a qualifying completion can reveal an anomaly with no map item cost. | Special access can have its own entry conditions. A bonus opportunity, a change to the future drop pool and the payment for an ordinary replay answer different questions. Do not require a boss mission for replay. |
| [3.30.0 ordinary Atlas export, Shaping the World](https://github.com/grindinggear/atlastree-export/blob/d225501d7a3e52c991309116473908c284075e89/data.json#L18729-L18735) | The optional passive gives the last map boss a 5% chance of an extra higher-tier map. A separate 10% chance raises a found tier 1–15 map by one. This is the tagged ordinary tree, checked directly in the export. | One effect increases the count on a hit. The other can change the sole drop and leave zero at the old tier. Adding the percentages, assuming independence in PoE, or turning either into a same-tier floor would misstate the evidence. |
| [3.30.0, Item Changes and Shaped Regions](https://www.pathofexile.com/forum/view-thread/4013680) | The map modifier formerly granting item quantity now grants Atlas Drops. Each percentage point adds 1% increased quantity of maps and Threads. Some resources and encounter rewards scale differently. Completing one regional objective adds one free Thread to each other affected location. This supersedes the 3.28 bonus modifier model. | Quantity scaling does not specify a minimum in one run. Choosing a site now can lower the cost of the next encounter. In solo play, compare minutes to both the next attempt and a usable ingredient. |
| [3.30.0c, Endgame Changes](https://www.pathofexile.com/forum/view-thread/4017172) | Applied Thread counts 1–3, 4–7 and 8+ guarantee at least one, two and three modifiers respectively. Encounter-specific stats change at 3, 6 and 8. For example Legion gets one, two and three extra encounters. | At two applied, the third reaches an encounter threshold. At three, the fourth raises the modifier minimum. At seven, the eighth changes both. If a regional objective moves another map from three to four free units, a different destination can be worth more than another unit here. None of those minima guarantees a ticket. |
| [3.28.0, Kirac](https://www.pathofexile.com/forum/view-thread/3913392) · [3.30.0, Kirac shop](https://www.pathofexile.com/forum/view-thread/4013680) · [SSF rules](https://www.pathofexile.com/forum/view-thread/1823776) | Kirac missions were removed. The shop refresh costs gold, ordinary purchases generally cost gold and some special stock uses other currency. 3.30 increased the chance of unique maps on refresh. SSF disables trading and parties. | Buying stock or rolling the shop costs resources and depends on the offer. Trading can transfer surplus between players. Neither source justifies assuming self-sustain for a solo player with an empty balance. |

**Ruthless is a separate ruleset.** In the [3.30.0 Ruthless-specific section](https://www.pathofexile.com/forum/view-thread/4013680), the three-for-one map upgrade recipe disappears, Voidstones give a minimum of at least 12 and stop converting low maps into gold. Kirac unlocks tiers more slowly, charges more gold and stops at tier 14. Do not import that cap or recipe removal into the ordinary comparison.

These sources support the intuition that pursuing higher tiers can coexist with ordinary replay. They do **not** establish a universal same-tier refund on successful completion. Nor do they provide an exhaustive list of special guarantees or a measured independent promotion probability. Below, the favorable interpretation gives a full replacement even on a fast win, plus the higher ticket when it hits. It never upgrades away the replacement.

## What the player sees

After the post-Umbra check, select a site in the Great Library, through the Astrolabe or at the DLC hub. Use the same history at each entrance. On a fresh chart either eligible I seal opens the two II links. A seal remains visible if approval lapses. A tier balance cannot skip the link, select an unsupported effect or authorize a held reward.

> **II · Borrowed Colors · Broken Ranks**<br>
> Entry held · Electrical Component cannot be verified. Your II ticket is still here.<br>
> **I · Names in the Mire** is also held if it needs that component. Inspect **The First Gap** for scales.

If eligible, show the tier, site, exact schedule, risk, danger cues, reward family, full odds, ordinary balance and spend before confirmation. Show what is lost on final failure and whether recovery applies. Keep optional stakes abstract. A completion panel could say **Sealed · I returned · 5 eligible misses · II guaranteed on next eligible clear**. Show **II held · Progress unchanged**, **II full**, or **V · Highest tier** instead when appropriate. A receipt has its own line.

| Unapproved test arm | Admission and settlement for a new ordinary run |
| --- | --- |
| Free basic | Any otherwise eligible unlocked basic route. A seal immediately opens eligible successors. No ticket stock or promotion lottery. Optional investment can still be lost. |
| One | Start with one I ticket. Commit one at first entry. Return one at the played tier on success. On final loss or abandonment return nothing. |
| Three | Same rule with three starting tickets at the tested tier and no replenishment beyond ordinary replacement. This isolates the size of a finite buffer. |
| Spare | One starting ticket. Independently add a second same-tier ticket on 20% of clears. Cap each tier at three. Discard visible excess without exchange, credit or another roll. |
| Protected, with or without spare | After losing the last ticket, allow one uninvested basic start at that previously funded tier whenever an eligible basic route exists. Repeated loss leaves that permission available at zero. A win restores one ticket. No bankable gift on loss. No recovery at a never-funded tier. |

All ticket arms test a **separate 20% extra ticket at the next tier** after a committed ordinary win. Apply the new seal before checking direct successors. Require at least one currently eligible destination in the chosen pool and room at that tier. Preserve existing tickets if they later become unusable. A closed destination or full balance pauses the test with no draw, no stored entitlement and no change to the miss count. A successful draw resets that tier's count. The protection variant forces the sixth eligible success after five misses. Loss, abort, reloading, switching location, a boss result and a held opportunity never advance it. V has no promotion roll. These are comparison conventions only.

**Counterexamples.** Letting the player use a recovery card at any unlocked tier would bypass the very first II roll. Giving an easier slate or freely rerolling on failure could make deliberate loss optimal. Keep the same underlying selection for the same site across loss, release it on a committed clear and recheck it whenever the inputs change. Compare a recovery route of equal base difficulty with no restored stake or premium. If withholding the stake makes an essential route impossible, recovery is conditional. The seven-site proposal has only higher-risk layouts at IV and V. A rule demanding a standard-risk layout there would strand the player. A basic entry must either allow the site's independently approved intrinsic risk or show a hold. It cannot invent an easier version.

## Finite-horizon results

These are **exact probabilities for hypothetical inputs**. One step is one fresh ordinary start with a final outcome. There are no active-run retries or boss starts in this table. Continue farming the source tier after a promotion. Assume a valid destination and a 90% independent final success rate. The first zero is measured **after settlement**, excluding the temporary debit during a run. Without recovery, zero is absorbing even if another tier has stock. With recovery, zero means ordinary stock is empty and the next start must be basic. The first promotion is a usable ticket, or the first link opened in the free arm. It measures neither travel nor a clear at the destination.

| Arm | Ever empty by 3 / 10 / 20 starts, % | Empty at 10, % | First promotion by 3 / 6 / 10, % | By 10 with sixth-clear protection, % | Stopped before promotion by 10, raw / protected roll, % |
| --- | ---: | ---: | ---: | ---: | ---: |
| Free basic | — | — | 99.90 / >99.99 / >99.99 | >99.99 | 0 / 0 |
| One | 27.10 / 65.13 / 87.84 | 65.13 | 40.29 / 55.33 / 61.88 | 69.26 | 34.38 / 30.74 |
| Three | 0.10 / 7.02 / 32.31 | 7.02 | 44.86 / 69.43 / 85.25 | 98.19 | 2.56 / 1.81 |
| Spare | 22.56 / 39.49 / 47.97 | 39.49 | 40.55 / 57.64 / 67.39 | 76.01 | 25.28 / 23.99 |
| Protected | 27.10 / 65.13 / 87.84 | 10.00 | 44.86 / 69.60 / 86.26 | 99.95 | 0 / 0 |
| Protected + spare | 22.56 / 39.49 / 47.97 | 3.17 | 44.86 / 69.60 / 86.26 | 99.95 | 0 / 0 |

The shared estimates reproduce. One ticket survives ten attempts with probability 0.9¹⁰ = **34.87%**. The spare arm gives **60.51%**. At ten *eligible successes*, 0.8¹⁰ = **10.74%** still miss the raw promotion. At ten *starts* with recovery that miss rate is 0.82¹⁰ = **13.74%**. The sixth win condition reduces it to **0.055%**. Even perfect protection against unlucky rolls cannot save someone who loses the only ticket first. Replacing the guaranteed return with a simple upgrade would also consume the last source ticket on a first promotion.

| First promotion, 20-start horizon | Median / 90th / 95th start | Median / 90th / 95th minute |
| --- | --- | --- |
| Free basic | 1 / 1 / 2 | 8.5 / 8.5 / 13 |
| One or spare, either roll | 5 / — / — | 42.5 / — / — |
| Three, raw | 4 / 13 / — | 34 / 106.5 / — |
| Three, sixth | 4 / 7 / 8 | 34 / 55.5 / 60 |
| Protected ± spare, raw | 4 / 12 / 16 | 34 / 98 / 124.5 |
| Protected ± spare, sixth | 4 / 7 / 8 | 34 / 55.5 / 56 |

Use 8 minutes per win, 4 per loss and 30 seconds preparation per start, solely for sensitivity. Accumulate each outcome's cost to the first promotion. Read quantiles on the whole starting cohort. A dash means insufficient cumulative mass within the horizon. Do not drop people who ran out or label an average among winners as a guarantee.

- **Correlated losses.** Start at 10% loss and use 55% after a loss and 5% after a win. The unconditional rate stays at 10%. Three starting tickets now run out by ten in **14.87%** of paths versus 7.02%. One ticket runs out in **43.28%** versus 65.13% because survivors disproportionately stay on winning streaks. With recovery and the sixth-clear bound, promotion by ten falls from **99.95% to 98.28%**. Independence can err in either direction.
- **Unavailable steps.** Closing the destination on starts 2–4 drops the protected arm's ten-start chance to **75.07%** raw and **94.85%** with the bound. With no destination it is zero. Guaranteeing a sixth *attempt* would improperly count those holds and failures.
- **Cost of recovery.** Restoring only I after losing II means earning II again. With independent attempts, uninterrupted I access and all links valid, the expected eligible wins are 5 raw or (1 − 0.8⁶) / 0.2 = 3.68928 with the bound. At 95% success and 8-minute wins, including the same failure and prep costs, that is **43.68 or 32.23 minutes**. At 85% and 9-minute wins it is **51.47 or 37.98**. The latter would need about 18% more expected value per clear to match throughput. Identical boss access per win favors the easier route. Compare an independently selectable practice fight with earned access before fixing any price.

The [probability check](../analysis/design/check_supply.py) propagates exact rational mass over balance, previous result, wins, eligible misses and prior depletion. It retains promotion hits while continuing the stock experiment. An independent enumeration integrates spare branches in integer fifths and computes first-hit probabilities from each win/loss prefix. All **49,152** weighted histories match for first empty, first promotion and time through ten starts across six arms, two failure models, two protection settings and two availability calendars. Closed-form binomial checks cover fixed reserves and uninterrupted recovery through twenty. These are synthetic histories, with no player telemetry.

## One player, ten starts

The [loop check](../analysis/design/check_supply_loop.py) uses the same itinerary for every arm. Assume independently approved base material cards, an eligible post-Umbra player, a separate free practice card and no retry of a running instance. These assumptions are false for live admission today. Practice uses [Sizlek](data/bosses.json), internally `MiddleBoss_Sizlek_DualDagger_50801`, to compare one short dodge after the second blade with breaking contact and returning. Both the attack cue and the usefulness of a gear change require testing. No boss reward is priced.

For the illustrated arm use protected access, spares and the sixth eligible clear. All ordinary promotion draws miss. The spare draw hits only on 6, 8 and 9. A ticket is spent at start and the table shows balances **after** settlement. The number in the last column excludes unconfirmed units and counts cumulative deliveries even after crafting.

| Start | Selection and consequence | I / II held | I misses | Components confirmed |
| --- | --- | ---: | ---: | ---: |
| 1 | I Stonemire · Dispatch. Last leader falls. Wait only for actual departures. Seal I. Component ×1 unconfirmed. | 1 / 0 | 1 | 0 |
| 2 | Optional Sizlek practice. Dodge early, miss the opening and lose. The normal map balance stays intact. | 1 / 0 | 1 | 0 |
| 3 | I Dispatch with a hypothetical optional investment. Final loss. Spend the last ticket and the investment. | 0 / 0 | 1 | 0 |
| 4 | Plain I recovery. Same marked packs, fresh run identity. Leave after the last escort departs. Component ×1 confirmed. | 1 / 0 | 2 | 1 |
| 5 | I Stone Altar · Crossroads. The player takes a scale for a second loadout. A 295-second win counts. Withhold this pairing for future review. | 1 / 0 | 3 | 1 |
| 6 | I Dispatch. Component ×2 confirmed. Now try the boot recipe with the other inputs already acquired. | 2 / 0 | 4 | 3 |
| 7 | New Sizlek practice after crafting. Re-enter without another map. Test the new approach, confirm one boss death and close only this mission. | 2 / 0 | 4 | 3 |
| 8 | I Dispatch. Component ×1. Banking the spare permits another invested attempt. | 3 / 0 | 5 | 4 |
| 9 | I Dispatch. Component ×1. Discard one surplus spare. Sixth eligible clear adds II independently. | 3 / 1 | 0 | 5 |
| 10 | II Sunrise · Broken Ranks. Attack the raiders, let surviving soldiers depart, resolve the last pact. Return II. First eligible III miss. Component ×1 unconfirmed. | 3 / 1 | 0 | 5 |

Seven ordinary clears produce seven closed item decisions, two uncertain. One ordinary loss, a boss loss and a separate boss victory produce no ordinary item request. The free control and three-starting-ticket arm with the bound can follow all ten. One and spare without recovery stop before start 4. Protected without a promotion bound can replay I but cannot take the intended tenth start. **Never silently replace that start with I.** If practice instead required a newly earned opportunity, losing it immediately after 2 could preclude a second test until another ordinary clear. A boss attempt under [#22](https://github.com/alkimiya-works/celestial-path/issues/22) would keep the same mission and frozen selection. Start 7 is a new [#41](https://github.com/alkimiya-works/celestial-path/issues/41) authorization.

**What was gained?** [The prior recipe study](https://github.com/alkimiya-works/celestial-path/blob/12d675586ef77a3411da4d810b4f6faf2ed0f300/design/REWARD_RESEARCH.md) identifies three `Item_gimmick_attach_mechanical_powerplant_0001`, one `Item_Kuku_Pot_02` and one `Item_gimmick_puzzle_antumbra_tokamak_02_parts21` for `JumpUp_Boots_0`. Require the natural recipe, service, usable charge and sealed state. Test the resulting `JumpUp_Boots` on the approach, with the old loadout as a control. There is no demonstrated mobility advantage here. At 8 minutes per ordinary win except start 5, 4 minutes per ordinary failure, 90 seconds per practice and 30 seconds per start, the third confirmed ingredient arrives at **37 min 25 s** and ten starts take **64 min 55 s**, excluding crafting, travel and loading. These are budget examples. A late delivery cannot move a completed craft into an earlier attempt.

The scale at 5 could instead support a concurrent refinement if the player already has +9 Visione and an Abyss Artifact. Extraction can erase demand. For a fully equipped player the fourth and fifth components may have no value. They could skip the optional stake and use I for the II opportunity alone. Compare spending the same time practising the single encounter or choosing between the open flank at Sunrise and a tighter pact on Abyss 0089. If these players repeat only the shortest I, the proposed rewards and access have failed to sustain route choice. Test a visible choice of next location or elite matchup before adding permanent power. Global stat changes, equipment expansion and long-term progression remain outside this study.

### Shared high-tier comparison with #32

The same checker also replays [the ten starts in the revised reward study](https://github.com/alkimiya-works/celestial-path/blob/13412a4b4cc27a1c23d850ae9b33a55dbe8f9623/design/REWARD_LOOP.md#ten-starts-at-the-library) against the ordinary objective schedule. Begin with two V tickets and one IV. No spare, backstop or last-ticket recovery in this comparison. V Purge at 1–4 includes the lost investment at 2. The other three deliveries yield one Destruction III after hypothetical same-family fusion. IV Hunt at 5 supplies two components. Lose the separate practice mission at 6. IV re-entry at 7 brings the third component and a successful promotion roll of 12. Two IV Insight pieces at 8–9 could fuse into III. On 10 compare the supplied V repeat with a new practice authorization to retest the failed opening. Both leave **IV ×1 and V ×2**. The ordinary branch yields a spare Destruction I, eight ordinary delivery decisions in total and **79.51 minutes** including setup. The practice branch forgoes that spare and keeps seven ordinary decisions. It assumes a separate new admission. The check does not award it. No socket delivery or fusion is approved.

### Ordinary endings and pace

The [#28 v3 proposal](https://github.com/alkimiya-works/celestial-path/blob/4c5abd722d171acf8f209a5d62d51f08eee897b0/design/OBJECTIVES.md#draw-and-replay) selects **six groups of four** already in the waves, one in each of the first two chapters and two in each later chapter. The checker independently rebuilds all six route digests and their seed 17 effect draws, including one pact per Twisted chapter. For start 1 here, seed 73 marks Dispatch fight 5, group 1 with **Fleet Script**. Meet the faster approach from an open lane. Fight 14, group 1 has **Chorus**. Draw a member out before the linked group reaches you. Losing start 3 preserves that start's selection into 4.

Both effects are unapproved. Give a marker, plain-language cue and unaffected control before damage. Bind the selection to the card revision and pack identities and exclude unsupported combinations. A leader role or different formation alone proves no effect. The script draws labels only. A missing capability holds the card. There is no separate elite payout, boss request or bonus for killing optional survivors.

For the shortest synthetic paths, all designated targets except the last engage and are killed by the player. A last confirmed fall before contact contributes one death and zero contacts or personal kills. A duplicate adds nothing. An actual exchange with a later survivor would count as a contact. Use new bound identities on each attempt. Ensure each local goal, all required departures, requests and cleanup have resolved before advancing. A missing target, withdrawal in place of a death, pending departure or simultaneous stop cannot settle a win. [#24](https://github.com/alkimiya-works/celestial-path/issues/24) still owns recovery for unresolved targets.

| Schedule | Deaths / departures / contacts / player kills in fixture | Fast / typical active seconds, estimated | Stress / 5% less time, estimated |
| --- | --- | ---: | ---: |
| Purge / Hunt / Twisted, normal schedules | Timing comparison only | 348.08 each / 476.10, 536.55, 550.50 | 276.12 / 262.31 |
| Crossroads | 260 / 0 / 259 / 259 | 380.25 / 519.00 | 301.86 / 286.77 |
| Dispatch | 262 / 38 / 261 / 261 | 383.18 / 559.95 | 304.20 / 288.99 |
| Broken Ranks | 260 / 40 / 259 / 259 | 380.25 / 567.00 | 301.86 / 286.77 |

Subtract the old 8 fast or 23.3 typical boss seconds once. Stress already used zero boss seconds, two pre-contact deaths and 60% of 1.95 seconds per remaining required target. Credit no extra time to elites. The illustrative 295-second clear tests fast victory separately. For future admission measure **at least 300 active seconds** and prefer **100–300 distinct opponents actually engaged**. Exclude waits, binding, loading, cleanup, menus and return. No HP padding or withholding an earned win. Test materially different pursuit, sight lines and mix under the fastest build before reconsidering a short card. No ordinary timing or population target is assigned to the separate boss.

## When the Atlas must stop

- **Before a draw.** Both II sites and both schedules require selective departure and Electrical Component for their material offers. All 128 site subsets × four availability combinations per configuration agree. Without either proof the material route reaches at most I. With component alone missing, a separately approved Sunrise Destruction or Abyss 0089 Insight could reach III. IV would still require independent Red Mountain Insight proof. No socket can repair missing departure support at II. Neither a new II Purge nor an old boss pairing supplies approval. [#35](https://github.com/alkimiya-works/celestial-path/issues/35) needs an independently tested ordinary objective and reward, including evidence for the same site at that tier.
- **Between attempts.** A destination revoked before settlement freezes even the fifth miss. If II becomes unavailable after a ticket was earned, retain it as held. Revalidate every saved card at load and Enter under [#36](https://github.com/alkimiya-works/celestial-path/issues/36). The study mutates content, edition, effect revision and eligibility at each check. Reject a mismatch before travel, stake, attempt or ticket debit. A changed site cannot inherit another's evidence. A prior seal survives. If no site is eligible, display the reason and exit.
- **During a run.** Never issue recovery merely because the provisional balance is zero. Retry only on explicit #22 authorization, with the same run and a new attempt identity. In the test a stopped attempt is retried once, then abandoned. Ten additional deliberate losses at zero produce no seals, extra stock, progress, item requests or restored investment. Reject old callbacks, wrong mission kinds and duplicate terminal submissions. A successful retry must settle only once.
- **On delivery.** Require all offered outcomes and [#38](https://github.com/alkimiya-works/celestial-path/issues/38) prerequisites before entry. Later uncertainty under [#33](https://github.com/alkimiya-works/celestial-path/issues/33) cannot revoke an earned seal or justify a second payment. Show only attributable units. A refusal or a missing grant is not a crafting input. Never retry via an automatic ground drop.
- **On reload.** The duplicate test uses an in-memory copy, with no disk or game access. Reopening a valid preview cannot redraw. An interrupted active run with lost evidence must be quarantined, with no presumed success or mint. A backup made before a spend can resurrect a balance even if rotating the epoch rejects stale callbacks. A backup made before settlement can also lose a deserved return. Preserve suspect generations and hold uncertain spendable balances until reconciled. Decide how to restore access separately. An external profile cannot prove exactly-once delivery to the game inventory or prevent users restoring every local copy.

### CHII handoff and moving inputs

| Owner | Missing decision or evidence |
| --- | --- |
| #17, #36, #37, #40 | Require one terminal rule. Check the ordinary route digest, locked mode, seed, six ordered marks, resolved encounter order, supported combinations and approval revision. Preserve a stale preview without spending. Supply rejection reasons, same-update stop priority and evidence for confirmed leaves. Check a changed eligibility set again at commitment. |
| #20, #22 | Decide how to serialize one entry debit, a retry authorization, a final result and separate recovery eligibility. Define how to suspend uncertain spending after rollback. A stale callback must never recreate a ticket by replaying history. |
| #19, #33, #38 | Join an ordinary reward directly to the approved plan and one run identity. Use mission kind and unique run for settlement across all attempts. Distinguish confirmed, partial, refused and unknown delivery. Keep external settlement independent of item receipt. |
| #35, #41, maintainer | Identify the first independently viable II card, confirm whether basic access protects a tier after loss and compare earned practice with immediate re-entry. Only the maintainer can measure real engagement, active time and the value of a changed build. |

**Snapshot on 2026-12-13.** Local HEAD, origin/dev and remote dev all matched `fef72d58c28384f9462bfb3943732425522f2194` with no base delta. The following moving PRs targeted dev, were open and returned empty check, review and comment lists when examined. Empty checks imply no CI evidence. Reconcile any new heads before using their results.

| Input and exact head | Reused offline | Must be replaced or rechecked |
| --- | --- | --- |
| [#28](https://github.com/alkimiya-works/celestial-path/pull/28) · `4c5abd722d171acf8f209a5d62d51f08eee897b0` | Ordinary terminal, v3 pack recipes, six seeded groups, roles and timing | Effect support, readability and departure evidence |
| [#31](https://github.com/alkimiya-works/celestial-path/pull/31) · `a249d5ce7d1e8aaf6b775e04354ae6a02f2a4228` | Route durations and stress estimates | Leader-only elite count, boss bands and timing |
| [#32](https://github.com/alkimiya-works/celestial-path/pull/32) · `13412a4b4cc27a1c23d850ae9b33a55dbe8f9623` | v4 ordinary site, tier and objective offers, odds and shared ten starts | Proof of all outcomes, eligibility and usable receipts |
| [#34](https://github.com/alkimiya-works/celestial-path/pull/34) · `db193044f794e2545f852768b34a4a1ce6d94cf2` | Seven named sites and 14 held schedules | Grounded entry, wave turnover, elite visibility, pace and independent reward validation |

During this study #28 moved from `6eabc27280bb4dcf14d84da3d5fba3cb8009ee60` and #32 moved from `12d675586ef77a3411da4d810b4f6faf2ed0f300`. The old [Atlas checker](../analysis/design/check_atlas.py) deliberately still uses both historical inputs. Never migrate an old boss-bound preview to these new rules automatically. The newer objective and reward drafts agree on the ordinary ending. The tier and site snapshots still require independent reconciliation.

Run from the repository root with those Git objects present. All commands read only local study inputs. The first checks the preserved boss-bound fixtures, the second checks supply distributions, the third exercises the proposed ordinary ending and held dependencies.

```text
python -IB -X utf8 analysis/design/check_atlas.py
python -IB -X utf8 analysis/design/check_supply.py
python -IB -X utf8 analysis/design/check_supply_loop.py
```

The [v0 engine contract](ENGINE_CONTRACT.md) and [PoC 2 report](../reports/poc2-live-verification-2026-12-12.md) support the small historical control. No full ordinary run, independent boss mission, circulating balance, delivery or recovery was enabled or tested in game.
