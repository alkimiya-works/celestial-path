# Celestial Path — Density / Load Test and Run HUD Build & Offline Verification Report (2026-12-13)

- **Version:** `0.4.0-dev.2` (targeting *Crimson Desert* 2.06.1 / `CrimsonDesert.exe` `1.0.0.3850`)
- **Branch / Issues:** `feature/spawn-harness`, on top of the `0.4.0-dev.1` spawn harness (Issue `#18`). Engine-side check for the design track's map density (Issue `#13`); parent `#5`.
- **Verification scope:** offline only. The build, the strict warning checks, the native self-test, the headless DX12 smoke test, the non-game LoadProbe and the read-only gate replay (**253 / 253**) all pass. **Nothing in this report has been verified in game.** The HUD has only been compiled and smoke-tested headless; it has never been drawn over the game.
- **Staged package (`build/poc2/install/`):**
  - `CelestialPath.asi`: SHA-256 `FA4ABB9847D76CB5745887A0FFE03BB7B10C182E96D6434BE53F06E7D7D9217C`
  - `CelestialPath.ini`: SHA-256 `D51FF10201B6565F125128B0DE0988B6D8F5B98C28A856FE6A04CB565B1D820B`
  - `CelestialPath/celestial_atlas_bg.png`: SHA-256 `FC40A740529CA459583433D22A711326B8293F24FA260728A30307C236F2C66C` (unchanged)
  - `CelestialAstrolabe.field.json`: SHA-256 `AD02841B13C3500292226997D5F2CE72760D01BE0352D66D9115AAA375C6749A` (unchanged)
  - `HARNESS_TEST_GUIDE.txt`: SHA-256 `FA9ED15207670551A24719171DE28CE325C6E646EAC3902F693FF23EA5FADE9E` (new §2 density test)
  - `POC2_TEST_GUIDE.txt`: SHA-256 `FD25F82937E202A27DA913A4D6C1E7147BA145A4A880EB0FFF32A00987B53CD2` (unchanged)
- **Build inputs:** every changed source and guide has CRLF line endings, as a checkout with `core.autocrlf=true` produces (see the reproducibility note in `reports/spawn-harness-build-2026-12-12.md`).
- **Deployment:** not deployed. The live PoC 2 deployment (`0.3.0-poc2`) is still installed.

---

## 1. Purpose

The design track's map drafts ask for **238 required enemies per regular map (up to 300)** and ask the engine to measure the peaks of living primaries, companions and bodies before density goes up. PoC 2 spawned 12 actors per run. This build answers two questions on the live game:

1. **Count:** can one run spawn, track, count and clean up 238–300 cheat-spawned actors end to end?
2. **Load:** what happens to the frame rate and to the server pump over a map-length run?

The player also gets a HUD with the slain and remaining counts while the run is live.

**Pacing (playtest direction, 2026-12-13):** enemies arrive in **packs of 24**, one after another; the next pack comes when **about 2** of the earlier packs are left alive, not only after every one is dead. A first draft (waves of 12, next wave whenever the field held 12 or fewer, separate stress caps) was replaced before any commit or deployment.

## 2. What Was Built

### 2.1 Controls

| Control | Action |
| --- | --- |
| `Ctrl+Alt+D` | Density run: `[Density] Total` (238) actors |
| `Shift+Ctrl+Alt+D` | Stress run: `[Density] StressTotal` (300) actors, same pack rules |
| Atlas sidebar | "Density Test (238)" and "Stress Test (300)" buttons next to the standard and twisted run buttons |
| `Ctrl+Alt+8` | Abort, as before (the run is recorded as FAILED) |
| `Ctrl+Alt+6` | Status, now with a "Run counts" line (pack, waiting reason, peaks) |

Density runs use the existing run machine and mailbox (profiles 2 and 3 in the 4-bit profile field). Like every run, they start only inside `RoguelikeField (200)` or `BossRushField (300)`.

