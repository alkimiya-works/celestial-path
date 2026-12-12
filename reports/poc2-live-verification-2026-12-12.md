# Celestial Path — PoC #2 Live Verification Report (2026-12-12)

- **Target build:** `CrimsonDesert.exe` **2.06.1** (`1.0.0.3850`, SHA-256 `08d72c2b1a7c938c50ff17b328b7f6719ccf84cefd58c67ae8d0e68676a4f954`)
- **Verified build:** `Celestial Path 0.3.0-poc2`
  - `CelestialPath.asi` SHA-256 `7B12EC4781DFBC6822879ED3928C58F559ED0D1D6E35E9EE09680111BCB2A106`
  - `CelestialPath.ini` SHA-256 `CBF5F4760FF8A06F54889E7F0D50AC2C0B73145EABA06EACFEA2A0B44051935C`
  - 15 engine hooks plus the DX12 overlay hooks; 253/253 offline gates
  - Deployed through DMM ([poc2-build-2026-12-12.md](poc2-build-2026-12-12.md) §8)
- **Session:** `pid=28812`, 13:59–14:17 local time. Run on a dedicated test save slot after a full save backup.
- **Evidence:** `bin64\CelestialPath.log` (727 lines; a local copy is kept under the gitignored `backups/` folder) and the tester's in-game observations.
- **Verdict:** **PoC #2 PASSED (live-verified).**
  - Inside `RoguelikeField (200)`, one full cycle ran end to end, twice:
    - pack spawning;
    - kill tracking with reclamation of dead spawns;
    - an HP-scaled boss;
    - the reward payout;
    - completion.
  - The second run (twisted) also verified the run-scoped hostility rule.
  - An aborted run returned to `MainField` safely, and the test slot saved and reloaded cleanly.
  - Optional stages F (pool bench) and G (Field 300 direct inventory) were not run.

---

## 1. Environment

- **Display:** swap chain `5120x2160`, `fmt=24`, 3 buffers; UI scale `2.00`.
- **Hook chain:**
  - `Present` / `Present1` / `ResizeBuffers` / `ResizeBuffers1` were reached through `sl.interposer.dll` (Streamline / DLSS FG).
  - `ExecuteCommandLists` was reached through `dxgi.dll` (ReShade).
- **Other mods:** the user's other DMM-managed ASI mods were active.
- **Stability:** no crash, hang or freeze during the session. The game was still responsive at 14:17.

## 2. Stage Results

| Stage | Result | Log evidence |
| --- | --- | --- |
| **A**: gates and hooks (MainField) | **PASS** | See §2.1 |
| **B**: test spawn (Field 200) | **PASS** | See §2.2 |
| **C**: standard run (Field 200) | **PASS** | See §2.3 |
| **D**: twisted run (Atlas) | **PASS** | See §2.4 |
| **E**: abort, return and save | **PASS** | See §2.5 |
| **F**: pool bench (optional) | Not run | — |
| **G**: Field 300 direct inventory (optional) | Not run | — |

### 2.1 Stage A: gates and hooks

- Startup at `13:59:19.721`:
  - `Hooks ready (15)`, with no `Gate failed` line.
  - The combat config had all keys nonzero: packs `50025/50028/50027`, twisted `53201/53202/53228`, boss `50011`, HP stat `1000000`, reward `720002 x5`.
- Status hotkey at `14:06:19`:
  - `Combat diag: exec=70720 from349=67998 ... refusals=0`.
  - Server player key `0xA0100001`.
- `14:06:23`: `Run start refused: only inside RoguelikeField(200) or BossRushField(300) (field=1)`.

### 2.2 Stage B: test spawn

| Time | Event |
| --- | --- |
| `14:06:52.577` | Test spawn `char=50025`, key `0xB0100E95`, 6.02 m ahead; RTTI `ServerNormalInGameActor`, `reason(D)=0x21`; `apply calls=2` (keys `0xB0100E95`, `0xB0100E96`) |
| `14:06:58.864` | `NotifyDead: tracked key=0xB0100E95 reason=8 killer=0xA0100001` (the player) |
| `14:07:04.571` | `RequestLeave ... reason=0x19 -> res=0x00000000 (OK) state 0x0010 -> 0x0020` |
| `14:07:05.475` | `Track: ... body reclaimed 6610 ms after death` |

