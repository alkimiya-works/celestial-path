# Reward checker inputs

These are offline review inputs. The checkers print **CHECKOUT** for each draft found under `design/data` and **FIXTURE pr32** for each absent upstream file. The local reward table is always required. Any supplied file must parse strictly and match the reviewed interface. Incompatible data needs explicit review. The checks never fetch a revision or access an archive.

| Local evidence | Source and purpose |
| --- | --- |
| [Objectives](objectives.json) | [#28 v4](https://github.com/alkimiya-works/celestial-path/blob/9988277d6ee510a8ab6ea6c23e29dfdf5b6d8bef/design/data/objectives.json) without the derived plans. The route hash includes HUD text and group rules. Recompute both hashes, the seed 17 effect draw, slot roles and proof sets. Compare the full plans when supplied. |
| [Tiers](tiers.json) and [modifiers](modifiers.json) | [#31 v3](https://github.com/alkimiya-works/celestial-path/tree/3aaf075e879865d4170570fe2c74aadd1d57bcf7/design/data). Shared setup, contact rules and terminal are identical to objectives and stored only there. The modifier grid supplies both legal and excluded choices. |
| [Progression](progression.json) | [#46 v2](https://github.com/alkimiya-works/celestial-path/blob/37bb8f7dcf655d2b1e14f8c9b892157917b3cae5/design/data/progression.json). Compare status, targets, tabs, economy and the shared site, pickup and detour inputs. Build internals and the scripted journey are outside the reward interface. A and B use its thresholds. C is an [experimental comparison](https://github.com/alkimiya-works/celestial-path/blob/37bb8f7dcf655d2b1e14f8c9b892157917b3cae5/design/PROGRESSION_TESTS.md#when-does-quitting-pay). |
| [Historical grant control](historical_grant.json) | Only the two `grant_fixtures` from [rewards v3](https://github.com/alkimiya-works/celestial-path/blob/12d675586ef77a3411da4d810b4f6faf2ed0f300/design/data/rewards.json). This is never a player offer, an admission ticket or evidence of a safe grant. |

[Run the checks](../../../../design/REWARDS.md#reproduce). #34 layouts and #45 saved offers require separate joint review. Neither feeds this checker.
