"""Model clear rewards against the current designs. No engine or game access."""

from collections import Counter
from fractions import Fraction
from itertools import product
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
DESIGN = ROOT / "design"
PENDING = {
    "objectives": "cb4edd65f667b081f565408ea9e7e087b16333ea",
    "tiers": "a76c2e24b971349fd4ee8e2a6c3b6cceeef57a7e",
    "modifiers": "a76c2e24b971349fd4ee8e2a6c3b6cceeef57a7e",
}
GOALS = {"purge": ("all", {"bandit": 12}), "hunt": ("all", {"leader": 3}),
         "twisted_chronicle": ("any", {"soldier": 6, "bandit": 6})}
STOPS = ["abort", "player_death", "timeout", "boundary_failure"]


def unique(pairs):
    obj = dict(pairs)
    assert len(obj) == len(pairs), "Duplicate JSON field"
    return obj


def draft(name):
    path = DESIGN / "data" / f"{name}.json"
    if name in PENDING and sys.argv[1:] == ["--stdin"]:
        raw = sys.stdin.readline()
    elif path.exists():
        raw = path.read_bytes()
    else:
        ref = PENDING[name] + ":design/data/" + path.name
        raw = subprocess.check_output(["git", "show", ref], cwd=ROOT)
        print(f"Using {ref}")
    data = json.loads(raw, object_pairs_hook=unique)
    assert type(data["schema_version"]) is int and data["schema_version"] == 1
    assert data["status"] == "pending_playtest"
    return data


def layouts(tier, baseline, pool):
    axes = []
    for slot, field in (("prefix", "radius_m"), ("suffix", "spread_m")):
        options = []
        for mod in pool["modifiers"]:
            if mod["slot"] == slot:
                assert mod["set"] == field
                for value in mod["values_by_tier"][tier["tier"] - 1]:
                    low, high = pool["limits"][field]
                    assert low <= value <= high
                    options.append((mod["id"], value))
        assert tier[slot + "es"] == int(bool(options))
        axes.append(options or [(None, baseline[field])])
    limits = pool["limits"]
    for (prefix, r), (suffix, s) in product(*axes):
        if [prefix, suffix] in pool["selection"]["excluded_pairs"]:
            continue
        if r - s < limits["min_radius_minus_spread_m"] or r + s > limits["max_radius_plus_spread_m"]:
            continue
        yield (r, s), "higher" if r == 9 or r - s == 6 or r + s == 20 else "standard"


def reachable(objectives, tiers, pool):
    rules = objectives["shared"]
    assert rules["stop_before_progress"] == STOPS and rules["credit"]["killer_required"] is False
    assert rules["boss"]["clear"] == "first_confirmed_death_of_active_boss"
    assert rules["boss"]["reward_requests_per_cleared_run"] == 1
    assert rules["boss"]["reward_requests_otherwise"] == 0
    assert rules["boss"]["count"] == tiers["shared"]["boss_count"] == 1
    assert rules["boss"]["requires"] == [
        "all_pack_slots_bound", "objective_met", "every_pack_member_confirmed_dead_or_withdrawn"
    ]
    assert objectives["example_field"] == tiers["shared"]["field"] == "RoguelikeField"
    assert Counter(o["id"] for o in objectives["objectives"]) == Counter(GOALS.keys())
    for obj in objectives["objectives"]:
        assert (obj["match"], obj["goals"]) == GOALS[obj["id"]]
        actors = Counter(role for pack in obj["packs"] for role in pack for _ in pack[role])
        assert actors.total() == 12 and all(actors[k] == n for k, n in obj["goals"].items())
    candidates = draft("bosses")["candidates"]
    bosses = {b["name"]: b for b in candidates}
    assert len(candidates) == len(bosses)
    assert pool["selection"]["weight_per_legal_tuple"] == 1
    assert pool["selection"]["on_empty"] == "withhold_chronicle"
    cases, counts, high = {}, Counter(), set()
    for t, tier in enumerate(tiers["tiers"], 1):
        assert tier["tier"] == t and tier["reward_band"] == ["I", "II", "III", "IV", "V"][t - 1]
        times = tier["target_s"]
        assert times["total"] == 60 + 5 * t == times["packs"] + times["boss"] + tiers["shared"]["handoff_budget_s"]
        pairs = list(layouts(tier, tiers["shared"]["layout"], pool))
        assert len(set(pairs)) == len(pairs) == [1, 2, 2, 3, 4][t - 1]
        assert len(tier["candidates"]) == len(set(tier["candidates"]))
        for source in ("base", "dlc_01"):
            available = [bosses[n] for n in tier["candidates"] if source in bosses[n]["sources"]]
            assert available and all(b["tier_band"][0] <= t <= b["tier_band"][1] for b in available)
            for (pair, risk), obj, _ in product(pairs, GOALS, available):
                if risk == "higher":
                    high.add((t, pair))
                cases[t, tier["reward_band"], risk, obj] = times
                counts[source] += 1
    assert counts == {"base": 63, "dlc_01": 78} and len(cases) == 21
    assert high == {(4, (10, 4)), (5, (9, 1.5)), (5, (15, 5)), (5, (16, 4))}
    print(f"{dict(counts)} candidate combinations before site tests")
    return cases


