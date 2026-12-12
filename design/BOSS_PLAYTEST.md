# Maintainer playtest in RoguelikeField

**Question for each boss:** Can the player read a threat, change their response and make a difference on ordinary ground? A durable target, an animated model or a successful spawn alone leaves this question open. The [eight trial cards](BOSS_CANDIDATES.md#field-queue) give the names, order, cue, response and failure sign. This sheet is blank. Only the maintainer runs the game and records live evidence.

## Setup and cost

Use the [name-based spawn harness in #18](https://github.com/alkimiya-works/celestial-path/issues/18) on patch 2.06.1. Engine supplies name resolution, its independent mercenary/summon `nativeType` check, and evidence of spawn reason, applied actors, RTTI, AI state and leave/death events. An uncertain or type-4 identity stays out of the spawn queue. A second actor previously appeared for certain **pack bandits**. Inventory every child for these tests, even when the visible boss appears alone. The harness and its diagnostics are the build dependency. [PoC 2 stage B](../reports/poc2-live-verification-2026-12-12.md#22-stage-b-test-spawn)

Budget **two fresh entries per name** for candidates that advance to both tests. The complete batch is 18 entries including the control, before any repeats. Start with the control, Sizlek and Walter for a six-entry first session. Later trials use the same harness build and site. DLC-only names also need `dlc_01` active. This plan requires no new arena, assets, custom AI, HP adjustment, pack-density increase or run-definition parser. Tier assignment and additional tilesets follow the evidence. [Engine contract](ENGINE_CONTRACT.md) · [Run definitions](https://github.com/alkimiya-works/celestial-path/issues/17)

## Run order

1. **Prepare a comparable field.** Back up the full save and use a dedicated test slot per the [contributor guide](../AGENTS.md#core-engineering-rules). Record the build, DLC state, player, difficulty, gear and departure landmark in `MainField`. Bring the same melee weapon and bow to every test. Enter `RoguelikeField` at a previously walked open, level site with enough turning room. Mark a center and two safe points to either side. Keep the spawn distance, camera setup and entry transform fixed. Leave packs, twisted hostility, modifiers, payouts and progression out of the isolated trial.
2. **Establish the unscaled control.** Spawn `NGM_Bandit_Leader_OneHandDagger_50011` by exact name, one actor request, at native stats. Capture its approach, pressure, bar presentation, kill, cleanup and return. On a fresh entry abort while it is alive. Check the original departure point, restored controls and ordinary NPC behavior both times. Stop if either control exit fails. The reported 39.7 seconds used bonus HP and is historical context. Record a fresh control duration.
3. **Run one candidate at a time in [queue order](BOSS_CANDIDATES.md#field-queue).** From the same center, make one unscaled request. Note the resolved identity and source configuration, whether the correct model appears, applied actors, time to first hostile action and target reacquisition. Back up, cross the lane and turn around at the marked points. Watch for a leash, blocked turn, clipping, escape or targeting of an absent actor. Record what label and bar appear, whether damage reduces that bar, and whether it tracks the same actor across distance and phases.
4. **Compare two responses, then finish the kill.** Try the candidate's cue twice if possible. Record a timestamp for the exposed response and another for the intended response (hit, miss, player damage or successful counter). Identify the move forcing that choice. Play through every observed bar or transition. Record appearance of children, invulnerability, resets, stalled transitions and kill time. Correlate one terminal death with its killer and the departure of the root, children, corpse and bar. Return to the original `MainField` position and confirm combat controls and NPCs recover. If the encounter stalls or the target disappears, record the last known state and abort. A disappearance alone provides no kill evidence.
5. **Repeat for the living abort.** Re-enter and spawn the same name at full native HP. Abort during engagement, preferably in the most demanding observed phase or with visible children. Verify all applied actors leave, the bar clears, cleanup finishes before return, and the player can interact at the departure point. Inspect the field on the next clean entry for a leftover actor or HUD. Stop the batch on leakage, unsafe return or persistent world effects. On the dedicated slot, the maintainer checks save/reload in `MainField` at the end of a clean batch. [PoC 2 return baseline](../reports/poc2-live-verification-2026-12-12.md#25-stage-e-abort-deferred-return-and-save-run-3)
6. **File the result under #18.** Attach timecoded observations for each disposition, separate source configuration from observed behavior, and identify any unknown child or missing evidence. A failure on a second tileset later is a separate site result. A required target disappearing inside bounds is also evidence for the existing [missing-target issue](https://github.com/alkimiya-works/celestial-path/issues/24).

## Disposition

| Result | Evidence needed | Effect on the draft |
| --- | --- | --- |
| **Pass** | Unassisted engagement and reacquisition, a repeatable readable cue with a meaningful difference between responses, a legible HP bar, traversable fight, reachable phase transitions, one confirmed kill, clean living abort and safe returns. | Mark the tested build, site and content configuration. Consider this tier band for subsequent tuning. |
| **Hold** | Evidence is incomplete, a brief fight conceals the cue, a child is unidentified, the HUD or a phase is uncertain, or the available site masks the attack. | Identify one question and one controlled repeat. Keep the candidate out of map selection. |
| **Reject for plain arenas** | A reproduced dependency on a native trigger, prop or second combatant blocks a fair finish, or ordinary attacks consistently offer no pressure above the control. A confirmed cleanup leak, prohibited actor or unsafe return also disqualifies the configuration. | Remove from the proposed field pool. Preserve the evidence and stop on a safety failure. No forced repeat of a safety failure. |

A reproducible HUD failure with otherwise good combat belongs on hold for engine assessment. Record a gameplay need in terms of what the player loses, such as being unable to tell which bar can take damage. No phase scripting or replacement boss UI is assumed.

## Recording sheet

Copy this block once per candidate and once for the control into the live report. Use **unobserved** for missing evidence. For a hold, name the smallest repeat that could decide it.

```text
Internal name / displayed name:
Game and harness builds / active DLC / resolved source if known / native-type clearance:
Field, site and entry transform / MainField departure landmark:
Player / loadout / difficulty / spawn distance / native stats:
Spawn result / RTTI / reason / applied root and children / AI target:
First hostile action (time) / reacquisition / route and turning room:
Cue + timestamp / exposed response and outcome / intended response and outcome / repeat:
HP label and bar / damage tracking / phases, adds or stall:
Kill time / death count and killer / root, child, corpse and bar cleanup:
Kill return location / controls / NPC interaction:
Living abort time and phase / requested and confirmed leaves / HUD cleanup:
Abort return location / controls / NPC interaction / fresh entry clean / end-of-batch reload:
Pass, hold or reject / evidence timestamps / next test or player-visible gap:
```
