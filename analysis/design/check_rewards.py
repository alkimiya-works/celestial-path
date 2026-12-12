"""Model clear rewards against the current designs. No engine or game access."""

from collections import Counter
from fractions import Fraction
from decimal import Decimal, ROUND_HALF_UP
from hashlib import sha256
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
    "tilesets": "db193044f794e2545f852768b34a4a1ce6d94cf2",
    "tiers": "a249d5ce7d1e8aaf6b775e04354ae6a02f2a4228",
    "modifiers": "a249d5ce7d1e8aaf6b775e04354ae6a02f2a4228",
    "legacy": "12d675586ef77a3411da4d810b4f6faf2ed0f300",
    "ordinary": "4c5abd722d171acf8f209a5d62d51f08eee897b0",
}
# Hash sorted JSON for both Git and compact stdin. Reject a newer draft at the same schema.
DIGESTS = {
    "objectives": "8d9e776923ba3edbe020cd5395b3dd2f087ee9285f8ad1bcc8cbeeae59f17894",
    "tilesets": "a5f846b6e19561776f7fb9ad9baf74fc924ee2821b3118de22bc1bcf59a2c338",
    "tiers": "c19d9c73243d665f013ccd5c3764ee1f5d401a6499f70d1d573677a87a97889e",
    "modifiers": "03025d97ecf7a783fe9bdc9f8f0cfc18679f7fdc1c0de23a7c9f5f48a7b22011",
    "legacy": "f303b9d0056caf6329cc4a87741a158d7731ff5954ed8cecc3d4c3d2ef1f543e",
    "ordinary": "2cd90701e967e289f1fe98baad1fb407d964498567de164f15a1a55fc2531aa0",
}
# Separate 2026-12-13 comparison. Never substitute these revisions for the six controls.
DISPLAY_REFS = {
    "ordinary": "318fdf9ca6a411fd0dfc7d21fd33b7a0d96b5717",
    "tiers": "fe5400e6f5b850e651f14173b49183e8c4d4cafc",
    "modifiers": "fe5400e6f5b850e651f14173b49183e8c4d4cafc",
    "tilesets": "87b6b29b44c58b1489ccd02972ca8cac3164c42b",
}
DISPLAY_DIGESTS = {
    "ordinary": "fa2e858f125af7803cbd7b947edeb68e132b9bad6ea0647de4fbd245955f9dad",
    "tiers": "f09dfd68580699bde781b5b627c75d1cf84c3d58d6b83649715c699c75d85ee9",
    "modifiers": "0b94450bdd172f641b9b01539511aa5fd6eeb0184f282cdbc3ff1fcb46ade5b1",
    "tilesets": "8be15d515c5be3aa4d31c4d76618c6c7e0e039d979cd09d56bdc277968a809ae",
}
GOALS = ("purge", "hunt", "twisted_chronicle")
# Draft IDs stay fixed across the naming pass. Use labels in tables and output.
LABELS = {"purge": "Purge", "hunt": "Hunt", "twisted_chronicle": "Twisted Alliance"}
ALTERNATES = {"purge": "crossroads", "hunt": "dispatch", "twisted_chronicle": "broken_ranks"}
STOPS = ["abort", "player_death", "timeout", "boundary_failure"]


def unique(pairs):
    obj = dict(pairs)
    assert len(obj) == len(pairs), "Duplicate JSON field"
    return obj


def digest(data):
    return sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()


def draft(name):
    filename = {"legacy": "rewards", "ordinary": "objectives"}.get(name, name)
    path = DESIGN / "data" / f"{filename}.json"
    if name in PENDING and sys.argv[1:] == ["--stdin"]:
        raw = sys.stdin.readline()
    elif name not in PENDING:
        raw = path.read_bytes()
    else:
        ref = PENDING[name] + ":design/data/" + path.name
        raw = subprocess.check_output(["git", "show", ref], cwd=ROOT)
        print(f"Using {ref}")
    data = json.loads(raw, object_pairs_hook=unique)
    if name in DIGESTS:
        assert digest(data) == DIGESTS[name], name
    version = {"rewards": 4, "legacy": 3, "ordinary": 3, "bosses": 1}.get(name, 2)
    assert type(data["schema_version"]) is int and data["schema_version"] == version
    assert data["status"] == ("hold_for_live_verification" if name not in ("bosses", "tilesets") else "pending_playtest")
    return data


