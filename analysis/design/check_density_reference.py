"""Reproduce the dev.7 reference layout and admission examples without the game."""
from itertools import product
from math import cos, dist, isclose, sin, tau

PACK, THRESHOLD, SECTORS = 40, 20, 6
RADIUS, SPREAD = 16, 10
GAP_MS, INTERVAL_MS = 2000, 150


def point(pack, slot):
    """One-based pack and member, stationary player at the origin facing +Z."""
    a = tau * ((pack - 1) % SECTORS) / SECTORS
    b = a + tau * (slot - 1) / PACK
    return RADIUS * sin(a) + SPREAD * sin(b), RADIUS * cos(a) + SPREAD * cos(b)


def can_issue(live, pending, *, free=1024, gap_ms=GAP_MS, fps=15):
    """Count and clock gate for a full pack only. No placement approval."""
    earlier = live + pending
    return (free >= 2 * PACK + 16 and gap_ms >= GAP_MS and earlier <= THRESHOLD
            and not (earlier and 0 < fps < 15))


def check():
    assert can_issue(19, 1) and can_issue(20, 0)
    assert not can_issue(20, 1) and not can_issue(21, 0)
    assert can_issue(20, 0, free=96) and not can_issue(20, 0, free=95)
    assert not can_issue(20, 0, gap_ms=1999)
    assert not can_issue(19, 1, fps=14) and can_issue(0, 0, fps=14)
    assert can_issue(20, 0, fps=0)
    for total, packs in ((320, 8), (400, 10)):
        assert total == packs * PACK
        # Upper-envelope example with no companions in the primary count.
        admitted = [0] + [THRESHOLD] * (packs - 1)
        assert max(n + PACK for n in admitted) == 60
        assert all(can_issue(n, 0, free=1024 - 2 * PACK * i) for i, n in enumerate(admitted))
        print(total, "planned primaries in", packs, "packs, peak budget 60")

    slots = range(1, PACK + 1)
    reaches = [dist((0, 0), point(1, j)) for j in slots]
    chord = dist(point(1, 1), point(1, 2))
    assert isclose(min(reaches), 6) and isclose(max(reaches), 26)
    assert isclose(chord, 2 * SPREAD * sin(tau / (2 * PACK)))
    assert (PACK - 1) * INTERVAL_MS == 5850
    for pack in range(1, SECTORS + 1):
        adjacent = [(dist(point(pack, i), point(pack + 1, j)), i, j)
                    for i, j in product(slots, repeat=2)]
        closest, first, second = min(adjacent)
        assert (first, second) == (10, 32) and round(closest, 3) == 0.457
        assert sum(d < 1.4 for d, _, _ in adjacent) == 8
        assert all(point(pack, j) == point(pack + SECTORS, j) for j in slots)
    print(f"Within pack {chord:.3f} m, adjacent packs {closest:.3f} m at slots {first}/{second}")
    print("Offline reference only. No live placement or timing approval.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled.")
    check()
