# Design status

**Last updated 2026-12-12.** The [bootstrap](https://github.com/alkimiya-works/celestial-path/pull/25) landed on `dev`. For #11, design checked eight [boss candidates](BOSS_CANDIDATES.md) by exact name against both 2.06.1 character and knowledge archives. Six occur in both copies and two occur only in the DLC. All eight await the maintainer's [off-arena playtest](BOSS_PLAYTEST.md). The [data draft](data/bosses.json) records provisional tiers and the intended response for each.

## Next steps

The [boss survey](https://github.com/alkimiya-works/celestial-path/pull/26) landed on `dev`. The [reward draft](REWARDS.md) uses pending [objective](https://github.com/alkimiya-works/celestial-path/pull/28) and [tier](https://github.com/alkimiya-works/celestial-path/pull/31) inputs. On 2026-12-12 the [endgame revision](REWARD_RESEARCH.md) rechecked two materials and nine gated socket pieces in both archives. All offers remain on hold. The model uses six full routes and [candidate sites](https://github.com/alkimiya-works/celestial-path/pull/34) only as examples. Chronicle acquisition remains open.

| Order | Design issue | Handoff |
| --- | --- | --- |
| 1 | [#11 Boss candidates](https://github.com/alkimiya-works/celestial-path/issues/11) | Offline shortlist ready. Engine supplies [#18](https://github.com/alkimiya-works/celestial-path/issues/18) and checks native type separately. The maintainer compares each encounter with the bandit control and records a pass, hold or rejection. |
| 2 | [#13 Objectives](https://github.com/alkimiya-works/celestial-path/issues/13) | Define progress, credit, clear and failure for Purge, Hunt and Twisted Chronicle. Hand credit rules to engine. |
| 3 | [#12 Tiers and modifiers](https://github.com/alkimiya-works/celestial-path/issues/12) | Map tiers 1–5 and modifier ranges to verified stats and spawn density. Flag capabilities that need tests. |
| 4 | [#15 Rewards](https://github.com/alkimiya-works/celestial-path/issues/15) | [One stack](data/rewards.json) after one final boss. Keep #19 controls isolated. Check components for boots and reusable scales first. Require separate equipment review for socket cards. |
| 5 | [#14 Tilesets](https://github.com/alkimiya-works/celestial-path/issues/14) | Propose 5–8 sites with entry sources and a route for checking gates, pack movement and return at each site. |
| 6 | [#16 Atlas progression](https://github.com/alkimiya-works/celestial-path/issues/16) | Define unlocks, chronicle rolls and a minimal versioned profile for persistence. |

## Open questions

| Question | Owner and evidence needed |
| --- | --- |
| Which bosses retain a readable threat, and how dense can a pack be? | Engine checks the independent native type and all applied actors in [#18](https://github.com/alkimiya-works/celestial-path/issues/18). The maintainer compares cues and counterplay, checks the boss bar, plays through phases and verifies cleanup on kill and living abort. The separate pool benchmark remains open (CP-Q17, CP-Q6). |
| What earns objective credit? What happens on player death? | Design compares the observed self-death with a player kill in #13 and specifies the counter. Engine implements it in [#21](https://github.com/alkimiya-works/celestial-path/issues/21). Retry rules need maintainer death and return tests in both fields through [#22](https://github.com/alkimiya-works/celestial-path/issues/22). |
| Which stack can the player keep after completion? | [#19](https://github.com/alkimiya-works/celestial-path/issues/19) needs [#33 evidence](https://github.com/alkimiya-works/celestial-path/issues/33) for delivery, definitive refusal and unknown outcomes. The maintainer [tests delivery](REWARDS.md#first-test-for-the-maintainer), full inventory, save, reload, uninstall and reload before adoption. Require charge and sealed-item equivalence, access checks, saved-plan invalidation (#36) and full-map sequencing (#37). |
| Which sites can players finish, and how do they reach the Atlas? | For #14 the maintainer walks each candidate, checks gate state, spawns a pack and returns (CP-Q9). Engine and maintainer verify the post-Umbra gate and both hub entrances in [#23](https://github.com/alkimiya-works/celestial-path/issues/23). |
| What does a clear unlock, and what survives a restart? | Design owes an example progression and roll in #16. Engine tests round-trip persistence and recovery against that schema in [#20](https://github.com/alkimiya-works/celestial-path/issues/20). Unlock costs and reward economics remain open. |

**Separate follow-up risk.** A required target might never spawn, disappear without a death event or remain alive beyond a gate while the player stays in bounds. PoC 2 observed a self-death and zero spawn failures. Design owns a scenario matrix including a reachable control for the maintainer to test. Recovery, credit, attempts and payout in those cases remain open. [#24 Missing or unreachable targets](https://github.com/alkimiya-works/celestial-path/issues/24) · [PoC 2 observations](../reports/poc2-live-verification-2026-12-12.md)
