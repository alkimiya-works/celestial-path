# Celestial Path — Phase 1 Static Analysis Report (2026-12-11)

- **Target Build:** *Crimson Desert* **2.06.1** (`CrimsonDesert.exe` `1.0.0.3850`, SHA-256 `08d72c2b1a7c938c50ff17b328b7f6719ccf84cefd58c67ae8d0e68676a4f954`)
- **Scope:** **Read-only static binary and table analysis only** (no game files or DMM folders modified; no live execution)
- **Structured Data:** [data/2.06.1/phase1_troc_sites.json](../data/2.06.1/phase1_troc_sites.json), [data/2.06.1/phase1_findings.json](../data/2.06.1/phase1_findings.json)
- **Analysis Script:** [analysis/resolve_troc_and_fields.py](../analysis/resolve_troc_and_fields.py)

---

## Executive Summary

1. **[1A Breakthrough] `MoveFieldCheatReq` is a shipping NO-OP stub, but the live instance-entry pathway `TrocTrReloadStageStartReq` (`0x2E97050`) is completely open.**
   - `TrocTrMoveFieldCheatReq` (`0x2DE4CE0`) and `TrocTrMovePlayerByCheatReq` (`0x2DE58E0`) have their worker calls stripped in shipping 2.06.1.
   - In contrast, **`TrocTrReloadStageStartReq`** (`0x2E97050`, CDAL 686, msgId `0x8BB` = `2235`) -> server worker **`0x2C89170`** -> **`ServerTransformSyncActorComponent::MoveField` (`0x3019440`)** is 100% live.
   - Supplying `stageKey=0`, `targetFieldInfoKey` (`200` or `300`), `anchorActorKey=0`, and an **arbitrary 40-byte `Transform`** (position, rotation, scale) in its 53-byte payload passes straight into `MoveField` **without any arena or coordinate whitelist**.
   - Furthermore, `MainField` (`1`), `RematchField` (`100`), `RoguelikeField` (`200`), and `BossRushField` (`300`) share `FieldInfo + 0x0A` (`_levelName` index = `rootlevel`), so `LoadingManager` **skips a full world unload** during transition.
