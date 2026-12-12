# Celestial Path — Project Plan

A post-game **Path of Exile (PoE)-style mapping endgame mod** for *Crimson Desert*.  
Using the **Great Library of the Abyss** (Celestial Atlas + Forbidden Chronicles) or the **Garden of Trials** as a Map Device hub—and an official in-game trigger item—the player opens Abyss arenas as well as open-world Pywel fields, strongholds, ruins, and dungeons as **isolated combat instances**, completes combat objectives (monster purges, mutated elites, twisted factions, map bosses), claims rewards, and returns cleanly to `MainField`.

- **Project Name:** **Celestial Path**
- **Repository:** `alkimiya-works/celestial-path`
- **Target Game:** *Crimson Desert* **2.06.1** (`CrimsonDesert.exe` `1.0.0.3850`, SHA-256 `08d72c2b...76a4f954`)
- **Status (2026-12-12):** **Phase 3 (PoC #2, Issue `#4`) Live-Verified** — next milestone: **Phase 4 (Alpha MVP, Issue `#5`)**
- **Related Documents:** [README.md](README.md), [AGENTS.md](AGENTS.md), [ACTIVE_WORK.json](ACTIVE_WORK.json), [RESEARCH.md](RESEARCH.md), [reports/spike-2026-12-11.md](reports/spike-2026-12-11.md), [reports/phase1-static-analysis-2026-12-11.md](reports/phase1-static-analysis-2026-12-11.md), [reports/poc1-live-verification-2026-12-11.md](reports/poc1-live-verification-2026-12-11.md), [reports/poc1-5-live-verification-2026-12-12.md](reports/poc1-5-live-verification-2026-12-12.md), [reports/poc2-live-verification-2026-12-12.md](reports/poc2-live-verification-2026-12-12.md)

---

## 1. Lore & Core Identity

### Post-Umbra Endgame Setting
- **Starting Point:** Immediately following victory over all main-story missions and the final boss, **Umbra**.
- **Inciting Event:** Although Umbra has fallen, the scars and remnants of the final battle fractured the boundaries between worlds and dimensions. Across both the Abyss and Pywel, **twisted space-time rifts (Celestial Rifts / Forbidden Chronicles)** continuously emerge.
- **Characters & Motivation:** **White Crow** and **Alustin** enlist the player's help. Before these distorted realities encroach on Pywel itself, the player uses the **Celestial Atlas** and **Forbidden Chronicles** sealed within the **Great Library of the Abyss**—or the rift mechanism at the **Garden of Trials**—to dive directly into each fracture, purge corrupted echoes, and seal the rift.
- **Twisted Realities ("What-If" Distortions):**
  - Because these spaces are parallel/simulated chronicle instances mirroring Pywel's geography, combat variations impossible in the main campaign make complete lore sense:
  - Allied/friendly NPCs and soldiers distorted into hostile factions, abnormally empowered/mutated elites and bosses leading warbands, or out-of-place factions occupying iconic locations (e.g., Abyssal forces holding Hernand Castle).

### Hub Design (Map Device — Phase 1 Verified)
1. **Primary Hub — Great Library of the Abyss** (`Region_Node_Abyssone_0002`, `52002`, `abyssisland_alustin.palevel`, base game): Directly tied to Alustin (`3474`), White Crow (`6622`), and the Celestial Atlas / Forbidden Chronicles lore.
2. **Secondary Hub — Garden of Trials** (`Region_Node_Abyssone_GardenofTrials`, `52004`/`52005`, entrance coordinates `[-10661.75, 1801.56, -3881.83]`, `DLC_01`): Located ~520 m away at the same Abyss elevation (`Y ≈ 1800`).
- **Policy:** Support **dual hubs** (Great Library primary, Garden of Trials secondary) alongside an **official DMM custom trigger item** ("Celestial Astrolabe", verified in Phase 1F) and configurable hotkeys.

### Core Principles
- **Practical Save-Neutrality:** Removing the mod must never crash or corrupt vanilla saves. Main-world (`MainField`) quests, factions, and knowledge remain untouched. Atlas progression, unlocked nodes, rolled chronicles (maps), and run statistics live in an external profile under `%LOCALAPPDATA%\CelestialPath\`. The standalone DMM trigger item ("Celestial Astrolabe") sets `knowledge_info=0, knowledge_obtain_type=0` so it never binds to quest/knowledge tables and vanishes cleanly on mod uninstall (verified in PoC #1.5).
- **Instance Isolation:** All mapping combat runs inside engine-native instance fields (`_enableAutoSpawn=0`, `_isSaveEnabled=0`), keeping `MainField` story state, towns, NPCs, and saves completely isolated.
- **100% Native Terrain & Navmesh Reuse:** Instead of baking new `.palevel` terrain or navmeshes, reuse the engine's shared-`rootlevel` instance fields so Pywel's entire continent—fields, strongholds, ruins, caves, and Abyss arenas—becomes a native tileset pool.

---

## 2. Gameplay Loop (PoE Mapping Architecture)

```text
[Hub: Great Library of the Abyss / Garden of Trials / Astrolabe Trigger]
  1) Select a Celestial Atlas Node / Forbidden Chronicle (Map)
     - Tileset (Abyss arena or open-world Pywel field / stronghold coordinate pool)
     - Tier (difficulty) + Modifiers (pack density, stat scaling, twisted ally hostility, boss combo, portal limit)
     - Objective type (e.g., purge N enemies -> spawn map boss / hunt mutated elites / boss rush)
        |
        v (Enter instance field: RoguelikeField 200 or BossRushField 300 + target coordinates)
