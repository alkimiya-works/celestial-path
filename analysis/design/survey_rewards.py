"""Check the archived review criteria offline. A new CDMW survey requires explicit --game."""

import argparse
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from survey_bosses import ARCHIVES, ROOT, activate, table, table_prefix
from check_rewards import check_all, inputs

SCALE = "Item_gimmick_snake_boss_scales_01"
PART = "Item_gimmick_attach_mechanical_powerplant_0001"
CELL = "AbyssRuinsCreatureCore"
ART = "Abyss_Artifact"
CONTROL = "Spider_Poison"
STATS = ("DDD", "CriticalRate", "DPV")
RANKS = {stat: [f"Item_Stat_AbyssGear_{stat}_LV{i}" for i in (1, 2, 3)] for stat in STATS}
GEAR = [item for group in RANKS.values() for item in group]
# Ordered by rank, then stat. CDMW row after key and index, 2.06.1.
HASHES = dict(zip([SCALE, PART, CONTROL, *[n for group in zip(*RANKS.values()) for n in group]], [
    "9e27dc116565f32476080a172f5e5e8c092a998ee7ed3d97460bb9bbbd804782",
    "21b658d353621bd7d7821a9e8d53a4eb16514ffa781c108d06f0f0c1793f3b70",
    "d9952ac2ae93c3609f08b99e933813dc298e28bbcb15cc9b226e9b39d9b9d1eb",
    "d678aaa42f79b1e91c518a9be840247d885da849f335addd8cbbdd16a50a3baa",
    "7edf55ea4f1672812073cd714a05501758ad6475b034ebdfe81bd4caa3310d1c",
    "4bfc45ba8456583960fd52d9d6373871c97ab88dab6f2954be4d31372f8d79c0",
    "70cf386bc935272af396410baf6800a2eea7656911347846d3edb0a044dfc025",
    "03947c27e0d19d3f609901ccfb78e4c6984c22a93af382de4c289b5419f3c386",
    "e840c6abbdd0988ffd1dfc724caae2f2ec5c09ff68467ac3690452990936f0a1",
    "779c264c08e24e4dd558656bb24b2992c95d264f9e3b593e82d5bab586fdfd88",
    "2c5859798681f7035d5dab55fe2f6d9be5179ce13b8785025abf6960480f3621",
    "dc16eb8c1bd0a67c57d6b5abc440bc8f8d85a563a63e95e27eefc4ec288f733e",
], strict=True))


def fields(row):
    return {f.name: f.value for f in row.fields}


def unique(rows, name):
    hits = [r for r in rows if r.name.casefold() == name.casefold()]
    assert len(hits) == 1 and hits[0].name == name, f"Missing or ambiguous {name}"
    row = hits[0]
    assert sum(r.key == row.key for r in rows) == 1 and fields(row)["_isBlocked"] == 0, name
    return row


def layout(body, row, kind):
    from cdmw.core.static_table_records import read_compact_layout

    return read_compact_layout(body[row.start:row.end], kind, key_layout="indexed")


def members(data, wanted):
    """Read unsigned scalars only at the named member spans returned by CDMW."""
    result = defaultdict(dict)
    for member in data.members:
        if member.name in wanted:
            start, end = member.span.start, member.span.end
            assert end - start in (1, 2, 4, 8) and member.name not in result[member.path]
            result[member.path][member.name] = int.from_bytes(data.raw[start:end], "little")
    return result


def references(data, field):
    """Validate a counted list of 32-bit references inside a CDMW field span."""
    span = data.fields[field]
    values = [int.from_bytes(data.raw[i:i+4], "little") for i in range(span.start, span.end, 4)]
    assert span.end - span.start == 4 * len(values) and values[0] == len(values) - 1
    return values[1:]


def criteria(name):
    """Type, stack, charge and equipment hash presence recorded in the 2.06.1 survey."""
    if name == CONTROL:
        return 31, 99, 0, False
    if name in (SCALE, PART):
        return 103, 50, 2, False
    if name in GEAR:
        return 74, 50, 2, True
    raise ValueError(name)


