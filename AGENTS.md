# Celestial Path — Agent & Contributor Guide

**Celestial Path** is a post-game (post-Umbra) **Path of Exile-style mapping endgame mod** for *Crimson Desert*. Centered on the **Great Library of the Abyss** (Celestial Atlas + Forbidden Chronicles) and the **Garden of Trials**, it opens Abyss arenas and open-world Pywel regions as isolated combat instances where players complete objectives, claim rewards, and return safely to `MainField`.

This document is the shared entry point for all contributors and AI coding sessions (Codex, Claude Code, Antigravity, etc.).

## Reading Order

1. This file (`AGENTS.md`)
2. `ACTIVE_WORK.json` — current milestone, next steps, open questions, target build metadata
3. `PLAN.md` — lore/concept, PoE mapping architecture, BountyHunt reuse boundaries, phased roadmap, risks, and decision log
4. `RESEARCH.md` — directly verified 2.06.1 engine facts (`fieldinfo`, `Troc` handlers, hub/Abyss/Garden of Trials data, reusable BountyHunt anchors)
5. `reports/` — dated investigation, build, and live-verification reports (original historical records; append dated addenda rather than rewriting history, and reflect updates in `RESEARCH.md` and `PLAN.md`)

Shared local modding procedures follow the local `cd-moding` skill (`%USERPROFILE%\.agents\skills\cd-moding\SKILL.md`).

## Repository & Git Conventions

This repository inherits the organization-wide [Contribution Policy](https://github.com/alkimiya-works/.github/blob/main/CONTRIBUTING.md), [Pull Request Template](https://github.com/alkimiya-works/.github/blob/main/pull_request_template.md), and [Release and Versioning Process](https://github.com/alkimiya-works/.github/blob/main/docs/release-process.md) from [`alkimiya-works/.github`](https://github.com/alkimiya-works/.github):

- **English-Only Repository & Project Artifacts:** All files committed to this repository—documentation, reports, test guides, code comments, JSON metadata, commit messages, pull requests, GitHub Issues, and release notes—**MUST be written in English**.
- **Simplified Gitflow:** Work branches branch from `origin/dev`, PRs target `dev` (rebase merge only, no merge/squash commits), and `main` is updated strictly via `git merge --ff-only dev`.
- **Conventional Commits:** Every commit message and PR title MUST follow [Conventional Commits](https://www.conventionalcommits.org/) in English (e.g., `feat(poc1): ...`, `fix(hooks): ...`, `docs: ...`, `chore: ...`, `refactor: ...`, `test: ...`).
- **No Personal Machine Paths or Secrets:** Avoid hardcoding local user directories, tokens, save backups (`backups/`), or game binaries into committed files. Prefer repo-relative paths, `%USERPROFILE%`, or environment variables (`ZIG_EXE`, `CRIMSON_DESERT_EXE`, `ANALYSIS_DEPS_DIR`).

## Directory Structure

| Path | Purpose |
| --- | --- |
| `analysis/` | Read-only static analysis scripts targeting `CrimsonDesert.exe` |
| `data/` | Structured JSON baselines and gate specs organized by game patch (`data/2.06.1/`, etc.) |
| `reports/` | Dated investigation, PoC build, and live-verification reports |
| `source/` | Native ASI source (C11, Zig + MinHook), gate generator/verifier, selftests, and build scripts |
| `build/` | Local build outputs (`install/` for deployment artifacts, `test/` for diagnostic binaries; gitignored) |
| `backups/` | Local user save backups created prior to live testing (gitignored; never commit) |

## Core Engineering Rules

- **Read-Only Game Assets:** Treat game archives and `CrimsonDesert.exe` as strictly read-only. Never install or overwrite DMM mod files or `.asi` binaries without explicit user approval and only while the game is closed.
- **Save Protection & Save-Neutrality:**
  - Before any live in-game test, back up `%LOCALAPPDATA%\Pearl Abyss\CD\save` in full and use a dedicated test save slot (watch out for Steam Cloud sync).
  - Never mutate persisted save categories (`MainField` quests, missions, faction standings, world pins, or patrol/mercenary pools).
  - Store mapping progression, unlocked Atlas nodes, rolled chronicles, and run history in an independent external profile under `%LOCALAPPDATA%\CelestialPath\`.
  - Any official DMM trigger item (e.g., Celestial Astrolabe) must keep `knowledge_info=0, knowledge_obtain_type=0` so removing the mod removes the item cleanly without breaking save loading.
- **Workspace Isolation:** Do not modify sibling modding projects (`CrimsonDesertBountyHunt`, `CrimsonDesertOutfit`, `TreasureLantern`, etc.). Reference `CrimsonDesertBountyHunt` research and analysis tools strictly read-only.
- **No Hardcoded Sequential Table Keys:** Sequential row keys shift across game patches (demonstrated in 2.06.1). Resolve vanilla characters, items, regions, and fields by name across both base (`0008/0.pamt`) and DLC (`dlc/dlc_01/0008/0.pamt`) tables.
- **Tooling & Licensing:** Do not use `dmm_parser` (CDMTL license + no 2.06.1 support). Use CDMW `0.12.0-alpha.8` for reading tables and archives.
- **Strict Clean Room:** Never disassemble unlicensed third-party `.asi` binaries or extract byte patterns from them. Rely solely on direct `CrimsonDesert.exe` analysis, MIT-licensed open sources (e.g., Trinity Fork), CDMW `alpha.8`, and the public CDAL `0.8.0` catalog.
- **Honest Verification Discipline:** Always distinguish offline static/build/selftest verification from live in-game verification. Never mark a runtime milestone complete without live in-game confirmation.

## End-of-Session Checklist

- Update `status`, `phase`, `next_steps`, `open_questions`, and `updated_at` in `ACTIVE_WORK.json`.
- Update Sections 6 (Open Questions), 7 (Decision Log), and 8 (Progress) in `PLAN.md`.
- Record newly confirmed engine structures, offsets, and findings in `RESEARCH.md`, and write dated reports in `reports/<topic>-<YYYY-MM-DD>.md` for major milestones.

## Target Environment (Patch 2.06.1 Baseline)

- **Target Game:** *Crimson Desert* **2.06.1** (`bin64\CrimsonDesert.exe`, file version `1.0.0.3850`, SHA-256 `08d72c2b1a7c938c50ff17b328b7f6719ccf84cefd58c67ae8d0e68676a4f954`)
- **Compiler:** Zig `0.17.1` (`x86_64-windows-gnu`, C11, `-Wall -Wextra -Werror`, override via `ZIG_EXE`)
- **Analysis Runtime:** Python 3.14 (`-I` recommended, `PYTHONIOENCODING=utf-8`), Capstone + `pefile` (override via `ANALYSIS_DEPS_DIR`)
- **Archive/Table Tooling:** CDMW `0.12.0-alpha.8`
- **Address Reference DB:** CDAL `0.8.0` (offline reference only, not required at runtime)
