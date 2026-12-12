"""Independent reward study. Enumerate physical pieces without importing the route model."""

from collections import Counter
from decimal import Decimal, ROUND_HALF_UP
from fractions import Fraction as F
from itertools import product
import json
from math import prod
from pathlib import Path

DESIGN = Path(__file__).resolve().parents[2] / "design"


def rounded(value, places=2):
    x = F(value)
    return str((Decimal(x.numerator) / x.denominator).quantize(Decimal(1).scaleb(-places), ROUND_HALF_UP))


def passage(odds, goal):
    """Enumerate prefixes, optionally setting direct IIIs aside until a pair or fusion."""
    probabilities = [F(n, 100) for n in odds]
    usable = 1 if goal == "own" else sum(probabilities[:2])
    draws = range(3 if goal == "own" else 2)
    first = Counter()
    for path in product(draws, repeat=4):
        probability = prod(probabilities[i] / usable for i in path)
        pieces = [0, 0, 0]
        for n, rank in enumerate(path, 1):
            pieces[rank] += 1
            pair = max(pieces[:2]) >= 2
            if pieces[0] == 2:
                pieces[0] -= 2
                pieces[1] += 1
            if (pair if goal == "pair" else pieces[1] == 2 or pieces[2]):
                first[n] += probability
                break
    assert first.total() == 1
    return sum(n * p for n, p in first.items()) / usable, first


def continuation(spare):
    stock = Counter({1: F(1)})
    for _ in range(10):
        after = Counter({0: stock[0]})
        for n in range(1, 4):
            after[n-1] += stock[n] * F(1, 10)
            after[n] += stock[n] * F(9, 10) * (1-spare)
            after[min(3, n+1)] += stock[n] * F(9, 10) * spare
        stock = after
        assert stock.total() == 1
    return 1-stock[0]


def compare(odds, doc):
    means = []
    for risk, p, win in (("standard", F(95, 100), 8), ("higher", F(85, 100), 9)):
        weights = odds[5, risk]["purge"]
        own, first = passage(weights, "own")
        pair, _ = passage(weights, "pair")
        fusion, _ = passage(weights, "fusion")
        a, b, _ = (F(w, 100) for w in weights)
        assert own == 1 + a + b + a*a + 2*a*b + a**3
        means.append(own)
        # Expected cycle time divided by chance of a useful success.
        cycle = (p*win + (1-p)*4 + F(1, 2)) / p
        survival = sum(mass * p**n for n, mass in first.items())
        results = [rounded(x, 6) for x in (own, pair, fusion)]
        results += [rounded(x * cycle) for x in (own, pair, fusion)]
        results += [rounded(own * (cycle + F(3, 2)/p)), rounded(own * cycle / F(3, 4)),
                    rounded(100*survival) + "%"]
        print(risk, "own/pair/fusion clears, minutes, setup, availability, survival", *results)
        assert all(value in doc for value in results)
    assert means == [F("3.037125"), F("2.829093")]
    assert rounded(100*(means[0]/means[1]-1)) + "%" in doc
    for chance in (continuation(0), continuation(F(1, 5)), F(4, 5)**10, F(3, 4)**4):
        assert rounded(100*chance) + "%" in doc
    assert str(float(sum(F(4, 5)**n for n in range(6)))) in doc
    for active in ("301.86", "304.20"):
        assert rounded(F(active)*F(95, 100)) in doc
    print("Supply, preparation, failure, speed and break-even checks passed.")


