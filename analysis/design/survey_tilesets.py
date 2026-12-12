"""Offline Starpath survey. No Git history, network, archives or runtime needed."""
import argparse
import json
import math
from collections import Counter
from copy import deepcopy
from hashlib import sha256
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parents[1] / "design/data"
FIXTURES = HERE / "fixtures/pr34"
UPSTREAM = ("objectives", "tiers", "modifiers", "rewards", "progression")
ORDER = ("stone_altar", "stonemire", "sunrise", "icemoor", "red_mountain", "abyss_0089", "abyss_0009")
ALTERNATE = {"purge": "crossroads", "hunt": "dispatch", "twisted_chronicle": "broken_ranks"}
DEPENDENT = {"stonemire", "sunrise", "red_mountain", "abyss_0089"}
EDITIONS = ("material", "socket")
NAMES = ("Stone Altar", "Stonemire", "Sunrise", "Icemoor", "Red Mountain", "Abyss 0089", "Abyss 0009")
COMPONENT = "Item_gimmick_attach_mechanical_powerplant_0001"


REVIEWED = {
    "objectives": "b11d3f75b34230f5455a51f0c739f1f21b963a151fced726becfd21682e25800",
    "tiers": "1f2ecd36b84a8b1d58b8f24987e05fd4b0386506867eeb07a0171ff8b6408d0d",
    "modifiers": "d1cd02ecbb0aad8e5e413c37bcaa8464786ff9b3ad95c2ab948ee18901617311",
    "rewards": "cffc38c6f4bcf171d66eff7d39125d93c74a8d81c6f005d759eb15c26448dfb2",
    "progression": "d6d871511a089d3474776c6cd71ef5833df1b34dd48310f87dbbf67f7fcae609",
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def unique(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs), "duplicate JSON key")
    return obj


def canonical(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, allow_nan=False, separators=(",", ":"))


def digest(obj):
    return sha256(canonical(obj).encode()).hexdigest()


def same(actual, expected, label):
    require(canonical(actual) == canonical(expected), f"unexpected {label}")


def read(path):
    value = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique)
    canonical(value)  # Reject non-finite values, including overflowing exponents.
    return value


def inputs(directory, *, strict=False):
    data = {"tilesets": read(DATA / "tilesets.json")}
    actual = set()
    for name in UPSTREAM:
        path = directory / (name + ".json")
        try:
            path.lstat()
        except FileNotFoundError:
            if strict:
                raise
            path = FIXTURES / path.name
        else:
            actual.add(name)
        print("CHECKOUT" if name in actual else "FIXTURE pr34", path.name)
        data[name] = read(path)
    return data, actual