The player child-actor pool stayed at `3/100` before and after the spawn.

### 2.3 Stage C: standard run (Run #1)

| Time | Event |
| --- | --- |
| `14:07:14.452` | `Run #1 START field=200 profile=standard packs=3x4` |
| `14:07:16.558` | `spawn plan done: 12/12 tracked (0 failed)`, 2.1 s after start; pool still `3/100` |
| `14:07:40.003` | `purge complete (12/12 pack kills)` at 25.5 s |
| `14:07:43.062` | Boss `char=50011`, key `0xB0100F2E`, 10.01 m ahead |
| `14:07:43.065` | `Boss VaryStat ... op=1 amount=3000 -> err=0 (OK)` (max HP +3000) |
| `14:07:43.066` | `Boss VaryStat ... op=0 amount=100 modeA=1 -> err=0 (OK)` (refill) |
| `14:08:22.751` | Boss killed by the player, 39.7 s after it spawned |
| `14:08:22.761` | `Reward (ground loot 0x2E339F0, field 200): item=720002 x5 ... err=0 (OK)` |
| `14:08:22.762` | `Run COMPLETE in 68.3s` |

- **Bodies:** 11 of 13 were reclaimed with `RequestLeave` (`res=0`). The game removed the other 2 first (`body removed by the game`).
- **One kill was not the player's.** Pack member `0xB0100EB4` died with `reason=7 killer=0xB0100EB4` (itself, likely a fall). It still counted toward the purge.

### 2.4 Stage D: twisted run through the Atlas (Run #2)

| Time | Event |
| --- | --- |
| `14:11:37.476` | `Celestial Astrolabe` use intercepted (`OpenUIAck`); Atlas opened |
| `14:11:45.868` | `Umbra's Shattered Horizon` queued (`targetField=200 autoRun=1 profile=1`) |
| `14:11:49.852` | Field 200 observed |
| `14:11:53.855` | `Atlas auto-start` (4.0 s after arrival) |
| `14:11:54.566` | `Run #2 START profile=twisted packs=3x4 twisted/pack=2` |
| `14:11:55.252` → | `RelQuery override (client realm): <twisted> vs 0xA0100001: 2 -> 0` (Ally → Enemy), in both directions |
| `14:11:58.096` | `12/12 tracked (0 failed)`: 6 Hernand soldiers (`53201/53202/53228`) and 6 bandits |
| `14:12:23.367` | Purge complete at 28.8 s |
| `14:12:26.370` | Boss spawned; both `VaryStat` calls OK |
| `14:12:49.633` | Boss killed, 23.3 s after it spawned |
| `14:12:49.792` | Reward ground loot OK; `Run COMPLETE in 55.2s ... overrides=6291` |

- **Kills:** every twisted-soldier death with a logged killer was killed by the player. No bandit-on-soldier kill was logged.
- **Bodies:** 12 of 13 were reclaimed (`res=0`); the game removed 1.

### 2.5 Stage E: abort, deferred return and save (Run #3)

| Time | Event |
| --- | --- |
| `14:13:50.076` | `Run #3 START profile=standard`; 12/12 tracked at 2.1 s |
| `14:13:52.472` | Return hotkey pressed |
| `14:13:52.494` | `Return 'hotkey return (reload)' deferred up to 1500 ms while spawned actors leave` |
| `14:13:52.575`–`.589` | 12 × `Reclaim (abort command): RequestLeave ... res=0 (OK)` |
| `14:13:52.825` | All 12 `left on request (no death seen)` |
| `14:13:52.850` | `Return: combat cleanup finished; continuing` (0.38 s after the hotkey) |
| `14:13:53.054` | `CrossFieldTransfer targetField=1 errNo=0 (OK)` |
| `14:13:57.363` | Back in MainField; combat state reset |
| `14:14:24` | The test slot `save.save` was written (file timestamp) |
| `14:14:29.915` | Save loaded; the player key was learned again and MainField streamed normally |

- **Save checks:** no `Save refused` line appears in the session. The `14:14:24` save passed the save check but is not in the log, because passing save checks are logged only for the first 40.
- **Saves inside Field 200:** the game made no save attempts there. The save-check counter stayed at 34 for the whole time inside the instance. So the run-time save block never had to act; it is neither proven nor disproven by this session.

### 2.6 Session Totals

