"""Hypothetical topology only. Base post-Umbra proof is separately blocked."""

import sys
from collections import Counter
from itertools import product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_atlas import fixture, index, load, preview, unlocked


def reachability(nodes, cards, content):
    # Evaluate each configuration against its own hypothetical evidence.
    cards = {k: preview(fixture(card, content)) for k, card in cards.items()}

    def reachable(available, prior=()):
        cleared = set(prior)
        while picks := available.intersection(unlocked(nodes, cleared)) - cleared:
            cleared.update(picks)
        return cleared

    def highest(available):
        return max((nodes[s]["tier"] for s in reachable(available)), default=0)

    def eligible(pool, blocked):
        result = set()
        for key in pool:
            card = cards[key]
            dependencies = {key, card["site"], card["variant"], card["objective"], card["quote"]["family"],
                            (card["site"], card["variant"]), key[:3], (card["site"], key[3])}
            if card["route"]["plan"]["max_withdrawals"]:
                dependencies.add("withdrawal")
            if dependencies.isdisjoint(blocked):
                result.add(card["site"])
        return result

    materials = {k for k in cards if k[2] == "material"}
    sockets = set(cards) - materials
    assert highest(eligible(set(), set())) == 0
    for pool in (materials, sockets, set(cards)):
        counts = Counter()
        for flags in product((False, True), repeat=len(nodes)):
            held = {s for s, off in zip(nodes, flags) if off}
            available = eligible(pool, held)
            missing = set(range(1, 6)) - {nodes[s]["tier"] for s in available}
            limit = min(missing, default=6)
            assert reachable(available) == {s for s in available if nodes[s]["tier"] < limit}
            counts[highest(available)] += 1
        assert [counts[i] for i in range(6)] == [32, 24, 36, 18, 9, 9]
        outages = [highest(eligible(pool, {s})) for s in nodes]
        assert outages == [5, 5, 5, 5, 2, 3, 4]
        assert [highest(eligible(pool, {nodes[s]["objective"]})) for s in nodes] == [2, 3, 1, 1, 2, 3, 2]
        for key in pool:
            for failure in (key, key[:3], key[:2], (key[0], key[3])):
                assert not eligible({key}, {failure})
            assert eligible({key}, set()) == {key[0]}
            for blocked in ("withdrawal", "component", "scale", "destruction", "insight"):
                depends = (bool(cards[key]["route"]["plan"]["max_withdrawals"])
                           if blocked == "withdrawal" else cards[key]["quote"]["family"] == blocked)
                assert bool(eligible({key}, {blocked})) != depends
        # Cross site outages with both shared dependencies on these exact, current cards.
        for flags in product((False, True), repeat=len(nodes)):
            held = {s for s, off in zip(nodes, flags, strict=True) if off}
            for leave, component in product((False, True), repeat=2):
                blocked = held | (set() if leave else {"withdrawal"}) | (set() if component else {"component"})
                active = eligible(pool, blocked)
                tiers = {nodes[s]["tier"] for s in active}
                assert highest(active) == min(set(range(1, 7)) - tiers) - 1
                if not leave or (pool == materials and not component):
                    assert highest(active) <= 1
        assert highest(eligible(pool, {"withdrawal"})) == 1
        assert highest(eligible(pool, {"withdrawal", "component"})) == 1
        assert highest(eligible(pool, {"component"})) == (1 if pool == materials else 5)
        assert highest(eligible(pool, {"scale"})) == (2 if pool == materials else 5)
        assert highest(eligible(pool, {"destruction"})) == (2 if pool == sockets else 5)
        assert highest(eligible(pool, {"insight"})) == (3 if pool == sockets else 5)
    assert highest(eligible(cards, {"scale", "destruction"})) == 2
    assert highest(eligible(cards, {"component", "insight"})) == 3
    # The II socket cards can each restore II in isolation. Neither fixes IV.
    for s in ("sunrise", "abyss_0089"):
        for variant in nodes[s]["variants"]:
            pool = materials | {(s, variant, "socket", 0)}
            assert highest(eligible(pool, {"component"})) == 3
            assert highest(eligible(pool, {"component", "withdrawal"})) == 1
            pool.add(("red_mountain", "normal", "socket", 0))
            assert highest(eligible(pool, {"component"})) == 5
    # One held variant never inherits another's evidence. Repeated clears count once.
    for key in cards:
        assert highest(eligible(set(cards) - {key}, set())) == 5
    assert reachable({"icemoor"}, ["stone_altar", "sunrise"]) == {"stone_altar", "sunrise", "icemoor"}
    print(content, "3 pools × 128 site subsets, per-site ceilings", outages,
          "and shared dependency outages passed")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    atlas, data, cards, _ = load()
    for content in ("base", "dlc_01"):
        reachability(index(atlas["nodes"], "site"), cards, content)
