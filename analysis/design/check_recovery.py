"""Exact start and minute distributions after losing the last III ticket. Offline only."""

from collections import Counter
from math import isclose, sqrt


def steps(tier, win, up, replace):
    """Minutes include setup. State 3 means the first usable III ticket, before spending."""
    yield 1 - win, 1, 4.5
    yield win * up, tier + 1, 8.5
    if tier == 1:
        yield win * (1 - up), 1, 8.5
    else:
        yield win * (1 - up) * replace, 2, 8.5
        yield win * (1 - up) * (1 - replace), 1, 8.5


def moments(rows, cost):
    # Solve (I - Q) x = b twice for E[C] and E[C²], leaving terminal state 3 at zero.
    q = [[sum(p for p, j, _ in row if j == dest) for dest in (1, 2)] for row in rows]
    (a, b), (c, d) = q
    det = (1 - a) * (1 - d) - b * c
    assert det > 0

    def solve(x, y):
        return [((1 - d) * x + b * y) / det, (c * x + (1 - a) * y) / det, 0]

    mean = solve(*(sum(p * cost(t) for p, _, t in row) for row in rows))
    second = solve(*(sum(p * (cost(t)**2 + 2 * cost(t) * mean[j - 1]) for p, j, t in row)
                     for row in rows))
    return [(m, v - m*m) for m, v in zip(mean[:2], second[:2])]


def quantiles(rows, start):
    # Independently propagate time mass by half-minute bins and check both moments.
    pending = Counter({(start, 0): 1.0})
    done = Counter()
    ten = None
    for n in range(1, 2001):
        future = Counter()
        for (i, ticks), mass in pending.items():
            for p, j, minutes in rows[i - 1]:
                end = ticks + int(minutes * 2)
                if j == 3:
                    done[end] += mass * p
                elif p:
                    future[j, end] += mass * p
        pending = future
        if n == 10:
            ten = pending.total()
        if n >= 10 and pending.total() < 1e-14:
            break
    assert isclose(done.total(), 1)
    mean = sum(t/2 * p for t, p in done.items())
    variance = sum((t/2 - mean)**2 * p for t, p in done.items())
    cumulative = 0
    for t, p in sorted(done.items()):
        cumulative += p
        if cumulative >= .9:
            return t/2, ten, mean, variance
    raise AssertionError("unreachable")


def compare(win, up, replace):
    rows = [list(steps(t, win, up, replace)) for t in (1, 2)]
    assert all(isclose(sum(p for p, _, _ in row), 1) for row in rows)
    starts = moments(rows, lambda _: 1)
    times = moments(rows, float)
    for start, ((n, var_n), (minutes, variance)) in enumerate(zip(starts, times), 1):
        p90, ten, m, v = quantiles(rows, start)
        assert isclose(m, minutes) and isclose(v, variance, abs_tol=1e-8)
        assert isclose(n * (4.5 + 4*win), minutes)
        print(f"{win:.0%} {up:.0%} {replace:.0%} from {start}: {n:.2f} starts var {var_n:.2f}, "
              f"{minutes:.2f} min var {variance:.2f} SD {sqrt(variance):.2f} "
              f"p90 {p90:.1f} no III by 10 {ten:.2%}")
    return times


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    assert compare(1, 1, 1) == [(17, 0), (8.5, 0)]
    for params in ((.9, .2, 1), (.9, .4, 1), (.9, .2, .8), (.7, .2, 1)):
        compare(*params)
