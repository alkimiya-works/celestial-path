# Celestial Path — Technical Research Reference

This is a living reverse-engineering reference for **Celestial Path**. Dated raw investigation logs live under `reports/`. Unless explicitly labeled **Live-Verified**, all addresses, offsets, and table properties are derived from **read-only static analysis of *Crimson Desert* 2.06.1 (`CrimsonDesert.exe` `1.0.0.3850`)**.

---

## 1. Baseline Environment

| Item | Value |
| --- | --- |
| Target Build | *Crimson Desert* **2.06.1** (`bin64\CrimsonDesert.exe`, file version `1.0.0.3850`) |
| Executable SHA-256 | `08d72c2b1a7c938c50ff17b328b7f6719ccf84cefd58c67ae8d0e68676a4f954` |
| Static Table Archives | Base `0008/0.pamt` (135 tables) + DLC `dlc/dlc_01/0008/0.pamt` (140 headers / 76 bodies) |
| Level Data Archives | Base `0015/0.pamt` (369,360 files) + DLC `dlc/dlc_01/0015/0.pamt` (134,539 files) |
| Table / Archive Tooling | CDMW `0.12.0-alpha.8` |
| Address Reference DB | CDAL `0.8.0` + `data-1.0.0.3850` (offline reference only) |
| Baseline Snapshot | [data/2.06.1/baseline_2026-12-11.json](data/2.06.1/baseline_2026-12-11.json) |

---

## 2. World & Instance Field Architecture (`fieldinfo`, `0015/0.pamt`)

### 2.1 Shared Single-World (`rootlevel`) Structure
- `fieldlevelnametableinfo` contains only two worlds: `rootlevel` (key `1000000`) and `actiontestlevel` (key `1000121`).
- Level assets in `0015/0.pamt` comprise `leveldata/bin__/rootlevel/*.palevel` (24,317 files) and `leveldata/rootlevel/` (294,788 files: terrain `heighttable`, `proxylod` `.pam`/`.pami`/`.pampg`/`.hkx`, `.levelinfo`). The Abyss, dungeons, and the entire Pywel overworld all reside inside the single **`rootlevel`** coordinate space.
- `.palevel` binaries use a proprietary `PARC\x00\x08...` wrapper, and CDMW `0.12.0-alpha.8` has no `.palevel`/terrain/navmesh authoring tool. Therefore, Celestial Path leverages the engine's native **shared-`rootlevel` instance fields** to repurpose existing Abyss and Pywel spaces with intact terrain, collision, lighting, and navmesh.

### 2.2 `fieldinfo` / `fieldinfo.dlc_01` Comparison (Verified 2026-12-11)
`dlc/dlc_01/0008/0.pamt :: fieldinfo.dlc_01` defines multiple specialized fields sharing `MainField`'s full sector bounds (`_startSectorIndex = (-289, -289)`, `_endSectorIndex = (176, 80)`, `_levelName = 83284077` = `rootlevel`):

| Key | Name | `_isInstance` | `_enableAutoSpawn` | `_disableGamePlayTrigger` | `_isSaveEnabled` | `_isLootable` | `_isRollbackOnExit` | `_disableInstantRevive` | Notes |
| ---: | --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | --- |
| 1 | `MainField` | 0 | 1 | 0 | 1 | 1 | 0 | 0 | Standard open world |
| 3 | `LobbyField` | 0 | 0 | 1 | 0 | 1 | 0 | 0 | Lobby (`_readOnly=1`, sectors `-2..1`) |
| 100 | `RematchField` | **1** | **0** | **1** | **0** | 0 | **1** | 0 | Boss rematch instance (rolls back on exit) |
| 200 | `RoguelikeField` | 0 | **0** | **1** | **0** | **1** | 0 | 0 | **Primary PoE mapping field** (base game, lootable, live-verified 2026-12-11) |
| 300 | `BossRushField` | **1** | **0** | 0 | **0** | 0 | **0** | **1** | **Boss/hardcore trial option** (DLC_01, live-verified 2026-12-11) |

