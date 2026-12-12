# Design status

**Last updated 2026-12-12.** The [bootstrap](https://github.com/alkimiya-works/celestial-path/pull/25) and [boss survey](https://github.com/alkimiya-works/celestial-path/pull/26) landed on `dev`. For #11, design checked eight [boss candidates](BOSS_CANDIDATES.md) by exact name against both 2.06.1 character and knowledge archives. Six occur in both copies and two occur only in the DLC. All eight await the maintainer's [off-arena playtest](BOSS_PLAYTEST.md). The [data draft](data/bosses.json) records provisional tiers and the intended response for each.

For #13, [three full routes](OBJECTIVES.md) and [schema v2](data/objectives.json) follow the [owner's length decision](https://github.com/alkimiya-works/celestial-path/issues/13#issuecomment-7651095768). The [confirmed-death rule](OBJECTIVES.md#death-credit) still applies. The [checker](../analysis/design/check_objectives.py) reproduces the normal routes' misses. With 40% shorter packs, two deaths before contact and an immediate boss fall, they project 276.12 seconds. The separate [alternate schedules](OBJECTIVES.md#alternate-schedules) project 301.86, 304.20 and 301.86 seconds. Normal inputs for #31 and #32 remain unchanged. All six schedules await [maintainer checks](OBJECTIVES.md#maintainer-playtest) of actual contacts, active play, choices and sustained capacity.

## Next steps

Recheck the three pending downstream designs in order against the [full-route inputs](OBJECTIVES.md#handoff-across-iv), then take the revised previews into #16.

| Order | Design issue | Handoff |
| --- | --- | --- |
| 1 | [#11 Boss candidates](https://github.com/alkimiya-works/celestial-path/issues/11) | Offline shortlist ready. Engine supplies [#18](https://github.com/alkimiya-works/celestial-path/issues/18) and checks native type separately. The maintainer compares each encounter with the bandit control and records a pass, hold or rejection. |
| 2 | [#13 Objectives](https://github.com/alkimiya-works/celestial-path/issues/13) | [Acceptance cases](OBJECTIVES.md#engine-acceptance-cases) cover #17, #21, #22, #29 and #37. Keep the original twelve as a control only. |
| 3 | [#12 Tiers and modifiers](https://github.com/alkimiya-works/celestial-path/issues/12) | Recheck [#31](https://github.com/alkimiya-works/celestial-path/pull/31) across I–V for varied pack shapes and full-route times. |
| 4 | [#15 Rewards](https://github.com/alkimiya-works/celestial-path/issues/15) | Recompute [#32](https://github.com/alkimiya-works/celestial-path/pull/32) value per minute. Keep automatic grant tests separate. |
| 5 | [#14 Tilesets](https://github.com/alkimiya-works/celestial-path/issues/14) | Check [#34](https://github.com/alkimiya-works/celestial-path/pull/34) against successive placements while moving, shortcuts, boss room and return. |
| 6 | [#16 Atlas progression](https://github.com/alkimiya-works/celestial-path/issues/16) | Define unlocks, chronicle rolls and a minimal versioned profile for persistence. |

## Open questions

| Question | Owner and evidence needed |
| --- | --- |
| Which bosses retain a readable threat, and how dense can a pack be? | Engine checks the independent native type and all applied actors in [#18](https://github.com/alkimiya-works/celestial-path/issues/18). The maintainer compares cues and counterplay, checks the boss bar, plays through phases and verifies cleanup on kill and living abort. The separate pool benchmark remains open (CP-Q17, CP-Q6). |
| Can players identify targets and see the right survivors leave? | [#30](https://github.com/alkimiya-works/celestial-path/issues/30) screens identities before testing. Verify dagger and bola cues with #18, selective departures with [#29](https://github.com/alkimiya-works/celestial-path/issues/29) and sustained turnover in [#37](https://github.com/alkimiya-works/celestial-path/issues/37) for [#17](https://github.com/alkimiya-works/celestial-path/issues/17). |
| How does a stopped attempt affect a run? | [#21](https://github.com/alkimiya-works/celestial-path/issues/21) implements the [death rule](OBJECTIVES.md#death-credit). Retry rules need maintainer death and return tests in both fields through [#22](https://github.com/alkimiya-works/celestial-path/issues/22). |
| Which stack can the player keep after completion? | Design supplies names and counts in #15. Engine validates a grant path in [#19](https://github.com/alkimiya-works/celestial-path/issues/19). The maintainer checks the stack after save, reload, uninstall and reload before the pool is finalized (CP-Q16). |
| Which sites can players finish, and how do they reach the Atlas? | For #14 the maintainer walks each candidate, checks gate state, spawns a pack and returns (CP-Q9). Engine and maintainer verify the post-Umbra gate and both hub entrances in [#23](https://github.com/alkimiya-works/celestial-path/issues/23). |
| What does a clear unlock, and what survives a restart? | Design owes an example progression and roll in #16. Engine tests round-trip persistence and recovery against that schema in [#20](https://github.com/alkimiya-works/celestial-path/issues/20). Unlock costs and reward economics remain open. |

**Separate follow-up risk.** A required target might never spawn, disappear without a death event or remain alive beyond a gate while the player stays in bounds. PoC 2 observed a self-death and zero spawn failures. Design owns a scenario matrix including a reachable control for the maintainer to test. Recovery, credit, attempts and payout in those cases remain open. [#24 Missing or unreachable targets](https://github.com/alkimiya-works/celestial-path/issues/24) · [PoC 2 observations](../reports/poc2-live-verification-2026-12-12.md)
