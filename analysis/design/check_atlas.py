"""Read-only Atlas comparison. No real offer can open from these drafts."""

import argparse
import hashlib
import json
from collections import Counter
from copy import deepcopy
from itertools import product
from math import cos, dist, pi, sin
from pathlib import Path
from xml.etree import ElementTree

HERE = Path(__file__).resolve().parent
DESIGN = HERE.parents[1] / "design"
FIXTURES = HERE / "fixtures/pr45/overlap"
INPUTS = ("objectives", "tiers", "modifiers", "tilesets", "rewards", "progression")


def unique(pairs):
    result = dict(pairs)
    assert len(result) == len(pairs), "duplicate JSON key"
    return result


def integer(n, low=0):
    return type(n) is int and low <= n < 2**53


def canonical(value):
    """CPython 3.14 JSON comparison bytes, also used by the v4 route draw."""
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
                      allow_nan=False).encode("utf-8")


def fingerprint(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def same(left, right, label):
    assert canonical(left) == canonical(right), f"stale or incompatible {label}"


def parse(raw):
    obj = json.loads(raw.decode("utf-8"), object_pairs_hook=unique)
    canonical(obj)  # Reject non-finite numbers and unpaired surrogates.
    return obj


def read(name, root=DESIGN / "data"):
    path = root / (name + ".json")
    if name == "atlas":
        return parse(path.read_bytes())
    assert name in INPUTS
    # Only absence is a fixture case. A bad file, directory or dangling link is fatal.
    try:
        path.lstat()
    except FileNotFoundError:
        print(f"fixture: {name} (historical comparison)")
        return parse((FIXTURES / path.name).read_bytes())
    print(f"checkout: {name} (historical comparison)")
    data = parse(path.read_bytes())
    reference = parse((FIXTURES / path.name).read_bytes())
    # Compare semantic review fields. Use the supplied schedules and verify every
    # supplied derived plan independently below. Never replace a mismatched value.
    if name == "objectives":
        projection = deepcopy(data)
        for row in projection["objectives"] + projection["alternates"]["routes"]:
            assert isinstance(row.pop("plan"), dict)
    elif name == "progression":
        projection = {k: data[k] for k in reference}
    else:
        projection = data
    same(projection, reference, name)
    return data


def index(rows, key="id"):
    return unique([(row[key], row) for row in rows])


def reject(check, *args):
    try:
        check(*args)
    except (AssertionError, KeyError, ValueError, TypeError, IndexError):
        return
    raise AssertionError(f"{check.__name__} accepted an invalid fixture")


def unlocked(nodes, cleared):
    return [s for s, row in nodes.items()
            if row["tier"] == 1 or cleared.intersection(row["after_any"])]


def post_umbra(access, content, signals):
    # Provisional live gate. Synthetic route tests exercise base adjacency separately.
    required = [access["quest"], *access["knowledge"]]
    return (signals.get("build") == "2.06.1" and content == "dlc_01"
            and signals.get("quest_source") == access["quest_source"]
            and all(signals.get(name) is True for name in required))


def graph(data, sites):
    assert set(data) == {"schema_version", "graph_revision", "status", "field", "access",
                         "pacing_target", "admission", "route", "nodes", "live_approvals"}
    same([data["schema_version"], data["graph_revision"]], [4, "alpha-4"], "atlas")
    same(data["admission"], dict(new_run_cost_by_tier=[0, 1, 1, 1, 1],
         stock="ordinary_by_tier", debit="valid_new_opening_once", last_ticket_loss="earn_from_below",
         investment="separate_optional", revival="same_run_near_encounter", boss_stock="independent",
         ticket_yield=None, aid_limit=None), "admission")
    assert data["status"] == "pending_playtest" and data["live_approvals"] == []
    assert data["field"] == "RoguelikeField"
    same(data["access"], dict(
        gate="post_umbra", quest="Quest_Caliburn_Boss_MyurdinUmbra", quest_source="questinfo.dlc_01",
        base="hold_missing_quest_proof", dlc_01="completed_quest_and_both_knowledge",
        knowledge=["Knowledge_Unique_MyurdinUmbra", "Knowledge_Umbra_Boss"],
        primary_hub="Region_Node_Abyssone_0002", dlc_01_hub="Region_Node_Abyssone_GardenofTrials",
        trigger="Celestial Astrolabe", sandbox_override="story_gate_only"), "gate")
    nodes = index(data["nodes"], "site")
    assert len(nodes) == 7 and nodes.keys() == sites.keys()
    assert [n["tier"] for n in nodes.values()] == [1, 1, 2, 2, 3, 4, 5]
    for site, node in nodes.items():
        assert set(node) == {"site", "region", "tier", "after_any", "objective", "variants", "editions"}
        tier = node["tier"]
        assert integer(tier, 1) and sites[site]["trial"]["tier"] == tier
        assert node["region"] == sites[site]["region"]
        assert node["after_any"] == [s for s in nodes if nodes[s]["tier"] == tier - 1]
    return nodes


def gate(setup, count, earlier_alive, room, elapsed_ms, fps, pending=0):
    """The new guard counts queued replacements as occupied primaries."""
    occupied = sum(earlier_alive) + pending
    return (0 < count <= setup["wave_size"]
            and occupied <= setup["next_wave_at"]
            and room >= setup["track_reserve"] + count * setup["tracks_per_primary"]
            and elapsed_ms >= setup["wave_gap_ms"]
            and not (occupied and 0 < fps < setup["min_fps"]))


def position(config, pack, member):
    """One-based stationary probe. No terrain or facing evidence."""
    a = 2*pi*((pack-1) % config["ring"])/config["ring"]
    b = a + 2*pi*(member-1)/config["wave_size"]
    return tuple(config["radius_m"]*f(a) + config["spread_m"]*f(b) for f in (sin, cos))


def check_pacing(target, setup):
    same(target, dict(status="hold_pending_matched_drafts_and_live_tests", total=320, stress_total=400,
         wave_size=40, next_wave_at=20, ring=6, radius_m=16, spread_m=10, interval_ms=150,
         wave_gap_ms=2000, min_fps=15, track_reserve=16, tracks_per_primary=2), "owner target")
    same(setup, dict(layout="player_relative_ring", wave_size=24, next_wave_at=2, ring=6, radius_m=14,
         spread_m=6, interval_ms=150, wave_gap_ms=2000, min_fps=15, track_max=1024, track_reserve=16,
         tracks_per_primary=2, ordinary_test_boss=0, run_limit_s=None), "historical density")
    for config, totals, peak in ((setup, (238, 300), 26), (target, (320, 400), 60)):
        size, limit = config["wave_size"], config["next_wave_at"]
        assert size + limit == peak
        for total in totals:
            sizes = [min(size, total-i) for i in range(0, total, size)]
            for n in set(sizes):
                room = config["track_reserve"] + n * config["tracks_per_primary"]
                gap, fps = config["wave_gap_ms"], config["min_fps"]
                survivors = [1, limit-1]
                assert gate(config, n, survivors, room, gap, fps)
                assert gate(config, n, survivors, room, gap, 0)
                assert gate(config, n, [], room, gap, 1)
                assert not gate(config, n, survivors+[1], room, gap, fps)
                assert not gate(config, n, survivors, room-1, gap, fps)
                assert not gate(config, n, survivors, room, gap-1, fps)
                assert not gate(config, n, survivors, room, gap, fps-1)
    assert gate(target, 40, [9, 10], 96, 2000, 15, pending=1)
    assert not gate(target, 40, [10, 10], 96, 2000, 15, pending=1)
    assert not gate(target, 40, [], 96, 2000, 14, pending=1)
    assert position(target, 1, 1) == position(target, 7, 1)
    assert round(dist(position(target, 1, 10), position(target, 2, 32)), 3) == 0.457
    print("Target 8 x 40, stress 10 x 40, peak 60: HELD. Historical 24/2 comparison only.")


def resolve(obj, row):
    """Rebuild both v4 hashes from ordered named groups and the seed-17 draw."""
    spec, schedule = obj["elite_draw"], row["schedule"]
    width, ring = (obj["shared"]["setup"][k] for k in ("wave_size", "ring"))
    body = {k: v for k, v in obj.items() if k not in ("objectives", "alternates")}
    body.update({k: v for k, v in row.items() if k != "plan"})
    body["groups"] = {g: obj["groups"][g] for part in schedule for pack in part for g in pack}
    revision = fingerprint(body)

    def pick(label, ordinal, count):
        return int(fingerprint([revision, spec["fixture_seed"], label, ordinal]), 16) % count

    ordered, chosen, sizes, marks = [], [], [], []
    roles = Counter()
    pacts = 0
    last = sum(map(len, schedule))
    for chapter, (packs, quota) in enumerate(zip(schedule, spec["groups_per_chapter"], strict=True), 1):
        candidates = []
        for names in packs:
            number = len(ordered) + 1
            groups, eligible = [], []
            counts = Counter()
            for g, name in enumerate(names, 1):
                recipe = body["groups"][name]
                rule = recipe["rule"]
                members = []
                for alias in recipe["members"]:
                    role, = [r for r, allowed in obj["rules"][rule]["roles"].items() if alias in allowed]
                    members.append(dict(actor=obj["actors"][alias], role=role))
                    counts[role] += 1
                groups.append(dict(name=name, rule=rule, members=members, mark=None))
                if rule == "pursuit" and all(m["role"] != "escort" for m in members):
                    continue
                if len(members) == 4 and members[0] != members[-1] and members[1] != members[-2]:
                    eligible.append(g)
            if counts["soldier"] or counts["raider"]:
                assert counts["soldier"] == counts["raider"] > 0
                pacts += 1
                eligible = [g for g in eligible if groups[g-1]["rule"] == "pact"]
            if 1 < number < last and eligible and counts.total() == width:
                candidates.append((number, eligible))
            ordered.append(dict(chapter=chapter, direction=(number-1) % ring, groups=groups))
            roles.update(counts)
            sizes.append(counts.total())
        assert len(candidates) >= quota
        for _ in range(quota):
            number, slots = candidates.pop(pick("pack", len(chosen)+1, len(candidates)))
            chosen.append((number, slots[pick("group", number, len(slots))]))
    for i, (number, group) in enumerate(sorted(chosen)):
        effect = spec["modes"]["effect"][pick("bag", i//2+1, 2) ^ (i % 2)]
        ordered[number-1]["groups"][group-1]["mark"] = effect
        marks.append([number, group, effect])
    total = roles.total()
    assert sizes == [min(width, total-i) for i in range(0, total, width)]
    leave = roles["escort"] + roles["soldier"]
    summary = dict(pack_count=last, pack_sizes=sizes, group_count=sum(len(p["groups"]) for p in ordered),
                   planned_primaries=total, minimum_target_deaths=total-leave, max_withdrawals=leave,
                   pacts=pacts, marked_groups=len(marks), marked_primaries=len(marks)*spec["members_per_group"],
                   route_sha256=revision, resolved_sha256=fingerprint(ordered))
    if "plan" in row:
        same(row["plan"], dict(summary, role_counts=dict(roles), fixture_draw=marks), "objective plan")
    return dict(plan=summary, seed=spec["fixture_seed"], mode="effect", revision=spec["revision"],
                roster=fingerprint(ordered), marks=marks, title=row["title"], preview=row["preview"]), ordered


def layouts(tier, mods, setup):
    """Apply tier quotas and nominal spacing, then derive the risk for each tuple."""
    axes = []
    for slot, field in zip(mods["selection"]["order"], mods["selection"]["sort_by"], strict=True):
        options = [(m["id"], v) for m in mods["modifiers"] if m["slot"] == slot
                   for v in m["values_by_tier"][tier["tier"]-1]]
        assert tier[slot + "es"] == int(bool(options))
        axes.append(options or [(None, setup[field])])
    limits, risk = mods["limits"], mods["risk"]["higher_if_any"]
    legal = []
    for (prefix, r), (suffix, s) in product(*axes):
        if [prefix, suffix] in mods["selection"]["excluded_pairs"]:
            continue
        if not (limits["radius_m"][0] <= r <= limits["radius_m"][1]
                and limits["spread_m"][0] <= s <= limits["spread_m"][1]
                and r-s >= limits["min_radius_minus_spread_m"] and r+s <= limits["max_radius_plus_spread_m"]
                and 2*s*sin(pi/setup["wave_size"]) >= limits["min_member_chord_m"]
                and 2*r*sin(pi/setup["ring"])-2*s+1e-10 >= limits["min_adjacent_circle_gap_m"]):
            continue
        high = r <= risk["radius_at_most_m"] or r+s >= risk["outer_reach_at_least_m"]
        legal.append(dict(prefix=prefix, suffix=suffix, radius_m=r, spread_m=s,
                          risk="higher" if high else mods["risk"]["default"]))
    assert len(legal) == len({(c["radius_m"], c["spread_m"]) for c in legal})
    return sorted(legal, key=lambda c: (c["radius_m"], c["spread_m"]))


def quote(rewards, tier, trial, edition, site):
    offer = index(rewards["ordinary_cards"], "site")[site]
    for field in ("tier", "objective", "risk"):
        same(offer[field], trial[field], field)
    family = offer[edition]
    page = rewards["families"][family]
    assert page["review"] == edition
    names = page["items"] * (3 if edition == "material" else 1)
    same(page["counts"], [1, 2, 3] if edition == "material" else [1, 1, 1], "counts")
    band, risk = tier["reward_band"], trial["risk"]
    row, = [o for o in rewards["weights_pct"]
            if (o["tier"], o["band"], o["risk"]) == (trial["tier"], band, risk)]
    odds = row[trial["objective"]]
    assert len(odds) == 3 and all(integer(p, 1) for p in odds) and sum(odds) == 100
    outcomes = [[name, n, p] for name, n, p in zip(names, page["counts"], odds, strict=True)]
    return dict(edition=edition, family=family, band=band, risk=risk, mode=rewards["delivery_mode"],
                outcomes=outcomes)


def outcome(offer, ticket):
    assert integer(ticket) and ticket < 100
    for name, count, pct in offer["outcomes"]:
        if ticket < pct:
            return name, count
        ticket -= pct
    raise AssertionError("incomplete distribution")


def contract(atlas, data):
    obj, tiers, mods, tiles, rewards, progression = (data[name] for name in INPUTS)
    same([d["schema_version"] for d in (obj, tiers, mods, tiles, rewards, progression)],
         [4, 3, 3, 3, 4, 2], "input versions")
    assert all(d["status"] == "hold_for_live_verification" for d in (obj, tiers, mods, rewards))
    assert tiles["status"] == "pending_playtest" and tiles["game_patch"] == "2.06.1"
    assert progression["status"] == "offline_hypotheses_only"
    assert progression["skills_tabs"] == ["Kliff", "Damiane", "Oongka", "Constellation"]
    assert progression["points_after_seals"] == [1, 2, 3, 5, 7, 10]
    assert progression["measured_active_s"] is progression["measured_engaged"] is None
    assert progression["targets"] == {"active_s": 300, "engaged": [100, 300]}
    shared, trial = tiers["shared"], tiles["admission"]
    for section in (obj["admission"], obj["elite_draw"], shared, trial, rewards, progression):
        assert section["live_allowlist"] == []
    for section in (obj["admission"], shared, trial):
        same([section["minimum_active_s"], section["preferred_faced"]], [300, [100, 300]], "targets")
    for field in ("setup", "contacts", "terminal"):
        same(shared[field], obj["shared"][field], field)
    check_pacing(atlas["pacing_target"], shared["setup"])
    assert tiles["survey"]["live_entry_approved"] is False
    assert trial["actual_faced"] is trial["actual_active_s"] is None
    assert shared["contacts"]["actual_active_s"] is shared["contacts"]["actual_faced"] is None
    assert rewards["field"] == tiles["field"] == shared["field"] == obj["example_field"] == atlas["field"]
    assert rewards["delivery_mode"] is None and rewards["earning_trial"]["status"] == "unapproved"
    assert trial["storage"] == shared["storage"] == rewards["progression_storage"] == "external_profile_only"
    assert rewards["revision"] == trial["reward_revision"] == "overlap.1"
    assert rewards["tier_schema_version"] == trial["tier_schema_version"] == 3
    assert rewards["objective_schema_version"] == trial["objective_schema_version"] == shared["objective_schema_version"] == 4
    assert trial["reward_schema_version"] == 4
    terminal = shared["terminal"]
    assert terminal["kind"] == rewards["scope"] == "ordinary"
    assert terminal["clear"] == rewards["trigger"] == "last_objective_and_confirmed_departures"
    assert terminal["settlement_identity"] == rewards["settlement_identity"] == ["kind", "run"]
    assert terminal["boss_count"] == terminal["boss_requests"] == rewards["boss_requests"] == 0
    assert terminal["max_delivery_intents_per_clear"] == rewards["requests_per_run"] == 1
    assert rewards["requests_per_encounter"] == 0
    same(atlas["route"], dict(kind="ordinary", scope="historical_comparison_only",
         objective_schema_version=4, tier_schema_version=3, tileset_schema_version=3,
         reward_schema_version=4, reward_revision="overlap.1", progression_schema_version=2,
         terminal=terminal["clear"], settlement_identity=terminal["settlement_identity"],
         chapters=obj["chapters"], minimum_active_s=300, preferred_faced=[100, 300],
         final_boss_count=0), "route")
    same([t["entry_tickets"] for t in tiers["tiers"]], atlas["admission"]["new_run_cost_by_tier"], "tickets")


def trials(atlas, data):
    contract(atlas, data)
    obj, tiers, mods, tiles, rewards, progression = (data[name] for name in INPUTS)
    sites = index(tiles["sites"])
    nodes = graph(atlas, sites)
    tier_rows = index(tiers["tiers"], "tier")
    specs = {(r["id"], r["variant"]): r for r in tiers["routes"]}
    routes, rosters = {}, {}
    for row in obj["objectives"] + obj["alternates"]["routes"]:
        key = row["id"], row["variant"]
        assert key not in routes
        routes[key], rosters[key] = resolve(obj, row)
        same(specs[key], dict(id=key[0], variant=key[1], **routes[key]["plan"]), "tier plan")
    assert len(routes) == len(tiers["routes"]) == 6
    cards = {}
    setup = obj["shared"]["setup"]
    for site, node in nodes.items():
        record = sites[site]
        trial, landing = record["trial"], record["landing"]
        assert landing["confirmed_transform"] is None and landing["first_arrival"] == "hold"
        assert record["anchor"]["sources"] and record["hold"].strip()
        assert trial["objective"] == node["objective"]
        assert [s["variant"] for s in trial["schedules"]] == node["variants"]
        tier = tier_rows[node["tier"]]
        legal = [c for c in layouts(tier, mods, setup) if c["risk"] == trial["risk"]]
        same(trial["radius_spread_m"], [[c["radius_m"], c["spread_m"]] for c in legal], "site layouts")
        assert legal and set(node["editions"]) == {"material", "socket"}
        for schedule in trial["schedules"]:
            variant = schedule["variant"]
            assert schedule["site_approval"] == "hold" and schedule["reward_proof"] == dict(material=None, socket=None)
            route = routes[node["objective"], variant]
            for edition, family in node["editions"].items():
                offer = quote(rewards, tier, trial, edition, site)
                assert family == offer["family"]
                assert Counter(outcome(offer, i) for i in range(100)) == Counter(
                    {(name, count): pct for name, count, pct in offer["outcomes"]})
                for draw, layout in enumerate(legal):
                    key = site, variant, edition, draw
                    assert key not in cards
                    cards[key] = dict(site=site, name=record["name"], region=node["region"],
                        site_revision=fingerprint(record), variant=variant, graph=atlas["graph_revision"],
                        tier=node["tier"], objective=node["objective"], route=route, quote=offer,
                        terminal=obj["shared"]["terminal"], setup=setup, layout_order=legal,
                        layout=dict(layout, ticket=draw), cost=tier["entry_tickets"],
                        test_limit_s=tier["test_limit_s"], reward_revision=rewards["revision"],
                        comparison_scope=atlas["route"]["scope"], build_revision=fingerprint(progression["builds"]))
    assert [len({k[:n] for k in cards}) for n in (2, 3, 4)] == [14, 28, 48]
    single = [v["route"]["plan"] for k, v in cards.items() if k[2] == "material"]
    assert len(single) == 24 and sum(p["pack_count"] for p in single) == 282
    assert sum(p["planned_primaries"] for p in single) == 6588
    assert sum(bool(c["route"]["plan"]["max_withdrawals"]) for c in cards.values()) == 24
    assert sum(c["quote"]["family"] == "component" for c in cards.values()) == 12
    print("6 routes / 14 schedules / 28 editions / 24 layout schedules / 48 layout-editions. Live pool empty.")
    return cards, rosters


def load():
    atlas = read("atlas")
    data = {name: read(name) for name in INPUTS}
    cards, rosters = trials(atlas, data)
    return atlas, data, cards, rosters


def fixture(card, content):
    """Hypothetical comparison, including a base topology test with the story check isolated."""
    offer = card["quote"]
    scope = f"fixture/{content}/{card['site']}/{card['variant']}/{card['layout']['ticket']}"
    edition = f"{scope}/{offer['edition']}"
    return dict(
        card=card, build="fixture-2.06.1", content=content, field="RoguelikeField",
        transform=scope + "/settled", phase=scope + "/phase", sources=content + "/names",
        boundary=scope + "/boundary", time_limit_s=None, site_proof=scope + "/site",
        reward_proof=edition + "/reward", safety=scope + "/roster", turnover=scope + "/capacity",
        access=edition + "/access", delivery=edition + "/single-mode-test",
        equipment=edition + "/equipment" if offer["edition"] == "socket" else None,
        outcomes=[edition + f"/outcome-{i}" for i in range(3)],
        story="isolated-fixture", withdrawal=True, safe_point=scope + "/nearby", aid=1,
        effect_support=scope + "/effects", reveal=scope + "/cue", cleanup=scope + "/return",
        crime=scope + "/props", replacement=scope + "/ownership", timing_review=scope + "/review",
        investment=0, price_revision="test-1", build_options="fixture-specialisation")


def preview(current):
    """Create a test card only. There is no runtime authorization path."""
    card = current["card"]
    assert current["story"] == "isolated-fixture"
    assert card["comparison_scope"] == "historical_comparison_only"
    for gate_name in ("safe_point", "site_proof", "effect_support", "reveal", "cleanup", "safety",
                      "turnover", "reward_proof", "access", "delivery", "transform", "sources",
                      "boundary", "crime", "replacement", "timing_review"):
        assert current[gate_name], gate_name
    assert integer(current["aid"]) and integer(current["investment"])
    assert card["terminal"]["boss_requests"] == 0 and card["terminal"]["kind"] == "ordinary"
    if card["route"]["plan"]["max_withdrawals"]:
        assert current["withdrawal"]
    if card["quote"]["edition"] == "socket":
        assert current["equipment"]
    assert len(current["outcomes"]) == 3 and all(current["outcomes"])
    draw = card["layout"]["ticket"]
    assert integer(draw) and dict(card["layout_order"][draw], ticket=draw) == card["layout"]
    return dict(card, content=current["content"], build=current["build"],
                aid=current["aid"], investment=current["investment"], build_options=current["build_options"],
                time_limit_s=current["time_limit_s"], comparison=fingerprint(current))


def validate(saved, current):
    assert saved.get("comparison")
    same(saved, preview(current), "preview")


def launch_check(saved, on_load, on_enter):
    validate(saved, on_load)
    validate(saved, on_enter)


def check_changes(cards, content):
    count = 0
    for key, card in cards.items():
        current = fixture(card, content)
        saved = parse(canonical(preview(current)))
        launch_check(saved, current, current)
        original = fingerprint(saved)
        reject(validate, dict(saved, comparison=None), current)
        other = "socket" if key[2] == "material" else "material"
        reject(validate, saved, fixture(cards[key[0], key[1], other, key[3]], content))
        alternate, = [c for (s, v, e, i), c in cards.items()
                      if s == key[0] and v != key[1] and e == key[2] and i == key[3]]
        reject(validate, saved, fixture(alternate, content))
        changes = {
            "transform": "changed", "phase": "changed", "sources": "changed",
            "content": "dlc_01" if content == "base" else "base",
            "build": "changed", "site_proof": None, "reward_proof": None, "story": False,
            "safe_point": None, "turnover": None, "safety": None, "access": None,
            "boundary": None, "crime": None, "replacement": None, "timing_review": None,
            "delivery": None, "time_limit_s": 900, "card.setup.wave_size": 40, "card.setup.next_wave_at": 20,
            "card.terminal.boss_requests": 1, "card.tier": 0, "card.graph": "unknown",
            "effect_support": None, "reveal": None, "cleanup": None, "aid": 0, "investment": 4,
            "price_revision": "stale", "build_options": "changed", "card.route.seed": 18,
            "card.route.mode": "formation", "card.route.marks": [], "card.route.revision": "stale",
            "card.route.roster": "changed", "card.route.plan.route_sha256": "changed",
            "card.route.plan.resolved_sha256": "changed", "card.route.plan.pack_sizes.0": 23,
            "card.quote.risk": "changed", "card.variant": "changed", "card.reward_revision": "stale",
            "card.quote.mode": "ground", "card.quote.outcomes.0.1": 99,
            "card.quote.outcomes.0.2": 0, "card.quote.outcomes.2.0": "changed",
            "card.layout.radius_m": 11, "card.layout.prefix": "changed", "card.cost": 2,
            f"card.layout_order.{key[3]}.spread_m": 3,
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
            reject(launch_check, saved, changed, current)
            reject(launch_check, saved, current, changed)
            count += 1
        assert fingerprint(saved) == original
    print(content, len(cards), "synthetic round trips and", count, "mutations at both checks")


def observation(trial, cards, rosters, builds):
    """Accept the tilesets v3 footage annotation without granting eligibility."""
    assert set(trial) == {"site", "tier", "risk", "radius_m", "spread_m", "edition", "observation"}
    item = trial["observation"]
    assert set(item) == {"run", "build", "footage", "route_sha256", "resolved_sha256",
                         "active_ms", "elapsed_ms", "exchanges"}
    assert all(isinstance(item[k], str) and item[k].strip() for k in ("run", "footage"))
    assert item["build"] in builds
    card, = [c for (s, _, e, _), c in cards.items() if s == trial["site"] and e == trial["edition"]
             and all(c["layout"][k] == trial[k] for k in ("radius_m", "spread_m", "risk"))
             and all(c["route"]["plan"][k] == item[k] for k in ("route_sha256", "resolved_sha256"))]
    same(card["tier"], trial["tier"], "tier")
    packs = rosters[card["objective"], card["variant"]]
    assert integer(item["elapsed_ms"], 1) and type(item["active_ms"]) is type(item["exchanges"]) is list
    end = total = 0
    for start, stop in item["active_ms"]:
        assert integer(start) and integer(stop) and end <= start < stop <= item["elapsed_ms"]
        end, total = stop, total + stop-start
    seen = set()
    for t, p, g, slot, generation in item["exchanges"]:
        assert integer(t) and any(a <= t < b for a, b in item["active_ms"])
        assert all(integer(i, 1) for i in (p, g, slot, generation))
        assert slot <= len(packs[p-1]["groups"][g-1]["members"]) and (p, g, slot) not in seen
        seen.add((p, g, slot))
    return dict(run=item["run"], active_ms=total, distinct_exchanges=len(seen), status="requires_footage_review")


def checks(atlas, data, cards, rosters):
    chart = ElementTree.parse(DESIGN / "atlas-map.svg")
    stars = sorted(x.attrib["data-site"] for x in chart.iter() if "data-site" in x.attrib)
    links = sorted((x.attrib["data-from"], x.attrib["data-to"]) for x in chart.iter() if "data-from" in x.attrib)
    assert stars == sorted(n["site"] for n in atlas["nodes"])
    assert links == sorted((src, n["site"]) for n in atlas["nodes"] for src in n["after_any"])
    signals = atlas["access"]
    names = [signals["quest"], *signals["knowledge"]]
    for facts in product((True, False, None), repeat=3):
        evidence = dict(zip(names, facts), build="2.06.1", quest_source=signals["quest_source"])
        assert post_umbra(signals, "dlc_01", evidence) == all(facts)
        assert not post_umbra(signals, "base", evidence)
        assert not post_umbra(signals, "dlc_01", dict(evidence, build="unknown"))
        assert not post_umbra(signals, "dlc_01", dict(evidence, quest_source=None))
    for raw in (b'{"x":1,"x":1}', b'{"x":1e500}', b'{"x":NaN}', b'{', b'\xff', b'"\\ud800"'):
        reject(parse, raw)
    for vector in parse((HERE / "fixtures/pr45/digests.json").read_bytes())["vectors"]:
        assert canonical(vector["value"]).hex() == vector["utf8_hex"]
        assert fingerprint(vector["value"]) == vector["sha256"]
    sites = index(data["tilesets"]["sites"])
    for pos, field, value in [(0, "site", "stonemire"), (0, "region", "unknown"),
                              (1, "after_any", ["icemoor"]), (2, "after_any", []),
                              (4, "after_any", ["missing"]), (6, "tier", 4)]:
        broken = deepcopy(atlas)
        broken["nodes"][pos][field] = value
        reject(graph, broken, sites)
    reject(graph, dict(atlas, live_approvals=["stone_altar"]), sites)
    for content in ("base", "dlc_01"):
        check_changes(cards, content)
    plan = cards["stone_altar", "normal", "material", 0]["route"]["plan"]
    note = dict(run="synthetic", build="Guard", footage="synthetic", elapsed_ms=100,
                route_sha256=plan["route_sha256"], resolved_sha256=plan["resolved_sha256"],
                active_ms=[[5, 15], [50, 70]], exchanges=[[8, 1, 1, 1, 1]])
    sample = dict(site="stone_altar", tier=1, risk="standard", radius_m=14, spread_m=6,
                  edition="material", observation=note)
    args = cards, rosters, data["progression"]["builds"]
    assert observation(sample, *args)["active_ms"] == 30
    for changes in (dict(footage=""), dict(build="other"), dict(active_ms=[[5, 15], [14, 30]]),
                    dict(resolved_sha256="stale"), dict(exchanges=[[15, 1, 1, 1, 1]]),
                    dict(exchanges=[[8, 1, 1, 1, 1], [9, 1, 1, 1, 2]]), dict(exchanges=[[7, 1, 1, 5, 1]])):
        reject(observation, dict(sample, observation=dict(note, **changes)), *args)
    reject(observation, dict(sample, radius_m=16), *args)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--observations", type=Path)
    options = parser.parse_args()
    atlas, data, cards, rosters = load()
    checks(atlas, data, cards, rosters)
    if options.observations:
        print(observation(parse(options.observations.read_bytes()), cards, rosters, data["progression"]["builds"]))