[Isolated Combat Instance (vanilla auto-spawn & story triggers disabled)]
  2) Enter & Activate Combat Zone
     - Spawn monster packs, mutated elites, and twisted hostile NPCs onto valid navmesh points within zone radius
     - Track combat-zone boundary (out-of-bounds warning / return prompt)
  3) Complete Objective & Map Boss Encounter
     - Live kill counter & progress tracking (immediately release dead actors to preserve actor pool)
     - Spawn map boss (or empowered twisted champion) once primary objective completes
  4) Claim Clear Rewards & Seal the Rift
     - Grant rewards (ground loot drop or direct inventory reward) + unlock next Atlas tier / chronicle
     - Player death consumes a portal attempt; exhausting attempts fails the map and forces safe return
        |
        v (Return to saved MainField hub / ReturnFromInstanceField)
[Return to Hub & Persist External Celestial Atlas Profile]
```

### Map Building Blocks (Initial -> Expanded)
- **Tilesets (Map Pool):**
  - Abyss arenas (`abyssisland_umbra_*`, Garden of Trials Arena, etc.)
  - Pywel outdoor fields & landmarks (strongholds, desert ruins, snow fortresses, forest ruins, open caves—prioritizing open-access spaces with wide navmeshes and no quest-locked gates)
- **Objective Types:**
  - *Purge*: Slay a target count (e.g., 20–30 enemies), then summon and defeat the Map Boss
  - *Hunt*: Locate and eliminate `N` dispersed mutated elites / commanders
  - *Twisted Chronicle*: Defeat a distorted force of normally allied/humanoid factions occupying a familiar landmark
  - *Abyssal Apex*: High-tier empowered single or sequential boss encounters
- **Map Modifiers (Prefix/Suffix Style):**
  - Enemy HP / damage scaling (`TrocTrVaryStatCheatReq` / stat modifiers)
  - Increased pack density & elite ratio
  - Faction distortion (allied NPCs turned hostile inside the instance)
  - Portal / death limit (e.g., 3 portals standard / 1 portal hardcore)
  - Higher risk scales reward quantity and rarity (vanilla rare crafting materials, enhancement stones, silver, gear drop pools)

---

## 3. Technical Architecture & Groundwork Reuse

This project builds on proven 2.06.1 native research (A2 direct-spawn architecture) while adding **cross-field instance transitions, multi-pack objective loops, scoped faction distortion, and a standalone DX12 Atlas UI**.

### A. Reusable 2.06.1 Native Foundation
| Subsystem | Verified 2.06.1 Path | Celestial Path Usage |
| --- | --- | --- |
| Server main loop | `ExecuteQueuedEvent` (CDAL 341, `0x2B38C30`) + 3 guards (`ret 0x2B376B2`, `*(u8*)r9 != 0`, TLS `+0x1FB`) | Safe dispatch window for server-side spawn, removal, stat scaling, and reward calls |
| Player key & position | `MoveActorReq` (3038, `0x2D8FCC0`) `[sender+0x60]`, `0x1A2C5B0` + `Transform::Get` (`0x3EF900`) | Hub proximity checks, combat-zone boundary checks, return-coordinate capture |
| Character/boss spawn | `TrocTrSpawnCharacterCheatReq` (3445, `0x2DE45C0`, 58B payload) -> worker `0x3096A00` | Monster packs, elites, map bosses, twisted hostile NPCs |
| Spawned actor tracking | `ICreateServerActorDesc` vfunc `+0x18` (`0x2B58450`) hook (`r9` = new actor) | Track and clean up only mod-spawned map actors |
| Loading detection | `LoadingManager::QueueRequest` (`0x8BCE30`) + `CompletionProperty` (`0x736E9C0` `+0x38`) | Detect instance entry/exit completion and save-load resets |
| Save blocking | `SaveCatalogue::CheckSaveRules` (3752, `0x1AB60C0`) | Dual save protection while outside `MainField(1)` |
| Faction & hostility | `RelQuery` (2350, `0x253A660`), `BaseFaction` (314, `+0x36C`), `AddHate` (`0x2542EC0`), `SetEngaged` (`0x2542A80`) | Scoped ally-to-hostile distortion for Twisted Chronicles |
| Kills, stats, despawn, cull | Death `388..390`, `TrocTrVaryStatCheatReq` (347), `RemoveChild` (`0x235FEA0`), per-actor cull distance (`+0x49C`) | Kill counts, map stat scaling, immediate pool reclamation, long-range persistence |
| Static analysis tooling | CDMW `0.12.0-alpha.8`, Capstone + `pefile`, offline ABI gate verification | Patch-proof signature & gate validation |

### B. Celestial Path Core Systems
1. **Cross-Field Instance Entry & Exit (Phase 1A Decoded -> Phase 2 PoC #1 Live-Verified):**
   - `TrocTrMoveFieldCheatReq` / `MovePlayerByCheatReq` are shipping NO-OP stubs in 2.06.1.
   - Real entry uses **`TrocTrReloadStageStartReq`** (`0x2E97050`, 53B wire payload -> worker `0x2C89170` -> `ServerTransformSyncActorComponent::MoveField` `0x3019440`, client builder `0xDC5560`) combined with a single-shot cross-field promotion hook on `MoveField (0x3019440)` that upgrades same-field reload flags `(0,1,1) reason=2` to native cross-field transfer `(1,0,0) reason=0`.
   - Core stability guards proven in PoC #1 (`0.1.3-poc1`): `SendActorAppear (0x2F43AC0)` 32KB OOM circuit breaker + `SceneActor::LookupCompByType (0x5764A0)` NULL-owner coexistence guard.
   - **`RoguelikeField (200)`** is selected as the primary general mapping field (`_isLootable=1`, `_disableGamePlayTrigger=1`, `_enableAutoSpawn=0`, `_isSaveEnabled=0`, `_isRollbackOnExit=0`); **`BossRushField (300)`** serves as the hardcore/boss trial option (`_isInstance=1`, `_disableInstantRevive=1`).
2. **Multi-Pack Spawning & Child-Actor Pool Management (Phase 1D LIVE -> PoC #2):**
   - `TrocTrSpawnMiniGameCharacterReq` (`0x2DF8200`) and `Unspawn` (`0x2DF87F0`) are both LIVE in 2.06.1. PoC #2 will benchmark `TrocTrSpawnCharacterCheatReq` child-actor pool limits against `SpawnMiniGameCharacterReq`.
3. **Reward Pipeline (Ground Drop vs Direct Inventory, Phase 1D LIVE):**
   - Both `TrocTrSpawnItemToGroundByCheatReq` (`0x2E339F0`) and `TrocTrCreateItemFromTrItemValueCheatReq` (`0x2E337C0`) are LIVE. PoC #2 will verify ground loot pickup on `RoguelikeField(200)` (`_isLootable=1`) vs direct inventory fallback on `BossRushField(300)` (`_isLootable=0`).
4. **Hub, In-Game Item Trigger & Custom Overlay UI (Phase 1F Locked -> PoC #1.5):**
   - Official DMM custom trigger item ("Celestial Astrolabe", cloning `itemuseinfo 1009309` non-consumed `OpenUI`, `knowledge_info=0`) paired with `TrocTrProcessUseItemOpenUIAck (0xD8B9F0)` / `TrocTrUseItemReq (0x2E35610, +0x0C = itemKey)` hooks (hub proximity & hotkeys also supported).
   - **UI Backend:** **Standalone DX12 `Present`/SwapChain hook + Dear ImGui + custom DX12 SRV high-resolution star-chart textures + `ImDrawList`** (`BSX.Overlay.UI/1` rejected due to 11 basic form widgets, 32-widget cap, and zero custom texture/canvas support).

---

## 4. Phased Roadmap

Each phase closes only after **offline static/build verification -> user approval -> live in-game confirmation**.

### Phase 0 — Concept & 2.06.1 Baseline Spike (Completed 2026-12-11, Offline)
- Locked project name (**Celestial Path**), Post-Umbra lore, hub candidates, and PoE mapping loop.
- Extracted `fieldinfo` / `fieldinfo.dlc_01`, `Troc` anchors, hub regions/levels, and reusable foundation map.
- Artifacts: [data/2.06.1/baseline_2026-12-11.json](data/2.06.1/baseline_2026-12-11.json), [reports/spike-2026-12-11.md](reports/spike-2026-12-11.md)

### Phase 1 — Core Engine Static Analysis 1A–1F (Completed 2026-12-11, Offline)
- **1A:** Confirmed cheat move handlers are stubs; decoded live `TrocTrReloadStageStartReq` (`0x2E97050` -> `0x2C89170` -> `0x3019440`, 53B) and `ReturnFromInstanceField` (`0x7562A0`).
- **1B:** Confirmed `LoadingManager` `[FieldInfo+0x0A]` same-`rootlevel` fast path and `ReturnFromInstanceField` `[FieldInfo+0x7A]` (`_isRollbackOnExit`) branch.
- **1C:** Selected Great Library (`52002`, base game) as primary hub and Garden of Trials (`52004`/`52005`, `[-10661.75, 1801.56, -3881.83]`, DLC_01) as secondary hub.
- **1D:** Confirmed ground loot (`0x2E339F0`), direct reward (`0x2E337C0`), minigame spawn/unspawn (`0x2DF8200`/`0x2DF87F0`), stat scaling (`0x2DE52B0`), and kill (`0x2DE5670`) are LIVE; scoped `RelQuery (0x253A660)` hostility plan.
- **1E:** Identified Umbra completion keys: quest `1000726`, knowledge `1000562` / `1001079`.
- **1F:** Decoded native `ItemUseAction_OpenUI` (`itemuseinfo 1009309`, `tag=0x11`, non-consumed) + `0xD8B9F0` / `0x2E35610` / `0xB46390` hooks and evaluated overlay backends.
- Artifacts: [reports/phase1-static-analysis-2026-12-11.md](reports/phase1-static-analysis-2026-12-11.md), [data/2.06.1/phase1_findings.json](data/2.06.1/phase1_findings.json), [data/2.06.1/phase1_troc_sites.json](data/2.06.1/phase1_troc_sites.json)

### Phase 2 — PoC #1: Arbitrary Outdoor/Abyss Instance Round-Trip (Live-Verified 2026-12-11)
- **Goal:** Enter `BossRushField(300)` and `RoguelikeField(200)` from arbitrary Pywel outdoor coordinates, confirm clean terrain/collision/lighting and zero vanilla NPCs, return safely to `MainField(1)` with NPCs/merchants restored and zero save corruption.
- **Live Result (`0.1.3-poc1`, 104/104 gates, 7 hooks):** Full 4-way outdoor round-trip in Hernand Village (`1 -> 300 -> 1 -> 200 -> 1`) passed with 0 crashes, 0 freezes, 0 error prompts, 0 vanilla NPCs inside instances, merchant trade restored on return, and `NullOwnerGuard (0x5764A0)` cleanly blocking 3 unload-race NULL derefs alongside `CharacterCreator.asi`.
- Artifacts: [reports/poc1-live-verification-2026-12-11.md](reports/poc1-live-verification-2026-12-11.md), [source/CelestialPath.c](source/CelestialPath.c)

### Phase 2.5 — PoC #1.5: Standalone DX12 Dear ImGui Atlas UI + DMM Trigger Item (Live-Verified 2026-12-12)
- **Goal:** Implement a standalone DX12 `Present`/SwapChain hook + Dear ImGui rendering a high-resolution star-chart texture (DX12 SRV) and `ImDrawList` interactive Atlas canvas, triggered via an official DMM custom item ("Celestial Astrolabe", `itemuseinfo 1009309` clone, `knowledge_info=0`) suppressing `SkillTreePanel`.
- **Live Result (`0.2.3-poc1.5`, 123/123 gates, 9 engine hooks + DX12 overlay):** Verified at `5120x2160` HDR (`fmt=24`, `uiScale=2.00`) alongside Streamline DLSS FG, ReShade, `CrimsonModMenu`, `CrimsonSurvival`, and `CharacterCreator`. `Celestial Astrolabe` (`997001`/`997011`) opens the Atlas without consuming the item, auto-closes Inventory (`UiPhaseManager::RequestMenu 0x769AB0`), pauses the game natively while open (`UiControlManager::GetMenuTimeScale 0x3A7A3D0`), executes immediate `Field 1 <-> Field 200` transitions (`184–223 ms` `CrossFieldTransfer`, `errNo=0`), and vanishes cleanly on uninstall with zero save damage.
- Artifacts: [reports/poc1-5-live-verification-2026-12-12.md](reports/poc1-5-live-verification-2026-12-12.md), [source/overlay_dx12.cpp](source/overlay_dx12.cpp), [source/dmm/CelestialAstrolabe.field.json](source/dmm/CelestialAstrolabe.field.json)

### Phase 3 — PoC #2: Multi-Pack Spawn, Twisted Ally Hostility & Loot Loop (Live-Verified 2026-12-12)
- **Goal:** Inside `RoguelikeField(200)`, spawn multi-enemy packs (5–10+ actors) plus a twisted-ally faction variant; verify navmesh pathing, combat, kill detection, immediate `RemoveChild` reclamation, boss spawn, and ground loot (`_isLootable=1`) / direct reward delivery. Benchmark child-actor pool limits vs `TrocTrSpawnMiniGameCharacterReq`.
- **Exit Criteria:** Complete one end-to-end cycle: `pack purge -> boss spawn -> boss kill -> loot claim -> safe hub return`.
- **Offline Result (`0.3.0-poc2`, 2026-12-12, 253/253 gates, 15 hooks):**
  - `source/combat_loop.c` adds a server-realm pump on `ExecuteQueuedEvent` (341).
  - Spawn, kill, VaryStat and item rewards go through the game's own cheat Troc handlers, with the player body as sender.
  - Kills are tracked through `NotifyDead` (389). Dead bodies are reclaimed with `Actor::RequestLeave(0x19)`, the engine's cheat-cleanup despawn.
  - Twisted-ally hostility is scoped through a `RelQuery` hook and limited to keys the run spawned.
  - Field 200 pays ground loot; Field 300 direct inventory is an INI opt-in, off by default.
  - Returns to MainField wait for the spawned actors to leave.
  - The Atlas `Umbra's Shattered Horizon` node auto-starts a twisted run.
  - `TrocTrSpawnMiniGameCharacterReq` was ruled out statically, since it needs a live minigame object.
