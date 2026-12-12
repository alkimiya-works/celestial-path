"""Recheck the two 2.06.1 archives through CDMW. Read-only, no game process."""

import argparse
from collections import defaultdict
from hashlib import sha256
import json
import os
from pathlib import Path
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from survey_bosses import ARCHIVES, ROOT, activate, table, table_prefix

POISON = "Spider_Poison"
ORE = "SilverOre"
DROP = "DropSet_Animal_Poison_Common"
SOURCE = "Animal_Cobra_Wild_31515"
# 2.06.1 CDMW item rows excluding the key and table index.
DIGESTS = {
    POISON: "d9952ac2ae93c3609f08b99e933813dc298e28bbcb15cc9b226e9b39d9b9d1eb",
    "Tomato_Seed": "55c493d4abbfbbc2941e43ace6b8c2d5667fae98e9840c27e134ddedde148164",
    "Corn_seed": "c43d0b83af70c3008dcd56d5fc2cb0e7aed3d0022a82bef620f8a3f255b6eaa7",
    "cacao_Seed": "c6975e3e25e85aa5d0894ac18c4ce00cfe6bc16b32f814a34c6c2282a1c8307d",
    "Rubber_seed": "6b47724a070ef053328c2f0e4f07d28a72ceb70344fe213be40d40a17e1c7986",
}
# Seed -> farm reference, camp refill cap
SEEDS = {
    "Tomato_Seed": ("gimmick_camp_farm_tomato_01_seed", 2),
    "Corn_seed": ("gimmick_camp_farm_Corn_01_seed", 2),
    "cacao_Seed": ("gimmick_camp_farm_cacao_01_seed", 1),
    "Rubber_seed": ("gimmick_camp_farm_Rubber_01_seed", 1),
}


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


def inspect_items(rows, body, draft):
    assert draft["sources"] == list(ARCHIVES) and draft["reference_unit"] == "Money_Copper"
    specs = {m["name"]: m for m in draft["materials"]}
    assert len(specs) == len(draft["materials"]) and specs.keys() == DIGESTS.keys()
    excluded = [ORE, "Corn", "Tomato", "Cacao", "Item_Rare_Collect_Rubber", "IronStone", "Wood", "Leather"]
    items = {n: unique(rows, n) for n in [*specs, *excluded, "SmallAnimal_Poop"]}
    for name in excluded:
        f = fields(items[name])
        assert f["_knowledgeInfo"] and f["_knowledgeObtainType"] == 3, name

    slots = {}
    money = {unique(rows, n).key: n for n in ("Money_Copper", "Money_Camp_Money", "Money_Camp_Stone")}
    for name in [*specs, ORE]:
        row = items[name]
        data = layout(body, row, "iteminfo")
        prices = members(data, {"_price", "_itemInfoWrapper", "_symNo"})
        lines = [v for path, v in prices.items() if path[0] == "_priceList"]
        expected = {"Money_Copper": 135, "Money_Camp_Stone": 34} if name == ORE else {
            "Money_Copper": specs[name]["reference_price"]}
        if name == POISON:
            expected["Money_Camp_Money"] = 12
        assert len(lines) == len(expected) and all(p["_symNo"] == 0 for p in lines)
        assert {money[p["_itemInfoWrapper"]]: p["_price"] for p in lines} == expected, name
        f = fields(row)
        if name == ORE:
            assert f["_maxStackCount"] == 100
            continue
        assert f["_maxStackCount"] == specs[name]["max_stack"] >= specs[name]["cap"] > 1
        assert f["_itemType"] == 31 and f["_isRewardLootDrop"] == f["_discardable"] == 1
        for flag in ("_knowledgeInfo", "_knowledgeObtainType", "_lookDetailMissionInfo", "_equipTypeInfo",
                     "_equipAbleHash", "_useImmediately", "_isBlockedStoreSell", "_isHousingOnly",
                     "_isPreorderItem", "_isSaveGameDataAtUseItem", "_hideFromInventoryOnPopItem",
                     "_itemChargeType", "_packedItemInfo", "_unpackedItemInfo", "_applyMaxStackCap"):
            assert f[flag] == 0, (name, flag)
        index = data.fields["_staticInfoIndex"]
        assert data.fields["_key"].end == index.start
        assert sha256(data.raw[index.end:]).hexdigest() == DIGESTS[name], f"Reassess {name}"
        refs = members(data, {"_reserveSlotInfo"})
        slots[name] = {v["_reserveSlotInfo"] for v in refs.values()}

    for category in {fields(items[n])["_categoryInfo"] for n in specs}:
        peers = (fields(row) for row in rows)
        peers = [p for p in peers if p["_categoryInfo"] == category and p["_itemType"] == 31
                 and p["_maxStackCount"] > 1 and not p["_isBlocked"]]
        assert all(p["_deleteByGimmickUnlock"] == p["_enableEquipInCloneActor"] == 1 for p in peers)
        print(f"{len(peers)} peers share the two flags with",
              *(n for n in specs if fields(items[n])["_categoryInfo"] == category))
    return items, money, slots


