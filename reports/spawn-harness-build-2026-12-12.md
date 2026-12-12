# Celestial Path — Spawn Verification Harness Build & Offline Verification Report (2026-12-12)

- **Version:** `0.4.0-dev.1` (targeting *Crimson Desert* 2.06.1 / `CrimsonDesert.exe` `1.0.0.3850`)
- **Branch / Issue:** `feature/spawn-harness` (Issue `#18`, Phase 4 engine track; parent `#5`)
- **Verification scope:** offline only. The build, the strict warning checks, the native self-test, the headless DX12 smoke test, the non-game LoadProbe and the read-only gate replay (**253 / 253**) all pass. **Nothing in this report has been verified in game.** Issue `#18` stays open until the staged live test in `source/HARNESS_TEST_GUIDE.txt` passes.
- **Staged package (`build/poc2/install/`):**
  - `CelestialPath.asi`: SHA-256 `4726DD39797747879D1844F4989D43185F15F014DE058E3060FB6E3BAC22838B`
  - `CelestialPath.ini`: SHA-256 `21FADCB843B1941D82E517372E03B48AE3CF7501219421928BA5D013AD653731`
  - `CelestialPath/celestial_atlas_bg.png`: SHA-256 `FC40A740529CA459583433D22A711326B8293F24FA260728A30307C236F2C66C` (unchanged)
  - `CelestialAstrolabe.field.json`: SHA-256 `AD02841B13C3500292226997D5F2CE72760D01BE0352D66D9115AAA375C6749A` (unchanged)
  - `HARNESS_TEST_GUIDE.txt`: SHA-256 `682FDA77363554D3276F6B9C7A5EF261783854DB20F1B966F940C392CBE03796` (new)
  - `POC2_TEST_GUIDE.txt`: SHA-256 `FD25F82937E202A27DA913A4D6C1E7147BA145A4A880EB0FFF32A00987B53CD2`
- **Deployment:** not deployed. The live PoC 2 deployment (`0.3.0-poc2`) is still installed.
- **Build reproducibility:** the package above was built from a clean checkout of the branch (Git `core.autocrlf=true`, so sources and guides have CRLF line endings). Two builds from the same tree produce the same ASI hash. A build from an LF export of the same commit differs only in the 16-byte `.buildid` record (PDB GUID and timestamp, derived from source checksums and paths); `.text`, `.rdata`, `.data`, `.pdata`, `.tls` and `.reloc` are byte-identical. The guide hashes also follow the line endings.

---

## 1. What the Harness Has to Answer

The harness is an engine tool for the design track. It answers three questions that block Phase 4 content work:

1. **Boss candidates (CP-Q17, Issue `#11`):** does a real boss character keep its own AI, attack patterns and HP bar when it is cheat-spawned outside its native arena?
2. **The second bandit actor (CP-Q18):** every bandit spawn in PoC 2 applied two consecutive actor keys. What is the second actor, and does it leave with its parent?
3. **Relations:** what relation does the game itself report between the player and each spawned character, before the scoped override?

The design track picks candidates by internal character name. The harness spawns them in front of the player inside `RoguelikeField (200)` or `BossRushField (300)` and logs what the game created.

## 2. What Was Built

### 2.1 Controls

| Control | Action |
| --- | --- |
| `Ctrl+Alt+0` | Spawn the next `[TestSpawn]` candidate. The list cycles. |
| `Shift+Ctrl+Alt+0` | Spawn the last candidate again. |
| Atlas sidebar, "Test Spawn (harness)" | One button per candidate. The Atlas closes and the candidate spawns. Buttons are disabled outside fields 200 and 300. |
| `Ctrl+Alt+6` | Status, now with a companion summary line. |
| `Ctrl+Alt+8` | Abort: reclaim every living tracked actor, test actors included. |

The client posts the request through the existing one-word mailbox (`CP_CCMD_TEST`). The candidate index travels in the low 4 bits of the argument, so the list holds at most 16 candidates. The server pump spawns the actor.