def quote(data, cases):
    assert data["trigger"] == "committed_boss_clear" and data["field"] == "RoguelikeField"
    assert data["item"] == dict(name="Spider_Poison", sources=["base", "dlc_01"], max_stack=99,
                                reference_price=dict(unit="Money_Copper", amount=36))
    for k, n in dict(requests_per_run=1, guaranteed_units_from_boss=1, bonus_count=1,
                     max_count=2, higher_risk_bonus_pp=15).items():
        assert type(data[k]) is int and data[k] == n
    assert data["max_count"] <= data["item"]["max_stack"]
    assert type(data["item"]["max_stack"]) is type(data["item"]["reference_price"]["amount"]) is int
    odds = {}
    for row in data["count_probabilities_pct"]:
        assert set(row) == {"tier", "reward_band", "risk", *GOALS} and type(row["tier"]) is int
        for obj in GOALS:
            key = row["tier"], row["reward_band"], row["risk"], obj
            assert key in cases and key not in odds, key
            assert isinstance(row[obj], list)
            one, two = row[obj]
            assert all(type(w) is int and 0 <= w <= 100 for w in (one, two)) and one + two == 100
            odds[key] = two
    assert odds.keys() == cases.keys()
    for (t, band, risk, obj), p in odds.items():
        if risk == "higher":
            assert p == odds[t, band, "standard", obj] + data["higher_risk_bonus_pp"]
    return odds


def reject_invalid(data, cases):
    def reject(**changes):
        try:
            quote({**data, **changes}, cases)
        except AssertionError:
            return
        raise AssertionError("Unexpectedly accepted invalid offers")

    reject(max_count=3)
    reject(requests_per_run=2)
    reject(bonus_count=True)
    reject(item={**data["item"], "max_stack": 1})
    rows = data["count_probabilities_pct"]
    reject(count_probabilities_pct=rows[1:])
    reject(count_probabilities_pct=rows + rows[:1])
    for change in ({"risk": "invalid"}, {"hunt": [99, 0]}, {"hunt": [-1, 101]}, {"hunt": [99.5, .5]}):
        reject(count_probabilities_pct=[{**rows[0], **change}, *rows[1:]])
    print("Rejected invalid caps, counts, coverage, risks and probabilities.")


