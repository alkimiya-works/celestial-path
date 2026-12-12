"""Offline design checks. Synthetic approvals only. Read pinned content directly from Git."""

import hashlib
import json
import subprocess
import sys
from collections import Counter
from copy import deepcopy
from itertools import product
from pathlib import Path

# -I omits the script directory. Reuse only local, independently written controls.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_supply_loop import encounters as replay_draw, objective as replay_targets

ROOT = Path(__file__).resolve().parents[2]
DESIGN = ROOT / "design"
TIER_REF = "fe5400e6f5b850e651f14173b49183e8c4d4cafc"
REFS = {
    "tilesets": "87b6b29b44c58b1489ccd02972ca8cac3164c42b",
    "objectives": "318fdf9ca6a411fd0dfc7d21fd33b7a0d96b5717",
    "tiers": TIER_REF,
    "modifiers": TIER_REF,
    "rewards": "1b2441585526a710aa921ad63423b5b33da2d953",
}


def unique(pairs):
    result = dict(pairs)
    assert len(result) == len(pairs), "duplicate JSON key"
    return result


def read(name, ref=None):
    path = DESIGN / "data" / f"{name}.json"
    if name not in REFS:
        raw = path.read_bytes()
    else:
        obj = f"{ref or REFS[name]}:design/data/{name}.json"
        raw = subprocess.check_output(["git", "show", obj], cwd=ROOT)
    data = json.loads(raw, object_pairs_hook=unique)
    assert data["schema_version"] == {"rewards": 4, "atlas": 3, "objectives": 3}.get(name, 2)
    return data


def index(rows, key="id"):
    return unique([(row[key], row) for row in rows])


def integer(n, low=0):
    return type(n) is int and low <= n < 2**53


def unlocked(nodes, cleared):
    return [s for s, row in nodes.items()
            if row["tier"] == 1 or cleared.intersection(row["after_any"])]


def graph(data, sites):
    assert data["graph_revision"] == "alpha-3"
    assert data["admission"] == dict(new_run_cost_by_tier=[0, 1, 1, 1, 1],
        stock="ordinary_by_tier", debit="valid_new_opening_once", last_ticket_loss="earn_from_below",
        investment="separate_optional", revival="same_run_near_encounter", boss_stock="independent",
        ticket_yield=None, aid_limit=None)
    assert data["status"] == "pending_playtest" and data["live_approvals"] == []
    assert data["field"] == "RoguelikeField"
    assert data["access"] == dict(
        gate="post_umbra", quest="Quest_Caliburn_Boss_MyurdinUmbra",
        knowledge=["Knowledge_Unique_MyurdinUmbra", "Knowledge_Umbra_Boss"],
        primary_hub="Region_Node_Abyssone_0002", dlc_01_hub="Region_Node_Abyssone_GardenofTrials",
        trigger="Celestial Astrolabe", sandbox_override="story_gate_only")
    nodes = index(data["nodes"], "site")
    assert len(nodes) == 7 and nodes.keys() == sites.keys()
    assert [n["tier"] for n in nodes.values()] == [1, 1, 2, 2, 3, 4, 5]
    for site, node in nodes.items():
        tier = node["tier"]
        assert integer(tier, 1) and sites[site]["trial"]["tier"] == tier
        assert node["region"] == sites[site]["region"]
        assert node["after_any"] == [s for s in nodes if nodes[s]["tier"] == tier - 1]
    return nodes


def layouts(tier, mods, defaults):
    def options(slot, quota, fallback):
        if not quota:
            return [(None, fallback)]
        assert quota == 1
        return [(m["id"], v) for m in mods["modifiers"] if m["slot"] == slot
                for v in sorted(m["values_by_tier"][tier["tier"] - 1])]

    prefixes = options("prefix", tier["prefixes"], defaults["radius_m"])
    suffixes = options("suffix", tier["suffixes"], defaults["spread_m"])
    choices = []
    for (p, r), (s, spread) in product(prefixes, suffixes):
        if [p, s] in mods["selection"]["excluded_pairs"]:
            continue
        if 9 <= r <= 16 and 1.5 <= spread <= 5 and r - spread >= 6 and r + spread <= 20:
            choices.append(dict(prefix=p, suffix=s, radius_m=r, spread_m=spread))
    assert len(choices) == len({(c["radius_m"], c["spread_m"]) for c in choices})
    return sorted(choices, key=lambda c: (c['radius_m'], c['spread_m']))


