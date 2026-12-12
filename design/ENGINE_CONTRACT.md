# Engine contract v0

This baseline covers Celestial Path `0.3.0-poc2` on Crimson Desert 2.06.1 as of 2026-12-12. The [design brief](https://github.com/alkimiya-works/celestial-path/issues/10) defines the interface. The [maintainer clarification](https://github.com/alkimiya-works/celestial-path/issues/10#issuecomment-7646498877) and [PoC 2 live report](../reports/poc2-live-verification-2026-12-12.md) define the scope of the evidence. Engine maintains this document as capabilities change.

## What worked in game

| Capability | Observed result |
| --- | --- |
| Entry and return | At Hernand Village, the player entered each mapping field and returned to the saved departure position in `MainField`. Vanilla NPCs and merchant interaction returned. [PoC 1 round-trip](../reports/poc1-live-verification-2026-12-11.md) |
| Atlas overlay | The DX12 Dear ImGui overlay supports an Atlas canvas, side panels, text, buttons and images. The tester panned, zoomed and selected nodes on the star chart. Using the Celestial Astrolabe opened the Atlas and paused the world. In PoC 2, selecting the twisted node started a run after arrival. [Atlas test](../reports/poc1-5-live-verification-2026-12-12.md) · [PoC 2 stage D](../reports/poc2-live-verification-2026-12-12.md#24-stage-d-twisted-run-through-the-atlas-run-2) |
| Packs, then one boss | Both completed runs in `RoguelikeField` spawned three packs of four. After all **12 pack actors** died, **one boss** spawned. Across the two clears, the abort and a test spawn, all 39 spawn requests succeeded. Maximum simultaneous population remains unmeasured. Optional stage F (pool benchmark) was skipped. [Stage results and totals](../reports/poc2-live-verification-2026-12-12.md#2-stage-results) |
| Boss stats | `VaryStat` on the `Hp` status stat increased maximum HP by 3,000, then refilled current HP to 100%. The absolute maximum increase and percentage refill are the tested operations. The bandit leader gained a visible health pool and retained its native behavior. [PoC 2 stage C](../reports/poc2-live-verification-2026-12-12.md#23-stage-c-standard-run-run-1) |
| Twisted hostility | For tracked run actors, the relation override made twisted Hernand soldiers and the player enemies in both directions. Soldiers fought alongside the bandits without infighting or crime. The override applies only during the run and leaves vanilla actors and their factions untouched. Soldiers in `MainField` behaved normally after return. [Tester observations](../reports/poc2-live-verification-2026-12-12.md#3-tester-observations-in-game) |
| Death and cleanup | Death tracking identifies a run actor and its killer. PoC 2 counted all tracked deaths, including a pack member whose killer was itself. Some killer details were omitted by capped logs. The default corpse delay is about 4 s. Observed reclamation took about 4.3–6.6 s, and the game removed three bodies first. Living actors can be asked to leave immediately. [Build report](../reports/poc2-build-2026-12-12.md) · [Project findings, CP-Q15](../PLAN.md#6-open-questions) · [Session totals](../reports/poc2-live-verification-2026-12-12.md#26-session-totals) |
| Abort and save | Return waited for 12 living actors to leave. All left within 0.25 s of the requests and cleanup finished 0.38 s after the return command. The player returned and the test slot saved and reloaded cleanly. No save was attempted inside the run, so exercising the runtime save block remains an open test. [PoC 2 stage E](../reports/poc2-live-verification-2026-12-12.md#25-stage-e-abort-deferred-return-and-save-run-3) |
| Ground reward | Both clears produced five Silver Ore on the ground beside the player in `RoguelikeField`. Optional stage G (direct inventory in `BossRushField`) was skipped. Automatic delivery and persistence of a granted stack still need validation. [PoC 2 results](../reports/poc2-live-verification-2026-12-12.md#2-stage-results) |

## Field properties and candidate eligibility

Both fields share the Pywel and Abyss coordinate space with `MainField` and disable ambient auto-spawns, field saves and rollback on exit. `RoguelikeField` supports isolated mapping even with `_isInstance=0`. The DLC `BossRushField` has `_isInstance=1`. [Field comparison](../RESEARCH.md#22-fieldinfo--fieldinfodlc_01-comparison-verified-2026-12-11)

| Field | Use | Gameplay triggers | Ground loot | Instant revive |
| --- | --- | --- | --- | --- |
| `RoguelikeField` (base game) | General mapping | Disabled (`_disableGamePlayTrigger=1`) | Enabled | Field permits it |
| `BossRushField` (DLC) | Boss or hardcore option | Field permits them (`_disableGamePlayTrigger=0`) | Disabled | Disabled |

An entry transform can target a Pywel or Abyss coordinate. A candidate still needs an entry, a walkable combat area, usable gates and bridges, pack pathing and a safe return. Mark each site provisional until the maintainer walks and fights there. [Tileset checks, CP-Q9](https://github.com/alkimiya-works/celestial-path/issues/14)

- **Pack layout.** Place packs relative to the player using pack count, size, ring radius and spread. Budget roughly 150–250 ms per actor for paced spawning. Denser encounters need the pool benchmark. [v0 spawn brief](https://github.com/alkimiya-works/celestial-path/issues/10)
- **Spawn filter.** A character row with `_spawnActorType` 3, 5 or 6 and `_isBlocked` false is eligible for consideration. Eligibility alone leaves engagement, native patterns, arena-script dependencies, HP bar and cleanup unverified. Per-actor scale and custom AI are unavailable. Exclude mercenaries and summons (`nativeType` 4) for save safety, and exclude mounts from the boss shortlist. [Engine constraints](../RESEARCH.md#known-engine-constraints) · [Boss criteria](https://github.com/alkimiya-works/celestial-path/issues/11)
- **Stat limits.** The handler exposes current and maximum values and absolute and percentage modes. Other combinations and other stats, including damage, defence and speed, lack live evidence. A modifier that needs them requires a capability request. [Stat reference](../RESEARCH.md#51-poc-2-combat-loop-anchors-static-2026-12-12-live-verified-in-poc-2-030-poc2) · [Tier brief](https://github.com/alkimiya-works/celestial-path/issues/12)

## Planned work and open tests

| Engine issue | Input from design and evidence still needed |
| --- | --- |
| [#17 Run definitions](https://github.com/alkimiya-works/celestial-path/issues/17) | Boss, objective and tier drafts feed a named field and entry transform, pack layout, boss, hostility, stats, objective, reward and time limit. Engine owns parsing, offline tests and contract updates. |
| [#18 Spawn verification](https://github.com/alkimiya-works/celestial-path/issues/18) | Test shortlisted bosses outside their native arenas for engagement, patterns, HP bar and cleanup. Identify the second actor created by bandit spawns and measure the concurrent ceiling before increasing density (CP-Q6, CP-Q17). |
| [#19 Automatic payout](https://github.com/alkimiya-works/celestial-path/issues/19) | Design supplies vanilla stackable item names and counts first. Exclude quest items, new reward items and knowledge entries. Engine validates the grant path offline, then the maintainer checks grant → save → reload → uninstall → reload on a dedicated slot. Target a completion summary and payout only on clear. Keep the tested ground fallback (CP-Q16). |
| [#20 External profile](https://github.com/alkimiya-works/celestial-path/issues/20) | The Atlas schema feeds a versioned JSON profile under `%LOCALAPPDATA%\CelestialPath\` for unlocks, rolled chronicles, history and stats. Engine still needs to implement safe writes, backup, recovery and migration. Campaign progression stays in the vanilla save. |
| [#21 Combat follow-ups](https://github.com/alkimiya-works/celestial-path/issues/21) | Apply design's forthcoming objective-credit policy, improve capped diagnostics and abort wording, and exercise the runtime save block. |
| [#22 Failure handling](https://github.com/alkimiya-works/celestial-path/issues/22) | Test player death in each field, retries, boundary warnings, cleanup and forced return (CP-Q10). The verified abort covers a different path. |
| [#23 Atlas access](https://github.com/alkimiya-works/celestial-path/issues/23) | Test proximity at both hubs, post-Umbra gating and the sandbox override. The Astrolabe already opens the overlay. |

Design provides the scenario and observable success criteria. Only the maintainer runs in-game tests on a backed-up, dedicated slot and records a live report. For a missing capability, file an issue labelled `engine` and `capability-request` explaining what the player needs and why. The separate [missing-target risk](https://github.com/alkimiya-works/celestial-path/issues/24) has no selected recovery rule. [Design workflow](README.md) · [Open questions](STATUS.md)