### 2.2 Packs

- The `[Spawn] PackKeys` roster is spawned in packs of `WaveSize` (24): 238 = 10 packs (the last one 22), 300 = 13 packs (the last one 12). All density actors are `pack` actors.
- Pack *p* arrives from direction *p* mod `Ring` (6) around the player, `Radius` (14 m) out; its members stand on a circle of `Spread` (6 m) around the pack centre, about 1.6 m apart. Positions are relative to the player, as in PoC 2.
- One spawn per `[Spawn] IntervalMs` (150 ms), as before: a pack of 24 takes about 3.6 s.
- Before the first member of each pack, a pure gate function decides (in this order):
  1. **Track set full:** the plan is cut at the actors already attempted (logged).
  2. **Gap:** wait at least `WaveGapMs` (2000 ms) after the previous pack finished spawning.
  3. **Field not clear:** wait while more than `NextWaveAt` (2) primaries of the earlier packs are alive. At most `WaveSize + NextWaveAt` (26) are alive at once. `NextWaveAt=0` waits for a clear field.
  4. **Low frame rate:** wait while the client runs below `MinFps` (15) **and** our actors are alive. A missing sample (0 fps) never blocks. `MinFps=0` disables the check.
- After the last kill the run continues as usual: `BOSS_PENDING` → boss → `REWARD` → `COMPLETE`. `[Density] Boss=0` skips the boss.
- Time limit: `[Density] MaxRunSeconds` (1800 s) instead of `[Combat] MaxRunSeconds` (900 s).
- `WaveSize` and `NextWaveAt` accept up to 60 each, for a heavier load test.

### 2.3 Capacity

Tracked entries are compacted only between runs, so a run keeps every entry it creates. Bandit spawns also create a companion entry each (CP-Q18).

| Limit | PoC 2 / dev.1 | dev.2 |
| --- | --- | --- |
| Track set | 96 | 1024 |
| Run key set (open addressing) | 256 | 2048 (always at least twice the track set) |
| Death ring | 128 | 512 |
| Largest plan | 96 − 2 − tracked | (1024 − tracked − 16 reserved) / 2 = 504 on an empty set |

`[Density] Total` and `StressTotal` are capped at 400, so a full plan with one companion per actor and the 16-entry reserve (boss, test spawns) always fits.

### 2.4 Run HUD

- Drawn by the existing DX12 Present hook while the Atlas is **closed**, only when a run is live (`SPAWNING`…`REWARD`, or a pool bench) inside field 200 or 300, and for 10 s after the run ends. `[Overlay] RunHud=0` turns it off; `HudX` / `HudY` place it (fractions of the screen).
- Shows: profile and phase; **Slain** *k* / planned; **Remaining** (planned − slain − vanished − refused spawns) and how many are on the field; a progress bar; pack *p* / *P* and "next at 2 left" while packs are still to come; vanished and refused counts when non-zero; boss state; run time; frame rate and worst frame of the last second; "RUN COMPLETE" or "RUN FAILED".
- The window takes no input, no focus and no navigation. While the Atlas is closed, `io.MouseDrawCursor` is off and `ImGuiConfigFlags_NoMouseCursorChange` is set, so the Win32 backend never calls `SetCursor`. The window procedure still forwards nothing to ImGui while the Atlas is closed (unchanged).
- When the Atlas closes, `AddFocusEvent(false)` clears ImGui's held keys, because key-ups after closing never reach ImGui.
- The client pump refreshes the combat part of the overlay snapshot every 100 ms inside fields 200/300 (the full snapshot is still rebuilt once per second).
- The Atlas sidebar now shows slain / remaining / on field, the pack line, and the profile name.

### 2.5 Load Metrics

