"""Exercise the proposed ticket policy against the historical Atlas comparison only."""

import sys
from copy import deepcopy
from itertools import product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_atlas import fixture
from check_atlas_profile import (CARDS, KEYS, MILESTONES, NODES, available, blocked, new, perform,
                                 persist, restore, source, start, win)


def climb(pool):
    """Build a clean history. A hit and an eligible destination are both necessary."""
    p = new()
    for tier in range(1, 6):
        yield p
        choice = min(available(pool, tier, p["cleared"]))
        p = win(start(p, choice, pool), pool, promote=True)


def exercise():
    pool = set(CARDS)
    starts = list(climb(pool))
    assert len(starts) == 5
    for key in sorted(pool):
        tier = NODES[key[0]]["tier"]
        p = starts[tier-1]
        assert key in source(p, pool, tier)
        current = fixture(CARDS[key], "base")
        saved = perform(p, "preview", current=current)
        blocked(saved, "open", current=current, confirmed=0, pool=pool-{key})
        opened = start(p, key, pool)
        assert not any(opened["tickets"])
        stopped = perform(restore(persist(opened)), "interrupted")
        assert stopped["cleared"] == p["cleared"] and stopped["points"] == p["points"]
        assert source(stopped, pool, tier) == available(pool, 1, p["cleared"])
        for dest in range(1, tier+1):
            held = {k for k in pool if NODES[k[0]]["tier"] == dest}
            assert not source(stopped, pool-held, tier)
        for same_tier, next_tier in product((False, True), repeat=2):
            sealed = win(opened, pool, replace=same_tier, promote=next_tier)
            expected = [n for n, hit in ((tier, same_tier), (tier+1, next_tier)) if hit and 2 <= n <= 5]
            assert sealed["history"][-1]["awards"] == expected
            assert sealed["tickets"] == [int(i in expected) for i in range(2, 6)]
            assert sealed["points"] == sum(tier >= n for n in MILESTONES)
            held = win(opened, set(), replace=same_tier, promote=next_tier)
            assert not any(held["tickets"]) and key[0] in held["cleared"]
    # Repeated losses and an outage after the last ticket. Keep seals but block the missing edge.
    p = starts[-1]
    old = deepcopy(p)
    p = perform(start(p, KEYS[-1], pool), "abandoned")
    assert p["cleared"] == old["cleared"] and not any(p["tickets"])
    for blocked_family in ("withdrawal", "component"):
        materials = {k for k in pool if k[2] == "material"}
        eligible = {k for k in materials if not (CARDS[k]["route"]["plan"]["max_withdrawals"]
                    if blocked_family == "withdrawal" else CARDS[k]["quote"]["family"] == "component")}
        assert not source(p, eligible, 5)
        root = next(iter(source(p, eligible, 1)))
        repeat = win(start(p, root, eligible), eligible, promote=True)
        assert not any(repeat["tickets"]) and repeat["cleared"] == p["cleared"]
    for _ in range(2):
        for key in KEYS[:-1]:
            p = win(start(p, key, pool), pool, promote=True)
        assert p["tickets"] == [0, 0, 0, 1]
        p = perform(start(p, KEYS[-1], pool), "abandoned")
    assert p["points"] == len(MILESTONES) and not any(p["tickets"])
    print("All 48 openings, 192 yield branches, empty destinations and repeated I-to-V recovery passed.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    exercise()