def draw(choices, approved, ticket):
    survivors = [c for c in choices if (c["radius_m"], c["spread_m"]) in approved]
    assert integer(ticket) and ticket < len(survivors), "empty or invalid ticket"
    return dict(ticket=ticket, **survivors[ticket])


def quote(rewards, tier, trial, edition, site):
    offer = index(rewards["ordinary_cards"], "site")[site]
    assert (offer["tier"], offer["objective"]) == (trial["tier"], trial["objective"])
    family = offer[edition]
    page = rewards["families"][family]
    assert page["review"] == edition
    names = page["items"] * (3 if edition == "material" else 1)
    assert page["counts"] == ([1, 2, 3] if edition == "material" else [1, 1, 1])
    band, risk = tier["reward_band"], trial["risk"]
    row, = [o for o in rewards["weights_pct"]
            if (o["tier"], o["band"], o["risk"]) == (trial["tier"], band, risk)]
    odds = row[trial["objective"]]
    assert len(odds) == 3 and all(integer(p, 1) for p in odds) and sum(odds) == 100
    outcomes = [[name, n, p] for name, n, p in zip(names, page["counts"], odds, strict=True)]
    return dict(edition=edition, family=family, band=band, risk=risk,
                mode="automatic", outcomes=outcomes)


def outcome(offer, ticket):
    assert integer(ticket) and ticket < 100
    for name, count, pct in offer["outcomes"]:
        if ticket < pct:
            return name, count
        ticket -= pct
    raise AssertionError("incomplete distribution")


def reject(check, *args):
    try:
        check(*args)
    except (AssertionError, KeyError, ValueError):
        return
    raise AssertionError(f"{check.__name__} accepted an invalid fixture")


def verify_display(obj):
    """Check #28's nine text edits. The seven in shared and elite_draw affect hashing."""
    base = read("objectives", "4c5abd722d171acf8f209a5d62d51f08eee897b0")
    expected = deepcopy(base)
    expected["shared"]["hud"].update(setup="Opening Starpath", abort="Run abandoned",
                                      player_death="You fell", run_failed="Run failed")
    draw = expected["elite_draw"]
    draw["formation"]["turnleaf"]["tell"] = "Inward arrow • Rear to point"
    draw["effect"]["fleet_script"]["tell"] = "Rush • Two chevrons • Closing fast"
    draw["effect"]["chorus"]["tell"] = "Chorus • Linked rings • Stronger hits together"
    expected["objectives"][2].update(title="Twisted Alliance", preview=(
        "Clear the bandit groups. Break each pact by defeating all Hernand soldiers or all raiders. "
        "The survivors withdraw."))
    assert expected == obj and obj["shared"]["hud"]["clear"] == "Rift sealed"
    return obj | {"shared": base["shared"], "elite_draw": base["elite_draw"]}


