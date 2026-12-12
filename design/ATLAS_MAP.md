# Celestial Atlas · Star chart

**Owner decision · 2026-12-13.** The Atlas shows a single star chart. A star is a Starpath the player can inspect. Its lines show what sealing a Wound unlocks. A player who sees a marker on campaign terrain will reasonably look for an entrance there. The player opens a Starpath from the Atlas at an eligible hub.

![A star chart with seven Starpaths. Sealing Names in the Mire unlocks Borrowed Colors. Opening is on hold and the player keeps one Tier II ticket.](atlas-map.svg)

*Illustrative profile with a seal at Stonemire and one Tier II ticket. All real cards still await live approval. The chart follows the [seven sites and eight links](data/atlas.json).*

## What the player sees

1. **Open the Atlas.** A field of stars fills the page. Each star has a name and a tier. Arrange them by unlock order. Keep positions stable across visits. The native menu can host this page in its own tab. Both the native page and the overlay fallback use this one view.
2. **Follow a seal.** A check marks **Names in the Mire**. Its two bright lines lead to **Borrowed Colors** and **The Short Way Back**. Fainter links show future and alternative unlocks. The details panel says that sealing either Tier I choice opens both Tier II choices. Crossing lines never add a choice.
3. **Inspect a star.** Focus **Borrowed Colors**. Only its preview names the battlefield, **Sunrise · Pywel**, and shows **Twisted Alliance**. It tells the player to defeat one side of each pact. Inspecting **The Short Way Back** changes the preview to **Abyss 0089** on the same chart. Each retains its own saved offer.
4. **Check the cost.** Borrowed Colors is unlocked, but the landing still needs verification. Show **On hold** and the reason, disable **Open Starpath** and keep the Tier II ticket. The player may inspect other stars. A hold never chooses a substitute.
5. **Open and return.** For a ready offer show the selected variant, threats, available aid, confirmed combat earnings versus the seal bonus, reward family, delivery status, ticket cost and optional investment. Recheck the [admission rules](ATLAS.md#planning-contract) at confirmation. Only a valid new opening can spend once. After return, focus the same star and show the actual balance, seal and newly accessible choices.

## What changes selection

| State | What the player can do |
| --- | --- |
| Locked | Read the missing prerequisite. Focus either qualifying predecessor when there are alternatives. |
| Unlocked with zero tickets | Keep the unlock. Inspect a verified source in a lower tier or see why recovery is blocked. Basic Tier I remains free. |
| On hold | Read the specific reason even with a ticket. A seal badge remains visible for a previously cleared Starpath. |
| Ready | Review the saved offer. Confirm spending separately. A stale offer returns to review without consuming a ticket. |

## Implementation and maintainer checks

- Use chart positions keyed by stable site ID. Only the preview needs setting text. Keep field coordinates in encounter data. No terrain view, geographic toggle, map markers, distances, waypoint actions, tracking or fast travel. Leave campaign pins, filters, camera and navigation untouched.
- Under [#44](https://github.com/alkimiya-works/celestial-path/issues/44), first prove a native chart with two focusable stars, one link, a preview and Back. Keep the full chart in the fallback until native navigation works with overlay rendering disabled. Test **Skills → Constellation** independently as the fourth tab after Kliff, Damiane and Oongka. Until each native flow passes, retain that flow through the Atlas overlay with identical focus, preview, cancel, confirm and Back behavior. The overlay board is still proposed. No board points or Atlas progress go into UI tables or campaign saves.
- Check mouse, keyboard and controller focus, readable labels in Korean and English at 16:9 and 3440×1440, and text equivalents for every state. Back returns to the previous focus. Confirm no reroll, charge, grant or movement on focus, cancellation, switching tabs or reopening.
- Have a first-time tester explain where to start **Borrowed Colors** and what its outgoing line means. If they look for a physical entrance at Sunrise, revise the labels and hierarchy.
- With a synthetic profile, verify alternative prerequisites, no stock, a held offer, a stale preview and a repeated confirmation. With an approved site, test a valid hub opening, one in-place revival and return. Confirm at most one debit and unchanged vanilla navigation after disabling the mod. [#19](https://github.com/alkimiya-works/celestial-path/issues/19) still owns delivery verification. No in-game behavior is claimed here.
