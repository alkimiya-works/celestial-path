# Celestial Path — PoC #1.5 Live Verification Report (2026-12-12)

- **Target Build:** `CrimsonDesert.exe` **2.06.1** (`1.0.0.3850`, SHA-256 `08d72c2b1a7c938c50ff17b328b7f6719ccf84cefd58c67ae8d0e68676a4f954`)
- **Verified Build:** `Celestial Path 0.2.3-poc1.5` (`CelestialPath.asi` SHA-256 `89FBFFB6C011DDD2E3B6EF15CDAE59BF20FAFF6B2EAE000037CEA3FDBD6948E1`, 9 engine hooks + DX12/DXGI/User32 overlay hooks, **123/123** offline binary gates passed)
- **DMM Package:** `CelestialAstrolabe.field.json` (SHA-256 `AD02841B13C3500292226997D5F2CE72760D01BE0352D66D9115AAA375C6749A`, `iteminfo 997001`, `itemuseinfo 997011`, `knowledge_info=0`, `knowledge_obtain_type=0`, stocked in 6 General Stores, 15 `.paloc` tables)
- **Verdict:** **PoC #1.5 PASSED (Live-Verified)** — Standalone DX12 Dear ImGui + custom 16:9 high-resolution DX12 SRV star-chart texture + interactive `ImDrawList` Celestial Atlas UI, official DMM `Celestial Astrolabe` trigger item, native world pause (`MenuTimeScale=0`), automatic Inventory menu close, instant `MainField(1) <-> RoguelikeField(200)` round-trip, ReShade / DLSS FG / multi-ASI coexistence, and clean save integrity on mod uninstall all passed live in-game verification.

---

## 1. Live Test Summary (`0.2.3-poc1.5`, `pid=15140`, 5120x2160 HDR)

### Environment & Coexistence Observed
- **SwapChain:** `5120x2160` (`fmt=24` = `DXGI_FORMAT_R10G10B10A2_UNORM`, 3 backbuffers, `swapEffect=3`), scaled cleanly (`segoeui.ttf @ 36.0px`, `uiScale=2.00`).
- **Coexisting Hook Stack:**
  - `IDXGISwapChain::Present` / `Present1` / `ResizeBuffers` / `ResizeBuffers1` chained cleanly through **Streamline DLSS Frame Generation** (`sl.interposer.dll+0x2A830` / `+0x2C210` / `+0x2B970` / `+0x2C860`).
  - `ID3D12CommandQueue::ExecuteCommandLists` chained cleanly through **ReShade** (`dxgi.dll+0x1347E0`).
  - Coexisted with `CrimsonModMenu`, `CrimsonSurvival`, and `CharacterCreator` with zero crashes, zero freezes, and zero flicker.
- **Custom Asset Pipeline:** Embedded `1344x756` cosmic astrolabe star-chart PNG (`1,518,220 B`) decoded via WIC `IWICStream` and uploaded to a DX12 SRV (`gpu=0x1E5678A00220020`) with aspect-locked `16:9` rendering.

### End-to-End Verification Log (`bin64\CelestialPath.log`)