def schedule(obj, route, timing, hash_inputs):
    """Expand every occurrence, including repeated recipes. Keep chapter boundaries."""
    lookup = obj["encounters"]
    if timing["variant"] != "normal":
        lookup = lookup | obj["alternates"]["encounters"]
    plan = route["plan"]
    assert len(route["schedule"]) == len(obj["chapters"]) == 4
    roles, shapes = Counter(), Counter()
    required = pacts = packs = 0
    chapters = []
    for chapter in route["schedule"]:
        assert chapter
        encounters = []
        for name in chapter:
            recipe = lookup[name]
            rule = obj["rules"][recipe["rule"]]
            assigned = unique([(a, role) for role, aliases in rule["roles"].items() for a in aliases])
            groups = recipe["packs"]
            roster = [[(assigned[a], obj["actors"][a]) for a in g] for g in groups]
            local = Counter(r for g in roster for r, _ in g)
            roles.update(local)
            assert 6 <= local.total() <= 12
            assert all(len(g) == len(groups[0]) for g in groups)
            shapes[f"{len(groups)}x{len(groups[0])}"] += 1
            packs += len(groups)
            if rule["match"] == "any":
                assert local["soldier"] == local["raider"] in (4, 6)
                required += local["soldier"]
                pacts += 1
            else:
                assert rule["match"] == "all"
                required += sum(local[r] for r in rule["targets"])
            encounters.append(dict(recipe=name, rule=rule, roster=roster))
        chapters.append(encounters)

    assert shapes == Counter(timing["encounters_by_shape"]) and packs == timing["pack_count"]
    assert shapes.total() == timing["encounters"] == plan["encounters"]
    assert roles == plan["role_counts"] and pacts == plan["pacts"]
    assert roles.total() == plan["planned_primaries"]
    assert (required, roles.total() - required) == (plan["minimum_target_deaths"], plan["max_withdrawals"])
    # #31 v2 includes a historical boss in three columns. Project from v3 directly.
    legacy = timing["active_s"]
    for pace, delta in (("fast", 8), ("typical", 23.3), ("slow", 39.7)):
        assert round(plan[pace + "_active_s"] + delta, 2) == legacy[pace]
    assert all(100 <= n <= 300 for n in plan["projected_faced"].values())
    assert plan["stress_faced"] == required - 2
    assert plan["combined_stress_s"] == legacy["combined_stress"] == round((required - 2) * 1.17, 2)
    assert (plan["combined_stress_s"] < 300) == (timing["variant"] == "normal")
    assert plan["growth_stress_s"] == round(plan["combined_stress_s"] * .95, 2) < 300
    seed = obj["elite_draw"]["fixture_seed"]
    _, marks = replay_draw(route, hash_inputs, seed)
    assert seed == 17 and marks == plan["fixture_draw"] and packs == plan["pack_count"]
    assert len(marks) == plan["marked_packs"] == 6 and plan["marked_primaries"] == 24
    assert replay_targets(route, hash_inputs, 1, 1, seed) == (
        required, plan["max_withdrawals"], required - 1, required - 1)
    for problem in ("withdrawn_target", "disappearance", "stop_same_update"):
        assert replay_targets(route, hash_inputs, 1, 1, seed, problem) is None
    if plan["max_withdrawals"]:
        assert replay_targets(route, hash_inputs, 1, 1, seed, "leave_pending") is None
    return dict(chapters=chapters, plan=plan, seed=seed, marks=marks, mode="effect",
                revision=obj["elite_draw"]["revision"], display=fingerprint(obj),
                roster=fingerprint([e for chapter in chapters for e in chapter]))


