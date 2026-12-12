"""Read the v4 seed-17 effect comparison. No upstream checkout or engine required."""
from collections import Counter, defaultdict
from copy import deepcopy
from hashlib import sha256
from itertools import chain, product
import json
from math import pi, sin


def check(condition, message):
    if not condition:
        raise ValueError(message)


# Reviewed semantic route IDs, independent of file formatting, Git and derived plan fields.
# Each reference also sets the test volume and number of independent earning predicates.
ROUTES = {
    ("purge", "normal"): (238, 60, "0cea80f5a56af936a1568c1ea49d07017e3b8d1380eae01670c09606aa77aa02"),
    ("hunt", "normal"): (300, 75, "c0a71f7482fbf1fbffcd5f76bb4903081ea45070ee763a3402853b2bf4f09e15"),
    ("twisted_chronicle", "normal"): (300, 56, "37b768ed27f51664b39a099be8fc9c941dee27701c42fc725bee189e2abfb52b"),
    ("purge", "crossroads"): (260, 65, "0545d31a1eb254a4d9c572b4c5c254d55570d44375787063a33f190bbbbfd18f"),
    ("hunt", "dispatch"): (300, 75, "2db2121198831c2dae451cb78d4f17f3964cd3ce03fa712a42534f87dd6a19bf"),
    ("twisted_chronicle", "broken_ranks"): (300, 63, "f803c8c86f55508cb065183be3b991ac50f72771405acd110b349c3247e9a938"),
}


def digest(value):
    canonical = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return sha256(canonical.encode("utf-8")).hexdigest()


