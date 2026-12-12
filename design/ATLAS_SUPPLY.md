# Earning the next Starpath

**[Owner decision · 2026-12-13](https://github.com/alkimiya-works/celestial-path/issues/16#issuecomment-7654562482).** Basic Tier I entry costs nothing. Above I, opening a valid new Starpath consumes one ticket of that tier, including the last. A final loss or voluntary abandonment leaves it spent. Earn a new one from below. There is no free same-tier rescue. [Revival](https://github.com/alkimiya-works/celestial-path/issues/22#issuecomment-7654530184) continues the same run.

## How a ticket becomes usable

Three questions determine the button on the [Atlas](ATLAS.md). Has the player unlocked that location? Does this precise card pass current checks? Can the player afford the admission and any separately chosen investment? Show each answer. A ticket can exist with no eligible destination. Keep it visible and unspent. A free root with no safe approved card is a dead end too.

**Proposal for testing.** Pool tickets by ordinary tier across unlocked locations. A successful seal can replace the spent ticket at II–V and independently award one at the next tier at I–IV. Apply the seal before checking successor links. Require an eligible card in the current content and approved pool at the destination for each award. Record each hit or miss once, with the destination evidence. Do not bank an unavailable roll or substitute a different card. No I stock, VI roll, automatic conversion, spare, pity counter or inventory item in this comparison. At V a second seal can replenish stock and count as another completion without opening another tier. The owner has chosen **no yield or probability**.

**Cost and credit.** A preview is free. Charge only the selected opening once. Keep an optional Star Remnant investment separate. A held card consumes neither. The [profile replay](profile-schema.md#worked-records) starts at 10, spends 4 and confirms 2. A revival, duplicate event, final failure or abandonment leaves 8. A separate successful branch with a 6-unit sealing bonus ends at 14 once. Keep ordinary drops and the eligible single vanilla completion request separate. An unconfirmed receipt changes neither branch. All numbers are tests.

## Losing the last III ticket

Assume previously earned seals through II and independently approved material schedules. The example names the only available II source in this test, Sunrise. With both II sites eligible the player could also choose Abyss 0089. **No entry is live today.**

| Step | Action | II / III held afterward | Next choice |
| --- | --- | ---: | --- |
| 1 | Open The Empty Watch at Icemoor with the last III. Revive near the same group, then exhaust aid and fail. | 1 / 0 | Try Borrowed Colors at Sunrise. The Icemoor seal prerequisite stays earned. |
| 2 | Open Sunrise with the last II. Abandon after earning Star Remnants. | 0 / 0 | Return to The First Gap at Stone Altar. No same-tier rescue. |
| 3 | Lose at Stone Altar. Basic I still costs zero. | 0 / 0 | Play any eligible I. No stock was minted. |
| 4 | Seal I, miss the extra II roll. | 0 / 0 | Revisit I or choose another eligible I. |
| 5 | Seal I and hit II. | 1 / 0 | Preview Sunrise. A revoked card cannot spend that II. |
| 6 | Seal Sunrise. The same-tier and next-tier draws both hit. | 1 / 1 | Choose Icemoor again or bank III and use II. |

A second fixture starts with no spare II and goes directly from step 1 to basic I. To find a source, check the requested tier for an unlocked eligible card, then walk down one tier at a time while stock is zero. Stop at the first playable source. If any intervening tier has no eligible card, show that precise break. Do not route around it. If II and III are empty and selective withdrawal is missing, even endless eligible I wins cannot restore III. A separately reviewed socket at II can bypass a component hold only after the player chooses it. It cannot replace selective withdrawal. See [per-card outages](ATLAS.md#where-the-chart-stops).

Boss stock belongs to [#41](https://github.com/alkimiya-works/celestial-path/issues/41). In the fixture a lost practice opportunity decrements only that counter. An ordinary clear, loss or revival never consumes boss stock. Practice access and its rewards remain open.

## How long can recovery take?

**Offline estimates.** Start just after losing the last III. Stop at the first usable III replacement, before opening it. Start at II with one remaining II ticket, or at basic I with neither. Assume connected, always eligible cards, independent final successes after aid, 8 minutes per seal, 4 per loss and 30 seconds per start. Those budgets include no extra travel, loading, crafting or boss detour. One step is a whole run. Independent test draws on success give a same-tier replacement at II and a separate promotion at I or II. No fallback or guaranteed number of tries.

| Final success | Extra tier on seal | II return on seal | Start | Mean starts | Mean min | Variance min² | SD min | 90th min | Still missing after 10 starts |
| ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 90% | 20% | 100% | II | 8.64 | 70.00 | 6,339.44 | 79.62 | 171.0 | 27.51% |
| 90% | 20% | 100% | I | 14.20 | 115.00 | 7,971.94 | 89.29 | 230.5 | 52.27% |
| 90% | 40% | 100% | II | 3.55 | 28.75 | 807.05 | 28.41 | 64.0 | 5.67% |
| 90% | 40% | 100% | I | 6.33 | 51.25 | 1,117.05 | 33.42 | 94.0 | 13.94% |
| 90% | 20% | 80% | II | 13.09 | 106.00 | 15,601.44 | 124.91 | 268.5 | 40.70% |
| 90% | 20% | 80% | I | 18.64 | 151.00 | 17,233.94 | 131.28 | 321.0 | 60.78% |
| 70% | 20% | 100% | I | 29.59 | 216.02 | 38,337.21 | 195.80 | 471.5 | 74.20% |

At 20% promotion the empty-stock player can spend nearly four hours before the 90th percentile. Doubling promotion saves 63.75 minutes on average and reduces variability. Reducing the same-tier rate to 80% sends some successful II players back to I. At 70% final success, the 20% promotion arm averages over three and a half hours. **Review with CHII** how often players should revisit lower tiers before choosing rates. Measure whether an invested run still beats a basic one per total minute including recovery, and whether abandoning a profitable first group beats sealing [under #39](https://github.com/alkimiya-works/celestial-path/issues/39).

The [recovery check](../analysis/design/check_recovery.py) solves the first and second moments for states I and II. On failure return to I. On I success either stay or reach II. On II success a promotion ends the wait, otherwise retain II only on a replacement hit. For step cost `c` and next state `j`, average `c + mean[j]` and `c² + 2c × mean[j] + second[j]`. Subtract the squared mean for variance. Independently propagate half-minute probabilities to residual mass below 10⁻¹⁴, compare both moments and read quantiles. An unavailable link has no finite recovery estimate while held. A deadline, exact yield and production success distribution remain unspecified.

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

These versioned sources provide comparisons only. They establish neither a general same-tier refund nor any Celestial Path odds. The transition rates and elapsed budgets above are local test inputs.

## Historical counterfactuals

**Superseded study v1.** The tables below and the [probability](../analysis/design/check_supply.py) and [ten-start](../analysis/design/check_supply_loop.py) scripts preserve the earlier investigation. Free admission above I, paid I, same-tier protection after loss, retrying a stopped attempt, spares, caps and forced promotions are **counterfactuals only**. The study uses its original #28 4c5abd7, #31 a249d5c, #32 13412a4 and #34 db19304 objects. It does not govern current admission, revival or profile recovery. Compare the [new pins and timing rules](ATLAS.md#review-inputs).

| Unapproved test arm | Admission and settlement for a new ordinary run |
| --- | --- |
| Free basic | Any otherwise eligible unlocked basic route. A seal immediately opens eligible successors. No ticket stock or promotion lottery. Optional investment can still be lost. |
| One | Start with one I ticket. Commit one at first entry. Return one at the played tier on success. On final loss or abandonment return nothing. |
| Three | Same rule with three starting tickets at the tested tier and no replenishment beyond ordinary replacement. This isolates the size of a finite buffer. |
| Spare | One starting ticket. Independently add a second same-tier ticket on 20% of clears. Cap each tier at three. Discard visible excess without exchange, credit or another roll. |
| Protected, with or without spare | After losing the last ticket, allow one uninvested basic start at that previously funded tier whenever an eligible basic route exists. Repeated loss leaves that permission available at zero. A win restores one ticket. No bankable gift on loss. No recovery at a never-funded tier. |

All ticket arms test a **separate 20% extra ticket at the next tier** after a committed ordinary win. Apply the new seal before checking direct successors. Require at least one currently eligible destination in the chosen pool and room at that tier. Preserve existing tickets if they later become unusable. A closed destination or full balance pauses the test with no draw, no stored entitlement and no change to the miss count. A successful draw resets that tier's count. The protection variant forces the sixth eligible success after five misses. Loss, abort, reloading, switching location, a boss result and a held opportunity never advance it. V has no promotion roll. These are comparison conventions only.

**Counterexamples.** Letting the player use a recovery card at any unlocked tier would bypass the very first II roll. Giving an easier slate or freely rerolling on failure could make deliberate loss optimal. Keep the same underlying selection for the same site across loss, release it on a committed clear and recheck it whenever the inputs change. Compare a recovery route of equal base difficulty with no restored stake or premium. If withholding the stake makes an essential route impossible, recovery is conditional. The seven-site proposal has only higher-risk layouts at IV and V. A rule demanding a standard-risk layout there would strand the player. A basic entry must either allow the site's independently approved intrinsic risk or show a hold. It cannot invent an easier version.

### Finite-horizon results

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

### One player, ten starts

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

The same checker also replays [the ten starts in the historical reward study](https://github.com/alkimiya-works/celestial-path/blob/13412a4b4cc27a1c23d850ae9b33a55dbe8f9623/design/REWARD_LOOP.md#ten-starts-at-the-library) against the ordinary objective schedule. Begin with two V tickets and one IV. No spare, backstop or last-ticket recovery in this comparison. V Purge at 1–4 includes the lost investment at 2. The other three deliveries yield one Destruction III after hypothetical same-family fusion. IV Hunt at 5 supplies two components. Lose the separate practice mission at 6. IV re-entry at 7 brings the third component and a successful promotion roll of 12. Two IV Insight pieces at 8–9 could fuse into III. On 10 compare the supplied V repeat with a new practice authorization to retest the failed opening. Both leave **IV ×1 and V ×2**. The ordinary branch yields a spare Destruction I, eight ordinary delivery decisions in total and **79.51 minutes** including setup. The practice branch forgoes that spare and keeps seven ordinary decisions. It assumes a separate new admission. The check does not award it. No socket delivery or fusion is approved.
