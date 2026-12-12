# Design decisions

These decisions guide the [player loop](OVERVIEW.md). The [engine contract](ENGINE_CONTRACT.md) records which parts have live evidence. The [session status](STATUS.md) tracks choices that still need a decision.

| Date | Decision | Rationale and design impact | Source |
| --- | --- | --- | --- |
| 2026-12-11 | Set the Atlas after Umbra, with the Great Library of the Abyss as the primary hub and the Garden of Trials as a second hub for DLC owners. | Alustin and White Crow can send the player into distorted versions of familiar places. Keep a base-game route into the Atlas and the Celestial Astrolabe as a portable way to open it. | [Project decisions](../PLAN.md#7-decision-log) |
| 2026-12-11 | Reuse native Abyss and Pywel terrain in isolated runs. Keep Atlas progression in an external profile. | A chronicle can turn allies into enemies while the player's campaign factions and quests retain their state. Each proposed map still needs a traversable route and room for combat. | [Project principles](../PLAN.md#core-principles) · [Field round-trip](../reports/poc1-live-verification-2026-12-11.md) |
| 2026-12-12 | **CP-Q17.** Choose map bosses for pressure from their native attacks and patterns. Use HP scaling to tune tiers. | The bandit leader took 39.7 seconds of a 68.3-second clear, yet the tester felt little threat. Record what the player must notice and do for each candidate in #11. Keep selection provisional until #18 verifies its patterns outside its home arena. | [Playtest](../reports/poc2-live-verification-2026-12-12.md#3-tester-observations-in-game) · [Boss survey](https://github.com/alkimiya-works/celestial-path/issues/11) · [Live harness](https://github.com/alkimiya-works/celestial-path/issues/18) |
| 2026-12-12 | **CP-Q16, historical.** Automatic delivery was the target and a ground fallback was considered. The 2026-12-13 review below reopens delivery. | The tester wanted finishing the map to pay out without a pickup. Supply vanilla stackable candidates by name and quantity in #15 first. Engine can then validate delivery and inventory persistence in #19 before design finalizes the pool. Equipment needs separate review. | [Playtest follow-ups](../reports/poc2-live-verification-2026-12-12.md#4-findings-and-follow-ups) · [Maintainer clarification](https://github.com/alkimiya-works/celestial-path/issues/10#issuecomment-7646498877) · [Reward tables](https://github.com/alkimiya-works/celestial-path/issues/15) · [Grant validation](https://github.com/alkimiya-works/celestial-path/issues/19) |

## Ordinary objectives · 2026-12-13

| Decision | Reason and evidence |
| --- | --- |
| Count each designated true death once, including a fall. Track only attributed player kills separately. | An already dead target cannot be defeated again. Missing actors and cleanup prove nothing. [Owner ruling](https://github.com/alkimiya-works/celestial-path/issues/13#issuecomment-7647002535) · [Death and overlap cases](OBJECTIVES.md#death-credit-and-overlap) |
| Adopt the [density pack model](OBJECTIVES.md#pack-admission) for all six trials. Keep role groups within a pack. | Two earlier survivors can be in different packs. Neither loses its own objective when another pack starts. [Engine review](https://github.com/alkimiya-works/celestial-path/blob/0e5d1361943bb78ec2cd3e00e45e9f8ea75c8873/PLAN.md#7-decision-log) |
| Target 300 active seconds and 100–300 primary opponents actually engaged. Honour efficient clears. | The [length target](https://github.com/alkimiya-works/celestial-path/issues/13#issuecomment-7651095768) requires footage. No rate or duration follows from planned deaths. Test the [four proposed builds](OBJECTIVES.md#matched-build-trials) before tuning. |
| Draw elite groups within ordinary waves. Require zero ordinary boss requests. | The [final objective and confirmed departures](https://github.com/alkimiya-works/celestial-path/issues/37#issuecomment-7653644241) complete the run. [Groups and effects](OBJECTIVES.md#reading-marked-groups) remain held. CP-Q17 belongs to [separate missions](https://github.com/alkimiya-works/celestial-path/issues/41). |
| Resume the same run near combat while aid lasts. Preserve earnings on failure or abandonment and award the sealing bonus only once on success. | A recovery preserves defeated enemies and investment. The external profile owns tickets, points, Star Remnants and independent progression. Delivery remains open under CP-Q16. [Recovery](OBJECTIVES.md#ending-an-attempt) · [Settlement](OBJECTIVES.md#star-remnants) · [Entry](https://github.com/alkimiya-works/celestial-path/issues/16#issuecomment-7654562482) |
| Keep [Constellation](OBJECTIVES.md#constellation) as the fourth native Skills subtab. | [#44](https://github.com/alkimiya-works/celestial-path/issues/44) requires a clean native page independent of the Atlas. Keep the Atlas overlay available until the native flows pass independently. Its matching Constellation page remains a proposal. |

## Player-facing names

**[Owner decision](https://github.com/alkimiya-works/celestial-path/issues/16#issuecomment-7654562482) · 2026-12-13.** The battle with Umbra left rifts across Pywel and the Abyss. A **Starpath** is the way to one. A **Wound of the Firmament** is that same [rift](../PLAN.md#post-umbra-endgame-setting). The star is an image for the wound left by the battle. The nature of the rift remains unexplained. A player opens a Starpath, enters the rift, seals the Wound and recovers Star Remnants. This adds no item, instance or progression step.

| Earlier wording or internal reference | Display and use |
| --- | --- |
| Forbidden Chronicles / chronicle selection | **Starpath** or **Starpaths**. The Celestial Astrolabe opens the Celestial Atlas. A node identifies a location. Show **Starpath preview** for the offer and **Open Starpath** for the action. Use *map* or *entry* for access and *run* after commitment. |
| Celestial Rift | **Wound of the Firmament** (plural **Wounds of the Firmament**) on first mention. Then use *the Wound* or *the rift*. **Rift sealed** is the short success message. |
| Twisted Chronicle (`twisted_chronicle`) | **Twisted Alliance**, alongside **Purge** and **Hunt**. In each pact Hernand soldiers fight alongside raiders. Defeat either side and confirm the survivors have left. |
| Ink / Stardust currency proposals | **Star Remnants** from that rift. |
| Turnleaf / Sidecut / Fleet Script / Chorus | **Reverse ends**, **Switch middle**, **Rush**, **Chorus**. [Group cues](OBJECTIVES.md#reading-marked-groups) |
| Folded / Unfurled | **Converging** for a closer ring, **Receding** for a more distant ring. |
| of the Tight Binding / of the Loose Leaves | **of Close Ranks** for a tight pack, **of Open Ranks** for a scattered pack. |

Keep IDs and [route hashes](OBJECTIVES.md#handoff-across-iv) internal. Preserve historical runs and reject stale offers.
