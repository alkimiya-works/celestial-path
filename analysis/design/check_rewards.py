"""Model clear rewards against the current designs. No engine or game access."""

from collections import Counter
from fractions import Fraction
from decimal import Decimal, ROUND_HALF_UP
from itertools import product
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
DESIGN = ROOT / "design"
PENDING = {
    "objectives": "6eabc27280bb4dcf14d84da3d5fba3cb8009ee60",
    "tilesets": "f7991a365ed2220210b16bd448231e27fded1176",
    "tiers": "a249d5ce7d1e8aaf6b775e04354ae6a02f2a4228",
    "modifiers": "a249d5ce7d1e8aaf6b775e04354ae6a02f2a4228",
}
GOALS = ("purge", "hunt", "twisted_chronicle")
ALTERNATES = {"purge": "crossroads", "hunt": "dispatch", "twisted_chronicle": "broken_ranks"}
STOPS = ["abort", "player_death", "timeout", "boundary_failure"]


def unique(pairs):
    obj = dict(pairs)
    assert len(obj) == len(pairs), "Duplicate JSON field"
    return obj


def draft(name):
    path = DESIGN / "data" / f"{name}.json"
    if name in PENDING and sys.argv[1:] == ["--stdin"]:
        raw = sys.stdin.readline()
    elif name not in PENDING:
        raw = path.read_bytes()
    else:
        ref = PENDING[name] + ":design/data/" + path.name
        raw = subprocess.check_output(["git", "show", ref], cwd=ROOT)
        print(f"Using {ref}")
    data = json.loads(raw, object_pairs_hook=unique)
    version = {"rewards": 3, "objectives": 2, "tiers": 2, "modifiers": 2}.get(name, 1)
    assert type(data["schema_version"]) is int and data["schema_version"] == version
    assert data["status"] == ("hold_for_live_verification" if version > 1 else "pending_playtest")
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


def pacing(obj, tiers):
    tier_routes = {(r["id"], r["variant"]): r for r in tiers["routes"]}
    assert len(tier_routes) == len(tiers["routes"]) == 6
    assert tiers["shared"]["objective_schema_version"] == obj["schema_version"]
    rules = obj["shared"]
    assert rules["stop_before_progress"] == STOPS and rules["credit"]["killer_required"] is False
    assert rules["credit"]["progress"] == "first_confirmed_death_of_active_target"
    assert rules["boss"]["clear"] == "first_confirmed_death_of_active_boss"
    assert rules["boss"]["reward_requests_per_cleared_run"] == rules["boss"]["count"] == 1
    assert rules["boss"]["reward_requests_otherwise"] == 0
    assert rules["boss"]["requires"] == [
        "all_encounters_settled", "no_outstanding_requests", "safe_capacity_and_placement"]
    assert obj["admission"]["minimum_active_s"] == 300
    times = {}
    timing = obj["timing"]
    for variant, routes in (("normal", obj["objectives"]), ("alternate", obj["alternates"]["routes"])):
        assert tuple(r["id"] for r in routes) == GOALS
        encounters = dict(obj["encounters"])
        if variant == "alternate":
            encounters.update(obj["alternates"]["encounters"])
        for route in routes:
            key = route["id"]
            plan = route["plan"]
            roles = Counter()
            sequence = [encounters[e] for chapter in route["schedule"] for e in chapter]
            assert len(sequence) == plan["encounters"] and len(route["schedule"]) == 4
            for encounter in sequence:
                mapping = obj["rules"][encounter["rule"]]["roles"]
                actors = [a for pack in encounter["packs"] for a in pack]
                assert 0 < len(actors) <= 12
                for actor in actors:
                    role, = [role for role in mapping if actor in mapping[role]]
                    roles[role] += 1
            assert roles == plan["role_counts"]
            total = roles.total()
            minimum = total - roles["escort"] - roles["soldier"]
            assert 100 <= minimum == plan["minimum_target_deaths"] <= total == plan["planned_primaries"] <= 300
            assert total - minimum == plan["max_withdrawals"] and roles["soldier"] == roles["raider"]
            values = {}
            for case in ("fast", "typical", "slow"):
                model = timing[case]
                deaths = minimum + int((total - minimum) * model["optional_death_fraction"])
                mixed = deaths - roles["bandit"] if roles["soldier"] else 0
                # Hundredths of a second, using the two net pack rates in the objective draft.
                combat = 195 * deaths + (15 * mixed if case != "fast" else 0)
                secs = Decimal(combat) * Decimal(str(model["pack_time_factor"])) / 100
                secs += Decimal(str(model["boss_s"])) + 3 * model["move_per_chapter_change_s"]
                values[case] = float(secs.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))
                if case != "slow":
                    assert deaths == plan["projected_faced"][case]
                    assert values[case] == plan[case + "_active_s"] >= 300
            stress = obj["alternates"]["stress"]
            factor, = [m["pack_time_factor"] for m in timing["stress"] if m["id"] == stress["pack_time_case"]]
            combined = round((minimum - stress["pre_contact_deaths"]) * 1.95 * factor, 2)
            if variant == "alternate":
                assert combined == plan["combined_stress_s"] >= 300
            else:
                assert combined < 300
            route_name = "normal" if variant == "normal" else ALTERNATES[key]
            assert route.get("variant", "normal") == route_name
            summary = tier_routes.pop((key, route_name))
            assert summary["active_s"] == {**values, "combined_stress": combined}
            assert summary["encounters"] == len(sequence)
            assert summary["elites"] == {"count": roles["leader"], "out_of": total}
            # Use the full approved variant's duration, which already includes the boss.
            times[key, route_name] = summary["active_s"]
            print(key, route_name, total, minimum, summary["active_s"])
    return times