def check_contract(data, actual):
    draft, obj, tiers = (data[k] for k in ("tilesets", "objectives", "tiers"))
    same({k: v for k, v in draft.items() if k != "sites"}, dict(
        schema_version=4, status="pending_playtest", game_patch="2.06.1", field="RoguelikeField",
        coordinates=dict(world="rootlevel", axes="XYZ", up="Y", decimals=3),
        survey=dict(layout="player_relative_ring", request_drift_m=4, pursuit_m=4, replacement_max_m=20,
                    replacement_error_probe_m=2, opening_retreat_m=4, floor_clearance="hold",
                    safe_return="hold", live_entry_approved=False),
        admission=dict(minimum_active_s=300, contact_ceiling=None, live_allowlist=[],
                       objective_schema_version=5, tier_schema_version=4, modifier_schema_version=4,
                       reward_schema_version=4,
                       reward_revision="overlap.2", storage="external_profile_only",
                       actual_active_s=None, actual_faced=None)), "site contract")
    setup = obj["shared"]["setup"]
    same(setup, dict(layout="player_relative_ring", wave_size=40, next_wave_at=20, ring=6, radius_m=16,
                     spread_m=10, interval_ms=150, wave_gap_ms=2000, min_fps=15, track_max=1024,
                     track_reserve=16, tracks_per_primary=2, ordinary_test_boss=0, run_limit_s=None),
         "ordinary setup")
    same([obj["schema_version"], tiers["schema_version"], data["modifiers"]["schema_version"]], [5, 4, 4],
         "schema versions")
    for name in ("objectives", "tiers", "modifiers", "rewards"):
        require(data[name]["status"] == "hold_for_live_verification", f"{name} status")
    shared = dict(field=draft["field"], objective_schema_version=5, minimum_active_s=300, contact_ceiling=None,
                  draw=dict(revision="ink.3", mode="effect", seed=17), test_requires_cleanup=True,
                  combat_limit_s=900, density_limit_s=1800, stress_packs=10,
                  storage="external_profile_only", test_clock="elapsed_since_run_start", live_allowlist=[],
                  all_actors=dict(hp_stat="Hp", max_hp_add=0, refill_current=False,
                                  multipliers=dict(hp=1, damage=1, defence=1, speed=1)))
    same(obj["shared"]["contacts"], dict(source="timecoded_footage_only", count_once="first_live_exchange_with_bound_primary",
         actual_faced=None, actual_active_s=None), "footage")
    same([obj["admission"][k] for k in ("minimum_active_s", "contact_ceiling", "live_allowlist")],
         [300, None, []], "objective admission")
    same(obj["elite_draw"]["excluded_packs"], [1], "draw exclusions")
    same(obj["elite_draw"]["fixture_seed"], shared["draw"]["seed"], "seed")
    same(obj["elite_draw"]["revision"], shared["draw"]["revision"], "draw revision")
    same(obj["elite_draw"]["live_allowlist"], [], "effect approval")
    same(obj["shared"]["terminal"]["boss_requests"], 0, "ordinary terminal")
    if "tiers" in actual:
        shared.update({k: obj["shared"][k] for k in ("setup", "contacts", "terminal", "guard")})
    same(tiers["shared"], shared, "tier settings")
    same([[row[k] for k in ("tier", "prefixes", "suffixes", "reward_band", "entry_tickets", "test_limit_s")]
          for row in tiers["tiers"]], [[1, 0, 0, "I", 0, 1200], [2, 1, 0, "II", 1, 1500],
                                      [3, 0, 1, "III", 1, 1500], [4, 1, 1, "IV", 1, 1800],
                                      [5, 1, 1, "V", 1, 1800]], "tier bands")
    mods = data["modifiers"]
    same(mods["selection"], dict(scope="whole_schedule_before_entry", order=["prefix", "suffix"],
         sort_by=["radius_m", "spread_m"], weight_per_legal_tuple=1, excluded_pairs=[["unfurled", "tight_binding"]],
         on_empty="withhold_chronicle", on_stale="withhold_chronicle", requires_dynamic_occupancy=True), "selection")
    same(mods["limits"], dict(radius_m=[13, 19], spread_m=[9, 12], min_radius_minus_spread_m=4,
         max_radius_plus_spread_m=30, min_member_chord_m=1.4), "spacing")
    same([[m["id"], m["slot"], m["set"]] for m in mods["modifiers"]],
         [["folded", "prefix", "radius_m"], ["unfurled", "prefix", "radius_m"],
          ["tight_binding", "suffix", "spread_m"], ["loose_leaves", "suffix", "spread_m"]], "affixes")
    rewards = data["rewards"]
    fields = dict(schema_version=4, revision="overlap.2", objective_schema_version=5, tier_schema_version=4,
                  field=draft["field"], delivery_mode=None, progression_storage="external_profile_only",
                  live_allowlist=[], scope="ordinary", trigger="last_objective_and_confirmed_departures",
                  settlement_identity=["kind", "run"], boss_requests=0, requests_per_run=1, requests_per_encounter=0)
    same({k: rewards[k] for k in fields}, fields, "reward contract")
    same(rewards["earning_trial"]["status"], "unapproved", "earning trial")
    same(rewards["earning_trial"]["predicate"], "sweep_group_or_hunt_group_or_pack_pact", "earning unit")
    same(rewards["outcome_order"], ["regular", "double", "rare"], "reward order")
    same([rewards[k] for k in ("elite_bonus", "withdrawal_penalty")], [False, False], "bonuses")
    for key, name in (("component", COMPONENT), ("scale", "Item_gimmick_snake_boss_scales_01")):
        same(rewards["families"][key], dict(review="material", items=[name], counts=[1, 2, 3]), key)
    for key, stat in (("destruction", "DDD"), ("insight", "CriticalRate")):
        items = [f"Item_Stat_AbyssGear_{stat}_LV{n}" for n in (1, 2, 3)]
        same(rewards["families"][key], dict(review="socket", items=items, counts=[1, 1, 1]), key)
    growth = data["progression"]
    comparison = dict(schema_version=2, status="offline_hypotheses_only", live_allowlist=[],
                      targets=dict(active_s=300, engaged=[100, 300]), measured_active_s=None, measured_engaged=None,
                      skills_tabs=["Kliff", "Damiane", "Oongka", "Constellation"], builds=dict(
                          Crowd="cadence echo spread.stagger pair precision economy".split(),
                          Focus="precision fourth memory.evade certainty economy reply".split(),
                          Guard="economy reply poise.stamina vigil precision fourth".split(),
                          Hybrid="cadence echo spread.stamina precision fourth resonance".split()))
    same({k: growth[k] for k in comparison}, comparison, "comparison builds")
    # Fail closed on edits outside the fields projected into site cards, including legacy keys.
    # Hash canonical JSON content, independent of whitespace, paths and source control.
    for name, expected in REVIEWED.items():
        if name in actual or name in ("modifiers", "rewards"):
            same(digest(data[name]), expected, name + " revision")
        elif name == "progression":
            same(growth, comparison, "progression excerpt")
    return setup


