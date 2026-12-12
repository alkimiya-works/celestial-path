# Eight packs per Starpath

**Owner pacing decision · 2026-12-13.** An ordinary Starpath now budgets **320 original opponents**. When half of a pack is still fighting, the next direction can open. The player can turn to meet the new group or finish a surviving leader before losing sight of it. A surviving target keeps its identity through the turn. The last objective and confirmed departures seal the Wound once. An ordinary map never requests a boss.

## Current test profile

| Setting | Ordinary | Stress control |
| --- | --- | --- |
| Planned primary slots | 320 in 8 packs of 40 | 400 in 10 packs of 40 |
| Gate before another pack | At most 20 earlier primaries in aggregate, including pending replacements | Same |
| Maximum scheduled living primaries | 60 | 60 |
| Layout | One of six directions in rotation, centre 16 m out, ring radius 10 m | Same |
| Request spacing | 150 ms between requests, at least 2 s between packs | Same |

These values are configurable. The stress control confers no tier, reward or admission entitlement. Companions, bodies and replacement attempts are separate counts. A Hunt escort who leaves is still one of the 320 original slots. A replacement belongs to its original slot. Record actual contacts from footage and measure at least 300 active seconds separately. Keep valid fast victories.

**Gate replay.** At 19 living plus one queued replacement, the count is 20. At 20 plus one queued it is 21 and the pack waits. Check available capacity, elapsed gap and the positive sample below 15 fps while earlier occupants remain. Forty requests span 39 nominal intervals, or 5.85 s from the first to the last. This is an issuance span, never a combat duration. The final pack still enters at the ordinary threshold. After it arrives, resolve the remaining goals, departures, outstanding replacements and owned dependents before settlement. Use [the objective rules](OBJECTIVES.md) for a true death, a spared side or a missing target. Disappearance alone earns no credit.

## Why the first pack can look safe

The [offline calculation](../analysis/design/check_density_reference.py) uses the reference layout, a stationary player and fixed occupants. Run `python -IB analysis/design/check_density_reference.py` from the repository root. For each pair, use one-based pack and member numbers. The 1.4 m threshold is a proposed screen for investigating crowding. It has no live clearance guarantee.

- The nearest and farthest members are 6 m and 26 m from the player. The adjacent chord measures `20 sin(π/40)`, about 1.569 m.
- Adjacent pack centres are 16 m apart, so the two 10 m rings intersect. Among 1,600 possible pairs, eight would lie closer than 1.4 m. Keep pack 1 member 10 at its initial position. Pack 2 member 32 then lands just 0.457 m away. This single survivor is enough to create a conflict under an otherwise open gate.
- Pack 7 reuses pack 1's direction. With an unchanged player pose, matching slots coincide. Test a survivor from that older pack even when the immediately preceding pack cleared.

For [#37](https://github.com/alkimiya-works/celestial-path/issues/37), compare 0, 1, 19, 20 and 21 earlier occupants across several packs. Include the close pair, a repeated direction, a delayed withdrawal and a [replacement](https://github.com/alkimiya-works/celestial-path/issues/48). Compare following the player's movement with holding the pack's initial pose. Check each request against actual occupants, reserved positions, the player, reachable ground and escape space. Retain indoor trials. Keep unsupported placements held and the exit safe. A numerical gate alone cannot approve a location.

## What has actually run

| Historical field 200 control | Observation |
| --- | --- |
| 238 planned, old 24/2 profile | 238 deaths in 328.3 s elapsed before the boss. 360.0 s total. A separate attempt stalled for 197.2 s at three inaccessible actors. |
| 300 planned, old 24/2 profile | 294 slain and six gone without a confirmed death. Last pack actor gone by 514.4 s. 535.3 s total including the boss. |

The two completions peaked at 26 live primaries. Neither saw a refused spawn. Minimum frame rates were 23 and 22 fps. Elapsed time includes delays. These controls establish neither active duration nor performance at 60 live primaries. The older encounter budgets and 1.95 s per death estimate are retired.

**Source and handoff.** The local engine snapshot `ea355c8` on `feature/pack-pacing` records the decision in `PLAN.md`, the live addenda and deployment in `reports/density-test-build-2026-12-13.md`, and the defaults and gate in `source/CelestialPath.ini` and `source/combat_loop.c`. Version 0.4.0-dev.7 was deployed for the maintainer's test. No live result for that build is claimed here. The guard can evaluate actors before the last pack. A few distant actors need no longer block an entire wave. They still count while alive, and queued replacements count toward the gate.

**Maintainer only.** Use a dedicated backed-up slot. Disable payouts independently of `Boss=0`. Check the first two packs and abort before testing all eight, then test ten separately if safe. Record counts at each admission, peak actors by type, frame rate, delays, lost targets, final proof and return. Stop for unsafe placement or a failed recovery. Keep the first arrival and [safe return](https://github.com/alkimiya-works/celestial-path/issues/22) separate from an in-combat revival.