def reachable(obj, tiers, pool, sites):
    assert obj["example_field"] == tiers["shared"]["field"] == sites["field"] == "RoguelikeField"
    candidates = draft("bosses")["candidates"]
    bosses = {b["name"]: b for b in candidates}
    assert len(candidates) == len(bosses)
    assert pool["selection"]["scope"] == "whole_schedule_before_entry"
    assert pool["selection"]["on_stale"] == "withhold_chronicle"
    assert pool["selection"]["sort_by"] == ["radius_m", "spread_m"]
    assert pool["selection"]["weight_per_legal_tuple"] == 1
    assert pool["selection"]["on_empty"] == "withhold_chronicle"
    cases = {}
    for t, tier in enumerate(tiers["tiers"], 1):
        band = tier["reward_band"]
        assert tier["tier"] == t and band == ["I", "II", "III", "IV", "V"][t-1]
        pairs = list(layouts(tier, tiers["shared"]["layout"], pool))
        assert len(set(pairs)) == len(pairs) == [1, 2, 2, 3, 4][t-1]
        for src, (pair, risk), goal, name in product(("base", "dlc_01"), pairs, GOALS, tier["candidates"]):
            b = bosses[name]
            assert b["tier_band"][0] <= t <= b["tier_band"][1]
            if src in b["sources"]:
                cases[src, t, pair, goal, name] = t, band, risk, goal
    assert Counter(k[0] for k in cases) == {"base": 63, "dlc_01": 78}
    assert {(k[1], k[2]) for k, v in cases.items() if v[2] == "higher"} == {
        (4, (10, 4)), (5, (9, 1.5)), (5, (15, 5)), (5, (16, 4))}
    for site in sites["sites"]:
        x = site["trial"]
        pair = x["radius_m"], x["spread_m"]
        assert ("base", x["tier"], pair, x["objective"], x["boss"]) in cases
    return cases


def validate(data, cases):
    assert data["live_allowlist"] == [] and data["invalid_offer"] == "withhold_chronicle"
    assert data["trigger"] == "committed_boss_clear" and data["field"] == "RoguelikeField"
    for field, n in (("requests_per_run", 1), ("requests_per_encounter", 0)):
        assert type(data[field]) is int and data[field] == n
    assert data["outcome_order"] == ["regular", "double", "rare"]
    assert data["higher_delta_pp"] == [-8, 5, 3]
    families = data["families"]
    targets = {"scale": ["Item_gimmick_snake_boss_scales_01"],
               "component": ["Item_gimmick_attach_mechanical_powerplant_0001"]}
    for family, stat in (("destruction", "DDD"), ("insight", "CriticalRate"), ("fortification", "DPV")):
        targets[family] = [f"Item_Stat_AbyssGear_{stat}_LV{i}" for i in (1, 2, 3)]
    assert targets.keys() == families.keys()
    for family, items in targets.items():
        f = families[family]
        assert f == {"items": items, "review": "material" if len(items) == 1 else "socket",
                     "counts": [1, 2, 3] if len(items) == 1 else [1, 1, 1]}
        assert all(type(n) is int and 1 <= n <= 50 for n in f["counts"])
    cards = {row["boss"]: row for row in data["boss_cards"]}
    assert len(cards) == len(data["boss_cards"]) and cards.keys() == {k[-1] for k in cases}
    for card in cards.values():
        assert set(card) == {"boss", "material", "socket"}
        for review in ("material", "socket"):
            assert set(card[review]) == set(GOALS)
            assert all(n in families and families[n]["review"] == review for n in card[review].values())
    weights = {}
    for row in data["weights_pct"]:
        assert set(row) == {"tier", "band", "risk", *GOALS} and type(row["tier"]) is int
        for goal in GOALS:
            key = row["tier"], row["band"], row["risk"], goal
            probs = row[goal]
            assert key not in weights and isinstance(probs, list) and len(probs) == 3
            assert all(type(n) is int and 0 < n < 100 for n in probs) and sum(probs) == 100
            weights[key] = probs
    assert weights.keys() == set(cases.values()) and len(weights) == 21
    for (t, band, risk, goal), w in weights.items():
        if risk == "higher":
            base = weights[t, band, "standard", goal]
            assert [a-b for a, b in zip(w, base)] == data["higher_delta_pp"]
    return cards, weights


