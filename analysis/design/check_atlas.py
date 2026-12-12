"""Read-only Atlas v5 trials. No real offer can open from these drafts."""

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
# Canonical JSON, independent of the source checkout. The two excerpts omit
# derived plans or unrelated build simulations. Supplied files must be complete.
REVIEWED = {
    "objectives": "b11d3f75b34230f5455a51f0c739f1f21b963a151fced726becfd21682e25800",
    "tiers": "1f2ecd36b84a8b1d58b8f24987e05fd4b0386506867eeb07a0171ff8b6408d0d",
    "modifiers": "d1cd02ecbb0aad8e5e413c37bcaa8464786ff9b3ad95c2ab948ee18901617311",
    "tilesets": "6ac72562774ff54fa6f9239291462060da5d20fd5a579b61b7900dc822cb44a8",
    "rewards": "cffc38c6f4bcf171d66eff7d39125d93c74a8d81c6f005d759eb15c26448dfb2",
    "progression": "d6d871511a089d3474776c6cd71ef5833df1b34dd48310f87dbbf67f7fcae609",
}
EXCERPTS = {
    "objectives": "1c2391e5dab6eed61bb200006aab829e531f68a8297415fe57509535ece4ac46",
    "progression": "387e74d021ff77821cc5a4f63a084e37c093daa18ca9a13ab3e39eb07483816d",
}


def unique(pairs):
    result = dict(pairs)
    assert len(result) == len(pairs), "duplicate JSON key"
    return result


def integer(n, low=0):
    return type(n) is int and low <= n < 2**53


def canonical(value):
    """CPython 3.14 JSON comparison bytes, also used by the v5 route draw."""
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


def read(name, root=DESIGN / "data", *, strict=False):
    path = root / (name + ".json")
    if name == "atlas":
        return parse(path.read_bytes())
    assert name in INPUTS
    # Only absence is a fixture case. A bad file, directory or dangling link is fatal.
    try:
        path.lstat()
    except FileNotFoundError:
        if strict:
            raise
        path = FIXTURES / path.name
        source, expected = "fixture", EXCERPTS.get(name, REVIEWED[name])
    else:
        source, expected = "checkout", REVIEWED[name]
    print(f"{source}: {name}")
    data = parse(path.read_bytes())
    same(fingerprint(data), expected, name)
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
    same([data["schema_version"], data["graph_revision"]], [5, "alpha-5"], "atlas")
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
    assert list(nodes) == ["stone_altar", "stonemire", "sunrise", "abyss_0089",
                           "icemoor", "red_mountain", "abyss_0009"]
    assert nodes.keys() == sites.keys()
    assert [n["tier"] for n in nodes.values()] == [1, 1, 2, 2, 3, 4, 5]
    for site, node in nodes.items():
        assert set(node) == {"site", "region", "tier", "after_any", "objective", "variants", "editions",
                             "risk", "radius_spread_m"}
        tier = node["tier"]
        assert integer(tier, 1) and sites[site]["trial"]["tier"] == tier
        assert node["region"] == sites[site]["region"]
        for field in ("risk", "radius_spread_m"):
            same(node[field], sites[site]["trial"][field], field)
        assert node["after_any"] == [s for s in nodes if nodes[s]["tier"] == tier - 1]
    return nodes