def trials(atlas, nodes, tiles):
    obj, tiers, mods, rewards = map(read, ("objectives", "tiers", "modifiers", "rewards"))
    assert tiles["admission"]["live_allowlist"] == rewards["live_allowlist"] == []
    assert obj["example_field"] == tiers["shared"]["field"] == tiles["field"] == rewards["field"] == atlas["field"]
    assert atlas["route"]["chapters"] == obj["chapters"]
    for spec in (obj["admission"], tiles["admission"], tiers["shared"], atlas["route"]):
        assert spec["minimum_active_s"] == 300 and spec["preferred_faced"] == [100, 300]
    compatible = verify_display(obj)
    reject(verify_display, compatible)
    assert tiers["shared"]["objective_schema_version"] == 2 and tiers["shared"]["boss_count"] == 1
    assert atlas["route"]["objective_schema_version"] == obj["schema_version"]
    assert atlas["route"]["reward_schema_version"] == rewards["schema_version"]
    assert not obj["elite_draw"]["live_allowlist"] and obj["elite_draw"]["status"] == "withheld"
    terminal = obj["shared"]["terminal"]
    assert atlas["route"]["kind"] == terminal["kind"] == rewards["scope"] == "ordinary"
    assert atlas["route"]["final_boss_count"] == terminal["boss_count"] == terminal["boss_requests"] == 0
    assert terminal["settlements_per_clear"] == terminal["reward_requests_per_cleared_run"] == 1
    assert terminal["reward_requests_otherwise"] == rewards["boss_requests"] == 0
    assert not rewards["elite_bonus"] and not rewards["withdrawal_penalty"]
    assert all(spec["settlement_identity"] == ["kind", "run"] for spec in (atlas["route"], terminal, rewards))
    assert rewards["requests_per_run"] == 1 and rewards["requests_per_encounter"] == 0
    assert rewards["trigger"] == atlas["route"]["terminal"] == terminal["clear"]
    assert terminal["clear"] == "last_objective_and_confirmed_departures"
    assert rewards["outcome_order"] == ["regular", "double", "rare"]
    assert mods["selection"]["weight_per_legal_tuple"] == 1
    recipes = unique([((r["id"], r.get("variant", "normal")), r)
                      for r in obj["objectives"] + obj["alternates"]["routes"]])
    times = unique([((r["id"], r["variant"]), r) for r in tiers["routes"]])
    assert recipes.keys() == times.keys() and len(times) == 6
    routes = {k: schedule(obj, r, times[k], compatible) for k, r in recipes.items()}
    rows, sites = index(tiers["tiers"], "tier"), index(tiles["sites"])
    assert nodes.keys() == index(rewards["ordinary_cards"], "site").keys()
    assert len({r["plan"]["route_sha256"] for r in routes.values()}) == 6
    totals = Counter()
    cards = {}
    for site, node in nodes.items():
        trial = sites[site]["trial"]
        tier, objective = rows[node["tier"]], trial["objective"]
        assert node["objective"] == objective
        variants = index(trial["schedules"], "variant")
        assert node["variants"] == list(variants) == [v for o, v in routes if o == objective]
        choices = layouts(tier, mods, tiers["shared"]["layout"])
        r, s = trial["radius_m"], trial["spread_m"]
        assert trial["risk"] == ("higher" if r == 9 or r - s == 6 or r + s == 20 else "standard")
        layout = draw(choices, {(r, s)}, 0)
        reject(draw, choices, set(), 0)
        reject(draw, choices, {(r, s)}, 1)
        if site == "red_mountain":
            # Separate ordering test only. The fort survey has just one pair.
            pairs = {(10, 1.5), (10, 4), (14, 4)}
            assert draw(choices, pairs, 1) == dict(layout, ticket=1)
            assert draw(choices, pairs - {(10, 4)}, 1)["radius_m"] == 14
        assert set(node["editions"]) == {"material", "socket"}
        for variant, evidence in variants.items():
            assert evidence["site_approval"] == "hold"
            assert evidence["reward_proof"] == dict(material=None, socket=None)
            route = routes[objective, variant]
            totals.update(fights=route["plan"]["encounters"], packs=route["plan"]["pack_count"],
                          slots=route["plan"]["planned_primaries"], bosses=terminal["boss_requests"])
            for edition in ("material", "socket"):
                offer = quote(rewards, tier, trial, edition, site)
                assert offer["family"] == node["editions"][edition]
                draws = Counter(outcome(offer, i) for i in range(100))
                assert draws == {(name, n): pct for name, n, pct in offer["outcomes"]}
                cards[site, variant, edition] = dict(
                    site=site, tier=node["tier"], objective=objective, variant=variant,
                    terminal=terminal, layout=layout, quote=offer, route=route,
                    region=node["region"], pins=REFS, graph=atlas["graph_revision"])
    assert totals == dict(fights=371, packs=1028, slots=3894, bosses=0)
    assert len(cards) == 28
    journey = ["stone_altar", "abyss_0089", "icemoor", "red_mountain", "abyss_0009"]
    seconds = sum(cards[s, "normal", "material"]["route"]["plan"]["typical_active_s"]
                  for s in journey)
    assert round(seconds, 2) == 2515.35
    fort = cards["red_mountain", "normal", "material"]["quote"]
    assert outcome(fort, 59) == ("Item_gimmick_attach_mechanical_powerplant_0001", 2)
    print("Held survey:", dict(totals), "28 schedule/edition pairs, 2800 outcome tickets")
    return cards