| Step | Timestamp | Action | Verified Result |
| --- | --- | --- | --- |
| 1 | `00:40:53.139` | Engine startup & gate checks | `Hooks ready (9). SaveBlock=ON Overlay=ON PauseOnOpen=ON AstrolabeUseKey=997011` |
| 2 | `00:41:17.749` | DX12 ImGui + SRV init | `ImGui ready (buffers=3 fmt=24 size=5120x2160 tex=SRV 1344x756)` |
| 3 | `00:43:18.980` | `Ctrl+Alt+A` in live `MainField(1)` | Atlas opened with unlocked software cursor, pan/zoom/node clicks responsive, **world smoothly paused via `GetMenuTimeScale (0x3A7A3D0) -> 0.0f`** (`pauseFrames=1210` over ~605 open frames); closed via Close button (`00:43:38.058`) with immediate unpause and no stuck `Ctrl` lantern |
| 4 | `00:43:50.711` | Use **Celestial Astrolabe** from Inventory (`I`) | `OpenUIAck (0xD8B9F0)` intercepted `#1 (actor=0xA0100001 useInfoKey=997011)`, suppressed `SkillTreePanel`, opened Atlas; `+35 ms` (`00:43:50.746`) **`UiPhaseManager::RequestMenu (0x769AB0)` auto-closed Inventory** (`phase=4 curScreen=0x0D activeMask=0x22000`) while Atlas kept world paused |
| 5 | `00:43:56.293` | Click **`OPEN RIFT (Field 200)`** (`Fractured Pywel Outskirts`) | Atlas closed -> `curScreen=0x11 activeMask=0x20000` (no open menu) -> `MoveField PROMOTED (1,0,0) reason=0` -> **`CrossFieldTransfer targetField=200 errNo=0x00000000 (OK)` in 223 ms** (`00:43:56.569`) -> `Field observed: fieldKey=200 -> instanceSaveBlock=1` (`00:44:00.290`), `appearBlocked=0`, `nullGuard=0` |
| 6 | `00:44:23.699` | Use **Celestial Astrolabe** from Inventory inside `Field 200` | `OpenUIAck` intercepted `#2`, auto-closed Inventory `+32 ms` (`00:44:23.731`, `curScreen=0x0D -> 0x11`), Atlas opened & paused |
| 7 | `00:44:26.071` | Click **`RETURN TO MAINFIELD (1)`** (`Great Library of the Abyss`) | Atlas closed -> `MoveField PROMOTED` -> **`CrossFieldTransfer targetField=1 errNo=0x00000000 (OK)` in 184 ms** (`00:44:26.293`) -> `Field observed: fieldKey=1 -> instanceSaveBlock=0` (`00:44:30.863`) -> auto-save resumed (`00:44:38.577`) |
| 8 | *(Verified in `0.2.0`)* | Save while holding Astrolabe -> disable DMM mod -> reload save | Vanilla save loaded cleanly with zero errors and `Celestial Astrolabe` cleanly vanished (`knowledge_info=0` verified) |

---

## 2. Iterative Engineering Findings & Fixes (`0.2.0` -> `0.2.3-poc1.5`)

1. **Embedded Star-Chart Asset Fallback (`0.2.0` -> `0.2.0+embed`, commit `0cc5fd5`)**
   - DMM 4.6.4 deploys `.asi`, `.ini`, and `.field.json` files without copying arbitrary asset subfolders into `bin64`.
   - Added build-time PNG embedder ([gen_embedded_asset.py](../source/gen_embedded_asset.py)) + WIC `IWICStream` memory decoder so `CelestialPath.asi` renders the high-res `1344x756` star-chart out of the box (while still supporting an optional disk override at `bin64\CelestialPath\celestial_atlas_bg.png`).

2. **MinGW-w64 DX12 COM Aggregate-Return ABI (`0.2.0`)**
   - Zig `0.17.1` (`x86_64-windows-gnu`) headers do not enable `WIDL_EXPLICIT_AGGREGATE_RETURNS` automatically. Compiling all C++ DX12/ImGui translation units with `-DWIDL_EXPLICIT_AGGREGATE_RETURNS` guarantees ABI parity with MSVC COM methods (`GetCPUDescriptorHandleForHeapStart`, `GetGPUDescriptorHandleForHeapStart`, `GetDesc`).

3. **3D Play Cursor Unlock, Stuck Modifier Prevention & 5K2K Scaling (`0.2.0` -> `0.2.1`, commit `3a19b3f`)**
   - Opening the Atlas via `Ctrl+Alt+A` during 3D gameplay originally left the game's cursor lock active, left `Ctrl` (lantern hold) stuck on close because `WM_KEYUP` was swallowed, squished the 16:9 texture into a narrower canvas, and rendered tiny UI text at `5120x2160`.
   - Fixed by hooking `user32.dll` `SetCursorPos` + `ClipCursor` (active only while Atlas is open), forwarding `WM_KEYUP`/`WM_SYSKEYUP`/button-up events + posting modifier key-ups on open, aspect-locking the `16:9` texture, and scaling layout + `segoeui.ttf` via `ui_scale = clamp(height / 1080, 0.85, 2.40)`.