### 2.2 Candidates by Name (`[TestSpawn]`)

```ini
[TestSpawn]
Names=NIM_Bandit_OneHandAxe_50025,NGM_Bandit_Leader_OneHandDagger_50011,NHM_Hernand_Soldiers_OneHandSword_53201
Keys=50025,50011,53201
Distance=8.0
ForceHostile=1
ScaleHp=0
```

- `Names` are internal `characterinfo` names. `analysis/resolve_keys.py --write` fills `Keys` from `Names` (base + DLC tables, CDMW alpha.8). The runtime reads only `Keys` and never looks up a table.
- `resolve_keys.py` now also enforces list limits: `PackNames` 8, `TwistedNames` 8, `TestSpawn Names` 16.
- The startup log warns when `Names` and `Keys` have different lengths.
- `ForceHostile=1` gives test actors the new `test-hostile` role. The scoped `RelQuery` override then answers Enemy against the player, as it does for a run boss. `ForceHostile=0` keeps the game's own relations.
- `ScaleHp=1` applies the boss HP bonus from `[Boss]` to each test spawn.
- If `[TestSpawn] Keys` is empty, the harness falls back to `PackKeys[0]`.

### 2.3 Logs Per Test Spawn

For every actor key that the spawn request applied (captured by the `ApplyToActor` hook):

- class (RTTI name), spawn reason, actor state word, parent key, despawn distance;
- the game's own relation in both directions (`orig_rel_query`, `static=0`, the value the game uses), and the scoped override's answer;
- probe reports at +3 s and +10 s: distance moved since the spawn, distance to the player, state, dead flag.

Non-test spawns (runs, bench) log at most 6 companion class lines, so run logs stay short.

### 2.4 Companion Policy

Extra applied keys of a spawn are tracked as `companion` actors with the first key as their parent:

- They are inserted into the run key set, so `NotifyDead` sees them.
- A companion death is logged as "not a kill" and never counts toward an objective.
- Companions are excluded from the `alive` count (save block and deferred return), from `CP_ROLES_ALL` (run start check) and from the abort sweep. This keeps the PoC 2 behaviour, where the second bandit actor was not tracked at all and the return was clean.
- If the game removes a companion with its parent, the log says "left with its parent".
- If a companion is still present `[Reclaim] CompanionDelayMs` (default 1000 ms) after its parent is gone, the harness sends it away through the gated `RequestLeave(0x19)` path. That path accepts only `ServerNormalInGameActor` with spawn reason `0x21`. Anything else is logged as "outlived its parent; left in place".
- The harness never kills a companion.

### 2.5 Unchanged Safety Rules

- Test spawns are refused outside fields 200 and 300 and when the track set is full.
- The save block and the deferred return cover living test actors, like run actors.
- Hostility stays scoped to tracked run keys. Vanilla actors and `FactionManager` are never written.
- No new hooks and no new game addresses. The 15 hooks and 253 gates are the PoC 2 set.

## 3. Changed Files

| File | Change |
| --- | --- |
| `source/combat_loop.c` | Roles `test-hostile` and `companion`; companion tracking and rule; relation logging; +3 s / +10 s probes; `combat_test_spawn`; `[TestSpawn]` and `CompanionDelayMs` config; snapshot fields |
| `source/overlay_bridge.h` | `CP_UI_ACTION_TEST_SPAWN = 6`; `CP_TEST_SPAWN_MAX 16`; test fields in the snapshot and the launch request |
| `source/overlay_dx12.cpp` | "Test Spawn (harness)" Atlas section |
| `source/CelestialPath.c` | Hotkey and Atlas wiring; version `0.4.0-dev.1` |
| `source/CelestialPath.ini` | `[TestSpawn]` section; `[Reclaim] CompanionDelayMs=1000` |
| `analysis/resolve_keys.py`, `data/2.06.1/poc2_keys.json` | `[TestSpawn]` name resolution and list limits |
| `source/selftest.c` | Suite 15 (see §4) |
| `source/HARNESS_TEST_GUIDE.txt`, `source/build.ps1` | Staged live guide, copied into the install folder |