def check_display_inputs(ordinary, tiers, pool, sites):
    """Prove that only the reviewed display fields differ from the pinned controls."""
    def compare(name, baseline, paths):
        filename = "objectives" if name == "ordinary" else name
        ref = DISPLAY_REFS[name] + f":design/data/{filename}.json"
        current = json.loads(subprocess.check_output(["git", "show", ref], cwd=ROOT), object_pairs_hook=unique)
        assert digest(current) == DISPLAY_DIGESTS[name], ref
        # Replace only the expected text in this comparison copy. The original
        # digest includes all route hashes, draws, timing, IDs and hold flags.
        for *parents, field in paths:
            old, new = baseline, current
            for key in parents:
                old, new = old[key], new[key]
            assert isinstance(new[field], str) and new[field].strip() and new[field] != old[field], (ref, field)
            new[field] = old[field]
        assert digest(current) == DIGESTS[name], ref
        print(f"Matched {ref} with {len(paths)} display changes.")

    compare("ordinary", ordinary, [
        *(("shared", "hud", field) for field in ("setup", "abort", "player_death", "run_failed")),
        ("elite_draw", "formation", "turnleaf", "tell"),
        ("elite_draw", "effect", "fleet_script", "tell"),
        ("elite_draw", "effect", "chorus", "tell"),
        ("objectives", 2, "title"), ("objectives", 2, "preview"),
    ])
    compare("tiers", tiers, [("tiers", i, "boss_band") for i in range(5)])
    compare("modifiers", pool, [("modifiers", i, key) for i in range(4) for key in ("name", "preview")])
    compare("tilesets", sites, [("sites", i, "hold") for i in range(7)])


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
            values, ordinary = {}, {}
            for case in ("fast", "typical", "slow"):
                model = timing[case]
                deaths = minimum + int((total - minimum) * model["optional_death_fraction"])
                mixed = deaths - roles["bandit"] if roles["soldier"] else 0
                # Hundredths of a second, using the two net pack rates in the objective draft.
                combat = 195 * deaths + (15 * mixed if case != "fast" else 0)
                secs = Decimal(combat) * Decimal(str(model["pack_time_factor"])) / 100
                secs += 3 * model["move_per_chapter_change_s"]
                ordinary[case] = float(secs.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))
                # Reconstruct old totals separately so the ordinary estimate excludes boss time.
                secs += Decimal(str(model["boss_s"]))
                values[case] = float(secs.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))
                if case != "slow":
                    assert deaths == plan["projected_faced"][case]
                    assert values[case] == plan[case + "_active_s"] >= 300
                    assert ordinary[case] >= 300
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
            assert stress["boss_s"] == 0
            ordinary["combined_stress"] = combined
            times[key, route_name] = ordinary
            print(LABELS[key], route_name.replace("_", " ").title(), total, minimum, ordinary)
    assert not tier_routes
    return times