def inspect_stores(rows, body, items, money, source):
    wanted = {items[n].key: n for n in [*DIGESTS, ORE]}
    expected = {("Store_Her_Ore", ORE): 2}
    expected.update({("Store_Camp_Seed", n): refill for n, (_, refill) in SEEDS.items()})
    if source == "base":
        expected.update({("Store_Her_Grocery", "Tomato_Seed"): 2, ("Store_Del_Grocery", "Corn_seed"): 2,
                         ("Store_Del_Grocery", "cacao_Seed"): 1, ("Store_Var_Grocery", "Rubber_seed"): 1})
    matches = {}
    for row in rows:
        stock = members(layout(body, row, "storeinfo"),
                        {"_keyRaw", "_isStockBuyable", "_isStockSellable", "_maxRefillCount",
                         "_minPricePercent", "_maxPricePercent"})
        for path, entry in stock.items():
            name = wanted.get(entry.get("_keyRaw"))
            if path[0] == "_stockDataList" and name:
                assert name != POISON, f"Recheck direct stock in {row.name}"
                if (row.name, name) in expected:
                    assert (row.name, name) not in matches
                    matches[row.name, name] = stock[path[:-1]]
    for (store, name), refill in expected.items():
        assert money[fields(unique(rows, store))["_exchangeItemInfoForBuy"]] == "Money_Copper"
        line = matches[store, name]
        assert line["_isStockBuyable"] == 1 and line["_isStockSellable"] == 0
        assert line["_maxRefillCount"] == refill
        assert line["_minPricePercent"] == line["_maxPricePercent"] == 1_000_000


def inspect_drops(rows, body, items, source):
    # A raw stock/drop key is not a typed reference. Track cross-table collisions.
    collisions = {n for n in DIGESTS if any(r.key == items[n].key for r in rows)}
    assert collisions == (SEEDS.keys() - ({"Rubber_seed"} if source == "base" else set()))
    print("Drop-set row keys overlap these item keys:", ", ".join(sorted(collisions)))
    sets = {POISON: (DROP, 2, 4), ORE: ("DropSet_SilverOre", 1, 3)}
    sets.update({name: ("DropSet_" + name, 1, 1) for name in SEEDS})
    for name, (label, low, high) in sets.items():
        row = unique(rows, label)
        f = fields(row)
        assert f["_dropRollCount"] == 1 and f["_rollDiceSkipRate"] == 0 and f["_totalDropRate"] == 1_000_000
        data = members(layout(body, row, "dropsetinfo"),
                       {"_keyRaw", "_minValue", "_maxValue", "_percent", "_playerConditionInfo",
                        "_ownerConditionInfo", "_gimmickCachedTargetConditionInfo"})
        assert list(data) == [("_list", 0)]
        line = data["_list", 0]
        assert line["_keyRaw"] == items[name].key and line["_percent"] == 1_000_000
        assert (line["_minValue"], line["_maxValue"]) == (low, high)
        assert all(not v for k, v in line.items() if k.endswith("ConditionInfo"))
    chest = unique(rows, "DropSet_ChestItem_0005")
    lines = members(layout(body, chest, "dropsetinfo"), {"_keyRaw", "_minValue", "_maxValue", "_percent"})
    for name in SEEDS:
        assert [(v["_minValue"], v["_maxValue"], v["_percent"]) for v in lines.values()
                if v["_keyRaw"] == items[name].key] == [(1, 2, 50_000)]
    return unique(rows, DROP)


def inspect_uses(entries, source, items):
    rows, body = table(entries, "gimmickinfo", source)
    for name, (farm, _) in SEEDS.items():
        assert fields(unique(rows, farm))["_convertItemInfo"] == items[name].key
    rows, body = table(entries, "multichangeinfo", source)
    recipes = [("Poison_Arrow_0", POISON, 1), ("Item_Chocolate_0", "Cacao", 5),
               ("Item_gimmick_foodstorage_0002_0", "Item_Rare_Collect_Rubber", 3)]
    if source == "dlc_01":
        recipes.append(("Jellyfish_Salad", "Food_JellyFish", 1))
    for recipe, ingredient, count in recipes:
        row = unique(rows, recipe)
        assert fields(row)["_needKnowledgeInfo"]
        refs = members(layout(body, row, "multichangeinfo"), {"_itemInfo", "_count"})
        assert [v["_count"] for path, v in refs.items() if path[0] == "_fixedMaterialDataList"
                and v.get("_itemInfo") == items[ingredient].key] == [count]


