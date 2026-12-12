"""Check hypothetical wall budgets, upgrade arithmetic and optional coded observations."""

from collections import Counter
from decimal import Decimal, ROUND_HALF_UP
from fractions import Fraction as F
from itertools import product
import argparse
import sys
from math import prod
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_rewards import DESIGN, ROUTES, check_all, controls, inputs, load, resolve, routes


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
    print("Supply, preparation, failure, speed and break-even checks passed.")


def ledger(odds, doc, p):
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
        elapsed += F(str(p["economy"]["setup_min"]))
        if family:
            stock[tier] += 1
            grants += 1
            elapsed += p["economy"]["enhanced_min"]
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
            elapsed += p["journey"]["boss_min"] if tier is None else p["economy"]["loss_min"]
        if n == 7:
            assert pieces["component"] == 3
            pieces["component"] -= 3
        assert pieces["D", 3] == int(n >= 4) and pieces["I", 3] == int(n >= 9)
        row, = (line for line in doc.splitlines() if line.startswith(f"| {n} |"))
        assert f"| {stock[5]}, {stock[4]} | {rounded(elapsed)} |" in row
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


def proof_costs(docs, study):
    """Replay one ordered selective finish per route. Times never follow from these counts."""
    obj = docs["objectives"]
    for row in routes(obj):
        plan, roles, goals = resolve(obj, row)
        thresholds, minimum, withdrawals, pending = ROUTES[row["id"], row["variant"]]
        cumulative, counts = set(), []
        for i, options in enumerate(goals.values(), 1):
            assert not cumulative.intersection(options[0])
            cumulative.update(options[0])
            if i in thresholds:
                counts.append(len(cumulative))
        assert len(cumulative) == minimum and len(roles) - minimum == withdrawals
        assert sum(k[2] == plan["pack_count"] for k in roles.keys()-cumulative) == pending
        assert f'| {row["title"]} | {" / ".join(map(str, counts))} | {withdrawals} | {pending} |' in study
    odds = next(w["hunt"] for w in docs["rewards"]["weights_pct"] if w["tier"] == 4 and w["risk"] == "higher")
    assert sum(i*p for i, p in enumerate(odds, 1)) == 149
    assert all(149 < plan["minimum_target_deaths"] <= 320 for plan in docs["tiers"]["routes"])
    print("Verified 24 proof counts in schedule order, including selective exits and all-death finishes.")


def economics(docs, study):
    p = docs["progression"]
    e = p["economy"]
    arms = controls(p, docs["rewards"])
    lower = F(str(e["lower_success"]))
    promotion = F(str(e["promotion"][1]))
    n2 = 1/(lower*promotion)
    n1 = (1+(1-lower)*n2)*n2
    fees = [(0, e["seal_by_tier"][2]), *e["enhanced_fee_bonus"]]
    loot = p["journey"]["pickup_units_per_start"]
    for trial, increments in arms.items():
        earned = [F(sum(inc for q, inc in increments.items() if q <= threshold), 4)
                  for threshold in (25, 40, 50, 75, 100)]
        assert earned[-1] == e["combat_credit"]
        assert earned[2] == (F(1, 2) if trial == "C" else e["failure_credit"])
        assert 4/earned[2] == (8 if trial == "C" else 4)
        for budget, setup, win, loss, exits in (
            ("Control", F(str(e["setup_min"])), e["seal_min"], e["loss_min"], (2, 4, 6)),
            ("Fast", F(1, 2), 4, 2, (1, 2, 3)),
            ("Cheap reset", F(1, 10), 8, 4, (F(2, 5), 1, F(5, 2))),
            ("Slow return", F(2), 8, 4, (2, 4, 6)),
        ):
            wall = setup+lower*win+(1-lower)*loss
            rate = (lower*(earned[4]+e["seal_by_tier"][0])+(1-lower)*earned[2])/wall
            rates = [rate, *(v/(setup+t) for v, t in zip((earned[0], earned[2], earned[3]), exits, strict=True)),
                     earned[4]/rate-setup, loot/wall, loot/(setup+exits[0])]
            line = "| " + " | ".join([budget, trial, *(rounded(x, 3) for x in rates)]) + " |"
            assert line in study, line
            if budget == "Cheap reset":
                assert (max(rates[1:4]) < rate) == (trial == "C")
                # Exit while full proof awaits a departure. Compare exact fractions on both sides.
                tie = 2*F(77, 1)/F("54.5" if trial == "C" else "55") - F(1, 10)
                assert rates[4] == tie and earned[-1]/(setup + tie) == rate
                assert earned[-1]/(setup + tie - F(1, 1000)) > rate > earned[-1]/(setup + tie + F(1, 1000))
                assert (earned[-1]/(setup + F("2.71")) > rate) == (trial == "C")
        # Tier III after losing the last ticket. Earn replacement from free I with no reserve.
        setup, win, loss = F(str(e["setup_min"])), e["seal_min"], e["loss_min"]
        recovery = (n1+n2)*(setup+lower*win+(1-lower)*loss)
        income = sum(starts*(lower*(earned[-1]+bonus)+(1-lower)*earned[2])
                     for starts, bonus in zip((n1, n2), e["seal_by_tier"][:2], strict=True))
        rates = []
        for fee, bonus in fees:
            q = F(str(e["enhanced_success"] if fee else e["success"]))
            duration = e["enhanced_min"] if fee else win
            net = q*(earned[-1]+bonus)+(1-q)*(earned[2]+income)-fee
            rates.append(net/(setup+q*duration+(1-q)*(loss+recovery)))
        line = "| " + " | ".join([trial, rounded(recovery), rounded(income, 3),
                                  *(rounded(x, 3) for x in rates)]) + " |"
        assert line in study, line
    print("Free I exits, half-loss, late abort bounds and III replacement costs agree for A/B/C.")


