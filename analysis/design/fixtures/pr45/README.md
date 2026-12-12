# Atlas comparison fixtures

These are **offline historical 24/2 controls** for a single-branch checkout. They have no live permissions. The [review inputs](../../../../design/ATLAS.md#review-inputs) give the originals. Keep the 40/20 target separate until every participating draft has migrated.

- `overlap/objectives.json` retains named recipes, rules and the route hash payload, excluding derived plans. The checker recreates every seed-17 draw, role count, resolved roster and plan. Supplied objective files must include the corresponding plans.
- Tiers and modifiers supply the independent route identities, gate and layout controls. Tilesets supply the seven site records including anchors, offsets, landing and approval holds. Rewards supply the ordinary contract, outcomes and odds. None provides actual landing proof.
- Progression retains only the comparison builds, tab order, targets, unknown measurements, point milestones and holds. Combat and economy simulations belong to their own review.
- [Digest vectors](digests.json) exercise the [comparison encoding](../../../../design/profile-schema.md#canonical-comparison-bytes). They contain no profile records or observations.

The checker prints a source for each input. If a draft exists under `design/data`, its values drive the check. The historical review records also serve as semantic expectations for the fields being compared. Changing indentation or object key order does not change a comparison. A malformed file, an incompatible version or a different reviewed value stops the check. Missing checkout drafts alone use the corresponding fixture. Never substitute a fixture after a read or validation error.