def review_pool(draft):
    pool = [n for f in draft["families"].values() for n in f["items"]]
    assert len(pool) == 11 and set(pool) == HASHES.keys() - {CONTROL}
    assert "grant_fixtures" not in draft and CONTROL not in pool
    doc = (ROOT / "design/REWARDS.md").read_text("utf-8")
    for name in (*pool, CONTROL):
        kind, limit, charge, equipped = criteria(name)
        label = "nonzero" if equipped else "zero"
        assert f"| {kind} | {limit} | {charge} | {label} |" in doc
        assert len(bytes.fromhex(HASHES[name])) == 32
    assert "Knowledge 0/0" in doc and len(GEAR) == 9


def inspect_items(rows, body, source):
    keys = {}
    copper = unique(rows, "Money_Copper").key
    for name in HASHES:
        row = unique(rows, name)
        f = fields(row)
        data = layout(body, row, "iteminfo")
        index = data.fields["_staticInfoIndex"]
        assert data.fields["_key"].end == index.start
        assert sha256(data.raw[index.end:]).hexdigest() == HASHES[name], name
        assert (f["_itemType"], f["_maxStackCount"], f["_itemChargeType"],
                bool(f["_equipAbleHash"])) == criteria(name)
        assert f["_isRewardLootDrop"] == 1
        for flag in ("_knowledgeInfo", "_knowledgeObtainType", "_lookDetailMissionInfo", "_equipTypeInfo",
                     "_useImmediately", "_packedItemInfo", "_unpackedItemInfo", "_applyMaxStackCap",
                     "_isSaveGameDataAtUseItem", "_hideFromInventoryOnPopItem"):
            assert f[flag] == 0, (name, flag)
        assert bool(f["_isBlockedStoreSell"]) == (name in (PART, SCALE))
        assert bool(f["_isPreservedOnExtract"]) == (name == SCALE)
        if name in (PART, SCALE):
            prices = members(data, {"_itemInfoWrapper", "_price"})
            assert [v["_price"] for k, v in prices.items() if k[0] == "_priceList"
                    and v["_itemInfoWrapper"] == copper] == [1]
        keys[name] = row.key
    for name in (CELL, ART, "Ruby", "BlueStone", "Item_Rare_Collect_Mercury", "Item_Rare_Collect_Platinum"):
        f = fields(unique(rows, name))
        assert f["_knowledgeInfo"] and f["_knowledgeObtainType"] == 3
    assert fields(unique(rows, ART))["_isPreservedOnExtract"] == 1
    special = fields(unique(rows, "Item_Stat_AbyssGear_DDD_Special"))
    assert special["_maxStackCount"] == 1 and special["_maxEndurance"] == 100
    if source == "base":
        assert not any(r.name == "Leviathan_Scale" for r in rows)
    else:
        assert fields(unique(rows, "Leviathan_Scale"))["_knowledgeObtainType"] == 3
    return keys


def drop_lines(body, row):
    m = members(layout(body, row, "dropsetinfo"),
                {"_keyRaw", "_minValue", "_maxValue", "_percent", "_enchantLevel"})
    return [(v["_keyRaw"], v["_minValue"], v["_maxValue"], v["_percent"], v["_enchantLevel"])
            for path, v in m.items() if path[0] == "_list"]