def reachability(nodes, cards, content):
    # Evaluate each configuration against its own hypothetical evidence.
    cards = {k: preview(fixture(card, content)) | {"route": card["route"]}
             for k, card in cards.items()}
    def reachable(available, prior=()):
        cleared = set(prior)
        while picks := available.intersection(unlocked(nodes, cleared)) - cleared:
            cleared.update(picks)
        return cleared

    def highest(available):
        return max((nodes[s]["tier"] for s in reachable(available)), default=0)

    def eligible(pool, blocked):
        result = set()
        for key in pool:
            card = cards[key]
            dependencies = {key, card["site"], card["variant"], card["objective"], card["quote"]["family"]}
            if card["route"]["plan"]["max_withdrawals"]:
                dependencies.add("withdrawal")
            if dependencies.isdisjoint(blocked):
                result.add(card["site"])
        return result

    materials = {k for k in cards if k[2] == "material"}
    sockets = set(cards) - materials
    assert highest(eligible(set(), set())) == 0
    for pool in (materials, sockets, set(cards)):
        counts = Counter()
        for flags in product((False, True), repeat=len(nodes)):
            held = {s for s, off in zip(nodes, flags) if off}
            available = eligible(pool, held)
            missing = set(range(1, 6)) - {nodes[s]["tier"] for s in available}
            limit = min(missing, default=6)
            assert reachable(available) == {s for s in available if nodes[s]["tier"] < limit}
            counts[highest(available)] += 1
        assert [counts[i] for i in range(6)] == [32, 24, 36, 18, 9, 9]
        outages = [highest(eligible(pool, {s})) for s in nodes]
        assert outages == [5, 5, 5, 5, 2, 3, 4]
        assert [highest(eligible(pool, {nodes[s]["objective"]})) for s in nodes] == [2, 3, 1, 1, 2, 3, 2]
        for key in pool:
            assert eligible({key}, {key}) == set()
            assert eligible({key}, set()) == {key[0]}
            for blocked in ("withdrawal", "component", "scale", "destruction", "insight"):
                depends = (bool(cards[key]["route"]["plan"]["max_withdrawals"])
                           if blocked == "withdrawal" else cards[key]["quote"]["family"] == blocked)
                assert bool(eligible({key}, {blocked})) != depends
        # Cross site outages with both shared dependencies on these exact, current cards.
        for flags in product((False, True), repeat=len(nodes)):
            held = {s for s, off in zip(nodes, flags, strict=True) if off}
            for leave, component in product((False, True), repeat=2):
                blocked = held | (set() if leave else {"withdrawal"}) | (set() if component else {"component"})
                active = eligible(pool, blocked)
                tiers = {nodes[s]["tier"] for s in active}
                assert highest(active) == min(set(range(1, 7)) - tiers) - 1
                if not leave or (pool == materials and not component):
                    assert highest(active) <= 1
        assert highest(eligible(pool, {"withdrawal"})) == 1
        assert highest(eligible(pool, {"withdrawal", "component"})) == 1
        assert highest(eligible(pool, {"component"})) == (1 if pool == materials else 5)
        assert highest(eligible(pool, {"scale"})) == (2 if pool == materials else 5)
        assert highest(eligible(pool, {"destruction"})) == (2 if pool == sockets else 5)
        assert highest(eligible(pool, {"insight"})) == (3 if pool == sockets else 5)
    assert highest(eligible(cards, {"scale", "destruction"})) == 2
    assert highest(eligible(cards, {"component", "insight"})) == 3
    # The II socket cards can each restore II in isolation. Neither fixes IV.
    for s in ("sunrise", "abyss_0089"):
        for variant in nodes[s]["variants"]:
            pool = materials | {(s, variant, "socket")}
            assert highest(eligible(pool, {"component"})) == 3
            assert highest(eligible(pool, {"component", "withdrawal"})) == 1
            pool.add(("red_mountain", "normal", "socket"))
            assert highest(eligible(pool, {"component"})) == 5
    # One held variant never inherits another's evidence. Repeated clears count once.
    for key in cards:
        assert highest(eligible(set(cards) - {key}, set())) == 5
    assert reachable({"icemoor"}, ["stone_altar", "sunrise"]) == {"stone_altar", "sunrise", "icemoor"}
    print(content, "3 pools × 128 site subsets, per-site ceilings", outages,
          "and shared dependency outages passed")


