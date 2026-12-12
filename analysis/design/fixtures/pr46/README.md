# Offline progression comparisons

[check_progression.py](../../check_progression.py) always uses the real [progression v2](../../../../design/data/progression.json). When none of the six upstream files exists in `design/data/`, the checker reads this complete fixture set. When all six exist it reads all six full checkout files. Any partial set fails. `--require-checkout` rejects missing drafts. The separately labelled [historical example](historical.json) reproduces only the retired one-minute exit comparison.

| File | Reviewed source | Reduction |
| --- | --- | --- |
| [objectives.json](objectives.json) | [#28 v5](https://github.com/alkimiya-works/celestial-path/blob/4ff4631426b5c0d7a7c5ef054f14ee65c076f1a6/design/data/objectives.json) | Omit the six derived plans. Rebuild each from the actual text, recipes, schedule and seed-17 effect draw. |
| [tiers.json](tiers.json) | [#31 v4](https://github.com/alkimiya-works/celestial-path/blob/a715170cda0c68c0053b6a02f31088ee01f5ccd9/design/data/tiers.json) | Retain both independent hashes. Restore shared setup, guard, terminal and contacts from objectives and derive the route counts. |
| [modifiers.json](modifiers.json) | [#31 v4](https://github.com/alkimiya-works/celestial-path/blob/a715170cda0c68c0053b6a02f31088ee01f5ccd9/design/data/modifiers.json) | Full risk lists and selection policy. |
| [rewards.json](rewards.json) | [#32 v4 overlap.2](https://github.com/alkimiya-works/celestial-path/blob/749801194ce28414e628f72652a84cdc42ce84e4/design/data/rewards.json) | Full held offers and C trial. |
| [tilesets.json](tilesets.json) | [#34 v4](https://github.com/alkimiya-works/celestial-path/blob/7836634c62d7850deb131b05a7260259eb7c8114/design/data/tilesets.json) | Full held landing and schedule evidence. |
| [atlas.json](atlas.json) | [#45 v5 alpha-5](https://github.com/alkimiya-works/celestial-path/blob/eb37ef0ced39118d279fc70c5512a25676f1a3a1/design/data/atlas.json) | Full graph, admission and offline route contract. |

Compare canonical UTF-8 JSON with sorted keys, compact separators and literal Unicode. [The join](../../progression_drafts.py) checks the reconstructed documents against the same digests as the complete checkout, including all empty approvals. Never reconstruct a supplied checkout field. Changes need a new coherent review of assumptions, hashes, fixtures and [worked examples](../../../../design/PROGRESSION_TESTS.md#review-order). All comparisons are offline and confer no release or gameplay permission.