- **Client frame clock** (`FrameLoop::Update`, QPC): frames in the last second and the longest frame interval in it.
- **Server pump time:** each pump step (command + step) is timed with QPC while a run is active.
- **Load lines** (density runs): at each pack start and every 10 s. Each line gives the pack, living primaries (peak and the next-pack threshold), companions, bodies, actors still in the world, tracked entries, slain / planned, vanished, fps and worst frame, pump average / maximum / step count since the last line, the player child pool (diagnostic) and the number of suppressed log lines.
- **Density summary** at `COMPLETE` or `FAILED`: planned, attempted, slain, vanished, failed spawns, packs, run time, the peaks, the minimum fps and worst frame, the worst pump step, packs held for low fps, and session-wide refusals, ring overflows and companion outcomes.
- **Quiet logging:** every log line is written and flushed to disk on the calling thread, which would put thousands of flushes on the server thread in a 300-actor run. A density run (`QuietLogs=1`) writes the first 40 per-actor lines (spawn, death, body reclaimed, companion left), then only counts them. Boss lines, refusals, failed reclaims, untracked spawns and VANISHED actors are always written.

### 2.6 Unchanged Safety Rules

- No new hooks and no new game addresses: the 15 hooks and 253 gates are the PoC 2 set.
- Runs start only inside fields 200 and 300; the save block and the deferred return cover living run actors, as before.
- Hostility stays scoped to tracked run keys. Vanilla actors and `FactionManager` are never written.
- Standard and twisted runs keep their PoC 2 plan (`PackCount × PackSize`), positions and logging.

## 3. Changed Files

| File | Change |
| --- | --- |
| `source/combat_loop.c` | Density / stress profiles; pack gate; capacity; plan cap; load metrics, Load lines and summary; quiet logging; frame clock; pump timing; `[Density]`, `[Overlay] RunHud/HudX/HudY` and `[Keys] DensityRun` config; snapshot fields; status line |
| `source/overlay_bridge.h` | Profiles 2 and 3; HUD snapshot fields; `cp_run_remaining`, `cp_run_phase_is_live`, `cp_run_hud_visible` |
| `source/overlay_dx12.cpp` | Run HUD render path while the Atlas is closed; cursor and held-key handling; Atlas sidebar counts and density buttons |
| `source/CelestialPath.c` | `Ctrl+Alt+D` hotkey; 100 ms combat snapshot refresh; version `0.4.0-dev.2` |
| `source/CelestialPath.ini` | `[Density]` section; `[Overlay] RunHud/HudX/HudY`; `[Keys] DensityRun=D` |
| `source/selftest.c` | Suite 16 (see §4) |
| `source/HARNESS_TEST_GUIDE.txt` | §2 density and load test |

## 4. Offline Verification Results

| Check | Result | Evidence |
| --- | --- | --- |
| Gate replay (`source/verify_gates.py`) | **253 / 253 PASS** | Same gate set as `0.3.0-poc2`. Report: `build/poc2/gate-verification.json`. |
| Strict warnings (`-Wall -Wextra -Werror`) | **PASS** | Zig `0.17.1`, C11 core and self-test, C++17 overlay |
| Native self-test | **PASS** | Suite 16 added: density profile ids, names and the stress start word; capacity invariants (largest plan + companions + reserve fit; key set ≥ 2 × track set; plan cap); pack counts (238 → 10, 300 → 13); every gate branch and its edges (3 left waits, 2 left goes, `NextWaveAt=0`, gap, fps, room); a simulated 238 run killed one at a time (10 packs, every pack starts with at most 2 left, peak exactly 26 alive); the 300-entry plan (all `pack`, pack index, member); pack positions (8–20 m from the player, members at least 1.5 m apart); frame clock (window, worst frame, clock going backwards, bad input); remaining count with vanished and refused spawns; HUD visibility (fields, phases, linger, `RunHud=0`, combat off). The 2048-entry key set also passes the existing suite 12 fill test |
| Headless DX12 + WIC + ImGui SRV smoke test | **PASS** | `DX12_IMGUI_SRV_SMOKETEST_PASSED (tex=1344x756, srvSlots=2, gpuFence=2)`. It does not draw the HUD |
| LoadProbe (non-game host) | **PASS** | `initialization_status=0`, `log_created=0` |

