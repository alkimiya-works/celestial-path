# Celestial Path design

The design track specifies what players choose, fight, earn and remember on a return visit to the Atlas. Start with the player loop, then check each proposed encounter or rule against the engine contract. [Phase 4 scope](https://github.com/alkimiya-works/celestial-path/issues/5) · [Standing design brief](https://github.com/alkimiya-works/celestial-path/issues/10)

| Document | Use it for |
| --- | --- |
| [Overview](OVERVIEW.md) | Play through an example chronicle and its return to the Atlas. |
| [Engine contract](ENGINE_CONTRACT.md) | Check what has worked in game, which candidates qualify for testing and what still needs engine work. |
| [Decisions](DECISIONS.md) | Find the rationale and evidence behind an established design choice. |
| [Status](STATUS.md) | Pick up the ordered issue queue, evidence requests and unresolved questions. |
| [Map boss candidates](BOSS_CANDIDATES.md) · [boss draft](data/bosses.json) | Find eight named opponents, their archive evidence, proposed tiers and the player decision to test. |
| [Maintainer playtest](BOSS_PLAYTEST.md) | Run the unscaled control and candidates in `RoguelikeField`, record kill and abort results, and decide which encounters advance. |

[Atlas v5](data/atlas.json) and the [external profile](profile-schema.md) are ready for offline review. Objectives, tiers, modifiers, rewards, tilesets and comparison builds come from the [review inputs](ATLAS.md#review-inputs) on their own branches. Each JSON draft carries a `schema_version` for [run definitions](https://github.com/alkimiya-works/celestial-path/issues/17).

## Responsibilities and evidence

- **Design** owns the `design` issues, writes in `design/` and places new read-only table research scripts in `analysis/design/` only. Update [Status](STATUS.md) at each session end. Send proposed changes to engine-owned files through a PR description or issue.
- **Engine** maintains [the contract](ENGINE_CONTRACT.md) after this baseline, owns the runtime, other analysis, patch data and root planning, research and status files. Design supplies live test plans. Only the maintainer runs the game and records the outcome.
- **Table access** is the owner's narrow exception for design research. Use the `cd-moding` skill and CDMW `0.12.0-alpha.8` read-only on both the base `0008/0.pamt` and DLC `dlc/dlc_01/0008/0.pamt` archives. Never use `dmm_parser`. Game installation, DMM, saves and sibling mod projects are outside design's remit. Follow the clean-room rules. [Maintainer clarification](https://github.com/alkimiya-works/celestial-path/issues/10#issuecomment-7646498877) · [Contributor guide](../AGENTS.md)
- **Content references** use vanilla internal names for characters, items, stats, regions and fields. Numeric row keys shift between patches. Engine resolves the names against both table sets. [Resolver reference](../analysis/resolve_keys.py)
- **New mechanics** need a player-visible reason. If the contract lacks the capability, describe the need in an issue with both `engine` and `capability-request` labels. Cite a dated live report before describing an interaction as verified. Give chronicles original names and ground them in Crimson Desert's places and people.

## Atlas progression review

- [Player flow and admission](ATLAS.md) · [Atlas v5](data/atlas.json) · [one star chart](ATLAS_MAP.md) · [preview sketch](atlas-map.svg)
- [Local profile and recovery](profile-schema.md) · [ticket supply](ATLAS_SUPPLY.md) · [offline checks](ATLAS.md#reproduce-offline)

Seven stars and eight links share a single chart. The 320-slot drafts yield 48 held choices. Both free starts miss the proposed retreat screen. Check [recovery after depletion](ATLAS_SUPPLY.md#offline-coverage) and the [maintainer plan](ATLAS.md#maintainer-handoff) before testing rates. Live approvals remain empty.

## Issue flow

Work through the [ordered backlog](STATUS.md) one issue per PR. Start from the latest `origin/dev`, target `dev` and use the organization template and rebase merge. Write repository artifacts in English and communicate with the maintainer in Korean. Use a Conventional Commit with the `design` scope and keep issue numbers in the PR body. [Contribution policy](https://github.com/alkimiya-works/.github/blob/main/CONTRIBUTING.md) · [PR template](https://github.com/alkimiya-works/.github/blob/main/pull_request_template.md)
