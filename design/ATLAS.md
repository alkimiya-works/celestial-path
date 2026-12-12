# The Celestial Atlas

**Draft for [#16](https://github.com/alkimiya-works/celestial-path/issues/16). Seven sites, 14 whole schedules, 28 schedule and edition pairs, zero live offers.** Every journey and quote below assumes simulated approvals. [The chart](data/atlas.json) describes progression. The [profile](profile-schema.md) records it outside the campaign.

**Open decision.** How a player obtains a new Forbidden Chronicle at an unlocked site remains undecided. The examples start with independently authorized plan requests. Unlocking a destination qualifies it for consideration. It does not authorize a run. A retry, if allowed by [#22](https://github.com/alkimiya-works/celestial-path/issues/22), belongs to the same run.

## From the Library to the last landing

After Umbra, Alustin opens the Atlas at two accounts of a raid. In one, four missing figures leave a gap in a line of bandits. In the other, White Crow can still read the names of three leaders. Choose between buying room to retreat and finding a leader who can give up a flank.

Read each column as a tier. **One clear in a column opens every connected site in the next.** Either I opens both II sites. Either II opens Icemoor.

```text
 I                      II                   III           IV              V
 Stone Altar ─┐      ┌─ Sunrise ────┐
              ├─ OR ─┤              ├─ OR ── Icemoor ──── Red Mountain ── Abyss 0009
 Stonemire ───┘      └─ Abyss 0089 ─┘
```

| Tier and region | Chronicle and site | Objective · final boss | R / S (m) · risk | Material | Socket (separate review) | Final odds (%) |
| --- | --- | --- | --- | --- | --- | --- |
| I · Pywel field | The First Gap · Stone Altar | Purge · Sizlek | 12 / 2.5 · standard | Scale | Destruction | 93 / 6 / 1 |
| I · Pywel ruins | Names in the Mire · Stonemire | Hunt · Walter Lanford | 12 / 2.5 · standard | Component | Insight | 88 / 10 / 2 |
| II · Pywel field | Borrowed Colors · Sunrise | Twisted Chronicle · Walter Lanford | 14 / 2.5 · standard | Component | Destruction | 79 / 18 / 3 |
| II · Abyss | The Short Way Back · Abyss 0089 | Twisted Chronicle · Sizlek | 10 / 2.5 · standard | Component | Insight | 79 / 18 / 3 |
| III · Pywel ruins | The Empty Watch · Icemoor | Purge · Bradie Gu | 12 / 4 · standard | Scale | Destruction | 79 / 18 / 3 |
| IV · Pywel stronghold | The Wrong Standard · Red Mountain | Hunt · Gregor | 10 / 4 · higher | Component | Insight | 59 / 33 / 8 |
| V · Abyss | The Last Landing · Abyss 0009 | Purge · Priscus | 15 / 5 · higher | Scale | Destruction | 57 / 35 / 8 |

Read each row as four **held proposals**. Normal and its alternate each need their own whole-route pass. Each version has two independent reward editions. The displayed odds apply to **one** edition, either ×1 / ×2 / ×3 of Aeserion's Scale or Electrical Component, or one piece of the listed socket family at rank I / II / III. The minimum on a committed clear is one unit in the selected edition. Neither the draw nor delivery is known in advance. Socket review and loose equipment grants are not authorized. [Offer evidence](https://github.com/alkimiya-works/celestial-path/blob/12d675586ef77a3411da4d810b4f6faf2ed0f300/design/REWARD_RESEARCH.md)

Each `site` is a stable design ID joined by name to one `sites[].id` in the [survey](https://github.com/alkimiya-works/celestial-path/blob/db193044f794e2545f852768b34a4a1ce6d94cf2/design/data/tilesets.json). Use its `name` and provisional `region`. Pywel and Abyss group landmarks visually. Lines on the canvas show progression, never travel routes or campaign dependencies. A seal belongs to the site at its tier, independent of the edition and variant used for that clear.

### A first journey on base content

Assume all normal material pages pass in `RoguelikeField` and the player has normal access to both upgrades. **The first choice is on opening the Atlas, zero prior clears.** A player with a +9 Visione and the other input needs a scale for refinement. Take Stone Altar. Sweep the first fork, turn toward the late group in the ring and finish with room to read Sizlek's second blade. Someone already refining elsewhere might start at Stonemire for a component toward Kuku Breeze-Step Boots. Step sideways to reveal the couriers, then cross Walter's line. Leave every recipe, other ingredient and service with vanilla.

- **First return.** Stone Altar opens both II destinations after one clear, projected **356.08 fast / 499.40 typical active seconds**. Time from menu to next choice also includes loading, setup and return. Measure it separately. Both II routes offer identical material odds. Sunrise gives more room to reach a flank and ends with Walter. Choose the tighter Abyss 0089 instead to turn inward through a pact and read Sizlek again. Try sparing the soldiers. The choice resets at each pact.
- **After II.** At Icemoor decide whether to pursue the outside bandit or turn back to avoid losing the next group. Leave a lane for Bradie's charge. Or revisit the missed Stonemire account to learn how dagger leaders and couriers split up before taking on the fort.
- **After III.** At Red Mountain leave an exit among the wide groups. A leader first can open that flank, but waiting couriers still have to fall. **After IV**, draw the distant packs inward on Abyss 0009. End the final sweep where you can reach Priscus on landing.
- **After V.** The route Stone Altar → Abyss 0089 → Icemoor → Red Mountain → Abyss 0009 seals five of seven sites in a projected **2,631.85 active seconds** at typical pace. Seek the two missed accounts or a missing upgrade input. On a repeat Hunt, take the courier group first instead and compare the retreat. Clearing a sealed site adds a history entry without opening an extra tier. Whether a fully equipped player would want more is an [open question](https://github.com/alkimiya-works/celestial-path/issues/39).

### What the route covers

These projections join [objectives v2](https://github.com/alkimiya-works/celestial-path/blob/6eabc27280bb4dcf14d84da3d5fba3cb8009ee60/design/OBJECTIVES.md) and [tiers v2](https://github.com/alkimiya-works/celestial-path/blob/a249d5ce7d1e8aaf6b775e04354ae6a02f2a4228/design/data/tiers.json) by exact `id` and `variant`. Every trial includes **Opening → Pressure → Turn → Final approach → one boss**. Pack counts exclude the boss. Times include it once.

| Objective · schedule | Fights | Planned primaries | Min target deaths / max withdrawals | Projected contacts fast / typical | Active seconds fast / typical | Combined stress seconds |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Purge · normal | 23 | 238 | 238 / 0 | 238 / 238 | 356.08 / 499.40 | 276.12 |
| Purge · Crossroads | 26 | 260 | 260 / 0 | 260 / 260 | 388.25 / 542.30 | 301.86 |
| Hunt · normal | 28 | 300 | 238 / 62 | 238 / 269 | 356.08 / 559.85 | 276.12 |
| Hunt · Dispatch | 28 | 300 | 262 / 38 | 262 / 281 | 391.18 / 583.25 | 304.20 |
| Twisted Chronicle · normal | 28 | 300 | 238 / 62 | 238 / 269 | 356.08 / 573.80 | 276.12 |
| Twisted Chronicle · Broken Ranks | 28 | 300 | 260 / 40 | 260 / 280 | 388.25 / 590.30 | 301.86 |

**Screen for [100–300 distinct contacts and at least 300 active seconds](https://github.com/alkimiya-works/celestial-path/issues/13#issuecomment-7651095768)** on ordinary and efficient runs. Count each bound primary's first evidenced live exchange once, even if later withdrawn. Request, binding, unseen withdrawal, death alone, dependents and boss add no contacts. Time only disjoint pack combat, purposeful movement outside combat and boss combat. Log placement, cleanup stalls, loading, search stalls, menus, idle and return separately. A configured deadline runs from the first pack request through transitions and the boss. No deadline is also valid.

**A fast win stands.** Two pre-contact deaths, 60% pack time, no movement credit and an immediate boss fall put each normal schedule at 276.12 s in the [stress test](https://github.com/alkimiya-works/celestial-path/blob/a249d5ce7d1e8aaf6b775e04354ae6a02f2a4228/design/TIERS.md#time-and-exposure). Even Crossroads and Broken Ranks fall below 300 with two more lost exchanges. Withhold a short pairing for investigation and test its alternate separately. Never add waits, extra fights, forced travel or health, or change the route in play. Projections establish no live pass.

### Access

[#23](https://github.com/alkimiya-works/celestial-path/issues/23) supplies post-Umbra completion from the [named quest and knowledge evidence](../RESEARCH.md#33-post-umbra-completion-keys-cp-q11-resolved). Require its confirmed result on every access and departure. Unknown or incomplete stays locked. The explicit INI sandbox override bypasses only this story check. Label sandbox visibly and keep test results isolated from normal progression. Never change campaign flags. Neither a prior unlock nor using the Celestial Astrolabe overrides the gate.

The Great Library of the Abyss is the primary hub. DLC adds Garden of Trials proximity to the **same** chart. The Astrolabe opens the overlay away from either hub. Return to the original `MainField` departure point. Hub activation and story detection still need live verification. [The overlay and item](ENGINE_CONTRACT.md#what-worked-in-game) have live evidence. DLC changes the source checks, including Red Mountain's phases. Satyros at III and Knight of Void at IV become candidates in the tier data only. No site here pairs them, no route requires DLC and no trial switches to `BossRushField`. Require separate approval for the active content configuration even for shared names.

## Reading a node

Use the [existing overlay](ENGINE_CONTRACT.md#what-worked-in-game) to pan, zoom and select nodes. Draw arrows and tier columns on the canvas. Label states in text. Keep a check mark for prior completion alongside a current hold. Highlight parents on selection. Put details and buttons in the side panel.

| State | Canvas and side panel | Action |
| --- | --- | --- |
| Story locked | **Defeat Umbra to open the Atlas** or **Story status unavailable**. Show the override banner when active. | Close. No planning or travel. |
| Locked | **III · The Empty Watch · Locked**. “Seal Borrowed Colors or The Short Way Back at II.” Show each parent's completion and hold. | Inspect the connected nodes. |
| Held route | **II · Borrowed Colors · Normal under review**. “This route finished too quickly in testing.” A verified landing and all turnover checks are also required. | Inspect other sites. Disable entry for the affected trial. |
| Held reward | **II · Material unavailable**. “Electrical Component crafting access unverified.” This can block an otherwise safe fight. | Show the missing proof. Never change editions to launch. |
| Available | **I · The First Gap**. Show the landmark, chapter goal, boss cue, possible modifiers and what sealing it would open. | Inspect a permitted card. No draw on focus. |
| Preview | Show the frozen schedule, distances, risk, expected duration, actual deadline if any, intended upgrade, minimum, final odds and delivery mode. | Compare, decline or enter the same valid plan. Show the reason instead of Enter if stale. |
| Completed | **I · Sealed**. Show prior clear and next connections even if now held. At V show **Last landing sealed** and sites left. | Inspect earlier eligible pages or history. |
| Return | **Rift sealed · The First Gap**. “Opened Borrowed Colors and The Short Way Back.” Show the receipt separately. Repeat visits show **Already sealed**. | Inspect openings. On final failure or abort show **Chronicle failed** or **Chronicle abandoned** with no new seal. |

If nothing qualifies show **No verified chronicles available** and the first blocking reasons. If only earlier ground remains available, identify it and the blocked tier. Keep history and Close. A held site grants no substitute credit. Losing eligibility after a clear never removes the clear or its unlocks.

### One page, two visits

**Simulated material preview.** You need three Electrical Components for the boots and already have access to the recipe and other inputs. Compare Sunrise's 18% double and 3% rare odds with the fort's 33% and 8%. The fort adds two modifier lines and a harder final read, with no guarantee of finishing faster.

> **The Wrong Standard · IV Hunt · Normal · Gregor**<br>
> Four chapters · 28 fights · 300 planned enemies · about 9 min 20 s active<br>
> Defeat 67 dagger leaders and 171 bola couriers. Up to 62 escorts can leave. Save stamina for the last thrust.<br>
> Folded · of the Loose Leaves · 10 m / 4 m · Higher risk<br>
> Kuku Breeze-Step Boots · Electrical Component · Automatic delivery attempt on clear<br>
> Minimum ×1 · ×1 59% · ×2 33% · ×3 8% · Nothing on failure

**Return.** Assume all required targets engaged, the player killed all 238, 62 escorts left and Gregor fell to his death. His confirmed terminal death commits one clear and opens V. Only then does the single independent reward draw of 59 select ×2. With attributable confirmation show **Electrical Component ×2 added · 0 → 2**. A regular result on a later successful delivery would supply the third. If evidence is ambiguous show **Delivery unconfirmed · Check inventory**. Keep the seal either way.

**Stale.** If ×3 loses proof before Enter, show **Material page held · Cannot verify the three-component outcome**. Keep all three probabilities frozen. Do not remove the rare result or substitute Insight. A hypothetical separately reviewed Insight page at the same site would promise **one** piece, rank I 59%, II 33%, III 8%. Losing evidence for even one rank blocks that whole page. No socket review or delivery is assumed.

## Planning contract

1. **Progress.** [#17](https://github.com/alkimiya-works/celestial-path/issues/17) reads `after_any` as direct incoming edges. Only I has no parents. Require one committed site clear of a listed predecessor at its exact previous tier. Recompute unlocks from durable clears before checking current eligibility. Visits, repeated I clears, kills and receipts never substitute for a II seal.
2. **One manual selection.** Show sites in chart order. Join the named [site trial](https://github.com/alkimiya-works/celestial-path/blob/db193044f794e2545f852768b34a4a1ce6d94cf2/design/TILESETS.md#availability-and-rewards) to its tier and boss band, its objective and the approved whole schedule. Iterate variants in the node's order, then material and socket for independent review. Select one eligible chronicle card with site, objective, variant, boss, edition and delivery mode fixed before preview. No extra random boss, schedule or edition. Neither a selector for untested alternates nor an acquisition path follows from this ordering.
3. **Expand.** Read `objectives[]` and `encounters` for `normal`. A named variant uses its entire `alternates.routes[]` entry with `alternates.encounters` added to the lookup. Keep chapter, encounter, pack and slot order, exact names, roles, rules, hostility and fresh identities on each repetition. Require independent [site and turnover evidence](#inside-the-run), a [boss pass](BOSS_PLAYTEST.md#disposition), safe return and [item access](https://github.com/alkimiya-works/celestial-path/issues/38) for this build and content. Empty allowlists, an unknown actor or an unproved outcome block the card.
4. **Draw one layout for all four chapters.** Follow [#31](https://github.com/alkimiya-works/celestial-path/blob/a249d5ce7d1e8aaf6b775e04354ae6a02f2a4228/design/TIERS.md#roll-once-before-entry). Meet tier prefix and suffix quotas, baseline 12 / 2.5 m for absent lines. Exclude Unfurled with Tight Binding. Require 9 ≤ R ≤ 16, 1.5 ≤ S ≤ 5, R − S ≥ 6 and R + S ≤ 20. Retain only exact approved whole-route pairs with eligible offers. Sort unique pairs by numeric radius then spread. Draw one uniform zero-based ticket among them. Empty list, invalid ticket or persistence failure means no entry.
5. **Freeze the quote.** Higher risk means R = 9, R − S = 6 or R + S = 20. Use [rewards v3](https://github.com/alkimiya-works/celestial-path/blob/12d675586ef77a3411da4d810b4f6faf2ed0f300/design/REWARDS.md#choose-before-entry) `boss_cards` by exact boss, edition and objective, then `weights_pct` by tier, band, risk and objective. The premium is already included. Require all three ordered names and amounts, final odds, natural acquisition, recipe or service access and charge, sealed state and campaign safety. One safe rank cannot validate a socket family. Exclude engineering controls. Only use an independently validated mode, including any preselected ground pickup in lootable `RoguelikeField`.
6. **Persist before showing.** Reopening, comparing, declining, changing hub or reloading the same request never rerolls. Use [both eligibility checks](profile-schema.md#two-checks-for-each-preview) before acting. Reject missing or changed inputs. Never transfer, spend or pay on a stale plan. Keep earned clears. At a committed final clear only, one uniform integer 0–99 selects a cumulative probability interval. No other roll or bonus.

**Ordering example.** The seven trials supply one pair each. With hypothetical approvals the fort's only ticket is 0 for (10, 4). In a separate sort test with three approved IV pairs, (10, 1.5), (10, 4), (14, 4), ticket 1 selects (10, 4). If it loses approval, ticket 1 would mean (14, 4). Block the old page. Neither of the other settings is a fort trial.

## Inside the run

Use [#28's execution order](https://github.com/alkimiya-works/celestial-path/blob/6eabc27280bb4dcf14d84da3d5fba3cb8009ee60/design/OBJECTIVES.md#from-selection-to-clear). Show chapter, fight index, local and route goals, pending departures and the next rule in overlay text without reopening the paused chart.

- **Purge** clears every bandit. Crossroads inserts three fights. **Hunt** requires every dagger leader and bola courier. Only the fallen leader's living escorts withdraw. Dispatch requires 70 leaders and 192 couriers. In `court` hide the zero courier counter.
- **Twisted Chronicle** requires 176 ordinary sweep deaths and twelve pacts. Broken Ranks requires 220 and eight. In each pact defeat one entire side, four or six, before withdrawing survivors. A 3/6 split on both sides keeps the pact active. Only pact soldiers use the scoped hostility override. Hunt and Twisted both require [#29](https://github.com/alkimiya-works/celestial-path/issues/29).
- **Safety.** Require [#30](https://github.com/alkimiya-works/celestial-path/issues/30) before any spawn, excluding blocked, unresolved, mount, mercenary and summon actors. Verify [#18](https://github.com/alkimiya-works/celestial-path/issues/18) cues and dependents. Use native stats, 150 ms intervals and one active encounter of 6–12 primaries within measured limits. [#37](https://github.com/alkimiya-works/celestial-path/issues/37) must verify cumulative capacity and peaks for living actors, outstanding requests, bodies and dependents. Check position and facing through issuance. A safe first placement cannot certify the second.
- **Turnover.** Require all bindings, local goal, confirmed deaths or withdrawals, no outstanding requests, safe cleanup and next placement. At Stone Altar a synthetic 23 m displacement plus 22.5 m for moving placement and pursuit exceeds 44 m of clear space. [Hold the next fight](https://github.com/alkimiya-works/celestial-path/issues/37#issuecomment-7651966914). Cancel unsafe work, reconcile actors and offer Abort. Never chain through a missing bind, unexplained disappearance, unreachable target or unconfirmed leave. [#24](https://github.com/alkimiya-works/celestial-path/issues/24) owns missing targets.
- **Credit.** Track run, attempt, encounter, pack, slot and spawn instance. [Confirmed active target deaths](https://github.com/alkimiya-works/celestial-path/issues/13#issuecomment-7647002535) count once regardless of killer. A fatal fall before contact earns neither a contact nor a personal kill. Only confirmed player attribution earns a kill. Ignore stale events, children, withdrawals and cleanup. Apply abort, player death, timeout and declared boundary failure before same-update progress in that order. A warning alone allows play. [#22](https://github.com/alkimiya-works/celestial-path/issues/22) controls failure and retries. A retry, if authorized, uses a new attempt ID under the same run and frozen card.
- **Finish.** Only the final settlement permits one boss. Only its bound, confirmed terminal death commits success. No payment for intermediate fights, chapters, stopped attempts or failed runs. Close one request before dispatch. Never retry from history, callbacks, recovery or return. [#33](https://github.com/alkimiya-works/celestial-path/issues/33) distinguishes confirmed receipt from refusal and uncertainty. Never switch to a drop after an ambiguous result.

## Where the chart stops

**Synthetic evidence only.** The [checker](../analysis/design/check_atlas.py) creates isolated hypothetical passes in memory, including a symbolic settled transform, a whole-route pass, independent per-edition proof and all outcomes. Base and DLC trials are separate. No synthetic evidence enters `live_approvals`. Start fresh, assume separately authorized requests, remove the listed inputs and read the highest **cleared** tier. In the last column each socket page is a separate possible selection with hypothetical evidence. There is no automatic fallback.

| Removed | Materials only | Both editions in the fixture |
| --- | --- | --- |
| Nothing | V | V |
| Stone Altar alone or Stonemire alone | V | V |
| Sunrise alone or Abyss 0089 alone | V | V |
| Icemoor or Bradie Gu | II | II |
| Red Mountain or Gregor | III | III |
| Abyss 0009 or Priscus | IV | IV |
| Sizlek alone or Walter alone | V | V |
| Hunt only | III | III |
| Twisted only | I | I |
| Purge only | II | II |
| Electrical Component | I | V |
| Selective withdrawal | I | I |
| Electrical Component and selective withdrawal | I | I |
| Aeserion's Scale | II | V |
| All admissions, as today | None | None |

**Minimum blockers for [#35](https://github.com/alkimiya-works/celestial-path/issues/35).** With materials alone, losing Electrical Component removes Stonemire, **both variants at both II sites** and Red Mountain. Only Stone Altar is reachable. A distinct approved Destruction page at Sunrise **or** Insight page at Abyss 0089 would restore one II path. Either alone reaches III and stops. IV still requires an independent Red Mountain Insight pass. Neither II socket option has proof. Losing withdrawal leaves only Stone Altar reachable across editions. Neither changing schedule nor changing reward fixes that.

Across both editions, losing Scale **and** Destruction blocks III and V. Losing Component **and** Insight blocks IV even if Sunrise Destruction remains. With sockets alone losing Destruction stops at II, losing Insight at III. Three single-site dependencies remain at III, IV and V in every pool. Losing one variant at a site is survivable only with another independently approved card there. These are test priorities for #35. No new pairing, tier skip or substitute is proposed here.

For each content configuration and each of the three synthetic pools, the 128 site subsets reach none / I / II / III / IV / V in **32 / 24 / 36 / 18 / 9 / 9** cases. These counts measure graph coverage. They cannot predict approval. After a prior Sunrise clear, even a new hold on both II sites leaves Icemoor unlocked. Earlier eligible sites remain replayable subject to the unresolved new-run rule.

### Maintainer handoff

1. Only after approval, a full backup and a dedicated slot per [AGENTS.md](../AGENTS.md#core-engineering-rules), follow [#34's protocol](https://github.com/alkimiya-works/celestial-path/blob/db193044f794e2545f852768b34a4a1ce6d94cf2/design/TILESETS.md#maintainer-protocol) with grants and progression disabled. Start with the two empty I walks. Prioritize II landings, withdrawal and Component evidence, then Icemoor and the fort. Leave the uncertain final island for last.
2. Compare pre-Umbra rejection, isolated sandbox and normal hub or Astrolabe access. Trace one control, two successive fights, an opening chapter and then full schedules at efficient and ordinary pace. Record contacts, withdrawals, unresolved actors, stalls, placement after turns, deaths, player kills and actual times. Stop for unsafe turnover, accumulation, leaks or failed return.
3. With the relevant passes, verify a first seal opens both II links once. Compare a quick clear, a withdrawn approval between load and Enter and a failed attempt with zero requests. Check a repeated callback and restore against the [profile cases](profile-schema.md#recovery-cases-for-engine). Keep [#19](https://github.com/alkimiya-works/celestial-path/issues/19) delivery trials separate. Record a dated report. [PoC 2](../reports/poc2-live-verification-2026-12-12.md#2-stage-results) verified a control encounter only. Full routes still need testing.

### Reproduce offline

Run `python -IB -X utf8 analysis/design/check_atlas.py` from the repository root. The checker reads the four pinned Git objects locally, our chart and boss shortlist, and embedded profile examples. No fetch, game, configuration, real profile or save access. It checks graph and proposal consistency. Engine validation, storage durability and live evidence remain outstanding.