def resolve(obj, route):
    """Recompute route identity, slot ownership and seed-17 effect roster from the v5 recipes."""
    spec = obj["elite_draw"]
    payload = {k: v for k, v in obj.items() if k not in ("objectives", "alternates")}
    payload.update({k: v for k, v in route.items() if k != "plan"})
    payload["groups"] = {g: obj["groups"][g] for chapter in route["schedule"] for row in chapter for g in row}
    revision = digest(payload)

    def index(label, n, size):
        return int(digest([revision, spec["fixture_seed"], label, n]), 16) % size

    packs, sizes, chosen, pacts, owners = [], [], [], [], 0
    totals = Counter()
    last = sum(map(len, route["schedule"]))
    for ch, (chapter, quota) in enumerate(zip(route["schedule"], spec["groups_per_chapter"], strict=True), 1):
        pool = []
        for row in chapter:
            p = len(packs) + 1
            require(len(row) == 10, "expected ten groups")
            groups, options = [], []
            local = Counter()
            for g, name in enumerate(row, 1):
                recipe = obj["groups"][name]
                rule = recipe["rule"]
                members = []
                for alias in recipe["members"]:
                    role, = [r for r, aliases in obj["rules"][rule]["roles"].items() if alias in aliases]
                    members.append(dict(actor=obj["actors"][alias], role=role))
                    local[role] += 1
                require(len(members) == 4, "expected four members")
                counts = Counter(m["role"] for m in members)
                if counts["escort"]:
                    require(counts["leader"] == 1, "escort without one owner")
                    owners += 1
                groups.append(dict(name=name, rule=rule, members=members, mark=None))
                if rule == "pursuit" and not counts["escort"]:
                    continue
                if len(members) == 4 and members[0] != members[3] and members[1] != members[2]:
                    options.append(g)
            if local["soldier"] or local["raider"]:
                require(local["soldier"] == local["raider"] > 0, "invalid pact")
                pacts.append(local["soldier"])
                options = [g for g in options if groups[g-1]["rule"] == "pact"]
            if p not in spec["excluded_packs"] and options:
                pool.append((p, options))
            totals.update(local)
            sizes.append(local.total())
            packs.append(dict(chapter=ch, direction=(p-1) % 6, groups=groups))
        require(len(pool) >= quota, "missing draw candidates")
        for _ in range(quota):
            p, options = pool.pop(index("pack", len(chosen)+1, len(pool)))
            chosen.append((p, options[index("group", p, len(options))]))
    marks = []
    for i, (p, g) in enumerate(sorted(chosen)):
        effect = spec["modes"]["effect"][index("bag", 1+i//2, 2) ^ (i % 2)]
        packs[p-1]["groups"][g-1]["mark"] = effect
        marks.append([p, g, effect])
    total = totals.total()
    same(sizes, [40]*8, "eight full packs")
    require(len(marks) == 6 and marks[-1][0] == 8, "final draw missing")
    spared = totals["escort"] + sum(pacts)
    plan = dict(pack_count=last, pack_sizes=sizes, group_count=sum(len(pack["groups"]) for pack in packs),
                planned_primaries=total, minimum_target_deaths=total-spared, max_withdrawals=spared,
                pacts=len(pacts), marked_groups=len(marks), marked_primaries=4*len(marks),
                route_sha256=revision, resolved_sha256=digest(packs))
    return plan, packs, dict(role_counts=dict(totals), fixture_draw=marks), owners


def routes(data, actual):
    obj = data["objectives"]
    require(set(obj["alternates"]) == {"routes"} and len(obj["objectives"]) == 3, "route lists")
    rows = obj["objectives"] + obj["alternates"]["routes"]
    result = {}
    for row, tier in zip(rows, data["tiers"]["routes"], strict=True):
        key = row["id"], row["variant"]
        require(key not in result, f"duplicate {key}")
        plan, packs, detail, owners = resolve(obj, row)
        if "objectives" in actual:
            same(row["plan"], plan | detail, f"objective plan {key}")
        else:
            require("plan" not in row, "fixture should omit derived plans")
        expected = dict(id=key[0], variant=key[1])
        if "tiers" in actual:
            expected.update(plan)
        else:
            expected.update({k: plan[k] for k in ("route_sha256", "resolved_sha256")})
        same(tier, expected, f"tier plan {key}")
        n = {"hunt": (43, 30), "twisted_chronicle": (7, 5), "purge": (0, 0)}[key[0]][key[1] != "normal"]
        require(owners + plan["pacts"] == n, "withdrawal owner count")
        result[key] = (plan, packs, owners)
    require(set(result) == {(o, v) for o, alt in ALTERNATE.items() for v in ("normal", alt)}, "route set")
    return result


def layouts(tier, mods, setup):
    def candidates(slot, field):
        if not tier[slot+"es"]:
            return [(None, setup[field])]
        return [(m["id"], v) for m in mods["modifiers"] if m["slot"] == slot
                for v in m["values_by_tier"][tier["tier"]-1]]

    bounds = mods["limits"]
    risk = {(i, r, s): key for key, rows in mods["risk"].items() for i, r, s in rows}
    require(len(risk) == sum(map(len, mods["risk"].values())) == 12, "duplicate or missing risk")
    result = []
    for (prefix, r), (suffix, s) in product(candidates("prefix", "radius_m"), candidates("suffix", "spread_m")):
        if [prefix, suffix] in mods["selection"]["excluded_pairs"]:
            continue
        if not all(bounds[k][0] <= value <= bounds[k][1] for k, value in (("radius_m", r), ("spread_m", s))):
            continue
        if (r-s < bounds["min_radius_minus_spread_m"] or r+s > bounds["max_radius_plus_spread_m"]
                or 2*s*math.sin(math.pi/setup["wave_size"]) < bounds["min_member_chord_m"]):
            continue
        result.append((r, s, risk[tier["tier"], r, s]))
    require(len(result) == len(set(result)), "duplicate pair")
    return sorted(result)


def gate(setup, earlier, queued=0, *, free=96, gap=2000, fps=15, bound=True, recovering=False):
    """Count all earlier living occupants (including unconfirmed exits) and reserved replacements."""
    occupied = sum(earlier) + queued
    if not bound or recovering:
        return "hold"
    if free < setup["wave_size"]*setup["tracks_per_primary"] + setup["track_reserve"]:
        return "capacity"
    if gap < setup["wave_gap_ms"]:
        return "gap"
    if occupied > setup["next_wave_at"]:
        return "occupied"
    if occupied and 0 < fps < setup["min_fps"]:
        return "fps"
    return "go"


def offset(r, s, pack, member, turn=0, origin=(0, 0)):
    """One-based request frame, +Z forward at zero yaw."""
    a = math.tau*((pack-1) % 6)/6 + turn
    b = a + math.tau*(member-1)/40
    return (origin[0]+r*math.sin(a)+s*math.sin(b), origin[1]+r*math.cos(a)+s*math.cos(b))


def adjacent(r, s):
    first = [offset(r, s, 1, j) for j in range(1, 41)]
    second = [offset(r, s, 2, j) for j in range(1, 41)]
    pairs = [(math.dist(a, b), i, j) for i, a in enumerate(first, 1) for j, b in enumerate(second, 1)]
    gap, i, j = min(pairs)
    count = sum(d < 1.4 for d, _, _ in pairs)
    require(count > 0 and min(math.dist(a, b) for a, b in zip(first, first[1:])) >= 1.4,
            "single and adjacent ring controls")
    if (r, s) in ((16, 10), (14, 9)):
        expected = [10, 32, 0.4571, 8] if r == 16 else [10, 32, 0.0114, 5]
        same([i, j, round(gap, 4), count], expected, "fixed-pose conflict")
    if (r, s) == (16, 10):
        reach = [math.hypot(*xy) for xy in first]
        same([min(reach), max(reach), round(math.dist(*first[:2]), 3)], [6.0, 26.0, 1.569], "default ring")
    for member, position in enumerate(first, 1):
        same(offset(r, s, 7, member), position, "repeated sector")
    return f"{i}/{j}", f"{gap:.4f}", count


def replay(trial, sizes, setup, survey, events, motion):
    """Counterfactual traces continue past the first veto to test all positions. No live requests."""
    q, w = trial["playable_radius_estimate_m"], trial["survey_radius_m"]
    drift, pursuit = survey["request_drift_m"], survey["pursuit_m"]
    for r, s in trial["radius_spread_m"]:
        room = setup["track_max"]
        for p, size in enumerate(sizes, 1):
            events.update(packs=1, slots=size)
            if p > 1:
                require(gate(setup, [20], 1, free=room) == "occupied", "21 admitted")
                require(math.dist(offset(r, s, p-1, 1), offset(r, s, p, 1, -math.pi/3)) < 1e-9,
                        "missed turn back")
                events["turns"] += 1
            # Same pose for earlier requests. Mix packs, including unconfirmed exits and a reservation.
            for n in ((0,) if p == 1 else (0, 1, 19, 20)):
                prior = [(p-1-i % (p-1), i+1) for i in range(n)]
                if n == 1:
                    prior = [(p-6 if p > 6 else p-1, 10)]
                queued = int(n == 20)
                living = Counter(pack for pack, _ in prior[:n-queued])
                require(gate(setup, living.values(), queued, free=room) == "go", "unexpected hold")
                require(size+sum(living.values())+queued <= 60, "primary peak")
                for start, yaw in ((q/2, math.pi/2), (q, math.pi)):
                    initial = (0, start)
                    older = [offset(r, s, a, j, origin=initial) for a, j in prior]
                    for move, turn in product((True, False), repeat=2):
                        issued = []
                        conflicts = set()
                        for j in range(1, size+1):
                            f = (j-1)/(size-1)
                            player = (0, start+drift*f)
                            point = offset(r, s, p, j, yaw*f if turn else 0, player if move else initial)
                            require(math.hypot(*point)+pursuit <= w+1e-9, "escaped survey")
                            if math.dist(point, player) < 4-1e-9:
                                conflicts.add("player")
                            if any(math.dist(point, other) < 1.4 for other in issued):
                                conflicts.add("incoming")
                            if any(math.dist(point, other) < 1.4 for other in older):
                                conflicts.add("earlier")
                            issued.append(point)
                        if not move and not turn:
                            require("incoming" not in conflicts, "fixed formation collapsed")
                        stat = motion[move, turn]
                        stat.update(conflicts)
                        stat["traces"] += 1
                        if conflicts & {"incoming", "earlier"}:
                            stat["crowded"] += 1
                            stat[n] += 1
            room -= setup["tracks_per_primary"]*size


def check_site(site, index, grid, survey, doc):
    ident = ORDER[index]
    anchor, trial = site["anchor"], site["trial"]
    require(set(site) == {"id", "name", "kind", "region", "node", "anchor", "landing", "trial", "hold"}
            and site["id"] == ident and site["hold"].strip(), f"site {ident}")
    require(set(trial) == {"objective", "tier", "risk", "radius_spread_m", "playable_radius_estimate_m",
                           "survey_radius_m", "schedules"}, "invalid or historical layout")
    coords = ", ".join(f"{v:.3f}" for v in anchor["xyz_m"])
    require(len(anchor["xyz_m"]) == 3 and all(type(v) is float and v == round(v, 3) for v in anchor["xyz_m"]),
            "coordinate precision")
    rows = [line for line in doc.splitlines() if line.startswith(f"| {NAMES[index]} |")]
    require(any(f"`{coords}`" in line and f"`{anchor['record']}`" in line and
                ("connection" not in anchor or f"`{anchor['connection']}`" in line)
                for line in rows), "unmatched anchor")
    require(any(all(f"`{site[k]}`" in line for k in ("region", "node")) for line in rows), "region mismatch")
    require(site["name"] == doc.split("## Field cards\n")[1].split("\n### ")[index+1].splitlines()[0],
            "field card title")
    same(site["kind"], ["field", "ruins", "field", "ruins", "stronghold", "abyss", "abyss"][index], "site kind")
    offsets = ([6, 0], [0, 6], None, [-6, 0], None, [0, -6], [6, 0])
    same(site["landing"], dict(probe_xz_offset_m=offsets[index], confirmed_transform=None, first_arrival="hold"),
         "landing")
    facts = dict(record=anchor["record"], xyz_m=anchor["xyz_m"], sources=["base"])
    if ident == "red_mountain":
        facts.update(table="levelinfo", field="_teleportTransform", sources=["base", "dlc_01"],
                     rotation_components=[0.0, 0.9404116272926331, 0.0, 0.3400382399559021],
                     scale_components=[1.0, 1.0, 1.0])
    elif ident == "sunrise":
        facts.update(table="stageinfo", field="_sequencerDesc._spawnPosition")
    else:
        facts.update(table="gimmickgateinfo", field="_position", connection=anchor["connection"])
    same(anchor, facts, "source fields")
    same(trial["radius_spread_m"], [[r, s] for r, s, risk in grid if risk == trial["risk"]], "site layouts")
    q = trial["playable_radius_estimate_m"]
    same(q, [28, 29, 31, 30, 27, 31, 34][index], "player survey")
    reach = max(map(sum, trial["radius_spread_m"]))
    margins = [q-r-s-survey["opening_retreat_m"] for r, s in trial["radius_spread_m"]]
    guard = survey["replacement_max_m"]+survey["replacement_error_probe_m"]
    w = math.ceil(q+survey["request_drift_m"]+max(reach, guard)+survey["pursuit_m"])
    same(trial["survey_radius_m"], w, "survey radius")
    pairs = ", ".join(f"{r}/{s}" for r, s in trial["radius_spread_m"])
    packed = ", ".join(f"{q+8+r+s:g}" for r, s in trial["radius_spread_m"])
    stationary = ", ".join(str(m) for m in margins)
    moving = ", ".join(str(m-survey["request_drift_m"]) for m in margins)
    require(f"| {NAMES[index]} | {pairs} | {q} | {stationary} | {moving} | {packed} | {w} |" in rows,
            "documented envelope")
    if offsets[index]:
        xz = ", ".join(f"{v+d:.3f}" for v, d in zip(anchor["xyz_m"][::2], offsets[index])).replace("-", "−")
        require(any(f"| {xz} |" in line for line in rows), "off-gate probe")
    for bounds in ((-15359, -9215, 1023, 5119), (-18432, -18432, 11264, 5120)):
        for i, delta in enumerate(offsets[index] or (0, 0)):
            require(bounds[i]+w < anchor["xyz_m"][2*i]+delta < bounds[i+2]-w, "outside field rectangle")
    same(trial["schedules"], [dict(variant=v, site_approval="hold", reward_proof=dict(material=None, socket=None))
                              for v in ("normal", ALTERNATE[trial["objective"]])], "schedule proof")


def verify(data, actual):
    setup = check_contract(data, actual)
    plans = routes(data, actual)
    doc = (DATA.parent / "TILESETS.md").read_text(encoding="utf-8")
    sites = data["tilesets"]["sites"]
    same([s["id"] for s in sites], ORDER, "site order")
    rewards = data["rewards"]
    cards = {c["site"]: c for c in rewards["ordinary_cards"]}
    require(len(cards) == len(rewards["ordinary_cards"]) == 7, "reward cards")
    offers, margins = {}, []
    survey = data["tilesets"]["survey"]
    grids = [layouts(tier, data["modifiers"], setup) for tier in data["tiers"]["tiers"]]
    same([len(g) for g in grids], [1, 2, 2, 3, 4], "legal grid sizes")
    for i, grid in enumerate(grids, 1):
        for r, s, risk in grid:
            slots, gap, count = adjacent(r, s)
            require(f"| {i} | {r}/{s} | {risk} | {slots} | {gap} | {count} |" in doc, "adjacent screen")
    for i, site in enumerate(sites):
        sid, trial = site["id"], site["trial"]
        tier = data["tiers"]["tiers"][trial["tier"]-1]
        grid = grids[trial["tier"]-1]
        check_site(site, i, grid, survey, doc)
        for r, s in trial["radius_spread_m"]:
            margins.append(trial["playable_radius_estimate_m"]-r-s-survey["opening_retreat_m"])
        card = cards[sid]
        for key in ("tier", "risk", "objective"):
            same(trial[key], card[key], f"{sid} {key}")
        odds, = [w[card["objective"]] for w in rewards["weights_pct"] if w["tier"] == trial["tier"]
                 and w["band"] == tier["reward_band"] and w["risk"] == card["risk"]]
        require(sum(odds) == 100, "reward odds")
        for schedule in trial["schedules"]:
            variant = schedule["variant"]
            plan, _, owners = plans[trial["objective"], variant]
            withdrawal = owners + plan["pacts"] > 0
            require(withdrawal == (plan["max_withdrawals"] > 0) == (sid in DEPENDENT), "withdrawal scope")
            title = variant.replace("_", " ").title()
            if variant == "normal":
                title = "Twisted Alliance" if trial["objective"] == "twisted_chronicle" else trial["objective"].title()
            band = tier["reward_band"] + (" higher" if trial["risk"] == "higher" else "")
            odds_text = "/".join(map(str, odds))
            checks = ["M + S" if withdrawal else "—", "M" if card["material"] == "component" else "—"]
            cells = [NAMES[i], f"{band} · {title}", card["material"].title(), card["socket"].title(), odds_text, *checks]
            require("| " + " | ".join(cells) + " |" in doc, f"edition matrix {sid} {variant}")
            for edition in EDITIONS:
                family = rewards["families"][card[edition]]
                require(family["review"] == edition, "wrong edition")
                pairs = trial["radius_spread_m"]
                for index, (r, s) in enumerate(pairs):
                    offers[sid, variant, edition, index] = dict(
                        site=sid, objective=trial["objective"], variant=variant, edition=edition,
                        layout_index=index, ordered_pairs=pairs, radius_m=r, spread_m=s, risk=trial["risk"],
                        route_sha256=plan["route_sha256"], resolved_sha256=plan["resolved_sha256"],
                        draw=data["tiers"]["shared"]["draw"], tier=trial["tier"], tickets=tier["entry_tickets"],
                        revision=rewards["revision"], band=tier["reward_band"], family=card[edition],
                        items=family["items"], counts=family["counts"], weights_pct=odds, mode=rewards["delivery_mode"],
                        max_withdrawals=plan["max_withdrawals"])
    same([sum(m >= drift for m in margins) for drift in range(survey["request_drift_m"]+1)], [7, 4, 3, 1, 1], "opening margins")
    same(margins[:2], [-2, -1], "free starts")
    for site in sites[:2]:
        reach = max(map(sum, site["trial"]["radius_spread_m"]))
        stationary = reach + survey["opening_retreat_m"]
        moving = stationary + survey["request_drift_m"]
        fresh = moving + survey["request_drift_m"] + reach + survey["pursuit_m"]
        same([stationary, moving, fresh], [30, 34, 68], "root measurements")
    losses(offers)
    return plans, offers


def losses(offers):
    withdraw = {k for k, v in offers.items() if v["max_withdrawals"]}
    component = {k for k, v in offers.items() if COMPONENT in v["items"]}
    require(component == {k for k in withdraw if k[2] == "material"}, "component overlap")
    sets = (set(offers), withdraw, component, withdraw & component, withdraw | component)
    same([len({k[:3] for k in keys}) for keys in sets], [28, 16, 8, 8, 16], "edition losses")
    same([len(keys) for keys in sets], [48, 24, 12, 12, 24], "layout losses")
    for edition in EDITIONS:
        rows = [v for v in offers.values() if v["edition"] == edition]
        same(Counter(v["risk"] for v in rows), dict(standard=16, higher=8), "risk totals")
        same([sum(v["max_withdrawals"] for v in rows if v["layout_index"] == 0),
              sum(v["max_withdrawals"] for v in rows)], [416, 624], "departure bounds")


def check_preview(saved, offers, frozen):
    """Validate a held selection against the current catalogue and its independent opening record."""
    key = tuple(saved[field] for field in ("site", "variant", "edition", "layout_index"))
    require(type(key[-1]) is int and key in offers, "unknown selection")
    same(saved, offers[key], "stale selection")
    same(saved, frozen, "substituted selection")


def observation(trial, data, plans, offers):
    """Read the tier trial envelope with an extra edition. No approval or write-back."""
    require(set(trial) == {"site", "tier", "risk", "radius_m", "spread_m", "edition", "observation"},
            "trial fields")
    site, = [s["trial"] for s in data["tilesets"]["sites"] if s["id"] == trial["site"]]
    same([trial["tier"], trial["risk"]], [site["tier"], site["risk"]], "trial tier")
    pair = [trial["radius_m"], trial["spread_m"]]
    require(all(type(x) in (int, float) for x in pair) and pair in site["radius_spread_m"]
            and trial["edition"] in EDITIONS, "unmatched trial")
    index = site["radius_spread_m"].index(pair)
    item = trial["observation"]
    require(set(item) == {"run", "build", "footage", "route_sha256", "resolved_sha256",
                          "active_ms", "elapsed_ms", "exchanges"}, "observation fields")
    require(all(isinstance(item[k], str) and item[k].strip() for k in ("run", "footage"))
            and item["build"] in data["progression"]["builds"], "footage and build required")
    card, = [v for k, v in offers.items() if (k[0], k[2], k[3]) == (trial["site"], trial["edition"], index)
             and all(v[f] == item[f] for f in ("route_sha256", "resolved_sha256"))]
    _, packs, _ = plans[site["objective"], card["variant"]]
    elapsed = item["elapsed_ms"]
    require(type(elapsed) is int and elapsed > 0 and type(item["active_ms"]) is list
            and type(item["exchanges"]) is list, "missing annotations")
    end = active = 0
    for a, b in item["active_ms"]:
        require(type(a) is type(b) is int and end <= a < b <= elapsed, "bad interval")
        active += b-a
        end = b
    seen = set()
    for t, p, g, slot, gen in item["exchanges"]:
        require(type(t) is int and any(a <= t < b for a, b in item["active_ms"]), "outside active time")
        require(all(type(i) is int and i > 0 for i in (p, g, slot, gen)), "bad identity")
        require(p <= len(packs) and g <= len(packs[p-1]["groups"])
                and slot <= len(packs[p-1]["groups"][g-1]["members"]), "missing slot")
        require((p, g, slot) not in seen, "duplicate goal across generations")
        seen.add((p, g, slot))
    return dict(run=item["run"], active_ms=active, distinct_exchanges=len(seen), layout_index=index,
                revision=card["revision"], family=card["family"], status="requires_footage_review")


def check_edges(setup):
    for live, queued, options, verdict in (
            ((), 0, {"fps": 14}, "go"), ((1,), 0, {"fps": 14}, "fps"),
            ((), 1, {"fps": 14}, "fps"), ((1,), 0, {"fps": 0}, "go"),
            ((9, 10), 1, {}, "go"), ((10, 10), 1, {}, "occupied"),
            ((1, 19), 0, {}, "go"), ((1, 10, 10), 0, {}, "occupied"),
            ((19,), 0, {"free": 95}, "capacity"), ((20,), 0, {"free": 96}, "go"),
            ((), 0, {"bound": False}, "hold"), ((1,), 0, {"recovering": True}, "hold")):
        same(gate(setup, live, queued, **options), verdict, "gate edge")
    for count in (8, 10):
        room, start, peak = setup["track_max"], 0, 0
        for pack in range(count):
            if pack:
                start = last+setup["wave_gap_ms"]
                same(gate(setup, [20], gap=start-1-last), "gap", "early request")
                same(gate(setup, [20], gap=start-last, free=room), "go", "full pack")
            last = start+(setup["wave_size"]-1)*setup["interval_ms"]
            same(last-start, 5850, "issuance span")
            peak = max(peak, (20 if pack else 0)+setup["wave_size"])
            room -= 2*setup["wave_size"]
        same([peak, last], [60, 60800 if count == 8 else 76500], "nominal control")
    # Test a replacement reservation and a living stalled exit at the same dangerous position.
    for r, s in ((16, 10), (14, 9)):
        old, new = offset(r, s, 1, 10), offset(r, s, 2, 32)
        for living, queued in (([1], 0), ([], 1)):
            require(gate(setup, living, queued) == "go" and math.dist(old, new) < 1.4,
                    "gate passed but occupied point missed")
        first, second = (offset(r, s, 1, j) for j in (1, 2))
        chord = math.dist(first, second)
        shift = tuple(0.2*(a-b)/chord for a, b in zip(first, second))
        require(chord >= 1.4 > math.dist(first, offset(r, s, 1, 2, origin=shift)), "compression")
    require(28+4+26+4 <= 62 < 28+8+26+4, "late sprint control")


def check_replacement(plans, setup):
    """Replay full proof while selected earlier exits stall. No cross-owner retirement."""
    for (objective, variant), (plan, packs, _) in plans.items():
        roles = {(p, g, j): member["role"] for p, pack in enumerate(packs, 1)
                 for g, group in enumerate(pack["groups"], 1)
                 for j, member in enumerate(group["members"], 1)}
        hunt = objective == "hunt"
        spared = {k for k, v in roles.items() if v in ("escort", "raider")}
        required = roles.keys()-spared
        same(len(required), plan["minimum_target_deaths"], "required proof")
        earlier = sorted(k for k in spared if k[0] < 8)
        final = spared-set(earlier)
        carry = set(earlier[-20:])
        same(len(final), 9 if hunt else 6 if spared else 0, "pack eight departures")
        if carry:
            require(len({k[0] for k in carry}) > 1 and len(carry) == 20, "need mixed owners")
        same(gate(setup, Counter(k[0] for k in carry).values()), "go", "last pack admission")
        generation = dict.fromkeys(roles, 1)
        pending = set()
        departed = set(earlier)-carry
        credited = {k for k in required if k[0] < 8}
        dependents = set(carry | final)
        player = set()
        seals = set()

        def death(key, gen, by_player=False):
            if key in credited | departed | pending or generation.get(key) != gen:
                return
            if key in required:
                credited.add(key)
                if by_player:
                    player.add(key)

        def settle(recovering=False, binding=False):
            if (not recovering and not binding and not pending and not dependents
                    and credited == required and departed == spared):
                seals.add(("ordinary", variant, objective))

        last = {k for k in required if k[0] == 8}
        if hunt:
            # Replace just the first court leader. Keep all nine escorts alive until full proof.
            key = next(k for k in last if roles[k] == "leader" and k[1] == 1)
            pending.add(key)
            before = credited.copy()
            death(key, 1)
            require(credited == before, "guard removal earned a death")
            generation[key] += 1
            pending.remove(key)
            death(key, 1)
            require(credited == before, "retired leader released escorts")
            death(key, 2)  # A fall counts once, even if a duplicate callback names a player.
            death(key, 2, True)
            released = {k for k in final if k[:2] == key[:2]}
            require(credited == before | {key} and not player and len(released) == 3,
                    "wrong leader credit or court")
        for k in last:
            death(k, generation[k], True)
        require(credited == required, "incomplete final goals")
        same(len(player), len(last)-int(hunt), "player attribution")
        outstanding = spared-departed
        same(len(outstanding), 29 if hunt else 26 if spared else 0, "pending at full proof")
        if outstanding:
            settle()
            require(not seals and outstanding == carry | final, "missing stalled exit")
            dependents.clear()
            stalled = next(iter(carry))
            departed.update(outstanding-{stalled})
            settle()
            require(not seals, "one earlier departure still pending")
            dependents.add(stalled)
            departed.add(stalled)
            settle()
            require(not seals, "missing dependent proof")
            dependents.clear()
            departed.add(stalled)
            death(stalled, 1)
        if objective == "twisted_chronicle":
            # Alternate final state with departure proven but cancellation of a spare still outstanding.
            spare = min(final)
            pending.add(spare)
            settle()
            require(not seals, "uncancelled replacement")
            pending.remove(spare)
            death(spare, 2)
        settle(binding=True)
        settle(recovering=True)
        require(not seals, "early seal")
        settle()
        settle()
        require(len(seals) == 1 and credited == required, "wrong final proof")


def reject(fn, *args):
    try:
        fn(*args)
    except (ValueError, KeyError, TypeError, IndexError):
        return
    raise ValueError("negative case accepted")


def negative_tests(data, actual, plans, offers):
    cases = [
        ("tilesets.schema_version", 3),
        ("tilesets.survey.floor_clearance", "pass"),
        ("tilesets.survey.safe_return", "pass"),
        ("tilesets.admission.contact_ceiling", 300),
        ("tilesets.sites.0.name", "The Empty Watch"),
        ("tilesets.sites.2.region", "Region_Node_Crim_RedMountainFort"),
        ("tilesets.sites.0.landing.first_arrival", "safe"),
        ("tilesets.sites.0.landing.probe_xz_offset_m", [0, 0]),
        ("tilesets.sites.1.anchor.xyz_m.1", 99.1),
        ("tilesets.sites.2.landing.confirmed_transform", [0, 0, 0]),
        ("tilesets.sites.3.trial.survey_radius_m", 59),
        ("tilesets.sites.4.anchor.rotation_components.1", 0),
        ("tilesets.sites.4.trial.radius_spread_m", [[17, 11]]),
        ("tilesets.sites.2.trial.radius_spread_m", [[18, 10], [15, 10]]),
        ("tilesets.sites.3.trial.radius_spread_m", [[16, 9], [16, 9]]),
        ("tilesets.sites.0.trial.survey_radius_m", 58),
        ("tilesets.sites.0.trial.playable_radius_estimate_m", 34),
        ("tilesets.sites.5.landing.first_arrival", "after_entry"),
        ("tilesets.sites.6.trial.radius_spread_m", [[18, 11]]),
        ("tilesets.sites.6.trial.schedules.1.reward_proof.socket", True),
        ("tilesets.sites.1.trial.schedules.1.variant", "normal"),
        ("tilesets.sites.0.trial.radius_spread_m", [[12, 2.5]]),
        ("tilesets.admission.actual_active_s", 328.3),
        ("tilesets.admission.live_allowlist", ["stone_altar"]),
        ("objectives.schema_version", 4),
        ("objectives.shared.contacts.actual_faced", 238),
        ("objectives.shared.setup.next_wave_at", 2),
        ("objectives.shared.setup.wave_size", 24),
        ("objectives.shared.setup.ordinary_test_boss", False),
        ("objectives.groups.court.members.0", "mace"),
        ("objectives.alternates.routes.2.schedule.3.1.2", "oath"),
        ("tiers.routes.2.route_sha256", "stale"),
        ("tiers.routes.2.resolved_sha256", "stale"),
        ("tiers.schema_version", 3),
        ("modifiers.schema_version", 3),
        ("modifiers.risk.higher.0", [4, 17, 11]),
        ("tiers.tiers.3.entry_tickets", 0),
        ("modifiers.limits.spread_m.0", 5),
        ("modifiers.selection.excluded_pairs", []),
        ("modifiers.modifiers.3.values_by_tier.4", [8]),
        ("rewards.revision", "overlap.1"),
        ("rewards.tier_schema_version", 3),
        ("rewards.families.component.items.0", "unrelated"),
        ("rewards.ordinary_cards.1.material", "scale"),
        ("rewards.ordinary_cards.5.risk", "standard"),
        ("rewards.ordinary_cards.3.socket", "component"),
        ("rewards.ordinary_cards.3.socket", "destruction"),
        ("rewards.weights_pct.1.twisted_chronicle", [78, 19, 3]),
        ("rewards.delivery_mode", "ground"),
        ("progression.skills_tabs.3", "extra"),
        ("progression.measured_engaged", 238),
    ]
    cases.append(("rewards.earning_trial.status", "approved"))
    if "objectives" in actual:
        cases.append(("objectives.objectives.1.plan.max_withdrawals", 38))
    if "tiers" in actual:
        cases.append(("tiers.routes.5.pacts", 12))

    swaps = 0
    for key, frozen in offers.items():
        check_preview(frozen, offers, frozen)
        for other_key, other in offers.items():
            if other_key[:3] == key[:3] and other_key != key:
                reject(check_preview, other, offers, frozen)
                swaps += 1
        for field, value in (("layout_index", False), ("layout_index", -1), ("layout_index", 3),
                             ("ordered_pairs", []), ("radius_m", 0), ("spread_m", 0),
                             ("route_sha256", ""), ("resolved_sha256", ""), ("revision", "overlap.1"),
                             ("family", "fortification"), ("items", []), ("counts", [0]),
                             ("weights_pct", [100, 0, 0]), ("risk", "stale"), ("mode", "ground")):
            reject(check_preview, frozen | {field: value}, offers, frozen)
    same(swaps, 48, "same-risk layout swaps")

    for path, value in cases:
        draft = deepcopy(data)
        part = draft
        keys = [int(k) if k.isdecimal() else k for k in path.split(".")]
        for k in keys[:-1]:
            part = part[k]
        require(keys[-1] in part if isinstance(part, dict) else keys[-1] < len(part), path)
        require(canonical(part[keys[-1]]) != canonical(value), "inert mutation "+path)
        part[keys[-1]] = value
        reject(verify, draft, actual)

    plan = plans["purge", "normal"][0]
    item = dict(run="synthetic", build="Guard", footage="synthetic", route_sha256=plan["route_sha256"],
                resolved_sha256=plan["resolved_sha256"], elapsed_ms=8, active_ms=[[1, 3], [4, 7]],
                exchanges=[[2, 8, 10, 4, 1]])
    trial = dict(site="stone_altar", tier=1, radius_m=16, spread_m=10, risk="standard",
                 edition="socket", observation=item)
    result = observation(trial, data, plans, offers)
    require(result["active_ms"] == 5 and result["distinct_exchanges"] == 1, "annotation control")
    # Validate all 320 annotated first exchanges, including a replacement, without an old contact cap.
    full = dict(item, exchanges=[[2, p, g, j, 2 if (p, g, j) == (1, 1, 1) else 1]
                                 for p, g, j in product(range(1, 9), range(1, 11), range(1, 5))])
    result = observation(trial | dict(observation=full), data, plans, offers)
    same(result["distinct_exchanges"], 320, "contact ceiling")
    invalid = [dict(active_ms=[[0, 4], [3, 5]]), dict(elapsed_ms=True), dict(footage=""),
               dict(resolved_sha256="old"), dict(exchanges=[[3, 1, 1, 1, 1]]),
               dict(exchanges=[[1, 9, 1, 1, 1]]), dict(exchanges=item["exchanges"]+[[4, 8, 10, 4, 2]])]
    for bad in invalid:
        reject(observation, trial | dict(observation=item | bad), data, plans, offers)
    for key, value in (("site", "stonemire"), ("edition", "both"), ("radius_m", 13), ("spread_m", 9)):
        reject(observation, trial | {key: value}, data, plans, offers)
    print(f"Rejected {len(cases)} draft mutations, {swaps} pair swaps and {len(invalid)+4} invalid annotations.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--negative", action="store_true", help="reject invalid drafts and footage annotations")
    parser.add_argument("--data-dir", type=Path, help="require all five upstream JSON drafts here")
    parser.add_argument("--observations", type=Path, help="one annotated seed-17 effect trial")
    args = parser.parse_args()
    data, actual = inputs(args.data_dir or DATA, strict=args.data_dir is not None)
    plans, offers = verify(data, actual)
    setup = data["objectives"]["shared"]["setup"]
    check_edges(setup)
    check_replacement(plans, setup)
    motion = {k: Counter() for k in product((True, False), repeat=2)}
    events = Counter()
    for site in data["tilesets"]["sites"]:
        trial = site["trial"]
        for schedule in trial["schedules"]:
            plan = plans[trial["objective"], schedule["variant"]][0]
            replay(trial, plan["pack_sizes"], setup, data["tilesets"]["survey"], events, motion)
    same(events, dict(packs=192, slots=7680, turns=168), "replay totals")
    doc = (DATA.parent / "TILESETS.md").read_text(encoding="utf-8")
    print("| Origin | Heading | 0 earlier | 1 | 19 | 20 | Any pair / 1392 | Player / 1392 |")
    for mode, stats in motion.items():
        labels = ["Current" if current else "Initial" for current in mode]
        counts = [str(stats[k]) for k in (0, 1, 19, 20, "crowded", "player")]
        row = "| " + " | ".join(labels + counts) + " |"
        require(stats["traces"] == 1392 and row in doc, "movement totals")
        print(row)
    for (obj, variant), (plan, _, owners) in plans.items():
        print(obj, variant, "packs", plan["pack_count"], "escort owners", owners, "pacts", plan["pacts"],
              "max withdrawals", plan["max_withdrawals"])
    for site in data["tilesets"]["sites"]:
        trial = site["trial"]
        print(site["id"], trial["risk"], trial["radius_spread_m"], "W", trial["survey_radius_m"])
    print("7 sites, 14 variants, 28 editions, 48 layout choices. ALL HELD.")
    print("Retreat at 0/1/2/3/4 m drift: 7/4/3/1/1 of 12. Both free starts held.")
    print("Pack 8 with 20 earlier exits: 29 Hunt/Dispatch or 26 Twisted/Broken outstanding.")
    print("Nominal spans: 320 ordinary 60.8 s, 400 stress 76.5 s. Primary bound 60.")
    print("Lost to withdrawal / component / overlap / union: 16 / 8 / 8 / 16 editions.")
    print("By layout: 24 / 12 / 12 / 24 of 48. Across 24 schedules before editions:", dict(events))
    if args.negative:
        negative_tests(data, actual, plans, offers)
    if args.observations:
        print(json.dumps(observation(read(args.observations), data, plans, offers)))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, TypeError, KeyError, IndexError, AttributeError) as error:
        raise SystemExit(f"Survey failed: {error}") from error