- **Live-Verified Takeaway (PoC #1 `0.1.3-poc1`):** Both `RoguelikeField (200)` and `BossRushField (300)` cleanly stream arbitrary Pywel outdoor coordinates (tested in Hernand Village) with zero vanilla NPCs, zero errors, and intact `MainField(1)` restoration on return. `RoguelikeField(200)` satisfies PoE mapping requirements natively (`_isLootable=1`, `_disableGamePlayTrigger=1`, `_enableAutoSpawn=0`, `_isSaveEnabled=0`, `_isRollbackOnExit=0`) with no custom `fieldinfo` table edits needed.

---

## 3. Hub Candidates & Lore Assets (2.06.1 Verified)

### 3.1 Great Library of the Abyss (Primary Hub — Base Game)
- Region (`regioninfo` / `regioninfo.dlc_01`): `52002` `Region_Node_Abyssone_0002` (`_knowledgeInfo=1000061`, `_accompanyAllowType=0`, included in base game).
- Level files (`0015/0.pamt`): `leveldata/bin__/rootlevel/abyssisland_alustin.palevel`, `abyssisland_umbra_0002_phase00_00.palevel` (139 `abyssisland_umbra_*` / related levels including `abyss_umbra.palevel`).
- Key NPCs (`characterinfo.dlc_01`): `3474` `NHM_Unique_Alustin_3474` (Alustin), `6622` `NHW_WhiteCrow_Witch_6622` (White Crow).
- Reference gate coordinates (`gimmickgateinfo`): `3250432531` `qa_teleport_alustin` (`field=1`, `[147.87, 240.82, 41.66]`), `abyss_end_0001..0004_back` (`field=1`, `[-10257.94, 1820.35, -4209.92]`).

### 3.2 Garden of Trials (Secondary Hub — `DLC_01`)
- Regions (`regioninfo` / `regioninfo.dlc_01`):
  - `52004` `Region_Node_Abyssone_GardenofTrials` (`_accompanyAllowType=0`)
  - `52005` `Region_Node_Abyssone_GardenofTrials_Arena` (`_accompanyAllowType=1`)
- Knowledge key: `1007021` `Knowledge_AbyssRuins_AbyssIsland_BossRush`.
- Confirmed entrance revive point (`fieldreviveinfo.dlc_01`): `1001135` `BossRushEntranceRevivePoint` (`field=1`, **`[-10661.75, 1801.56, -3881.83]`**, `yaw=0.79`) — ~520 m from the Great Library at the same Abyss elevation (`Y ≈ 1800`).
- Level files (`dlc/dlc_01/0015/0.pamt`): `abyss_bossrush_0002_phase00_00.palevel`, `abyss_bossrush_0002_phase00_00_actionpoint.palevel`, `abyss_bossrush_gate_0001_phase00_00.palevel`, `bossrush_dlc01.palevel`, `bossrematch_dlc01.palevel`.
- Official Boss Rush entries (`minigamedatainfo.dlc_01`): 10 encounters (`16985` `BossRush_SpearMan` through `16994` `BossRush_Death`).
- Related quests (`questinfo.dlc_01`): `1000764` `Contents_BossRush`, `1001026` `Quest_BossRush_Guide`, `1001247` `Contents_BossRush_Complete`.

### 3.3 Post-Umbra Completion Keys (CP-Q11 Resolved)
- Quest (`questinfo.dlc_01`): `1000726` `Quest_Caliburn_Boss_MyurdinUmbra`.
- Knowledge (`knowledgeinfo`): `1000562` `Knowledge_Unique_MyurdinUmbra`, `1001079` `Knowledge_Umbra_Boss` (queryable via `ServerKnowledgeActorComponent`).
- Additional thematic map candidates noted: `Region_Node_Her_ScholastoneArchive` (`41021`), `Region_Node_Crim_Antumbra_Temple` (`48006`).

---

## 4. 2.06.1 Native Pathways (Phase 1 Static Analysis + Phase 2 PoC #1 Live Discoveries)

Detailed disassembly evidence is recorded in [reports/phase1-static-analysis-2026-12-11.md](reports/phase1-static-analysis-2026-12-11.md), [data/2.06.1/phase1_findings.json](data/2.06.1/phase1_findings.json), and [reports/poc1-live-verification-2026-12-11.md](reports/poc1-live-verification-2026-12-11.md).

### 4.1 Instance Entry, Exit & Stability Guards (Live-Verified in PoC #1 `0.1.3-poc1`)
- **Shipping NO-OP Stubs:** `TrocTrMoveFieldCheatReq::Slot2` (`0x2DE4CE0`) and `TrocTrMovePlayerByCheatReq::Slot2` (`0x2DE58E0`) deserialize and return `err=0` without calling any worker (`TrocTrMoveFieldCompleteReq` `0x2DE4FD0` / `TrocTrMoveFieldOnceTimer` `0x3088660` redirect to `.sxdata` jump stubs).
- **Live Entry Path (`TrocTrReloadStageStartReq`, CDAL 686, msgId `0x8BB` = `2235`):**
  - `Receive`: `0x2E97050` -> server worker `0x2C89170` -> `ServerTransformSyncActorComponent::MoveField` (`0x3019440`) -> `ExecuteCrossField` (`0x301FB70`) -> `TransferField` (`0x3012FF0`).
  - Client builder: `ClientRequest::BuildReloadStageStart` (`0xDC5560`, CDAL 685; callers `0x5A0E76`, `0x7879CB`, `0xC297AD`, `0x9DBEC27`, wrapper `0xC28BA0`).
  - **53-byte wire payload:** `u32 stageKey` (`0`=skip) + `u32 targetFieldInfoKey` (`1`/`100`/`200`/`300`) + `u32 anchorActorKey` (`0`=use Transform directly) + `Transform` (40B: `float3 pos`, `quat rot` via `0x16CED10`, `float3 scale`) + `u8 dismountBool`.
  - **Single-Shot Cross-Field Promotion (PoC #1 discovery):** Worker `0x2C89170` defaults `MoveFieldDesc` to same-field reload `(+0x0C=0, +0x0D=1, +0x0E=1, reason=2)`. Hooking `MoveField (0x3019440)` and promoting matching armed transitions from caller `0x2C89B5A` to `(+0x0C=1, +0x0D=0, +0x0E=0, reason=0)` cleanly triggers native `ExecuteCrossField (0x301FB70 -> 0x3012FF0)` with `errNo=0`.
  - **Same-`rootlevel` Fast Path:** `LoadingManager` (`0x8BE5C3..0x8BE620`, `0x8BF3B2..0x8BF404`) compares `word [FieldInfo + 0x0A]` (`_levelName` index) via `FieldInfoManager` (`0x73F63F8`, `Find` `0x5B1960`). Because Fields `1`, `100`, `200`, and `300` share `rootlevel`, full world unload is skipped.
- **32KB Appear-Packet OOM Circuit Breaker (`ServerField::SendActorAppear`, `0x2F43AC0`):**
  - The engine packet pool (`0x2B35EE0`) uses fixed `0x8000` (32KB) buffers. In `SendAppearBatch` (`0x2F4DDD0` / `0xEC2D180`), if a single serialized actor appear packet is `>= 32,703 B (0x7FBF)`, `0xEC2D304` fails to advance its loop index and infinitely allocates empty 5B `0x07D5` packets until RAM/pagefile exhaustion.
  - PoC #1 profiling identified **`ServerSkillActorComponent` (`compId=30`, `vt=0x6102B20`, `0x250CA30 -> 0xD2F6E10`)** bloating from `6.4 KB` to `24.8 KB` under Pailune Greymane Camp aura/buffs (whereas Hernand Village stays healthy at `6.2–6.3 KB`, total appear `20.0–20.1 KB`). Keeping the `SendActorAppear` circuit breaker permanently armed prevents OOM freezes even in high-buff zones.
  - Note: `0x2F4CF70` uses **`ActorRegistry`** globals `0x73F1038` (Client) / `0x73F1040` (Server) — distinct from `RealmContext` at `0x73F1018` / `0x73F1020`. `SerializeStream::Ctor` is `0x16CDDA0` (destroyed via `dtor(stream, 0)`).
- **Unload-Race NULL-Owner Guard (`SceneActor::LookupCompByType`, `0x5764A0`):**
  - During cross-field unload, third-party mods (observed with `CharacterCreator.asi`) may call `0x867720 -> 0x5764A0(NULL)` on a detached controller, causing an access violation at `0x5764BD`. Guarding `owner == NULL -> return NULL` cleanly blocked 3 unload-race dereferences during PoC #1 Live Test #4.
- **Native Exit Path (`ReturnFromInstanceField`, `0x7562A0..0x75699A`):**
  - Checks `byte [FieldInfo + 0x7A]` (`_isRollbackOnExit`). When `0` (`Field 200`/`300`), resets Boss Rush counters (`[comp+0x168]+0x208/+0x210`), clears temporary actors, and queues `LoadingManager::QueueRequest` (`0x8BCE30`, `"ReturnFromInstanceField"` `0x5B2C8A0`, `word 0x905`, `+0xCC=4`). When `InstanceReturnSnapshot` (`[WorldSystem+0x88]+0xA8`) is not populated (arbitrary `ReloadStageStart` entry), returning via `BuildReloadStageStart(field=1)` to saved pre-entry coordinates restores `MainField(1)` cleanly.
- **Boss Rush Ready:** `TrocTrReadyBossRushReq::Slot2` (`0x2DFA010`) -> worker `0x2CE7180` LIVE.

### 4.2 Reward, Minigame Spawn & Combat Support `Troc` Handlers (1D — All LIVE)
| Handler | `Slot2` RVA | Worker RVA | Status | Wire Summary |
| --- | --- | --- | --- | --- |
| `TrocTrSpawnItemToGroundByCheatReq` | `0x2E339F0` | `0x309C9D0` | **LIVE** | `u32 + u64 + u16` + drop struct (`0x279AC80`) |
| `TrocTrCreateItemFromTrItemValueCheatReq` | `0x2E337C0` | `0x309C7F0` | **LIVE** | Serialized `TrItemValue` (`0x27A2E30`) |
| `TrocTrSpawnMiniGameCharacterReq` | `0x2DF8200` | `0x309AF90` | **LIVE** | `u8 + u64 + u16` + `{u32, u32}` array |
| `TrocTrUnspawnMiniGameCharacterReq` | `0x2DF87F0` | `0x309B160` | **LIVE** | `u8 + u64 + u16` + `u32` array |
| `TrocTrVaryStatCheatReq` | `0x2DE52B0` | `0x3097A90` | **LIVE** | `u32 + u32 + u8 + u32 + u8 + u8` (15B) |
| `TrocTrKillCheatReq` | `0x2DE5670` | `0x3098AA0` | **LIVE** | `u32 + u32` (8B) |

### 4.3 In-Game Item Use, Overlay UI, Native Pause & Menu Auto-Close (Live-Verified in PoC #1.5 `0.2.3-poc1.5`)
- **Native `OpenUI` Action (`itemuseinfo`, `tag = 0x11`):**
  - `0008/0.pamt :: itemuseinfo` contains 14 vanilla rows with `tag = 0x11` (`ItemUseAction_OpenUI`).
  - **`1009309` `Abyss_Artifact_item_use_0`** (42B) has **0 conditions**, is **non-consumed**, and opens `"SkillTreePanel"` (`1009310` identical; `1007118..1007129` open `"KnowledgePanel2"`).
- **Verified Hook Points & Native Engine UI Controls:**
  1. **`TrocTrProcessUseItemOpenUIAck::Slot2` (`0xD8B9F0`, client ACK — Live-Verified):** Payload `u32 actorKey`, `u32 itemUseInfoKey` -> `ItemUseInfoManager` (`0x73F7A10`) -> verifies `byte [action+0x18] == 0x11` at `0xD8BC4F` -> calls `OpenUI` (`0x769380`). Intercepts `Celestial Astrolabe` (`iteminfo 997001`, `itemuseinfo 997011`), suppresses `SkillTreePanel`, and opens the Celestial Atlas overlay.
  2. **`UiControlManager::GetMenuTimeScale` (`0x3A7A3D0`, CDAL 323 — Live-Verified):** Called exclusively from `FrameTimer::Update (0xC699B0)` at `0xC69B00` and `0xC69B96`, which drives `[UiControlManager + 0x31380]` (`SmoothedMenuTimeScale`) and scales `GameDelta` while keeping `FrameLoop::Update` and DX12 `Present` running at full speed. Returning `0.0f` while the Atlas overlay is open pauses the game world natively.
  3. **`UiPhaseManager::RequestMenu` (`0x769AB0`, CDAL 620 — Live-Verified):** `UiPhaseManager*` lives at `[ClientApp(0x73F0D20) + 0x20]`, with `phase` at `+0x30` (`4` = `ingame-global`), `curScreen` at `+0x32`, and 18 active screen flags at `+0x41..+0x52` (`0x0D` = `mainmenu/ingamemenu` including Inventory/Equipment/WorldMap/Skills; `0x0E` = `ingamemenu`; `0x0F`/`0x11` = gameplay HUD). Calling `RequestMenu(mgr, 0x0D/0x0E, 0)` cleanly closes Inventory behind the Atlas (`0x22000 -> 0x20000`) and eliminates the ~3 s stall before `CrossFieldTransfer`.
  4. **`TrocTrUseItemReq::Slot2` (`0x2E35610`, CDAL 342, server request — Static):** 38B wire payload with `u32 itemKey` at `+0x0C`; available if server-side item interception is needed in future phases.
  5. **`UsableItem::Use` (`0xB46390`, CDAL 126, client pre-send — Static):** Looks up `ItemWrapper` (`word [+8]`=`itemKey`) via `0x243E6F0` before sending `TrocTrUseItemReq` via `0xD6EC40`.
- **Verified DX12 Overlay Architecture (`source/overlay_dx12.cpp`):**
  - Standalone DX12 `Present`/`Present1`/`ResizeBuffers`/`ResizeBuffers1`/`ExecuteCommandLists` hooks resolved dynamically via `GetModuleHandleW` after the first `FrameLoop::Update` tick (zero load-time `d3d12.dll`/`dxgi.dll` PE imports).
  - Dear ImGui `v1.91.9` compiled with `-DWIDL_EXPLICIT_AGGREGATE_RETURNS` on Zig `0.17.1` (`x86_64-windows-gnu`), embedded `1344x756` star-chart PNG decoded via WIC `IWICStream` into a DX12 SRV (`16:9` aspect-locked), `user32.dll` `SetCursorPos`/`ClipCursor` unlock (**never hook `ShowCursor`** — causes an infinite cursor-hide loop), and `height/1080` DPI scaling (`5120x2160` HDR `fmt=24` verified alongside Streamline DLSS FG and ReShade).
- **Trigger Item Policy (Live-Verified):** Official DMM package `source/dmm/CelestialAstrolabe.field.json` (`iteminfo 997001`, `itemuseinfo 997011`, `knowledge_info=0, knowledge_obtain_type=0`) stocked in 6 General Stores; confirmed clean vanilla save load with item removal upon uninstall. All Atlas progression and rolled map items remain in `%LOCALAPPDATA%\CelestialPath\`.

---

## 5. Reusable 2.06.1 Native Anchors (Spawn, Combat & Hostility)

| Feature | 2.06.1 RVA / Offset | Notes |
| --- | --- | --- |
| Server simulation loop (349 / 341) | `0x2B37550` / `0x2B38C30` | 3 guards on 341: `ret 0x2B376B2`, `*(u8*)r9 != 0`, TLS `+0x1FB != 0` |
| Player key capture (`MoveActorReq` 3038) | `0x2D8FCC0` | Capture `[sender+0x60]` u32 key; acquire lease via `ServerActorManager` slot 5 (`0x2EBA910`) |
| Player world position | `0x1A2C5B0` + `Transform::Get` (`0x3EF900`) | Output `+0x1C` holds world XYZ |
| Character spawn (`TrocTrSpawnCharacterCheatReq` 3445) | `0x2DE45C0` (worker `0x3096A00`) | 2.06.1 **58-byte** payload: `{u32 charKey, u32 A(0), u32 B(refKey/0=abs), float3 pos, float4 rot, float3 scale, u8 C(1), u8 D(0x2A/0x21), u32 E(0)}` |
| Spawned actor identification (`ICreateServerActorDesc::ApplyToActor`, vtable[3] `0x60D95A8`) | `0x2B58450` | `u32*(desc, u32* err, field, actor r9)`; PoC #2 records the actor key only while its own handler call is capturing (thread-local) |
| Loading detection (`LoadingManager::QueueRequest`) | `0x8BCE30` + `CompletionProperty` (`0x736E9C0` `+0x38`) | Stage byte at `+0x18` (3/4 transition, 6 title, 8 world); save-load caller `0x98EC6D5` |
| Save blocking (`SaveCatalogue::CheckSaveRules` 3752) | `0x1AB60C0` | Unified manual + auto-save pre-check |
| Faction & ally hostility | `RelQuery` `0x253A660` (2350), `BaseFaction` `+0x36C` (314), `AddHate` `0x2542EC0`, `SetEngaged` `0x2542A80` | Foundation for Twisted Chronicle hostile allies; ABI and call sites in §5.1 |
| Per-actor cull distance | `ServerStatusActorComponent +0x49C` | Read per-actor by `0x309061F` (CDAL 5271) |
| Active actor removal (**`Actor::RequestLeave`**, previously labelled `RemoveChild`) | `0x235FEA0` (`jmp` stub → `.sxdata` `0xCE3C710`) | `u32*(Actor*, u32* res, u8 reason, u32 arg)`; cheat cleanup uses `(0x19, [0x737BC68])` at `0x3090000`; see §5.1 |
| Death notifications & stat scaling | Death `388..390` (`TrocTrNotifyHandleDeadAck`), `TrocTrVaryStatCheatReq` (347) | Kill counts and map modifier HP/damage multipliers |
| Battle boundary UI candidates (RTTI) | `BattleBoundary`, `UIGamePlayControlCommon_CounterGauge` | Reference for zone-exit alerts & counters |

### 5.1 PoC #2 Combat Loop Anchors (Static 2026-12-12; Live-Verified in PoC #2 `0.3.0-poc2`)

Encoded as gates in `data/2.06.1/poc2_addresses.json` (43 PoC #2 code gates with Capstone fragment checks, 13 vtable pointer gates, 31 call checks). Build report: `reports/poc2-build-2026-12-12.md`. Live report: `reports/poc2-live-verification-2026-12-12.md`.

- **Live-verified behavior (2026-12-12, `0.3.0-poc2`):**
  - Troc cheat handlers called from the `ExecuteQueuedEvent` (341) server pump, with the player body as sender, all succeeded: 39 spawns, 4 `VaryStat` calls and 2 ground-loot drops, with 0 `Error.Lookup` refusals.
  - `ICreateServerActorDesc::ApplyToActor` runs synchronously inside the spawn handler.
    - Bandit rows `50025/50027/50028` apply twice, with consecutive keys. Soldier rows `53201/53202/53228` and boss `50011` apply once.
    - The spawned actor is `ServerNormalInGameActor` with spawn reason `0x21`, state `0x0010` and despawn distance 50 m.
  - `NotifyDead` reports `killer` as the source actor. Reasons seen: 8 (common), 3, 7 (self-inflicted, killer = victim), 11 and 12.
  - `Actor::RequestLeave(0x19)` succeeded 36/36 (`res=0`, state `0x0010 → 0x0020`), on dead bodies and on living actors. Living actors are gone within 0.25 s.
    - The game sometimes removes a cheat-spawn body by itself within about 1–4 s of death.
  - `VaryStat` on `Hp` (`1000000`): `op=1 amount=3000` (max) followed by `op=0 amount=100 modeA=1` (refill) gives a visibly larger HP pool.
  - `RelQuery` override (2 → 0, both directions, run actors only) made Hernand soldiers hostile to the player with no infighting and no crime. `0x260E610` did not matter in practice.
  - The game makes no save attempts while the player is inside `RoguelikeField (200)`.

- **Troc handler call (server thread):**
  - Call: `Slot2(handler_obj, u32* err, packet)`.
  - Handler object: `+0` vtable, `+0x0C` u16 message id, `+0x21` disabled byte.
  - Packet (0x40 B): `+0x00` sender actor, `+0x10` u16 total, `+0x18` bytes, `+0x38` trusted (0).
  - Bytes: `[u16 msg id][u8 0][u16 len][payload]`.
  - Workers report refusals as a `0x3F5` reply through `Error.Lookup` (`0x16D7040`), **not** through `*err`. The spawn worker reaches `Error.Lookup` only on its key-0 path.
- **Admin gate (kill / VaryStat / spawn workers):**
  - Chain: `sender[+0xA0][+0x68][+0x130]`, then vfunc `+0x140(2)`.
  - There is no null check on `sender+0xA0`, so callers must validate the chain.
  - `CommonAdminActorComponent::vfunc[40]` (`0x3B8F80`) is `mov al,1; ret`.
- **Cheat handlers:**

  | Handler | Object | vtable | Worker |
  | --- | --- | --- | --- |
  | Spawn `0x2DE45C0` | `0x70E0FC0` | `0x60F8A78` | `0x3096A00` |
  | Kill `0x2DE5670` | `0x70E1290` | `0x60F8AB8` | `0x3098AA0` |
  | VaryStat `0x2DE52B0` | `0x70E1200` | `0x60F8AD8` | `0x3097A90` |
  | ItemGround `0x2E339F0` | `0x70E71A0` | `0x60F7D78` | `0x309C9D0` |
  | CreateItem `0x2E337C0` | `0x70E7110` | `0x60F7D98` | `0x309C7F0` |

  - Kill payload: `{u32 key, u32 lethal=0}`.
  - Kill path: status vfunc `+0x158` → `HandleDead` (386) → `NotifyDead` (389).
- **`ServerStatusActorComponent::NotifyDead` (vtable[96] → `0x2D553D0`):**
  - Signature: `void(status, source_actor, u64 time, u8 reason, u8 flag)`.
  - The owner is `[status+8]`; `[owner+0x88]+1 == 1` marks the player body.
  - Status `+0x2F0` holds the spawn reason (`0x21` = cheat spawn); `+0x293` is the dead byte; `+0x49C` is the per-actor despawn distance.
- **VaryStat payload (15 B):** `{u32 key, u32 statKey, u8 op (0 current / 1 max / 2 regen), i32 amount (×1000 internally), u8 modeA (percent/ppm), u8 modeB (refill)}`. `Hp` is statusinfo `1000000`.
- **Ground drop payload (236 B):**
  - Layout: `u32 item, i64 count, i16 enchant`, local velocity (64), parent id (8), parent velocity (64), transform (40), drop quat at offset 190, drop position at offset 206, then 18 bytes.
  - The drop core reads only the quat and the position.
- **`Actor::RequestLeave` (`.sxdata` `0xCE3C710`):**
  - It locks `[actor+0x18]`.
  - It refuses actors whose state word `+0x5E` is `0x20` or `0x40` (returns `[0x735D5FC]`).
  - Otherwise it stores the arg at `+0x98` and the reason at `+0x9C`, saves the old state to `+0x5C`, and calls vtable `+0x80` (`ServerNormalInGameActor` → `0x2CFB8F0`).
- **`RelQuery` (`0x253A660`):**
  - Signature: `u8(actorA, actorB, u8 static, r9 unused)`, with keys at `+0x60`. Results: 0 Enemy, 1 Neutral, 2 Ally, 3, 4.
  - Runs in both realms.
  - Client AI purges aggro on 2 (call `0xA7259D`, check `0xA725A2`).
  - The crime check (`0x298A860`) treats 0 as no crime.
  - `0x260E610` bypasses `RelQuery`.
  - Alternatives: faction override push `0x19C6320`; ally-group override `[status+0x428]`.
- **`TrocTrSpawnMiniGameCharacterReq` (`0x2DF8200`) — not usable for packs:**
  - The worker needs a live minigame object; an unknown slot key dereferences null at `0x2CD5E44`.
  - `Unspawn` (`0x2DF87F0`) takes `u32[]` actor keys and calls `RequestLeave`.
  - The PoC #2 child-pool bench therefore measures cheat spawns only (CP-Q6).
- **Server realm actor manager:**
  - Path: `RealmContext.Server` `[+0x10]`, vtable `0x60FA878`.
  - Its key lookup is vtable[5] `0x2EBA910`, which takes the manager lock at `+0x68` only during the lookup.

### Known Engine Constraints
1. **Character Scale Vector Limitation:** Spawn packet `scale` applies reliably to client gimmicks, whereas the character path (`0xB7C8D0`) primarily consumes position and rotation—distinguish elites/mutants visually via buffs, VFX, or HUD indicators.
2. **Child-Actor Pool Pressure:** Live, cheat spawns did not occupy the player's `CommonChildContainerActorComponent`: it stayed at 3/100 across 39 spawns. The engine-wide ceiling is still unmeasured (Ctrl+Alt+9 bench, CP-Q6). Dead bodies are reclaimed with `RequestLeave(0x19)` (§5.1).
3. **Exclude Mercenary/Summon Types (`nativeType 4`):** Prevents spillover into persisted mercenary save structures.
   - **Table form (2026-12-13, CDMW alpha.8, base + DLC `characterinfo`):** all 317 rows with `_spawnActorType` 4 are hirable companions (`Damian`, `Oongka`, `Yann`, `Nairah`, hirable townsfolk). All 512 type 5 rows (mounts, wagons, boats) carry a vehicle and a mercenary profile; all 438 type 6 rows (animals, pets) are hirable. All 6,330 type 3 rows have `_isHirable=0`, `_mercenaryInfo=255`, `_ownedMercenaryCharacterInfo=0` and `_vehicleInfo=0`.
   - `analysis/resolve_keys.py` enforces it for every spawned name: type 4 is refused, and those four fields must hold the values above in every archive copy.
   - The runtime `nativeType` field itself has not been located in `CrimsonDesert.exe`; the screen relies on the table fields.
4. **Name-Based Table Lookups:** Sequential row keys shift across patches; resolve every vanilla key by name across base + DLC tables.

---

## 6. Artifact Index

| Path | Description |
| --- | --- |
| `README.md` | Project overview, roadmap summary, and offline build commands |
| `AGENTS.md` | Operating rules, English-only & Conventional Commits policy, environment setup |
| `ACTIVE_WORK.json` | Machine-readable current status, next steps, and open questions |
| `PLAN.md` | Post-Umbra lore, PoE mapping architecture, phased plan, risks, and decision log |
| `RESEARCH.md` | Living 2.06.1 reverse-engineering technical reference (this file) |
| `data/2.06.1/baseline_2026-12-11.json` | 2.06.1 `fieldinfo` (base/DLC), hub/lore keys, levels, and `Troc`/CDAL anchors |
| `data/2.06.1/phase1_troc_sites.json` | RTTI, vtable, and `Slot0..2` RVAs for 57 `Troc` classes + key strings |
| `data/2.06.1/phase1_findings.json` | Structured Phase 1 (1A–1F) static analysis findings |
| `data/2.06.1/poc1_addresses.json` | PoC #1 verified signatures, globals, ABI code gates, and offsets |
| `data/2.06.1/poc2_addresses.json` | PoC #1 + #2 signatures, globals, code gates (with fragment checks), pointer gates, call checks, and offsets |
| `data/2.06.1/poc2_keys.json` | PoC #2 combat keys resolved by name (base + DLC) via CDMW alpha.8 |
| `reports/spike-2026-12-11.md` | Phase 0 initial feasibility report |
| `reports/phase1-static-analysis-2026-12-11.md` | Phase 1 (1A–1F) static analysis report |
| `reports/poc1-build-2026-12-11.md` | PoC #1 (`0.1.0-poc1`) initial build & offline gate report |
| `reports/poc1-live-verification-2026-12-11.md` | PoC #1 (`0.1.3-poc1`) live in-game verification report |
| `reports/poc1-5-build-2026-12-11.md` | PoC #1.5 (`0.2.0-poc1.5`) initial DX12 build & smoke-test report |
| `reports/poc1-5-live-verification-2026-12-12.md` | PoC #1.5 (`0.2.3-poc1.5`) live in-game verification report |
| `reports/poc2-build-2026-12-12.md` | PoC #2 (`0.3.0-poc2`) combat loop build, offline gate report and DMM deployment |
| `reports/poc2-live-verification-2026-12-12.md` | PoC #2 (`0.3.0-poc2`) live in-game verification report |
| `analysis/resolve_troc_and_fields.py` | Batch RTTI/vtable/`Slot2` resolver for `Troc` classes |
| `analysis/poc1_addresses.py` | PoC #1 binary signature & code-gate extractor |
| `analysis/poc2_addresses.py` | PoC #2 extractor (adds pointer gates, call checks, Capstone fragment checks) |
| `analysis/resolve_keys.py` | Resolves the INI's combat names to table keys (base + DLC) and rewrites the `*Key(s)` lines |
| `analysis/README.md` | Static analysis scripts usage guide |
