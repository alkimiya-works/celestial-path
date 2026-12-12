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
| [Atlas progression](ATLAS.md) · [chart](data/atlas.json) | Compare seven sites, 14 full schedules and 28 held schedule and reward pairs. Find the upgrade, the odds and why a page is unavailable. |
| [External profile](profile-schema.md) · [offline check](../analysis/design/check_atlas.py) | Revalidate the same preview on load and entry. Follow a quick win, a pending receipt and recovery. Test base and DLC fixtures. |
| [Atlas supply study v1](ATLAS_SUPPLY.md) · [probabilities](../analysis/design/check_supply.py) · [ten starts](../analysis/design/check_supply_loop.py) | Compare basic replay, replacement, independent promotion and recovery under the ordinary objective ending. The boss-bound chart and profile above are historical inputs. No issuance rule has been chosen. |

The [Atlas draft](ATLAS.md#planning-contract) uses pending [objectives v2](https://github.com/alkimiya-works/celestial-path/blob/6eabc27280bb4dcf14d84da3d5fba3cb8009ee60/design/OBJECTIVES.md), [tiers and modifiers v2](https://github.com/alkimiya-works/celestial-path/blob/a249d5ce7d1e8aaf6b775e04354ae6a02f2a4228/design/TIERS.md), [rewards v3](https://github.com/alkimiya-works/celestial-path/blob/12d675586ef77a3411da4d810b4f6faf2ed0f300/design/REWARDS.md) and [sites v2](https://github.com/alkimiya-works/celestial-path/blob/db193044f794e2545f852768b34a4a1ce6d94cf2/design/TILESETS.md). Every live pairing is held. How a player obtains a new chronicle remains open. Each JSON draft carries a `schema_version`. The engine team uses these drafts to build a run definition and gives design feedback on the format. [Run definitions](https://github.com/alkimiya-works/celestial-path/issues/17)

## Responsibilities and evidence

- **Design** owns the `design` issues, writes in `design/` and places new read-only table research scripts in `analysis/design/` only. Update [Status](STATUS.md) at each session end. Send proposed changes to engine-owned files through a PR description or issue.
- **Engine** maintains [the contract](ENGINE_CONTRACT.md) after this baseline, owns the runtime, other analysis, patch data and root planning, research and status files. Design supplies live test plans. Only the maintainer runs the game and records the outcome.
- **Table access** is the owner's narrow exception for design research. Use the `cd-moding` skill and CDMW `0.12.0-alpha.8` read-only on both the base `0008/0.pamt` and DLC `dlc/dlc_01/0008/0.pamt` archives. Never use `dmm_parser`. Game installation, DMM, saves and sibling mod projects are outside design's remit. Follow the clean-room rules. [Maintainer clarification](https://github.com/alkimiya-works/celestial-path/issues/10#issuecomment-7646498877) · [Contributor guide](../AGENTS.md)
- **Content references** use vanilla internal names for characters, items, stats, regions and fields. Numeric row keys shift between patches. Engine resolves the names against both table sets. [Resolver reference](../analysis/resolve_keys.py)
- **New mechanics** need a player-visible reason. If the contract lacks the capability, describe the need in an issue with both `engine` and `capability-request` labels. Cite a dated live report before describing an interaction as verified. Give chronicles original names and ground them in Crimson Desert's places and people.

## Issue flow

Work through the [ordered backlog](STATUS.md) one issue per PR. Start from the latest `origin/dev`, target `dev` and use the organization template and rebase merge. Write repository artifacts in English and communicate with the maintainer in Korean. Use a Conventional Commit with the `design` scope and keep issue numbers in the PR body. [Contribution policy](https://github.com/alkimiya-works/.github/blob/main/CONTRIBUTING.md) · [PR template](https://github.com/alkimiya-works/.github/blob/main/pull_request_template.md)
