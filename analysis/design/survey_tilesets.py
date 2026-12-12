"""Offline Starpath survey. No Git history, network, archives or runtime needed."""
import argparse
import json
import math
from collections import Counter
from copy import deepcopy
from hashlib import sha256
from itertools import combinations, product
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
        schema_version=3, status="pending_playtest", game_patch="2.06.1", field="RoguelikeField",
        coordinates=dict(world="rootlevel", axes="XYZ", up="Y", decimals=3),
        survey=dict(layout="player_relative_ring", request_drift_m=4, pursuit_m=4, replacement_max_m=20,
                    replacement_error_probe_m=2, live_entry_approved=False),
        admission=dict(minimum_active_s=300, preferred_faced=[100, 300], live_allowlist=[],
                       objective_schema_version=4, tier_schema_version=3, reward_schema_version=4,
                       reward_revision="overlap.1", storage="external_profile_only",
                       actual_active_s=None, actual_faced=None)), "site contract")
    setup = obj["shared"]["setup"]
    same(setup, dict(layout="player_relative_ring", wave_size=24, next_wave_at=2, ring=6, radius_m=14,
                     spread_m=6, interval_ms=150, wave_gap_ms=2000, min_fps=15, track_max=1024,
                     track_reserve=16, tracks_per_primary=2, ordinary_test_boss=0, run_limit_s=None),
         "ordinary setup")
    same([obj["schema_version"], tiers["schema_version"], data["modifiers"]["schema_version"]], [4, 3, 3],
         "schema versions")
    for name in ("objectives", "tiers", "modifiers", "rewards"):
        require(data[name]["status"] == "hold_for_live_verification", f"{name} status")
    shared = dict(field=draft["field"], objective_schema_version=4, minimum_active_s=300, preferred_faced=[100, 300],
                  storage="external_profile_only", test_clock="elapsed_since_run_start", live_allowlist=[],
                  all_actors=dict(hp_stat="Hp", max_hp_add=0, refill_current=False,
                                  multipliers=dict(hp=1, damage=1, defence=1, speed=1)))
    same(obj["shared"]["contacts"], dict(source="timecoded_footage_only", count_once="first_live_exchange_with_bound_primary",
         actual_faced=None, actual_active_s=None), "footage")
    same(obj["admission"]["live_allowlist"], [], "objective approval")
    same(obj["elite_draw"]["live_allowlist"], [], "effect approval")
    same(obj["shared"]["terminal"]["boss_requests"], 0, "ordinary terminal")
    if "tiers" in actual:
        shared.update({k: obj["shared"][k] for k in ("setup", "contacts", "terminal")})
    same(tiers["shared"], shared, "tier settings")
    same([[row[k] for k in ("tier", "prefixes", "suffixes", "reward_band", "entry_tickets", "test_limit_s")]
          for row in tiers["tiers"]], [[1, 0, 0, "I", 0, 1200], [2, 1, 0, "II", 1, 1500],
                                      [3, 0, 1, "III", 1, 1500], [4, 1, 1, "IV", 1, 1800],
                                      [5, 1, 1, "V", 1, 1800]], "tier bands")
    mods = data["modifiers"]
    same(mods["selection"], dict(scope="whole_schedule_before_entry", order=["prefix", "suffix"],
         sort_by=["radius_m", "spread_m"], weight_per_legal_tuple=1, excluded_pairs=[["unfurled", "tight_binding"]],
         on_empty="withhold_chronicle", on_stale="withhold_chronicle"), "selection")
    same(mods["limits"], dict(radius_m=[12.5, 18], spread_m=[5.5, 8], min_radius_minus_spread_m=7,
         max_radius_plus_spread_m=26, min_member_chord_m=1.4, min_adjacent_circle_gap_m=1.5), "spacing")
    same(mods["risk"], dict(default="standard", higher_if_any=dict(radius_at_most_m=13,
         outer_reach_at_least_m=25)), "risk")
    same([[m["id"], m["slot"], m["set"]] for m in mods["modifiers"]],
         [["folded", "prefix", "radius_m"], ["unfurled", "prefix", "radius_m"],
          ["tight_binding", "suffix", "spread_m"], ["loose_leaves", "suffix", "spread_m"]], "affixes")
    rewards = data["rewards"]
    fields = dict(schema_version=4, revision="overlap.1", objective_schema_version=4, tier_schema_version=3,
                  field=draft["field"], delivery_mode=None, progression_storage="external_profile_only",
                  live_allowlist=[], scope="ordinary", trigger="last_objective_and_confirmed_departures",
                  settlement_identity=["kind", "run"], boss_requests=0, requests_per_run=1, requests_per_encounter=0)
    same({k: rewards[k] for k in fields}, fields, "reward contract")
    if "rewards" in actual:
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
    return setup


