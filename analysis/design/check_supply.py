"""Historical counterfactuals only. Issue 16 supply study v1. Exact offline probabilities, no runtime or profile IO."""

from collections import Counter
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import product
from math import comb


@dataclass(frozen=True)
class Supply:
    label: str
    start: int = 1
    spare: F = F(0)
    fallback: bool = False
    free: bool = False


FREE = Supply("free", 0, free=True)
ONE = Supply("one")
THREE = Supply("three", 3)
SPARE = Supply("spare", spare=F(1, 5))
SAFE = Supply("protected", fallback=True)
BOTH = Supply("protected+spare", spare=F(1, 5), fallback=True)
VARIANTS = (FREE, ONE, THREE, SPARE, SAFE, BOTH)
CAP = 3
PROMOTE = F(1, 5)
BACKSTOP = 6


def probability(previous_loss, clustered):
    # Stationary 90% wins. After a loss, the next loss has probability 55%.
    if previous_loss is None or not clustered:
        return F(9, 10)
    return F(9, 20) if previous_loss else F(19, 20)


def stock(policy, held, won):
    if policy.free:
        yield 0, F(1)
    elif not won:
        yield max(0, held - 1), F(1)
    else:
        # A basic recovery win restores ordinary stock from zero.
        yield max(1, held), 1 - policy.spare
        if policy.spare:
            yield min(CAP, max(1, held) + 1), policy.spare


def distribution(policy, protect=False, clustered=False, horizon=20, closed=()):
    """First empty stock and first usable promotion. Keep farming this tier after either."""
    # State holds balance, last outcome, number of wins, qualifying misses (-1 if hit),
    # and whether the regular balance has ever reached zero.
    states = {(policy.start, None, 0, 0, False): F(1)}
    empty, earned, minutes, stopped, at_zero = (Counter() for _ in range(5))
    for n in range(1, horizon + 1):
        new = Counter()
        for (held, loss, wins, misses, depleted), mass in states.items():
            if held == 0 and not (policy.free or policy.fallback):
                new[held, loss, wins, misses, depleted] += mass
                continue
            q = probability(loss, clustered)
            for won, p in ((False, 1 - q), (True, q)):
                fresh = won and not policy.free and not held
                weight = mass * p
                dry = not policy.free and not won and held == 1
                if dry and not depleted:
                    empty[n] += weight
                if dry and not policy.fallback and misses >= 0:
                    stopped[n] += weight
                eligible = won and misses >= 0 and n not in closed
                chance = 0
                if eligible:
                    chance = 1 if policy.free or (protect and misses + 1 == BACKSTOP) else PROMOTE
                    earned[n] += weight * chance
                    minutes[F(17, 2) * (wins + 1) + F(9, 2) * (n - wins - 1)] += weight * chance
                for balance, share in stock(policy, held, won):
                    key = balance, not won, wins + won
                    if chance:
                        new[*key, -1, depleted or dry] += weight * share * chance
                    if chance != 1:
                        new[*key, misses + eligible, depleted or dry] += weight * share * (1 - chance)
                    assert 0 <= balance <= CAP and (not fresh or balance > 0)
        states = new
        assert sum(states.values()) == 1
        at_zero[n] = sum(m for (b, *_), m in states.items() if not policy.free and b == 0)
        assert sum(empty.values()) == sum(m for (*_, depleted), m in states.items() if depleted)
        assert sum(earned.values()) == sum(m for (_, _, _, k, _), m in states.items() if k < 0)
        assert sum(earned.values()) == sum(minutes.values())
        assert sum(stopped.values()) + sum(earned.values()) <= 1
    return empty, earned, minutes, stopped, at_zero


