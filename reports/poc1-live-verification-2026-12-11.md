# Celestial Path — PoC #1 Live Verification Report (2026-12-11)

- **Target Build:** `CrimsonDesert.exe` **2.06.1** (`1.0.0.3850`, SHA-256 `08d72c2b1a7c938c50ff17b328b7f6719ccf84cefd58c67ae8d0e68676a4f954`)
- **Verified Build:** `Celestial Path 0.1.3-poc1` (`CelestialPath.asi` SHA-256 `DE8C7B0DD3F0AAAF7F4A8608F6399BA2EC991620DD5E1581D530DF3D2970D025`, 7 hooks, **104/104** offline binary gates passed)
- **Verdict:** **PoC #1 PASSED (Live-Verified)** — Full outdoor cross-field round-trips from arbitrary Pywel coordinates into both `BossRushField(300)` and `RoguelikeField(200)` and safely back to `MainField(1)` completed cleanly with restored NPC/merchant interactions.

---

## 1. Live Test #4 Summary (`pid=7528`, Hernand Village)

| Step | Action | Log & In-Game Result |
| --- | --- | --- |
| 1 | Load `MainField(1)` & `Ctrl+Alt+6` | `field=1 (idx=0)`, `pos=(-10626.70, 619.02, -3823.02)`, `actorBytes=20000` |
| 2 | `Ctrl+Alt+1` -> Enter `BossRushField(300)` | `MoveField PROMOTED (1,0,0) reason=0` -> `CrossFieldTransfer targetField=300 errNo=0 OK` -> `Field observed: fieldKey=300 (idx=8 isInst=1) -> instanceSaveBlock=1`. Zero vanilla NPCs, zero error prompts, `actorBytes=20036` (`appearBlocked=0`) |
| 3 | `Ctrl+Alt+4` -> Return to `MainField(1)` | `CrossFieldTransfer targetField=1 errNo=0 OK` -> `Field observed: fieldKey=1 -> instanceSaveBlock=0`. Vanilla NPCs cleanly restored; merchant sell interaction confirmed in-game |
| 4 | `Ctrl+Alt+2` -> Enter `RoguelikeField(200)` | `MoveField PROMOTED (1,0,0) reason=0` -> `CrossFieldTransfer targetField=200 errNo=0 OK` -> `Field observed: fieldKey=200 (idx=3 isInst=0) -> instanceSaveBlock=1`. Zero vanilla NPCs, zero error prompts, `actorBytes=20148` (`appearBlocked=0`) |
| 5 | `Ctrl+Alt+4` -> Return to `MainField(1)` | `CrossFieldTransfer targetField=1 errNo=0 OK` -> `Field observed: fieldKey=1 -> instanceSaveBlock=0`. Zero crashes, clean full round-trip complete |

---

## 2. Three Engine Constraints Discovered & Solved Across PoC #1 Iterations

1. **Same-Field Reload Default in `TrocTrReloadStageStartReq` Worker (`0x2C89170`) (`0.1.0` -> `0.1.1`)**
   - By default, worker `0x2C89170` populates `MoveFieldDesc` with `(+0x0C=0, +0x0D=1, +0x0E=1, reason=2)`, reloading in place without switching `fieldKey`.
   - Adding a single-shot cross-field promotion hook in `ServerTransformSyncActorComponent::MoveField (0x3019440)` (matching caller `0x2C89B5A` and armed target field -> `(+0x0C=1, +0x0D=0, +0x0E=0, reason=0)`) cleanly engages native `ExecuteCrossField (0x301FB70 -> 0x3012FF0)`.

2. **Engine `SendAppearBatch (0x2F4DDD0 / 0xEC2D180)` 32KB Infinite-Loop OOM Bug (`0.1.1` -> `0.1.2`)**
   - The game's packet pool (`0x2B35EE0`) uses fixed `0x8000` (32KB) buffers. When a single serialized actor appear packet reaches `>= 32,703 B (0x7FBF)`, `0xEC2D304` loops forever without advancing its index, flooding empty 5B `0x07D5` packets until 8GB+ RAM/pagefile exhaustion.
   - Live Test #3 component profiling pinpointed **`ServerSkillActorComponent` (`compId=30`, `6.4 KB -> 24.8 KB`)** bloating under Pailune Greymane Camp auras/buffs. In Hernand Village (Live Test #4), `ServerSkillActorComponent` remained healthy at `6.2–6.3 KB` (`S1=0, S2=35..42/sub=39, S3=77, S4=2, S5=4`; total appear packet `20.0–20.1 KB`).
   - Keeping the `ServerField::SendActorAppear (0x2F43AC0)` OOM circuit breaker (`>= 32,703 B` pre-send block) permanently active prevents freezes and disk thrashing even when transitioning from heavily buffed zones.

3. **Mid-Unload NULL-Owner Dereference Alongside Third-Party Mods (`0.1.2` -> `0.1.3`)**
   - During cross-field unload, third-party mods (`CharacterCreator.asi` observed in minidump analysis) can invoke `0x867720 -> 0x5764A0(NULL)` on a detached scene controller (`[rcx+0x60]==NULL`), causing an access violation at `0x5764BD`.
   - Adding a NULL-owner guard on `SceneActor::LookupCompByType (0x5764A0)` completely eliminated the crash; Live Test #4 logged **3 prevented NULL dereferences** (`#1 11:57:01.780`, `#2 11:58:15.317`, `#3 11:58:51.628`) with zero disruption.

---

## 3. Instance Field Selection (`Field 200` vs `Field 300`)

- **Primary General Mapping Field: `RoguelikeField (200)`**
  - `_isSaveEnabled=0`, `_enableAutoSpawn=0`, `_disableGamePlayTrigger=1`, **`_isLootable=1`**, `_gameBlanceType=3` (matches `MainField` combat balance, natively permits ground looting, disables auto-spawns/story triggers/saving, requires no DLC).
- **Boss / Hardcore Trial Field Option: `BossRushField (300)`**
  - `_isInstance=1`, `_disableRegionAlert=1`, `_disableInstantRevive=1`, `_gameBlanceType=2`.
- **Save Safety:** Both fields enforce `_isSaveEnabled=0` plus our `SaveCatalogue::CheckSaveRules (0x1AB60C0)` dual block, guaranteeing zero save contamination.

---

## 4. Next Milestone (Phase 2.5 — PoC #1.5)

- **Standalone DX12 `Present`/SwapChain Hook + Dear ImGui + Custom DX12 SRV High-Resolution Star-Chart Texture + `ImDrawList` Atlas Prototype**
  - Verify coexistence with ReShade / DLSS FG / `CrimsonModMenu` / `CrimsonSurvival`.
- **Official DMM Custom Trigger Item ("Celestial Astrolabe" — `itemuseinfo 1009309` OpenUI clone, `knowledge_info=0`)**
  - Hook `TrocTrProcessUseItemOpenUIAck (0xD8B9F0)` / `TrocTrUseItemReq (0x2E35610)` so using the item from inventory or quickslot suppresses `SkillTreePanel` and toggles the Atlas UI.