| Metric | Value |
| --- | --- |
| Spawn requests | 39 (1 test + 36 pack members in 3 runs + 2 bosses); 0 failed, 0 refusals |
| `RequestLeave` calls | 36: 24 dead bodies + 12 aborted living actors; all `res=0` |
| Bodies removed by the game first | 3 (handled; no double removal) |
| `Error.Lookup` refusals | 0 |
| Player child-actor pool | `3/100` throughout; the cheat spawns did not occupy the player's child container |

## 3. Tester Observations (In Game)

- **Twisted soldiers:** they attacked the player. They did **not** fight the bandits.
- **No crime:** killing the twisted soldiers raised no crime or wanted level.
- **Boss:** it had a clearly larger HP pool. With bandit-leader AI, though, the fight was **not threatening**.
- **Reward:** the Silver Ore drop appeared next to the player.
- **After the return to MainField:** vanilla NPCs and soldiers behaved normally.
- **Visual problems:** none reported (no T-pose spawns, no actors that stayed, no stuck save block).

## 4. Findings and Follow-ups

1. **Ground-drop rewards work but are not the intended experience.** Tester feedback: rewards should be granted automatically when the map is completed. This is recorded as a decision (PLAN §7) and as CP-Q16.
   - The existing direct-inventory path (`TrocTrCreateItemFromTrItemValueCheatReq`, `0x2E337C0`) uses a partly inferred 369-byte `TrItemValue`.
   - Granted items persist in the save, so the path needs static validation of the parser `0x27A2E30` and a live save/reload/uninstall check before it becomes the default.
2. **HP scaling alone does not make a map boss.** The bandit leader's AI is not threatening, however much HP it has. Phase 4 needs real boss characters with their own AI and patterns, with HP or stat scaling as a tier modifier on top (CP-Q17).
3. **Kill counting includes deaths the player did not cause.** One self-inflicted death counted toward the purge. Phase 4 should decide whether objectives count every death of a run actor or only player kills.
4. **Bandit spawns create two actors.** Spawns of `50025/50027/50028` call `ApplyToActor` twice, with consecutive keys; only the first is tracked. Soldier and boss spawns call it once. Nothing visibly stayed behind after reclamation, but Phase 4 should check what the second actor is and whether it leaves with its parent.
5. **Several logs are capped.** Passing save checks stop after 40 lines, `NotifyDead: tracked` after 24, and the per-pair `RelQuery override` lines after the first few. This hid some evidence (the `14:14:24` save, the killer of the last three deaths in Run #2). It is diagnostic only.
6. **The abort log wording is confusing.** `Run FAILED: ... 0 living actors removed` is followed by `Abort ...: 12 living actors asked to leave`. This is cosmetic.
7. **Run-time save blocking was not exercised** (§2.5). Keep it, and cover it in a later test, for example by forcing a save attempt during a run.

## 5. Exit Criteria (Issue `#4` / Phase 3)

- [x] Multi-pack spawning inside `RoguelikeField (200)`: 3 × 4 per run, 0 failures, through the game's own cheat Troc handler on the server pump (CP-Q14 resolved)
- [x] Twisted-ally hostility scoped to run actors: hostile to the player, no infighting with bandits, no crime, no MainField leakage (CP-Q7 resolved)
- [x] Kill tracking through `NotifyDead` and reclamation through `Actor::RequestLeave(0x19)`: 36/36 OK, no hang (CP-Q15 resolved)
- [x] Boss spawn with HP scaling through `VaryStat`
- [x] Reward payout: Field 200 ground loot (CP-Q8 resolved for Field 200; Field 300 untested)
- [x] Safe return to `MainField`, including the deferred return from an aborted run, and a clean save and reload on the test slot
- [ ] Child-pool ceiling benchmark (CP-Q6). Optional, not run.

## 6. Next Milestone (Phase 4 — Alpha MVP, Issue `#5`)

- **Automatic reward grant on map completion (CP-Q16).** Validate a direct-inventory path offline first, then live, on a test slot with save, reload and uninstall checks. Ground drop stays as a fallback.
- **Boss pool from real boss characters (CP-Q17).** Confirm that they keep their AI, patterns and HP bar when cheat-spawned outside their native arena. Then apply tier scaling.
- Curated tilesets, Tiers 1–5, map modifiers, objectives and the external Atlas profile, as already planned.
