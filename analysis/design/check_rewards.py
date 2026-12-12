"""Offline reward contracts, route proof and delivery controls for ordinary Starpaths."""

import argparse
from collections import Counter, defaultdict
from copy import deepcopy
from hashlib import sha256
from itertools import product
import json
from math import pi, sin
from pathlib import Path
from tempfile import TemporaryDirectory

import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from reward_replay import STOPS, replay, check_admission, check_delivery

DESIGN = Path(__file__).resolve().parents[2] / "design"
FIX = Path(__file__).resolve().parent / "fixtures/pr32"
DATA = DESIGN / "data"
HOLD = "hold_for_live_verification"
GOALS = ("purge", "hunt", "twisted_chronicle")


def unique(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError("duplicate field")
    return dict(pairs)


def invalid(token):
    raise ValueError(f"invalid JSON number {token}")


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)


def load(path):
    value = json.loads(path.read_text("utf-8"), object_pairs_hook=unique, parse_constant=invalid)
    canonical(value)  # Reject overflow as well as explicit nonfinite numbers.
    return value


def same(actual, expected, name):
    if canonical(actual) != canonical(expected):
        raise ValueError(f"unexpected {name}")


def digest(value):
    return sha256(canonical(value).encode()).hexdigest()


def supplied(path):
    try:
        path.lstat()
    except FileNotFoundError:
        return False
    return True


def inputs(root=DATA, verbose=True):
    """Use real documents whenever present. Fixtures omit derived plans and unrelated study data."""
    result = {}
    for key in ("objectives", "tiers", "modifiers", "progression"):
        path = root / f"{key}.json"
        actual = supplied(path)
        if verbose:
            print("CHECKOUT" if actual else "FIXTURE pr32", path.name)
        spec = load(FIX / path.name)
        value = load(path) if actual else deepcopy(spec)
        if key == "objectives" and actual:
            base = deepcopy(value)
            for row in routes(base):
                del row["plan"]  # Recomputed below, including the two fingerprints.
            same(base, spec, key)
        elif key == "tiers":
            shared = result["objectives"]["shared"]
            for name in ("setup", "contacts", "terminal"):
                spec["shared"][name] = shared[name]
            if actual:
                same(value, spec, key)
            else:
                value = spec
        elif key == "progression" and actual:
            # Only the shared economics, measurement state and comparison sites feed rewards.
            for section in ("paths", "masteries", "links", "builds", "combat"):
                if not isinstance(value[section], dict) or not value[section]:
                    raise ValueError("incomplete progression draft")
            if not isinstance(value["journey"]["starts"], list) or not value["journey"]["starts"]:
                raise ValueError("incomplete journey")
            projection = {k: value[k] for k in spec if k != "journey"}
            projection["journey"] = {k: value["journey"][k] for k in spec["journey"]}
            same(projection, spec, key)
        else:
            same(value, spec, key)
        result[key] = value
    result["rewards"] = load(root / "rewards.json")
    return result


def routes(obj):
    return obj["objectives"] + obj["alternates"]["routes"]