## 4. Offline Verification Results

| Check | Result | Evidence |
| --- | --- | --- |
| Gate replay (`source/verify_gates.py`) | **253 / 253 PASS** | Same gate set as `0.3.0-poc2`. Report: `build/poc2/gate-verification.json`. |
| Strict warnings (`-Wall -Wextra -Werror`) | **PASS** | Zig `0.17.1`, C11 core and self-test, C++17 overlay |
| Native self-test | **PASS** | Suite 15 added: hostility for `test-hostile` and `companion`; role masks and names; companion rule (parent missing, parent removed, delay, already sent); `removed_tick` set once; probe stages (3 s, 10 s, late first poll); index wrap; test mailbox word; 16 keys accepted and 17 rejected; snapshot name size; UI action 6. The INI name-list reader is not covered by the self-test |
| Headless DX12 + WIC + ImGui SRV smoke test | **PASS** | `DX12_IMGUI_SRV_SMOKETEST_PASSED (tex=1344x756, srvSlots=2, gpuFence=2)` |
| LoadProbe (non-game host) | **PASS** | `initialization_status=0`, `log_created=0`: the ASI stays inert outside `CrimsonDesert.exe` |
| Name resolution (`resolve_keys.py`, dry run) | **PASS** | All `[TestSpawn]` names resolve to the keys in the INI |

## 5. Open Items for the Live Test

1. **Companion identity (CP-Q18).** The class line of the second bandit actor is the key result. If it is not a `ServerNormalInGameActor` with reason `0x21`, the harness leaves it in place and the log says so.
2. **Companions and the return.** Companions do not hold the deferred return. If a companion is still present when the player returns, check whether the field unload removes it cleanly (it did in PoC 2, where it was not tracked).
3. **Relation logging** calls the original `RelQuery` from the server pump while holding the player-body lease. The game calls it from AI code; the server-pump call has not run live yet.
4. **Boss candidates** are not in the default list. The design track adds them by name (`HARNESS_TEST_GUIDE.txt` §2).

## 6. Next Step

With user approval, the game closed and a full save backup: deploy through DMM, then run `source/HARNESS_TEST_GUIDE.txt` steps A–I on the test slot and send back `CelestialPath.log`.

---

## Addendum 2026-12-13: Boss Candidates and the Mercenary/Summon Screen (`0.4.0-dev.3`)

Open item 4 of §5 is now covered. The design track's boss shortlist (`design/BOSS_CANDIDATES.md`, field queue) and its playtest sheet (`design/BOSS_PLAYTEST.md`) ask the engine for two things before the boss trials: the eight names in the harness, and an independent mercenary/summon check.

- **Verification scope:** offline only. Nothing in this addendum has run in game. `0.4.0-dev.2` (density test) is the deployed build; `0.4.0-dev.3` is staged and not deployed.

### Changes

| File | Change |
| --- | --- |
| `source/CelestialPath.ini` | `[TestSpawn] Names` gains the eight candidates after the three PoC 2 actors (11 in all); `Keys` rewritten by the resolver |
| `analysis/resolve_keys.py` | Mercenary/summon screen for every `characterinfo` name (packs, twisted soldiers, boss, test spawns), in every archive copy; `[TestSpawn]` names longer than 63 characters are refused; the JSON record keeps the screened fields per name |
| `data/2.06.1/poc2_keys.json` | Regenerated: 20 resolved names, no problems |
| `source/overlay_bridge.h` | `CP_TEST_NAME_LEN` 48 → 64; the longest candidate name has 49 characters and was cut in the log and the Atlas list |
| `source/CelestialPath.c` | Version `0.4.0-dev.3` |
| `source/HARNESS_TEST_GUIDE.txt` | `0.4.0-dev.3` notes; §3 rewritten as the boss candidate trial |

### Candidate list

