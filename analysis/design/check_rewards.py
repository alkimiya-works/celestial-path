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
from reward_replay import STOPS, replay, check_admission, check_delivery, check_pacing

DESIGN = Path(__file__).resolve().parents[2] / "design"
FIX = Path(__file__).resolve().parent / "fixtures/pr32"
DATA = DESIGN / "data"
HOLD = "hold_for_live_verification"
GOALS = ("purge", "hunt", "twisted_chronicle")
# Independent review points. Each tuple gives four crossings, minimum deaths,
# maximum withdrawals and possible pack-eight survivors after earlier departures.
ROUTES = {
    ("purge", "normal"): ((20, 40, 60, 80), 320, 0, 0),
    ("hunt", "normal"): ((20, 40, 60, 80), 256, 64, 9),
    ("twisted_chronicle", "normal"): ((14, 28, 42, 55), 256, 64, 6),
    ("purge", "crossroads"): ((20, 40, 60, 80), 320, 0, 0),
    ("hunt", "dispatch"): ((20, 40, 60, 80), 280, 40, 9),
    ("twisted_chronicle", "broken_ranks"): ((17, 33, 49, 65), 280, 40, 6),
}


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
            print("CHECKOUT" if actual else "FIXTURE pr32", path.name,
                  "(historical comparison only)" if key == "progression" else "")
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
            # Only these v2 comparisons are shared. Never import old limits or plans.
            sections = {"paths", "masteries", "links", "builds", "combat"}
            if (set(value) != set(spec) | sections | {"points_after_seals"}
                    or not isinstance(value["points_after_seals"], list) or not value["points_after_seals"]):
                raise ValueError("unknown progression revision")
            for section in sections:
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
                swaps = (rule["swap"] for rule in spec["formation"].values())
                if len(aliases) == 4 and all(members[a-1] != members[b-1] for a, b in swaps):
                    eligible.append(g)
            sizes.append(sum(len(g["members"]) for g in groups))
            packs.append(dict(chapter=chapter, direction=(p-1) % obj["shared"]["setup"]["ring"], groups=groups))
            if eligible and p not in spec["excluded_packs"]:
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
    assert sizes == [40]*8 and len(roles) == 320
    assert len(draws) == 6 and draws[-1][0] == 8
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
    limits = mods["limits"]
    setup = tiers["shared"]["setup"]
    labels = {}
    assert set(mods["risk"]) == {"standard", "higher"}
    for risk, triples in mods["risk"].items():
        for triple in triples:
            assert len(triple) == 3 and all(type(n) is int for n in triple)
            assert tuple(triple) not in labels
            labels[tuple(triple)] = risk
    result, candidates = {}, 0
    for tier in tiers["tiers"]:
        t = tier["tier"]
        axes = []
        for slot, field in zip(mods["selection"]["order"], mods["selection"]["sort_by"], strict=True):
            choices = [(value, m["id"]) for m in mods["modifiers"] if m["slot"] == slot
                       for value in m["values_by_tier"][t-1]]
            assert int(bool(choices)) == tier[slot + "es"]
            axes.append(choices or [(setup[field], None)])
        for (r, prefix), (s, suffix) in product(*axes):
            candidates += 1
            if [prefix, suffix] in mods["selection"]["excluded_pairs"]:
                continue
            if not (limits["radius_m"][0] <= r <= limits["radius_m"][1]
                    and limits["spread_m"][0] <= s <= limits["spread_m"][1]
                    and r-s >= limits["min_radius_minus_spread_m"] and r+s <= limits["max_radius_plus_spread_m"]
                    and 2*s*sin(pi/setup["wave_size"]) >= limits["min_member_chord_m"]):
                continue
            assert (t, r, s) not in result
            result[t, r, s] = labels[t, r, s]
    assert candidates == 20 and result == labels
    assert mods["selection"]["requires_dynamic_occupancy"] is True
    same(mods["selection"]["weight_per_legal_tuple"], 1, "layout weight")
    assert {k for k, v in result.items() if v == "higher"} == {
        (4, 14, 9), (5, 13, 9), (5, 18, 12), (5, 19, 11)}
    assert {k for k, v in result.items() if v == "standard"} == {
        (1, 16, 10), (2, 15, 10), (2, 18, 10), (3, 16, 9), (3, 16, 11),
        (4, 17, 11), (4, 17, 12), (5, 18, 11)}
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
    same([obj["schema_version"], tiers["schema_version"], mods["schema_version"]], [5, 4, 4], "schemas")
    same(tiers["shared"]["objective_schema_version"], 5, "tier linkage")
    for field in ("setup", "guard", "contacts", "terminal"):
        same(tiers["shared"][field], obj["shared"][field], field)
    same(tiers["shared"]["draw"], dict(revision="ink.3", mode="effect", seed=17), "draw")
    same(obj["shared"]["guard"]["max_replacements"], 48, "replacement limit")
    assert tiers["shared"]["contact_ceiling"] is obj["admission"]["contact_ceiling"] is None
    assert tiers["shared"]["minimum_active_s"] == obj["admission"]["minimum_active_s"] == 300
    same([t["entry_tickets"] for t in tiers["tiers"]], [0, 1, 1, 1, 1], "tickets")
    check_pacing(obj["shared"]["setup"], tiers["shared"]["stress_packs"])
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
    same(progress["targets"], {"active_s": 300, "engaged": [100, 300]}, "historical v2 comparison")
    same({k: v for k, v in data.items() if k not in ("families", "ordinary_cards", "weights_pct", "earning_trial")},
         dict(schema_version=4, revision="overlap.2", objective_schema_version=obj["schema_version"],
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
    assert f'revision `{rewards["revision"]}`' in study
    for tier in tiers["tiers"]:
        pairs = [f"({r}, {s})" + ("★" if layouts[t, r, s] == "higher" else "")
                 for t, r, s in sorted(layouts) if t == tier["tier"]]
        assert f'| {tier["reward_band"]} | {", ".join(pairs)} |' in study
    plans = {}
    assert [(r["id"], r["variant"]) for r in rows] == list(ROUTES)
    for row, reference in zip(rows, tiers["routes"], strict=True):
        key = row["id"], row["variant"]
        thresholds, minimum, withdrawals, left = ROUTES[key]
        n = thresholds[-1]
        plan, roles, goals = resolve(obj, row)
        same(dict(id=row["id"], variant=row["variant"], **plan), reference, "tier route")
        plans[key] = plan
        assert plan["minimum_target_deaths"] == minimum and plan["max_withdrawals"] == withdrawals
        assert len(goals) == n and tuple((n*q+99)//100 for q in arms["C"]) == thresholds
        counts = " / ".join(map(str, thresholds))
        assert f'| {row["title"]} | {minimum} | {withdrawals} | {n} | {counts} | {left} |' in study
        print(row["title"], "goals", n, "first proof per stage", thresholds, "final withdrawals", left)
        for arm in arms.values():
            replay(roles, goals, arm, thresholds, left)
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
    offers = defaultdict(list)
    schedules = set()
    draws = 0
    for card in rewards["ordinary_cards"]:
        t, risk, goal = card["tier"], card["risk"], card["objective"]
        pairs = sorted((r, s) for (level, r, s), band in layouts.items() if t == level and risk == band)
        assert pairs
        probs = weights[t, risk, goal]
        tier = tiers["tiers"][t-1]
        for row in rows:
            if row["id"] != goal:
                continue
            plan = plans[goal, row["variant"]]
            for edition in ("material", "socket"):
                family = rewards["families"][card[edition]]
                assert family["review"] == edition
                identity = card["site"], row["variant"], edition
                assert identity not in offers
                outcomes = Counter()
                for roll in range(100):
                    i = next(i for i in range(3) if roll < sum(probs[:i+1]))
                    names = family["items"]
                    outcomes[names[i if len(names) > 1 else 0], family["counts"][i]] += 1
                    draws += 1
                assert list(outcomes.values()) == probs
                for index, (r, s) in enumerate(pairs):
                    schedules.add((card["site"], row["variant"], r, s, risk))
                    offers[identity].append(dict(
                        revision=rewards["revision"], site=card["site"], objective=goal, variant=row["variant"],
                        edition=edition, family=card[edition], outcomes=[(*k, v) for k, v in outcomes.items()],
                        tier=t, band=tier["reward_band"], risk=risk, tickets=tier["entry_tickets"],
                        radius_m=r, spread_m=s, layout_index=index, ordered_pairs=pairs,
                        route_sha256=plan["route_sha256"], resolved_sha256=plan["resolved_sha256"],
                        draw=tiers["shared"]["draw"], arm=rewards["earning_trial"]["arm"],
                        fee=0, mode=rewards["delivery_mode"]))
    assert len(offers) == 28 and draws == 2800 and sum(map(len, offers.values())) == 48
    assert Counter(k[-1] for k in schedules) == {"standard": 16, "higher": 8}
    assert sum(len(v) for v in offers.values() if v[0]["family"] == "component") == 12
    assert sum(len(v) for v in offers.values() if v[0]["objective"] != "purge") == 24
    check_admission(offers, digest)
    old = load(FIX / "historical_grant.json")
    same(old["schema_version"], 1, "historical control")
    assert set(old) == {"schema_version", "scope", "source", "grant_fixtures"}
    assert old["scope"] == "engineering_control_only"
    assert old["source"] == "12d675586ef77a3411da4d810b4f6faf2ed0f300"
    check_delivery(old["grant_fixtures"])
    print("6 route and roster hash pairs, 36 marks, 12 layouts, 21 distributions, 28 held offers, 2800 draws.")
    print("24 site/route/layout combinations, 48 layout editions, 48 ordered same-risk swaps rejected.")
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
    risk = docs["modifiers"]["risk"]
    standard, higher = risk["standard"], risk["higher"]
    mutations = (
        ("rewards", ["revision"], "overlap.1"),
        ("rewards", ["tier_schema_version"], 3),
        ("rewards", ["objective_schema_version"], 4),
        ("rewards", ["ordinary_cards", 0, "site"], "stonemire"),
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
        ("objectives", ["schema_version"], 4),
        ("tiers", ["schema_version"], 3),
        ("tiers", ["shared", "objective_schema_version"], 4),
        ("tiers", ["shared", "contact_ceiling"], 300),
        ("tiers", ["routes", 0, "route_sha256"], "0"*64),
        ("tiers", ["routes", 0, "resolved_sha256"], "0"*64),
        ("modifiers", ["schema_version"], 3),
        ("modifiers", ["risk", "standard"], standard[1:]),
        ("modifiers", ["risk", "higher"], higher + [standard[0]]),
        ("modifiers", ["risk", "higher"], higher + [[4, 17, 9]]),
        ("modifiers", ["risk", "standard", 0, 0], True),
        ("modifiers", ["risk", "standard", 0, 1], 16.0),
        ("modifiers", ["risk"], risk | {"default": "standard"}),
        ("modifiers", ["risk"], dict(standard=standard[:-1] + higher[-1:], higher=higher[:-1] + standard[-1:])),
        ("tiers", ["routes", 0, "pack_sizes", -1], 24),
        ("progression", ["economy", "credit_thresholds_pct"], [[10], [20]]),
    )
    for key, path, bad in mutations:
        test = deepcopy(docs)
        target = test[key]
        for field in path[:-1]:
            target = target[field]
        target[path[-1]] = bad
        reject(lambda: check_all(test))
    print(f"25 invalid supplied files and {len(mutations)} contract mutations rejected.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-displays", action="store_true", help="Included in the default route digest checks")
    parser.parse_args()
    sources = inputs()
    check_all(sources)
    negatives(sources)