def inspect_recipes(entries, source, item, drops, drop_body):
    knowledge, _ = table(entries, "knowledgeinfo", source)
    rows, body = table(entries, "multichangeinfo", source)
    by_key = {row.key: row for row in drops}
    groups = {}

    def recipe(name, inputs, result, level=0, gate=None, sealed=False):
        row = unique(rows, name)
        f = fields(row)
        assert f["_needKnowledgeInfo"] == (unique(knowledge, gate).key if gate else 0)
        assert bool(f["_isWithSealedItem"]) == sealed
        d = layout(body, row, "multichangeinfo")
        refs = members(d, {"_count", "_enchantLevel", "_itemInfo", "_itemGroupInfo"})
        fixed = [(v["_itemInfo"], v["_count"], v["_enchantLevel"]) for path, v in refs.items()
                 if path[0] == "_fixedMaterialDataList"]
        assert fixed == [(item[n], count, rank) for n, count, rank in inputs], name
        group = [(v["_itemGroupInfo"], v["_count"]) for path, v in refs.items()
                 if path[0] == "_recipeItemGroupInfoList"]
        out, = references(d, "_resultDropInfoList")
        target = by_key[out]
        assert not fields(target)["_isBlocked"]
        if result:
            assert drop_lines(drop_body, target) == [(item[result], 1, 1, 1_000_000, level)], name
        else:
            assert target.name == "DropSet_AbyssGear_Fusion_Lv3"
        return group

    helm = "Marni_Devotee_PlateArmor_Helm"
    assert not recipe(helm + "_9", [(helm, 1, 9), (SCALE, 1, 0), (ART, 1, 0)], helm, 10)
    assert not recipe("JumpUp_Boots_0", [("Item_Kuku_Pot_02", 1, 0), (PART, 3, 0),
                      ("Item_gimmick_puzzle_antumbra_tokamak_02_parts21", 1, 0)],
                      "JumpUp_Boots", 3, "Knowledge_king_JumpUp_Boots", True)
    assert not recipe("Item_Kuku_Pot_02_0", [("Item_Kuku_Pot", 1, 0), (CELL, 1, 0)],
                      "Item_Kuku_Pot_02", gate="Knowledge_Recipe_KuKu_Pot_Enhanced", sealed=True)
    assert not recipe("Deactived_Abyss_Artifact_0", [(CELL, 1, 0), ("Item_Rare_Collect_Mercury", 2, 0)],
                      "Deactived_Abyss_Artifact", gate="Knowledge_Recipe_Deactived_Abyss_Artifact")
    for stat, (one, two, three) in RANKS.items():
        gate = "Knowledge_Recipe_" + one
        gem = "BlueStone" if stat == "DPV" else "Ruby"
        group, = recipe(one + "_0", [(CELL, 1, 0), (gem, 1, 0)], one, gate=gate)
        assert group[1] == 1
        groups[stat] = group[0]
        for before, after in ((one, two), (two, three)):
            assert not recipe(after + "_0", [(before, 2, 0)], after, gate=gate)
    if source == "base":
        group_rows, group_body = table(entries, "itemgroupinfo", source)
        for stat, key in groups.items():
            group = "Defence" if stat == "DPV" else "Attack"
            assert unique(group_rows, f"ItemGroup_Material_Alchemy_{group}_Main").key == key
        fusion = recipe("Item_AbyssGear_Stat_Lv3_Box", [], None, gate="Knowledge_Abyssgear_First")
        stats = unique(group_rows, "ItemGroup_Equip_Stat_AbyssGear_Lv3")
        skills = unique(group_rows, "ItemGroup_Equip_Skill_AbyssGearLv3")
        assert fusion == [(stats.key, 1), (skills.key, 1)]
        accepted = references(layout(group_body, stats, "itemgroupinfo"), "_itemInfoList")
        assert all(item[n[2]] in accepted for n in RANKS.values())
    else:
        assert not any(r.name == "Item_AbyssGear_Stat_Lv3_Box" for r in rows)
    return groups


def inspect_supply(entries, source, item, drops, body):
    def lines(label, rolls, total):
        row = unique(drops, label)
        assert fields(row)["_dropRollCount"] == rolls and fields(row)["_totalDropRate"] == total
        return [v[:4] for v in drop_lines(body, row)]

    assert (item[SCALE], 1, 3, 700_000) in lines("DropSet_Operation_Explore_Del", 4, 6_300_000)
    # Zero rolls in the wrapper. Its quantity alone says nothing about encounter yield.
    assert (item[PART], 1, 1, 1_000_000) in lines(f"Item({PART},1)", 0, 1_000_000)
    assert (item[CELL], 1, 2, 1_000_000) in lines("DropSet_Operation_Explore_Dem", 4, 6_500_000)
    elite = lines("DropSet_Character_Elite_Grade1", 1, 1_991_000)
    assert (item[ART], 1, 1, 10_000) in elite
    for group in RANKS.values():
        assert (item[group[0]], 1, 1, 1_000) in elite
        for i, name in enumerate(group, 1):
            assert (item[name], 1, 1, 60_000) in lines(f"DropSet_AbyssGear_Stat_Lv{i}", 1, 1_000_000)
    assert lines("DropSet_AbyssGear_Fusion_Lv3", 1, 1_000_000) == [
        (item["Item_AbyssGear_Stat_Lv3_Box"], 1, 1, 480_000),
        (item["Item_AbyssGear_SKill_Lv3_Box"], 1, 1, 480_000),
        (item["Item_AbyssGear_Special_Box"], 4, 6, 40_000)]

    stores, stock_body = table(entries, "storeinfo", source)
    for stat in STATS:
        store = unique(stores, "Store_Dem_Witch" if stat == "DPV" else "Store_Crim_Witch")
        stock = members(layout(stock_body, store, "storeinfo"), {"_keyRaw", "_isStockBuyable", "_maxRefillCount"})
        ref = item["Recipe_" + RANKS[stat][0]]
        assert [stock[k[:-1]] for k, v in stock.items() if v.get("_keyRaw") == ref] == [
            {"_isStockBuyable": 1, "_maxRefillCount": 1}]
    actors, _ = table(entries, "gimmickinfo", source)
    for name in (PART, SCALE):
        assert fields(unique(actors, name.removeprefix("Item_")))["_convertItemInfo"] == item[name]


