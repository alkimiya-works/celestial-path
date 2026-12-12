"""Exercise all held Atlas v5 choices with explicit, in-memory test approvals."""

import sys
from collections import Counter
from copy import deepcopy
from itertools import product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_atlas import fixture, preview, reject
from check_atlas_profile import (CARDS, KEYS, MILESTONES, NODES, available, blocked, new, perform,
                                 persist, restore, review, source, start, win)


def climb(pool):
    """Build a clean history. A hit and an eligible destination are both necessary."""
    p = new()
    for tier in range(1, 6):
        yield p
        choice = min(available(pool, tier, p["cleared"]))
        p = win(start(p, choice, pool), pool, promote=True)


def refusal(saved, current, pool):
    before = persist(saved)
    reject(review, saved, current, pool)
    blocked(saved, "open", current=current, confirmed=saved["plan"]["investment"], pool=pool)
    assert persist(saved) == before


def free_roots(fresh, depleted, pool):
    """The chart stays unlocked even when both first landings fail."""
    paid = {k for k in pool if NODES[k[0]]["tier"] > 1}
    roots = pool - paid
    assert len(roots) == 8 and not any(depleted["tickets"])
    for p, target in ((fresh, 1), (depleted, 5)):
        before = persist(p)
        assert not source(p, paid, target)
        for key in roots:
            current = dict(fixture(CARDS[key], "base"), investment=0 if target == 1 else 4)
            saved = perform(p, "preview", current=current)
            refusal(saved, current, paid)
            # No other layouts, variants or editions inherit even this one test approval.
            eligible = paid | {key}
            assert source(p, eligible, target) == {key}
            for field in ("first_arrival", "floor", "placement", "transform", "safe_return"):
                refusal(saved, dict(current, **{field: None}), eligible)
            next_state = win(start(p, key, eligible), eligible, promote=True)
            assert next_state["history"][-1]["debit"] == 0
            assert next_state["tickets"] == [1, 0, 0, 0]
            assert set(p["unlocked"]) <= set(next_state["unlocked"])
            if target == 5:
                assert source(next_state, eligible, target) == available(eligible, 2, p["cleared"])
        assert persist(p) == before


def exercise():
    pool = set(CARDS)
    starts = list(climb(pool))
    assert len(starts) == 5
    charges = Counter()
    substitutions = 0
    for key in sorted(pool):
        tier = NODES[key[0]]["tier"]
        p = starts[tier-1]
        assert key in source(p, pool, tier)
        current = fixture(CARDS[key], "base")
        saved = restore(persist(perform(p, "preview", current=current)))
        assert review(saved, current, pool) == key
        refusal(saved, current, pool-{key})
        refusal(saved, dict(current, placement=None), pool)
        refusal(saved, dict(current, reward_proof=None), pool)
        refusal(saved, dict(current, story=False), pool)
        for other in sorted(pool):
            if other[:3] != key[:3] or other == key:
                continue
            alternative = fixture(CARDS[other], "base")
            assert current["card"]["quote"] == alternative["card"]["quote"]
            refusal(saved, alternative, pool)
            # Even a fully valid substitute, with its own fresh digest and both
            # visible copies replaced, fails the independent selection check.
            swapped = deepcopy(saved)
            swapped["plan"] = swapped["offers"][key[0]] = preview(alternative)
            reject(review, swapped, alternative, pool)
            blocked(swapped, "open", current=alternative, confirmed=0, pool=pool)
            reject(persist, swapped)
            substitutions += 1
        # Open the exact restored offer after the refused attempts.
        opened = perform(saved, "open", pool=pool, current=current, confirmed=0)
        opened = perform(opened, "control")
        assert not any(opened["tickets"])
        debit = sum(p["tickets"]) - sum(opened["tickets"])
        assert debit == opened["active"]["debit"] == int(tier > 1)
        charges[opened["plan"]["layout_index"], debit] += 1
        blocked(opened, "open", current=current, confirmed=0, pool=pool)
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
    assert charges == {(0, 0): 8, (0, 1): 20, (1, 1): 16, (2, 1): 4}
    assert substitutions == 48
    print("Draw index and debit:", dict(sorted(charges.items())), "Same-risk substitutions rejected:", substitutions)
    # Repeated losses and an outage after the last ticket. Keep seals but block the missing edge.
    p = starts[-1]
    old = deepcopy(p)
    p = perform(start(p, KEYS[-1], pool), "abandoned")
    assert p["cleared"] == old["cleared"] and not any(p["tickets"])
    free_roots(dict(starts[0], remnants=0, boss_stock=0), p, pool)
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
    print("Both roots held and independently restored, fresh and depleted. All 48 openings, "
          "192 yield branches, empty destinations and repeated I-to-V recovery passed.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    exercise()