def check_ordinary(old, current, data, times):
    """Compare the independent no-boss projection to the new ordinary routes."""
    shared = current["shared"]
    terminal = shared["terminal"]
    assert shared["stop_before_progress"] == STOPS + ["interruption"]
    assert shared["credit"]["killer_required"] is False
    assert terminal["kind"] == data["scope"] and terminal["clear"] == data["trigger"]
    assert terminal["settlement_identity"] == data["settlement_identity"]
    assert terminal["settlements_per_clear"] == terminal["reward_requests_per_cleared_run"] == 1
    assert terminal["boss_requests"] == terminal["boss_count"] == terminal["reward_requests_otherwise"] == 0
    assert "owned_dependents_accounted_for" in terminal["requires"]
    draw = current["elite_draw"]
    assert draw["status"] == "withheld" and not draw["live_allowlist"]
    assert draw["elite_reward_requests"] == draw["elite_time_credit_s"] == 0
    assert draw["reveal"] == "before_first_damaging_interaction"
    assert all(effect["support"] == "unknown" for effect in draw["effect"].values())
    assert all(current[k] == old[k] for k in ("actors", "encounters", "rules", "chapters"))
    assert current["alternates"]["encounters"] == old["alternates"]["encounters"]
    recipes = current["encounters"] | current["alternates"]["encounters"]
    routes = {}
    for before, after in zip(old["objectives"] + old["alternates"]["routes"],
                             current["objectives"] + current["alternates"]["routes"], strict=True):
        assert before["schedule"] == after["schedule"]
        key = after["id"], after["variant"]
        plan = after["plan"]
        assert key not in routes and plan["projected_faced"] == before["plan"]["projected_faced"]
        for case in ("fast", "typical", "slow"):
            assert plan[case + "_active_s"] == times[key][case]
        assert plan["stress_faced"] == before["plan"]["minimum_target_deaths"] - 2
        assert plan["combined_stress_s"] == times[key]["combined_stress"]
        assert plan["growth_stress_s"] == round(plan["combined_stress_s"] * 0.95, 2) < 300
        # Hash the ordered schedule and referenced recipes using the v3 handoff.
        payload = {k: current[k] for k in ("schema_version", "example_field", "actors", "admission",
                                           "elite_draw", "shared", "rules", "chapters")}
        payload.update({k: after[k] for k in ("id", "variant", "schedule")})
        order = [name for chapter in after["schedule"] for name in chapter]
        payload["recipes"] = {name: recipes[name] for name in order}
        raw = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
        assert sha256(raw.encode()).hexdigest() == plan["route_sha256"]
        marks = plan["fixture_draw"]
        assert len({n for n, _, _ in marks}) == len(marks) == plan["marked_packs"] == 6
        assert plan["marked_primaries"] == 24
        for fight, pack, effect in marks:
            assert 1 <= fight < len(order) and effect in draw["effect"]
            assert pack >= 1 and len(recipes[order[fight-1]]["packs"][pack-1]) == 4
        routes[key] = dict(route_sha256=plan["route_sha256"], mode="effect",
                           draw_revision=draw["revision"], seed=draw["fixture_seed"], marks=marks)
    assert routes.keys() == times.keys()
    print("Ordinary v3 terminal, six route hashes, times, contact projections and 36 marked groups matched.")
    return routes


def legacy_control(obj, tiers, pool, sites, legacy):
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
    assert legacy["trigger"] == "committed_boss_clear"
    cards = {c["boss"]: c for c in legacy["boss_cards"]}
    assert len(cards) == 8 and cards.keys() == {k[-1] for k in cases}
    print("Legacy only: 63 base and 78 DLC boss combinations per schedule and edition.")


def ordinary_sites(obj, tiers, pool, sites):
    """Only the trial's ordinary inputs are projected from the historical #34 fixture."""
    assert obj["example_field"] == tiers["shared"]["field"] == sites["field"] == "RoguelikeField"
    assert not sites["admission"]["live_allowlist"]
    weights = set()
    legal = {}
    for tier in tiers["tiers"]:
        for pair, risk in layouts(tier, tiers["shared"]["layout"], pool):
            t, band = tier["tier"], tier["reward_band"]
            legal[t, pair] = band, risk
            weights.update((t, band, risk, goal) for goal in GOALS)
    trials = {}
    for site in sites["sites"]:
        trial = site["trial"]
        goal, t = trial["objective"], trial["tier"]
        band, risk = legal[t, (trial["radius_m"], trial["spread_m"])]
        assert trial["risk"] == risk and site["id"] not in trials
        assert [s["variant"] for s in trial["schedules"]] == ["normal", ALTERNATES[goal]]
        for schedule in trial["schedules"]:
            assert schedule["site_approval"] == "hold"
            assert schedule["reward_proof"] == {"material": None, "socket": None}
        trials[site["id"]] = t, band, risk, goal
    assert len(trials) == 7
    return trials, weights