def resolve(obj, route):
    """Recompute route identity, slot ownership and seed-17 effect roster from the v4 recipes."""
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
                require(local["soldier"] == local["raider"] in (4, 6), "invalid pact")
                pacts.append(local["soldier"])
                options = [g for g in options if groups[g-1]["rule"] == "pact"]
            if 1 < p < last and options:
                pool.append((p, options))
            totals.update(local)
            sizes.append(local.total())
            packs.append(dict(chapter=ch, direction=(p-1) % 6, groups=groups))
        for _ in range(quota):
            p, options = pool.pop(index("pack", len(chosen)+1, len(pool)))
            chosen.append((p, options[index("group", p, len(options))]))
    marks = []
    for i, (p, g) in enumerate(sorted(chosen)):
        effect = spec["modes"]["effect"][index("bag", 1+i//2, 2) ^ (i % 2)]
        packs[p-1]["groups"][g-1]["mark"] = effect
        marks.append([p, g, effect])
    total = totals.total()
    same(sizes, [min(24, total-i) for i in range(0, total, 24)], "partial pack")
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
        n = {"hunt": (50, 28), "twisted_chronicle": (12, 8), "purge": (0, 0)}[key[0]][key[1] != "normal"]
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
    risk = mods["risk"]["higher_if_any"]
    result = []
    for (prefix, r), (suffix, s) in product(candidates("prefix", "radius_m"), candidates("suffix", "spread_m")):
        if [prefix, suffix] in mods["selection"]["excluded_pairs"]:
            continue
        if not all(bounds[k][0] <= value <= bounds[k][1] for k, value in (("radius_m", r), ("spread_m", s))):
            continue
        if (r-s < bounds["min_radius_minus_spread_m"] or r+s > bounds["max_radius_plus_spread_m"]
                or 2*s*math.sin(math.pi/setup["wave_size"]) < bounds["min_member_chord_m"]
                or 2*r*math.sin(math.pi/setup["ring"])-2*s < bounds["min_adjacent_circle_gap_m"]-1e-9):
            continue
        high = r <= risk["radius_at_most_m"] or r+s >= risk["outer_reach_at_least_m"]
        result.append((r, s, "higher" if high else "standard"))
    return sorted(result)


def gate(setup, size, earlier, free, gap, fps, debt=0):
    """A queued replacement holds its original slot. Apply a stricter ordinary proof barrier too."""
    live = sum(earlier) + debt
    if free < size*setup["tracks_per_primary"] + setup["track_reserve"]:
        return "capacity"
    if gap < setup["wave_gap_ms"]:
        return "gap"
    if live > setup["next_wave_at"]:
        return "alive"
    if live and 0 < fps < setup["min_fps"]:
        return "fps"
    return "replacement" if debt else "go"


def offset(r, s, p, j, turn=0, shift=(0, 0)):
    # The tail truncates the requested slots. It never changes the denominator.
    a = math.tau * (p % 6) / 6 + turn
    b = a + math.tau * j / 24
    return (shift[0]+r*math.sin(a)+s*math.sin(b), shift[1]+r*math.cos(a)+s*math.cos(b))


def spaced(points, prior=()):
    return all(math.dist(a, b) >= 1.4 for a, b in combinations([*prior, *points], 2))


def replay(trial, sizes, setup, survey):
    q, w = trial["playable_radius_estimate_m"], trial["survey_radius_m"]
    drift, pursuit = survey["request_drift_m"], survey["pursuit_m"]
    events = Counter()
    for r, s in trial["radius_spread_m"]:
        room = setup["track_max"]
        for p, size in enumerate(sizes):
            earlier = () if not p else (2,) if p == 1 else (1, 1)
            require(gate(setup, size, earlier, room, 2000, 15) == "go", "valid pack blocked")
            require(size + sum(earlier) <= 26, "primary peak")
            room -= 2*size  # No recycling during a run.
            events.update(packs=1, slots=size)
            # Seed two persistent survivors at slots from distinct earlier sectors where possible.
            old = [] if not p else [offset(r, s, p-1, 0), offset(r, s, max(0, p-2), 1)]
            still = [offset(r, s, p, j) for j in range(size)]
            require(spaced(still, old), "stationary overlap")
            if p:
                turn = [offset(r, s, p, 0, -math.pi/3)]
                require(not spaced(turn, old), "missed a surviving primary after turn")
                events["turns"] += 1
            if p >= 6:
                require(not spaced(still, [offset(r, s, p-6, 0)]), "missed repeated sector")
            for start, yaw in ((q/2, math.pi/2), (q, math.pi)):
                # Same player trace and survivors. Vary only the pose used to issue slots.
                events["moving"] += 1
                for mode, travel, turn_by in (("crowded", drift, yaw), ("fixed_heading", drift, 0),
                                              ("fixed_origin", 0, yaw), ("fixed_both", 0, 0)):
                    trace = []
                    for j in range(size):
                        f = j/(size-1)
                        point = offset(r, s, p, j, f*turn_by, (0, start+travel*f))
                        require(math.hypot(*point)+pursuit <= w+1e-9, "escaped survey")
                        trace.append(point)
                    if mode == "fixed_both":
                        require(spaced(trace) and spaced(old), "conflict within a fixed group")
                    events[mode] += int(not spaced(trace, old))
            # A translation opposite to one chord can erase spacing inside any single pack.
            dx, dz = (a-b for a, b in zip(*still[:2]))
            require(not spaced([still[0], offset(r, s, p, 1, shift=(dx, dz))]), "missed compression")
    return events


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
    require(q >= reach+survey["request_drift_m"]+4, "missing opening retreat")
    guard = survey["replacement_max_m"]+survey["replacement_error_probe_m"]
    w = math.ceil(q+survey["request_drift_m"]+max(reach, guard)+survey["pursuit_m"])
    same(trial["survey_radius_m"], w, "survey radius")
    pairs = ", ".join(f"{r}/{s}" for r, s in trial["radius_spread_m"])
    packed = ", ".join(f"{q+8+r+s:g}" for r, s in trial["radius_spread_m"])
    require(f"| {NAMES[index]} | {pairs} | {reach+4:g} | {q} | {packed} | {w} |" in rows, "documented envelope")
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
    offers, events = {}, Counter()
    survey = data["tilesets"]["survey"]
    grids = [layouts(tier, data["modifiers"], setup) for tier in data["tiers"]["tiers"]]
    same([len(g) for g in grids], [1, 2, 2, 3, 4], "legal grid sizes")
    for i, site in enumerate(sites):
        sid, trial = site["id"], site["trial"]
        tier = data["tiers"]["tiers"][trial["tier"]-1]
        grid = grids[trial["tier"]-1]
        check_site(site, i, grid, survey, doc)
        card = cards[sid]
        for key in ("tier", "risk", "objective"):
            same(trial[key], card[key], f"{sid} {key}")
        odds, = [w[card["objective"]] for w in rewards["weights_pct"] if w["tier"] == trial["tier"]
                 and w["band"] == tier["reward_band"] and w["risk"] == card["risk"]]
        require(sum(odds) == 100, "reward odds")
        for schedule in trial["schedules"]:
            variant = schedule["variant"]
            plan, _, owners = plans[trial["objective"], variant]
            events.update(replay(trial, plan["pack_sizes"], setup, survey))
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
                offers[sid, variant, edition] = (withdrawal, COMPONENT in family["items"],
                                                plan["max_withdrawals"], len(trial["radius_spread_m"]))
    losses(offers)
    same(events, dict(packs=282, slots=6588, crowded=548, moving=564, turns=258,
                      fixed_heading=462, fixed_origin=552, fixed_both=48), "survey totals")
    return plans, events


def losses(offers):
    withdraw = {k for k, v in offers.items() if v[0]}
    component = {k for k, v in offers.items() if v[1]}
    same(sorted(component), sorted(k for k in withdraw if k[2] == "material"), "overlap")
    sets = (set(offers), withdraw, component, withdraw & component, withdraw | component)
    same([len(s) for s in sets], [28, 16, 8, 8, 16], "edition losses")
    same([sum(offers[k][3] for k in s) for s in sets], [48, 24, 12, 12, 24], "layout losses")
    for edition in EDITIONS:
        rows = [v for k, v in offers.items() if k[2] == edition]
        same(sorted(v[2] for v in rows), [0]*6+[38]*2+[40]*2+[62]*4, "withdrawal maxima")
        require(sum(v[2] for v in rows) == 404 and sum(v[2]*v[3] for v in rows) == 608, "layout withdrawal maxima")


def observation(trial, data, plans):
    """Read the tier trial envelope with an extra edition. No approval or write-back."""
    require(set(trial) == {"site", "tier", "risk", "radius_m", "spread_m", "edition", "observation"},
            "trial fields")
    site, = [s["trial"] for s in data["tilesets"]["sites"] if s["id"] == trial["site"]]
    same([trial["tier"], trial["risk"]], [site["tier"], site["risk"]], "trial tier")
    require([trial["radius_m"], trial["spread_m"]] in site["radius_spread_m"]
            and trial["edition"] in EDITIONS, "unmatched trial")
    item = trial["observation"]
    require(set(item) == {"run", "build", "footage", "route_sha256", "resolved_sha256",
                          "active_ms", "elapsed_ms", "exchanges"}, "observation fields")
    require(all(isinstance(item[k], str) and item[k].strip() for k in ("run", "footage"))
            and item["build"] in data["progression"]["builds"], "footage and build required")
    matches = [(p, groups) for (obj, _), (p, groups, _) in plans.items() if obj == site["objective"]
               and all(p[k] == item[k] for k in ("route_sha256", "resolved_sha256"))]
    require(len(matches) == 1, "wrong route or draw")
    _, packs = matches[0]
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
    return dict(run=item["run"], active_ms=active, distinct_exchanges=len(seen), status="requires_footage_review")


def check_edges(setup):
    for size in (12, 20, 22, 24):
        room = 2*size+16
        for earlier, free, gap, fps, debt, verdict in (
                ((1, 1), room, 2000, 15, 0, "go"), ((1, 2), room, 2000, 15, 0, "alive"),
                ((1, 1), room-1, 2000, 15, 0, "capacity"), ((1,), room, 1999, 15, 0, "gap"),
                ((1,), room, 2000, 14, 0, "fps"), ((1,), room, 2000, 0, 0, "go"),
                ((), room, 2000, 14, 0, "go"), ((1, 1), room, 2000, 15, 1, "alive"),
                ((1,), room, 2000, 15, 1, "replacement")):
            same(gate(setup, size, earlier, free, gap, fps, debt), verdict, "gate edge")
    first, second = [offset(14, 6, 0, i) for i in (0, 1)]
    chord = math.dist(first, second)
    moved = tuple(b+0.2*(a-b)/chord for a, b in zip(first, second))
    require(spaced([first, second]) and not spaced([first, moved]), "0.2 m move")
    require(28+4+20+4 <= 58 < 28+8+20+4, "late sprint control")

def check_replacement(plans):
    """Synthetic end-of-route slices. Preserve slot ownership until every required proof arrives."""
    for (objective, variant), (_, packs, _) in plans.items():
        if objective == "purge":
            continue
        # Hunt ends in three court groups. Twisted ends in a single six-per-side pact.
        roles = {(variant, len(packs), g, j): member["role"]
                 for g, group in enumerate(packs[-1]["groups"], 1)
                 for j, member in enumerate(group["members"], 1)}
        hunt = objective == "hunt"
        slot = next(k for k, role in roles.items() if role == ("leader" if hunt else "raider"))
        owners = {k for k, role in roles.items() if role == ("escort" if hunt else "raider")
                  and (not hunt or k[2] == slot[2])}
        bound = {k: 1 for k in roles}
        debt, departed, credited = {slot}, set(), set()
        # All other objectives are assumed complete for this isolated settlement test.
        required = {slot} if hunt else {k for k, role in roles.items() if role == "soldier"}

        def confirm(key, generation):
            if key not in debt | departed and bound.get(key) == generation:
                credited.add(key)

        def ready():
            return not debt and required <= credited and owners <= departed

        confirm(slot, 1)  # Removal or late callback from a retired generation.
        require(not credited and not ready(), "retiring instance credited")
        if hunt:
            bound[slot] += 1  # Rebind the original goal, never a fresh group.
            debt.remove(slot)
            confirm(slot, 1)
            require(not credited, "late leader released escorts")
            confirm(slot, 2)
            confirm(slot, 2)
            require(len(owners) == 3 and credited == {slot}, "wrong escort owner")
        else:
            for key in required:
                confirm(key, 1)
            require(len(owners) == 6 and len(credited) == 6, "wrong spared side")
        require(not ready(), "seal before departure proof")
        departed.update(owners)
        departed.update(owners)
        if not hunt:
            require(not ready(), "seal before replacement cancellation")
            debt.remove(slot)  # Cancel the spared slot, never bring it back.
            confirm(slot, 2)
        require(ready() and credited == required and all(bound[k] == 1 for k in roles if k != slot),
                "unreconciled replacement or foreign credit")


def negative_tests(data, actual, plans):
    cases = [
        ("tilesets.sites.0.name", "The Empty Watch"),
        ("tilesets.sites.2.region", "Region_Node_Crim_RedMountainFort"),
        ("tilesets.sites.0.landing.first_arrival", "safe"),
        ("tilesets.sites.0.landing.probe_xz_offset_m", [0, 0]),
        ("tilesets.sites.1.anchor.xyz_m.1", 99.1),
        ("tilesets.sites.2.landing.confirmed_transform", [0, 0, 0]),
        ("tilesets.sites.3.trial.survey_radius_m", 59),
        ("tilesets.sites.4.anchor.rotation_components.1", 0),
        ("tilesets.sites.4.trial.radius_spread_m", [[16, 7]]),
        ("tilesets.sites.5.landing.first_arrival", "after_entry"),
        ("tilesets.sites.6.trial.radius_spread_m", [[17, 7.5]]),
        ("tilesets.sites.6.trial.schedules.1.reward_proof.socket", True),
        ("tilesets.sites.1.trial.schedules.1.variant", "normal"),
        ("tilesets.sites.0.trial.radius_spread_m", [[12, 2.5]]),
        ("tilesets.admission.actual_active_s", 328.3),
        ("tilesets.admission.live_allowlist", ["stone_altar"]),
        ("objectives.schema_version", 3),
        ("objectives.shared.contacts.actual_faced", 238),
        ("objectives.shared.setup.next_wave_at", 3),
        ("objectives.shared.setup.ordinary_test_boss", False),
        ("objectives.groups.court.members.0", "mace"),
        ("objectives.alternates.routes.2.schedule.3.3.2", "oath"),
        ("tiers.routes.2.route_sha256", "stale"),
        ("tiers.tiers.3.entry_tickets", 0),
        ("modifiers.limits.spread_m.0", 5),
        ("modifiers.selection.excluded_pairs", []),
        ("modifiers.modifiers.3.values_by_tier.4", [8]),
        ("rewards.revision", "old"),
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
    if "rewards" in actual:
        cases.append(("rewards.earning_trial.status", "approved"))
    if "objectives" in actual:
        cases.append(("objectives.objectives.1.plan.max_withdrawals", 38))
    if "tiers" in actual:
        cases.append(("tiers.routes.5.pacts", 12))

    def reject(fn, *args):
        try:
            fn(*args)
        except (ValueError, KeyError, TypeError, IndexError):
            return
        raise ValueError("negative case accepted")

    for path, value in cases:
        draft = deepcopy(data)
        part = draft
        keys = [int(k) if k.isdecimal() else k for k in path.split(".")]
        for k in keys[:-1]:
            part = part[k]
        require(keys[-1] in part if isinstance(part, dict) else keys[-1] < len(part), path)
        part[keys[-1]] = value
        reject(verify, draft, actual)

    plan = plans["purge", "normal"][0]
    item = dict(run="synthetic", build="Guard", footage="synthetic", route_sha256=plan["route_sha256"],
                resolved_sha256=plan["resolved_sha256"], elapsed_ms=8, active_ms=[[1, 3], [4, 7]],
                exchanges=[[2, 10, 6, 2, 1]])
    trial = dict(site="stone_altar", tier=1, radius_m=14, spread_m=6, risk="standard",
                 edition="socket", observation=item)
    result = observation(trial, data, plans)
    require(result["active_ms"] == 5 and result["distinct_exchanges"] == 1, "annotation control")
    invalid = [dict(active_ms=[[0, 4], [3, 5]]), dict(elapsed_ms=True), dict(footage=""),
               dict(resolved_sha256="old"), dict(exchanges=[[3, 1, 1, 1, 1]]),
               dict(exchanges=[[1, 10, 6, 3, 1]]), dict(exchanges=item["exchanges"]+[[4, 10, 6, 2, 2]])]
    for bad in invalid:
        reject(observation, trial | dict(observation=item | bad), data, plans)
    for key, value in (("site", "stonemire"), ("edition", "both"), ("radius_m", 13)):
        reject(observation, trial | {key: value}, data, plans)
    print(f"Rejected {len(cases)} draft mutations and {len(invalid)+3} invalid annotations.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--negative", action="store_true", help="reject invalid drafts and footage annotations")
    parser.add_argument("--data-dir", type=Path, help="require all five upstream JSON drafts here")
    parser.add_argument("--observations", type=Path, help="one annotated seed-17 effect trial")
    args = parser.parse_args()
    data, actual = inputs(args.data_dir or DATA, strict=args.data_dir is not None)
    plans, events = verify(data, actual)
    check_edges(data["objectives"]["shared"]["setup"])
    check_replacement(plans)
    for (obj, variant), (plan, _, owners) in plans.items():
        print(obj, variant, "packs", plan["pack_count"], "escort owners", owners, "pacts", plan["pacts"],
              "max withdrawals", plan["max_withdrawals"])
    print("7 sites, 14 variants, 28 editions, 48 layout choices. ALL HELD.")
    print("Lost to withdrawal / component / overlap / union: 16 / 8 / 8 / 16 editions.")
    print("Across 24 site-layout schedules, before editions:", dict(events))
    if args.negative:
        negative_tests(data, actual, plans)
    if args.observations:
        print(json.dumps(observation(read(args.observations), data, plans)))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, TypeError, KeyError, IndexError, AttributeError) as error:
        raise SystemExit(f"Survey failed: {error}") from error
