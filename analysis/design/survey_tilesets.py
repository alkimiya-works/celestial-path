"""Check the proposed map pool and optionally re-survey CDMW tables and level paths."""

import argparse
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


def require(ok, message):
    if not ok:
        raise ValueError(message)


def check_design(draft):
    require(draft["schema_version"] == 1 and draft["status"] == "pending_playtest"
            and draft["field"] == "RoguelikeField" and draft["game_patch"] == "2.06.1", "Unexpected draft")
    require(draft["coordinates"] == dict(world="rootlevel", axes="XYZ", up="Y", decimals=3), "Coordinate system")
    sites, survey = draft["sites"], draft["survey"]
    require(5 <= len(sites) <= 8 and {s["kind"] for s in sites} == {"abyss", "ruins", "field", "stronghold"},
            "Pool size or coverage")
    require(survey["layout"] == "player_relative_ring"
            and (survey["pack_count"], survey["pack_size"], survey["interval_ms"]) == (3, 4, 150), "Setup")
    for key in ("id", "name", "node", "region"):
        require(len({s[key] for s in sites}) == len(sites), f"Repeated {key}")
    require(len({tuple(s["entry"]["xyz_m"]) for s in sites}) == len(sites), "Duplicate landing")
    bosses = json.loads((DATA / "bosses.json").read_text("utf-8"))["candidates"]
    bands = {b["name"]: b["tier_band"] for b in bosses}
    for site in sites:
        tag, entry, trial = site["id"], site["entry"], site["trial"]
        point = entry["xyz_m"]
        require(len(point) == 3 and all(math.isfinite(x) for x in point) and site["hold"], tag)
        require(POSITION[entry["table"]] == entry["field"], tag)
        require(trial["objective"] in {"purge", "hunt", "twisted_chronicle"}, tag)
        low, high = bands[trial["boss"]]
        require(low <= trial["tier"] <= high, tag)
        r, s = trial["radius_m"], trial["spread_m"]
        require(9 <= r <= 16 and 1.5 <= s <= 5 and r - s >= 6 and r + s <= 20, tag)
        q = trial["playable_radius_estimate_m"]
        opening = survey["opening_drift_m"] + r + s
        require(q >= opening + 4, f"{tag}: opening lacks the proposed 4 m retreat")
        outer = q + survey["player_overrun_m"]
        packs = r + s + survey["pack_runout_m"]
        boss = survey["boss_forward_m"] + trial["boss_runout_m"]
        require(math.ceil(outer + max(packs, boss)) == trial["survey_radius_m"], f"{tag}: survey radius")
        print(f"{tag}: opening {opening:g}, play {q}, pack {outer + packs:g}, boss {outer + boss:g} m")
    return sites


def check_inputs(sites):
    """Read four compact JSON lines so pending proposals need no local checkout."""
    objectives, tiers, modifiers, rewards = [json.loads(sys.stdin.readline()) for _ in range(4)]
    recipes = {o["id"]: o for o in objectives["objectives"]}
    default = tiers["shared"]["layout"]
    for site in sites:
        trial = site["trial"]
        t = trial["tier"]
        tier, = [row for row in tiers["tiers"] if row["tier"] == t]
        require(trial["boss"] in tier["candidates"], site["id"])
        roster = recipes[trial["objective"]]["packs"]
        require(len(roster) == 3 and all(sum(map(len, p.values())) == 4 for p in roster), site["id"])

        def options(slot, quota, field):
            if quota == 0:
                return [(None, default[field])]
            require(quota == 1, "Unexpected modifier quota")
            return [(mod["id"], value) for mod in modifiers["modifiers"]
                    if mod["slot"] == slot and mod["set"] == field for value in mod["values_by_tier"][t - 1]]

        r, s = trial["radius_m"], trial["spread_m"]
        prefixes = options("prefix", tier["prefixes"], "radius_m")
        suffixes = options("suffix", tier["suffixes"], "spread_m")
        require(any((a, b) == (r, s) and [p, q] not in modifiers["selection"]["excluded_pairs"]
                    for (p, a), (q, b) in product(prefixes, suffixes)), site["id"])
        risk = "higher" if r == 9 or r - s == 6 or r + s == 20 else "standard"
        offer, = [o for o in rewards["offers"] if o["tier"] == t and o["risk"] == risk]
        require(offer["reward_band"] == tier["reward_band"], site["id"])
        print(site["id"], t, risk, offer[trial["objective"]]["item"])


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


def survey(game, draft, sites):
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
        "characterinfo": {s["trial"]["boss"] for s in sites},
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
    parser.add_argument("--inputs", action="store_true", help="check objectives, tiers, modifiers and rewards on stdin")
    parser.add_argument("--archives", action="store_true", help="also check local game archives with CDMW alpha.8")
    args = parser.parse_args()
    draft = json.loads((DATA / "tilesets.json").read_text("utf-8"))
    sites = check_design(draft)
    if args.inputs:
        check_inputs(sites)
    if args.archives:
        exe = os.environ.get("CRIMSON_DESERT_EXE")
        if not exe:
            parser.error("set CRIMSON_DESERT_EXE to locate the archives")
        survey(Path(exe).parent.parent, draft, sites)
    print(f"Checked {len(sites)} candidates. All require live verification.")


if __name__ == "__main__":
    main()