2. **[1A / 1B] `ReturnFromInstanceField` (`0x7562A0`) returns cleanly without inventory/reward rollback when `[FieldInfo + 0x7A]` (`_isRollbackOnExit`) is `0`.**
   - Both `BossRushField` (`300`) and `RoguelikeField` (`200`) have `_isRollbackOnExit=0`, `_enableAutoSpawn=0`, and `_isSaveEnabled=0`.
   - `BossRushField` (`300`) has `_isInstance=1, _disableInstantRevive=1, _isLootable=0` (requires `DLC_01`), while `RoguelikeField` (`200`) has `_isInstance=0, _disableGamePlayTrigger=1, _isLootable=1` (base game). Both will be live-compared in Phase 2 (PoC #1).
3. **[1C / 1E] Hub candidates and Umbra post-game flags resolved.**
   - Great Library (`52002`, base game, Alustin/White Crow) and Garden of Trials (`52004`/`52005`, `BossRushEntranceRevivePoint` `[-10661.75, 1801.56, -3881.83]`, `DLC_01`) sit ~520 m apart at the same Abyss elevation (`Y ≈ 1800`).
   - Post-Umbra completion keys: quest `1000726` (`Quest_Caliburn_Boss_MyurdinUmbra`), knowledge `1000562` (`Knowledge_Unique_MyurdinUmbra`) / `1001079` (`Knowledge_Umbra_Boss`).
4. **[1D] Ground loot, direct item creation, minigame spawn/unspawn, stat scaling, and kill handlers are all LIVE in 2.06.1.**
   - `TrocTrSpawnItemToGroundByCheatReq` (`0x2E339F0`), `TrocTrCreateItemFromTrItemValueCheatReq` (`0x2E337C0`), `TrocTrSpawnMiniGameCharacterReq` (`0x2DF8200`), `TrocTrUnspawnMiniGameCharacterReq` (`0x2DF87F0`), `TrocTrVaryStatCheatReq` (`0x2DE52B0`), and `TrocTrKillCheatReq` (`0x2DE5670`) all dispatch to live workers.
5. **[1F] In-game item use -> custom overlay UI is 100% supported via the engine's native `ItemUseAction_OpenUI` (`tag = 0x11`) pipeline.**
   - `itemuseinfo` row **`Abyss_Artifact_item_use_0` (`1009309`)** is a zero-condition, non-consumed `OpenUI` (`tag=0x11`, `"SkillTreePanel"`) template.
   - Hooking **`TrocTrProcessUseItemOpenUIAck::Slot2` (`0xD8B9F0`)**, **`TrocTrUseItemReq::Slot2` (`0x2E35610`)**, or **`UsableItem::Use` (`0xB46390`)** cleanly suppresses vanilla UI and triggers a custom overlay without consuming the item.

---

## 1A. Instance Field Entry & Exit Disassembly

### 1) Stripped / Stub Handlers
| Class | RVA | Status | Evidence |
| --- | --- | --- | --- |
| `TrocTrMoveFieldCheatReq::Slot2` | `0x2DE4CE0` | **STUB (NO-OP)** | Deserializes stream and returns `*errOut = 0` with no worker call |
| `TrocTrMovePlayerByCheatReq::Slot2` | `0x2DE58E0` | **STUB (NO-OP)** | Deserializes stream and returns `*errOut = 0` with no worker call |
| `TrocTrMoveFieldCompleteReq` | `0x2DE4FD0` | `.sxdata` jump stub | Not directly callable |
| `TrocTrMoveFieldOnceTimer` | `0x3088660` | `.sxdata` jump stub | Not directly callable |

### 2) Live Entry Path: `TrocTrReloadStageStartReq` (`0x2E97050`)
- **Message ID:** `0x8BB` (`2235`), CDAL ID `686` (`Receive`: `0x2E97050`)
- **Client Builder:** `ClientRequest::BuildReloadStageStart` (`0xDC5560`, CDAL `685`)
  - Callers: `0x5A0E76`, `0x7879CB`, `0xC297AD` (wrapper `0xC29570`), `0x9DBEC27` (callback of `0xC28BA0`, accepting `StageInfoWrapper`, `FieldInfoKey`, `Transform`, `bool`)
- **Wire Payload (53 bytes):**

| Offset | Size | Type | Field | Notes |
| ---: | ---: | --- | --- | --- |
| `+0x00` | 4B | `u32` | `stageKey` | `0` skips stage lookup |
| `+0x04` | 4B | `u32` | `targetFieldInfoKey` | `1`=MainField, `100`=RematchField, `200`=RoguelikeField, `300`=BossRushField |
| `+0x08` | 4B | `u32` | `anchorActorKey` | **`0` uses the inline `Transform` directly without anchor lookup** |
| `+0x0C` | 40B | `Transform` | Destination transform | `float3 pos` + `quat rot` (`0x16CED10`) + `float3 scale` |
| `+0x34` | 1B | `u8` | `dismountBool` | `1` dismounts player before transition (`0x2C89A5C..0x2C89B01`) |

- **Server Worker (`0x2C89170`, called from `0x2E97325`):**
  - When `targetFieldInfoKey != 0` and `anchorActorKey == 0`, writes `targetFieldInfoKey` directly into `MoveFieldDesc` (`[rbp-0x78]`) at `0x2C897BC` with **no boss-arena or coordinate whitelist**.
  - Copies the 40-byte `Transform` verbatim at `0x2C8995D..0x2C89977`.
  - Calls **`ServerTransformSyncActorComponent::MoveField` (`0x3019440`)** at `0x2C89B55` (internal helper `0x3019770` at `0x3019505`, descriptor copy at `0x30195A8`, `[comp+0x599]=1` at `0x30195AD`, `or byte ptr [rcx+0x3C8], 4` at `0x3019635`).
- **Client `LoadingManager` Fast Path (`LoadingManager::QueueRequest`, `0x8BCE30`):**
  - At `0x8BE5C3..0x8BE620` and `0x8BF3B2..0x8BF404`, looks up old/new `FieldInfo` via `FieldInfoManager` (`0x73F63F8`, `Find` `0x5B1960`) and compares **`word [FieldInfo + 0x0A]`** (`_levelName` index).
  - Because `1`, `100`, `200`, and `300` all reference `rootlevel` (hash `83284077`), full world unload is skipped.
- **Boss Rush Ready Handler:** `TrocTrReadyBossRushReq::Slot2` (`0x2DFA010`) -> worker `0x2CE7180` LIVE (updates `[actor+0x68]+0x168` counters `+0x208`/`+0x210`).

### 3) Live Exit Path: `ReturnFromInstanceField` (`0x7562A0..0x75699A`)
- Looks up current `FieldInfo` via `0x5B1960` and branches on **`byte [FieldInfo + 0x7A]` (`_isRollbackOnExit`)**:
  - **`!= 0`** (e.g., `RematchField 100`): calls `0x756A00(this, &err, 8, 0, 1, 0)` for rollback/revive transition (`0x756DB0` / `0xD0B800`).
  - **`== 0`** (e.g., `BossRushField 300`, `RoguelikeField 200`):
    1. Resets Boss Rush counters `[comp+0x168]+0x208` / `+0x210` to `0`,
    2. Clears temporary actors,
    3. Queues `LoadingManager::QueueRequest` (`0x8BCE30`, ctor `0x8BC910`) with `"ReturnFromInstanceField"` (`0x5B2C8A0`, `word 0x905`, `+0xCC=4`), returning cleanly to `MainField` **without rolling back inventory or rewards**.

---

## 1B. `fieldinfo.dlc_01` Flag Comparison & Strategy

| Key | Name | `_isInstance` | `_enableAutoSpawn` | `_disableGamePlayTrigger` | `_isSaveEnabled` | `_isLootable` | `_isRollbackOnExit` | `_disableInstantRevive` | DLC Dependency |
| ---: | --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | `MainField` | 0 | 1 | 0 | 1 | 1 | 0 | 0 | Base game |
| 100 | `RematchField` | **1** | **0** | **1** | **0** | 0 | **1** | 0 | Base game |
| 200 | `RoguelikeField` | 0 | **0** | **1** | **0** | **1** | **0** | 0 | Base game |
| 300 | `BossRushField` | **1** | **0** | 0 | **0** | 0 | **0** | **1** | `DLC_01` |

- `RematchField (100)` is unsuitable for reward retention due to `_isRollbackOnExit=1`.
- **Candidate A (`BossRushField 300`):** Official instance flags (`_isInstance=1, _disableInstantRevive=1, _disableRegionAlert=1`), but `_isLootable=0` and `_disableGamePlayTrigger=0` require live verification.
- **Candidate B (`RoguelikeField 200`):** Included in base game, `_enableAutoSpawn=0, _disableGamePlayTrigger=1, _isSaveEnabled=0, _isLootable=1, _isRollbackOnExit=0`. Requires live isolation comparison against `Field 300` in PoC #1.
- **Fallback C (Custom `MappingField` row):** Only consider via DMM table extension if both `200` and `300` exhibit blockers in live play.

---

## 1C & 1E. Hub Comparison & Post-Umbra Flags

### Hub Comparison
| Attribute | Candidate 1: Great Library of the Abyss | Candidate 2: Garden of Trials |
| --- | --- | --- |
| Region Key / Name | `52002` `Region_Node_Abyssone_0002` | `52004` `Region_Node_Abyssone_GardenofTrials` / `52005` `..._Arena` |
| Knowledge Key | `1000061` | `1007021` (`Knowledge_AbyssRuins_AbyssIsland_BossRush`) |
| Companion Policy | `_accompanyAllowType=0` | Entrance `0` / Arena (`52005`) `1` |
| Key Levels | `abyssisland_alustin.palevel`, `abyssisland_umbra_0002_phase00_00.palevel` | `abyss_bossrush_0002_phase00_00.palevel`, `abyss_bossrush_gate_0001_phase00_00.palevel`, `bossrush_dlc01.palevel` |
| Verified Coordinates | `qa_teleport_alustin` (`3250432531`): `[147.87, 240.82, 41.66]`<br>`abyss_end_0001..0004_back`: `[-10257.94, 1820.35, -4209.92]` | `BossRushEntranceRevivePoint` (`1001135`, `field=1`): **`[-10661.75, 1801.56, -3881.83]`**, `yaw=0.79` |
| Related NPCs / Data | Alustin (`3474`), White Crow (`6622`) | 10 Boss Rush minigames (`16985..16994`), quests `1000764`/`1001026`/`1001247` |
| DLC Requirement | **Base game** | Requires `DLC_01` |
| Recommendation | **Primary Hub:** Directly matches post-Umbra Alustin/White Crow lore | **Secondary Hub:** 520 m away at `Y ≈ 1800`; support both hubs |

### 1E. Post-Umbra Completion Keys
- Quest: `1000726` `Quest_Caliburn_Boss_MyurdinUmbra`
- Knowledge (`ServerKnowledgeActorComponent`): `1000562` `Knowledge_Unique_MyurdinUmbra`, `1001079` `Knowledge_Umbra_Boss`
- Policy: Unlock automatically on post-Umbra completion, plus an INI toggle (`RequireUmbraClear=true/false`) for testing/sandbox play.

---

## 1D. Loot, Minigame Spawn & Scoped Ally Hostility

### 1) Reward, Minigame & Combat Handlers (All LIVE in 2.06.1)
| Handler | `Slot2` RVA | Worker RVA | Wire Summary | Purpose |
| --- | --- | --- | --- | --- |
| `TrocTrSpawnItemToGroundByCheatReq` | `0x2E339F0` | `0x309C9D0` | `u32 + u64 + u16` + drop struct (`0x279AC80`) | PoE-style ground loot drops |
| `TrocTrCreateItemFromTrItemValueCheatReq` | `0x2E337C0` | `0x309C7F0` | Serialized `TrItemValue` (`0x27A2E30`) | Direct inventory reward fallback (`_isLootable=0`) |
| `TrocTrSpawnMiniGameCharacterReq` | `0x2DF8200` | `0x309AF90` | `u8 + u64 + u16` + `{u32, u32}` array | Minigame batch spawn candidate (compare pool limits in PoC #2) |
| `TrocTrUnspawnMiniGameCharacterReq` | `0x2DF87F0` | `0x309B160` | `u8 + u64 + u16` + `u32` array | Batch despawn cleanup |
| `TrocTrVaryStatCheatReq` | `0x2DE52B0` | `0x3097A90` | `u32 + u32 + u8 + u32 + u8 + u8` (15B) | Map tier & modifier HP/damage multipliers |
| `TrocTrKillCheatReq` | `0x2DE5670` | `0x3098AA0` | `u32 + u32` (8B) | Instant cleanup of remaining actors on map end |

### 2) Twisted Ally Hostility Isolation (`RelQuery` vs `BaseFaction`)
- Reusable 2.06.1 anchors: `RelQuery` (`0x253A660`), `BaseFaction` (`CharacterActor + 0x36C`), `FactionManager` (`0x73F6338`), `GetFactionRelation` (`0x741E90`), `AddHate` (`0x2542EC0`), `SetEngaged` (`0x2542A80`).
- **Safety Design:** Never mutate the global `FactionManager` table. Restrict any `RelQuery (0x253A660)` hostility override strictly to actor keys registered in our active instance spawn set (`g_mapActors`), ensuring 0% leakage into `MainField` faction standings or save data.

---

## 1F. In-Game Item Use -> Custom Overlay UI Deep Dive

> **Question:** Can using a specific in-game item open a custom overlay UI?  
> **Verdict:** **Confirmed.** The engine already ships a dedicated non-consumed **"use item -> open UI"** pipeline (`ItemUseAction_OpenUI`, `tag = 0x11`).

### 1) Native Item-Use -> OpenUI Pipeline (2.06.1 Verified)

```text
[Player uses item from inventory or quickslot]
  |
  v (1) Client pre-check & dispatch
  UsableItem::Use (0xB46390, CDAL 126)
    |- Resolves ItemWrapper via 0x243E6F0 (word [ItemWrapper+8] = itemKey)
    |- Collects itemuseinfo actions via 0x2448040 (global manager 0x73F7A10)
    '- Sends TrocTrUseItemReq via 0xD6EC40
  |
  v (2) Local server processing
  TrocTrUseItemReq::Slot2 (0x2E35610, CDAL 342)
    |- 38B wire payload:
    |    +0x00 u32 actorKey | +0x04 u64 itemNo | +0x0C u32 itemKey
    |    +0x10 u16 slotNo   | +0x12 u16 whereType | +0x14 i64 count
    |    +0x1C u32 param1   | +0x20 u8 flag1   | +0x21 u32 param2 | +0x25 u8 flag2
    |- Dispatches workers 0x2F93E50 / 0x2F1C1E0
    '- When action tag == OpenUI (0x11), sends client ACK without consuming the item
  |
  v (3) Client OpenUI ACK
  TrocTrProcessUseItemOpenUIAck::Slot2 (0xD8B9F0)
    |- Payload: u32 actorKey ([rbp+0x50]), u32 itemUseInfoKey ([rbp+0x58])
    |- Looks up itemUseInfoKey in ItemUseInfoManager (0x73F7A10)
    |- 0xD8BC4F: verifies byte [action + 0x18] == 0x11 (OpenUI)
    '- 0xD8BC83: calls OpenUI (0x769380) with panel name ([action+0x38])
```

- **Vanilla `itemuseinfo` Templates (`0008/0.pamt`, 14 `tag=0x11` rows):**
  - **`1009309` `Abyss_Artifact_item_use_0`** (42B): `0` conditions, **non-consumed**, panel `"SkillTreePanel"`, flag `0x0D`.
  - **`1009310` `Deactived_Abyss_Artifact_item_use_0`**: identical structure.
  - `1007118..1007129` `Marni_Devotee_PlateArmor_Helm_*`: opens `"KnowledgePanel2"` (1–2 conditions).

### 2) Hook Point Comparison
| Hook Site | 2.06.1 RVA | Advantage | Best Fit |
| --- | --- | --- | --- |
| **`TrocTrProcessUseItemOpenUIAck::Slot2`** | `0xD8B9F0` | Runs native usability/combat/mount checks, receives exact `itemUseInfoKey` without consuming item, cleanly suppresses `SkillTreePanel` (`*errOut=0`) | Custom DMM item cloning `itemuseinfo 1009309` |
| **`TrocTrUseItemReq::Slot2`** | `0x2E35610` (CDAL 342) | Direct access to `u32 itemKey` at `[buf+5+0x0C]`; early return `*errOut=0` suppresses consumption/default action | Intercepting either vanilla or custom items |
| **`UsableItem::Use`** | `0xB46390` (CDAL 126) | Client-side pre-send intercept before packet dispatch (`0xD6EC40`) | Optional client-only immediate feedback |

*(Note: `TrocTrUseItemByItemInfoReq::Slot2` `0x2E35FF0`, CDAL 5154 is also LIVE with a 13B payload.)*

### 3) Overlay Backend Comparison
| Backend | Architecture | Pros | Cons / Constraints |
| --- | --- | --- | --- |
| **Option A: `BSX.Overlay.UI/1`** (`bsx/ui.h`) | BSX-managed thread-safe retained ImGui widgets (`create_panel`, `add_button`, etc.) | Minimal DX12 swapchain conflict risk; quick MVP | Requires CDAL + BSX (`[Overlay] Enabled=1`); capped at 16 panels / 32 widgets / 11 basic form widgets; **no custom textures or `ImDrawList` canvas** |
| **Option B: Standalone DX12 `Present`/SwapChain + Dear ImGui** | Mod owns Dear ImGui DX12 context and SRV descriptor heap | Zero BSX dependency; **full visual freedom** for high-res star-chart textures, constellation node graphs, zoom/pan, and PoE-grade map cards | Must carefully handle pre-FG swapchain hook order, HDR, and ReShade/RenoDX/Steam overlay coexistence |

- **Thread-Safety Rule:** Inside item-use hooks (`0xD8B9F0` / `0x2E35610`), never draw UI or mutate world state directly—only set an atomic flag (`g_openMapDevice`). Toggle UI on the render/frame thread and push map launch requests back onto the game's frame/server loop queue.

### 4) Save-Neutrality Tradeoff
- Cloning `itemuseinfo 1009309` via DMM `.field.json` with `knowledge_info=0, knowledge_obtain_type=0` gives full inventory/quickslot immersion and removes cleanly when the mod is uninstalled without corrupting save loads. All rolled chronicles and Atlas progression stay outside the save file in `%LOCALAPPDATA%\CelestialPath\`.

---

## Addendum (2026-12-11 — Design Decisions & Phase 2 PoC #1 Outcome)

- **UI Backend & Item Trigger Locked:** Selected **Option B (Standalone DX12 Dear ImGui + DX12 SRV high-res textures + `ImDrawList`)** and the **official DMM Astrolabe item (`itemuseinfo 1009309` clone, `knowledge_info=0`)**, split into **Phase 2.5 (PoC #1.5)** to isolate DX12 overlay testing from core instance transitions.
- **Phase 2 PoC #1 Live-Verified:** See [reports/poc1-live-verification-2026-12-11.md](poc1-live-verification-2026-12-11.md) for the `0.1.3-poc1` cross-field promotion, 32KB OOM circuit breaker, and `0x5764A0` NULL-owner guard verification.