def stale_and_invalid(data, cases):
    from copy import deepcopy

    for path, value in (
        (("live_allowlist",), ["scale"]), (("requests_per_run",), 2),
        (("requests_per_encounter",), 1), (("weights_pct",), data["weights_pct"][1:]),
        (("weights_pct", 0, "hunt"), [93, 5, 1]), (("weights_pct", 0, "hunt"), [90, 11, -1]),
        (("weights_pct", 0, "hunt"), [90, 9, True]), (("weights_pct", 0, "risk"), "higher"),
        (("weights_pct", -1, "purge"), [50, 40, 10]), (("boss_cards", 0, "socket", "hunt"), "scale"),
        (("families", "scale", "items"), [data["grant_fixtures"][0]["item"]]),
        (("families", "component", "counts"), [1, 2, 51]),
    ):
        bad = deepcopy(data)
        dst = bad
        for field in path[:-1]:
            dst = dst[field]
        dst[path[-1]] = value
        try:
            validate(bad, cases)
        except AssertionError:
            continue
        raise AssertionError(path)

    # Hypothetically admitted plan. Compare complete resolved values on load and entry.
    sample = dict(content="dlc_01", site="trial", approved=True, goal="hunt", variant="dispatch",
                  roster="snapshot", boss="Boss_Void_Knight_1", layout=[10, 4], delivery="inventory",
                  offer=data["families"]["component"], odds=data["weights_pct"][4]["hunt"], revision=3)

    def accepted(saved, loaded, entering, allowlist):
        if not (saved == loaded == entering and set(saved) == set(sample)):
            return False
        if any(value is None for value in entering.values()) or entering["approved"] is not True:
            return False
        return all((item, count) in allowlist for item in entering["offer"]["items"]
                   for count in entering["offer"]["counts"])

    saved = json.loads(json.dumps(sample))
    proofs = [(sample["offer"]["items"][0], n) for n in (1, 2, 3)]
    assert not accepted(saved, sample, sample, data["live_allowlist"])
    assert not accepted(saved, sample, sample, proofs[:2])
    assert accepted(saved, sample, sample, proofs)
    for k, v in dict(content="base", approved=False, variant="normal", layout=[14, 4], revision=2,
                     boss=None, delivery="ground", odds=[70, 24, 6], offer=None, roster="changed").items():
        changed = {**sample, k: v}
        assert not accepted(saved, changed, sample, proofs) and not accepted(saved, sample, changed, proofs)
        assert not accepted(changed, sample, sample, proofs)
    print("Rejected invalid rewards, missing evidence and stale plans at both boundaries.")


def upgrade(weights, target):
    """Exact first passage. Pairing like ranks makes four rank-I equivalents sufficient."""
    gains = (1, 2, 4) if target == 4 else (1, 2, 3)
    remaining = Counter({0: Fraction(1)})
    first = Counter()
    for n in range(1, target + 1):
        after = Counter()
        for have, mass in remaining.items():
            for gain, weight in zip(gains, weights):
                probability = mass * Fraction(weight, 100)
                if have + gain >= target:
                    first[n] += probability
                else:
                    after[have + gain] += probability
        remaining = after
        assert first.total() + remaining.total() == 1
    assert not remaining and first.total() == 1

    def quantile(q):
        return next(n for n in sorted(first) if sum(first[i] for i in range(1, n+1)) >= q)

    return sum(n * mass for n, mass in first.items()), quantile(Fraction(1, 2)), quantile(Fraction(9, 10))