4. **Never Hook `ShowCursor` (`0.2.1` -> `0.2.2`, commit `4466a72`)**
   - Live Test #2 hung 2 frames after `Ctrl+Alt+A` because `hk_show_cursor(FALSE)` returned `0`, causing the engine's `while (ShowCursor(FALSE) >= 0) {}` cursor-hide loop to spin forever on the main thread.
   - Removed the `ShowCursor` hook completely; Dear ImGui renders its own software cursor via `io.MouseDrawCursor = true`, eliminating the hang permanently.

5. **Native Game Pause & Inventory Auto-Close (`0.2.2` -> `0.2.3`, commit `388c5f3`)**
   - **Native Pause (Hook #9):** Hooked `UiControlManager::GetMenuTimeScale (0x3A7A3D0)` (CDAL 323, called exclusively from `FrameTimer::Update` at `0xC69B00` and `0xC69B96`). Returning `0.0f` when `PauseGameWhileOpen=1 && cp_overlay_is_open() && loading_is_complete() && last_field_key != 0` pauses world simulation natively while keeping `FrameLoop::Update` and DX12 `Present` running at full frame rate.
   - **Automatic Inventory Close:** Before `0.2.3`, suppressing `SkillTreePanel` in `OpenUIAck (0xD8B9F0)` left Inventory (`UiPhaseManager` screen `0x0D` `mainmenu`/`ingamemenu`) open underneath, stalling rift transitions for ~3.1 s until the player closed Inventory manually. Calling `UiPhaseManager::RequestMenu (0x769AB0)` (`[ClientApp + 0x20]`, screen `0x0D`/`0x0E`, `open=0`) automatically closes Inventory ~32–35 ms after the Atlas opens and drops `CrossFieldTransfer` latency to **184–223 ms**.

---

## 3. Exit Criteria Checklist (Issue `#7` / Phase 2.5)

- [x] Standalone DX12 `Present`/SwapChain hook + Dear ImGui v1.91.9 + zero load-time `d3d12.dll`/`dxgi.dll` PE imports
- [x] High-resolution `1344x756` custom star-chart texture uploaded as DX12 SRV (`16:9` aspect-locked, zoom/pan/interactive `ImDrawList` constellation graph)
- [x] Resolution-aware scaling validated live at `5120x2160` HDR (`fmt=24`, `uiScale=2.00`)
- [x] Coexistence verified with Streamline DLSS FG, ReShade, `CrimsonModMenu`, `CrimsonSurvival`, and `CharacterCreator`
- [x] Official DMM custom trigger item (`Celestial Astrolabe`, `997001`/`997011`, `knowledge_info=0`) intercepted cleanly via `OpenUIAck (0xD8B9F0)` without consumption or `SkillTreePanel` bleed-through
- [x] Native world pause while Atlas is open (`UiControlManager::GetMenuTimeScale 0x3A7A3D0`, configurable via `CelestialPath.ini`)
- [x] Automatic Inventory menu close (`UiPhaseManager::RequestMenu 0x769AB0`) enabling one-click immediate rift entry and return
- [x] Full `MainField(1) -> RoguelikeField(200) -> MainField(1)` round-trip via Atlas UI (`errNo=0`, `appearBlocked=0`, `nullGuard=0`)
- [x] Save-neutrality verified: saving while holding `Celestial Astrolabe`, disabling the DMM mod, and reloading passes cleanly with the item removed

---

## 4. Next Milestone (Phase 3 — PoC #2, Issue `#4`)

- Spawn multi-enemy packs (`5–10+` actors) and a **Twisted Ally** hostile variant inside `RoguelikeField(200)`.
- Benchmark `TrocTrSpawnCharacterCheatReq` child-actor pool ceiling vs `TrocTrSpawnMiniGameCharacterReq (0x2DF8200)` and validate immediate `RemoveChild (0x235FEA0)` reclamation on death.
- Verify scoped `RelQuery (0x253A660)` ally-to-hostile override with zero `MainField(1)` faction leakage.
- Verify ground loot pickup (`TrocTrSpawnItemToGroundByCheatReq 0x2E339F0`, `_isLootable=1` on `Field 200`) vs direct inventory delivery (`0x2E337C0`) and complete one full `pack purge -> map boss spawn -> boss kill -> reward -> hub return` loop.