def fingerprint(value):
    raw = json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(raw.encode()).hexdigest()


def fixture(card, content):
    """Synthetic only. No measured transform or real authorization is in the draft."""
    site, route, offer = card["site"], card["route"], card["quote"]
    scope = f"fixture/{content}/{site}/{card['variant']}"
    edition = f"{scope}/{offer['edition']}"
    return dict(
        card=card, build="fixture-2.06.1", content=content, field="RoguelikeField",
        transform=scope + "/settled-1", phase=scope + "/phase-1", sources=content + "/names-1",
        layout_order=[card["layout"]], time_limit_s=None, interval_ms=150,
        site_proof=scope + "/site-1", reward_proof=edition + "/reward-1",
        safety=scope + "/roster-1", turnover=scope + "/capacity-1",
        access=edition + "/access-1", delivery=edition + "/delivery-1",
        equipment=edition + "/equipment-1" if offer["edition"] == "socket" else None,
        outcomes=[edition + f"/outcome-{i}" for i in range(3)],
        story=True, withdrawal=True, safe_point=scope + "/nearby-1", aid=1,
        effect_support=scope + "/effects-1", reveal=scope + "/cue-1", cleanup=scope + "/return-1",
        investment=0, price_revision="test-1", build_options="fixture-specialisation",
        active_s=360, contacts=route["plan"]["projected_faced"]["fast"])


def preview(current):
    """Test the comparison contract against fresh evidence, never against saved approvals."""
    card = current["card"]
    for gate in ("story", "safe_point", "site_proof", "effect_support", "reveal", "cleanup", "safety", "turnover",
                 "reward_proof", "access", "delivery", "transform", "sources"):
        assert current[gate], gate
    assert integer(current["aid"]) and integer(current["investment"])
    assert card["terminal"]["boss_requests"] == 0 and card["terminal"]["kind"] == "ordinary"
    assert current["active_s"] >= 300 and 100 <= current["contacts"] <= 300
    if card["route"]["plan"]["max_withdrawals"]:
        assert current["withdrawal"]
    if card["quote"]["edition"] == "socket":
        assert current["equipment"]
    assert len(current["outcomes"]) == 3 and all(current["outcomes"])
    assert current["layout_order"][card["layout"]["ticket"]] == card["layout"]
    visible = {k: v for k, v in card.items() if k != "route"}
    route = card["route"]
    return dict(**visible, content=current["content"], build=current["build"],
                route_sha256=route["plan"]["route_sha256"], roster=route["roster"],
                draw={k: route[k] for k in ("seed", "revision", "mode", "marks")},
                aid=current["aid"], investment=current["investment"], build_options=current["build_options"],
                time_limit_s=current["time_limit_s"], comparison=fingerprint(current))


def validate(saved, current):
    assert saved.get("comparison")
    assert fingerprint(saved) == fingerprint(preview(current)), "stale preview"


def launch_check(saved, on_load, on_enter):
    validate(saved, on_load)
    validate(saved, on_enter)