def survey(source, entries):
    rows, body = table(entries, "iteminfo", source)
    keys = inspect_items(rows, body, source)
    item = {r.name: r.key for r in rows if not fields(r)["_isBlocked"]}
    assert len(item) == sum(not fields(r)["_isBlocked"] for r in rows)
    if source == "base":
        cats, _ = table(entries, "categoryinfo", source)
        for name in (PART, SCALE, *GEAR):
            group = "Category_ElementalStones" if name in GEAR else "Category_Materials"
            assert unique(cats, group).key == fields(unique(rows, name))["_categoryInfo"]
        quest_category = unique(cats, "Category_QuestItems").key
        hires, _ = table(entries, "mercenaryinfo", source)
        assert not any(fields(r)["_recoveryCostItemInfo"] in keys.values() for r in hires)
    else:
        quest_category = fields(unique(rows, "Leviathan_Scale"))["_categoryInfo"]
        for kind in ("categoryinfo", "mercenaryinfo"):
            prefix = table_prefix(kind, source)
            assert prefix + ".staticinfoheader" in entries and prefix + ".staticinfobody" not in entries
    drops, body = table(entries, "dropsetinfo", source)
    groups = inspect_recipes(entries, source, item, drops, body)
    inspect_supply(entries, source, item, drops, body)
    missions, body = table(entries, "missioninfo", source)
    found = set()
    for row in missions:
        refs = members(layout(body, row, "missioninfo"), {"_haveCountItemInfo", "_popItemInfo"})
        found.update(value for ref in refs.values() for value in ref.values())
    assert item[CELL] in found and not found.intersection(keys.values())
    quests, body = table(entries, "questinfo", source)
    seen = {m.name for row in quests for m in layout(body, row, "questinfo").members
            if "iteminfo" in m.name.lower()}
    assert seen == {"_popItemInfoList"}, "Review additional quest references"
    print(f"{source}: {len(rows)} items, {len(drops)} sets. Refinement, crafting, sources and gates checked. "
          "Quest lists unresolved. No live admission.")
    return keys, groups, quest_category


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--game", type=Path, help="explicit game root for separate read-only archive research")
    game = parser.parse_args().game
    docs = inputs()
    check_all(docs)
    review_pool(docs["rewards"])
    if not game:
        print("Offline comparison only. Two materials, nine equipment candidates and one isolated control.")
        print("No archive rescan. Charge, knowledge, equipment, stacking and receipts remain held.")
        return
    activate()
    from cdmw.core.archive_format import parse_archive_pamt

    results = []
    for source, path in ARCHIVES.items():
        entries = {}
        for e in parse_archive_pamt(game / path):
            name = e.path.replace("\\", "/").lower()
            assert name not in entries, name
            entries[name] = e
        results.append(survey(source, entries))
    assert results[0] == results[1], "Identity, item row or reference differs between archives"
    print("Two materials and nine stat items match. Engineering control checked separately.")


if __name__ == "__main__":
    if not __debug__:
        sys.exit("Run without -O to enable checks.")
    main()