def observations(data):
    """Summarize footage-coded data using the progression study interface. No inferred contacts."""
    if type(data["schema_version"]) is not int or data["schema_version"] != 1 or data["source"] != "footage":
        raise ValueError("expected footage v1")
    if not isinstance(data["runs"], list) or not data["runs"]:
        raise ValueError("empty runs")
    seen, totals = set(), {}
    for row in data["runs"]:
        run, arm, result = row["run"], row["arm"], row["result"]
        if (not all(isinstance(s, str) and s.strip() for s in (run, arm)) or run in seen
                or result not in ("seal", "fail", "abandon")):
            raise ValueError("bad run, arm or result")
        seen.add(run)
        seconds, previous, active = row["elapsed_s"], 0, 0
        intervals, contacts = row["active_intervals_s"], row["engaged_primary_ids"]
        if (type(seconds) not in (int, float) or seconds <= 0 or not isinstance(intervals, list)
                or not isinstance(contacts, list) or any(not isinstance(c, str) or not c.strip() for c in contacts)):
            raise ValueError("invalid time or actor IDs")
        for start, end in intervals:
            if (type(start) not in (int, float) or type(end) not in (int, float)
                    or not previous <= start < end <= seconds):
                raise ValueError("overlapping or invalid interval")
            active += end-start
            previous = end
        earned, bonus, fee, pickups = (row[k] for k in ("earned", "seal_bonus", "fee", "pickups"))
        scale = row.get("marks_per_unit", 1)
        if (type(scale) is not int or scale not in (1, 4) or (result != "seal" and bonus)
                or any(type(x) is not int or x < 0 for x in (earned, bonus, fee, pickups))):
            raise ValueError("invalid receipt")
        group = totals.setdefault((arm, result, scale), Counter())
        group.update(n=1, elapsed=seconds, active=active, contacts=len(set(contacts)),
                     net=F(earned+bonus-fee, scale), pickups=pickups)
    return totals


def check_import():
    row = dict(run="sample", arm="synthetic", result="fail", elapsed_s=10, active_intervals_s=[[1, 3], [4, 5]],
               engaged_primary_ids=["a", "b", "b"], earned=2, seal_bonus=0, fee=16, pickups=1, marks_per_unit=4)
    sample = dict(schema_version=1, source="footage", runs=[row])
    totals = observations(sample)["synthetic", "fail", 4]
    assert totals["active"] == 3 and totals["contacts"] == 2 and totals["net"] == F(-7, 2)
    full = row | dict(engaged_primary_ids=[str(i) for i in range(320)], result="abandon", earned=8)
    trial = observations(sample | dict(runs=[full]))["synthetic", "abandon", 4]
    assert trial["contacts"] == 320 and trial["net"] == -2
    for change in (dict(source="log"), dict(runs=[row, row]), dict(runs=[]),
                   *(dict(runs=[row | update]) for update in (dict(seal_bonus=1), dict(earned=True),
                     dict(active_intervals_s=[[1, 4], [3, 7]]), dict(engaged_primary_ids=2), dict(marks_per_unit=3)))):
        try:
            observations(sample | change)
        except ValueError:
            continue
        raise AssertionError("invalid observation accepted")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--observations", type=Path, help="Optional local footage-coded JSON")
    args = parser.parse_args()
    docs = inputs()
    check_all(docs)
    study = (DESIGN / "REWARD_LOOP.md").read_text("utf-8")
    weights = {(r["tier"], r["risk"]): r for r in docs["rewards"]["weights_pct"]}
    compare(weights, study)
    ledger(weights, study, docs["progression"])
    saturation(weights, study)
    proof_costs(docs, study)
    economics(docs, study)
    check_import()
    if args.observations:
        for key, group in sorted(observations(load(args.observations)).items()):
            print(key, "n", group["n"], "mean active s", group["active"]/group["n"],
                  "mean engaged", group["contacts"]/group["n"],
                  "net/min", float(group["net"])*60/group["elapsed"],
                  "pickups/min", group["pickups"]*60/group["elapsed"],
                  "net/active hour", float(group["net"])*3600/group["active"] if group["active"] else "unknown")
