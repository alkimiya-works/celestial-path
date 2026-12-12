"""Check the proposed Atlas rolls against design drafts. No runtime or archive access."""

import json
import re
import sys
from collections import Counter
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DESIGN = ROOT / "design"


def read(path):
    return path.read_text(encoding="utf-8")


def draft(name):
    if name == "objectives" and sys.argv[1:] == ["-"]:
        data = json.load(sys.stdin)
    else:
        data = json.loads(read(DESIGN / "data" / f"{name}.json"))
    assert data["schema_version"] == 1 and data["status"] == "pending_playtest", name
    return data


def check_recipes(shared, recipes):
    evidence = json.loads(read(ROOT / "data/2.06.1/poc2_keys.json"))
    names = {row["name"] for row in evidence["resolved"] if row["table"] == "characterinfo"
             and set(row["archives"]) == {"characterinfo", "characterinfo.dlc_01"}}
    actors = recipes["actors"]
    assert len(actors) == len(set(actors.values())) == 7 and set(actors.values()) <= names
    assert all(alias in name.lower() for alias, name in actors.items())
    rules = recipes["shared"]
    setup, boss = rules["setup"], rules["boss"]
    layout = shared["layout"]
    assert shared["field"] == recipes["example_field"] == "RoguelikeField"
    assert setup["layout"] == layout["type"] == "player_relative_ring"
    low, high = setup["spawn_interval_ms"]
    assert 150 <= low <= layout["interval_ms"] <= high <= 250
    assert setup["pack_count"] == shared["pack_count"] == 3
    assert setup["pack_size"] == shared["pack_size"] == 4
    assert boss["count"] == shared["boss_count"] == 1
    assert boss["requires"] == [
        "all_pack_slots_bound", "objective_met", "every_pack_member_confirmed_dead_or_withdrawn",
    ]
    assert boss["reward_requests_per_cleared_run"] == 1 and boss["reward_requests_otherwise"] == 0
    assert not rules["credit"]["killer_required"]
    assert rules["credit"]["player_kills"] == "confirmed_player_source_only"
    assert rules["stop_before_progress"] == ["abort", "player_death", "timeout", "boundary_failure"]
    assert shared["all_actors"] == {
        "hp_stat": "Hp", "max_hp_add": 0, "refill_current": False,
        "multipliers": dict(hp=1, damage=1, defence=1, speed=1),
    }
    expected = {
        "purge": ({"bandit": 4}, {"bandit": 12}, "all"),
        "hunt": ({"leader": 1, "escort": 3}, {"leader": 3}, "all"),
        "twisted_chronicle": ({"soldier": 2, "bandit": 2}, {"soldier": 6, "bandit": 6}, "any"),
    }
    ordinary = {"axe", "mace", "bola"}
    allowed = dict(bandit=ordinary, escort=ordinary, leader={"dagger"}, soldier={"shield", "sword", "spear"})
    assert Counter(o["id"] for o in recipes["objectives"]) == Counter(expected.keys())
    assert shared["elite_slots"].keys() == expected.keys()
    for obj in recipes["objectives"]:
        key = obj["id"]
        roles, goals, match = expected[key]
        assert len(obj["packs"]) == setup["pack_count"]
        totals = Counter()
        for pack in obj["packs"]:
            assert {r: len(group) for r, group in pack.items()} == roles
            for role, group in pack.items():
                assert set(group) <= (allowed[role] & actors.keys())
                totals[role] += len(group)
        assert totals.total() == shared["pack_count"] * shared["pack_size"] == 12
        assert shared["elite_slots"][key] == {"count": totals["leader"], "out_of": totals.total()}
        assert (obj["goals"], obj["match"]) == (goals, match)
        assert all(totals[r] == n and f"{{{r}}}/{n}" in obj["hud"]["progress"] for r, n in goals.items())
        assert obj["hostility"] == ("twisted" if key == "twisted_chronicle" else "standard")
        if key == "purge":
            assert "{packs}/3" in obj["hud"]["progress"]
        if key == "hunt":
            assert obj["on_leader_death"] == "withdraw_living_escorts_of_same_pack"
        if key == "twisted_chronicle":
            assert obj["on_goal_met"] == "withdraw_living_remainder"


def layouts(row, shared, pool):
    tier = row["tier"]
    limits, selection = pool["limits"], pool["selection"]
    baseline = shared["layout"]
    options = []
    for slot, field, quota in (("prefix", "radius_m", row["prefixes"]), ("suffix", "spread_m", row["suffixes"])):
        choices = []
        for mod in pool["modifiers"]:
            if mod["slot"] == slot:
                assert mod["set"] == field
                values = mod["values_by_tier"][tier - 1]
                assert values == sorted(set(values))
                for value in values:
                    assert limits[field][0] <= value <= limits[field][1] and value != baseline[field]
                    assert (value < baseline[field]) == (mod["id"] in {"folded", "tight_binding"})
                    choices.append((mod["id"], value))
        assert int(bool(choices)) == quota, (tier, slot)
        options.append(choices or [(None, baseline[field])])

    legal, rejected = [], Counter()
    for (prefix, radius), (suffix, spread) in product(*options):
        if [prefix, suffix] in selection["excluded_pairs"]:
            rejected["pair"] += 1
        elif radius - spread < limits["min_radius_minus_spread_m"]:
            rejected["inner"] += 1
        elif radius + spread > limits["max_radius_plus_spread_m"]:
            rejected["outer"] += 1
        else:
            legal.append((radius, spread))
    assert len(legal) == len(set(legal)) > 0 and rejected.total() == [0, 0, 0, 1, 5][tier - 1]
    for index, choices in enumerate(options):
        assert {value for _, value in choices} == {pair[index] for pair in legal}, (tier, choices)
    print(f"T{tier} radius/spread (m) {legal}, excluded {dict(rejected)}")
    return legal


