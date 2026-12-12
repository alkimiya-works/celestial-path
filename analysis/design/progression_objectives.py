"""Read the v5 seed-17 effect comparison. No upstream checkout or engine required."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import chain
import json


def check(condition, message):
    if not condition:
        raise ValueError(message)


# Minimum designated deaths and independent earning predicates, in source order.
ROUTES = {
    ("purge", "normal"): (320, 80),
    ("hunt", "normal"): (256, 80),
    ("twisted_chronicle", "normal"): (256, 55),
    ("purge", "crossroads"): (320, 80),
    ("hunt", "dispatch"): (280, 80),
    ("twisted_chronicle", "broken_ranks"): (280, 65),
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
            packs.append(dict(chapter=chapter, direction=len(packs) % doc["shared"]["setup"]["ring"], groups=groups))

    for p, pack in enumerate(packs, 1):
        if p in spec["excluded_packs"]:
            continue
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
            check(len(sides["raider"]) == len(sides["soldier"]) > 0, "pact sides")
            units[p, "pact"] = tuple(frozenset(sides[r]) for r in ("raider", "soldier"))
    return units, roster


def validate(doc, fixture=False):
    """The fixture contains just the source fields needed for the canonical route hashes."""
    check(type(doc["schema_version"]) is int and doc["schema_version"] == 5, "expected objectives v5")
    check(set(doc) == {"schema_version", "status", "example_field", "actors", "admission", "chapters",
                       "shared", "elite_draw", "rules", "groups", "objectives", "alternates"}, "v5 fields")
    check(doc["status"] == "hold_for_live_verification" and doc["admission"]["live_allowlist"] == []
          and doc["elite_draw"]["live_allowlist"] == [] and doc["shared"]["terminal"]["kind"] == "ordinary",
          "objectives must remain on hold")
    check(set(doc["alternates"]) == {"routes"} and len(doc["objectives"]) == 3, "v5 structure")
    rows = doc["objectives"] + doc["alternates"]["routes"]
    check([(r["id"], r["variant"]) for r in rows] == list(ROUTES), "v5 routes")
    common = {k: v for k, v in doc.items() if k not in ("objectives", "alternates")}
    fields = {"id", "variant", "title", "preview", "schedule"}
    plans, layouts, used = [], {}, set()
    for key, row in zip(ROUTES, rows, strict=True):
        check(set(row) == (fields if fixture else fields | {"plan"}), "v5 route fields")
        names = set(chain.from_iterable(chain.from_iterable(row["schedule"])))
        used.update(names)
        payload = common | {"groups": {name: doc["groups"][name] for name in names}}
        revision = digest(payload | {k: row[k] for k in fields})
        required, count = ROUTES[key]
        packs, marks = marked_packs(doc, row, revision)
        units, roster = predicates(packs)
        sizes = Counter(slot[0] for slot in roster)
        check(list(sizes.values()) == [40] * 8
              and len(units) == count, f"pack or predicate count {key}")
        minimum = sum(min(map(len, choices)) for choices in units.values())
        check(minimum == required, f"required deaths {key}")
        plan = dict(pack_count=len(packs), pack_sizes=list(sizes.values()),
                    group_count=sum(len(p["groups"]) for p in packs), planned_primaries=len(roster),
                    minimum_target_deaths=minimum, max_withdrawals=len(roster)-minimum,
                    role_counts=dict(Counter(roster.values())), pacts=sum(g == "pact" for _, g in units),
                    marked_groups=len(marks), marked_primaries=4*len(marks), route_sha256=revision,
                    fixture_draw=marks, resolved_sha256=digest(packs))
        if fixture:
            row["plan"] = plan
        else:
            check(digest(row["plan"]) == digest(plan), f"stale objective plan, draw or hash {key}")
        layouts[key] = packs
        plans.append(plan)
    check(used == set(doc["groups"]), "unused group")
    return layouts, plans
