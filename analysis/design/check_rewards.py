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
    assert type(data["schema_version"]) is int and data["schema_version"] == (2 if name == "rewards" else 1)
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


MATERIALS = {
    # Exact internal name -> stack, copper reference, per-clear cap
    "Spider_Poison": (99, 36, 3),
    "Tomato_Seed": (50, 20, 2),
    "Corn_seed": (50, 40, 2),
    "Rubber_seed": (50, 40, 2),
    "cacao_Seed": (50, 40, 2),
}


def quote(data, cases):
    assert data["trigger"] == "committed_boss_clear" and data["field"] == "RoguelikeField"
    assert data["sources"] == ["base", "dlc_01"] and data["reference_unit"] == "Money_Copper"
    for k, n in dict(requests_per_run=1, guaranteed_units_from_boss=1, bonus_count=1,
                     max_count=3, higher_risk_bonus_pp=15).items():
        assert type(data[k]) is int and data[k] == n
    assert Counter(m["name"] for m in data["materials"]) == Counter(MATERIALS.keys())
    for m in data["materials"]:
        assert set(m) == {"name", "max_stack", "reference_price", "cap"}
        stats = (m["max_stack"], m["reference_price"], m["cap"])
        assert all(type(n) is int for n in stats) and stats == MATERIALS[m["name"]]
        assert m["cap"] <= min(m["max_stack"], data["max_count"])
    offers = {}
    for row in data["offers"]:
        assert set(row) == {"tier", "reward_band", "risk", *GOALS} and type(row["tier"]) is int
        t = row["tier"]
        hunt = "Tomato_Seed" if t < 3 else "Corn_seed" if t < 5 else "Rubber_seed"
        for obj, name in (("purge", "Spider_Poison"), ("hunt", hunt), ("twisted_chronicle", "cacao_Seed")):
            key = t, row["reward_band"], row["risk"], obj
            assert key in cases and key not in offers, key
            offer = row[obj]
            assert set(offer) == {"item", "floor", "odds_pct"} and offer["item"] == name
            floor = offer["floor"]
            assert type(floor) is int and floor == data["guaranteed_units_from_boss"] + (obj == "purge" and t >= 4)
            assert floor + data["bonus_count"] <= MATERIALS[name][2]
            weights = offer["odds_pct"]
            assert isinstance(weights, list) and len(weights) == 2
            assert all(type(w) is int and 0 <= w <= 100 for w in weights) and sum(weights) == 100
            offers[key] = name, floor, weights[1]
    assert offers.keys() == cases.keys()
    for (t, band, risk, obj), (name, floor, p) in offers.items():
        if risk == "higher":
            assert (name, floor, p - data["higher_risk_bonus_pp"]) == offers[t, band, "standard", obj]
    return offers


def reject_invalid(data, cases):
    def reject(**changes):
        try:
            quote({**data, **changes}, cases)
        except AssertionError:
            return
        raise AssertionError("Unexpectedly accepted invalid offers")

    reject(max_count=4)
    reject(requests_per_run=2)
    reject(bonus_count=True)
    reject(reference_unit="Money_Camp_Money")
    materials = data["materials"]
    reject(materials=materials[1:] + [materials[-1]])
    for change in ({"name": "SilverOre"}, {"max_stack": 1}, {"reference_price": 14}):
        reject(materials=[{**materials[0], **change}, *materials[1:]])
    rows = data["offers"]
    reject(offers=rows[1:])
    reject(offers=rows + rows[:1])
    reject(offers=[{**rows[0], "risk": "higher"}, *rows[1:]])
    for change in ({"item": "tomato_seed"}, {"floor": 2}, {"floor": True}, {"odds_pct": [99, 0]},
                   {"odds_pct": [-1, 101]}, {"odds_pct": [99.5, .5]}):
        reject(offers=[{**rows[0], "hunt": {**rows[0]["hunt"], **change}}, *rows[1:]])
    reject(offers=[*rows[:-1], {**rows[-1], "hunt": rows[-2]["hunt"]}])
    print("Rejected invalid materials, units, caps, counts, coverage, risks and probabilities.")


