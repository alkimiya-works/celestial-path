# Celestial Path

A post-game (post-Umbra) **Path of Exile-style mapping endgame mod** for *Crimson Desert* (targeting patch **2.06.1**, `CrimsonDesert.exe` `1.0.0.3850`).

After the final battle against Umbra leaves dimensional fractures across Pywel and the Abyss, **Alustin** and the **White Crow** enlist the player at the **Great Library of the Abyss** (primary hub) and the **Garden of Trials** (secondary hub). Using the **Celestial Atlas** and the **Forbidden Chronicles**, the player opens independent combat instances across both Abyss arenas and open-world Pywel regions—complete with map tiers, modifiers, twisted hostile factions, objectives, and boss encounters—then claims rewards and returns safely to `MainField`.

---

## Core Design Principles

- **Save-Neutral Architecture:** Never mutates `MainField` quests, factions, or vanilla world state. Atlas progression, unlocked nodes, rolled maps, and statistics live in an external profile under `%LOCALAPPDATA%\CelestialPath\`. Instance fields enforce `_isSaveEnabled=0` plus a runtime `SaveCatalogue::CheckSaveRules` hook.
- **Engine-Native Instance Isolation:** Reuses the game's shared-`rootlevel` instance fields—primarily `RoguelikeField` (`200`, `_isLootable=1`, `_enableAutoSpawn=0`, `_disableGamePlayTrigger=1`, `_isSaveEnabled=0`) and `BossRushField` (`300`, `_isInstance=1`, `_disableInstantRevive=1`)—so full terrain, collision, lighting, and navmesh stream cleanly with zero vanilla NPCs or story triggers.
- **Clean-Room Native Engineering:** Built in C11/C++17 with Zig + MinHook + Dear ImGui directly against verified `CrimsonDesert.exe` signatures, `.pdata` non-stub checks, and offline ABI code gates (`123/123` checks passing on PoC #1.5 `0.2.3-poc1.5`).

---

## Project Status

| Phase | Milestone | Status |
| --- | --- | --- |
| **Phase 0** | Concept & 2.06.1 Baseline Spike | Completed (2026-12-11) |
| **Phase 1** | Core Engine Static Analysis (1A–1F) | Completed (2026-12-11) |
| **Phase 2** | PoC #1 — Arbitrary Outdoor/Abyss Instance Round-Trip (`0.1.3-poc1`) | **Live-Verified (2026-12-11)** |
| **Phase 2.5** | PoC #1.5 — Standalone DX12 Dear ImGui Atlas UI + DMM Astrolabe Item (`0.2.3-poc1.5`) | **Live-Verified (2026-12-12)** |
| **Phase 3** | PoC #2 — Multi-Pack Spawn, Twisted Ally Hostility & Loot Loop | **Next** |
| **Phase 4** | Alpha MVP — Full Mapping Loop (5–8 Tilesets, Tiers 1–5, Modifiers) | Planned |
| **Phase 5** | Expansion & Polish — Full Celestial Atlas, Audio/Lore Polish, Patch Automation | Planned |

---

## Repository Layout

- [`AGENTS.md`](AGENTS.md) — Contributor & agent operating rules, conventions, and environment setup
- [`PLAN.md`](PLAN.md) — Lore, gameplay loop, technical architecture, roadmap, risks, and decision log
- [`RESEARCH.md`](RESEARCH.md) — Living 2.06.1 reverse-engineering reference (tables, RVAs, struct layouts)
- [`ACTIVE_WORK.json`](ACTIVE_WORK.json) — Machine-readable project state and next steps
- [`analysis/`](analysis/README.md) — Read-only static analysis scripts for `CrimsonDesert.exe`
- [`data/2.06.1/`](data/2.06.1/) — Extracted JSON datasets and gate specifications for patch 2.06.1
- [`reports/`](reports/) — Dated technical investigation, build, and live-verification reports
- [`source/`](source/) — Native ASI C11 source, MinHook vendor code, gate generator/verifier, and build script

---

## Offline Build & Gate Verification

Requires Zig (`zig` on `PATH` or `ZIG_EXE` env var) and Python 3 with `pefile` for offline gate replay:

```powershell
# 1. Verify all binary signatures & ABI code gates against CrimsonDesert.exe (read-only)
python -I source/verify_gates.py

# 2. Build CelestialPath.asi + run native selftest + non-game LoadProbe
powershell -ExecutionPolicy Bypass -File source/build.ps1
```

Build outputs are placed under `build/poc1_5/install/` (deployment files) and `build/poc1_5/test/` (diagnostic binaries, never deployed).

---

## Contributing & Releases

This repository follows the organization-wide policies maintained in [`alkimiya-works/.github`](https://github.com/alkimiya-works/.github):

- **[Contribution Policy](https://github.com/alkimiya-works/.github/blob/main/CONTRIBUTING.md):** English-only repository artifacts, simplified Gitflow (`main` + `dev`, rebase merge, `--ff-only` promotion), and [Conventional Commits](https://www.conventionalcommits.org/).
- **[Release and Versioning Process](https://github.com/alkimiya-works/.github/blob/main/docs/release-process.md):** Semantic Versioning 2.0.0, immutable tags/releases, and published `SHA-256` checksums.