def inspect_quests(entries, source, items):
    # Check direct scalar references only. A list descriptor cannot prove membership.
    keys = {items[n].key for n in DIGESTS}
    rows, body = table(entries, "missioninfo", source)
    found = set()
    for row in rows:
        refs = members(layout(body, row, "missioninfo"), {"_haveCountItemInfo", "_popItemInfo"})
        found.update(value for ref in refs.values() for value in ref.values())
    assert not keys.intersection(found) and items["SmallAnimal_Poop"].key in found
    rows, body = table(entries, "questinfo", source)
    seen = set()
    for row in rows:
        seen.update(m.name for m in layout(body, row, "questinfo").members if "iteminfo" in m.name.lower())
    assert seen == {"_popItemInfoList"}, "Review additional quest references"
    print("No direct mission matches. Quest list contents unresolved.")


def survey(source, entries, draft):
    rows, body = table(entries, "iteminfo", source)
    item_count = len(rows)
    items, money, slots = inspect_items(rows, body, draft)
    keys = {n: items[n].key for n in DIGESTS}
    if source == "dlc_01":
        jelly = unique(rows, "Food_JellyFish")
        assert fields(jelly)["_maxStackCount"] == 100
        items[jelly.name] = jelly
    else:
        assert not any(r.name == "Food_JellyFish" for r in rows)
    rows, body = table(entries, "knowledgeinfo", source)
    assert unique(rows, "Knowledge_SilverOre").key == fields(items[ORE])["_knowledgeInfo"]
    for kind in ("categoryinfo", "reserveslot", "mercenaryinfo"):
        prefix = table_prefix(kind, source)
        if source == "dlc_01":
            assert prefix + ".staticinfoheader" in entries and prefix + ".staticinfobody" not in entries
            continue
        rows, body = table(entries, kind, source)
        if kind == "categoryinfo":
            for name in DIGESTS:
                category = "Category_RefiningMaterials" if name == POISON else "Category_Materials"
                assert unique(rows, category).key == fields(items[name])["_categoryInfo"]
        elif kind == "reserveslot":
            assert slots[POISON] == {unique(rows, n).key for n in ("ActionUseItem", "ActionUseItem_Vehicle")}
            buff = unique(rows, "ItemQuickslot_Buff")
            assert all(slots[n] == {buff.key} for n in SEEDS)
        else:
            assert not any(fields(r)["_recoveryCostItemInfo"] in keys.values() for r in rows)

    rows, body = table(entries, "storeinfo", source)
    store_count = len(rows)
    inspect_stores(rows, body, items, money, source)
    rows, body = table(entries, "dropsetinfo", source)
    drop_count = len(rows)
    drop = inspect_drops(rows, body, items, source)
    inspect_uses(entries, source, items)
    inspect_quests(entries, source, items)
    rows, body = table(entries, "characterinfo", source)
    actor = unique(rows, SOURCE)
    assert not fields(actor)["_isHirable"] and not fields(actor)["_ownedMercenaryCharacterInfo"]
    refs = members(layout(body, actor, "characterinfo"), {"_dropSetInfo", "_repeatCount"})
    assert [v["_repeatCount"] for k, v in refs.items()
            if k[0] == "_characterRewardDataList" and v["_dropSetInfo"] == drop.key] == [1]
    print(f"{source}: {item_count} items, {drop_count} sets, {store_count} stores, {len(rows)} characters. "
          f"{SOURCE} -> {DROP} -> {POISON} x2-4. Four seed sets x1, chest lines x1-2.")
    return keys, items[ORE].key, money, slots, drop.key, actor.key


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--game", type=Path, help="game root (or set CRIMSON_DESERT_EXE)")
    game = parser.parse_args().game
    if not game:
        if not os.environ.get("CRIMSON_DESERT_EXE"):
            parser.error("supply --game or CRIMSON_DESERT_EXE")
        game = Path(os.environ["CRIMSON_DESERT_EXE"]).parent.parent
    activate()
    from cdmw.core.archive_format import parse_archive_pamt

    draft = json.loads((ROOT / "design/data/rewards.json").read_text(encoding="utf-8"))
    results = []
    for source, path in ARCHIVES.items():
        entries = {}
        for e in parse_archive_pamt(game / path):
            name = e.path.replace("\\", "/").lower()
            assert name not in entries, name
            entries[name] = e
        results.append(survey(source, entries, draft))
    assert results[0] == results[1], "Identity, item row or reference differs between archives"
    print("Matching copies, stacks, knowledge 0/0 and Money_Copper prices for", *DIGESTS)


if __name__ == "__main__":
    if not __debug__:
        sys.exit("Run without -O to enable checks.")
    main()