def economy(data, cases, offers):
    print("Copper reference, low/mean/high per clear and per minute. Shortcut uses minimum pack deaths.")
    print("Band risk objective material floor bonus(%) | clear | target | 75% time | 125% time | shortcut")
    means, rates, shortcuts, supply = {}, {}, {}, {}
    doc = (DESIGN / "REWARDS.md").read_text("utf-8")
    for key, times in sorted(cases.items()):
        t, band, risk, obj = key
        name, floor, p = offers[key]
        price = MATERIALS[name][1]
        counts = [floor + data["bonus_count"] * (ticket < p) for ticket in range(100)]
        assert Counter(counts) == Counter({floor: 100 - p, floor + 1: p})
        assert 1 <= min(counts) <= max(counts) <= MATERIALS[name][2]
        mean = Fraction(sum(counts), 100)
        assert mean == floor + Fraction(p, 100)
        total = times["total"]
        skipped = 12 - max(GOALS[obj][1].values())
        fast = total - Fraction(times["packs"] * skipped, 12)
        values = (min(counts) * price, mean * price, max(counts) * price)
        means[key] = mean * price
        rates[key] = means[key] * 60 / total
        supply[key] = mean * 60 / fast
        shortcuts[key] = supply[key] * price

        def triple(seconds):
            return "/".join(f"{float(v * 60 / seconds):.2f}" for v in values)

        print(band, risk, obj, name, floor, p, *(triple(sec) for sec in (60, total, total * .75, total * 1.25, fast)))
        if t == 1 or (t == 2 and obj == "hunt") or (t == 5 and risk == "higher"):
            route = "Twisted" if obj == "twisted_chronicle" else obj.title()
            title = f"{band} higher {route}" if risk == "higher" else f"{band} {route}"
            session = f"{float(mean * 10):g} in {float(fast * 10):g} s"
            per_clear = " / ".join(f"{float(v):g}" for v in values)
            per_minute = triple(fast).replace("/", " / ")
            assert f"| {title} | {float(fast):g} | {session} | {per_clear} | {per_minute} |" in doc
    for (t, band, risk, obj), times in cases.items():
        if obj != "purge":
            continue
        keys = [(t, band, risk, goal) for goal in GOALS]
        hunt = {"Tomato_Seed": "Tomato", "Corn_seed": "Corn", "Rubber_seed": "Rubber"}[offers[keys[1]][0]]
        chances = [f"{offers[k][1]} + {offers[k][2]}%" for k in keys]
        chances[1] = hunt + " " + chances[1]
        cells = [f"{band} {risk}", *chances, str(times["total"]),
                 " / ".join(f"{float(means[k]):g}" for k in keys),
                 " / ".join(f"{float(rates[k]):.2f}" for k in keys)]
        assert "| " + " | ".join(cells) + " |" in doc, cells
        fast = [shortcuts[k] for k in keys]
        assert max(fast) <= min(fast) * Fraction(120, 100)
    for obj in GOALS:
        for values in (rates, shortcuts):
            standard = [values[k] for k in sorted(cases) if k[2:] == ("standard", obj)]
            assert all(a < b for a, b in zip(standard, standard[1:]))
    assert max(shortcuts, key=shortcuts.get) == (5, "V", "higher", "twisted_chronicle")
    assert max(supply, key=supply.get) == (2, "II", "standard", "hunt")
    assert supply[2, "II", "standard", "hunt"] == Fraction(12, 5)
    hunt_value = means[5, "V", "higher", "hunt"]
    assert round(hunt_value * 60 / (55 + 30), 2) == Fraction("40.94")  # One win, one failure
    assert hunt_value * 60 / (55 - 40 + 5) == 174  # Repeated early boss falls
    print("21 offers, 2100 tickets. Fastest supply II Hunt 2.40/min. Highest reference V higher Twisted 64.62/min.")


def fixtures(data):
    def receipt(expected, change, *, attributable=False, final_refusal=False):
        if change == expected and attributable and not final_refusal:
            return "delivered"
        if change == 0 and final_refusal:
            return "denied"
        return "unknown"

    cases = data["grant_fixtures"]
    assert len(cases) == 2
    for count, case in enumerate(cases, 1):
        assert case == dict(item="Spider_Poison", ticket=46 - count, bonus_pct=45,
                            count=count, before=7, after=7 + count)
        assert all(type(v) is int for k, v in case.items() if k != "item")
        assert count == 1 + (case["ticket"] < case["bonus_pct"])
        change = case["after"] - case["before"]
        assert receipt(count, change, attributable=True) == "delivered"
        assert receipt(count, change) == "unknown"  # Unrelated pickup
        assert receipt(count, None) == receipt(count, 0) == "unknown"
        assert receipt(count, 0, final_refusal=True) == "denied"
    assert receipt(2, 99 - 98, attributable=True) == "unknown"
    assert receipt(2, 1, final_refusal=True) == "unknown"
    print("Independent grant fixtures and delivery evidence model passed.")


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
    offers = quote(data, cases)
    reject_invalid(data, cases)
    economy(data, cases, offers)
    fixtures(data)
    outcomes(objectives["shared"])
    check_docs()
