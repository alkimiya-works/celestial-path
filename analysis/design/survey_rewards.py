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

ITEM = "Spider_Poison"
ORE = "SilverOre"
DROP = "DropSet_Animal_Poison_Common"
SOURCE = "Animal_Cobra_Wild_31515"
# 2.06.1 CDMW item row excluding the key and table index.
ITEM_DIGEST = "d9952ac2ae93c3609f08b99e933813dc298e28bbcb15cc9b226e9b39d9b9d1eb"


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
    money = {unique(rows, n).key: n for n in ("Money_Copper", "Money_Camp_Money", "Money_Camp_Stone")}
    item, ore = unique(rows, ITEM), unique(rows, ORE)
    f = fields(item)
    assert f["_maxStackCount"] == draft["item"]["max_stack"] == 99
    assert f["_maxStackCount"] >= draft["max_count"] and f["_itemType"] == 31
    assert f["_isRewardLootDrop"] == f["_discardable"] == 1
    peers = (fields(row) for row in rows)
    peers = [p for p in peers if p["_categoryInfo"] == f["_categoryInfo"] and p["_itemType"] == f["_itemType"]
             and p["_maxStackCount"] > 1 and not p["_isBlocked"]]
    for flag in ("_deleteByGimmickUnlock", "_enableEquipInCloneActor"):
        assert all(p[flag] == f[flag] == 1 for p in peers), flag
    for flag in ("_knowledgeInfo", "_knowledgeObtainType", "_lookDetailMissionInfo", "_equipTypeInfo",
                 "_equipAbleHash", "_useImmediately", "_isBlockedStoreSell", "_isHousingOnly",
                 "_isPreorderItem", "_isSaveGameDataAtUseItem", "_hideFromInventoryOnPopItem",
                 "_itemChargeType", "_packedItemInfo", "_unpackedItemInfo", "_applyMaxStackCap"):
        assert f[flag] == 0, flag
    assert fields(ore)["_knowledgeObtainType"] == 3 and fields(ore)["_maxStackCount"] == 100
    price = draft["item"]["reference_price"]
    assert price == {"unit": "Money_Copper", "amount": 36}
    for row, expected in ((item, {"Money_Copper": 36, "Money_Camp_Money": 12}),
                          (ore, {"Money_Copper": 135, "Money_Camp_Stone": 34})):
        data = layout(body, row, "iteminfo")
        prices = members(data, {"_price", "_itemInfoWrapper", "_symNo"})
        floors = [p for path, p in prices.items() if path[0] == "_priceList"]
        assert len(floors) == len(expected) and all(p["_symNo"] == 0 for p in floors)
        assert {money[p["_itemInfoWrapper"]]: p["_price"] for p in floors} == expected
    data = layout(body, item, "iteminfo")
    index = data.fields["_staticInfoIndex"]
    assert data.fields["_key"].end == index.start
    digest = sha256(data.raw[index.end:]).hexdigest()
    assert digest == ITEM_DIGEST, f"Reassess changed {ITEM} row"
    print(f"{len(peers)} stackable peers including {ITEM} share the clone and unlock flags.")
    slots = members(data, {"_reserveSlotInfo"})
    return item, ore, money, digest, {v["_reserveSlotInfo"] for v in slots.values()}


def inspect_stores(rows, body, item, ore, money):
    matches = {}
    for row in rows:
        stock = members(layout(body, row, "storeinfo"),
                        {"_keyRaw", "_isStockBuyable", "_isStockSellable", "_maxRefillCount",
                         "_minPricePercent", "_maxPricePercent"})
        for path, entry in stock.items():
            if path[0] != "_stockDataList" or "_keyRaw" not in entry:
                continue
            assert entry["_keyRaw"] != item.key, f"Recheck direct stock in {row.name}"
            if entry["_keyRaw"] == ore.key:
                assert row.name not in matches
                matches[row.name] = stock[path[:-1]]
    store = unique(rows, "Store_Her_Ore")
    assert fields(store)["_exchangeItemInfoForBuy"] in money
    assert money[fields(store)["_exchangeItemInfoForBuy"]] == "Money_Copper"
    line = matches[store.name]
    assert line["_isStockBuyable"] == 1 and line["_isStockSellable"] == 0
    assert line["_maxRefillCount"] == 2
    assert line["_minPricePercent"] == line["_maxPricePercent"] == 1_000_000
    return len(matches)