def economy(data, cases, odds):
    price = data["item"]["reference_price"]["amount"]
    print("Copper reference, low/mean/high per clear and per minute. Shortcut uses minimum pack deaths.")
    print("Band risk objective bonus(%) | clear | target | 75% time | 125% time | shortcut")
    best = {}
    doc = (DESIGN / "REWARDS.md").read_text("utf-8")
    for key, times in sorted(cases.items()):
        t, band, risk, obj = key
        p = odds[key]
        counts = [data["guaranteed_units_from_boss"] + data["bonus_count"] * (ticket < p)
                  for ticket in range(100)]
        assert Counter(counts) == Counter({1: 100 - p, 2: p}) and max(counts) <= data["max_count"]
        mean = Fraction(sum(counts), 100)
        assert mean == 1 + Fraction(p, 100)
        total = times["total"]
        skipped = 12 - max(GOALS[obj][1].values())
        fast = total - Fraction(times["packs"] * skipped, 12)
        best[key] = mean * 60 / fast
        values = (min(counts) * price, mean * price, max(counts) * price)

        def rates(seconds):
            return "/".join(f"{float(v * 60 / seconds):.2f}" for v in values)

        print(band, risk, obj, p, *(rates(sec) for sec in (60, total, total * .75, total * 1.25, fast)))
        if obj == "purge":
            chances = [odds[t, band, risk, o] for o in GOALS]
            means = [price * (100 + chance) / 100 for chance in chances]
            cells = [f"{band} {risk}", *(f"{chance}%" for chance in chances), str(total),
                     " / ".join(f"{v:g}" for v in means), " / ".join(f"{v*60/total:.2f}" for v in means)]
            assert "| " + " | ".join(cells) + " |" in doc, cells
    assert max(best.values()) == Fraction(156, 100)
    assert best[4, "IV", "higher", "hunt"] == max(best.values())
    assert odds[1, "I", "standard", "hunt"] == 0 and odds[5, "V", "higher", "purge"] == 100
    print("21 offers, 2100 tickets. Fastest expected supply at minimum deaths: IV higher Hunt, 1.56/min.")


def outcomes(rules):
    """Exercise the proposed handoff for a single run. Each batch belongs to one attempt."""
    def replay(batches, route="inventory", field="RoguelikeField"):
        requests = []
        state = "active"
        attempt = 1
        for owner, signals in batches:
            if owner != attempt or state == "closed":
                continue
            if state == "stopped":
                if "retry_authorized" in signals:
                    attempt += 1
                    state = "active"
                continue
            stop = next((s for s in rules["stop_before_progress"] if s in signals), None)
            if stop or "failed" in signals:
                state = "closed" if stop == "abort" or "failed" in signals else "stopped"
                continue
            if {"settled", "active_boss_death"} <= set(signals):
                state = "closed"
                if route == "inventory" or (route == "ground" and field == "RoguelikeField"):
                    requests.append(route)
        return requests

    clear = ["settled", "active_boss_death", "fall"]
    for stop in STOPS + ["failed"]:
        assert not replay([(1, clear + [stop]), (1, clear)])
        assert not replay([(1, [stop]), (1, clear)])
    for signal in ("missing", "withdrawn", "kill", "companion_death", "phase_change", "late_callback"):
        assert not replay([(1, ["settled", signal])])
    assert not replay([(1, ["active_boss_death"])])
    retry = [(1, ["player_death"]), (1, ["retry_authorized"]), (1, clear)]
    assert not replay(retry)
    assert replay([(1, clear + ["boundary_warning"])]) == ["inventory"]
    for result in ("verified", "denied", "full", "unknown", "partial", "timeout"):
        events = retry + [(2, clear * 2), (2, [result]), (2, clear), (2, ["retry_authorized"]),
                          (3, clear), (2, ["ground", "verified"])]
        assert replay(events) == ["inventory"]
        assert replay(events, "ground") == ["ground"]
        assert not replay(events, "ground", "BossRushField")
    print("Stop, stale event, fall, duplicate, callback and fallback model passed.")


def check_docs():
    links = 0
    for name in ("REWARDS", "README", "STATUS"):
        page = DESIGN / f"{name}.md"
        text = page.read_text("utf-8")
        for link in re.findall(r"\]\(([^)]+)\)", text):
            if link.startswith("https://"):
                continue
            path, _, fragment = link.partition("#")
            target = page.parent / path if path else page
            assert target.is_file(), link
            if fragment:
                headers = re.findall(r"^#+ (.*)$", target.read_text("utf-8"), re.M)
                assert fragment in {re.sub(r"[^\w -]", "", h.lower()).replace(" ", "-") for h in headers}, link
            links += 1
    print(f"{links} local links including anchors and all published percentages checked.")


if __name__ == "__main__":
    if not __debug__ or sys.argv[1:] not in ([], ["--stdin"]):
        sys.exit("Run check_rewards.py [--stdin] without -O.")
    objectives, tiers, pool = map(draft, PENDING)
    data = draft("rewards")
    cases = reachable(objectives, tiers, pool)
    odds = quote(data, cases)
    reject_invalid(data, cases)
    economy(data, cases, odds)
    outcomes(objectives["shared"])
    check_docs()
