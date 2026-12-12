# Design status

**Last updated 2026-12-13.** The [bootstrap](https://github.com/alkimiya-works/celestial-path/pull/25) and [boss survey](https://github.com/alkimiya-works/celestial-path/pull/26) landed on `dev`. For #11, design checked eight [boss candidates](BOSS_CANDIDATES.md) by exact name against both 2.06.1 character and knowledge archives. Six occur in both copies and two occur only in the DLC. All eight await the maintainer's [off-arena playtest](BOSS_PLAYTEST.md). The [data draft](data/bosses.json) records provisional tiers and the intended response for each.

For #12, the [Starpath preview](TIERS.md#starpath-preview) shows how [four modifiers](data/modifiers.json) change distance and spacing across five tiers. [Six ordinary schedules](TIERS.md#time-and-exposure) use [#28 v3](https://github.com/alkimiya-works/celestial-path/pull/28) without a boss. The v2 boss bands and times remain historical controls. All six fall short of 300 active seconds in the growth projection. All remain on hold.

## Next steps

Recheck site safety, meaningful play time after upgrades and net Star Remnants per active hour for each tier and risk under [#39](https://github.com/alkimiya-works/celestial-path/issues/39).

| Order | Design issue | Handoff |
| --- | --- | --- |
| 1 | [#11 Boss candidates](https://github.com/alkimiya-works/celestial-path/issues/11) | Offline shortlist ready. Engine supplies [#18](https://github.com/alkimiya-works/celestial-path/issues/18) and checks native type separately. The maintainer compares each encounter with the bandit control and records a pass, hold or rejection. |
| 2 | [#13 Objectives](https://github.com/alkimiya-works/celestial-path/issues/13) | [Proposed rules](https://github.com/alkimiya-works/celestial-path/pull/28) cover progress, credit, clear and failure. [#29](https://github.com/alkimiya-works/celestial-path/issues/29) tracks selective withdrawal. |
| 3 | [#12 Tiers and modifiers](https://github.com/alkimiya-works/celestial-path/issues/12) | [#17](https://github.com/alkimiya-works/celestial-path/issues/17) needs [tier and route rows](data/tiers.json) and [#37](https://github.com/alkimiya-works/celestial-path/issues/37) sequence limits. Check every layout against the full route, marked groups and [ordinary ending](https://github.com/alkimiya-works/celestial-path/issues/40). |
| 4 | [#15 Rewards](https://github.com/alkimiya-works/celestial-path/issues/15) | [#32](https://github.com/alkimiya-works/celestial-path/pull/32) compares rare progression offers by band and risk using each variant's fast, typical and full cycle times. |
| 5 | [#14 Tilesets](https://github.com/alkimiya-works/celestial-path/issues/14) | [#34 site hypotheses](https://github.com/alkimiya-works/celestial-path/pull/34) need full schedules walked through moving placements, shortcuts, withdrawals and safe revival near the encounter. |
| 6 | [#16 Atlas progression](https://github.com/alkimiya-works/celestial-path/issues/16) | Retain the exact plan and outcome separately. Check route holds in [#35](https://github.com/alkimiya-works/celestial-path/issues/35) and revalidate saved offers in [#36](https://github.com/alkimiya-works/celestial-path/issues/36). |

## Open questions

| Question | Owner and evidence needed |
| --- | --- |
| Which bosses retain a readable threat, and how dense can a pack be? | Engine checks the independent native type and all applied actors in [#18](https://github.com/alkimiya-works/celestial-path/issues/18). The maintainer compares cues and counterplay, checks the boss bar, plays through phases and verifies cleanup on kill and living abort. The separate pool benchmark remains open (CP-Q17, CP-Q6). |
| Which rolls still change play late in the map? | Resolve [#30](https://github.com/alkimiya-works/celestial-path/issues/30) before spawning. Compare each layout with the default on two and three groups. Reject fatigue, unsafe turnover, hidden cues or repeated shortcuts below five active minutes. |
| Can a fallen player safely resume the same fight? | [#22](https://github.com/alkimiya-works/celestial-path/issues/22) must verify revival nearby with progress intact and no second charge or payout. On final failure or abandonment keep confirmed combat earnings and forfeit only the sealing bonus. [#21](https://github.com/alkimiya-works/celestial-path/issues/21) covers [target death credit](https://github.com/alkimiya-works/celestial-path/issues/13#issuecomment-7647002535). |
| Which stack can the player keep after completion? | Design supplies names and counts in #15. Engine validates a grant path in [#19](https://github.com/alkimiya-works/celestial-path/issues/19). The maintainer checks the stack after save, reload, uninstall and reload before the pool is finalized (CP-Q16). |
| Which sites can players finish, and how do they reach the Atlas? | For #14 the maintainer walks each candidate, checks gate state, spawns a pack and returns (CP-Q9). Engine and maintainer verify the post-Umbra gate and both hub entrances in [#23](https://github.com/alkimiya-works/celestial-path/issues/23). |
| What does a clear unlock, and what survives a restart? | Design owes an example progression and roll in #16. Engine tests round-trip persistence and recovery against that schema in [#20](https://github.com/alkimiya-works/celestial-path/issues/20). Unlock costs and reward economics remain open. |

**Separate follow-up risk.** A required target might never spawn, disappear without a death event or remain alive beyond a gate while the player stays in bounds. PoC 2 observed a self-death and zero spawn failures. Design owns a scenario matrix including a reachable control for the maintainer to test. Recovery, credit, attempts and payout in those cases remain open. [#24 Missing or unreachable targets](https://github.com/alkimiya-works/celestial-path/issues/24) · [PoC 2 observations](../reports/poc2-live-verification-2026-12-12.md)