def check_tickets(pairs):
    """Model every possible site approval subset, including no passed layouts."""
    def draw(approved, ticket):
        valid = [pair for pair in pairs if pair in approved]
        return valid[ticket] if 0 <= ticket < len(valid) else None

    for flags in product((False, True), repeat=len(pairs)):
        allowed = [pair for pair, passed in zip(pairs, flags) if passed]
        assert [draw(set(allowed), i) for i in range(len(allowed))] == allowed
        assert draw(set(allowed), -1) is None and draw(set(allowed), len(allowed)) is None


def check_links():
    count = 0
    for page in DESIGN.glob("*.md"):
        for link in re.findall(r"\]\(([^)]+)\)", read(page)):
            if link.startswith("https://"):
                continue
            path, _, fragment = link.partition("#")
            target = page.parent / path if path else page
            assert target.exists(), (page.name, link)
            if fragment:
                headers = re.findall(r"^#+ (.*)$", read(target), re.M)
                assert fragment in {re.sub(r"[^\w -]", "", h.lower()).replace(" ", "-") for h in headers}, link
            count += 1
    print(f"{count} local links including anchors")


def main():
    if not __debug__:
        raise SystemExit("Run without -O to enable the design assertions.")
    if sys.argv[1:] not in ([], ["-"]):
        raise SystemExit("Usage: check_tiers.py [-]  (use - to read objectives.json from stdin)")
    if len(sys.argv) == 1 and not (DESIGN / "data/objectives.json").exists():
        raise SystemExit("Supply the pending objective draft on stdin with - as shown in design/TIERS.md.")
    tiers, pool, bosses = map(draft, ("tiers", "modifiers", "bosses"))
    shared = tiers["shared"]
    check_recipes(shared, draft("objectives"))
    assert shared["layout"] == dict(type="player_relative_ring", radius_m=12, spread_m=2.5, interval_ms=150)
    assert shared["handoff_budget_s"] == 5
    assert pool["selection"] == dict(order=["prefix", "suffix"], weight_per_legal_tuple=1,
                                     excluded_pairs=[["unfurled", "tight_binding"]], on_empty="withhold_chronicle")
    assert pool["limits"] == dict(radius_m=[9, 16], spread_m=[1.5, 5],
                                  min_radius_minus_spread_m=6, max_radius_plus_spread_m=20)
    doc = read(DESIGN / "TIERS.md")
    mods = pool["modifiers"]
    assert [m["id"] for m in mods] == ["folded", "unfurled", "tight_binding", "loose_leaves"]
    for mod in mods:
        values = mod["values_by_tier"]
        assert len(values) == 5 and any(values)
        axis = {"radius_m": "R", "spread_m": "S"}[mod["set"]]
        cells = [mod["name"], mod["preview"], axis] + [" or ".join(map(str, v)) or "—" for v in values]
        assert "| " + " | ".join(cells) + " |" in doc, mod["id"]
    index = {b["name"]: b for b in bosses["candidates"]}
    assert len(index) == len(bosses["candidates"]) == 8
    assert {name for row in tiers["tiers"] for name in row["candidates"]} == index.keys()
    assert [t["tier"] for t in tiers["tiers"]] == [1, 2, 3, 4, 5]
    expected = [
        [(12, 2.5)], [(10, 2.5), (14, 2.5)], [(12, 1.5), (12, 4)],
        [(10, 1.5), (10, 4), (14, 4)], [(9, 1.5), (15, 4), (15, 5), (16, 4)],
    ]
    counts = Counter()
    risk = set()
    for row, band, pairs in zip(tiers["tiers"], ["I", "II", "III", "IV", "V"], expected, strict=True):
        tier, target = row["tier"], row["target_s"]
        assert row["reward_band"] == band and row["boss_band"]
        assert target["packs"] + shared["handoff_budget_s"] + target["boss"] == target["total"]
        assert target["packs"] == 30 + 5 * (row["prefixes"] + row["suffixes"])
        assert target["boss"] == 30 + 5 * ((tier - 1) // 2)
        assert f'| {target["packs"]} + 5 + {target["boss"]} = {target["total"]} | {band} |' in doc
        legal = layouts(row, shared, pool)
        assert legal == pairs, tier
        check_tickets(legal)
        risk.update((r, s) for r, s in legal if r == 9 or r - s == 6 or r + s == 20)
        assert len(set(row["candidates"])) == len(row["candidates"])
        for name in row["candidates"]:
            boss = index[name]
            low, high = boss["tier_band"]
            assert low <= tier <= high and boss["_spawnActorType"] in (3, 5, 6) and not boss["_isBlocked"]
        for source in ("base", "dlc_01"):
            available = [n for n in row["candidates"] if source in index[n]["sources"]]
            assert available, (tier, source)
            if source == "base":
                assert not {"Boss_Satyros", "Boss_Void_Knight_1"}.intersection(available)
            scenarios = set(product(shared["elite_slots"], legal, available))
            assert len(scenarios) == 3 * len(legal) * len(available)
            counts[source] += len(scenarios)
    assert risk == {(10, 4), (9, 1.5), (15, 5), (16, 4)}
    assert counts == {"base": 63, "dlc_01": 78}
    print(f"Offline combinations by archive {dict(counts)}. Live eligibility unknown.")
    check_links()


if __name__ == "__main__":
    main()