def survey(source, entries, draft):
    rows, body = table(entries, "iteminfo", source)
    item, ore, money, digest, slots = inspect_items(rows, body, draft)
    item_count = len(rows)
    rows, body = table(entries, "knowledgeinfo", source)
    assert unique(rows, "Knowledge_SilverOre").key == fields(ore)["_knowledgeInfo"]
    for kind in ("categoryinfo", "reserveslot", "mercenaryinfo"):
        prefix = table_prefix(kind, source)
        if source == "dlc_01":
            assert prefix + ".staticinfoheader" in entries and prefix + ".staticinfobody" not in entries
            continue
        rows, body = table(entries, kind, source)
        if kind == "categoryinfo":
            assert unique(rows, "Category_RefiningMaterials").key == fields(item)["_categoryInfo"]
        elif kind == "reserveslot":
            assert slots == {unique(rows, n).key for n in ("ActionUseItem", "ActionUseItem_Vehicle")}
        else:
            assert not any(fields(r)["_recoveryCostItemInfo"] == item.key for r in rows)

    rows, body = table(entries, "storeinfo", source)
    store_count = len(rows)
    ore_count = inspect_stores(rows, body, item, ore, money)
    assert ore_count == {"base": 7, "dlc_01": 8}[source]
    rows, body = table(entries, "dropsetinfo", source)
    drop_count = len(rows)
    drop = unique(rows, DROP)
    assert not any(r.key == item.key for r in rows)
    for row, target, bounds in ((drop, item, (2, 4)), (unique(rows, "DropSet_SilverOre"), ore, (1, 3))):
        f = fields(row)
        assert f["_dropRollCount"] == 1 and f["_rollDiceSkipRate"] == 0 and f["_totalDropRate"] == 1_000_000
        data = members(layout(body, row, "dropsetinfo"),
                       {"_keyRaw", "_minValue", "_maxValue", "_percent", "_playerConditionInfo",
                        "_ownerConditionInfo", "_gimmickCachedTargetConditionInfo"})
        assert list(data) == [("_list", 0)]
        line = data["_list", 0]
        assert line["_keyRaw"] == target.key and line["_percent"] == 1_000_000
        assert (line["_minValue"], line["_maxValue"]) == bounds
        assert all(not v for k, v in line.items() if k.endswith("ConditionInfo"))

    rows, body = table(entries, "characterinfo", source)
    actor = unique(rows, SOURCE)
    assert not fields(actor)["_isHirable"] and not fields(actor)["_ownedMercenaryCharacterInfo"]
    refs = members(layout(body, actor, "characterinfo"), {"_dropSetInfo", "_repeatCount"})
    assert [v["_repeatCount"] for k, v in refs.items()
            if k[0] == "_characterRewardDataList" and v["_dropSetInfo"] == drop.key] == [1]
    print(f"{source}: {item_count} items, {drop_count} sets, {store_count} stores, {len(rows)} characters. "
          f"Direct matches {ITEM} 0, {ORE} {ore_count}. {SOURCE} -> {DROP} -> {ITEM} x2-4.")
    return item.key, ore.key, money, digest, slots, drop.key, actor.key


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
    assert draft["item"]["name"] == ITEM and draft["item"]["sources"] == list(ARCHIVES)
    results = []
    for source, path in ARCHIVES.items():
        entries = {}
        for e in parse_archive_pamt(game / path):
            name = e.path.replace("\\", "/").lower()
            assert name not in entries, name
            entries[name] = e
        results.append(survey(source, entries, draft))
    assert results[0] == results[1], "Identity, item row or reference differs between archives"
    print(f"{ITEM}: matching copies excluding table index, stack 99, knowledge 0/0, 36 Money_Copper.")


if __name__ == "__main__":
    if not __debug__:
        sys.exit("Run without -O to enable checks.")
    main()
