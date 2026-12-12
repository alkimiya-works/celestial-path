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
| 2 | Open Sunrise with the last II. Abandon without a seal. Keep any confirmed Star Remnants. | 0 / 0 | Return to The First Gap at Stone Altar. No same-tier rescue. |
| 3 | Lose at Stone Altar. Basic I still costs zero. | 0 / 0 | Play any eligible I. No stock was minted. |
| 4 | Seal I, miss the extra II roll. | 0 / 0 | Revisit I or choose another eligible I. |
| 5 | Seal I and hit II. | 1 / 0 | Preview Sunrise. A revoked card cannot spend that II. |
| 6 | Seal Sunrise. The same-tier and next-tier draws both hit. | 1 / 1 | Choose Icemoor again or bank III and use II. |

A second fixture starts with no spare II and goes directly from step 1 to basic I. To find a source, check the requested tier for an unlocked eligible card, then walk down one tier at a time while stock is zero. Stop at the first playable source. If any intervening tier has no eligible card, show that precise break. Do not route around it. If II and III are empty and selective withdrawal is missing, even endless eligible I wins cannot restore III. A separately reviewed socket at II can bypass a component hold only after the player chooses it. It cannot replace selective withdrawal. See [per-card outages](ATLAS.md#where-the-chart-stops).

Boss stock belongs to [#41](https://github.com/alkimiya-works/celestial-path/issues/41). In the fixture a lost practice opportunity decrements only that counter. An ordinary clear, loss or revival never consumes boss stock. Practice access and its rewards remain open.

## How long can recovery take?

**Sensitivity comparison only.** These elapsed budgets are independent test inputs. No rate comes from the density controls. No active duration has been established. Start just after losing the last III. Stop at the first usable III replacement, before opening it. Start at II with one remaining II ticket, or at basic I with neither. Assume connected, always eligible cards, independent final successes after aid, 8 minutes per seal, 4 per loss and 30 seconds per start. Those budgets include no extra travel, loading, crafting or boss detour. One step is a whole run. Independent test draws on success give a same-tier replacement at II and a separate promotion at I or II. No fallback or guaranteed number of tries.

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

## Offline coverage

The [topology test](../analysis/design/check_supply.py) removes sites, schedules, layouts, editions and shared dependencies. The [opening replay](../analysis/design/check_supply_loop.py) covers all 48 held choices and four combinations of same-tier and higher-tier hits per choice. It interrupts each after admission, tries an empty destination pool and repeats recovery from I through V. The [profile test](../analysis/design/check_atlas_profile.py) exercises the six-step loss example and independent boss loss. All approvals and rolls are synthetic.

| Zero-based layout index | Ticket debit per valid start | Choices |
| ---: | ---: | ---: |
| 0 | 0 | 8 |
| 0 | 1 | 20 |
| 1 | 1 | 16 |
| 2 | 1 | 4 |

Every refusal costs zero, including an unsafe landing, stale proof and all 48 same-risk substitutions. On a fresh profile and after losing V with no reserves, hold both Tier I roots. Show the [retreat problem](ATLAS.md#where-the-chart-stops) and retain all prior progress. Reopen each root one choice at a time in the test. Free I becomes available again. Only a seal with a successful promotion draw and eligible II earns a II ticket. Never switch editions to hide a break.

## Historical counterfactuals

The [earlier study](https://github.com/alkimiya-works/celestial-path/blob/37ddca2803f0629e4510b01b3c33ac0b00f7f63b/design/ATLAS_SUPPLY.md#historical-counterfactuals) preserves the versioned comparisons, cap, spare, free paid tiers and protected last-ticket simulations. These are retired controls. No previous script or Git object participates in the current checks. The unapproved fourth-success guarantee trial in #46 is also separate from the geometric promotion comparison above.
