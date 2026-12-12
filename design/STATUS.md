# Design status

## Objectives · 2026-12-13

**[Issue #13](https://github.com/alkimiya-works/celestial-path/issues/13) · [PR #28](https://github.com/alkimiya-works/celestial-path/pull/28) · design review only.** [Draft v5](data/objectives.json) applies the [13 December profile](DENSITY.md) to [six proposed schedules](OBJECTIVES.md#six-test-routes). Each has 320 original slots in eight full packs. Each new pack can overlap 20 earlier occupants, including queued replacements. The 400-slot stress control stays separate. Preserve the [confirmed-death rule](OBJECTIVES.md#death-credit-and-overlap), zero ordinary bosses and one seal only after every obligation and dependent is resolved.

- **Verified offline** with the [objective checker](../analysis/design/check_objectives.py) and [density reference](../analysis/design/check_density_reference.py). The tests compare gates, all six pairs of hashes, minimum-death paths, pact choices, [guard and withdrawal races](OBJECTIVES.md#stranded-targets), revival and final proof. Seed 17 retains both [matched examples](OBJECTIVES.md#matched-build-trials) for the [#46 v2 comparison builds](https://github.com/alkimiya-works/celestial-path/pull/46). This checks the input to objectives only.
- **Held** pending live evidence. The historical peak of 26 cannot approve a 60-primary load. All six routes lack measured active play and contacts. Keep the target of at least 300 active seconds and honour fast clears. No contact ceiling. [#19](https://github.com/alkimiya-works/celestial-path/issues/19) leaves delivery open. Effects, entry, safe recovery, identity and settlement still require proof.
- **Next** for design is the [v5 handoff](OBJECTIVES.md#handoff-across-iv) to #31, #32, #34, #45 and #46. Reject mixed revisions. For the maintainer, follow the [staged plan](OBJECTIVES.md#maintainer-playtest) with payouts disabled separately from the boss. Can players distinguish earlier targets after direction reuse? Can the engine cancel a spared replacement and account for every dependent? Decide aid limits, safe distance and simultaneous outcomes after testing.

## Historical queue · 2026-12-12

The [bootstrap](https://github.com/alkimiya-works/celestial-path/pull/25) landed on `dev`. For #11, design checked eight [boss candidates](BOSS_CANDIDATES.md) by exact name against both 2.06.1 character and knowledge archives. Six occur in both copies and two occur only in the DLC. All eight await the maintainer's [off-arena playtest](BOSS_PLAYTEST.md). The [data draft](data/bosses.json) records provisional tiers and the intended response for each.

### Next steps

The boss survey is ready for design review and handoff to engine. The other five design issues remain queued in the standing order.

| Order | Design issue | Handoff |
| --- | --- | --- |
| 1 | [#11 Boss candidates](https://github.com/alkimiya-works/celestial-path/issues/11) | Offline shortlist ready. Engine supplies [#18](https://github.com/alkimiya-works/celestial-path/issues/18) and checks native type separately. The maintainer compares each encounter with the bandit control and records a pass, hold or rejection. |
| 2 | [#13 Objectives](https://github.com/alkimiya-works/celestial-path/issues/13) | Define progress, credit, clear and failure for Purge, Hunt and Twisted Chronicle. Hand credit rules to engine. |
| 3 | [#12 Tiers and modifiers](https://github.com/alkimiya-works/celestial-path/issues/12) | Map tiers 1–5 and modifier ranges to verified stats and spawn density. Flag capabilities that need tests. |
| 4 | [#15 Rewards](https://github.com/alkimiya-works/celestial-path/issues/15) | Give engine vanilla stackable candidates and quantities first. Use grant validation and vanilla economy comparisons to finalize the pool. |
| 5 | [#14 Tilesets](https://github.com/alkimiya-works/celestial-path/issues/14) | Propose 5–8 sites with entry sources and a route for checking gates, pack movement and return at each site. |
| 6 | [#16 Atlas progression](https://github.com/alkimiya-works/celestial-path/issues/16) | Define unlocks, chronicle rolls and a minimal versioned profile for persistence. |

### Open questions

| Question | Owner and evidence needed |
| --- | --- |
| Which bosses retain a readable threat, and how dense can a pack be? | Engine checks the independent native type and all applied actors in [#18](https://github.com/alkimiya-works/celestial-path/issues/18). The maintainer compares cues and counterplay, checks the boss bar, plays through phases and verifies cleanup on kill and living abort. The separate pool benchmark remains open (CP-Q17, CP-Q6). |
| What earns objective credit? What happens on player death? | Design compares the observed self-death with a player kill in #13 and specifies the counter. Engine implements it in [#21](https://github.com/alkimiya-works/celestial-path/issues/21). Retry rules need maintainer death and return tests in both fields through [#22](https://github.com/alkimiya-works/celestial-path/issues/22). |
| Which stack can the player keep after completion? | Design supplies names and counts in #15. Engine validates a grant path in [#19](https://github.com/alkimiya-works/celestial-path/issues/19). The maintainer checks the stack after save, reload, uninstall and reload before the pool is finalized (CP-Q16). |
| Which sites can players finish, and how do they reach the Atlas? | For #14 the maintainer walks each candidate, checks gate state, spawns a pack and returns (CP-Q9). Engine and maintainer verify the post-Umbra gate and both hub entrances in [#23](https://github.com/alkimiya-works/celestial-path/issues/23). |
| What does a clear unlock, and what survives a restart? | Design owes an example progression and roll in #16. Engine tests round-trip persistence and recovery against that schema in [#20](https://github.com/alkimiya-works/celestial-path/issues/20). Unlock costs and reward economics remain open. |

**Separate follow-up risk.** A required target might never spawn, disappear without a death event or remain alive beyond a gate while the player stays in bounds. PoC 2 observed a self-death and zero spawn failures. Design owns a scenario matrix including a reachable control for the maintainer to test. Recovery, credit, attempts and payout in those cases remain open. [#24 Missing or unreachable targets](https://github.com/alkimiya-works/celestial-path/issues/24) · [PoC 2 observations](../reports/poc2-live-verification-2026-12-12.md)
