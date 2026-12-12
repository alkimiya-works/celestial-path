"""Check the proposed map pool and optionally re-survey CDMW tables and level paths."""

import argparse
from base64 import b64decode
from collections import Counter
from copy import deepcopy
from hashlib import sha1
from itertools import product
import json
import math
import os
from pathlib import Path
import struct
import sys

HERE = Path(__file__).resolve().parent
DESIGN = HERE.parents[1] / "design"
DATA = DESIGN / "data"
GATE = "gimmickgateinfo"
STAGE = "stageinfo"
LEVEL = "levelinfo"
POSITION = {GATE: "_position", STAGE: "_sequencerDesc._spawnPosition", LEVEL: "_teleportTransform"}
QUESTS = {
    "Quest_Node_Crim_DesolateStoneAltar_Ogre_Boss", "Quest_Node_Her_IcemoorCastleRuins_Block",
    "Quest_Node_Her_SunrisePlainBanditCamp_I_Reoccupation", "Quest_Node_Crim_RedMountainFort_Reoccupation",
}
LEVELS = {
    "base": (
        "levelsequencerspawn_faction_m11_m05", "quest_node_her_icemoorcastleruins_block",
        "reblockading_node_crim_redmountainfort", "castlegrant_node_crim_redmountainfort_0001_phase00_00",
        "abyssisland_0089_phase00_00", "abyssbridge_0089_phase00_00", "abyssisland_0009_phase00_00",
        "abyssbridge_0009_phase00_00", "abyssisland_story_0009_phase01_00",
    ),
    "dlc_01": ("gate_redmountainfort_0001_phase00_00", "castlegrant_node_crim_redmountainfort_0001_phase05_00"),
}
ALTERNATES = {"purge": "crossroads", "hunt": "dispatch", "twisted_chronicle": "broken_ranks"}
# Exact Git blobs at the review commits linked in TILESETS.md. Preserve order and role changes even
# when two rosters have identical dimensions. These are input checks, never a live approval token.
BLOBS = {
    "objectives": "54ce5155a04ad1ffa173c525c36f6a598ab54e58",
    "tiers": "914991bba86a20d79e10e7462c0056625f2dcdbd",
    "modifiers": "4917b1e421354bc78fc36ad862f9995c7ef4a07c",
    "rewards": "ea865ab64c040412668b2fb07008b04d7e3157c0",
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read_input(name):
    raw = b64decode(sys.stdin.readline().strip(), validate=True)
    digest = sha1(b"blob %d\0" % len(raw) + raw).hexdigest()
    require(digest == BLOBS[name], f"Missing or stale {name} input")
    return json.loads(raw)


def fits(trial, survey, distance, movement, *, boss=False):
    """Necessary radial test only. Distance is measured at the handoff, from the settled entry."""
    reach = (survey["boss_forward_m"] + trial["boss_runout_m"] if boss else
             trial["radius_m"] + trial["spread_m"] + survey["pack_runout_m"])
    return (0 <= distance <= trial["playable_radius_estimate_m"]
            and 0 <= movement <= survey["request_drift_m"]
            and distance + movement + reach <= trial["survey_radius_m"])


def check_design(draft):
    require(draft["schema_version"] == 2 and draft["status"] == "pending_playtest"
            and draft["field"] == "RoguelikeField" and draft["game_patch"] == "2.06.1", "Unexpected draft")
    require(draft["coordinates"] == dict(world="rootlevel", axes="XYZ", up="Y", decimals=3), "Coordinate system")
    require(draft["admission"] == dict(minimum_active_s=300, preferred_faced=[100, 300], live_allowlist=[]),
            "No live admission")
    sites, survey = draft["sites"], draft["survey"]
    require(len(sites) == 7 and {s["kind"] for s in sites} == {"abyss", "ruins", "field", "stronghold"},
            "Pool size or coverage")
    require(survey == dict(layout="player_relative_ring", active_encounters=1, primary_limit_per_encounter=12,
                           interval_ms=150, request_drift_m=4, pack_runout_m=4, boss_forward_m=10), "Setup")
    for key in ("id", "name", "node", "region"):
        require(len({s[key] for s in sites}) == len(sites), f"Repeated {key}")
    require(len({tuple(s["entry"]["xyz_m"]) for s in sites}) == len(sites), "Duplicate landing")
    bosses = json.loads((DATA / "bosses.json").read_text("utf-8"))["candidates"]
    by_name = {b["name"]: b for b in bosses}
    for site in sites:
        tag, entry, trial = site["id"], site["entry"], site["trial"]
        point = entry["xyz_m"]
        require(len(point) == 3 and all(math.isfinite(x) for x in point) and site["hold"], tag)
        require(POSITION[entry["table"]] == entry["field"], tag)
        require(entry["sources"] == (["base", "dlc_01"] if entry["table"] == LEVEL else ["base"]), tag)
        boss = by_name[trial["boss"]]
        low, high = boss["tier_band"]
        require(boss["sources"] == ["base", "dlc_01"] and low <= trial["tier"] <= high, tag)
        expected = ["normal", ALTERNATES[trial["objective"]]]
        require([x["variant"] for x in trial["schedules"]] == expected, f"{tag}: schedule mismatch")
        for route in trial["schedules"]:
            require(route["site_approval"] == "hold" and route["reward_proof"] == dict(material=None, socket=None),
                    f"{tag}: unverified approval")
        r, s = trial["radius_m"], trial["spread_m"]
        require(9 <= r <= 16 and 1.5 <= s <= 5 and r - s >= 6 and r + s <= 20, tag)
        risk = "higher" if r == 9 or r - s == 6 or r + s == 20 else "standard"
        require(trial["risk"] == risk, f"{tag}: risk")
        q, w, move = trial["playable_radius_estimate_m"], trial["survey_radius_m"], survey["request_drift_m"]
        require(q >= move + r + s + 4 and trial["boss_runout_m"] > 0, f"{tag}: no retreat")
        packs = r + s + survey["pack_runout_m"]
        final = survey["boss_forward_m"] + trial["boss_runout_m"]
        require(math.ceil(q + move + max(packs, final)) == w, f"{tag}: survey radius")
        for last in (False, True):
            require(fits(trial, survey, q, move, boss=last), tag)
            require(not fits(trial, survey, q + 1, move, boss=last), f"{tag}: outside start")
            require(not fits(trial, survey, q, 2 * move, boss=last), f"{tag}: excess motion")
    return sites


def check_pair(trial, tiers, modifiers):
    t = trial["tier"]
    tier, = [row for row in tiers["tiers"] if row["tier"] == t]
    require(trial["boss"] in tier["candidates"], "Wrong tier boss")

    def options(slot, quota, field):
        if quota == 0:
            return [(None, tiers["shared"]["layout"][field])]
        require(quota == 1, "Unexpected modifier quota")
        return [(mod["id"], value) for mod in modifiers["modifiers"]
                if mod["slot"] == slot and mod["set"] == field for value in mod["values_by_tier"][t - 1]]

    prefixes = options("prefix", tier["prefixes"], "radius_m")
    suffixes = options("suffix", tier["suffixes"], "spread_m")
    pair = trial["radius_m"], trial["spread_m"]
    legal = [(p, q) for (p, a), (q, b) in product(prefixes, suffixes)
             if (a, b) == pair and [p, q] not in modifiers["selection"]["excluded_pairs"]]
    require(len(legal) == 1, f"Illegal or ambiguous layout {t} {pair}")
    return tier["reward_band"]


def offset(r, s, n, m, pack, member, yaw):
    a = yaw + math.tau * pack / n
    b = a + math.tau * member / m
    return r * math.sin(a) + s * math.sin(b), r * math.cos(a) + s * math.cos(b)


def screen_fight(packs, trial, survey):
    """Walk request order under three synthetic traces. Positive Z points away from the entry."""
    n = len(packs)
    require(n in (2, 3), "Unknown pack count")
    m = len(packs[0])
    require(m in (3, 4) and all(len(p) == m for p in packs), "Uneven or unknown shape")
    require(n * m <= survey["primary_limit_per_encounter"], "Too many simultaneous primaries")
    r, s = trial["radius_m"], trial["spread_m"]
    q, w, drift = trial["playable_radius_estimate_m"], trial["survey_radius_m"], survey["request_drift_m"]
    # From rest, from half radius with a quarter-turn, and toward the rim with a half-turn.
    for start, move, turn in ((0, 0, 0), (q / 2, drift, math.pi / 2), (q, drift, math.pi)):
        require(fits(trial, survey, start, move), "Unsafe handoff")
        radii = []
        for p, j in product(range(n), range(m)):
            fraction = (p * m + j) / (n * m - 1)
            x, z = offset(r, s, n, m, p, j, fraction * turn)
            radii.append(math.hypot(x, z))
            extent = math.hypot(x, start + move * fraction + z)
            require(extent + survey["pack_runout_m"] <= w + 1e-8, "Request outside survey")
        inner = r - s if m == 4 else math.sqrt(r * r + s * s - r * s)
        require(math.isclose(min(radii), inner) and math.isclose(max(radii), r + s), "Wrong ring radii")
    # Rotation alone can stack member zero of pack two on member zero of pack one.
    first = offset(r, s, n, m, 0, 0, 0)
    second = offset(r, s, n, m, 1, 0, -math.tau / n)
    require(math.dist(first, second) < 1e-8, "Lost overlap regression")
    return f"{n}x{m}"


def check_route(trial, variant, survey, obj, tiers):
    identity = trial["objective"], variant
    routes, recipes = obj["objectives"], obj["encounters"]
    if variant != "normal":
        routes = obj["alternates"]["routes"]
        recipes = recipes | obj["alternates"]["encounters"]
    route, = [x for x in routes if (x["id"], x.get("variant", "normal")) == identity]
    summary, = [x for x in tiers["routes"] if (x["id"], x["variant"]) == identity]
    plan, chapters = route["plan"], route["schedule"]
    require(len(chapters) == 4 and all(chapters), "Incomplete schedule")
    shapes, roles = Counter(), Counter()
    groups = targets = 0
    for chapter in chapters:
        for name in chapter:
            recipe = recipes[name]
            rule, packs = obj["rules"][recipe["rule"]], recipe["packs"]
            shapes[screen_fight(packs, trial, survey)] += 1
            groups += len(packs)
            lookup = {a: role for role, aliases in rule["roles"].items() for a in aliases}
            local = Counter(lookup[a] for pack in packs for a in pack)
            roles.update(local)
            counts = [local[k] for k in rule["targets"]]
            targets += min(counts) if rule["match"] == "any" else sum(counts)
    require(roles == plan["role_counts"] and roles.total() == plan["planned_primaries"]
            and targets == plan["minimum_target_deaths"] and roles.total() - targets == plan["max_withdrawals"],
            f"Role totals {identity}")
    require(shapes == Counter(summary["encounters_by_shape"]) and groups == summary["pack_count"]
            and shapes.total() == plan["encounters"] == summary["encounters"], f"Ordered layout {identity}")
    seconds = round((targets - obj["alternates"]["stress"]["pre_contact_deaths"]) * 1.95 * 0.60, 2)
    require(seconds == summary["active_s"]["combined_stress"], f"Stress estimate {identity}")
    q, move = trial["playable_radius_estimate_m"], survey["request_drift_m"]
    for start in (q / 2, q):
        require(fits(trial, survey, start, move, boss=True), "Final placement beyond survey")
        for direction in (-1, 1):
            landing = abs(start + move + direction * survey["boss_forward_m"])
            require(landing + trial["boss_runout_m"] <= trial["survey_radius_m"], "Missing boss room")
    return Counter(fights=shapes.total(), packs=groups, slots=roles.total(), bosses=1,
                   stress_under_300=seconds < 300) + shapes


def check_editions(trial, band, rewards):
    """Return the two proposed families. Never fill either proof slot."""
    require(rewards["schema_version"] == 3 and not rewards["live_allowlist"]
            and rewards["field"] == "RoguelikeField" and rewards["trigger"] == "committed_boss_clear"
            and rewards["requests_per_encounter"] == 0 and rewards["requests_per_run"] == 1, "Reward gate")
    card, = [x for x in rewards["boss_cards"] if x["boss"] == trial["boss"]]
    row, = [x for x in rewards["weights_pct"] if (x["tier"], x["band"], x["risk"])
            == (trial["tier"], band, trial["risk"])]
    odds = row[trial["objective"]]
    require(len(odds) == 3 and min(odds) > 0 and sum(odds) == 100, "Invalid odds")
    excluded = {x["item"] for x in rewards["grant_fixtures"]}
    families = []
    for edition in ("material", "socket"):
        key = card[edition][trial["objective"]]
        family = rewards["families"][key]
        require(family["review"] == edition and not excluded.intersection(family["items"]), "Wrong edition")
        families.append(key)
    return families


def check_inputs(draft, obj, tiers, modifiers, rewards):
    require([x["schema_version"] for x in (obj, tiers, modifiers)] == [2, 2, 2], "Expected v2 schedules")
    survey = draft["survey"]
    require(obj["example_field"] == tiers["shared"]["field"] == draft["field"]
            and obj["shared"]["boss"]["count"] == tiers["shared"]["boss_count"] == 1, "Field or boss")
    for k in ("active_encounters", "primary_limit_per_encounter"):
        require(obj["shared"]["setup"][k] == tiers["shared"][k] == survey[k], k)
    for k in ("minimum_active_s", "preferred_faced"):
        require(obj["admission"][k] == tiers["shared"][k] == draft["admission"][k], k)
    totals = Counter()
    for site in draft["sites"]:
        trial = site["trial"]
        q = trial["playable_radius_estimate_m"]
        far = q + survey["request_drift_m"] + trial["radius_m"] + trial["spread_m"]
        print(site["id"], "opposite separation (opening / later, m)", far, "/", far + q)
        band = check_pair(trial, tiers, modifiers)
        for schedule in trial["schedules"]:
            variant = schedule["variant"]
            counts = check_route(trial, variant, survey, obj, tiers)
            totals.update(counts)
            label = f"{site['id']} {trial['objective']}/{variant} {band} {trial['risk']}"
            if rewards is not None:
                families = check_editions(trial, band, rewards)
                label += " " + "/".join(families) + " withheld"
                totals["editions"] += len(families)
            print(label, counts["fights"], "fights,", counts["slots"], "slots, hold")
    print("Ordered trials (shared geometry across base and DLC):", dict(totals))


def negatives(draft, inputs):
    """A held proposal is well formed. Invalid structure, stale evidence and invented proofs must fail."""
    cases = [
        (("radius_m",), 8), (("spread_m",), 5.5), (("survey_radius_m",), 25),
        (("playable_radius_estimate_m",), 13), (("boss",), "unknown"), (("tier",), 5),
        (("objective",), "unknown"), (("risk",), "higher"), (("schedules", 1, "variant"), "dispatch"),
        (("schedules", 0, "site_approval"), "approved"),
        (("schedules", 1, "reward_proof", "material"), True),
    ]

    def reject(fn, *args):
        try:
            fn(*args)
        except (KeyError, ValueError):
            return
        raise AssertionError(f"Invalid input accepted by {fn.__name__}")

    for path, value in cases:
        bad = deepcopy(draft)
        node = bad["sites"][0]["trial"]
        for key in path[:-1]:
            node = node[key]
        node[path[-1]] = value
        reject(check_design, bad)
    count = len(cases)
    trial = next(s["trial"] for s in draft["sites"] if s["id"] == "stone_altar")
    # A hypothetical obstruction truncates the useful survey. An entry fit cannot pass this handoff.
    short = trial | {"survey_radius_m": 44}
    require(fits(short, draft["survey"], 0, 4) and not fits(short, draft["survey"], 23, 4),
            "Missed unsafe transition")
    if inputs:
        obj, tiers, modifiers, rewards = inputs
        reject(check_pair, trial | {"radius_m": 14}, tiers, modifiers)
        reject(screen_fight, [[], []], trial, draft["survey"])
        reject(screen_fight, [["axe"] * 4, ["axe"] * 3], trial, draft["survey"])
        bad = deepcopy(obj)
        bad["objectives"][0]["schedule"][1].pop()
        reject(check_route, trial, "normal", draft["survey"], bad, tiers)
        count += 4
        if rewards is not None:
            bad = deepcopy(rewards)
            bad["families"]["scale"]["items"] = [bad["grant_fixtures"][0]["item"]]
            reject(check_editions, trial, "I", bad)
            reject(check_editions, trial, "II", rewards)
            count += 2
    print(count, "invalid inputs rejected. One reduced survey holds the second fight only.")


def fields(row):
    return {f.name: f.value for f in row.fields}


def position(row, body, table, st):
    if table == GATE:
        return struct.unpack("<3f", bytes.fromhex(fields(row)["_position"]))
    if table == LEVEL:
        field = next(f for f in row.fields if f.name == POSITION[LEVEL])
        return struct.unpack("<10f", body[field.start:field.end])[:3]
    raw = body[row.start:row.end]
    members = st.read_compact_layout(raw, STAGE).members
    span, = [m.span for m in members if m.path == ("_sequencerDesc",) and m.name == "_spawnPosition"]
    return struct.unpack("<3f", raw[span.start:span.end])


def check_levels(game, source, path):
    from cdmw.core.archive_format import parse_archive_pamt

    level_path = path.replace("0008/", "0015/")
    files = parse_archive_pamt(game / level_path)
    root = "leveldata/bin__/rootlevel/"
    levels = {e.path.replace("\\", "/").lower() for e in files}
    print(level_path, len(files), "entries,", sum(p.startswith(root) and p.endswith(".palevel") for p in levels),
          "rootlevel files")
    for owner, names in LEVELS.items():
        for name in names:
            require((root + name + ".palevel" in levels) == (source == owner), f"Review {source} {name}")


def survey(game, draft, sites, actors):
    sys.path.insert(0, str(HERE))
    import survey_bosses as reader

    reader.activate()
    from cdmw.core import static_table_records as st
    from cdmw.core.archive_format import parse_archive_pamt

    gates = [s["entry"] for s in sites if s["entry"]["table"] == GATE]
    wanted = {
        "fieldinfo": {"MainField", draft["field"]},
        "regioninfo": {s["region"] for s in sites},
        "factionnode": {s["node"] for s in sites},
        "questinfo": QUESTS,
        "gimmickgateconnection": {e["connection"] for e in gates},
        "characterinfo": actors | {s["trial"]["boss"] for s in sites},
        **{t: {s["entry"]["record"] for s in sites if s["entry"]["table"] == t} for t in POSITION},
    }
    found = {t: {n: {} for n in names} for t, names in wanted.items()}
    points, nodes, samples = {}, {}, {}
    for source, path in reader.ARCHIVES.items():
        entries = {e.path.replace("\\", "/").lower(): e for e in parse_archive_pamt(game / path)}
        samples[source] = []
        for table, names in wanted.items():
            prefix = reader.table_prefix(table, source)
            if prefix + ".staticinfobody" not in entries:
                require(source == "dlc_01" and table in (GATE, "gimmickgateconnection")
                        and prefix + ".staticinfoheader" in entries, f"Unexpected missing body {prefix}")
                print(source, table, "header only")
                continue
            rows, body = reader.table(entries, table, source)
            print(source, table, len(rows), "rows, 0 refused")
            for row in rows:
                if table == "factionnode" and source == "base":
                    nodes[row.name] = struct.unpack("<3f", bytes.fromhex(fields(row)["_worldPosition"]))
                if table == STAGE and row.name.startswith("LevelSequencerSpawn_Faction_"):
                    samples[source].append(position(row, body, table, st))
                if row.name not in names:
                    continue
                copies = found[table][row.name]
                require(source not in copies, f"Duplicate {source} {row.name}")
                f = fields(row)
                copies[source] = f
                require(not f["_isBlocked"], f"Blocked {source} {row.name}")
                if table in POSITION:
                    points[source, row.name] = position(row, body, table, st)
                if table == STAGE:
                    require(f["_isFactionSequencer"] == 1, row.name)
                if table == "characterinfo":
                    require(f["_spawnActorType"] in (3, 5, 6), row.name)
            selected = {found[table][n][source]["_key"]: n for n in names if source in found[table][n]}
            require(all(selected.get(r.key, r.name) == r.name for r in rows), f"Ambiguous key in {table}")
            del rows, body
        main = found["fieldinfo"]["MainField"][source]
        run = found["fieldinfo"][draft["field"]][source]
        require(main["_levelName"] == run["_levelName"] and run["_disableGamePlayTrigger"] == 1
                and not run["_isSaveEnabled"] and not run["_enableAutoSpawn"], f"Field flags {source}")
        bounds = [struct.unpack("<2f", struct.pack("<Q", run[k]))
                  for k in ("_boundaryPositionMin", "_boundaryPositionMax")]
        print(source, "XZ boundaries", bounds)
        for site in sites:
            entry = site["entry"]
            row = found[entry["table"]][entry["record"]].get(source)
            if row:
                point = points[source, entry["record"]]
                require([round(x, 3) for x in point] == entry["xyz_m"], f"XYZ drift {entry['record']}")
                if entry["table"] != LEVEL:
                    require(row["_fieldInfo"] == main["_key"], entry["record"])
                if entry["table"] == GATE:
                    link = found["gimmickgateconnection"][entry["connection"]][source]
                    require(link["_destGateInfo"] == row["_key"], entry["connection"])
            margin = site["trial"]["survey_radius_m"]
            for x, lo, hi in zip(entry["xyz_m"][::2], *bounds):
                require(lo + margin < x < hi - margin, f"Outside {source} field bounds")
        check_levels(game, source, path)

    compare(sites, found, points, nodes, samples)


def compare(sites, found, points, nodes, samples):
    for table, names in found.items():
        for name, copies in names.items():
            require("base" in copies and len({f["_key"] for f in copies.values()}) == 1, f"Identity {name}")
            if table in ("questinfo", "characterinfo"):
                require(len(copies) == 2, f"Missing DLC copy of {name}")
            if len(copies) == 2:
                base, dlc = copies["base"], copies["dlc_01"]
                changed = sorted(k for k in base if k != "_staticInfoIndex" and base[k] != dlc[k])
                if changed and table not in ("questinfo", "characterinfo"):
                    print(name, "changed top-level values or lengths", changed)
    for site in sites:
        entry = site["entry"]
        name = entry["record"]
        require(list(found[entry["table"]][name]) == entry["sources"], f"Sources {name}")
        point = points["base", name]
        require(all(points[source, name] == point for source in entry["sources"]), f"XYZ override {name}")
        require(min(nodes, key=lambda n: math.dist(nodes[n], point)) == site["node"], f"Nearest node {name}")
        node = nodes[site["node"]]
        regions = found["regioninfo"][site["region"]]
        copies = found["factionnode"][site["node"]]
        for f in regions.values():
            require(not f["_isTown"] and not f["_isNonePlayZone"], site["region"])
            require((f["_knowledgeInfo"] == copies["base"]["_knowledgeInfo"]) == (site["id"] != "sunrise"),
                    f"Region link {name}")
        for source, f in copies.items():
            require(f["_fieldInfo"] == found["fieldinfo"]["MainField"][source]["_key"], site["node"])
            for k in ("_worldPosition", "_knowledgeInfo"):
                require(f[k] == copies["base"][k], f"Node drift {name}")
        print(site["id"], "region", list(regions), "node", list(copies),
              "XZ / delta Y", round(math.dist(point[::2], node[::2]), 1), round(point[1] - node[1], 1))
        for source, pts in samples.items():
            heights = [p[1] for p in pts if math.dist(p, point) < 25]
            if heights:
                print(source, len(heights), "faction spawns within 25 m, Y", min(heights), max(heights))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", action="store_true", help="read pinned objectives, tiers and modifiers on stdin")
    parser.add_argument("--rewards", action="store_true", help="also read the separate v3 reward draft")
    parser.add_argument("--negative", action="store_true", help="exercise malformed data and false approvals")
    parser.add_argument("--archives", action="store_true", help="also check local game archives with CDMW alpha.8")
    args = parser.parse_args()
    if args.rewards and not args.inputs:
        parser.error("--rewards requires --inputs")
    draft = json.loads((DATA / "tilesets.json").read_text("utf-8"))
    sites = check_design(draft)
    inputs = None
    actors = set()
    if args.inputs:
        inputs = [read_input(k) if k != "rewards" or args.rewards else None for k in BLOBS]
        check_inputs(draft, *inputs)
        actors.update(inputs[0]["actors"].values())
    if args.negative:
        negatives(draft, inputs)
    if args.archives:
        exe = os.environ.get("CRIMSON_DESERT_EXE")
        if not exe:
            parser.error("set CRIMSON_DESERT_EXE to locate the archives")
        survey(Path(exe).parent.parent, draft, sites, actors)
    print(f"Checked {len(sites)} candidates. All require live verification.")


if __name__ == "__main__":
    try:
        main()
    except (KeyError, ValueError) as exc:
        sys.exit(f"Invalid survey input: {exc}")
