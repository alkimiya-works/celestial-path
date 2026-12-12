"""Offline design checks. Only synthetic approvals and embedded profile examples."""

import hashlib
import json
import re
import subprocess
from collections import Counter
from copy import deepcopy
from itertools import product
from pathlib import Path
from uuid import UUID

ROOT = Path(__file__).resolve().parents[2]
DESIGN = ROOT / "design"
TIER_REF = "a249d5ce7d1e8aaf6b775e04354ae6a02f2a4228"
REFS = {
    "tilesets": "db193044f794e2545f852768b34a4a1ce6d94cf2",
    "objectives": "6eabc27280bb4dcf14d84da3d5fba3cb8009ee60",
    "tiers": TIER_REF,
    "modifiers": TIER_REF,
    "rewards": "12d675586ef77a3411da4d810b4f6faf2ed0f300",
}


def unique(pairs):
    result = dict(pairs)
    assert len(result) == len(pairs), "duplicate JSON key"
    return result


def read(name):
    path = DESIGN / "data" / f"{name}.json"
    if name not in REFS:
        raw = path.read_bytes()
    else:
        obj = f"{REFS[name]}:design/data/{name}.json"
        raw = subprocess.check_output(["git", "show", obj], cwd=ROOT)
    data = json.loads(raw, object_pairs_hook=unique)
    assert data["schema_version"] == {"rewards": 3, "bosses": 1}.get(name, 2)
    return data


def index(rows, key="id"):
    return unique([(row[key], row) for row in rows])


def integer(n, low=0):
    return type(n) is int and low <= n < 2**53


def unlocked(nodes, cleared):
    return [s for s, row in nodes.items()
            if row["tier"] == 1 or cleared.intersection(row["after_any"])]


def graph(data, sites):
    assert data["graph_revision"] == "alpha-2"
    assert data["status"] == "pending_playtest" and data["live_approvals"] == []
    assert data["field"] == "RoguelikeField"
    assert data["access"]["gate"] == "post_umbra"
    assert data["access"]["sandbox_override"] == "story_gate_only"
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


def quote(rewards, tier, trial, edition):
    boss = index(rewards["boss_cards"], "boss")[trial["boss"]]
    family = boss[edition][trial["objective"]]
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


def schedule(obj, route, timing):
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
    for pace in ("fast", "typical"):
        assert 100 <= plan["projected_faced"][pace] <= 300
        assert plan[pace + "_active_s"] == timing["active_s"][pace] >= 300
    assert (timing["active_s"]["combined_stress"] < 300) == (timing["variant"] == "normal")
    return dict(chapters=chapters, plan=plan, timing=timing)


def trials(atlas, nodes, tiles):
    obj, tiers, mods, rewards = map(read, ("objectives", "tiers", "modifiers", "rewards"))
    assert tiles["admission"]["live_allowlist"] == rewards["live_allowlist"] == []
    assert obj["example_field"] == tiers["shared"]["field"] == tiles["field"] == rewards["field"] == atlas["field"]
    assert atlas["route"]["chapters"] == obj["chapters"]
    for spec in (obj["admission"], tiles["admission"], tiers["shared"], atlas["route"]):
        assert spec["minimum_active_s"] == 300 and spec["preferred_faced"] == [100, 300]
    assert atlas["route"]["final_boss_count"] == tiers["shared"]["boss_count"] == 1
    assert rewards["requests_per_run"] == 1 and rewards["requests_per_encounter"] == 0
    assert rewards["trigger"] == "committed_boss_clear"
    assert rewards["outcome_order"] == ["regular", "double", "rare"]
    assert mods["selection"]["weight_per_legal_tuple"] == 1
    recipes = unique([((r["id"], r.get("variant", "normal")), r)
                      for r in obj["objectives"] + obj["alternates"]["routes"]])
    times = unique([((r["id"], r["variant"]), r) for r in tiers["routes"]])
    assert recipes.keys() == times.keys() and len(times) == 6
    routes = {k: schedule(obj, r, times[k]) for k, r in recipes.items()}
    rows, sites = index(tiers["tiers"], "tier"), index(tiles["sites"])
    bosses = index(read("bosses")["candidates"], "name")
    totals = Counter()
    cards = {}
    for site, node in nodes.items():
        trial = sites[site]["trial"]
        tier, boss, objective = rows[node["tier"]], trial["boss"], trial["objective"]
        assert {"base", "dlc_01"} <= set(bosses[boss]["sources"]) and boss in tier["candidates"]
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
            totals.update(fights=route["plan"]["encounters"], packs=route["timing"]["pack_count"],
                          slots=route["plan"]["planned_primaries"], bosses=1)
            for edition in ("material", "socket"):
                offer = quote(rewards, tier, trial, edition)
                assert offer["family"] == node["editions"][edition]
                draws = Counter(outcome(offer, i) for i in range(100))
                assert draws == {(name, n): pct for name, n, pct in offer["outcomes"]}
                cards[site, variant, edition] = dict(
                    site=site, tier=node["tier"], objective=objective, variant=variant,
                    boss=boss, layout=layout, quote=offer, route=route)
    assert totals == dict(fights=371, packs=1028, slots=3894, bosses=14)
    assert len(cards) == 28
    journey = ["stone_altar", "abyss_0089", "icemoor", "red_mountain", "abyss_0009"]
    seconds = sum(cards[s, "normal", "material"]["route"]["timing"]["active_s"]["typical"]
                  for s in journey)
    assert round(seconds, 2) == 2631.85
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
            dependencies = {card["site"], card["boss"], card["objective"], card["quote"]["family"]}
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
        for field, expected in [("boss", [5, 5, 5, 5, 2, 3, 4]), ("objective", [2, 3, 1, 1, 2, 3, 2])]:
            assert [highest(eligible(pool, {cards[s, "normal", "material"][field]}))
                    for s in nodes] == expected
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
        safety=scope + "/roster-boss-1", turnover=scope + "/capacity-1",
        access=edition + "/access-1", delivery=edition + "/delivery-1",
        equipment=edition + "/equipment-1" if offer["edition"] == "socket" else None,
        outcomes=[edition + f"/outcome-{i}" for i in range(3)],
        story=True, boss_available=True, withdrawal=True,
        active_s=360, contacts=route["plan"]["projected_faced"]["fast"])


