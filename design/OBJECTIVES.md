# Three Forbidden Chronicles of Hernand

After Umbra's fall, Alustin finds three accounts of the same fight. In one, the bandits hold the field. In another, three leaders keep them fighting. In the last, White Crow recognizes the soldiers guarding the bandits. **Pick the account on the Atlas before entering.** The ground stays familiar. What matters on it changes.

| Atlas choice | First decision | What opens the way to one map boss |
| --- | --- | --- |
| [Purge](#purge) | Finish the scattered pack or turn to the fresh one closing in? | All twelve bandits dead |
| [Hunt](#hunt) | Take the exposed leader or push through the thickest group? | All three leaders dead, surviving escorts gone |
| [Twisted Chronicle](#twisted-chronicle) | Can you break the pact without cutting down a Hernand soldier? | Either side wiped out, survivors gone |

These are **Phase 4 proposals** for [#13](https://github.com/alkimiya-works/celestial-path/issues/13). The [owner's credit rule](https://github.com/alkimiya-works/celestial-path/issues/13#issuecomment-7647002535) applies to all three. [PoC 2](../reports/poc2-live-verification-2026-12-12.md#2-stage-results) demonstrated three packs of four followed by one boss in `RoguelikeField`. Its mixed run required all twelve deaths. Living actors left on abort. **Withdrawing selected survivors during play needs implementation and a live test** before Hunt or Twisted Chronicle can ship.

## Purge

`purge` · *Clear all three bandit packs.* Each pocket has axe, mace and bola bandits, with a different one doubled. Every member matters. If two bandits peel away, turn to finish the smaller pocket and give yourself a side to back into. Or leave one behind to meet a fresh group before it closes. The pleasure is seeing the space you fought for stay empty.

Show **Bandits 7/12 • Packs cleared 1/3**. A pack closes only on the fourth confirmed death from its original roster, even if the fighters have crossed paths. At 11/12 add **One bandit left**. At 12/12 all three packs are clear. Queue the boss. Replay by reversing the first turn. A player who can explain when they ceded space and why they doubled back has read the fight. If the finish is usually a search for a straggler, flag the site.

## Hunt

`hunt` · *Find the dagger leader in each pack. Defeat the leader to scatter the escorts.* One designated elite leads three ordinary bandits in each group. Each leader occupies a pack slot at native stats. Try the [bandit control](BOSS_CANDIDATES.md#screening-and-exclusions) here for its distinctive role in the group. The map boss has a separate slot and selection test.

Only the leaders carry daggers in the proposed lineup. Look for one among axes, maces or bolas in each starting group. The Atlas preview teaches that cue and **Dagger leaders 0/3** repeats it. The internal name suggests a weapon. The maintainer must recognize the equipped model before attacking, including when groups overlap. Hold the lineup if the cue fails. There is no marker, size change, special AI or assumed nameplate.

Push through to the best-guarded leader and you can take a whole flank out of the fight. Pick an isolated one first and the other two retain their screens. Each leader death advances the counter in any order. Show **Escorts leaving** while removing only that leader's surviving escorts. Other packs keep fighting. At 2/3 add **One dagger leader left**. At 3/3 wait for every withdrawal before queuing the boss. Killing nine escorts alone leaves 0/3. On replay, swap the opening target and see whether the first safe route changes. If the player always needs to kill everyone to find the leaders, Hunt has failed its test.

## Twisted Chronicle

`twisted_chronicle` · *Hernand soldiers fight alongside the bandits. Defeat all six of either side.* This Forbidden Chronicle binds the garrison to the raiders. Erase one side of the account and the pact breaks. The survivors vanish with the false history. Nobody changes allegiance in `MainField`.

Each pack mixes two Hernand soldiers and two bandits. Only the three soldier names in the [draft](data/objectives.json) may be twisted here. The two groups stay allied to each other and hostile to the player in both directions, scoped to this run. [PoC 2 stage D](../reports/poc2-live-verification-2026-12-12.md#24-stage-d-twisted-run-through-the-atlas-run-2) and the [tester](../reports/poc2-live-verification-2026-12-12.md#3-tester-observations-in-game) support this mix without crime or infighting. Other factions need their own evidence.

Try to spare the soldiers. Step past a familiar uniform to reach the next bandit, but keep that soldier in view. If the soldiers close off the route, turn on them and commit to the other side. **Break the pact • Hernand 3/6 or bandits 3/6** means both forces still stand. Six deaths split between them never suffice. At 6/6 on either side, show **Pact broken • Survivors leaving** during withdrawal. If both reach six together, skip withdrawal. Queue one boss in either case. Replay focusing the other force. Look for a deliberate change of target even when a nearer enemy offers an easy hit.

## From selection to clear

The [versioned draft](data/objectives.json) gives examples for [run definitions](https://github.com/alkimiya-works/celestial-path/issues/17). Each `id` selects one recipe. Each pack maps a role to a list of actor aliases. Every occurrence is a distinct planned slot. Aliases expand to exact [PoC 2 names](../data/2.06.1/poc2_keys.json) from base and DLC. Digits within a name are part of its spelling. The order of object properties carries no meaning.

1. **Plan.** Resolve names, check [spawn and safety filters](ENGINE_CONTRACT.md#field-properties-and-candidate-eligibility) including the independent exclusion of summons and mercenaries, and require a walked site and a separately validated boss for that site and build. [Shortlist membership](BOSS_PLAYTEST.md#disposition) alone leaves eligibility open. A fall can satisfy a live objective yet fail the boss audition. Reject invalid rosters before entry. Each goal must equal the number of its role across the packs. `all` requires every listed goal and `any` requires one whole goal.
2. **Enter.** Show the preview before travel and **Entering the chronicle** on arrival. Start the attempt clock with the first pack request after the field is ready. Use the run's time limit through the boss, including cleanup between stages. Place the three groups on the player-relative ring with the run's radius and spread. Pace one actor request about every 150–250 ms in a single plan. The [contract](ENGINE_CONTRACT.md) establishes neither a larger pool nor a simultaneous spawn budget.
3. **Fight.** Show time remaining and the selected counter from zero against its fixed goal. Bind a slot to one confirmed primary spawn. Count a valid early death during setup once. Process all deaths in the update together, then freeze any completed objective. Finish binding the plan before issuing withdrawals or opening the boss stage. Keep Hunt escorts assigned to their original pack. Mark survivors as withdrawing before requesting removal. A request alone never proves they left.
4. **Face the boss.** Require all twelve bindings, the recipe satisfied and every pack actor either dead or confirmed withdrawn. Dead bodies can finish normal reclamation. On the next update that meets these conditions with no stop pending, show **Boss approaching**, issue one boss request, then show **Defeat the map boss** only on binding the active boss. A phase change, empty bar or dead add cannot finish this fight.
5. **Seal.** On the first confirmed terminal death of that boss, commit the run clear once and show **Rift sealed**. Only this transition requests the [completion reward](https://github.com/alkimiya-works/celestial-path/issues/19), once per run. Show **Your kills {kills}** separately and report only confirmed delivery. A delayed response, failed grant, repeated callback or return cannot issue a second request. Remove the run's hostility override and clean up remaining actors before return. Automatic delivery still needs verification. This draft assigns no items, unlocks or persistent stats.

Use the existing overlay's text and side panel. Keep **Time left {remaining}** and the objective readable during combat without requiring the player to reopen the pausing Atlas. This presentation still needs testing. Braces in the draft denote live values. `remaining` is the time to the deadline, `packs` counts fully defeated Purge groups and `kills` counts player-attributed deaths in the current attempt.

## Death credit

**Count the target once, whoever killed it.** Check the current run, attempt, planned slot and specific spawn instance. Accept a confirmed transition from living to dead while that role is active. A matching death notification or a verified live-to-dead status transition for the same actor can establish death. Combine evidence for the same transition in that update and ignore later duplicates. Only an identified player source earns a personal kill. Missing source information cannot establish one. [Tracking evidence](../reports/poc2-build-2026-12-12.md#23-tracking-reclamation-and-the-run-state-machine) · [Decision](DECISIONS.md)

| Event in an active attempt | Objective result | Player kills added |
| --- | --- | --- |
| Eleven player kills and the [PoC 2 self-death](../reports/poc2-live-verification-2026-12-12.md#23-stage-c-standard-run-run-1) | Purge 12/12, ready for boss | 11 |
| Player kills a live Hunt escort before withdrawal | Leader count unchanged | 1 |
| Last Hunt leader falls to its death, confirmed | 2/3 → 3/3, withdraw its remaining escorts | 0 |
| Last needed soldier dies with unknown killer | 5/6 → 6/6, break the pact | 0 |
| Bound boss dies from a confirmed fall | Clear and request reward once | 0 |
| Player kills the bound boss | Same clear and request | 1 |

Exclude ambient actors, test actors, children, extra spawn callbacks, duplicates, corpses, removal requests, confirmed leaves and cleanup kills from both counters. [Bandits produced a second actor](../reports/poc2-live-verification-2026-12-12.md#4-findings-and-follow-ups) whose ownership still needs verification. Never infer eligibility from appearance, a reused identity or a matching character name.

A refused spawn binds nothing. A living but unreachable target remains alive. A disappearance without death evidence settles nothing. Keep fixed goals, show **Target unconfirmed** on a reported unresolved target and keep Abort available. Never promote an unexplained absence to a withdrawal. A missing binding or unresolved actor blocks the boss transition, and a missing boss blocks clear. [#24](https://github.com/alkimiya-works/celestial-path/issues/24) owns detection, recovery and costs. No automatic reachability check is assumed.

## Ending an attempt

Apply the same stop rules during spawning, combat, withdrawals, boss approach and the boss fight. Resolve each update against the still-active attempt before advancing counters or issuing side effects. **Abort → player death → timeout → boundary failure** is the proposed tie order. The first applicable stop wins, including at the exact deadline. A committed clear or stop is final. Ignore late events, including those from a previous attempt.

| Signal | Overlay | Result |
| --- | --- | --- |
| Abort or early return | Chronicle abandoned | Close the run voluntarily. Clean up and return without payment. |
| Player death | Attempt ended • You fell | End this attempt. Hand off the death to #22. |
| Run limit reached | Attempt ended • Time expired | End this attempt. Hand off the timeout to #22. |
| Boundary warning | Return to the combat area | Keep progress and clock active. Remove the warning on re-entry. |
| #22 declares boundary failure | Attempt ended • Outside the combat area | End this attempt. A warning or correction alone cannot terminate it. |

On a stop, freeze the Purge tally, the Hunt leader count or both Twisted Chronicle counters. Cancel unissued spawns and any pending boss. Disable run hostility, reconcile in-flight spawns and leaves, and clean every remaining owned actor, including the boss and any verified dependents. An actor already marked for withdrawal cannot score, even if it dies during cleanup. Confirm departure before return, including on a clear. Escalate an unsafe or stalled exit to [#22](https://github.com/alkimiya-works/celestial-path/issues/22). [PoC 2 stage E](../reports/poc2-live-verification-2026-12-12.md#25-stage-e-abort-deferred-return-and-save-run-3) tested an abort only.

A stopped attempt pays nothing. Show **Chronicle failed** and force safe return to the saved `MainField` departure point only when #22 declares final failure. An authorized new attempt would require a fresh identity. Retry availability, portal spending, clock and progress carryover, and boundary grace or correction remain open. No failed or abandoned run earns a clear.

## Engine acceptance cases

Use these as offline scenarios. Observe requests separately from confirmations and record the winning stop reason. These expectations describe the proposal.

| Owner | Input | Expected result |
| --- | --- | --- |
| [#17](https://github.com/alkimiya-works/celestial-path/issues/17) | Expand each roster, then try a missing alias, wrong role count or unvalidated boss | Three groups of four and a separate boss. Reject each invalid plan. |
| #17 | Last Purge pack at 3/4. Deliver its fourth death twice, then repeat the update | 12/12 and 3/3 packs. One boss request, zero rewards. |
| #17 | A Hunt leader dies during setup. In a later update another dies alongside one of its escorts | Record both leaders once, defer withdrawals until setup finishes, withdraw only surviving escorts of those two packs. Third pack stays active. |
| #17 | Last leader dies with one escort leave unconfirmed | 3/3. Wait for confirmation before requesting the boss once. |
| #17 | Twisted deaths split 3 and 3, then reach 6 and 3, or cross from 5 and 5 to 6 and 6 together | No trigger at 3 and 3. Withdraw three at 6 and 3. No withdrawals at 6 and 6. One boss after settlement in either finish. |
| [#21](https://github.com/alkimiya-works/celestial-path/issues/21) | Replay the [credit examples](#death-credit) with duplicate notifications, status checks, extra actors and corpse removal | Same totals. A confirmed boss fall plus repeated updates and grant callbacks yields one clear and one reward request. |
| #21 | Refuse a pack spawn or lose the final target or boss without death | No credit, no reduced goal, no clear. Log the distinct cause for #24. |
| [#22](https://github.com/alkimiya-works/celestial-path/issues/22) | Pair each stop with the final pack death and separately with boss death, in both arrival orders within an update | No new boss or clear, zero reward requests. All stops together select abort. A warning alone allows progress. |
| #22 | Abort mid-spawn, during a withdrawal or with a live boss. Deliver a late death after cleanup or on another attempt | No additional progress, spawns or payment. Account for each owned actor once before return. |

**Implementation cost.** Purge needs pack membership and a second counter. Hunt adds role binding, a readable leader and selective escort removal while other packs fight. Twisted Chronicle needs two role totals, the scoped alliance and withdrawal of either remainder. Both withdrawal paths need a way to confirm safe departure during an active attempt. Otherwise the player could face the boss with an attacking pack still present. Shared work includes tracking source separately from death, arbitrating simultaneous stops and ensuring a single clear reaches #19.

## Maintainer playtest

Only the maintainer runs this plan after approval, a full save backup and a dedicated test slot per [AGENTS.md](../AGENTS.md#core-engineering-rules). Use one walked patch of open ground in `RoguelikeField`, the same entry, loadout and native stats. Record game and harness builds, DLC, departure point and timestamps. Require [#18](https://github.com/alkimiya-works/celestial-path/issues/18) identity and cleanup checks, including three leaders in separate packs. Engine must supply event replay and a way to observe reward requests without granting items. Use an independently passed boss for full runs. Until then, test packs in isolation and stop before the boss. Count reward requests with grants and progression disabled.

1. **Two entries per objective.** In Purge, finish a pocket early, then leave a straggler while crossing to the next. Compare pack closures, space regained and time spent searching. In Hunt, call out all three leaders before striking. Rush the most guarded first, then try the isolated one first. Check which living escorts leave and whether the new opening matters. In Twisted Chronicle, aim to spare the soldiers, then reverse priority. Check the split counter, both groups attacking the player, no infighting or crime, and who remains when the pact breaks.
2. **Replay the anomaly.** Replay the stage C self-death (victim is its own source) alongside eleven player kills through the test harness. Expect 12/12 and eleven personal kills. Repeat from 2/3 with the last Hunt leader, then with the active boss. Expect 3/3 and a single clear respectively, neither adding a personal kill. Compare the panel and event log with the credit table. For a live repeat, record any observed fatal fall with the matching death evidence. If none occurs, report the replay separately and leave live fall behavior unverified. Do not substitute a despawn.
3. **Check disrupted runs.** On fresh entries, abort with living packs, during selective withdrawal and with a living boss. Exercise timeout and boundary warning with re-entry, then a declared boundary failure if supported. With #22, test player death separately in each supported field, including the DLC `BossRushField` when available. Record attempt end separately from any final failure. Check zero reward requests on each stop.
4. **Verify every exit.** Log slot, role, victim, source, death evidence, counters, requested and confirmed leaves, boss requests, stop reason, clears and reward requests. Check the return point, controls, normal soldiers and a clean next entry. Stop on leakage or unsafe return. Hold any lineup whose cues fail or whose two routes feel identical. Record the first choice the player changed and its consequence.
