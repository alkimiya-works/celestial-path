# Seven-site review inputs

The [offline survey](../../../../design/TILESETS.md#reproduce) prints **CHECKOUT** when it reads an upstream file in `design/data` and **FIXTURE pr34** only when that file is absent. Supplying `--data-dir` requires all five files there. The local tileset draft is mandatory. These excerpts also define the reviewed interface for regression checks. Do not paste a fixture into the live data directory. Reconcile any change with the owning proposal.

| Fixture | Purpose and source |
| --- | --- |
| [Objectives](objectives.json) | [#28 v4](https://github.com/alkimiya-works/celestial-path/blob/7a955c8743fe9712c4b546e8f11fbd684457803a/design/data/objectives.json) minus derived plans. The semantic route hash uses the text, roster, rules and schedule. Rebuild slot roles, owner groups, pact sizes, seed 17 draws and both hashes. Compare complete plans on checkout input. |
| [Tiers](tiers.json) | [#31 v3](https://github.com/alkimiya-works/celestial-path/blob/94b89fea701c76689d5a84dab28c9e0ecee43686/design/data/tiers.json) with route identities. Shared setup, terminal and contact fields are already in objectives. Compare these and the derived route counts on checkout input. |
| [Modifiers](modifiers.json) | [#31 v3](https://github.com/alkimiya-works/celestial-path/blob/94b89fea701c76689d5a84dab28c9e0ecee43686/design/data/modifiers.json) supplies tier choices, exclusions, limits and risk. Keep rejected tuples available for negative checks. |
| [Rewards](rewards.json) | [#32 v4 overlap.1](https://github.com/alkimiya-works/celestial-path/blob/4c601e040aa48283bb80d39170209c6646ef101b/design/data/rewards.json) supplies the seven ordinary cards, four relevant families, matching bands and terminal fields. No historical grants, unassigned family, standard IV/V comparisons or earnings model. |
| [Progression](progression.json) | [#46 v2](https://github.com/alkimiya-works/celestial-path/blob/37bb8f7dcf655d2b1e14f8c9b892157917b3cae5/design/data/progression.json) supplies comparison builds, tab order, targets and unknown measurements. Costs and simulated journeys stay outside this survey. |

The Atlas consumes the site draft. No Atlas file is needed here. The historical Hernand controls remain in the [evidence notes](../../../../design/TILESETS.md#what-the-evidence-covers). No sample grants live admission.