def preview(current):
    """Test the comparison contract against fresh evidence, never against saved approvals."""
    card = current["card"]
    for gate in ("story", "boss_available", "site_proof", "safety", "turnover",
                 "reward_proof", "access", "delivery", "transform", "sources"):
        assert current[gate], gate
    assert current["active_s"] >= 300 and 100 <= current["contacts"] <= 300
    if card["route"]["plan"]["max_withdrawals"]:
        assert current["withdrawal"]
    if card["quote"]["edition"] == "socket":
        assert current["equipment"]
    assert len(current["outcomes"]) == 3 and all(current["outcomes"])
    assert current["layout_order"][card["layout"]["ticket"]] == card["layout"]
    visible = {k: v for k, v in card.items() if k != "route"}
    return dict(**visible, content=current["content"], build=current["build"],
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
            "boss_available": False, "turnover": None, "safety": None, "access": None,
            "active_s": 299, "contacts": 99, "delivery": None, "time_limit_s": 900,
            "card.boss": "Boss_Void_Knight_1", "card.tier": 0,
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


def migrate_fixture(old, nodes, new_epoch):
    """Only the unpublished, previously validated example. Never restore a roll."""
    if old["schema_version"] == 2:
        return old
    assert (old["schema_version"], old["graph_revision"]) == (1, "alpha-1")
    assert set(old["cleared"]) <= nodes.keys() and old["active"] is None
    for row in old["history"]:
        assert row["tier"] == nodes[row["site"]]["tier"]
    return dict(old, epoch=new_epoch, schema_version=2, graph_revision="alpha-2",
                revision=old["revision"] + 1, plans=[], unlocked=unlocked(nodes, set(old["cleared"])),
                history=[dict(row, legacy=True) for row in old["history"]])


def check_profile(p, nodes, fixtures, revision):
    assert integer(p["schema_version"]) and p["schema_version"] == 2
    assert p["graph_revision"] == revision and UUID(p["epoch"])
    assert integer(p["last_id"]) and integer(p["revision"])
    cleared = set(p["cleared"])
    assert p["cleared"] == [s for s in nodes if s in cleared]
    assert p["unlocked"] == unlocked(nodes, cleared) and cleared <= set(p["unlocked"])
    assert len(p["history"]) <= 32
    plans = index(p["plans"])
    ids = index(p["plans"] + p["history"])
    assert all(integer(n, 1) and n <= p["last_id"] for n in ids)
    if p["active"] is not None:
        a = p["active"]
        assert integer(a["id"], 1) and a["id"] in plans
        assert integer(a["attempt"], 1) and a["state"] in {"running", "stopped"}
    for plan in plans.values():
        assert plan["site"] in p["unlocked"]
        expected = fixtures[plan["site"], plan["variant"], plan["quote"]["edition"]]
        assert integer(plan["layout"]["ticket"]) and integer(plan["tier"], 1)
        validate({k: v for k, v in plan.items() if k != "id"}, fixture(expected, "base"))

    stats = p["stats"]
    results = {"clear": "clears", "failed": "failed", "abandoned": "abandoned",
               "interrupted": "interrupted"}
    assert set(stats) == set(results.values()) | {"personal_kills"}
    assert all(map(integer, stats.values()))
    total = sum(stats[key] for key in results.values())
    assert len(p["history"]) == min(total, 32)
    assert len(cleared) <= stats["clears"] and total + len(plans) <= p["last_id"]
    if total <= 32:
        assert cleared == {row["site"] for row in p["history"] if row["result"] == "clear"}
    totals = Counter()
    for row in p["history"]:
        assert UUID(row["epoch"]) and integer(row["attempt"], 1)
        assert integer(row["personal_kills"]) and row["site"] in p["unlocked"]
        assert integer(row["tier"], 1) and row["tier"] == nodes[row["site"]]["tier"]
        assert row["objective"] == nodes[row["site"]]["objective"]
        if not row.get("legacy"):
            assert row["variant"] in nodes[row["site"]]["variants"]
            seen = row["observed"]
            if seen is None:
                assert row["result"] == "interrupted" and row["personal_kills"] == 0
            else:
                assert all(integer(v) for k, v in seen.items() if k != "boss_defeated")
                assert seen["contacts"] <= seen["planned"] and seen["active_ms"] <= seen["elapsed_ms"]
                assert seen["primary_deaths"] + seen["withdrawn"] + seen["unconfirmed"] <= seen["planned"]
                assert seen["boss_defeated"] is (row["result"] == "clear")
                if row["result"] == "clear":
                    assert seen["primary_deaths"] >= seen["minimum_deaths"]
                    assert seen["primary_deaths"] + seen["withdrawn"] == seen["planned"]
                    assert seen["unconfirmed"] == 0

        totals[results[row["result"]]] += 1
        totals["personal_kills"] += row["personal_kills"]
        reward = row["reward"]
        if row["result"] != "clear":
            assert reward is None
            continue
        assert isinstance(reward, dict) and reward["request_closed"] is True
        assert row["site"] in cleared
        assert integer(reward["quantity"], 1) and integer(reward["confirmed"])
        if not row.get("legacy"):
            assert integer(reward["draw"]) and reward["draw"] < 100
            assert reward["edition"] in {"material", "socket"}
        assert reward["mode"] in {"ground", "automatic"}
        receipt = reward["receipt"]
        assert receipt in {"confirmed", "unconfirmed", "refused", "not_sent", "dropped"}
        assert (receipt != "dropped" or reward["mode"] == "ground")
        assert reward["confirmed"] <= reward["quantity"] <= 3
        if receipt == "confirmed":
            assert reward["confirmed"] == reward["quantity"]
        elif receipt != "unconfirmed":
            assert reward["confirmed"] == 0
    assert all(totals[k] <= v and (total > 32 or totals[k] == v) for k, v in stats.items())


def check_examples(atlas, nodes, fixtures):
    doc = (DESIGN / "profile-schema.md").read_text(encoding="utf-8")
    examples = re.findall(r"```json\n(.*?)\n```", doc, re.S)
    preview, success = [json.loads(e, object_pairs_hook=unique) for e in examples]

    def verify(snapshot):
        restored = json.loads(json.dumps(snapshot), object_pairs_hook=unique)
        assert restored == snapshot
        check_profile(restored, nodes, fixtures, atlas["graph_revision"])

    verify(dict(preview, revision=0, last_id=0, plans=[]))
    verify(preview)
    active = dict(preview, revision=2, active=dict(id=1, attempt=1, state="running"))
    verify(active)
    verify(dict(active, active=dict(id=1, attempt=1, state="stopped")))
    verify(dict(active, active=dict(id=1, attempt=2, state="running")))
    assert success["epoch"] == active["epoch"] and success["id"] == active["active"]["id"]
    offer = preview["plans"][0]["quote"]
    assert outcome(offer, success["reward"]["draw"]) == (success["reward"]["item"], 2)
    assert success["reward"]["quantity"] == 2
    plan = fixtures["stone_altar", "normal", "material"]["route"]["plan"]
    assert success["observed"]["settled"] == plan["encounters"]
    assert success["observed"]["planned"] == plan["planned_primaries"]
    assert success["observed"]["minimum_deaths"] == plan["minimum_target_deaths"]
    sealed = dict(preview, revision=3, plans=[], history=[success], cleared=["stone_altar"],
                  unlocked=["stone_altar", "stonemire", "sunrise", "abyss_0089"],
                  stats=dict(preview["stats"], clears=1, personal_kills=237))
    verify(sealed)
    # A recovered active backup closes with no reward. A recovered clear stays closed.
    new_epoch = "eebce7aa-ce2e-4e52-a1ee-d2012134148b"
    interrupted = dict(success, result="interrupted", observed=None, reward=None, personal_kills=0)
    verify(dict(preview, epoch=new_epoch, revision=3, history=[interrupted], plans=[],
                stats=dict(preview["stats"], interrupted=1)))
    verify(dict(sealed, revision=4, epoch=new_epoch))
    # Old item facts stay historical. No guess about an edition, schedule or draw.
    old_reward = dict(success["reward"])
    del old_reward["edition"], old_reward["draw"]
    old_clear = dict(success, reward=old_reward)
    del old_clear["variant"], old_clear["observed"]
    old = dict(sealed, schema_version=1, graph_revision="alpha-1", last_id=2,
               history=[old_clear], plans=[{"id": 2, "definition": "obsolete"}])
    migrated = migrate_fixture(old, nodes, new_epoch)
    verify(migrated)
    assert not migrated["plans"] and migrated["history"][0]["reward"] == old_reward
    assert migrated == migrate_fixture(migrated, nodes, new_epoch)
    reject(migrate_fixture, dict(old, cleared=["unknown"]), nodes, new_epoch)
    # A preview that was current when backed up must fail with a revoked outcome.
    backup = dict(sealed, revision=4, last_id=2, plans=[dict(preview["plans"][0], id=2)])
    verify(backup)
    unchanged = deepcopy(backup)
    current = fixture(fixtures["stone_altar", "normal", "material"], "base")
    current["outcomes"][2] = None
    reject(validate, {k: v for k, v in backup["plans"][0].items() if k != "id"}, current)
    assert backup == unchanged and backup["history"][0]["reward"]["request_closed"]
    for update in (dict(unconfirmed=1), dict(boss_defeated=False), dict(primary_deaths=237)):
        bad_row = dict(success, observed=dict(success["observed"], **update))
        reject(verify, dict(sealed, history=[bad_row]))
    for receipt, n in [("confirmed", 2), ("refused", 0), ("not_sent", 0)]:
        updated = dict(success, reward=dict(success["reward"], receipt=receipt, confirmed=n))
        verify(dict(sealed, revision=4, history=[updated]))
    partial = dict(success["observed"], settled=0, primary_deaths=2, contacts=3,
                   active_ms=5000, elapsed_ms=7000, boss_defeated=False)
    abort = dict(success, id=2, result="abandoned", reward=None, personal_kills=2, observed=partial)
    verify(dict(sealed, last_id=2, history=[success, dict(abort, result="failed")], revision=7,
                stats=dict(sealed["stats"], failed=1, personal_kills=239)))
    verify(dict(sealed, last_id=2, history=[success, abort], revision=7,
                stats=dict(sealed["stats"], abandoned=1, personal_kills=239)))
    # Evict the original success. Losing its row must not remove the unlock.
    tail = [dict(abort, id=i) for i in range(2, 34)]
    verify(dict(sealed, last_id=33, history=tail, revision=100,
                stats=dict(sealed["stats"], abandoned=32, personal_kills=301)))
    for wrong in [dict(request_closed=False), dict(receipt="confirmed", confirmed=0),
                  dict(receipt="refused", confirmed=1), dict(receipt="dropped")]:
        row = dict(success, reward=dict(success["reward"], **wrong))
        reject(verify, dict(sealed, history=[row]))
    for bad in [dict(preview, schema_version=3), dict(preview, unlocked=list(nodes)),
                dict(preview, cleared=["icemoor"]), dict(preview, last_id=True),
                dict(active, active=dict(id=2, attempt=1, state="running")),
                dict(sealed, history=[success, success]), dict(sealed, history=[success, *tail]),
                dict(sealed, plans=preview["plans"]), dict(sealed, history=[dict(success, reward=None)])]:
        reject(verify, bad)
    for field, value in [("content", "dlc_01"), ("time_limit_s", 0), ("boss", "unknown"),
                         ("objective", "hunt"), ("quote", dict(offer, edition="socket")),
                         ("layout", dict(preview["plans"][0]["layout"], ticket=1))]:
        reject(verify, dict(preview, plans=[dict(preview["plans"][0], **{field: value})]))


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
    check_examples(atlas, nodes, cards)
    print("Offline chart, draws, profile round-trips and invalid fixtures passed. Live pool empty.")


if __name__ == "__main__":
    main()
