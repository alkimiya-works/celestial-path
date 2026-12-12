# Design status

**Last updated 2026-12-13.** See the [tileset review](#map-sites--2026-12-13) for the current site holds. The [bootstrap](https://github.com/alkimiya-works/celestial-path/pull/25) landed on `dev`. For #11, design checked eight [boss candidates](BOSS_CANDIDATES.md) by exact name against both 2.06.1 character and knowledge archives. Six occur in both copies and two occur only in the DLC. All eight await the maintainer's [off-arena playtest](BOSS_PLAYTEST.md). The [data draft](data/bosses.json) records provisional tiers and the intended response for each.

## Next steps

The table preserves the design brief order. Later proposals are under separate review.

| Order | Design issue | Handoff |
| --- | --- | --- |
| 1 | [#11 Boss candidates](https://github.com/alkimiya-works/celestial-path/issues/11) | Offline shortlist ready. Engine supplies [#18](https://github.com/alkimiya-works/celestial-path/issues/18) and checks native type separately. The maintainer compares each encounter with the bandit control and records a pass, hold or rejection. |
| 2 | [#13 Objectives](https://github.com/alkimiya-works/celestial-path/issues/13) | Define progress, credit, clear and failure for Purge, Hunt and Twisted Chronicle. Hand credit rules to engine. |
| 3 | [#12 Tiers and modifiers](https://github.com/alkimiya-works/celestial-path/issues/12) | Map tiers 1–5 and modifier ranges to verified stats and spawn density. Flag capabilities that need tests. |
| 4 | [#15 Rewards](https://github.com/alkimiya-works/celestial-path/issues/15) | Give engine vanilla stackable candidates and quantities first. Use grant validation and vanilla economy comparisons to finalize the pool. |
| 5 | [#14 Tilesets](https://github.com/alkimiya-works/celestial-path/issues/14) | Review [seven held proposals](TILESETS.md) and measure both Tier I openings before admitting any route. |
| 6 | [#16 Atlas progression](https://github.com/alkimiya-works/celestial-path/issues/16) | Define unlocks, chronicle rolls and a minimal versioned profile for persistence. |

## Map sites · 2026-12-13

[Issue #14](https://github.com/alkimiya-works/celestial-path/issues/14) · [PR #34](https://github.com/alkimiya-works/celestial-path/pull/34) · [Tilesets v4](data/tilesets.json) holds all seven arrivals. The [offline survey](TILESETS.md#reproduce) uses objective v5, tier and modifier v4 and reward v4 `overlap.2`. All six ordinary routes use eight packs of 40, with up to 20 earlier occupants and a 60-primary envelope. Ten packs are stress only. No ordinary boss. Active time, contacts, native support and delivery remain unverified.

- **Free starts.** Stone Altar and Stonemire both miss the [stationary retreat estimate](TILESETS.md#opening-retreat-and-survey-radius). Under [#35](https://github.com/alkimiya-works/celestial-path/issues/35), a fresh start and recovery through free I are blocked. Keep Q unchanged. Measure 30 m and 34 m after safe entry is proven. A proposed Q34 needs a new W68 survey.
- **Maintainer.** Begin with [arrival and return](TILESETS.md#maintainer-protocol) at Stone Altar. Both Abyss sites stay closed before transfer. Verify connected ground, [movement per request](TILESETS.md#which-movement-changes-spacing), [owner-specific withdrawals](TILESETS.md#withdrawal-and-replacement), replacements, revival, crime isolation and cleanup. At full proof 29 or 26 exits can remain pending.
- **Atlas.** Apply [both hashes and the exact ordered pair selection](TILESETS.md#profile-handoff) to 24 site/route/layout combinations and 48 edition choices before any opening. [Selective withdrawal](TILESETS.md#availability-and-rewards) is required by 24, including all 12 Electrical Component choices. No live allowlist entries.

## Open questions

| Question | Owner and evidence needed |
| --- | --- |
| Which bosses retain a readable threat, and how dense can a pack be? | Engine checks the independent native type and all applied actors in [#18](https://github.com/alkimiya-works/celestial-path/issues/18). The maintainer compares cues and counterplay, checks the boss bar, plays through phases and verifies cleanup on kill and living abort. The separate pool benchmark remains open (CP-Q17, CP-Q6). |
| What earns objective credit? What happens on player death? | Design compares the observed self-death with a player kill in #13 and specifies the counter. Engine implements it in [#21](https://github.com/alkimiya-works/celestial-path/issues/21). Retry rules need maintainer death and return tests in both fields through [#22](https://github.com/alkimiya-works/celestial-path/issues/22). |
| Which stack can the player keep after completion? | Design supplies names and counts in #15. Engine validates a grant path in [#19](https://github.com/alkimiya-works/celestial-path/issues/19). The maintainer checks the stack after save, reload, uninstall and reload before the pool is finalized (CP-Q16). |
| Which sites can players finish, and how do they reach the Atlas? | For #14 the maintainer walks each candidate, checks gate state, spawns a pack and returns (CP-Q9). Engine and maintainer verify the post-Umbra gate and both hub entrances in [#23](https://github.com/alkimiya-works/celestial-path/issues/23). |
| What does a clear unlock, and what survives a restart? | Design owes an example progression and roll in #16. Engine tests round-trip persistence and recovery against that schema in [#20](https://github.com/alkimiya-works/celestial-path/issues/20). Unlock costs and reward economics remain open. |

**Separate follow-up risk.** A required target might never spawn, disappear without a death event or remain alive beyond a gate while the player stays in bounds. PoC 2 observed a self-death and zero spawn failures. Design owns a scenario matrix including a reachable control for the maintainer to test. Recovery, credit, attempts and payout in those cases remain open. [#24 Missing or unreachable targets](https://github.com/alkimiya-works/celestial-path/issues/24) · [PoC 2 observations](../reports/poc2-live-verification-2026-12-12.md)
