# Design status

**Last updated 2026-12-13.** The [bootstrap](https://github.com/alkimiya-works/celestial-path/pull/25) and [boss survey](https://github.com/alkimiya-works/celestial-path/pull/26) landed on `dev`. For #11, design checked eight [boss candidates](BOSS_CANDIDATES.md) by exact name against both 2.06.1 character and knowledge archives. Six occur in both copies and two occur only in the DLC. All eight await the maintainer's [off-arena playtest](BOSS_PLAYTEST.md). The [data draft](data/bosses.json) records provisional tiers and the intended response for each.

**Current focus · [#13](https://github.com/alkimiya-works/celestial-path/issues/13) / [PR #28](https://github.com/alkimiya-works/celestial-path/pull/28).** [Objective draft v3](data/objectives.json) follows the [ordinary terminal rule](https://github.com/alkimiya-works/celestial-path/issues/40). The last objective and confirmed departures settle once with zero boss requests. [#41](https://github.com/alkimiya-works/celestial-path/issues/41) owns separate optional missions. The [confirmed-death rule](OBJECTIVES.md#death-credit) and the [length decision](https://github.com/alkimiya-works/celestial-path/issues/13#issuecomment-7651095768) still apply.

All six schedules and every [marked group](OBJECTIVES.md#reading-the-ink) remain **withheld**. The [offline checker](../analysis/design/check_objectives.py) replays formation controls and unsupported actor-effect hypotheses separately. With two pre-contact losses and 40% shorter combat, primary schedules project 236 engaged in 276.12 seconds. The alternates project 258 / 260 / 258 in 301.86 / 304.20 / 301.86 seconds. Another 5% reduction puts **all six** below 300 seconds. Honor earned clears and test sustained capacity, readable counters and unique contacts under the [maintainer plan](OBJECTIVES.md#maintainer-playtest).

## Next steps

Re-pin the [v3 route identities](OBJECTIVES.md#handoff-across-iv) in the three downstream designs in order, then rebuild #16 previews. Withhold stale v2 cards and preserve history.

| Order | Design issue | Handoff |
| --- | --- | --- |
| 1 | [#11 Boss candidates](https://github.com/alkimiya-works/celestial-path/issues/11) | Offline shortlist ready. Engine supplies [#18](https://github.com/alkimiya-works/celestial-path/issues/18) and checks native type separately. The maintainer compares each encounter with the bandit control and records a pass, hold or rejection. |
| 2 | [#13 Objectives](https://github.com/alkimiya-works/celestial-path/issues/13) | [Acceptance cases](OBJECTIVES.md#engine-acceptance-cases) cover #17, #21, #22, #24, #29, #36, #37 and #40. Keep the original twelve as a control only. |
| 3 | [#12 Tiers and modifiers](https://github.com/alkimiya-works/celestial-path/issues/12) | Recheck [#31](https://github.com/alkimiya-works/celestial-path/pull/31) across I–V for marked groups, layout interactions and boss-free times. |
| 4 | [#15 Rewards](https://github.com/alkimiya-works/celestial-path/issues/15) | Recompute [#32](https://github.com/alkimiya-works/celestial-path/pull/32) value per minute without a boss. Review ordinary reward sources independently. |
| 5 | [#14 Tilesets](https://github.com/alkimiya-works/celestial-path/issues/14) | Check [#34](https://github.com/alkimiya-works/celestial-path/pull/34) against successive placements while moving, shortcuts, reveal, escape and return. |
| 6 | [#16 Atlas progression](https://github.com/alkimiya-works/celestial-path/issues/16) | Compare [supply hypotheses](OBJECTIVES.md#what-brings-the-player-back), revalidate cards and keep retries separate from issuance. |

## Open questions

| Question | Owner and evidence needed |
| --- | --- |
| Which marks can CHII support? | [#40](https://github.com/alkimiya-works/celestial-path/issues/40) needs exact group binding, cues before damage, reversible effects and no ordinary boss. [#36](https://github.com/alkimiya-works/celestial-path/issues/36) revalidates eligible combinations. No fallback or approved values yet. |
| Which bosses retain a readable threat, and how dense can a pack be? | Engine checks the independent native type and all applied actors in [#18](https://github.com/alkimiya-works/celestial-path/issues/18). The maintainer compares cues and counterplay, checks the boss bar, plays through phases and verifies cleanup on kill and living abort. The separate pool benchmark remains open (CP-Q17, CP-Q6). |
| Can players identify targets and see the right survivors leave? | [#30](https://github.com/alkimiya-works/celestial-path/issues/30) screens identities before testing. Verify dagger and bola cues with #18, selective departures with [#29](https://github.com/alkimiya-works/celestial-path/issues/29) and sustained turnover in [#37](https://github.com/alkimiya-works/celestial-path/issues/37) for [#17](https://github.com/alkimiya-works/celestial-path/issues/17). |
| How does a stopped attempt affect a run? | [#21](https://github.com/alkimiya-works/celestial-path/issues/21) implements the [death rule](OBJECTIVES.md#death-credit). Retry rules need maintainer death and return tests in both fields through [#22](https://github.com/alkimiya-works/celestial-path/issues/22). |
| Which stack can the player keep after completion? | Design supplies names and counts in #15. Engine validates a grant path in [#19](https://github.com/alkimiya-works/celestial-path/issues/19). The maintainer checks the stack after save, reload, uninstall and reload before the pool is finalized (CP-Q16). |
| Which sites can players finish, and how do they reach the Atlas? | For #14 the maintainer walks each candidate, checks gate state, spawns a pack and returns (CP-Q9). Engine and maintainer verify the post-Umbra gate and both hub entrances in [#23](https://github.com/alkimiya-works/celestial-path/issues/23). |
| What does a clear unlock, and what survives a restart? | Design owes an example progression and roll in #16. Engine tests round-trip persistence and recovery against that schema in [#20](https://github.com/alkimiya-works/celestial-path/issues/20). Unlock costs and reward economics remain open. |

**Separate follow-up risk.** A required target might never spawn, disappear without a death event or remain alive beyond a gate while the player stays in bounds. PoC 2 observed a self-death and zero spawn failures. Design owns a scenario matrix including a reachable control for the maintainer to test. Recovery, credit, attempts and payout in those cases remain open. [#24 Missing or unreachable targets](https://github.com/alkimiya-works/celestial-path/issues/24) · [PoC 2 observations](../reports/poc2-live-verification-2026-12-12.md)