def marked_packs(doc, row, revision):
    """Expand in binding order and reproduce the six seed-17 effect triples."""
    spec = doc["elite_draw"]

    def pick(label, n, options):
        return int(digest([revision, spec["fixture_seed"], label, n]), 16) % len(options)

    packs, pools = [], defaultdict(list)
    for chapter, rows in enumerate(row["schedule"], 1):
        for names in rows:
            groups = []
            for name in names:
                recipe = doc["groups"][name]
                rule = recipe["rule"]
                roles = doc["rules"][rule]["roles"]
                members = []
                for alias in recipe["members"]:
                    role, = [r for r, aliases in roles.items() if alias in aliases]
                    members.append(dict(actor=doc["actors"][alias], role=role))
                groups.append(dict(name=name, rule=rule, mark=None, members=members))
            packs.append(dict(chapter=chapter, direction=len(packs) % 6, groups=groups))

    for p, pack in enumerate(packs[1:-1], 2):
        pact = any(g["rule"] == "pact" for g in pack["groups"])
        options = []
        for g, group in enumerate(pack["groups"], 1):
            m = group["members"]
            if pact and group["rule"] != "pact":
                continue
            if group["rule"] == "pursuit" and not any(i["role"] == "escort" for i in m):
                continue
            if len(m) == 4 and m[0] != m[3] and m[1] != m[2]:
                options.append(g)
        if options:
            pools[pack["chapter"]].append((p, options))

    selected = []
    for chapter, quota in enumerate(spec["groups_per_chapter"], 1):
        pool = pools[chapter]
        check(len(pool) >= quota, "insufficient eligible packs")
        for _ in range(quota):
            p, options = pool.pop(pick("pack", len(selected) + 1, pool))
            selected.append((p, options[pick("group", p, options)]))
    marks = []
    for i, (p, g) in enumerate(sorted(selected)):
        bag = spec["modes"]["effect"]
        mark = bag[pick("bag", i // 2 + 1, bag) ^ (i % 2)]
        packs[p-1]["groups"][g-1]["mark"] = mark
        marks.append([p, g, mark])
    return packs, marks


def predicates(packs):
    """Map each earning unit to alternative sets of required deaths in this run.

    The fourth coordinate models a frozen generation. All pact groups in a pack
    share a single side choice, even when the two sides die together.
    """
    units, roster = {}, {}
    for p, pack in enumerate(packs, 1):
        sides = defaultdict(set)
        for g, group in enumerate(pack["groups"], 1):
            required = set()
            for s, member in enumerate(group["members"], 1):
                slot = (p, g, s, len(roster)+1)
                role = roster[slot] = member["role"]
                if group["rule"] == "pact":
                    sides[role].add(slot)
                elif role != "escort":
                    required.add(slot)
            if required:
                units[p, g] = (frozenset(required),)
        if sides:
            check(len(sides["raider"]) == len(sides["soldier"]) in (4, 6), "pact sides")
            units[p, "pact"] = tuple(frozenset(sides[r]) for r in ("raider", "soldier"))
    return units, roster


def validate(doc, fixture=False):
    """The fixture contains just the source fields needed for the canonical route hashes."""
    check(type(doc["schema_version"]) is int and doc["schema_version"] == 4, "expected objectives v4")
    check(set(doc) == {"schema_version", "status", "example_field", "actors", "admission", "chapters",
                       "shared", "elite_draw", "rules", "groups", "objectives", "alternates"}, "v4 fields")
    check(doc["status"] == "hold_for_live_verification" and doc["admission"]["live_allowlist"] == []
          and doc["elite_draw"]["live_allowlist"] == [] and doc["shared"]["terminal"]["kind"] == "ordinary",
          "objectives must remain on hold")
    check(set(doc["alternates"]) == {"routes"} and len(doc["objectives"]) == 3, "v4 structure")
    rows = doc["objectives"] + doc["alternates"]["routes"]
    check([(r["id"], r["variant"]) for r in rows] == list(ROUTES), "v4 routes")
    common = {k: v for k, v in doc.items() if k not in ("objectives", "alternates")}
    fields = {"id", "variant", "title", "preview", "schedule"}
    plans, layouts, used = [], {}, set()
    for key, row in zip(ROUTES, rows, strict=True):
        check(set(row) == (fields if fixture else fields | {"plan"}), "v4 route fields")
        names = set(chain.from_iterable(chain.from_iterable(row["schedule"])))
        used.update(names)
        payload = common | {"groups": {name: doc["groups"][name] for name in names}}
        revision = digest(payload | {k: row[k] for k in fields})
        volume, count, reviewed = ROUTES[key]
        check(revision == reviewed, f"unreviewed objective revision {key}")
        packs, marks = marked_packs(doc, row, revision)
        units, roster = predicates(packs)
        sizes = Counter(slot[0] for slot in roster)
        check(list(sizes.values()) == [min(24, volume-i) for i in range(0, volume, 24)]
              and len(units) == count, f"pack or predicate count {key}")
        minimum = sum(min(map(len, choices)) for choices in units.values())
        plan = dict(pack_count=len(packs), pack_sizes=list(sizes.values()),
                    group_count=sum(len(p["groups"]) for p in packs), planned_primaries=len(roster),
                    minimum_target_deaths=minimum, max_withdrawals=len(roster)-minimum,
                    role_counts=dict(Counter(roster.values())), pacts=sum(g == "pact" for _, g in units),
                    marked_groups=len(marks), marked_primaries=4*len(marks), route_sha256=revision,
                    fixture_draw=marks, resolved_sha256=digest(packs))
        if not fixture:
            check(digest(row["plan"]) == digest(plan), f"stale objective plan, draw or hash {key}")
        layouts[key] = packs
        plans.append(plan)
    check(used == set(doc["groups"]), "unused group")
    return layouts, plans


def objectives(doc, fixture):
    layouts, plans = validate(doc, fixture)
    # Exercise the checkout contract even in a standalone export.
    complete = deepcopy(doc)
    for row, plan in zip(complete["objectives"] + complete["alternates"]["routes"], plans, strict=True):
        row["plan"] = plan
    validate(complete)
    for path, bad in [
            ("schema_version", 3), ("title", "stale"), ("shared.terminal.boss_count", 1),
            ("shared.setup.wave_size", 12),
            ("shared.setup.next_wave_at", 3), ("shared.contacts.actual_active_s", 300),
            ("elite_draw.live_allowlist", ["live"]), ("admission.live_allowlist", ["live"]),
            ("shared.hud.open", "Enter"), ("shared.stops.0", "timeout"),
            ("objectives.1.schedule.0.0.1", "court"), ("groups.squad.members.2", "bola"),
            ("objectives.1.plan.fixture_draw.1.1", 1), ("objectives.2.plan.pacts", 13),
            ("objectives.2.plan.resolved_sha256", "old"), ("objectives.0.plan.pack_sizes.9", 24),
            ("objectives.0.plan", None), ("alternates.routes.0.plan.route_sha256", "old"),
            ("alternates.routes.2.plan.fast_active_s", 1)]:
        changed = deepcopy(complete)
        node = changed
        *parts, last = [int(k) if k.isdigit() else k for k in path.split(".")]
        for part in parts:
            node = node[part]
        node[last] = bad
        try:
            validate(changed)
        except ValueError:
            continue
        raise ValueError(f"accepted stale v4 field {path}")
    print("Ordinary v4, seed 17 effect trial. All routes withheld.")
    for key, plan in zip(layouts, plans, strict=True):
        print(*key, "packs", plan["pack_sizes"], "predicates", ROUTES[key][1],
              "route", plan["route_sha256"], "resolved", plan["resolved_sha256"])
    return layouts, plans


def tier_contract(doc, plans, evidence):
    """Derive the v3 tier handoff from v4. Omit the upstream-only role counts and draw."""
    shared = {k: doc["shared"][k] for k in ("setup", "contacts", "terminal")}
    shared.update(field=doc["example_field"], objective_schema_version=doc["schema_version"],
                  minimum_active_s=doc["admission"]["minimum_active_s"],
                  preferred_faced=doc["admission"]["preferred_faced"], storage="external_profile_only",
                  test_clock="elapsed_since_run_start", live_allowlist=[],
                  all_actors=dict(hp_stat="Hp", max_hp_add=0, refill_current=False,
                                  multipliers=dict(hp=1, damage=1, defence=1, speed=1)))
    routes = []
    for (kind, variant), plan in zip(ROUTES, plans, strict=True):
        row = {k: v for k, v in plan.items() if k not in ("role_counts", "fixture_draw")}
        routes.append(dict(id=kind, variant=variant, **row))
    return dict(schema_version=3, status=doc["status"], shared=shared, routes=routes, tiers=evidence["tiers"])


def compare_tiers(tiers, pool, expected, evidence):
    check(digest(tiers) == digest(expected), "stale tier v3 routes, metadata or admission")
    check(digest(pool) == digest(evidence["modifiers"]), "stale modifier v3 policy")
    check(pool["status"] == tiers["status"] and pool["schema_version"] == 3
          and pool["selection"]["on_stale"] == pool["selection"]["on_empty"] == "withhold_chronicle",
          "modifier holds")
    # Reproduce the stationary eligibility screen. Placement in game remains unknown.
    layouts = [[(14, 6)], [(13.5, 6), (16, 6)], [(14, 5.5), (14, 6.25)],
               [(13, 5.5), (16, 6.5), (16, 7)], [(12.5, 5.5), (17, 7.5), (18, 7.5), (18, 8)]]
    rule = pool["risk"]["higher_if_any"]
    limits = pool["limits"]
    setup = tiers["shared"]["setup"]
    cards = set()
    for i, (tier, pairs) in enumerate(zip(tiers["tiers"], layouts, strict=True)):
        check(tier["tier"] == i+1 and tier["entry_tickets"] == int(i > 0)
              and tier["reward_band"] == "I II III IV V".split()[i], "band or ticket")
        axes = []
        for slot, field in (("prefix", "radius_m"), ("suffix", "spread_m")):
            values = {}
            for mod in pool["modifiers"]:
                if mod["slot"] == slot:
                    for value in mod["values_by_tier"][i]:
                        check(mod["set"] == field and value not in values
                              and limits[field][0] <= value <= limits[field][1], "tier modifier axis")
                        values[value] = mod["id"]
            check(int(bool(values)) == tier[slot+"es"], "affix count")
            axes.append(values or {setup[field]: None})
        legal = []
        for r, s in product(*axes):
            if [axes[0][r], axes[1][s]] in pool["selection"]["excluded_pairs"]:
                continue
            if (r-s >= limits["min_radius_minus_spread_m"] and r+s <= limits["max_radius_plus_spread_m"]
                    and 2*s*sin(pi/setup["wave_size"]) >= limits["min_member_chord_m"]
                    and 2*r*sin(pi/setup["ring"])-2*s+1e-10 >= limits["min_adjacent_circle_gap_m"]):
                legal.append((r, s))
        check(sorted(legal) == pairs, "layout drift")
        higher = {(r, s) for r, s in legal if r <= rule["radius_at_most_m"] or r+s >= rule["outer_reach_at_least_m"]}
        check(higher == [set(), set(), set(), {(13, 5.5)}, {(12.5, 5.5), (18, 7.5), (18, 8)}][i]
              and pool["risk"]["default"] == "standard", "tier risk")
        for row in tiers["routes"]:
            for pair in legal:
                risk = "higher" if pair in higher else "standard"
                cards.add((tier["tier"], tier["reward_band"], risk, row["id"], row["variant"]))
    check(len(cards) == 42 and not tiers["shared"]["live_allowlist"], "held tier joins")
    return cards