def economy(data, cases, times, doc):
    cards, weights = validate(data, cases)
    possible = Counter()
    for (_, _, _, goal, boss), key in cases.items():
        for review, variant in product(("material", "socket"), ("normal", ALTERNATES[goal])):
            assert (goal, variant) in times
            family = cards[boss][review][goal]
            possible[family] += 1
            group = data["families"][family]
            nums = group["counts"]
            items = group["items"]
            w = weights[key]
            tickets = Counter()
            for draw in range(100):
                i = 0 if draw < w[0] else 1 if draw < sum(w[:2]) else 2
                tickets[items[i] if review == "socket" else items[0], nums[i]] += 1
            assert tickets.total() == 100 and list(tickets.values()) == w
    assert possible.keys() == data["families"].keys()
    assert possible.total() == 2 * 2 * len(cases)
    print("Base 126 and DLC 156 cases per edition.", possible.total() * 100, "draws across six schedules.")
    example = cards["Boss_AncientPriscus_60014"]
    assert example["material"]["purge"] == "scale" and example["socket"]["purge"] == "destruction"
    assert weights[5, "V", "higher", "purge"] == [57, 35, 8]
    assert weights[4, "IV", "higher", "hunt"] == [59, 33, 8]
    assert all(cards[b]["material"]["twisted_chronicle"] == "component" for _, t, _, _, b in cases if t == 2)
    assert cards["MiddleBoss_Sizlek_DualDagger_50801"]["material"]["purge"] == "scale"
    print("Upgrade mean clears, median, p90. Minutes at fast / typical / slow / alternate typical.")
    for key, w in weights.items():
        tier, band, risk, goal = key
        regular, alternate = times[goal, "normal"], times[goal, ALTERNATES[goal]]
        times_s = [regular["fast"], regular["typical"], regular["slow"], alternate["typical"]]
        no_rare = (1 - Fraction(w[2], 100)) ** 10
        stats = []
        for target, unit in ((3, "components"), (4, "rank-I equivalents")):
            amount = sum(n * Fraction(p, 100) for n, p in zip((1, 2, target), w))
            if target == 4 and (tier, risk) == (5, "higher"):
                rates = [float(amount) * 3600 / v["typical"] for v in (regular, alternate)]
                assert f"{rates[0]:.2f} → {rates[1]:.2f}" in doc
            mean, median, p90 = upgrade(w, target)
            stats.append(f"{float(mean):.2f}")
            minutes = "/".join(f"{float(mean) * s / 60:.2f}" for s in times_s)
            print(band, risk, goal, unit, f"EV {float(amount):.2f}", f"miss10 {float(no_rare):.2%}",
                  f"{float(mean):.2f}", median, p90, minutes)
        if goal == GOALS[0]:
            trio = [weights[tier, band, risk, obj] for obj in GOALS]
            cells = [f"{band} {risk}", *("/".join(map(str, v)) for v in trio)]
            assert "| " + " | ".join(cells) + " |" in doc, cells
        if (tier, risk) in ((1, "standard"), (5, "higher")):
            label = {"purge": "Purge", "hunt": "Hunt", "twisted_chronicle": "Twisted"}[goal]
            cells = [f"{band} {risk} {label}", f"{float(no_rare):.1%}", *stats,
                     f"{median}/{p90}", minutes]
            assert "| " + " | ".join(cells) + " |" in doc, cells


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
    assert not replay([(1, ["encounter_settled"])] * 28 + [(1, ["active_boss_death"])])
    assert replay([(1, ["encounter_settled"])] * 28 + [(1, clear)]) == ["inventory"]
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
    for name in ("REWARDS", "REWARD_RESEARCH", "README", "STATUS"):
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
    print(f"{links} local links including anchors, offer odds and upgrade table checked.")


if __name__ == "__main__":
    if not __debug__ or sys.argv[1:] not in ([], ["--stdin"]):
        sys.exit("Run check_rewards.py [--stdin] without -O.")
    objectives, sites, tiers, pool = map(draft, PENDING)
    data = draft("rewards")
    times = pacing(objectives, tiers)
    cases = reachable(objectives, tiers, pool, sites)
    stale_and_invalid(data, cases)
    economy(data, cases, times, (DESIGN / "REWARDS.md").read_text("utf-8"))
    fixtures(data)
    outcomes(objectives["shared"])
    check_docs()
