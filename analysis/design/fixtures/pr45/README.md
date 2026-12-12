# Atlas comparison fixtures

These [review inputs](../../../../design/ATLAS.md#review-inputs) exercise the held 320-slot Atlas design in a single-branch checkout. Every source is read locally. No fixture grants approval.

- `overlap/objectives.json` retains named recipes, rules and the route hash payload, excluding derived plans. The checker recreates every v5 ink.3 effect draw with seed 17, role count, resolved roster and plan. Supplied objective files must include the corresponding plans.
- Tiers and modifiers supply the independent route identities, gate and layout controls. Tilesets supply the seven site records including anchors, offsets, landing and approval holds. Rewards supply the ordinary contract, outcomes and odds. None provides actual landing proof.
- Progression retains only the comparison builds, tab order, unknown measurements, point milestones and holds. Combat and economy simulations belong to their own review.
- [Digest vectors](digests.json) exercise the [comparison encoding](../../../../design/profile-schema.md#canonical-comparison-bytes). The selection example checks the same generation, comparison and accepted preview hashes for Sunrise 18/10 in fixture and checkout modes. They contain no real profile records or observations.

The checker prints a source for each input. If a draft exists under `design/data`, its values drive the check. The checker verifies each complete input against a reviewed canonical JSON digest. Two shorter excerpts have their own digests. They cannot stand in for a supplied full file. Changing indentation or object key order does not change a comparison. A malformed file, an incompatible version or a different reviewed value stops the check. Missing checkout drafts alone use the corresponding fixture. Never substitute a fixture after a read or validation error. Use `--require-checkout` to disable all fixture fallback on the Atlas checker.
