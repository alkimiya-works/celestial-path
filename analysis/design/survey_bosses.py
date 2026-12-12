"""Check the boss draft against both 2.06.1 archives, or inspect named alternatives."""

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
import os
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[2]
DRAFT = ROOT / "design" / "data" / "bosses.json"
ARCHIVES = {"base": "0008/0.pamt", "dlc_01": "dlc/dlc_01/0008/0.pamt"}
SCREEN = ("_isHirable", "_ownedMercenaryCharacterInfo", "_mercenaryInfo", "_vehicleInfo")
COMBAT_FIELDS = ("_aiScriptPathHash", "_characterGamePlayDataName", "_gamePlayTriggerZone",
                 "_isHudHpEnabled", "_isShowHpWhenFocusActor", "_characterScale",
                 "_statusGroupInfo", "_equipInfo")


def activate():
    sys.dont_write_bytecode = True
    if sys.version_info[:2] != (3, 14):
        raise ValueError("Use the existing Python 3.14 CDMW environment")
    scripts = Path.home() / ".agents" / "skills" / "cd-moding" / "scripts"
    sys.path.insert(0, os.environ.get("CD_MODING_SCRIPTS") or str(scripts))
    import cdmw_env

    package = os.environ.get("CDMW_ROOT") or cdmw_env.TOOLS / "cdmw-alpha8"
    info = cdmw_env.activate(package)
    if info["version"] != "0.12.0-alpha.8":
        raise ValueError(f"Unexpected CDMW version: {info['version']}")
    print(f"Python {sys.version.split()[0]}, CDMW {info['version']}")


def table_prefix(stem, source):
    suffix = "" if source == "base" else "." + source
    return "gamedata/binarystaticinfo__/bin/" + stem + suffix


def table(entries, stem, source):
    from cdmw.core.archive_extraction import read_archive_entry_data
    from cdmw.core import static_table_records as st

    prefix = table_prefix(stem, source)
    header, body = (read_archive_entry_data(entries[prefix + ext])[0]
                    for ext in (".staticinfoheader", ".staticinfobody"))
    decoded = st.decode_static_table(st.require_table_kind(stem), header, body, member_rules={})
    if decoded.refused:
        raise ValueError(f"{source} {stem}: {len(decoded.refused)} refused rows")
    return decoded.records, body


def scan(game, names):
    from cdmw.core.archive_format import parse_archive_pamt

    hits = defaultdict(dict)
    identities = defaultdict(set)
    for source, path in ARCHIVES.items():
        entries = {e.path.replace("\\", "/").lower(): e for e in parse_archive_pamt(game / path)}
        profile_prefix = table_prefix("mercenaryinfo", source)
        if profile_prefix + ".staticinfobody" in entries:
            profiles, _ = table(entries, "mercenaryinfo", source)
            if any(p.key == 0xFF for p in profiles):
                raise ValueError(f"{source}: apparent unset reference resolves to a mercenary profile")
            print(f"{path}: {len(profiles)} mercenary profiles, none at the all-ones byte")
        elif profile_prefix + ".staticinfoheader" in entries:
            print(f"{path}: mercenaryinfo header only, profile membership unresolved")
        else:
            print(f"{path}: mercenaryinfo missing, profile membership unresolved")
        knowledge, _ = table(entries, "knowledgeinfo", source)
        labels = {r.key: r.name for r in knowledge}
        count_knowledge = len(knowledge)
        del knowledge
        rows, body = table(entries, "characterinfo", source)
        counts = Counter()
        for row in rows:
            identities[row.key].add(row.name)
            fields = {f.name: f.value for f in row.fields}
            editor = fields["_characterEditName"]
            counts["boss"] += row.name.startswith("Boss_")
            counts["middle"] += row.name.startswith("MiddleBoss_")
            counts["elite"] += "_Elite_" in editor
            counts["abyss"] += "abyss" in row.name.lower()
            if row.name not in names:
                continue
            sources = hits[row.name]
            if source in sources:
                raise ValueError(f"{source}: ambiguous name {row.name}")
            sources[source] = {
                "key": row.key,
                "digest": sha256(memoryview(body)[row.start:row.end]).digest(),
                "combat": {k: fields[k] for k in COMBAT_FIELDS},
                "knowledge": labels.get(fields["_knowledgeInfo"]),
                "editor": editor,
                "nativeType": fields.get("nativeType", fields.get("_nativeType")),
                **{k: fields[k] for k in ("_spawnActorType", "_isBlocked", *SCREEN)},
            }
        print(f"{path}: {len(rows)} character + {count_knowledge} knowledge rows, 0 refused. "
              f"Boss_ {counts['boss']}, MiddleBoss_ {counts['middle']}, "
              f"editor Elite {counts['elite']}, name contains Abyss {counts['abyss']}")
        del rows, body
    return hits, identities