def resolve(obj, row):
    """Rebuild the seed-17 effect drawing and freeze equal-weight proof sets before play."""
    base = {k: v for k, v in obj.items() if k not in ("objectives", "alternates")}
    names = {name for chapter in row["schedule"] for pack in chapter for name in pack}
    base["groups"] = {name: obj["groups"][name] for name in names}
    revision = digest(base | {k: v for k, v in row.items() if k != "plan"})
    spec = obj["elite_draw"]
    packs, sizes, roles = [], [], {}
    proof = defaultdict(lambda: defaultdict(set))
    pool = defaultdict(list)
    for chapter, rows in enumerate(row["schedule"], 1):
        for group_names in rows:
            p = len(packs) + 1
            groups, eligible = [], []
            has_pact = any(obj["groups"][n]["rule"] == "pact" for n in group_names)
            for g, name in enumerate(group_names, 1):
                recipe = obj["groups"][name]
                rule, aliases = recipe["rule"], recipe["members"]
                members = []
                for s, actor in enumerate(aliases, 1):
                    role, = [r for r, options in obj["rules"][rule]["roles"].items() if actor in options]
                    slot = ("ordinary", "run-1", p, g, s, 1)
                    roles[slot] = role
                    members.append(dict(actor=obj["actors"][actor], role=role))
                    if role in obj["rules"][rule]["targets"]:
                        if rule == "pact":
                            proof[p, "pact"][role].add(slot)
                        else:
                            proof[p, g]["all"].add(slot)
                groups.append(dict(name=name, rule=rule, mark=None, members=members))
                if has_pact and rule != "pact":
                    continue
                if rule == "pursuit" and not any(m["role"] == "escort" for m in members):
                    continue
                if len(aliases) == 4 and aliases[0] != aliases[3] and aliases[1] != aliases[2]:
                    eligible.append(g)
            sizes.append(sum(len(g["members"]) for g in groups))
            packs.append(dict(chapter=chapter, direction=(p-1) % obj["shared"]["setup"]["ring"], groups=groups))
            if eligible and p != 1 and p != sum(map(len, row["schedule"])):
                pool[chapter].append((p, eligible))

    def index(label, n, options):
        return int(digest([revision, spec["fixture_seed"], label, n]), 16) % len(options)

    chosen, draws = [], []
    for ch, quota in enumerate(spec["groups_per_chapter"], 1):
        for _ in range(quota):
            p, options = pool[ch].pop(index("pack", len(chosen)+1, pool[ch]))
            chosen.append((p, options[index("group", p, options)]))
    effects = spec["modes"]["effect"]
    for i, (p, g) in enumerate(sorted(chosen)):
        mark = effects[index("bag", i//2+1, effects) ^ (i % 2)]
        packs[p-1]["groups"][g-1]["mark"] = mark
        draws.append([p, g, mark])

    goals = {k: tuple(v.values()) for k, v in proof.items()}
    required = sum(min(map(len, options)) for options in goals.values())
    plan = dict(pack_count=len(packs), pack_sizes=sizes, group_count=sum(len(p["groups"]) for p in packs),
                planned_primaries=len(roles), minimum_target_deaths=required,
                max_withdrawals=len(roles)-required, pacts=sum(key[1] == "pact" for key in goals),
                marked_groups=len(draws), marked_primaries=4*len(draws), route_sha256=revision,
                resolved_sha256=digest(packs))
    if "plan" in row:
        same(row["plan"], plan | dict(role_counts=dict(Counter(roles.values())), fixture_draw=draws),
             row["title"] + " objective plan")
    return plan, roles, goals


def geometries(tiers, mods):
    limits, decision = mods["limits"], mods["risk"]["higher_if_any"]
    setup = tiers["shared"]["setup"]
    result = {}
    for tier in tiers["tiers"]:
        t = tier["tier"]
        axes = []
        for slot, field in zip(mods["selection"]["order"], mods["selection"]["sort_by"], strict=True):
            choices = [(value, m["id"]) for m in mods["modifiers"] if m["slot"] == slot
                       for value in m["values_by_tier"][t-1]]
            assert int(bool(choices)) == tier[slot + "es"]
            axes.append(choices or [(setup[field], None)])
        for (r, prefix), (s, suffix) in product(*axes):
            if [prefix, suffix] in mods["selection"]["excluded_pairs"]:
                continue
            if not (limits["radius_m"][0] <= r <= limits["radius_m"][1]
                    and limits["spread_m"][0] <= s <= limits["spread_m"][1]
                    and r-s >= limits["min_radius_minus_spread_m"] and r+s <= limits["max_radius_plus_spread_m"]
                    and 2*s*sin(pi/setup["wave_size"]) >= limits["min_member_chord_m"]
                    and 2*r*sin(pi/setup["ring"])-2*s + 1e-10 >= limits["min_adjacent_circle_gap_m"]):
                continue
            high = r <= decision["radius_at_most_m"] or r+s >= decision["outer_reach_at_least_m"]
            assert (t, r, s) not in result
            result[t, r, s] = "higher" if high else mods["risk"]["default"]
    assert {k for k, v in result.items() if v == "higher"} == {
        (4, 13, 5.5), (5, 12.5, 5.5), (5, 18, 7.5), (5, 18, 8)}
    assert {k for k, v in result.items() if v == "standard"} == {
        (1, 14, 6), (2, 13.5, 6), (2, 16, 6), (3, 14, 5.5), (3, 14, 6.25),
        (4, 16, 6.5), (4, 16, 7), (5, 17, 7.5)}
    return result


def controls(progress, data):
    e = progress["economy"]
    same(progress["schema_version"], 2, "progression version")
    assert progress["status"] == "offline_hypotheses_only" and progress["live_allowlist"] == []
    assert progress["measured_active_s"] is progress["measured_engaged"] is None
    assert progress["skills_tabs"] == ["Kliff", "Damiane", "Oongka", "Constellation"]
    assert e["credit_thresholds_pct"] == [[25, 75], [50, 75]]
    assert e["enhanced_fee_bonus"] == [[4, 12], [4, 15], [2, 12]] and e["seal_by_tier"] == [4, 5, 6]
    trial = data["earning_trial"]
    same(trial, dict(status="unapproved", arm="C", predicate="sweep_group_or_hunt_group_or_pack_pact",
                     credit_identity=["kind", "run", "threshold_pct"], thresholds_pct=[25, 50, 75, 100],
                     increments=[1, 1, 2, 4], marks_per_unit=4, seal_bonus=None), "earning proposal")
    arms = {k: {q: 4 for q in qs} for k, qs in zip("AB", e["credit_thresholds_pct"], strict=True)}
    arms["C"] = dict(zip(trial["thresholds_pct"], trial["increments"], strict=True))
    assert all(sum(arm.values()) == e["combat_credit"] * 4 == 8 for arm in arms.values())
    return arms


def validate(docs):
    obj, tiers, mods, progress, data = (docs[k] for k in ("objectives", "tiers", "modifiers", "progression", "rewards"))
    terminal = obj["shared"]["terminal"]
    same([obj["schema_version"], tiers["schema_version"], mods["schema_version"]], [4, 3, 3], "schemas")
    assert obj["status"] == tiers["status"] == mods["status"] == HOLD
    assert obj["example_field"] == tiers["shared"]["field"] == "RoguelikeField"
    assert obj["admission"]["live_allowlist"] == tiers["shared"]["live_allowlist"] == []
    assert tiers["shared"]["storage"] == "external_profile_only"
    assert terminal["boss_requests"] == terminal["boss_count"] == obj["elite_draw"]["elite_reward_requests"] == 0
    assert terminal["settlements_per_clear"] == terminal["max_delivery_intents_per_clear"] == 1
    assert terminal["kind"] == "ordinary" and terminal["clear"] == "last_objective_and_confirmed_departures"
    assert terminal["settlement_identity"] == ["kind", "run"]
    assert obj["shared"]["contacts"] == dict(source="timecoded_footage_only",
        count_once="first_live_exchange_with_bound_primary", actual_faced=None, actual_active_s=None)
    assert progress["targets"] == {"active_s": 300, "engaged": [100, 300]}
    same({k: v for k, v in data.items() if k not in ("families", "ordinary_cards", "weights_pct", "earning_trial")},
         dict(schema_version=4, revision="overlap.1", objective_schema_version=obj["schema_version"],
              tier_schema_version=tiers["schema_version"], delivery_mode=None, progression_storage="external_profile_only",
              status=HOLD, field="RoguelikeField", live_allowlist=[], scope="ordinary", trigger=terminal["clear"],
              settlement_identity=terminal["settlement_identity"], boss_requests=0, elite_bonus=False,
              withdrawal_penalty=False, requests_per_run=1, requests_per_encounter=0, invalid_offer="withhold_chronicle",
              outcome_order=["regular", "double", "rare"], higher_delta_pp=[-8, 5, 3]), "reward policy")
    arms = controls(progress, data)
    families = {k: dict(review="material", items=[name], counts=[1, 2, 3]) for k, name in (
        ("scale", "Item_gimmick_snake_boss_scales_01"), ("component", "Item_gimmick_attach_mechanical_powerplant_0001"))}
    for family, stat in (("destruction", "DDD"), ("insight", "CriticalRate"), ("fortification", "DPV")):
        items = [f"Item_Stat_AbyssGear_{stat}_LV{i}" for i in (1, 2, 3)]
        families[family] = dict(review="socket", items=items, counts=[1, 1, 1])
    same(data["families"], families, "review families")
    layouts = geometries(tiers, mods)
    bands = {t["tier"]: t["reward_band"] for t in tiers["tiers"]}
    expected = []
    for t, risk in sorted({(t, risk) for (t, _, _), risk in layouts.items()}, key=lambda x: (x[0], x[1]=="higher")):
        row = dict(tier=t, band=bands[t], risk=risk)
        for goal, start in zip(GOALS, ([93, 6, 1], [88, 10, 2], [86, 12, 2]), strict=True):
            weights = [w+(t-1)*delta for w, delta in zip(start, [-7, 6, 1], strict=True)]
            if risk == "higher":
                weights = [w+d for w, d in zip(weights, data["higher_delta_pp"], strict=True)]
            row[goal] = weights
        expected.append(row)
    same(data["weights_pct"], expected, "odds")
    cards = [
        ("stone_altar", 1, "purge", "standard", "scale", "destruction"),
        ("stonemire", 1, "hunt", "standard", "component", "insight"),
        ("sunrise", 2, "twisted_chronicle", "standard", "component", "destruction"),
        ("abyss_0089", 2, "twisted_chronicle", "standard", "component", "insight"),
        ("icemoor", 3, "purge", "standard", "scale", "destruction"),
        ("red_mountain", 4, "hunt", "higher", "component", "insight"),
        ("abyss_0009", 5, "purge", "higher", "scale", "destruction")]
    same(data["ordinary_cards"], [dict(site=s, tier=t, objective=o, risk=r, material=m, socket=f)
                                 for s, t, o, r, m, f in cards], "held cards")
    same(progress["journey"]["sites"], {s: [t, f] for s, t, _, _, _, f in cards if t <= 3}, "journey")
    return arms, layouts


def check_all(docs):
    arms, layouts = validate(docs)
    obj = docs["objectives"]
    tiers = docs["tiers"]
    rewards = docs["rewards"]
    rows = routes(obj)
    assert obj["shared"]["stops"] == STOPS
    study = (DESIGN / "REWARDS.md").read_text("utf-8")
    for row, reference, n, left in zip(rows, tiers["routes"], [60, 75, 56, 65, 75, 63],
                                      [0, 9, 6, 0, 9, 6], strict=True):
        plan, roles, goals = resolve(obj, row)
        same(dict(id=row["id"], variant=row["variant"], **plan), reference, "tier route")
        thresholds = [(n*q+99)//100 for q in arms["C"]]
        counts = " / ".join(map(str, thresholds))
        assert f'| {plan["group_count"]} | {n} | {counts} | {left} |' in study
        print(row["title"], "goals", n, "first proof per stage", thresholds, "final withdrawals", left)
        for arm in arms.values():
            replay(roles, goals, arm, n, left)
    weights = {}
    for row in rewards["weights_pct"]:
        label = f'{row["band"]} {row["risk"]}'
        text = [label]
        for goal in GOALS:
            probs = row[goal]
            text.append("/".join(map(str, probs)))
            counts = Counter(0 if roll < probs[0] else 1 if roll < sum(probs[:2]) else 2 for roll in range(100))
            assert [counts[i] for i in range(3)] == probs
            weights[row["tier"], row["risk"], goal] = probs
        assert "| " + " | ".join(text) + " |" in study
    assert len(weights) == 21
    offers = set()
    draws = 0
    for card in rewards["ordinary_cards"]:
        t, risk, goal = card["tier"], card["risk"], card["objective"]
        assert any(t == level and risk == band for (level, _, _), band in layouts.items())
        probs = weights[t, risk, goal]
        for row in rows:
            if row["id"] != goal:
                continue
            for edition in ("material", "socket"):
                family = rewards["families"][card[edition]]
                assert family["review"] == edition
                offers.add((card["site"], row["variant"], edition))
                outcomes = Counter()
                for roll in range(100):
                    i = next(i for i in range(3) if roll < sum(probs[:i+1]))
                    names = family["items"]
                    outcomes[names[i if len(names) > 1 else 0], family["counts"][i]] += 1
                    draws += 1
                assert list(outcomes.values()) == probs
    assert len(offers) == 28 and draws == 2800
    example = rewards["ordinary_cards"][5]
    check_admission(example | dict(revision=rewards["revision"], fee=16, edition="material",
                                   arm=rewards["earning_trial"]["arm"], mode="inventory"))
    old = load(FIX / "historical_grant.json")
    assert old["schema_version"] == 1 and old["scope"] == "engineering_control_only"
    assert old["source"] == "12d675586ef77a3411da4d810b4f6faf2ed0f300"
    check_delivery(old["grant_fixtures"])
    print("6 route and roster hashes, 36 marks, 12 geometries, 21 distributions, 28 held offers, 2800 draws.")
    print("A/B/C and isolated grant controls passed. No active time or contact measurements.")


def negatives(docs):
    def reject(fn):
        try:
            fn()
        except (ValueError, KeyError, AssertionError, TypeError):
            return
        raise AssertionError("accepted invalid input")

    # Exercise selection at the filesystem boundary, even from an export with no sister PRs.
    with TemporaryDirectory() as directory:
        root = Path(directory)
        (root / "rewards.json").write_text(canonical(docs["rewards"]), "utf-8")
        for key in ("objectives", "tiers", "modifiers", "progression", "rewards"):
            path = root / (key + ".json")
            for bad in ("{", '{"a":1,"a":2}', '{"x":NaN}', '{"x":1e999}', '{"schema_version":0}'):
                path.write_text(bad, "utf-8")
                reject(lambda: validate(inputs(root, False)))
            if key != "rewards":
                path.unlink()
    for key, path, bad in (
        ("rewards", ["ordinary_cards", 2, "risk"], "higher"),
        ("rewards", ["ordinary_cards", 5, "risk"], "standard"),
        ("rewards", ["families", "component", "items", 0], "Spider_Poison"),
        ("rewards", ["families", "insight", "counts", 0], True),
        ("rewards", ["live_allowlist"], ["scale"]),
        ("rewards", ["delivery_mode"], "ground"),
        ("rewards", ["earning_trial", "increments"], [8, 0, 0, 0]),
        ("rewards", ["weights_pct", 6, "purge"], [58, 34, 8]),
        ("objectives", ["shared", "hud", "clear"], "old label"),
        ("objectives", ["objectives", 0, "schedule", 0, 0, 0], "wall"),
        ("modifiers", ["risk", "higher_if_any", "radius_at_most_m"], 14),
        ("tiers", ["routes", 0, "pack_sizes", -1], 24),
        ("progression", ["economy", "credit_thresholds_pct"], [[10], [20]]),
    ):
        test = deepcopy(docs)
        target = test[key]
        for field in path[:-1]:
            target = target[field]
        target[path[-1]] = bad
        reject(lambda: check_all(test))
    print("25 invalid supplied files and 13 contract mutations rejected.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-displays", action="store_true", help="Included in the default route digest checks")
    parser.parse_args()
    sources = inputs()
    check_all(sources)
    negatives(sources)
