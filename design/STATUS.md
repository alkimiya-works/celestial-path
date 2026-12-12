# Design status

**Last updated 2026-12-13.** See [Atlas review](#atlas-review) for the current #16 work. The earlier baseline follows. The [bootstrap](https://github.com/alkimiya-works/celestial-path/pull/25) landed on `dev`. For #11, design checked eight [boss candidates](BOSS_CANDIDATES.md) by exact name against both 2.06.1 character and knowledge archives. Six occur in both copies and two occur only in the DLC. All eight await the maintainer's [off-arena playtest](BOSS_PLAYTEST.md). The [data draft](data/bosses.json) records provisional tiers and the intended response for each.

## Next steps

The table gives the standing handoff order. The [review inputs](ATLAS.md#review-inputs) identify the separate draft revisions used here.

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
| What earns objective credit? What happens on player death? | Design compares the observed self-death with a player kill in #13 and specifies the counter. Engine implements it in [#21](https://github.com/alkimiya-works/celestial-path/issues/21). Retry rules need maintainer death and return tests in both fields through [#22](https://github.com/alkimiya-works/celestial-path/issues/22). |
| Which stack can the player keep after completion? | Design supplies names and counts in #15. Engine validates a grant path in [#19](https://github.com/alkimiya-works/celestial-path/issues/19). The maintainer checks the stack after save, reload, uninstall and reload before the pool is finalized (CP-Q16). |
| Which sites can players finish, and how do they reach the Atlas? | For #14 the maintainer walks each candidate, checks gate state, spawns a pack and returns (CP-Q9). Engine and maintainer verify the post-Umbra gate and both hub entrances in [#23](https://github.com/alkimiya-works/celestial-path/issues/23). |
| What does a clear unlock, and what survives a restart? | The [ticket comparison](ATLAS_SUPPLY.md) covers exhaustion and recovery. Engine tests round-trip persistence and recovery against the [profile](profile-schema.md) in [#20](https://github.com/alkimiya-works/celestial-path/issues/20). Unlock costs and reward economics remain open. |

## Atlas review

**Updated 2026-12-13 · #16.** The [single chart](ATLAS_MAP.md), [Atlas v5](ATLAS.md#planning-contract), [external profile v5](profile-schema.md) and [supply](ATLAS_SUPPLY.md) are ready for offline review. Every live opening remains on hold.

- **Checked.** [Five portable checks](ATLAS.md#reproduce-offline) join objectives v5, tiers and modifiers v4, rewards v4 `overlap.2` and sites v4. Six effect draws, 14 schedules, 28 editions and 48 layout choices cover eight full packs of 40. The checker reproduces both hashes, rejects 48 ordered pair swaps and replays a full loss and recovery. No active duration, contact count or live load at 60 is established.
- **Next.** Both free starts miss the proposed retreat allowance. Verify arrival, movement and return first. Keep history and stock if both starts are held or if #29 blocks II. Recheck [the #46 consumer](ATLAS.md#review-inputs) when it accepts current objectives and Atlas data. Preserve the overlay until the native chart and fourth Skills page each pass.
- **Open.** [Maintainer tests](ATLAS.md#maintainer-handoff) cover story proof, safe control and revival, crime isolation, replacement ownership, deadlines, settlement and single delivery. Decide shared local ownership, charged interruptions, backup divergence, point awards, ticket yield and the cost of returning from I. Keep all numerical proposals on hold.

**Separate follow-up risk.** A required target might never spawn, disappear without a death event or remain alive beyond a gate while the player stays in bounds. PoC 2 observed a self-death and zero spawn failures. Design owns a scenario matrix including a reachable control for the maintainer to test. Recovery, credit, attempts and payout in those cases remain open. [#24 Missing or unreachable targets](https://github.com/alkimiya-works/celestial-path/issues/24) · [PoC 2 observations](../reports/poc2-live-verification-2026-12-12.md)