def validate(data, cases):
    sites, bands = cases
    assert data.keys() == {"schema_version", "status", "field", "live_allowlist", "scope", "trigger",
                           "settlement_identity",
                           "boss_requests", "elite_bonus", "withdrawal_penalty", "requests_per_run",
                           "requests_per_encounter", "invalid_offer", "outcome_order", "higher_delta_pp",
                           "families", "ordinary_cards", "weights_pct"}
    assert data["schema_version"] == 4 and data["status"] == "hold_for_live_verification"
    assert data["scope"] == "ordinary" and data["field"] == "RoguelikeField"
    assert data["trigger"] == "last_objective_and_confirmed_departures"
    assert data["settlement_identity"] == ["kind", "run"]
    assert data["elite_bonus"] is False and data["withdrawal_penalty"] is False
    assert data["live_allowlist"] == [] and data["invalid_offer"] == "withhold_chronicle"
    for field, n in (("requests_per_run", 1), ("requests_per_encounter", 0), ("boss_requests", 0)):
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
    cards = {row["site"]: row for row in data["ordinary_cards"]}
    assert len(cards) == len(data["ordinary_cards"]) and cards.keys() == sites.keys()
    for site, card in cards.items():
        assert set(card) == {"site", "tier", "objective", "material", "socket"}
        tier, _, _, goal = sites[site]
        assert type(card["tier"]) is int and (card["tier"], card["objective"]) == (tier, goal)
        for review in ("material", "socket"):
            assert card[review] in families and families[card[review]]["review"] == review
    weights = {}
    for row in data["weights_pct"]:
        assert set(row) == {"tier", "band", "risk", *GOALS} and type(row["tier"]) is int
        for goal in GOALS:
            key = row["tier"], row["band"], row["risk"], goal
            probs = row[goal]
            assert key not in weights and isinstance(probs, list) and len(probs) == 3
            assert all(type(n) is int and 0 < n < 100 for n in probs) and sum(probs) == 100
            weights[key] = probs
    assert weights.keys() == bands and len(weights) == 21
    for (t, band, risk, goal), w in weights.items():
        if risk == "higher":
            base = weights[t, band, "standard", goal]
            assert [a-b for a, b in zip(w, base)] == data["higher_delta_pp"]
    return cards, weights