- **Live Result (`0.3.0-poc2`, 2026-12-12, stages A–E passed; optional F/G not run):**
  - Three runs in `RoguelikeField (200)`. Every pack spawned (12/12 per run, 0 refusals), and every `RequestLeave` succeeded (36/36).
  - The standard run completed in 68.3 s and the twisted run (started from the Atlas) in 55.2 s. Both paid the ground-loot reward.
  - Twisted soldiers attacked only the player: no fights with bandits, and no crime.
  - An aborted run deferred the return until all 12 actors had left (0.38 s), then returned cleanly. The test slot saved and reloaded cleanly.
  - **Playtest feedback:**
    - Ground-drop rewards should become an automatic grant on map completion (CP-Q16).
    - An HP-scaled bandit leader is not a threatening boss; Phase 4 needs real boss characters (CP-Q17).
- Artifacts: [reports/poc2-build-2026-12-12.md](reports/poc2-build-2026-12-12.md), [reports/poc2-live-verification-2026-12-12.md](reports/poc2-live-verification-2026-12-12.md), [source/combat_loop.c](source/combat_loop.c), [analysis/resolve_keys.py](analysis/resolve_keys.py)

### Phase 4 — Alpha MVP: Celestial Path Mapping Loop
- 5–8 curated, verified map tilesets (Abyss + outdoor fields/strongholds/ruins).
- Tiers 1–5 + map modifiers (stat multipliers, pack density, twisted ally hostility, portal limits) + 2–3 objective types (Purge / Hunt / Twisted Chronicle).
- Dual-hub activation (Great Library / Garden of Trials) + Astrolabe item trigger + `%LOCALAPPDATA%\CelestialPath\` external profile persistence.
- Combat boundary warnings, death/portal consumption, and forced safe return on failure.
- **Automatic reward grant on map completion** (replaces the PoC #2 ground drop; CP-Q16). Validate a save-safe direct-inventory path first.
- **Boss pool from real boss characters** with their own AI and patterns, plus tier HP/stat scaling (CP-Q17).

### Phase 5 — Expansion & Polish
- Expanded Celestial Atlas progression tree and 15–20+ curated tilesets/boss pools.
- Polished UI feedback, localization, lore notices from Alustin and White Crow, and balanced reward tables.
- Patch-porting automation (gate replay, name-based table key resolution, INI balancing, install/uninstall docs).

---

## 5. Risks & Mitigations

| Risk | Impact | Mitigation |
| --- | --- | --- |
| High-buff areas bloat `ServerSkillActorComponent` appear packet `>= 32,703 B` | Engine infinite-loop OOM in `0xEC2D304` | Permanent `SendActorAppear (0x2F43AC0)` 32KB circuit breaker + component profiler (verified in PoC #1) |
| Third-party mod races on detached scene controllers during unload | AV crash at `0x5764BD` | Permanent `SceneActor::LookupCompByType (0x5764A0)` NULL-owner guard (blocked 3 crashes in PoC #1) |
| Child-actor pool exhaustion during large pack spawns | Silent pack spawn failures | The player's child pool stayed at 3/100 across 39 live cheat spawns (PoC #2), so the cheat spawns do not use it. Spawns are paced (150 ms) and dead bodies leave via `RequestLeave(0x19)` after 4 s (36/36 live). The true ceiling is still unmeasured (Ctrl+Alt+9 bench, CP-Q6). `SpawnMiniGameCharacterReq` was ruled out (needs a live minigame) |
| Map-scale density (238–300 enemies per map) overloads the client or the server pump | Frame drops, stalls, refused spawns | Packs gated by the number left alive, a minimum gap and a minimum frame rate; per-actor logging summarised during density runs (every log line is flushed); Load lines and a Density summary measure fps, pump time and peaks before density is raised (CP-Q19) |
| Automatic reward grant writes a malformed item into the persisted inventory | Save corruption that survives mod removal | Vanilla item keys only. Validate the `TrItemValue` parser (`0x27A2E30`) offline before any live use. Live-test on a dedicated slot: grant, save, reload, uninstall, reload. Keep ground drop as a fallback (CP-Q16) |
| Ally-to-hostile override leaks into `MainField` faction standings | Permanent friendly-NPC hostility / save corruption | Scope `RelQuery (0x253A660)` hook strictly to mod-spawned actor keys inside active instance runs; never mutate vanilla actors or `FactionManager` |
| Quest-locked gates/bridges in outdoor strongholds under `_disableGamePlayTrigger=1` | Blocked map progression | Curate and live-verify open-access landmarks, courtyards, and Abyss arenas for the tileset pool |
| Save corruption / Steam Cloud contamination | Broken vanilla save on mod uninstall | `_isSaveEnabled=0` + `CheckSaveRules` dual block, external `%LOCALAPPDATA%\CelestialPath\` profile, `knowledge_info=0` on DMM item, full save backups + test slot |
| DX12 overlay conflicts with ReShade / RenoDX / DLSS Frame Generation | Flicker or crash on `Present` | Dedicated PoC #1.5 verification with pre-FG swapchain hook ordering and clean `WndProc` input handoff |
| Game patches shifting RVAs or sequential table keys | Broken hooks or mismatched IDs | Resolve all table keys by name (base + DLC); isolate address/gate header + automated offline gate replay |

---

## 6. Open Questions

| ID | Question | Status / Resolution |
| --- | --- | --- |
| CP-Q1 | Exact 2.06.1 packet layout and worker for `TrocTrMoveFieldCheatReq` / `MovePlayerByCheatReq`? | **Resolved (1A):** Both are shipping NO-OP stubs. Real entry is `TrocTrReloadStageStartReq` (`0x2E97050` -> `0x2C89170` -> `MoveField` `0x3019440`, 53B, arbitrary coords when `anchorActorKey=0`). |
| CP-Q2 | How does `ReturnFromInstanceField` restore state, and what does `_isRollbackOnExit` roll back? | **Resolved (1A/1B):** `0x7562A0` checks `[FieldInfo+0x7A]`; when `0` (`Field 200`/`300`), returns without inventory rollback. |
| CP-Q3 | Do `BossRushField(300)` and `RoguelikeField(200)` stream arbitrary `MainField` outdoor terrain/collision/lighting cleanly? | **Live-Verified (Phase 2 PoC #1, 2026-12-11):** Both `Field 300` and `Field 200` stream Hernand Village cleanly with zero vanilla NPCs and zero errors. |
| CP-Q4 | Reuse existing `Field 200`/`300` or add a custom `MappingField` row? | **Decided (Phase 2 PoC #1, 2026-12-11):** Reuse `RoguelikeField(200)` (`_isLootable=1`, `_disableGamePlayTrigger=1`, `_isSaveEnabled=0`, `_enableAutoSpawn=0`) as primary mapping field and `BossRushField(300)` (`_disableInstantRevive=1`) as boss/hardcore option—no custom `fieldinfo` required. |
| CP-Q5 | Great Library (`52002`) vs Garden of Trials (`52004`) as hub? | **Decided (1C):** Dual hub support—Great Library primary (base game), Garden of Trials secondary (DLC_01). |
| CP-Q6 | Exact concurrent spawn ceiling of `TrocTrSpawnCharacterCheatReq` vs `TrocTrSpawnMiniGameCharacterReq`? | **Partly resolved (2026-12-12):** `SpawnMiniGameCharacterReq` needs a live minigame object (unknown slot key → null deref `0x2CD5E44`). Live, 13 concurrent cheat spawns never touched the player's child pool (3/100). The ceiling is still unmeasured: the optional Ctrl+Alt+9 bench was not run. The `0.4.0-dev.2` density and stress runs (238 / 300 in total) count and log every refused spawn. |
| CP-Q7 | Scoped `RelQuery` hook vs per-actor `BaseFaction` override for zero `MainField` faction leakage? | **Live-Verified (PoC #2 `0.3.0-poc2`, 2026-12-12):** The `RelQuery (0x253A660)` hook turned Ally into Enemy against the player for run actors only (6,291 overrides in one run). Twisted soldiers attacked the player, did not fight bandits, and raised no crime. `MainField` NPCs were normal after the return. The `0x260E610` bypass did not matter in practice. |
| CP-Q8 | Ground loot pickup on `Field 200` (`_isLootable=1`) vs `Field 300` (`_isLootable=0`) with `TrocTrSpawnItemToGroundByCheatReq`? | **Live-Verified for Field 200 (2026-12-12):** `720002 x5` dropped next to the player in both runs (`err=0`). Field 300 was not tested. Superseded for Phase 4 by CP-Q16 (automatic grant). |
| CP-Q14 | Does calling Troc cheat handlers from the server pump (341 hook) spawn/kill/scale reliably, and does `ApplyToActor` run synchronously inside the handler? | **Live-Verified (2026-12-12):** 39/39 spawns, 4/4 `VaryStat` and 2/2 ground-loot calls succeeded with 0 refusals. `ApplyToActor` ran synchronously inside the spawn handler: every spawn was captured. Bandit spawns apply twice (consecutive keys); soldiers and bosses apply once. |
| CP-Q15 | Does `Actor::RequestLeave(0x19)` remove dead cheat spawns cleanly (no pool leak, no hang) when called under an actor lookup scope? | **Live-Verified (2026-12-12):** 36/36 calls returned `res=0` (state `0x10 → 0x20`): 24 dead bodies about 4.3–6.6 s after death, and 12 living actors on abort, all gone within 0.25 s. No hang or leak was seen. 3 bodies were removed by the game first and were handled. |
| CP-Q16 | How should map rewards be granted automatically on completion without risking the persisted save? | **Open (Phase 4).** The tester wants an automatic grant, not a ground drop. Candidates: `TrocTrCreateItemFromTrItemValueCheatReq (0x2E337C0)`, whose 369 B payload is partly inferred and needs the parser `0x27A2E30` validated; or a vanilla reward/drop-set grant path, still to be researched. Either way: vanilla item keys only, and a live save/reload/uninstall check. **2026-12-13:** the owner questions the ground drop even as a fallback: drops sometimes appear in mid-air, and items on the ground are hard to see in this game. The player-facing delivery method stays open until the inventory grant (Issue `#19`) is tested; the drop remains an engine test path only. |
| CP-Q17 | Do real boss characters keep their AI, patterns and HP bar when cheat-spawned outside their native arena? | **Open (Phase 4).** PoC #2 showed that HP scaling alone (bandit leader `50011`, max HP +3000) gives a long fight but not a threatening one. The spawn verification harness (`0.4.0-dev.1`, Issue `#18`) spawns any candidate by name and logs its class, relation and movement; built and offline-verified, not yet live. `0.4.0-dev.3` lists the design track's eight boss candidates (`design/BOSS_CANDIDATES.md`) after the bandit-leader control; all eight pass the mercenary/summon screen. Staged, not deployed. |
| CP-Q18 | What is the second actor that every bandit cheat spawn applies (two consecutive keys), and does it leave with its parent? | **Open (Phase 4).** The harness tracks it as a `companion`: logged, never counted as a kill, and sent away through the gated `RequestLeave(0x19)` 1 s after its parent is gone (cheat spawns only). Awaiting the live log. |
| CP-Q19 | Can one run spawn, count and clean up a full map's worth of enemies (238, up to 300; design track `#13`), and what does it cost in frame rate and server-pump time? | **Open (Phase 4).** The `0.4.0-dev.2` density test (`Ctrl+Alt+D`: 238; `Shift`: 300; packs of 24, the next pack when 2 or fewer are left alive) logs Load lines every 10 s and a Density summary with the peaks of living primaries, companions and bodies, the frame rate and the pump time. Built and offline-verified, not yet live (`reports/density-test-build-2026-12-13.md`). |
| CP-Q9 | Default gate/bridge/stronghold phase states under `_disableGamePlayTrigger=1`? | **Verify during tileset curation (Phase 3–4).** |
| CP-Q10 | Player death behavior under `_disableInstantRevive=1` and N-portal retry flow? | **Phase 3–4.** |
| CP-Q11 | Cleanest Umbra completion check keys? | **Resolved (1E):** Quest `1000726`, Knowledge `1000562` / `1001079` (with INI override toggle). |
| CP-Q12 | Overlay UI backend compatible with ReShade/RenoDX/DLSS FG? | **Live-Verified (Phase 2.5 PoC #1.5, 2026-12-12):** Standalone DX12 Dear ImGui v1.91.9 + embedded `1344x756` DX12 SRV texture + `ImDrawList` coexists cleanly at `5120x2160` HDR with Streamline DLSS FG, ReShade, and third-party ASI mods. |
| CP-Q13 | In-game item trigger for custom overlay UI? | **Live-Verified (Phase 2.5 PoC #1.5, 2026-12-12):** Official DMM `Celestial Astrolabe` (`997001`/`997011`, `knowledge_info=0`) + `OpenUIAck (0xD8B9F0)` + `UiPhaseManager::RequestMenu (0x769AB0)` auto-close + `GetMenuTimeScale (0x3A7A3D0)` world pause; clean save load verified on uninstall. |

---

## 7. Decision Log

| Date | Decision | Rationale |
| --- | --- | --- |
| 2026-12-11 | Named the project **Celestial Path** in a standalone workspace | Fits PoE homage + Abyss Atlas/rift theme; strictly separated from sibling modding projects. |
| 2026-12-11 | Anchored lore in **Post-Umbra endgame** (Alustin & White Crow, Great Library Celestial Atlas / Forbidden Chronicles) | Seamlessly extends main-story lore and justifies outdoor instances, twisted allied factions, and mutated encounters. |
| 2026-12-11 | Adopted **engine-native shared-`rootlevel` instance fields** instead of custom `.palevel` terrain | Native terrain, collision, lighting, and navmesh already exist for both Abyss arenas and all of Pywel. |
| 2026-12-11 | Replaced stub `MoveFieldCheatReq` with **`TrocTrReloadStageStartReq` (`0x2E97050` -> `0x2C89170` -> `0x3019440`)** + **`ReturnFromInstanceField` (`0x7562A0`)** | 2.06.1 disassembly proved cheat move handlers are NO-OPs, whereas `ReloadStageStartReq` accepts arbitrary `FieldInfoKey` + 40B `Transform` without an arena whitelist. |
| 2026-12-11 | Adopted **dual hub support** (Great Library `52002` primary, Garden of Trials `52004` secondary) | Great Library ships in base game and fits Alustin/White Crow lore; Garden of Trials sits 520 m away for DLC owners. |
| 2026-12-11 | Locked **standalone DX12 Dear ImGui + DX12 SRV textures + `ImDrawList`** and **official DMM Astrolabe item (`itemuseinfo 1009309` clone, `knowledge_info=0`)** | `bsx/ui.h` limits `BSX.Overlay.UI/1` to 11 form widgets / 32 max / no textures or canvas. A standalone `knowledge_info=0` DMM item vanishes cleanly on uninstall while delivering native inventory/quickslot immersion. |
| 2026-12-11 | **PoC #1 Passed Live Verification** — locked `RoguelikeField(200)` as primary mapping field, `BossRushField(300)` as hardcore/boss option, and `MoveField (0x3019440)` promotion + `SendActorAppear (0x2F43AC0)` OOM breaker + `LookupCompByType (0x5764A0)` NULL guard as permanent core | Full `1 -> 300 -> 1 -> 200 -> 1` outdoor round-trip succeeded cleanly in Hernand Village with zero crashes, zero NPC leakage, and restored merchant interaction. |
| 2026-12-11 | Published repository at `alkimiya-works/celestial-path` under an **English-only repo & Conventional Commits** standard | Standardizes docs, reports, code, commits, PRs, and GitHub Issues for clean long-term maintenance and Orca task integration. |
| 2026-12-12 | **PoC #1.5 Passed Live Verification (`0.2.3-poc1.5`)** — locked standalone DX12 ImGui + embedded SRV star-chart + DMM Astrolabe (`997001`/`997011`) + native `GetMenuTimeScale (0x3A7A3D0)` pause + `UiPhaseManager::RequestMenu (0x769AB0)` auto-close | Proven at `5120x2160` HDR alongside DLSS FG & ReShade; immediate `184–223 ms` `Field 1 <-> 200` transitions from Inventory and clean vanilla save load after uninstall. |
| 2026-12-12 | PoC #2 drives spawn/kill/VaryStat/item rewards through the game's **own cheat Troc handlers** called on the server realm pump (341 hook), sender = player body | Reuses verified wire formats and the engine's own validation and replication; no hand-built actors or replicated state. |
| 2026-12-12 | Reclamation uses **`Actor::RequestLeave(0x19, [0x737BC68])`** (stub `0x235FEA0`, previously mislabelled `RemoveChild`), gated by two soft `.sxdata` gates | Exactly the engine's cheat-cleanup despawn at `0x3090000`; restricted to cheat spawns (vtable `0x60F2708`, spawn reason `0x21`), never the player. |
| 2026-12-12 | Dropped `TrocTrSpawnMiniGameCharacterReq` from the pool benchmark | Needs a live minigame object (unknown slot key → null deref `0x2CD5E44`); benchmarking it would crash rather than measure. |
| 2026-12-12 | Twisted-ally hostility via a **scoped `RelQuery` hook** (run-spawned keys only, off outside runs) | Client AI drops aggro on Ally (`0xA725A2`), so an answer override is required; crime check treats Enemy as no crime; vanilla actors and `FactionManager` are never written. |
| 2026-12-12 | Field 300 **direct inventory reward is opt-in (default off)**; Field 200 uses ground loot | The 369 B `TrItemValue` payload is partly inferred; ground loot cannot write the inventory unless the player picks it up. |
| 2026-12-12 | Combat keys live only in the INI, resolved **by name** (`analysis/resolve_keys.py`, CDMW alpha.8, base + DLC) | Sequential keys shift across patches; code defaults are 0 and a run refuses to start without keys. |
| 2026-12-12 | **PoC #2 Passed Live Verification (`0.3.0-poc2`)**: server-pump Troc calls, `RequestLeave(0x19)` reclamation and the scoped `RelQuery` hostility override become the Phase 4 combat core | Three runs in Field 200 with 0 refusals, 36/36 reclamations, two completed runs, no infighting or crime, and a clean deferred return and save reload (see the live verification report). |
| 2026-12-12 | Map rewards move from a **ground drop to an automatic grant on map completion** (Phase 4); ground drop stays as a fallback | Playtest feedback: picking a drop off the ground does not fit map completion. The grant writes persisted inventory, so it must pass offline payload validation and a live save/reload/uninstall check first (CP-Q16). |
| 2026-12-12 | Map bosses come from **real boss characters**; HP/stat scaling becomes a tier modifier, not the source of difficulty | Playtest feedback: the HP-scaled bandit leader had a large HP pool but bandit AI, so the fight was not threatening (CP-Q17). |
| 2026-12-12 | Phase 4 runs as **two tracks**: a design track (user-run design bot, Issues `#10`–`#16`) and an engine track (Issues `#17`–`#23`), joined by the engine contract in Issue `#10` | Design decisions (tiers, modifiers, rewards, bosses) and engine work (hooks, Troc calls, save safety) need different skills and can move in parallel. |
| 2026-12-12 | Test spawns are chosen **by internal character name** in `[TestSpawn]`, resolved offline by `analysis/resolve_keys.py`; the runtime reads keys only | The design track works with names; keys shift across patches; no table lookup at runtime. |
| 2026-12-12 | Extra actors applied by one spawn are tracked as **companions**: not kills, not part of the alive count, and sent away only through the gated `RequestLeave(0x19)`, never killed | Keeps the PoC 2 behaviour (the second bandit actor was untracked and the return was clean) while making the actor visible and cleaning it up when its parent is gone (CP-Q18). |
| 2026-12-13 | Map-scale density is measured with **density (238) and stress (300) runs that deliver the roster in packs of 24; the next pack comes when 2 or fewer are left alive** (plus a minimum gap and a minimum frame rate), before any map content is built on it | The design track's maps need 238–300 enemies; PoC 2 spawned 12. Playtest direction: sequential packs that overlap slightly feel better than one flood or waiting for a clear field. At most 26 are alive at once, so the load stays bounded; pack size and the threshold are INI values (CP-Q19). |
| 2026-12-13 | Every character name the engine spawns passes a **mercenary/summon screen** in `analysis/resolve_keys.py`: `_spawnActorType` 4 is refused, and `_isHirable=0`, `_mercenaryInfo=255`, `_ownedMercenaryCharacterInfo=0` and `_vehicleInfo=0` are required in every archive copy | This is the table form of the "nativeType 4" rule (RESEARCH.md, Known Engine Constraint 3). In 2.06.1 all 317 rows with `_spawnActorType` 4 are hirable companions, every type 5 row has a vehicle and mercenary profile, and every type 6 row is hirable, so only type 3 rows (6,330) pass. A spawn can therefore never reach the persisted mercenary, pet or mount data. |
| 2026-12-13 | Owner decisions on the design review: (1) design pacing follows the **engine pack model** (packs of 24, next pack at 2 or fewer left); (2) the **Constellation board stays a native Skills tab goal** (Issue `#44`, clean-room research from `CrimsonDesert.exe` only) with an Atlas overlay page as the fallback; (3) the **player-facing reward delivery method stays open** | (1) The design PRs assumed one encounter of at most 12, fully resolved before the next, which contradicts the playtest direction. (2) The native tab was the owner's proposal; nothing about adding a tab to `SkillTreePanel` is known yet, so a fallback keeps progression work unblocked. (3) Ground drops sometimes appear in mid-air and are hard to see; the inventory grant (Issue `#19`) decides it. |
| 2026-12-12 | The run HUD (slain / remaining / on field) is drawn by the existing DX12 overlay **while the Atlas is closed**, with no input, no focus and no cursor change | Players need the counts during a run; the overlay already owns Present. The game keeps every input and its own cursor while the Atlas is closed. |

---

## 8. Progress Tracker

| Phase | Status | Notes |
| --- | --- | --- |
| Phase 0 — Concept & 2.06.1 Baseline | **Completed** (2026-12-11) | `data/2.06.1/baseline_2026-12-11.json`, `reports/spike-2026-12-11.md` |
| Phase 1 — Core Static Analysis (1A–1F) | **Completed** (2026-12-11) | `reports/phase1-static-analysis-2026-12-11.md`, `phase1_findings.json`, `phase1_troc_sites.json` |
| Phase 2 — PoC #1 Instance Round-Trip | **Live-Verified** (2026-12-11) | `0.1.3-poc1` (104/104 gates, 7 hooks), `1 -> 300 -> 1 -> 200 -> 1` passed, `reports/poc1-live-verification-2026-12-11.md` |
| Phase 2.5 — PoC #1.5 DX12 ImGui + DMM Item | **Live-Verified** (2026-12-12) | `0.2.3-poc1.5` (123/123 gates, 9 engine hooks + DX12), HDR 5K2K + DLSS FG/ReShade + Astrolabe + native pause + auto-close, `reports/poc1-5-live-verification-2026-12-12.md` |
| Phase 3 — PoC #2 Packs, Hostility & Loot | **Live-Verified** (2026-12-12) | `0.3.0-poc2` (253/253 gates, 15 hooks); stages A–E passed (2 completed runs, twisted hostility, 36/36 reclamations, deferred return); `reports/poc2-build-2026-12-12.md`, `reports/poc2-live-verification-2026-12-12.md` (Issue `#4`) |
| Phase 4 — Alpha MVP Mapping Loop | **In progress** (2026-12-12) | Two tracks (design `#10`–`#16`, engine `#17`–`#23`). Spawn verification harness `0.4.0-dev.1` (Issue `#18`) built and offline-verified (253/253 gates), awaiting live test: `reports/spawn-harness-build-2026-12-12.md`. Density / load test (238 and 300 actors in packs of 24) and run HUD `0.4.0-dev.2` built on the same branch and offline-verified (253/253 gates), deployed through DMM on 2026-12-13 (it includes the harness), awaiting live test: `reports/density-test-build-2026-12-13.md` (CP-Q19). `0.4.0-dev.3` adds the eight boss candidates and the mercenary/summon screen to the harness; built and offline-verified (253/253 gates), staged, not deployed. Engine review of design PRs `#28`, `#31`, `#32`, `#34` and `#45` delivered to the design track on 2026-12-13; all held. Reward grant static analysis (Issue `#19`, CP-Q16) in progress. Target: 5–8 curated tilesets, Tiers 1–5, modifiers, objectives, external profile |
| Phase 5 — Expansion & Polish | Planned | Full Atlas tree, 15–20+ tilesets, audio/lore polish, patch automation |

---

## 9. Session Handoff Workflow

1. Read `AGENTS.md` -> `ACTIVE_WORK.json` -> `PLAN.md` (Section 8) -> `RESEARCH.md`.
2. Run offline verification (`source/verify_gates.py` and `source/build.ps1`) before proposing any live test.
3. Update `ACTIVE_WORK.json`, `PLAN.md` (Sections 6–8), `RESEARCH.md`, and dated reports in `reports/` at the end of every milestone.