def gate(setup, count, earlier_alive, room, elapsed_ms, fps, pending=0, *, bound=True, recovering=False):
    """Count unconfirmed departures and queued replacements across earlier packs."""
    occupied = sum(earlier_alive) + pending
    return (bound and not recovering and count == setup["wave_size"]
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
    same(target, dict(status="hold_pending_live_tests", total=320, stress_total=400,
         wave_size=40, next_wave_at=20, ring=6, radius_m=16, spread_m=10, interval_ms=150,
         wave_gap_ms=2000, min_fps=15, track_reserve=16, tracks_per_primary=2), "owner target")
    settings = {k: v for k, v in target.items() if k not in ("total", "stress_total", "status")}
    same(setup, dict(settings, layout="player_relative_ring", track_max=1024,
                     ordinary_test_boss=0, run_limit_s=None), "density")
    size = setup["wave_size"]
    span = (size - 1) * setup["interval_ms"]
    assert span == 5850 and size + setup["next_wave_at"] == 60
    for total, packs in ((target["total"], 8), (target["stress_total"], 10)):
        assert total == size * packs
        last_request = span
        for pack in range(2, packs+1):  # Include the final pack at the same threshold.
            earlier = [20] if pack == 2 else [1] + [0]*(pack-3) + [19]
            first = last_request + setup["wave_gap_ms"]
            room = setup["track_max"] - (pack-1)*size*setup["tracks_per_primary"]
            assert gate(setup, size, earlier, room, first-last_request, 15)
            assert not gate(setup, size, earlier, room, first-last_request-1, 15)
            assert not gate(setup, size, earlier, room, first-last_request, 15, pending=1)
            last_request = first + span
    assert gate(setup, 40, [20], 96, 2000, 0)
    assert gate(setup, 40, [], 96, 2000, 14)
    assert not gate(setup, 40, [20], 95, 2000, 15)
    assert not gate(setup, 40, [1], 96, 2000, 14)
    assert not gate(setup, 39, [], 96, 2000, 15)
    assert not gate(setup, 40, [], 96, 2000, 15, bound=False)
    assert not gate(setup, 40, [], 96, 2000, 15, recovering=True)
    assert gate(target, 40, [9, 10], 96, 2000, 15, pending=1)
    assert not gate(target, 40, [10, 10], 96, 2000, 15, pending=1)
    assert not gate(target, 40, [], 96, 2000, 14, pending=1)
    assert position(target, 1, 1) == position(target, 7, 1)
    assert round(dist(position(target, 1, 10), position(target, 2, 32)), 3) == 0.457
    print("8 x 40, separate stress 10 x 40, peak budget 60. Placement and entry HELD.")


def resolve(obj, row):
    """Rebuild both v5 hashes from ordered named groups and the seed-17 draw."""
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
        assert len(packs) == 2
        for names in packs:
            assert len(names) == 10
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
                assert len(members) == 4
                if any(m["role"] == "escort" for m in members):
                    assert sum(m["role"] == "leader" for m in members) == 1
                if rule == "pursuit" and all(m["role"] != "escort" for m in members):
                    continue
                if len(members) == 4 and members[0] != members[-1] and members[1] != members[-2]:
                    eligible.append(g)
            if counts["soldier"] or counts["raider"]:
                assert counts["soldier"] == counts["raider"] > 0
                pacts += 1
                eligible = [g for g in eligible if groups[g-1]["rule"] == "pact"]
            if number not in spec["excluded_packs"] and eligible and counts.total() == width:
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
    assert sizes == [40]*8 and total == 320
    assert len(marks) == 6 and marks[-1][0] == 8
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
    limits = mods["limits"]
    legal = []
    for (prefix, r), (suffix, s) in product(*axes):
        if [prefix, suffix] in mods["selection"]["excluded_pairs"]:
            continue
        if not (limits["radius_m"][0] <= r <= limits["radius_m"][1]
                and limits["spread_m"][0] <= s <= limits["spread_m"][1]
                and r-s >= limits["min_radius_minus_spread_m"] and r+s <= limits["max_radius_plus_spread_m"]
                and 2*s*sin(pi/setup["wave_size"]) >= limits["min_member_chord_m"]):
            continue
        risk, = [label for label, rows in mods["risk"].items() if [tier["tier"], r, s] in rows]
        legal.append(dict(prefix=prefix, suffix=suffix, radius_m=r, spread_m=s, risk=risk))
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


def outcome(offer, draw):
    assert integer(draw) and draw < 100
    for name, count, pct in offer["outcomes"]:
        if draw < pct:
            return name, count
        draw -= pct
    raise AssertionError("incomplete distribution")


def contract(atlas, data):
    obj, tiers, mods, tiles, rewards, progression = (data[name] for name in INPUTS)
    same([d["schema_version"] for d in (obj, tiers, mods, tiles, rewards, progression)],
         [5, 4, 4, 4, 4, 2], "input versions")
    assert all(d["status"] == "hold_for_live_verification" for d in (obj, tiers, mods, rewards))
    assert tiles["status"] == "pending_playtest" and tiles["game_patch"] == "2.06.1"
    assert progression["status"] == "offline_hypotheses_only"
    assert progression["skills_tabs"] == ["Kliff", "Damiane", "Oongka", "Constellation"]
    assert progression["points_after_seals"] == [1, 2, 3, 5, 7, 10]
    assert progression["measured_active_s"] is progression["measured_engaged"] is None
    shared, trial = tiers["shared"], tiles["admission"]
    for section in (obj["admission"], obj["elite_draw"], shared, trial, rewards, progression):
        assert section["live_allowlist"] == []
    for section in (obj["admission"], shared, trial):
        same([section["minimum_active_s"], section["contact_ceiling"]], [300, None], "targets")
    for field in ("setup", "contacts", "terminal", "guard"):
        same(shared[field], obj["shared"][field], field)
    same(shared["draw"], dict(revision="ink.3", seed=17, mode="effect"), "tier draw")
    draw = obj["elite_draw"]
    same([draw["revision"], draw["fixture_seed"], draw["excluded_packs"], draw["status"]],
         ["ink.3", 17, [1], "withheld"], "objective draw")
    assert shared["test_requires_cleanup"] and shared["stress_packs"] == 10
    assert mods["selection"]["requires_dynamic_occupancy"] and mods["selection"]["weight_per_legal_tuple"] == 1
    check_pacing(atlas["pacing_target"], shared["setup"])
    assert tiles["survey"]["live_entry_approved"] is False
    assert tiles["survey"]["floor_clearance"] == tiles["survey"]["safe_return"] == "hold"
    assert trial["actual_faced"] is trial["actual_active_s"] is None
    assert shared["contacts"]["actual_active_s"] is shared["contacts"]["actual_faced"] is None
    assert rewards["field"] == tiles["field"] == shared["field"] == obj["example_field"] == atlas["field"]
    assert rewards["delivery_mode"] is None and rewards["earning_trial"]["status"] == "unapproved"
    assert trial["storage"] == shared["storage"] == rewards["progression_storage"] == "external_profile_only"
    assert rewards["revision"] == trial["reward_revision"] == "overlap.2"
    assert rewards["tier_schema_version"] == trial["tier_schema_version"] == trial["modifier_schema_version"] == 4
    assert rewards["objective_schema_version"] == trial["objective_schema_version"] == shared["objective_schema_version"] == 5
    assert trial["reward_schema_version"] == 4
    terminal = shared["terminal"]
    assert terminal["kind"] == rewards["scope"] == "ordinary"
    assert terminal["clear"] == rewards["trigger"] == "last_objective_and_confirmed_departures"
    assert terminal["settlement_identity"] == rewards["settlement_identity"] == ["kind", "run"]
    assert terminal["boss_count"] == terminal["boss_requests"] == rewards["boss_requests"] == 0
    assert terminal["max_delivery_intents_per_clear"] == rewards["requests_per_run"] == 1
    assert rewards["requests_per_encounter"] == 0
    same(atlas["route"], dict(kind="ordinary", scope="offline_trials_only",
         objective_schema_version=5, tier_schema_version=4, modifier_schema_version=4, tileset_schema_version=4,
         reward_schema_version=4, reward_revision="overlap.2", progression_schema_version=2,
         terminal=terminal["clear"], settlement_identity=terminal["settlement_identity"],
         chapters=obj["chapters"], minimum_active_s=300, contact_ceiling=None, draw=shared["draw"],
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
    grid = {t: layouts(tier, mods, setup) for t, tier in tier_rows.items()}
    # Price each legal tuple exactly once, including tuples outside this site's risk.
    matrix = {risk: [[t, c["radius_m"], c["spread_m"]] for t in grid for c in grid[t]
                     if c["risk"] == risk] for risk in ("standard", "higher")}
    same(matrix, mods["risk"], "risk assignments")
    assert [len(grid[t]) for t in range(1, 6)] == [1, 2, 2, 3, 4]
    survey = tiles["survey"]
    margins = []
    generation = fingerprint(dict(atlas=atlas, inputs=REVIEWED))
    for site, node in nodes.items():
        record = sites[site]
        trial, landing = record["trial"], record["landing"]
        assert landing["confirmed_transform"] is None and landing["first_arrival"] == "hold"
        assert record["anchor"]["sources"] and record["hold"].strip()
        assert trial["objective"] == node["objective"]
        assert [s["variant"] for s in trial["schedules"]] == node["variants"]
        tier = tier_rows[node["tier"]]
        legal = [c for c in grid[tier["tier"]] if c["risk"] == trial["risk"]]
        same(trial["radius_spread_m"], [[c["radius_m"], c["spread_m"]] for c in legal], "site layouts")
        pairs = trial["radius_spread_m"]
        q = trial["playable_radius_estimate_m"]
        reach = max(max(map(sum, pairs)), survey["replacement_max_m"] + survey["replacement_error_probe_m"])
        assert trial["survey_radius_m"] == q + survey["request_drift_m"] + reach + survey["pursuit_m"]
        margins.extend(q-r-s-survey["opening_retreat_m"] for r, s in pairs)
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
                        generation=generation, site_revision=fingerprint(record), variant=variant, graph=atlas["graph_revision"],
                        tier=node["tier"], objective=node["objective"], route=route, quote=offer,
                        terminal=obj["shared"]["terminal"], setup=setup, guard=obj["shared"]["guard"],
                        ordered_pairs=pairs, layout_index=draw, layout=layout, cost=tier["entry_tickets"],
                        test_clock=tiers["shared"]["test_clock"], earning_trial=rewards["earning_trial"],
                        test_limit_s=tier["test_limit_s"], reward_revision=rewards["revision"],
                        comparison_scope=atlas["route"]["scope"], build_revision=fingerprint(progression["builds"]))
    assert [len({k[:n] for k in cards}) for n in (2, 3, 4)] == [14, 28, 48]
    single = [v["route"]["plan"] for k, v in cards.items() if k[2] == "material"]
    assert len(single) == 24 and sum(p["pack_count"] for p in single) == 192
    assert sum(p["planned_primaries"] for p in single) == 7680
    assert sum(p["max_withdrawals"] for p in single) == 624
    assert margins[:2] == [-2, -1]
    assert [sum(m >= drift for m in margins) for drift in range(5)] == [7, 4, 3, 1, 1]
    assert Counter(c["layout"]["risk"] for c in cards.values()) == {"standard": 32, "higher": 16}
    withdrawal = {k for k, c in cards.items() if c["route"]["plan"]["max_withdrawals"]}
    component = {k for k, c in cards.items() if c["quote"]["family"] == "component"}
    assert component < withdrawal and len(withdrawal) == 24 and len(component) == 12
    print("6 routes / 14 schedules / 28 editions / 24 layout schedules / 48 layout-editions. Live pool empty.")
    return cards, rosters


def load(*, strict=False):
    atlas = read("atlas")
    data = {name: read(name, strict=strict) for name in INPUTS}
    cards, rosters = trials(atlas, data)
    return atlas, data, cards, rosters


def fixture(card, content):
    """Hypothetical comparison, including a base topology test with the story check isolated."""
    offer = card["quote"]
    scope = f"fixture/{content}/{card['site']}/{card['variant']}/{card['layout_index']}"
    edition = f"{scope}/{offer['edition']}"
    return dict(
        card=card, build="fixture-2.06.1", content=content, field="RoguelikeField",
        transform=scope + "/settled", phase=scope + "/phase", sources=content + "/names",
        boundary=scope + "/boundary", time_limit_s=card["test_limit_s"], site_proof=scope + "/site",
        first_arrival=scope + "/control", floor=scope + "/floor", placement=scope + "/occupied",
        origin=scope + "/library", loadout=scope + "/loadout", safe_return=scope + "/return",
        reward_proof=edition + "/reward", safety=scope + "/roster", turnover=scope + "/capacity",
        access=edition + "/access", delivery=edition + "/single-mode-test",
        equipment=edition + "/equipment" if offer["edition"] == "socket" else None,
        outcomes=[edition + f"/outcome-{i}" for i in range(3)],
        story="isolated-fixture", withdrawal=True if card["route"]["plan"]["max_withdrawals"] else None,
        safe_point=scope + "/nearby", aid=1,
        effect_support=scope + "/effects", reveal=scope + "/cue", cleanup=scope + "/return",
        crime=scope + "/props", replacement=scope + "/ownership", timing_review=scope + "/review",
        investment=0, price_revision="test-1", build_options="fixture-specialisation")


def preview(current):
    """Create a test card only. There is no runtime authorization path."""
    card = current["card"]
    assert current["story"] == "isolated-fixture"
    assert card["comparison_scope"] == "offline_trials_only"
    assert current["content"] in ("base", "dlc_01") and current["field"] == "RoguelikeField"
    # Only the named synthetic proofs for this variant, pair and edition can
    # stand in for missing evidence. A truthy "hold" or raw anchor is unsafe.
    expected = fixture(card, current["content"])
    assert current.keys() == expected.keys()
    for field in expected:
        if field not in ("card", "aid", "investment"):
            same(current[field], expected[field], field)
    assert integer(current["aid"]) and integer(current["investment"])
    assert card["terminal"]["boss_requests"] == 0 and card["terminal"]["kind"] == "ordinary"
    draw, layout = card["layout_index"], card["layout"]
    assert integer(draw) and draw < len(card["ordered_pairs"])
    same([layout["radius_m"], layout["spread_m"]], card["ordered_pairs"][draw], "selected pair")
    same(layout["risk"], card["quote"]["risk"], "risk")
    assert layout["risk"] in ("standard", "higher")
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
            "first_arrival": None, "floor": None, "placement": None, "origin": None, "loadout": None,
            "safe_return": None, "field": "MainField", "card.generation": "old",
            "delivery": None, "time_limit_s": 900, "card.setup.wave_size": 24, "card.setup.next_wave_at": 2,
            "card.terminal.boss_requests": 1, "card.tier": 0, "card.graph": "unknown",
            "effect_support": None, "reveal": None, "cleanup": None, "aid": 0, "investment": 4,
            "price_revision": "stale", "build_options": "changed", "card.route.seed": 18,
            "card.route.mode": "formation", "card.route.marks": [], "card.route.revision": "ink.2",
            "card.route.roster": "changed", "card.route.plan.route_sha256": "changed",
            "card.route.plan.resolved_sha256": "changed", "card.route.plan.pack_sizes.0": 23,
            "card.quote.risk": "changed", "card.variant": "changed", "card.reward_revision": "stale",
            "card.quote.mode": "ground", "card.quote.outcomes.0.1": 99,
            "card.quote.outcomes.0.2": 0, "card.quote.outcomes.2.0": "changed",
            "card.layout.radius_m": 11, "card.layout.prefix": "changed", "card.cost": 2,
            f"card.ordered_pairs.{key[3]}.1": 3, "card.layout_index": False, "card.layout.suffix": "old",
            "card.guard.max_replacements": 47, "card.earning_trial.increments.0": 2,
            "card.test_clock": "changed", "card.site_revision": "old", "card.route.marks.0.0": 1,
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
    """Map the tilesets v4 annotation to a held pair. Never infer approval."""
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
    return dict(run=item["run"], active_ms=total, distinct_exchanges=len(seen),
                layout_index=card["layout_index"], revision=card["reward_revision"],
                family=card["quote"]["family"], status="requires_footage_review")


def check_observations(cards, rosters, builds):
    """Synthetic parser boundaries only. No recorded contacts or timing."""
    args = cards, rosters, builds
    for (site, _, edition, draw), card in cards.items():
        plan = card["route"]["plan"]
        note = dict(run="synthetic", build="Guard", footage="synthetic", elapsed_ms=100,
                    route_sha256=plan["route_sha256"], resolved_sha256=plan["resolved_sha256"],
                    active_ms=[[5, 15], [50, 70]], exchanges=[[8, 1, 1, 1, 1], [50, 8, 10, 4, 2]])
        radius, spread = card["ordered_pairs"][draw]
        sample = dict(site=site, tier=card["tier"], risk=card["layout"]["risk"], radius_m=radius,
                      spread_m=spread, edition=edition, observation=note)
        same(observation(sample, *args), dict(run="synthetic", active_ms=30, distinct_exchanges=2,
             layout_index=draw, revision="overlap.2", family=card["quote"]["family"],
             status="requires_footage_review"), "annotation join")
        for changes in (dict(footage=""), dict(build="other"), dict(active_ms=[[5, 15], [14, 30]]),
                        dict(route_sha256="stale"), dict(resolved_sha256="stale"),
                        dict(exchanges=[[15, 1, 1, 1, 1]]), dict(exchanges=[[8, 1, 1, 1, 1], [9, 1, 1, 1, 2]]),
                        dict(exchanges=[[7, 1, 1, 5, 1]]), dict(exchanges=[[7, 9, 1, 1, 1]])):
            reject(observation, dict(sample, observation=dict(note, **changes)), *args)
        for changes in (dict(radius_m=0), dict(spread_m=0), dict(risk="other"), dict(edition="unknown"),
                        dict(tier=True), dict(layout_index=draw)):
            reject(observation, dict(sample, **changes), *args)
    # The parser must not impose a 300-enemy ceiling on recorded exchanges.
    every_slot = [[8, p, g, s, 1] for p, g, s in product(range(1, 9), range(1, 11), range(1, 5))]
    full = dict(sample, observation=dict(note, exchanges=every_slot))
    assert observation(full, *args)["distinct_exchanges"] == 320
    print("48 annotation joins and 320-slot parser boundary passed. No footage supplied by the tests.")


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
    examples = parse((HERE / "fixtures/pr45/digests.json").read_bytes())
    assert examples["schema_version"] == 2
    for vector in examples["vectors"]:
        assert canonical(vector["value"]).hex() == vector["utf8_hex"]
        assert fingerprint(vector["value"]) == vector["sha256"]
    example = examples["selection"]
    saved = preview(fixture(cards[tuple(example["key"])], example["content"]))
    same([saved["generation"], saved["comparison"], fingerprint(saved)],
         [example["generation"], example["comparison"], example["accepted"]], "Sunrise digest vector")
    sites = index(data["tilesets"]["sites"])
    for pos, field, value in [(0, "site", "stonemire"), (0, "region", "unknown"),
                              (1, "after_any", ["icemoor"]), (2, "after_any", []),
                              (4, "after_any", ["missing"]), (6, "tier", 4), (5, "risk", "standard"),
                              (2, "radius_spread_m", [[18, 10], [15, 10]]), (6, "radius_spread_m", [[18, 11]])]:
        broken = deepcopy(atlas)
        broken["nodes"][pos][field] = value
        reject(graph, broken, sites)
    reject(graph, dict(atlas, live_approvals=["stone_altar"]), sites)
    for content in ("base", "dlc_01"):
        check_changes(cards, content)
    for card in cards.values():
        current = fixture(card, "base")
        record = sites[card["site"]]
        for changes in (dict(transform=record["anchor"]), dict(transform=record["landing"]["probe_xz_offset_m"]),
                        dict(first_arrival="hold"), dict(floor="hold"), dict(safe_return="hold"),
                        dict(site_proof="hold"), dict(reward_proof=None)):
            reject(preview, dict(current, **changes))
    check_observations(cards, rosters, data["progression"]["builds"])


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--observations", type=Path)
    parser.add_argument("--require-checkout", action="store_true", help="require all six full upstream files")
    options = parser.parse_args()
    atlas, data, cards, rosters = load(strict=options.require_checkout)
    checks(atlas, data, cards, rosters)
    if options.observations:
        print(observation(parse(options.observations.read_bytes()), cards, rosters, data["progression"]["builds"]))