def check_changes(cards, content):
    count = 0
    for key, card in cards.items():
        current = fixture(card, content)
        saved = json.loads(json.dumps(preview(current)))
        launch_check(saved, current, current)
        original = fingerprint(saved)
        reject(validate, dict(saved, comparison=None), current)
        other = "socket" if key[2] == "material" else "material"
        reject(validate, saved, fixture(cards[key[0], key[1], other], content))
        alternate, = [c for (s, v, e), c in cards.items() if s == key[0] and v != key[1] and e == key[2]]
        reject(validate, saved, fixture(alternate, content))
        changes = {
            "transform": "changed", "phase": "changed", "sources": "changed",
            "content": "dlc_01" if content == "base" else "base",
            "build": "changed", "site_proof": None, "reward_proof": None, "story": False,
            "safe_point": None, "turnover": None, "safety": None, "access": None,
            "active_s": 299, "contacts": 99, "delivery": None, "time_limit_s": 900,
            "card.terminal.boss_requests": 1, "card.tier": 0, "card.graph": "unknown",
            "effect_support": None, "reveal": None, "cleanup": None, "aid": 0, "investment": 4,
            "price_revision": "stale", "build_options": "changed", "card.route.seed": 18,
            "card.route.mode": "formation", "card.route.marks": [], "card.route.revision": "stale",
            "card.route.roster": "changed", "card.route.plan.route_sha256": "changed",
            "card.quote.risk": "changed", "card.variant": "changed",
            "card.quote.mode": "ground", "card.quote.outcomes.0.1": 99,
            "card.quote.outcomes.0.2": 0, "card.quote.outcomes.2.0": "changed",
            "card.route.chapters.0.0.roster.0.0": ["changed", "changed"],
            "card.route.chapters.0": list(reversed(card["route"]["chapters"][0])),
            "card.layout.radius_m": 11, "card.layout.prefix": "changed",
            "layout_order.0": dict(card["layout"], spread_m=3),
            "outcomes.0": None, "outcomes.1": None, "outcomes.2": None,
        }
        if key[2] == "socket":
            changes["equipment"] = None
        if card["route"]["plan"]["max_withdrawals"]:
            changes["withdrawal"] = False
        for path, replacement in changes.items():
            changed = deepcopy(current)
            parts = [int(p) if p.isdigit() else p for p in path.split(".")]
            dest = changed
            for part in parts[:-1]:
                dest = dest[part]
            dest[parts[-1]] = replacement
            # Already stale on load, or valid on load but revoked before Enter.
            reject(launch_check, saved, changed, current)
            reject(launch_check, saved, current, changed)
            count += 1
        assert fingerprint(saved) == original
    print(content, len(cards), "preview round-trips and", count, "mutations at both checks")


def check_turnover():
    # Stone Altar, synthetic clear extent from the placement review in issue 37.
    def safe(distance, drift, extent, outstanding=0):
        return outstanding == 0 and distance + drift + 12 + 2.5 + 4 <= extent

    assert safe(0, 4, 44) and safe(23, 4, 46)
    assert not safe(23, 4, 44) and not safe(23, 8, 46)
    assert not safe(0, 0, 46, outstanding=1)


def main():
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    atlas = read("atlas")
    tiles = read("tilesets")
    sites = index(tiles["sites"])
    nodes = graph(atlas, sites)
    for pos, field, value in [(0, "site", "stonemire"), (0, "region", "unknown"),
                              (1, "after_any", ["icemoor"]), (2, "after_any", []),
                              (4, "after_any", ["missing"]), (5, "after_any", ["stone_altar"]),
                              (6, "tier", 4)]:
        broken = deepcopy(atlas)
        broken["nodes"][pos][field] = value
        reject(graph, broken, sites)
    reject(graph, dict(atlas, live_approvals=["stone_altar"]), sites)
    cards = trials(atlas, nodes, tiles)
    for content in ("base", "dlc_01"):
        reachability(nodes, cards, content)
        check_changes(cards, content)
    check_turnover()
    print("Six v3 route hashes and seed 17 draws passed. Live pool empty.")


if __name__ == "__main__":
    main()
