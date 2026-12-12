# Celestial Atlas in the World Map

**Presentation study for [#44](https://github.com/alkimiya-works/celestial-path/issues/44#issuecomment-7655797062) · 2026-12-13.** The player wants to know where a fight takes place, why the next site is unavailable and what a seal would open. Both views read the same [seven-site graph](data/atlas.json). Neither creates a run. The examples simulate a Stonemire seal, one Tier II ticket and an unresolved landing at Sunrise. All real cards remain on hold.

![Pywel and the full star chart with Sunrise selected and its ticket intact](atlas-map.svg)

The left diagram uses the relative X and Z positions of [the candidate anchors](https://github.com/alkimiya-works/celestial-path/blob/87b6b29b44c58b1489ccd02972ca8cac3164c42b/design/data/tilesets.json) with decorative contours. It is a projection study. The native proposal uses the game's own map art and projection. A site icon identifies a place, never a certified landing point or campaign fast travel destination.

## One selection in two views

1. **World Map → Celestial Atlas.** Keep the current camera. Show a small diamond with a Roman tier, a separate check for prior seals and a gold focus ring. The map retains ordinary landmarks. Suppress Atlas links until focus. Show the focused label first. At low zoom group overlapping icons and let the player cycle a list ordered by tier and site. Restore the original camera, filters and input focus on exit.
2. **Inspect the link.** A solid line from Stonemire shows a seal already earned. A dashed line from Stone Altar is an alternative, not a second requirement. Arrowheads show the direction of unlock. The next dashed edge leads to Icemoor. These links never create a travel route, persistent pin or pathfinding request.
3. **Switch layers.** Project Pywel and Abyss separately. Icemoor and Abyss 0089 are about 301 m apart in XZ yet differ by about 1,056 m in height. A cross-layer edge ends in a labelled chip such as **Abyss 0089 · II ↗** in the details panel. Select it to move focus to the other layer. Back returns to the previous site, camera and zoom. If an anchor cannot be projected, keep it on the chart and show a location-unavailable message. Never drop it on the nearest ground icon.
4. **Star chart.** Show the entire unlock graph irrespective of geographic distance. Swap views with the same site, profile revision, ticket balance, selected schedule, reward edition, roll and investment preview. Preserve the same hold and reason. Never reroll, charge, grant, open or teleport on focus, tab switch or Back.

| Visible state | Details and next action |
| --- | --- |
| Lock | Show the predecessor choices joined by **OR**. Focus a qualifying site. |
| Ticket count 0 | Preserve the unlock. Show a verified lower-tier source or the blocker preventing recovery. Basic I needs no ticket. |
| Pause | Show the specific failing check even with a ticket. Keep the card readable, disable spending and link to a separately eligible candidate if one exists. Never switch the offer automatically. |
| Open diamond | Show the exact approved plan. Recheck access and the original hub conditions on confirmation. A remote map browse does not bypass admission. |
| Seal check | Permanent history for this profile. A sealed site can still be held or out of stock. |

## Preview and return

At **Sunrise · II · Borrowed Colors**, Stonemire has unlocked the location. The player sees **Twisted Alliance** and can spare one side of each pact. A faction spawn alone cannot establish a safe player landing. Keep **Open Starpath** unavailable and show **II tickets 1 → 1**. Offer **Inspect Abyss 0089** for comparison. Neither a shared ticket nor a similar reward establishes approval there.

On a ready card show the exact variant, pack plan, risk, marked-group cues, ability to revive, reward family, verified delivery status, expected combat earnings versus the separate seal bonus, ticket and optional investment deltas. Label unverified quantities. Inventory delivery is under test in [#19](https://github.com/alkimiya-works/celestial-path/issues/19). A floating or hard-to-see drop is a known presentation risk. Neither delivery path is promised. A stale preview returns to review before any spend. Confirm a valid opening once through [the existing admission rules](ATLAS.md#planning-contract). Return shows the new seal, outgoing links and actual balances.

## Cost and acceptance

- **First test.** Verify one inert native World Map tab and one fixed icon. Check projection through pan and zoom, layer selection, controller and mouse focus, Back, language changes and a 3440×1440 display. Reuse one preview in both presentations. Defer extra connection drawing if icons or labels collide. A text list of predecessors and destinations must remain usable.
- **Independent delivery.** Keep the current Atlas overlay and star chart usable while native UI is unproven. The same selection and actions can be presented there. Skills keeps Constellation fourth. Its fallback page carries the same points, node details, preview, apply and cancel flow. A native frame containing overlay content is an intermediate result. Test each native tab independently with overlay rendering disabled. No points or marker state go into the campaign save or UI tables.
- **Maintainer checks.** Use a synthetic profile to switch layers and views repeatedly with Sunrise held, zero stock, a sealed but held node and a stale ready offer. Observe zero debits and zero changes to ordinary pins. Then compare one approved opening from a valid hub with a replayed confirmation, an in-place revival and a final return. Check one debit at most and the same selection on return. Disable the mod and verify unchanged vanilla navigation. No native behavior or in-game result is claimed here.
