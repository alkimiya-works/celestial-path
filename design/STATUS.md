# Design status

**Last updated 2026-12-12.** The [bootstrap](https://github.com/alkimiya-works/celestial-path/pull/25) landed on `dev`. For #11, design checked eight [boss candidates](BOSS_CANDIDATES.md) by exact name against both 2.06.1 character and knowledge archives. Six occur in both copies and two occur only in the DLC. All eight await the maintainer's [off-arena playtest](BOSS_PLAYTEST.md). The [data draft](data/bosses.json) records provisional tiers and the intended response for each.

## Next steps

**2026-12-12 · Map pool.** The [boss survey](https://github.com/alkimiya-works/celestial-path/pull/26) landed. [Objectives](https://github.com/alkimiya-works/celestial-path/pull/28), [tiers](https://github.com/alkimiya-works/celestial-path/pull/31) and [rewards](https://github.com/alkimiya-works/celestial-path/pull/32) are review inputs for the [seven proposed sites](TILESETS.md). Design checked five gate destinations, one teleport and one faction spawn offline. The [v2 screen](TILESETS.md#full-routes) covers 14 ordered trials across 371 successive fights. Every normal schedule misses 300 active seconds under combined stress. Alternates clear that model by only 1.86–4.20 seconds. All sites and both reward editions remain withheld. Begin with empty Desolate Stone Altar and Stonemire walks once safe entry and return diagnostics are available.

| Order | Design issue | Handoff |
| --- | --- | --- |
| 1 | [#11 Boss candidates](https://github.com/alkimiya-works/celestial-path/issues/11) | Offline shortlist ready. Engine supplies [#18](https://github.com/alkimiya-works/celestial-path/issues/18) and checks native type separately. The maintainer compares each encounter with the bandit control and records a pass, hold or rejection. |
| 2 | [#13 Objectives](https://github.com/alkimiya-works/celestial-path/issues/13) | Define progress, credit, clear and failure for Purge, Hunt and Twisted Chronicle. Hand credit rules to engine. |
| 3 | [#12 Tiers and modifiers](https://github.com/alkimiya-works/celestial-path/issues/12) | Map tiers 1–5 and modifier ranges to verified stats and spawn density. Flag capabilities that need tests. |
| 4 | [#15 Rewards](https://github.com/alkimiya-works/celestial-path/issues/15) | Give engine vanilla stackable candidates and quantities first. Use grant validation and vanilla economy comparisons to finalize the pool. |
| 5 | [#14 Tilesets](https://github.com/alkimiya-works/celestial-path/issues/14) | [Draft](data/tilesets.json) and [per-site tests](TILESETS.md#field-cards) ready. Measure off-center transitions, actual contacts, active seconds, fatigue, boss exits, fall shortcuts and safe returns for each variant and content state. |
| 6 | [#16 Atlas progression](https://github.com/alkimiya-works/celestial-path/issues/16) | Define unlocks, chronicle rolls and a minimal versioned profile for persistence. |

## Open questions

| Question | Owner and evidence needed |
| --- | --- |
| Which bosses retain a readable threat, and how dense can a pack be? | Engine checks the independent native type and all applied actors in [#18](https://github.com/alkimiya-works/celestial-path/issues/18). The maintainer compares cues and counterplay, checks the boss bar, plays through phases and verifies cleanup on kill and living abort. The separate pool benchmark remains open (CP-Q17, CP-Q6). |
| What earns objective credit? What happens on player death? | Design compares the observed self-death with a player kill in #13 and specifies the counter. Engine implements it in [#21](https://github.com/alkimiya-works/celestial-path/issues/21). Retry rules need maintainer death and return tests in both fields through [#22](https://github.com/alkimiya-works/celestial-path/issues/22). |
| Which stack can the player keep after completion? | Design supplies names and counts in #15. Engine validates a grant path in [#19](https://github.com/alkimiya-works/celestial-path/issues/19). The maintainer checks the stack after save, reload, uninstall and reload before the pool is finalized (CP-Q16). |
| Which sites can players finish, and how do they reach the Atlas? | Confirm a player landing and region at Sunrise, phase independence at Red Mountain and continuous ground at both Abyss gates. Follow the [maintainer protocol](TILESETS.md#maintainer-protocol) for CP-Q9. Engine and maintainer verify the post-Umbra gate and both hub entrances in [#23](https://github.com/alkimiya-works/celestial-path/issues/23). |
| Can the next pack still fit after a turn? | [#37](https://github.com/alkimiya-works/celestial-path/issues/37) needs to demonstrate safe placement through paced requests, including a late sprint or overlapping groups after rotation. See the [displaced starts](TILESETS.md#layout-screen). |
| Which map previews remain available? | Both Tier II material trials depend on Electrical Component. Check withdrawal and reward holds separately in [#35](https://github.com/alkimiya-works/celestial-path/issues/35). Keep [site and reward proof](TILESETS.md#availability-and-rewards) separate on each variant. |
| What does a clear unlock, and what survives a restart? | Design owes an example progression and roll in #16. Engine tests round-trip persistence and recovery against that schema in [#20](https://github.com/alkimiya-works/celestial-path/issues/20). Unlock costs and reward economics remain open. |

**Separate follow-up risk.** A required target might never spawn, disappear without a death event or remain alive beyond a gate while the player stays in bounds. PoC 2 observed a self-death and zero spawn failures. Design owns a scenario matrix including a reachable control for the maintainer to test. Recovery, credit, attempts and payout in those cases remain open. [#24 Missing or unreachable targets](https://github.com/alkimiya-works/celestial-path/issues/24) · [PoC 2 observations](../reports/poc2-live-verification-2026-12-12.md)
