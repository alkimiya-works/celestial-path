# Design status

**Reward update 2026-12-13.** The [bootstrap](https://github.com/alkimiya-works/celestial-path/pull/25) landed on `dev`. For #11, design checked eight [boss candidates](BOSS_CANDIDATES.md) by exact name against both 2.06.1 character and knowledge archives. Six occur in both copies and two occur only in the DLC. All eight await the maintainer's [off-arena playtest](BOSS_PLAYTEST.md). The [data draft](data/bosses.json) records provisional tiers and the intended response for each.

## Next steps

This branch tracks reward design. The boss survey concerns a separate mission. Ordinary runs have zero boss requests.

**Reward review · 2026-12-13.** [Reward proposal](REWARDS.md) for [#15](https://github.com/alkimiya-works/celestial-path/issues/15) uses rewards v4 `overlap.2` with objective v5 and tier and modifier v4. All 28 logical offers remain held across 24 site/route/layout combinations and 48 layout editions. The [offline comparison](REWARD_LOOP.md) uses progression v2 for historical budget comparisons only. Keep ordinary loot and confirmed combat earnings on failure. Award the bonus only on sealing. Test smaller early credits against cheap exits and genuine losses before setting a rate.

Revalidate the whole preview for #34 and #45, including both hashes, exact geometry, draw and revision. Recalculate #46 on the new schedules. Preserve existing history. CHII still needs to review site, route, geometry and build together. Require live evidence for overlap, aid, actual contacts and timing, independent profile recovery and at most one eligible item request. Delivery mode, receipts after an unsaved exit, item access, charge and equipment safety remain open. The [maintainer plan](REWARDS.md#first-test-for-the-maintainer) starts with grants independently off and Boss=0. Eight packs of 40 are the test profile. Ten are stress only. Measure at least 300 active seconds as a design target, record contacts separately and honour faster wins. No archive rescan or live test in this revision.

| Order | Design issue | Handoff |
| --- | --- | --- |
| 1 | [#11 Boss candidates](https://github.com/alkimiya-works/celestial-path/issues/11) | Offline shortlist ready. Engine supplies [#18](https://github.com/alkimiya-works/celestial-path/issues/18) and checks native type separately. The maintainer compares each encounter with the bandit control and records a pass, hold or rejection. |
| 2 | [#13 Objectives](https://github.com/alkimiya-works/celestial-path/issues/13) | Define progress, credit, clear and failure for Purge, Hunt and Twisted Chronicle. Hand credit rules to engine. |
| 3 | [#12 Tiers and modifiers](https://github.com/alkimiya-works/celestial-path/issues/12) | Map tiers 1–5 and modifier ranges to verified stats and spawn density. Flag capabilities that need tests. |
| 4 | [#15 Rewards](https://github.com/alkimiya-works/celestial-path/issues/15) | Give engine vanilla stackable candidates and quantities first. Use grant validation and vanilla economy comparisons to finalize the pool. |
| 5 | [#14 Tilesets](https://github.com/alkimiya-works/celestial-path/issues/14) | Propose 5–8 sites with entry sources and a route for checking gates, pack movement and return at each site. |
| 6 | [#16 Atlas progression](https://github.com/alkimiya-works/celestial-path/issues/16) | Define unlocks, chronicle rolls and a minimal versioned profile for persistence. |

## Open questions

| Question | Owner and evidence needed |
| --- | --- |
| Which bosses retain a readable threat, and how dense can a pack be? | Engine checks the independent native type and all applied actors in [#18](https://github.com/alkimiya-works/celestial-path/issues/18). The maintainer compares cues and counterplay, checks the boss bar, plays through phases and verifies cleanup on kill and living abort. The separate pool benchmark remains open (CP-Q17, CP-Q6). |
| What earns objective credit? What happens on player death? | Count an active designated death once even on a fall, with player kills tracked separately. Hold missing slots and reject retired generations. Engine implements it in [#21](https://github.com/alkimiya-works/celestial-path/issues/21). Retry rules need maintainer death and return tests in both fields through [#22](https://github.com/alkimiya-works/celestial-path/issues/22). |
| Which stack can the player keep after completion? | Design supplies names and counts in #15. Engine validates a grant path in [#19](https://github.com/alkimiya-works/celestial-path/issues/19). The maintainer checks the stack after save, reload, uninstall and reload before the pool is finalized (CP-Q16). |
| Which sites can players finish, and how do they reach the Atlas? | For #14 the maintainer walks each candidate, checks gate state, spawns a pack and returns (CP-Q9). Engine and maintainer verify the post-Umbra gate and both hub entrances in [#23](https://github.com/alkimiya-works/celestial-path/issues/23). |
| What does a clear unlock, and what survives a restart? | Design owes an example progression and roll in #16. Engine tests round-trip persistence and recovery against that schema in [#20](https://github.com/alkimiya-works/celestial-path/issues/20). Unlock costs and reward economics remain open. |

**Separate follow-up risk.** A required target might never spawn, disappear without a death event or remain alive beyond a gate while the player stays in bounds. PoC 2 observed a self-death and zero spawn failures. Design owns a scenario matrix including a reachable control for the maintainer to test. Recovery, credit, attempts and payout in those cases remain open. [#24 Missing or unreachable targets](https://github.com/alkimiya-works/celestial-path/issues/24) · [PoC 2 observations](../reports/poc2-live-verification-2026-12-12.md)