## 5. Open Items for the Live Test

1. **Cheat-spawn ceiling (CP-Q6).** Still unmeasured. A refused spawn is counted ("Refused N spawns" on the HUD, `failedSpawns` in the summary) and logged with its refusal code; the run goes on.
2. **Frame rate under load.** At most 26 primaries (plus their companions and the bodies of the last 4 s) are in the world at once. A heavier load needs a larger `WaveSize` or `NextWaveAt`. The low-fps gate only delays new packs; it does not remove anything.
3. **Pacing.** Whether packs of 24 and "next at 2 left" feel right is a playtest question; both are INI values.
4. **HUD over the game.** Never drawn in game yet: check that it does not steal the cursor or input, and that the Atlas still opens and closes normally after a run.
5. **Server pump cost.** The poll leases every tracked actor every 500 ms and the publish loop walks the track set every step; both grow with the run. The Load lines measure it.
6. **Despawn distance.** Packs spawn 8–20 m from the player. Actors that the game removes on its own show up as VANISHED (always logged) and are subtracted from Remaining.

## 6. Next Step

With user approval, the game closed and a full save backup: deploy through DMM, run `source/HARNESS_TEST_GUIDE.txt` §2 (density, then stress) on the test slot, and send back `CelestialPath.log` and the observations listed in §4 of the guide.

## Addendum (2026-12-13): DMM Deployment

Approved by the user. Done with `CrimsonDesert.exe` closed; the check was repeated right before the files were replaced. The DMM 4.6.4 application was running. The procedure is the one in `reports/poc2-build-2026-12-12.md` §8.

1. **Save backup:** the whole `%LOCALAPPDATA%\Pearl Abyss\CD\save` folder (19 files) was copied to the gitignored `backups/` folder, outside the Steam Cloud path. Every file was checked by SHA-256.
2. **Previous deployment backup:** the DMM mod folder (5 files) and the `bin64` copies (`CelestialPath.asi` `7B12EC47…2A106` = `0.3.0-poc2`, `CelestialPath.ini` `CBF5F476…1935C`, and the last `CelestialPath.log`) were copied to the same backup and checked by SHA-256.
3. **In-place DMM update** of the existing `Celestial Path PoC1.5` mod entry (DMM tracks it as the `CelestialPath.asi` source and refers to its `CelestialAstrolabe.field.json`, so the entry was not renamed):
   - `CelestialPath.asi` and `CelestialPath.ini` were replaced with the staged package.
   - `CelestialAstrolabe.field.json` was not touched.
   - `README.txt` is now `HARNESS_TEST_GUIDE.txt`.
   - `mod.json` is now titled `Celestial Path (0.4.0-dev.2)`, version `0.4.0-dev.2`.
   - The DMM configuration was not edited.
4. **Deployed copies:** `bin64\CelestialPath.asi` and `bin64\CelestialPath.ini` were synced.
5. **Hash check after deployment:**

| File | DMM mod folder | `bin64` |
| --- | --- | --- |
| `CelestialPath.asi` | `FA4ABB9847D76CB5745887A0FFE03BB7B10C182E96D6434BE53F06E7D7D9217C` | same |
| `CelestialPath.ini` | `D51FF10201B6565F125128B0DE0988B6D8F5B98C28A856FE6A04CB565B1D820B` | same |
| `CelestialAstrolabe.field.json` | `AD02841B13C3500292226997D5F2CE72760D01BE0352D66D9115AAA375C6749A` (unchanged) | not deployed as a file (DMM runtime injection) |

**Rollback:** with the game closed, copy the backed-up `0.3.0-poc2` files back into the same DMM mod folder and `bin64`.

The build is deployed but **not live-verified**.