def stale_and_invalid(data, cases, routes):
    from copy import deepcopy

    for path, value in (
        (("live_allowlist",), ["scale"]), (("requests_per_run",), 2),
        (("requests_per_encounter",), 1), (("weights_pct",), data["weights_pct"][1:]),
        (("weights_pct", 0, "hunt"), [93, 5, 1]), (("weights_pct", 0, "hunt"), [90, 11, -1]),
        (("weights_pct", 0, "hunt"), [90, 9, True]), (("weights_pct", 0, "risk"), "higher"),
        (("weights_pct", -1, "purge"), [50, 40, 10]), (("ordinary_cards", 0, "socket"), "scale"),
        (("ordinary_cards", 0, "site"), "sunrise"), (("ordinary_cards", 1, "tier"), 3),
        (("ordinary_cards", 0, "objective"), "hunt"), (("trigger",), "committed_boss_clear"),
        (("boss_requests",), 1), (("elite_bonus",), True), (("withdrawal_penalty",), True),
        (("ordinary_cards", 2, "objective"), "Twisted Alliance"), (("invalid_offer",), "Run failed"),
        (("settlement_identity",), ["kind", "run", "attempt"]),
        (("families", "scale", "items"), ["Spider_Poison"]),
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
    sample = dict(content="dlc_01", site="red_mountain", approved=True, goal="hunt", variant="dispatch",
                  roster="snapshot", terminal=data["trigger"], layout=[10, 4], delivery="inventory",
                  tier=4, effect=routes["hunt", "dispatch"], effect_supported=True, access=True, edition="material",
                  offer=data["families"]["component"], odds=data["weights_pct"][4]["hunt"], revision=4)

    def accepted(saved, loaded, entering, allowlist):
        if not (saved == loaded == entering and set(saved) == set(sample)):
            return False
        if entering["terminal"] != data["trigger"] or entering["revision"] != data["schema_version"]:
            return False
        if any(value is None for value in entering.values()) or entering["approved"] is not True:
            return False
        if not (entering["effect_supported"] and entering["access"] and entering["effect"]):
            return False
        return all((item, count) in allowlist for item in entering["offer"]["items"]
                   for count in entering["offer"]["counts"])

    saved = json.loads(json.dumps(sample))
    proofs = [(sample["offer"]["items"][0], n) for n in (1, 2, 3)]
    assert not accepted(saved, sample, sample, data["live_allowlist"])
    assert not accepted(saved, sample, sample, proofs[:2])
    assert accepted(saved, sample, sample, proofs)
    for field, value in dict(route_sha256="", seed=18, marks=[], mode="formation", draw_revision="old").items():
        changed = {**sample, "effect": {**sample["effect"], field: value}}
        assert not accepted(saved, changed, sample, proofs) and not accepted(saved, sample, changed, proofs)
    for k, v in dict(content="base", approved=False, variant="normal", layout=[14, 4], revision=3,
                     terminal="boss", effect=None, effect_supported=False, access=False, edition="socket",
                     delivery="ground", odds=[70, 24, 6], offer=None, roster="changed").items():
        changed = {**sample, k: v}
        assert not accepted(saved, changed, sample, proofs) and not accepted(saved, sample, changed, proofs)
        assert not accepted(changed, sample, sample, proofs)
        if k in ("revision", "terminal", "effect", "effect_supported", "access", "approved"):
            assert not accepted(changed, changed, changed, proofs)
    socket = {**sample, "edition": "socket", "offer": data["families"]["insight"]}
    gear_proofs = [(name, 1) for name in socket["offer"]["items"]]
    assert not accepted(socket, socket, socket, proofs + gear_proofs[:2])
    assert not accepted(saved, sample, socket, proofs + gear_proofs)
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
    trials, _ = cases
    assert "| Band | " + " | ".join(LABELS[g] for g in GOALS) + " |" in doc
    for site, key in trials.items():
        _, _, _, goal = key
        for review, variant in product(("material", "socket"), ("normal", ALTERNATES[goal])):
            assert (goal, variant) in times
            group = data["families"][cards[site][review]]
            nums, items = group["counts"], group["items"]
            w = weights[key]
            tickets = Counter()
            for draw in range(100):
                i = 0 if draw < w[0] else 1 if draw < sum(w[:2]) else 2
                tickets[items[i] if review == "socket" else items[0], nums[i]] += 1
            assert tickets.total() == 100 and list(tickets.values()) == w
    assert {k for k, v in cards.items() if v["material"] == "scale"} == {"stone_altar", "icemoor", "abyss_0009"}
    assert {k for k, v in cards.items() if v["socket"] == "insight"} == {"stonemire", "abyss_0089", "red_mountain"}
    assert {v["socket"] for v in cards.values()} == {"destruction", "insight"}
    for components, departure in product((False, True), repeat=2):
        available = [c for c in cards.values() if (components or c["material"] != "component")
                     and (departure or c["objective"] == "purge")]
        assert {c["tier"] for c in available} == ({1, 2, 3, 4, 5} if components and departure else {1, 3, 5})
    assert weights[5, "V", "higher", "purge"] == [57, 35, 8]
    assert weights[4, "IV", "higher", "hunt"] == [59, 33, 8]
    print("7 sites x 2 variants x 2 editions: all 28 held. 2,800 draws. 21 odds rows including comparisons.")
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
                print(f"Equivalents/hour {rates[0]:.2f} → {rates[1]:.2f}")
                assert f"{rates[0]:.2f} → {rates[1]:.2f}" in doc
            mean, median, p90 = upgrade(w, target)
            if target == 4 and goal == "purge" and tier == 5:
                assert mean == Fraction("3.037125" if risk == "standard" else "2.829093")
            stats.append(f"{float(mean):.2f}")
            minutes = "/".join(f"{float(mean) * s / 60:.2f}" for s in times_s)
            print(band, risk, LABELS[goal], unit, f"EV {float(amount):.2f}", f"miss10 {float(no_rare):.2%}",
                  f"{float(mean):.2f}", median, p90, minutes)
        if goal == GOALS[0]:
            trio = [weights[tier, band, risk, obj] for obj in GOALS]
            cells = [f"{band} {risk}", *("/".join(map(str, v)) for v in trio)]
            assert "| " + " | ".join(cells) + " |" in doc, cells
        if (tier, risk) in ((1, "standard"), (5, "higher")):
            label = LABELS[goal]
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
    """Replay two short encounters at the reward boundary, using hypothetical approvals."""
    def replay(events, delivery="inventory", field="RoguelikeField", mission="ordinary"):
        if delivery == "ground" and field != "RoguelikeField":
            return (0, 0, 0, [])
        # A short sweep then a target and an optional escort. The same slot is reused.
        targets = {(1, "primary"), (2, "primary")}
        if mission == "boss":
            targets = {(1, "boss")}
        dead, player, left = set(), set(), set()
        requests = []
        current = attempt = 1
        stopped = closed = False
        clears = 0
        for owner, encounter, signals in events:
            if closed or owner != attempt or encounter != current:
                continue
            if stopped:
                if "retry_authorized" in signals:
                    attempt += 1
                    current = 1
                    dead.clear()
                    player.clear()
                    left.clear()
                    stopped = False
                continue
            stop = next((s for s in rules["stop_before_progress"] if s in signals), None)
            if stop or "failed" in signals:
                closed = stop == "abort" or "failed" in signals
                stopped = True
                continue
            if "missing" in signals or "failed_bind" in signals:
                closed = True  # Hold. No inferred resolution or automatic recovery.
                continue
            for signal in signals:
                if not isinstance(signal, tuple):
                    continue
                role, source = signal
                slot = encounter, role
                escort = mission == "ordinary" and slot == (2, "escort")
                if (slot not in targets and not escort) or slot in dead or slot in left:
                    continue
                if source in ("fall", "player", "self", "other"):
                    dead.add(slot)
                    if source == "player":
                        player.add(slot)
                elif escort and source == "departed" and (2, "primary") in dead:
                    left.add(slot)
            if not all(slot in dead for slot in targets if slot[0] == current):
                continue
            if mission == "ordinary" and current == 1:
                current = 2
                continue
            if mission == "ordinary" and (2, "escort") not in dead | left:
                continue
            if ("planner", "all_settled") not in signals:
                continue
            closed = True
            clears += 1
            if mission == "ordinary":
                requests.append(delivery)
        return clears, len(dead & targets), len(player), requests

    first = (1, 1, [("primary", "player")])
    fall = ("primary", "fall")
    gone = ("escort", "departed")
    settled = ("planner", "all_settled")
    finish = (1, 2, [fall, gone, settled])
    won = (1, 2, 1, ["inventory"])
    assert replay([first, first]) == (0, 1, 1, [])
    assert replay([first, (1, 2, [fall, settled])]) == (0, 2, 1, [])
    assert replay([first, (1, 2, [fall, gone])]) == (0, 2, 1, [])
    delayed = [first, (1, 2, [fall, fall, ("primary", "player")]), (1, 2, [gone, gone, settled])]
    assert replay(delayed + [finish]) == won
    assert replay([first, (1, 2, [fall, ("escort", "player"), settled])]) == (1, 2, 2, ["inventory"])
    for killer in ("self", "other", "fall", "player"):
        assert replay([first, (1, 2, [("primary", killer), gone, settled])]) == (
            1, 2, 1 + int(killer == "player"), ["inventory"])
    for role, signal in (("primary", "departed"), ("primary", "cleanup"), ("elite", "fall"),
                         ("dependent", "player"), ("boss", "player"), ("primary", "unconfirmed")):
        assert replay([first, (1, 2, [(role, signal), gone, settled])]) == (0, 1, 1, [])
    for stop in rules["stop_before_progress"] + ["failed", "missing", "failed_bind"]:
        assert replay([first, (1, 2, [fall, gone, settled, stop]), finish]) == (0, 1, 1, [])
    # Historical retry control only. A revival within the same fight preserves progress.
    retry = [first, (1, 2, ["player_death"]), (1, 2, ["retry_authorized"]), finish]
    assert replay(retry) == (0, 0, 0, [])
    assert replay(retry + [(2, 1, first[2]), (2, 2, finish[2]), finish]) == won
    for result in ("verified", "denied", "full", "unknown", "partial", "timeout", "interruption", "restore"):
        events = [first, finish, (1, 2, [result]), finish, (1, 2, ["retry_authorized"])]
        assert replay(events) == won
        assert replay(events, "ground") == (1, 2, 1, ["ground"])
        assert replay(events, "ground", "BossRushField") == (0, 0, 0, [])
    assert replay([first, finish], mission="boss") == (0, 0, 0, [])
    boss = (1, 1, [("boss", "fall"), settled])
    assert replay([boss, boss], mission="boss") == (1, 1, 0, [])
    assert replay([boss]) == (0, 0, 0, [])
    print("Separate terminals, objective credit, tactical departures, stops and duplicate replays passed.")


def check_display(doc, sites, trials, data):
    titles = {site["id"]: site["name"] for site in sites["sites"]}
    for card in data["ordinary_cards"]:
        _, band, risk_class, _ = trials[card["site"]]
        risk = " higher" if risk_class == "higher" else ""
        cells = [titles[card["site"]], f"{band}{risk} {LABELS[card['objective']]}",
                 card["material"].title(), card["socket"].title()]
        assert "| " + " | ".join(cells) + " |" in doc, cells
    preview = doc.split("### Starpath preview\n", 1)[1].split("\n### ", 1)[0]
    for label in ("Open Starpath", "Opening Starpath", "Enter the rift", "Converging",
                  "of Close Ranks", "Receding · of Open Ranks", "Rush", "Chorus"):
        assert f"**{label}**" in preview, label
    screen = doc.split("### Rift sealed\n", 1)[1].split("\n### ", 1)[0]
    receipt = "\n".join(line for line in screen.splitlines() if line.startswith(">"))
    for phrase in ("Rift sealed", "Ordinary loot", "Completion", "Star Remnants", "this rift", "sealed the Wound",
                   "Earned in combat", "Sealing bonus", "Pending confirmation", "Available balance"):
        assert receipt.count(phrase) == 1, phrase
    assert not any("_" in line for line in doc.splitlines() if line.startswith(">"))


def check_docs():
    links = 0
    for name in ("REWARDS", "REWARD_RESEARCH", "REWARD_LOOP", "README", "STATUS"):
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
    if not __debug__ or sys.argv[1:] not in ([], ["--stdin"], ["--check-displays"]):
        sys.exit("Run check_rewards.py [--stdin | --check-displays] without -O.")
    objectives, sites, tiers, pool, legacy, ordinary = map(draft, PENDING)
    data = draft("rewards")
    times = pacing(objectives, tiers)
    routes = check_ordinary(objectives, ordinary, data, times)
    if sys.argv[1:] == ["--check-displays"]:
        check_display_inputs(ordinary, tiers, pool, sites)
    legacy_control(objectives, tiers, pool, sites, legacy)
    fixtures(legacy)
    cases = ordinary_sites(ordinary, tiers, pool, sites)
    assert legacy["weights_pct"] == data["weights_pct"] and legacy["families"] == data["families"]
    # Removing every legacy boss field must leave the ordinary lookup unchanged.
    for site in sites["sites"]:
        del site["trial"]["boss"]
    for tier in tiers["tiers"]:
        del tier["candidates"]
    assert cases == ordinary_sites(ordinary, tiers, pool, sites)
    stale_and_invalid(data, cases, routes)
    rewards_doc = (DESIGN / "REWARDS.md").read_text("utf-8")
    check_display(rewards_doc, sites, cases[0], data)
    economy(data, cases, times, rewards_doc)
    outcomes(ordinary["shared"])
    check_docs()