def check_draft(draft):
    picks = draft["candidates"]
    if draft["schema_version"] != 1 or draft["status"] != "pending_playtest":
        raise ValueError("Expected the provisional v1 design draft")
    if not 8 <= len(picks) <= 12:
        raise ValueError("Expected 8 to 12 candidates")
    for field in ("name", "display_name", "knowledge"):
        values = [p[field].casefold() for p in picks]
        if len(set(values)) != len(values) or not all(values):
            raise ValueError(f"Missing or duplicate {field}")
    for p in picks:
        low, high = p["tier_band"]
        if type(low) is not int or type(high) is not int or not 1 <= low <= high <= 5:
            raise ValueError(f"{p['name']}: invalid tier band")
        if not p["notes"].strip():
            raise ValueError(f"{p['name']}: missing field test")
    return picks


def compare(pick, hits, identities, screen):
    name = pick["name"]
    if sorted(hits) != sorted(pick["sources"]):
        raise ValueError(f"{name}: source mismatch, found {list(hits)}")
    keys = {h["key"] for h in hits.values()}
    if len(keys) != 1 or identities[next(iter(keys))] != {name}:
        raise ValueError(f"{name}: ambiguous identity across archives")
    for source, row in hits.items():
        if row["_spawnActorType"] not in (3, 5, 6) or row["_isBlocked"] != 0:
            raise ValueError(f"{source} {name}: ineligible spawn")
        if not row["editor"].endswith("_Boss_Monster_A") or row["nativeType"] == 4:
            raise ValueError(f"{source} {name}: reassess combat role")
        if (row["_isHirable"] or row["_ownedMercenaryCharacterInfo"] or row["_vehicleInfo"]
                or row["_mercenaryInfo"] != 0xFF):
            raise ValueError(f"{source} {name}: reassess hire, owner, mercenary or vehicle link")
        for field in ("_spawnActorType", "_isBlocked", "knowledge"):
            if row[field] != pick[field]:
                raise ValueError(f"{source} {name}: {field} changed")
        for field in (*SCREEN, "nativeType"):
            if row[field] != screen[field]:
                raise ValueError(f"{source} {name}: {field} changed")
    if len(hits) == 1:
        comparison = "single source"
    elif len({r["digest"] for r in hits.values()}) == 1:
        comparison = "identical row bytes"
    else:
        comparison = "different row bytes"
        base, dlc = hits["base"]["combat"], hits["dlc_01"]["combat"]
        changed = [k for k in COMBAT_FIELDS if base[k] != dlc[k]]
        comparison += ", combat fields changed: " + (", ".join(changed) or f"none of {len(COMBAT_FIELDS)}")
    print(f"{name}: {', '.join(hits)} | {comparison} | {pick['knowledge']}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--game", type=Path, help="game root (or set CRIMSON_DESERT_EXE)")
    parser.add_argument("--inspect", nargs="+", metavar="NAME", help="inspect exact internal names")
    args = parser.parse_args()
    game = args.game
    if game is None:
        exe = os.environ.get("CRIMSON_DESERT_EXE")
        if not exe:
            parser.error("supply --game or CRIMSON_DESERT_EXE")
        game = Path(exe).parent.parent
    activate()
    if args.inspect:
        hits, _ = scan(game, set(args.inspect))
        for name in args.inspect:
            for source in ARCHIVES:
                row = hits[name].get(source)
                fields = {k: v for k, v in row.items() if k not in ("digest", "key", "combat")} if row else None
                print(name, source, json.dumps(fields, ensure_ascii=True))
        return
    draft = json.loads(DRAFT.read_text(encoding="utf-8"))
    picks = check_draft(draft)
    hits, identities = scan(game, {p["name"] for p in picks})
    for pick in picks:
        compare(pick, hits[pick["name"]], identities, draft["shared_screen"])
    print(f"Verified {len(picks)} distinct character names against both archives.")


if __name__ == "__main__":
    try:
        main()
    except (KeyError, ValueError, OSError) as exc:
        sys.exit(f"Survey failed: {exc}")
