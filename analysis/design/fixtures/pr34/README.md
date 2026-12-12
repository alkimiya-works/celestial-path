# Seven-site review inputs

The [offline survey](../../../../design/TILESETS.md#reproduce) reads `design/data/tilesets.json` and prints **CHECKOUT** for every supplied upstream file. Only a missing upstream file selects **FIXTURE pr34**. With `--data-dir PATH` all five upstream files must exist there. A malformed, stale or mixed revision fails. Runtime needs only standard-library Python and the exported files.

| Fixture | Reviewed input and retained fields |
| --- | --- |
| [Objectives](objectives.json) | [#28 v5](https://github.com/alkimiya-works/celestial-path/blob/4ff4631426b5c0d7a7c5ef054f14ee65c076f1a6/design/data/objectives.json) without derived plans. Rebuild pack roles, owner groups, pacts, `ink.3` seed 17 effect draws and both hashes. Compare complete plans on checkout input. |
| [Tiers](tiers.json) | [#31 v4](https://github.com/alkimiya-works/celestial-path/blob/a715170cda0c68c0053b6a02f31088ee01f5ccd9/design/data/tiers.json) with both route hashes. Omit repeated setup, terminal, contacts, guard and derived counts. Check these against objectives when supplied. |
| [Modifiers](modifiers.json) | Full [#31 v4](https://github.com/alkimiya-works/celestial-path/blob/a715170cda0c68c0053b6a02f31088ee01f5ccd9/design/data/modifiers.json). Derive 12 legal triples including the three unassigned standard IV/V comparisons. |
| [Rewards](rewards.json) | Full [#32 v4 overlap.2](https://github.com/alkimiya-works/celestial-path/blob/749801194ce28414e628f72652a84cdc42ce84e4/design/data/rewards.json). Join seven cards and both editions to the risk-filtered pair lists. Settlement, earnings and delivery remain held. |
| [Progression](progression.json) | [#46 v2](https://github.com/alkimiya-works/celestial-path/blob/37bb8f7dcf655d2b1e14f8c9b892157917b3cae5/design/data/progression.json) comparison builds, tab order, historical targets and unknown measurements. The comparison interval imposes no contact ceiling. |

For a new upstream revision reconcile the changed fields and regenerate the corresponding excerpt. The `REVIEWED` constants are SHA-256 over complete sorted compact UTF-8 JSON (`ensure_ascii=False`). They guard against unreviewed changes outside the projection. Never install a partial excerpt as a supplied draft. Atlas consumes the [site contract](../../../../design/TILESETS.md#profile-handoff) independently.