def ledger(odds, doc):
    # Each line has a distinct new start. None is an existing-run retry.
    starts = [(5, "D", 41), (5, None, None), (5, "D", 50), (5, "D", 74),
              (4, "component", 59), (None, None, None), (4, "component", 8),
              (4, "I", 70), (4, "I", 88), (5, "D", 22)]
    promotions = iter((65, 12, 55, 80))
    stock = Counter({5: 2, 4: 1, None: 1})
    pieces = Counter()
    elapsed = F(0)
    grants = 0
    for n, (tier, family, draw) in enumerate(starts, 1):
        assert stock[tier] > 0
        stock[tier] -= 1
        elapsed += 30
        if family:
            stock[tier] += 1
            grants += 1
            elapsed += F("476.1" if tier == 5 else "536.55")
            if tier == 4 and next(promotions) < 20:
                stock[5] += 1
            weights = odds[tier, "higher"]["purge" if tier == 5 else "hunt"]
            rank = next(i+1 for i in range(3) if sum(weights[:i+1]) > draw)
            if family == "component":
                pieces[family] += rank
            else:
                pieces[family, rank] += 1
                for r in (1, 2):
                    if pieces[family, r] >= 2:
                        pieces[family, r] -= 2
                        pieces[family, r+1] += 1
        else:
            elapsed += 180 if tier is None else 240
        if n == 7:
            assert pieces["component"] == 3
            pieces["component"] -= 3
        assert pieces["D", 3] == int(n >= 4) and pieces["I", 3] == int(n >= 9)
        row, = (line for line in doc.splitlines() if line.startswith(f"| {n} |"))
        assert f"| {stock[5]}, {stock[4]} | {rounded(elapsed / 60)} |" in row
    assert stock == {5: 2, 4: 1, None: 0} and grants == 8
    assert +pieces == {("D", 3): 1, ("I", 3): 1, ("D", 1): 1}
    print("Ten starts, eight ordinary receipts, two completed sockets, one craft and one spare.")


def saturation(weights, doc):
    """Cap useful input at one matching III. Surplus has no presumed resale or recycling value."""
    for risk in ("standard", "higher"):
        distribution = Counter({0: F(1)})
        for clear in range(1, 11):
            after = Counter()
            for total, mass in distribution.items():
                for gain, weight in zip((1, 2, 4), weights[5, risk]["purge"], strict=True):
                    after[total + gain] += mass * F(weight, 100)
            distribution = after
            assert after.total() == 1
            if clear in (1, 4, 10):
                gross = sum(n * p for n, p in after.items())
                useful = sum(min(n, 4) * p for n, p in after.items())
                assert useful == (gross if clear == 1 else 4)
                assert f"| {risk} | {clear} | {rounded(gross)} | {rounded(useful)} | {rounded(gross-useful)} |" in doc
    print("One remaining socket saturates by four deliveries. Checked surplus at 1, 4 and 10.")


def retention(doc):
    """Replay one higher-tier run using the illustrative example from issue 42."""
    example = {"E": 2, "B": 6}

    def replay(events):
        earnings = []
        tickets = investment = requests = 0
        ended = False
        for event in events:
            if ended:
                continue
            if event == "commit":
                if not tickets:
                    tickets += 1
                    investment += 4
            elif event == "confirmed E":
                if "E" not in earnings:
                    earnings.append("E")
            elif event in ("abandon", "fail", "seal"):
                ended = True
                if event == "seal":
                    earnings.append("B")
                    requests += 1  # Hypothetical eligible vanilla offer only.
            else:
                assert event in ("blocked", "unconfirmed", "withdraw", "fall", "revive", "reload")
        balance = 10 - investment + sum(example[e] for e in earnings)
        return " + ".join(earnings), tickets, requests, balance

    opening = ["commit", "unconfirmed"]
    assert replay(["blocked"]) == ("", 0, 0, 10)
    assert replay(opening + ["abandon"]) == ("", 1, 0, 6)
    first = opening + ["confirmed E"]
    revived = first + ["withdraw", "fall", "fall", "revive", "reload", "commit", "confirmed E"]
    late = ["reload", "confirmed E", "withdraw", "fall", "revive", "seal", "seal"]
    for events, label, expected, requests in (
        (first + ["withdraw"], "First group resolved, then survivors withdraw", "E", 0),
        (revived, "Character falls and revives near the current encounter", "E", 0),
        (first + ["abandon"] + late, "**Run abandoned** after the first group", "E", 0),
        (revived + ["fail"] + late, "**Run failed** after revival", "E", 0),
        (revived + ["seal"] + late, "**Rift sealed** after revival", "E + B", 1),
    ):
        assert replay(events) == (expected, 1, requests, 14 if expected == "E + B" else 8), label
        assert f"| {label} | {expected} | {requests} |" in doc, label
    print("Star Remnants decision table passed for withdrawal, revival, abandonment, failure and sealing.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O.")
    data = json.loads((DESIGN / "data/rewards.json").read_text("utf-8"))
    study = (DESIGN / "REWARD_LOOP.md").read_text("utf-8")
    weights = {(r["tier"], r["risk"]): r for r in data["weights_pct"]}
    compare(weights, study)
    ledger(weights, study)
    saturation(weights, study)
    retention((DESIGN / "REWARDS.md").read_text("utf-8"))
