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
| [Starpath rewards](REWARDS.md) · [held tables](data/rewards.json) | Compare [ordinary loot and Star Remnants](REWARDS.md#rift-sealed), [earnings after a fall](REWARDS.md#combat-earnings-and-the-sealing-bonus), [time to upgrade](REWARDS.md#time-to-an-upgrade) and [isolated controls](REWARDS.md#first-test-for-the-maintainer). |
| [Farming and crafting study](REWARD_LOOP.md) | Compare [entry and revival](REWARD_LOOP.md#entry-and-revival) with the [ten-start experiment](REWARD_LOOP.md#ten-starts-at-the-library) and weigh investment against saving for a build change. |
| [Reward research](REWARD_RESEARCH.md) | Compare extraction, gated crafts and socket review with [independent progression for a capped build](REWARD_RESEARCH.md#progression-for-a-fully-geared-player). |

For ordinary settlement use [the current reward rules](REWARDS.md#one-clear-one-request). The PoC boss sequence remains a control. The [objective](https://github.com/alkimiya-works/celestial-path/pull/28), [tier and modifier](https://github.com/alkimiya-works/celestial-path/pull/31) and [site](https://github.com/alkimiya-works/celestial-path/pull/34) drafts are under review. The Atlas issue calls for `design/data/atlas.json` and `design/profile-schema.md`. Each JSON draft carries a `schema_version`. The engine team uses these drafts to build a run definition and gives design feedback on the format. [Run definitions](https://github.com/alkimiya-works/celestial-path/issues/17)

## Responsibilities and evidence

- **Design** owns the `design` issues, writes in `design/` and places new read-only table research scripts in `analysis/design/` only. Update [Status](STATUS.md) at each session end. Send proposed changes to engine-owned files through a PR description or issue.
- **Engine** maintains [the contract](ENGINE_CONTRACT.md) after this baseline, owns the runtime, other analysis, patch data and root planning, research and status files. Design supplies live test plans. Only the maintainer runs the game and records the outcome.
- **Table access** is the owner's narrow exception for design research. Use the `cd-moding` skill and CDMW `0.12.0-alpha.8` read-only on both the base `0008/0.pamt` and DLC `dlc/dlc_01/0008/0.pamt` archives. Never use `dmm_parser`. Game installation, DMM, saves and sibling mod projects are outside design's remit. Follow the clean-room rules. [Maintainer clarification](https://github.com/alkimiya-works/celestial-path/issues/10#issuecomment-7646498877) · [Contributor guide](../AGENTS.md)
- **Content references** use vanilla internal names for characters, items, stats, regions and fields. Numeric row keys shift between patches. Engine resolves the names against both table sets. [Resolver reference](../analysis/resolve_keys.py)
- **New mechanics** need a player-visible reason. If the contract lacks the capability, describe the need in an issue with both `engine` and `capability-request` labels. Cite a dated live report before describing an interaction as verified. Give chronicles original names and ground them in Crimson Desert's places and people.

## Issue flow

Work through the [ordered backlog](STATUS.md) one issue per PR. Start from the latest `origin/dev`, target `dev` and use the organization template and rebase merge. Write repository artifacts in English and communicate with the maintainer in Korean. Use a Conventional Commit with the `design` scope and keep issue numbers in the PR body. [Contribution policy](https://github.com/alkimiya-works/.github/blob/main/CONTRIBUTING.md) · [PR template](https://github.com/alkimiya-works/.github/blob/main/pull_request_template.md)
