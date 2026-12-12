# Design status

**Last updated 2026-12-13.** See the [current tier review](#tiers-and-modifiers) for #12.

## December 12 baseline

The [bootstrap](https://github.com/alkimiya-works/celestial-path/pull/25) landed on `dev`. For #11, design checked eight [boss candidates](BOSS_CANDIDATES.md) by exact name against both 2.06.1 character and knowledge archives. Six occur in both copies and two occur only in the DLC. All eight await the maintainer's [off-arena playtest](BOSS_PLAYTEST.md). The [data draft](data/bosses.json) records provisional tiers and the intended response for each.

### Original queue

The boss survey is ready for design review and handoff to engine. The other five design issues remain queued in the standing order.

| Order | Design issue | Handoff |
| --- | --- | --- |
| 1 | [#11 Boss candidates](https://github.com/alkimiya-works/celestial-path/issues/11) | Offline shortlist ready. Engine supplies [#18](https://github.com/alkimiya-works/celestial-path/issues/18) and checks native type separately. The maintainer compares each encounter with the bandit control and records a pass, hold or rejection. |
| 2 | [#13 Objectives](https://github.com/alkimiya-works/celestial-path/issues/13) | Define progress, credit, clear and failure for Purge, Hunt and Twisted Chronicle. Hand credit rules to engine. |
| 3 | [#12 Tiers and modifiers](https://github.com/alkimiya-works/celestial-path/issues/12) | Map tiers 1–5 and modifier ranges to verified stats and spawn density. Flag capabilities that need tests. |
| 4 | [#15 Rewards](https://github.com/alkimiya-works/celestial-path/issues/15) | Give engine vanilla stackable candidates and quantities first. Use grant validation and vanilla economy comparisons to finalize the pool. |
| 5 | [#14 Tilesets](https://github.com/alkimiya-works/celestial-path/issues/14) | Propose 5–8 sites with entry sources and a route for checking gates, pack movement and return at each site. |
| 6 | [#16 Atlas progression](https://github.com/alkimiya-works/celestial-path/issues/16) | Define unlocks, chronicle rolls and a minimal versioned profile for persistence. |

### Original open questions

| Question | Owner and evidence needed |
| --- | --- |
| Which bosses retain a readable threat, and how dense can a pack be? | Engine checks the independent native type and all applied actors in [#18](https://github.com/alkimiya-works/celestial-path/issues/18). The maintainer compares cues and counterplay, checks the boss bar, plays through phases and verifies cleanup on kill and living abort. The separate pool benchmark remains open (CP-Q17, CP-Q6). |
| What earns objective credit? What happens on player death? | Design compares the observed self-death with a player kill in #13 and specifies the counter. Engine implements it in [#21](https://github.com/alkimiya-works/celestial-path/issues/21). Retry rules need maintainer death and return tests in both fields through [#22](https://github.com/alkimiya-works/celestial-path/issues/22). |
| Which stack can the player keep after completion? | Design supplies names and counts in #15. Engine validates a grant path in [#19](https://github.com/alkimiya-works/celestial-path/issues/19). The maintainer checks the stack after save, reload, uninstall and reload before the pool is finalized (CP-Q16). |
| Which sites can players finish, and how do they reach the Atlas? | For #14 the maintainer walks each candidate, checks gate state, spawns a pack and returns (CP-Q9). Engine and maintainer verify the post-Umbra gate and both hub entrances in [#23](https://github.com/alkimiya-works/celestial-path/issues/23). |
| What does a clear unlock, and what survives a restart? | Design owes an example progression and roll in #16. Engine tests round-trip persistence and recovery against that schema in [#20](https://github.com/alkimiya-works/celestial-path/issues/20). Unlock costs and reward economics remain open. |

**Separate follow-up risk.** A required target might never spawn, disappear without a death event or remain alive beyond a gate while the player stays in bounds. PoC 2 observed a self-death and zero spawn failures. Design owns a scenario matrix including a reachable control for the maintainer to test. Recovery, credit, attempts and payout in those cases remain open. [#24 Missing or unreachable targets](https://github.com/alkimiya-works/celestial-path/issues/24) · [PoC 2 observations](../reports/poc2-live-verification-2026-12-12.md)

## Tiers and modifiers

**[Issue #12](https://github.com/alkimiya-works/celestial-path/issues/12) · [PR #31](https://github.com/alkimiya-works/celestial-path/pull/31) · 2026-12-13.** This entry supersedes row 3 of the original queue. [Five tiers](TIERS.md#five-choices) use the six [objective v5](https://github.com/alkimiya-works/celestial-path/blob/4ff4631426b5c0d7a7c5ef054f14ee65c076f1a6/design/OBJECTIVES.md) routes, 320 original primaries in eight full packs, up to 20 earlier occupants including queued replacements and zero ordinary boss requests. The 400 control is stress only.

- **Offline.** The [v4 tier draft](data/tiers.json), [modifier pool](data/modifiers.json) and [checker](../analysis/design/check_tiers.py) cover [eight standard and four higher proposals](TIERS.md#risk-by-pair). All twelve have conflicts across adjacent packs at fixed pose. At IV 14/9 a single survivor can be 0.0114 m from the next landing. Every layout stays held.
- **Open for CHII.** Can every request, replacement and revival use safe ground with a clear exit? Can the engine maintain up to 60 live primaries, track all dependents, enforce the proposed [elapsed deadlines](TIERS.md#admission-and-clocks) through required cleanup and suppress payouts independently of the boss? No live result is claimed for 0.4.0-dev.7. Production limits, aid, effects and #19 delivery remain open.
- **Next.** Apply the [exact pairs and both v5 hashes](TIERS.md#handoff) to reward, site and Atlas previews. Keep tickets, points, Star Remnants and progression in the external profile only. The maintainer owns the [tier comparisons](TIERS.md#maintainer-playtest) and [footage review](TIERS.md#import-observations). Check the 300 active second target and measure contacts independently without a 300-enemy ceiling. Honour fast victories.