def enumerate_paths(policy, protect, clustered, closed, horizon=10):
    """Independent oracle. Enumerate W/L histories, integrate spare draws in fifths.

    Compute cumulative promotion from the eligible-win count on each prefix.
    Force the first zero absorbing for the stock calculation only. A protected
    player can continue to promote. Future outcomes integrate to probability one.
    """
    stockout, promotion, clock = Counter(), Counter(), Counter()
    for path in product((0, 1), repeat=horizon):
        weight = 1
        for i, won in enumerate(path):
            p = (19 if path[i - 1] else 9) if clustered and i else 18
            weight *= p if won else 20 - p
        mass = F(weight, 20 ** horizon)
        counts = [0, 0, 0, 0]
        counts[policy.start] = 1
        eligible = elapsed = 0
        for n, won in enumerate(path, 1):
            elapsed += 17 if won else 9
            if won and n not in closed:
                eligible += 1
                if policy.free:
                    hit = int(eligible == 1)
                elif protect and eligible >= 6:
                    hit = F(4, 5)**5 if eligible == 6 else 0
                else:
                    hit = F(4 ** (eligible - 1), 5 ** eligible)
                live = 1 if policy.fallback or policy.free else F(sum(counts[1:]), sum(counts))
                promotion[n] += mass * live * hit
                clock[F(elapsed, 2)] += mass * live * hit
            a, b, c, d = counts
            if not won and not policy.free:
                stockout[n] += mass * F(b, sum(counts))
                counts = [a + b, c, d, 0]
            elif won and policy.spare:
                assert policy.spare == F(1, 5)
                counts = [5*a, 4*b, b + 4*c, c + 5*d]
    return stockout, promotion, clock


def cumulative(pmf, n):
    return sum(p for t, p in pmf.items() if t <= n)


def quantile(pmf, percent):
    total = 0
    for t in sorted(pmf):
        total += pmf[t]
        if total >= F(percent, 100):
            return float(t)
    return "unreached"


def check():
    print("Historical comparisons only. Protection and free paid tiers are counterfactuals.")
    paths = 0
    for policy, protect, clustered in product(VARIANTS, (False, True), (False, True)):
        closed = {2, 3, 4}
        for blocked in (set(), closed):
            dp = distribution(policy, protect, clustered, 10, blocked)
            assert dp[:3] == enumerate_paths(policy, protect, clustered, blocked)
            paths += 2**10
        empty, earned, clock, stopped, zero = distribution(policy, protect, clustered)
        if not clustered:
            for n in range(1, 21):
                if policy in (ONE, THREE):
                    survive = sum(F(comb(n, k) * 9**(n - k), 10**n)
                                  for k in range(min(policy.start, n + 1)))
                    assert cumulative(empty, n) == 1 - survive == zero[n]
                if policy.fallback:
                    tail = sum(F(comb(n, k) * 9**k, 10**n) * F(4, 5)**k
                               for k in range(min(6 if protect else n + 1, n + 1)))
                    assert 1 - cumulative(earned, n) == tail
        if not protect:
            assert empty == distribution(policy, True, clustered)[0]
        print(policy.label, "cluster" if clustered else "iid", "six" if protect else "raw",
              "first zero / first promotion CDF @1,3,6,10,20",
              *[[f"{100*float(cumulative(row,n)):.4f}" for n in (1, 3, 6, 10, 20)]
                for row in (empty, earned)],
              "empty / stopped before promotion @10",
              f"{float(zero[10]):.6f}", f"{float(cumulative(stopped,10)):.6f}",
              "attempt / minute percentiles 50,90,95 (20 attempts)",
              *[[quantile(row, p) for p in (50, 90, 95)] for row in (earned, clock)])
    for protected in (False, True):
        blocked = distribution(SAFE, protected, horizon=10, closed={2, 3, 4})
        assert not any(blocked[1][n] for n in (2, 3, 4))
        assert not distribution(SAFE, protected, horizon=10, closed=range(1, 11))[1]
        print("Held 2-4", protected, "promotion by 10", float(sum(blocked[1].values())))
    assert round(1 - float(sum(distribution(SPARE, horizon=10)[0].values())), 4) == .6051
    # Two farming choices with the same access chance per success. No gate or price implied.
    for q, win_s in ((F(95, 100), 480), (F(85, 100), 540)):
        successful_minutes = (win_s + 30 + (1 - q) / q * 270) / 60
        for attempts in (F(1), F(5), sum((1 - PROMOTE)**k for k in range(BACKSTOP))):
            print("Win rate", float(q), "expected minutes", round(float(attempts * successful_minutes), 3))
    print("Exact path comparisons passed:", paths, "weighted histories. Offline estimates only.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O to enable verification")
    check()
