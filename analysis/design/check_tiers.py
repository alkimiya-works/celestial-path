"""Offline checks for the held tier and modifier drafts. No runtime or archive access."""

from argparse import ArgumentParser
from collections import Counter
from copy import deepcopy
from hashlib import sha256
from itertools import combinations, product
import json
from math import cos, dist, isclose, sin, tau
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]
DESIGN = ROOT / "design"
DATA = DESIGN / "data"
FIXTURE = Path(__file__).parent / "fixtures/pr31/objectives.json"
DOC = (DESIGN / "TIERS.md").read_text("utf-8")
HOLD = "hold_for_live_verification"
ROUTES = {
    ("purge", "normal"): "Purge",
    ("hunt", "normal"): "Hunt",
    ("twisted_chronicle", "normal"): "Twisted Alliance",
    ("purge", "crossroads"): "Crossroads",
    ("hunt", "dispatch"): "Dispatch",
    ("twisted_chronicle", "broken_ranks"): "Broken Ranks",
}


def unique(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("duplicate JSON field")
    return result


def invalid(value):
    raise ValueError(f"invalid number {value}")


def load(path):
    return json.loads(path.read_text("utf-8"), object_pairs_hook=unique, parse_constant=invalid)


def canonical(data):
    return json.dumps(data, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False)


def digest(data):
    return sha256(canonical(data).encode("utf-8")).hexdigest()


def same(actual, expected, label):
    # Also reject bool/int and float/int substitutions in locked JSON fields.
    if canonical(actual) != canonical(expected):
        raise ValueError(f"stale or incompatible {label}")


def named_actors(actors):
    rows = load(ROOT / "data/2.06.1/poc2_keys.json")["resolved"]
    assert len(actors) == len(set(actors.values())) == 7
    for alias, name in actors.items():
        matches = [r for r in rows if r["name"] == name and r["table"] == "characterinfo"]
        assert matches and alias in name.lower(), name
        for row in matches:
            same(row["archives"], ["characterinfo", "characterinfo.dlc_01"], name)
            same(row["spawn_actor_type"], 3, name)
            if "companion_screen" in row:
                same(row["companion_screen"], dict(_isHirable=0, _mercenaryInfo=255,
                     _ownedMercenaryCharacterInfo=0, _vehicleInfo=0), name)


def check_shared(tiers, data):
    shared, admission = data["shared"], data["admission"]
    same(data["schema_version"], 4, "objectives schema")
    assert data["status"] == HOLD and data["example_field"] == "RoguelikeField"
    assert data["chapters"] == ["Opening", "Pressure", "Turn", "Final approach"]
    assert admission["tiers"] == ["I", "II", "III", "IV", "V"]
    assert admission["minimum_active_s"] == 300 and admission["preferred_faced"] == [100, 300]
    assert admission["live_allowlist"] == data["elite_draw"]["live_allowlist"] == []
    assert data["elite_draw"]["status"] == "withheld" and data["elite_draw"]["revision"] == "ink.2"
    assert shared["contacts"]["source"] == "timecoded_footage_only"
    assert shared["contacts"]["actual_active_s"] is shared["contacts"]["actual_faced"] is None
    assert shared["terminal"]["kind"] == "ordinary"
    assert shared["terminal"]["boss_count"] == shared["terminal"]["boss_requests"] == 0
    same(shared["setup"], dict(layout="player_relative_ring", wave_size=24, next_wave_at=2,
         ring=6, radius_m=14, spread_m=6, interval_ms=150, wave_gap_ms=2000, min_fps=15,
         track_max=1024, track_reserve=16, tracks_per_primary=2, ordinary_test_boss=0,
         run_limit_s=None), "density settings")
    actors = dict(hp_stat="Hp", max_hp_add=0, refill_current=False,
                  multipliers=dict(hp=1, damage=1, defence=1, speed=1))
    same(tiers["shared"], dict(field=data["example_field"], objective_schema_version=4,
         minimum_active_s=300, preferred_faced=[100, 300], setup=shared["setup"],
         contacts=shared["contacts"], terminal=shared["terminal"], all_actors=actors,
         test_clock="elapsed_since_run_start", storage="external_profile_only", live_allowlist=[]),
         "ordinary tier contract")
    named_actors(data["actors"])


def derive(data, route):
    """Rebuild the v4 seed-17 effect roster and both identities from source recipes."""
    payload = {k: v for k, v in data.items() if k not in ("objectives", "alternates")}
    payload.update({k: route[k] for k in ("id", "variant", "title", "preview", "schedule")})
    payload["groups"] = {g: data["groups"][g] for chapter in route["schedule"] for pack in chapter for g in pack}
    revision = digest(payload)
    spec = data["elite_draw"]
    assert spec["fixture_seed"] == 17 and spec["groups_per_chapter"] == [1, 1, 2, 2]

    def index(label, number, size):
        return int(digest([revision, spec["fixture_seed"], label, number]), 16) % size

    packs, sizes, chosen = [], [], []
    roles = Counter()
    pacts = 0
    last = sum(map(len, route["schedule"]))
    for chapter, (rows, quota) in enumerate(zip(route["schedule"], spec["groups_per_chapter"], strict=True), 1):
        pool = []
        for names in rows:
            p = len(packs) + 1
            groups, eligible = [], []
            local = Counter()
            for g, name in enumerate(names, 1):
                recipe = data["groups"][name]
                rule, members = recipe["rule"], []
                for alias in recipe["members"]:
                    role, = [k for k, v in data["rules"][rule]["roles"].items() if alias in v]
                    members.append(dict(actor=data["actors"][alias], role=role))
                    local[role] += 1
                groups.append(dict(name=name, rule=rule, members=members, mark=None))
                if rule == "pursuit" and not any(m["role"] == "escort" for m in members):
                    continue
                if len(members) == 4 and members[0] != members[3] and members[1] != members[2]:
                    eligible.append(g)
            if local["soldier"] or local["raider"]:
                assert local["soldier"] == local["raider"] in (4, 6)
                pacts += 1
                eligible = [g for g in eligible if groups[g-1]["rule"] == "pact"]
            if 1 < p < last and eligible and local.total() == 24:
                pool.append((p, eligible))
            roles.update(local)
            sizes.append(local.total())
            packs.append(dict(chapter=chapter, direction=(p-1) % 6, groups=groups))
        assert len(pool) >= quota
        for _ in range(quota):
            p, eligible = pool.pop(index("pack", len(chosen)+1, len(pool)))
            chosen.append((p, eligible[index("group", p, len(eligible))]))
    marks = []
    for i, (p, g) in enumerate(sorted(chosen)):
        effect = spec["modes"]["effect"][index("bag", i//2+1, 2) ^ (i % 2)]
        packs[p-1]["groups"][g-1]["mark"] = effect
        marks.append([p, g, effect])
    total, spared = roles.total(), roles["escort"] + roles["soldier"]
    assert sizes == [min(24, total-start) for start in range(0, total, 24)]
    return dict(pack_count=last, pack_sizes=sizes, group_count=sum(len(p["groups"]) for p in packs),
                planned_primaries=total, minimum_target_deaths=total-spared, max_withdrawals=spared,
                role_counts=dict(roles), pacts=pacts, marked_groups=len(marks), marked_primaries=4*len(marks),
                route_sha256=revision, fixture_draw=marks, resolved_sha256=digest(packs)), packs


def routes(tiers, data, actual):
    check_shared(tiers, data)
    assert set(data["alternates"]) == {"routes"}
    assert len(data["objectives"]) == len(data["alternates"]["routes"]) == 3
    planned, roster = {}, {}
    for alternate, rows in enumerate((data["objectives"], data["alternates"]["routes"])):
        for route in rows:
            identity = route["id"], route["variant"]
            assert identity not in planned and route["title"] == ROUTES[identity]
            assert (identity[1] != "normal") == bool(alternate)
            fields = {"id", "variant", "title", "preview", "schedule"}
            assert set(route) == (fields | {"plan"} if actual else fields), "missing or unexpected route fields"
            plan, packs = derive(data, route)
            if actual:
                same(route["plan"], plan, f"objective plan {identity}")
            planned[identity], roster[identity] = plan, packs
    assert list(planned) == list(ROUTES), "unexpected v4 route order or identity"
    assert set(data["groups"]) == {g["name"] for packs in roster.values() for p in packs for g in p["groups"]}
    assert len(tiers["routes"]) == len(planned)
    checked = set()
    for row in tiers["routes"]:
        key = row["id"], row["variant"]
        assert key not in checked
        checked.add(key)
        plan = planned[key]
        summary = {k: v for k, v in plan.items() if k not in ("role_counts", "fixture_draw")}
        same(row, dict(id=key[0], variant=key[1], **summary), f"tier route {key}")
        stats = [ROUTES[key], f'{row["pack_count"]-1} × 24 + {row["pack_sizes"][-1]}',
                 row["group_count"], f'24/{row["planned_primaries"]}', row["minimum_target_deaths"],
                 row["max_withdrawals"], row["pacts"]]
        assert "| " + " | ".join(map(str, stats)) + " |" in DOC, key
    return planned, roster

def geometry(setup, limits, radius, spread):
    """Nominal, stationary screens only. No terrain or actor dimensions are known."""
    inner, outer = radius - spread, radius + spread
    chord = 2 * spread * sin(tau / (2 * setup["wave_size"]))
    gap = 2 * radius * sin(tau / (2 * setup["ring"])) - 2 * spread
    return (limits["radius_m"][0] <= radius <= limits["radius_m"][1]
            and limits["spread_m"][0] <= spread <= limits["spread_m"][1]
            and inner >= limits["min_radius_minus_spread_m"] and outer <= limits["max_radius_plus_spread_m"]
            and chord >= limits["min_member_chord_m"] and gap + 1e-10 >= limits["min_adjacent_circle_gap_m"])


def positions(setup, radius, spread, pack, n, turn=0, shift=(0, 0)):
    a = tau * (pack % setup["ring"]) / setup["ring"] + turn
    for m in range(n):
        b = a + tau*m/setup["wave_size"]
        yield (shift[0] + radius*sin(a) + spread*sin(b), shift[1] + radius*cos(a) + spread*cos(b))


def check_overlap(setup, limits, radius, spread, sizes):
    floor = limits["min_member_chord_m"]
    waves = [list(positions(setup, radius, spread, i, n)) for i, n in enumerate(sizes)]
    for i, wave in enumerate(waves):
        assert len(wave) == sizes[i] and min(dist(x, y) for x, y in combinations(wave, 2)) >= floor
        assert all(radius-spread-1e-10 <= dist((0, 0), x) <= radius+spread+1e-10 for x in wave)
        if i:
            # Bound any two stationary survivors from the previous pack, including the wrap 6 -> 1.
            assert min(dist(x, y) for x, y in product(waves[i-1], wave)) + 1e-10 >= 1.5
    assert waves[-1] == waves[(len(waves)-1) % 6][:sizes[-1]]
    assert isclose(dist(waves[0][0], waves[0][1]), 2*spread*sin(tau/48))
    assert isclose(dist((0, 0), waves[0][12]), radius-spread)
    # One earlier survivor can invalidate a whole otherwise plausible offer.
    old = waves[0][0]
    assert dist(old, waves[6][0]) < floor
    assert dist(old, next(positions(setup, radius, spread, 1, 1, turn=-tau/6))) < floor
    drift = tuple(a-b for a, b in zip(old, waves[1][0]))
    assert dist(old, next(positions(setup, radius, spread, 1, 1, shift=drift))) < floor
    step = tuple(a-b for a, b in zip(old, waves[0][1]))
    assert dist(old, list(positions(setup, radius, spread, 0, 2, shift=step))[1]) < floor
    # An initially safe outer edge can cross a hypothetical boundary during requests.
    assert dist((0, 0), old) < radius+spread+1 < dist((0, 0), (old[0], old[1]+2))


def layouts(tier, setup, pool):
    limits, risk = pool["limits"], pool["risk"]
    axes = []
    for slot, field in zip(pool["selection"]["order"], pool["selection"]["sort_by"], strict=True):
        choices = {}
        for mod in pool["modifiers"]:
            if mod["slot"] != slot:
                continue
            assert mod["set"] == field
            values = mod["values_by_tier"]
            assert len(values) == 5
            cells = [mod["name"], mod["preview"], "R" if slot == "prefix" else "S"]
            cells += [" or ".join(map(str, v)) or "—" for v in values]
            assert "| " + " | ".join(cells) + " |" in DOC, mod["id"]
            for value in values[tier["tier"]-1]:
                assert type(value) in (float, int) and value != setup[field] and value not in choices
                assert (value < setup[field]) == (mod["id"] in {"folded", "tight_binding"})
                choices[value] = mod["id"]
        assert int(bool(choices)) == tier[slot + "es"]
        axes.append(choices or {setup[field]: None})
    valid = {}
    for r, s in sorted(product(*axes)):
        prefix, suffix = axes[0][r], axes[1][s]
        if [prefix, suffix] in pool["selection"]["excluded_pairs"] or not geometry(setup, limits, r, s):
            continue
        rule = risk["higher_if_any"]
        high = r <= rule["radius_at_most_m"] or r+s >= rule["outer_reach_at_least_m"]
        valid[r, s] = dict(prefix=prefix, suffix=suffix, radius_m=r, spread_m=s,
                           risk="higher" if high else risk["default"])
    assert all(set(axis) == {pair[i] for pair in valid} for i, axis in enumerate(axes)), "dead affix value"
    return valid


def check_layouts(tiers, pool):
    assert set(pool) == {"schema_version", "status", "selection", "limits", "modifiers", "risk"}
    same(pool["selection"], dict(scope="whole_schedule_before_entry", order=["prefix", "suffix"],
         sort_by=["radius_m", "spread_m"], weight_per_legal_tuple=1,
         excluded_pairs=[["unfurled", "tight_binding"]], on_empty="withhold_chronicle",
         on_stale="withhold_chronicle"), "roll policy")
    same(pool["risk"], dict(default="standard", higher_if_any=dict(radius_at_most_m=13,
         outer_reach_at_least_m=25)), "risk enum or thresholds")
    same(pool["limits"], dict(radius_m=[12.5, 18], spread_m=[5.5, 8], min_radius_minus_spread_m=7,
         max_radius_plus_spread_m=26, min_member_chord_m=1.4, min_adjacent_circle_gap_m=1.5), "limits")
    names = [("folded", "Converging"), ("unfurled", "Receding"),
             ("tight_binding", "of Close Ranks"), ("loose_leaves", "of Open Ranks")]
    assert [(m["id"], m["name"]) for m in pool["modifiers"]] == names
    assert all(set(m) == {"id", "slot", "name", "set", "values_by_tier", "preview"} for m in pool["modifiers"])
    setup = tiers["shared"]["setup"]
    assert not geometry(setup, pool["limits"], 14, 5)
    assert not geometry(setup, pool["limits"], 13, 6.5)
    assert not geometry(setup, pool["limits"], 17, 8)
    expected = [
        ("I", 0, 0, [(14, 6)]),
        ("II", 1, 0, [(13.5, 6), (16, 6)]),
        ("III", 0, 1, [(14, 5.5), (14, 6.25)]),
        ("IV", 1, 1, [(13, 5.5), (16, 6.5), (16, 7)]),
        ("V", 1, 1, [(12.5, 5.5), (17, 7.5), (18, 7.5), (18, 8)]),
    ]
    choices = {}
    for t, (tier, (band, p, s, pairs)) in enumerate(zip(tiers["tiers"], expected, strict=True), 1):
        seconds = 1200 + 300*(p+s)
        same(tier, dict(tier=t, reward_band=band, prefixes=p, suffixes=s,
             entry_tickets=int(t>1), test_limit_s=seconds), f"tier {band}")
        assert f"| {band} | {p} + {s} | {int(t>1)} | {seconds} |" in DOC
        legal = layouts(tier, setup, pool)
        assert list(legal) == pairs, band
        assert {k for k in pairs if legal[k]["risk"] == "higher"} == (
            set() if t < 4 else {(13, 5.5)} if t == 4 else {(12.5, 5.5), (18, 7.5), (18, 8)})
        line = ", ".join(f"({r}, {s})" + ("*" if legal[r, s]["risk"] == "higher" else "") for r, s in pairs)
        assert f"| {band} | `{line}` |" in DOC
        for r, spread in pairs:
            for row in tiers["routes"]:
                check_overlap(setup, pool["limits"], r, spread, row["pack_sizes"])
        choices[t] = legal
    return choices


def gate(setup, n, room, earlier, gap, fps):
    live = sum(earlier)
    if room < setup["tracks_per_primary"]*n + setup["track_reserve"]:
        return "no_room"
    if gap < setup["wave_gap_ms"]:
        return "gap"
    if live > setup["next_wave_at"]:
        return "alive"
    if live and 0 < fps < setup["min_fps"]:
        return "fps"
    return "go"


def check_gates(setup, plans):
    for plan in plans.values():
        room = setup["track_max"]
        for n in plan["pack_sizes"]:
            need = 2*n + 16
            assert room >= need and gate(setup, n, need-1, [3], 0, 14) == "no_room"
            assert gate(setup, n, need, [3], 1999, 14) == "gap"
            assert gate(setup, n, need, [1, 2], 2000, 14) == "alive"
            assert gate(setup, n, need, [1, 1], 2000, 14) == "fps"
            for earlier, fps in (([0], 1), ([1, 1], 0), ([1, 1], 15), ([2], 60)):
                assert gate(setup, n, need, earlier, 2000, fps) == "go" and sum(earlier)+n <= 26
            room -= 2*n  # Worst case. No credit for bodies disappearing.
        assert room == 1024 - 2*plan["planned_primaries"]


def check_terminal(tier, shared):
    """Proposed precedence on one final update. Elapsed time keeps running through recovery."""
    limit = tier["test_limit_s"] * 1000

    def update(elapsed, pending=(), signals=(), committed=None):
        if committed:
            return committed
        stops = set(signals)
        if elapsed >= limit:
            stops.add("timeout")
        for stop in shared["stops"]:
            if stop in stops:
                return stop
        if not pending and "recovering" not in signals:
            return "sealed"
        return None

    assert update(1) == update(limit-1) == "sealed"
    assert update(limit) == "timeout" and update(limit, signals=["abort"]) == "abort"
    assert update(limit, signals=["recovering"]) == "timeout"
    assert update(limit-1, signals=["recovering"]) is None
    for missing in shared["terminal"]["requires"]:
        assert update(limit-1, [missing]) is None and update(limit, [missing]) == "timeout"
    for stop in shared["stops"]:
        assert update(limit-1, signals=[stop]) == stop
        assert update(limit+1, committed=stop) == stop
        assert update(limit+1, signals=[stop], committed="sealed") == "sealed"

def eligible(cards, approved, supported):
    """Exact synthetic approval per card. An unavailable feature withholds that route."""
    ordered = sorted(cards, key=lambda c: (c["radius_m"], c["spread_m"]))
    return [c for c in ordered if digest(c) in approved and set(c["gates"]).issubset(supported)]


def select(cards, index):
    return cards[index] if type(index) is int and 0 <= index < len(cards) else None


def check_cards(tiers, pool, data, plans, choices):
    gates = data["admission"]["live_gates"] + ["test_clock", "offer", "recovery"]
    names = {m["id"]: m["name"] for m in pool["modifiers"]}
    draft = digest([tiers, pool])
    count = filters = 0
    for tier, source, key in product(tiers["tiers"], ("base", "dlc_01"), plans):
        plan = plans[key]
        required = [g for g in gates if g != "selective_departure" or plan["max_withdrawals"]]
        # Every non-empty approval set in this function is synthetic.
        cards = []
        for layout in choices[tier["tier"]].values():
            title = " ".join(filter(None, (names.get(layout["prefix"]), "Starpath", names.get(layout["suffix"]))))
            card = dict(**tier, **layout, title=title, content=source, build="trial", site="test site",
                        field=tiers["shared"]["field"], clock=tiers["shared"]["test_clock"],
                        entry="test transform", loadout="control", aid="test allowance", gates=required,
                        draft=draft, kind="ordinary", id=key[0], variant=key[1], mode="effect", seed=17,
                        investment="none", offer="test offer", route_sha256=plan["route_sha256"],
                        marks=plan["fixture_draw"], resolved_sha256=plan["resolved_sha256"])
            cards.append(card)
            if tier["tier"] == 4 and key == ("hunt", "normal") and layout["risk"] == "higher":
                assert f'{title} · IV · Hunt' in DOC
                assert f'R {card["radius_m"]} m · S {card["spread_m"]} m · Higher risk' in DOC
                assert f'{card["test_limit_s"]} s elapsed limit' in DOC
                roles = plan["role_counts"]
                assert f'{roles["leader"]} dagger leaders and {roles["courier"]} bola couriers' in DOC
                assert f'Up to {roles["escort"]} escorts' in DOC
                assert f'{plan["planned_primaries"]} planned primaries in {plan["pack_count"]} packs' in DOC
                assert data["shared"]["hud"]["open"] in DOC
        count += len(cards)
        assert not eligible(cards, data["admission"]["live_allowlist"], gates)
        approvals = set(map(digest, cards))
        for gate_name in required:
            assert not eligible(cards, approvals, set(gates)-{gate_name}), gate_name
        for saved in cards:
            for field in saved:
                stale = saved | {field: None if saved[field] is not None else "unexpected"}
                assert not eligible([stale], approvals, gates), field
            other = "higher" if saved["risk"] == "standard" else "standard"
            assert not eligible([saved | dict(risk=other)], approvals, gates)
        for flags in product((0, 1), repeat=len(cards)):
            filters += 1
            expected = [c for c, yes in zip(cards, flags) if yes]
            allowed = set(map(digest, expected))
            result = eligible(cards[::-1], allowed, gates)
            assert result == expected
            for bad in (-1, len(result), True):
                assert select(result, bad) is None
            for index, saved in enumerate(expected):
                assert select(result, index) == saved and saved in eligible(cards, allowed, gates)
                remaining = eligible(cards, allowed-{digest(saved)}, gates)
                assert saved not in remaining and select(remaining, index) != saved
    assert (count, filters) == (144, 408)
    print(f"{count} structural cards, {filters} synthetic approval subsets, zero live approvals")


def observations(trial, plans, roster, choices):
    """One local seed-17 footage annotation plus its tier context. No changes to draft state."""
    assert set(trial) == {"tier", "radius_m", "spread_m", "risk", "site", "observation"}
    assert type(trial["tier"]) is int and type(trial["site"]) is str and trial["site"].strip()
    layout = choices[trial["tier"]][trial["radius_m"], trial["spread_m"]]
    assert trial["risk"] == layout["risk"]
    item = trial["observation"]
    assert set(item) == {"run", "route_sha256", "resolved_sha256", "build", "footage",
                         "elapsed_ms", "active_ms", "exchanges"}
    assert item["build"] in ("Crowd", "Focus", "Guard", "Hybrid")
    assert all(type(item[k]) is str and item[k].strip() for k in ("run", "footage"))
    key, = [k for k, plan in plans.items() if plan["route_sha256"] == item["route_sha256"]]
    assert item["resolved_sha256"] == plans[key]["resolved_sha256"]
    elapsed = item["elapsed_ms"]
    assert type(elapsed) is int and elapsed > 0
    assert type(item["active_ms"]) is type(item["exchanges"]) is list
    end = active = 0
    for a, b in item["active_ms"]:
        assert type(a) is type(b) is int and end <= a < b <= elapsed
        active += b-a
        end = b
    seen = set()
    for time, p, g, slot, generation in item["exchanges"]:
        assert all(type(i) is int and i > 0 for i in (p, g, slot, generation))
        assert type(time) is int and any(a <= time < b for a, b in item["active_ms"])
        assert slot <= len(roster[key][p-1]["groups"][g-1]["members"])
        assert (p, g, slot) not in seen
        seen.add((p, g, slot))
    return dict(run=item["run"], route=ROUTES[key], tier=trial["tier"], site=trial["site"], **layout,
                active_ms=active, distinct_exchanges=len(seen), status="requires_footage_review")


def verify(tiers, pool, data, actual):
    assert set(tiers) == {"schema_version", "status", "shared", "routes", "tiers"}
    for draft in (tiers, pool):
        same(draft["schema_version"], 3, "tier or modifier schema")
        assert draft["status"] == HOLD
    plans, roster = routes(tiers, data, actual)
    choices = check_layouts(tiers, pool)
    check_gates(tiers["shared"]["setup"], plans)
    for tier in tiers["tiers"]:
        check_terminal(tier, data["shared"])
    check_cards(tiers, pool, data, plans, choices)
    return plans, roster, choices


def reject(fn, *args):
    try:
        fn(*args)
    except (AssertionError, IndexError, KeyError, TypeError, ValueError):
        return
    raise AssertionError(f"{fn.__name__} accepted invalid input")


def negative_tests(tiers, pool, data, actual, plans, roster, choices):
    drafts = (tiers, pool, data)
    cases = [
        ((0, "shared", "terminal", "boss_requests"), 1),
        ((0, "tiers", 2, "candidates"), []),
        ((0, "tiers", 0, "entry_tickets"), False),
        ((0, "tiers", 4, "test_limit_s"), 900),
        ((0, "routes", 1, "active_s"), 300),
        ((0, "routes", 2, "resolved_sha256"), "changed"),
        ((0, "routes", 3, "variant"), "normal"),
        ((1, "limits", "min_adjacent_circle_gap_m"), 0),
        ((1, "risk", "default"), "normal"),
        ((1, "selection", "excluded_pairs"), []),
        ((1, "modifiers", 3, "values_by_tier", 2), [7]),
        ((2, "schema_version"), 3),
        ((2, "actors", "axe"), "unknown"),
        ((2, "shared", "setup", "next_wave_at"), 3),
        ((2, "shared", "contacts", "actual_faced"), 238),
        ((2, "shared", "hud", "open"), "stale"),
        ((2, "elite_draw", "live_allowlist"), ["all"]),
        ((2, "objectives", 1, "schedule", 0, 0, 0), "net"),
        ((2, "alternates", "routes", 1, "preview"), "stale"),
    ]
    for path, bad in cases:
        changed = deepcopy(drafts)
        target = changed
        for field in path[:-1]:
            target = target[field]
        target[path[-1]] = bad
        reject(verify, *changed, actual)
    # Real inputs require complete plans, even when a valid fixture would be available.
    reject(routes, tiers, data, not actual)
    sample = next(iter(plans.values()))
    item = dict(run="synthetic", build="Guard", footage="test only", route_sha256=sample["route_sha256"],
                resolved_sha256=sample["resolved_sha256"], elapsed_ms=5, active_ms=[[0, 2], [3, 5]],
                exchanges=[[1, 1, 1, 1, 1]])
    trial = dict(tier=1, radius_m=14, spread_m=6, risk="standard", site="test only", observation=item)
    assert observations(trial, plans, roster, choices)["active_ms"] == 4
    for bad in (dict(risk="higher"), dict(spread_m=5), dict(tier=True)):
        reject(observations, trial | bad, plans, roster, choices)
    for bad in (dict(active_ms=[[0, 2], [1, 3]]), dict(resolved_sha256="stale"), dict(footage=""),
                dict(exchanges=item["exchanges"]*2), dict(exchanges=[[2, 1, 1, 1, 1]]),
                dict(exchanges=[[1, 1, 1, 5, 1]])):
        reject(observations, trial | dict(observation=item | bad), plans, roster, choices)
    print(f"{len(cases)+1} invalid drafts and 9 invalid observations rejected")


def check_links():
    count = 0
    for page in DESIGN.glob("*.md"):
        for link in re.findall(r"\]\(([^)]+)\)", page.read_text("utf-8")):
            if link.startswith("https://"):
                continue
            path, _, fragment = link.partition("#")
            target = page.parent / path if path else page
            assert target.exists(), (page.name, link)
            if fragment:
                headers = re.findall(r"^#+ (.*)$", target.read_text("utf-8"), re.M)
                assert fragment in {re.sub(r"[^\w -]", "", h.lower()).replace(" ", "-") for h in headers}, link
            count += 1
    print(f"{count} local links including anchors")


def main():
    if not __debug__:
        raise SystemExit("Run without -O to enable all checks.")
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--observations", type=Path, help="local tier context and v4 footage annotation")
    args = parser.parse_args()
    source = DATA / "objectives.json"
    try:
        source.lstat()
        actual = True
    except FileNotFoundError:
        actual = False
    print("Checkout design/data/objectives.json" if actual else "FIXTURE pr31/objectives.json (no checkout objectives)")
    data = load(source if actual else FIXTURE)
    tiers, pool = load(DATA / "tiers.json"), load(DATA / "modifiers.json")
    results = verify(tiers, pool, data, actual)
    negative_tests(tiers, pool, data, actual, *results)
    check_links()
    print("Six v4 routes, 36 marked groups, 12 layouts. Offline only. All held.")
    if args.observations:
        print(canonical(observations(load(args.observations), *results)))


if __name__ == "__main__":
    try:
        main()
    except (AssertionError, AttributeError, IndexError, KeyError, OSError, TypeError, ValueError) as error:
        raise SystemExit(f"Tier check failed: {error or 'invalid draft, preview or observation'}") from error