| # | Name | Key | Archives |
| ---: | --- | ---: | --- |
| 0 | `NIM_Bandit_OneHandAxe_50025` (pack bandit) | 50025 | base + DLC |
| 1 | `NGM_Bandit_Leader_OneHandDagger_50011` (control, PoC 2 boss) | 50011 | base + DLC |
| 2 | `NHM_Hernand_Soldiers_OneHandSword_53201` | 53201 | base + DLC |
| 3 | `MiddleBoss_Sizlek_DualDagger_50801` | 1002617 | base + DLC |
| 4 | `MiddleBoss_Walter_Lanford_OneHandShotgun_54101` | 1002624 | base + DLC |
| 5 | `MiddleBoss_KarzulDeathchime_TwoHandGiantAxe_54151` | 1000914 | base + DLC |
| 6 | `Boss_Satyros` | 1004275 | DLC only |
| 7 | `MiddleBoss_Gregor_TwoHandHalberd_50807` | 1002618 | base + DLC |
| 8 | `Boss_Void_Knight_1` | 1004269 | DLC only |
| 9 | `Boss_AncientPriscus_60014` | 1002650 | base + DLC |
| 10 | `Boss_GearhornRENW_55510` | 1002037 | base + DLC |

### Mercenary/summon screen

The resolver refuses `_spawnActorType` 4 and requires `_isHirable=0`, `_mercenaryInfo=255`, `_ownedMercenaryCharacterInfo=0` and `_vehicleInfo=0` (RESEARCH.md, Known Engine Constraint 3). Evidence from the 2.06.1 tables (base + DLC, CDMW alpha.8):

| `_spawnActorType` | Rows | Screen result |
| ---: | ---: | --- |
| 3 | 6,330 | All pass (no hire, mercenary, owned-mercenary or vehicle link) |
| 4 | 317 | All refused: every row is hirable (`Damian`, `Oongka`, `Yann`, `Nairah`, hirable townsfolk) |
| 5 | 512 | All refused: every row has a vehicle and a mercenary profile (mounts, wagons, boats) |
| 6 | 438 | All refused: every row is hirable (animals, pets) |

A negative check refused `Damian`, `Oongka`, `NHM_Unique_Eric_708`, `Animal_Goat_Wild_32214`, `Riding_BlackBear_Cannon_1` and `Animal_Ride_Battle_Boar_30271`, and passed `NIM_Bandit_OneHandAxe_50025`. All 20 names in the INI pass. The runtime `nativeType` field itself has not been located in the executable; the screen relies on these table fields.

### Offline verification

| Check | Result |
| --- | --- |
| Build (`source/build.ps1`), strict warnings | **PASS** (`POC2_BUILD_SELFTEST_DX12SMOKE_PROBE_GATES_PASSED`) |
| Native self-test | **PASS** (`SELFTEST PASSED (all checks ok)`) |
| Headless DX12 + WIC + ImGui SRV smoke test | **PASS** |
| LoadProbe (non-game host) | **PASS** (`initialization_status=0`, `log_created=0`) |
| Gate replay | **253 / 253 PASS** |
| Name resolution (`resolve_keys.py --write`) | **PASS**: 20 names, no problems |

### Staged package (`build/poc2/install`)

| File | SHA-256 |
| --- | --- |
| `CelestialPath.asi` | `21AD0A805A30C14BA69E7878FC455D5719BF30A42CCFDAC02FDFD786882AEB4B` |
| `CelestialPath.ini` | `383F99E9A8288601854E8452A0DA21C09BFC33603A8BF6C03611B5BA4F844F3C` |
| `HARNESS_TEST_GUIDE.txt` | `D13E4BFE0396D0C2DA8876FEA5E0D768ABDEFF658FC46B1C0D9358225265BFE7` |
| `CelestialAstrolabe.field.json` | `AD02841B13C3500292226997D5F2CE72760D01BE0352D66D9115AAA375C6749A` (unchanged) |

### Next step

After the `0.4.0-dev.2` density test log is analysed, and with user approval, the game closed and a full save backup: deploy `0.4.0-dev.3` and run `HARNESS_TEST_GUIDE.txt` §3 (control first, then #3 to #10).
