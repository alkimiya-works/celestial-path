"""Verify the full-map tier proposal without writing files, spawning actors or accessing the network."""

from collections import Counter
from copy import deepcopy
from decimal import Decimal as D, ROUND_DOWN, ROUND_HALF_UP
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import re
import subprocess
import sys
from typing import NamedTuple

ROOT = Path(__file__).resolve().parents[2]
DESIGN = ROOT / "design"
# Pending #28 inputs, checked as sorted JSON so Git and streamed drafts agree.
PINS = (
    (2, "6eabc27280bb4dcf14d84da3d5fba3cb8009ee60", "8d9e776923ba3edbe020cd5395b3dd2f087ee9285f8ad1bcc8cbeeae59f17894"),
    (3, "4c5abd722d171acf8f209a5d62d51f08eee897b0", "2cd90701e967e289f1fe98baad1fb407d964498567de164f15a1a55fc2531aa0"),
    (3, "318fdf9ca6a411fd0dfc7d21fd33b7a0d96b5717", "fa2e858f125af7803cbd7b947edeb68e132b9bad6ea0647de4fbd245955f9dad"),
)
DOC = (DESIGN / "TIERS.md").read_text("utf-8")
HOLD = "hold_for_live_verification"
LABELS = {"purge": "Purge", "hunt": "Hunt", "twisted_chronicle": "Twisted Alliance",
          "crossroads": "Crossroads", "dispatch": "Dispatch", "broken_ranks": "Broken Ranks"}


def unique(pairs):
    result = dict(pairs)
    assert len(result) == len(pairs), "Duplicate JSON field"
    return result


def draft(name):
    return json.loads((DESIGN / "data" / f"{name}.json").read_bytes(), parse_float=D, object_pairs_hook=unique)


def objectives():
    """Read historical v2, original v3 and display v3. Reject an unreviewed local replacement."""
    decoder = json.JSONDecoder(object_pairs_hook=unique)
    stream = sys.stdin.read().strip() if sys.argv[1:] == ["-"] else None
    for version, pin, expected in PINS:
        if stream is not None:
            obj, end = decoder.raw_decode(stream)
            # Older commands stream only the v2 fixture. Read remaining pins from Git.
            stream = stream[end:].strip() or None
        else:
            ref = pin + ":design/data/objectives.json"
            try:
                obj = decoder.decode(subprocess.check_output(["git", "show", ref], cwd=ROOT,
                                                             stderr=subprocess.PIPE).decode())
            except subprocess.CalledProcessError:
                raise SystemExit("Missing objective snapshot. See design/TIERS.md for the stdin command.") from None
        canonical = json.dumps(obj, sort_keys=True)
        assert sha256(canonical.encode()).hexdigest() == expected, f"Expected #28 v{version} at {pin}"
        assert obj["schema_version"] == version and obj["status"] == HOLD
        print(f"Objectives v{version} at {pin}, SHA-256 {expected}")
        yield json.loads(canonical, parse_float=D)
    assert not stream, "Unexpected trailing input"
    local = DESIGN / "data/objectives.json"
    if local.exists():
        assert json.dumps(decoder.decode(local.read_text("utf-8")), sort_keys=True) == canonical, (
            "Unreviewed local objectives. Compare with the display v3 pin before integration."
        )


def check_display(original, display):
    """Keep the original route hash inputs intact. Only nine reviewed strings may differ."""
    expected = deepcopy(original)
    expected["shared"]["hud"].update(setup="Opening Starpath", abort="Run abandoned",
                                     player_death="You fell", run_failed="Run failed")
    draw = expected["elite_draw"]
    draw["formation"]["turnleaf"]["tell"] = "Inward arrow • Rear to point"
    draw["effect"]["fleet_script"]["tell"] = "Rush • Two chevrons • Closing fast"
    draw["effect"]["chorus"]["tell"] = "Chorus • Linked rings • Stronger hits together"
    alliance, = (r for r in expected["objectives"] if r["id"] == "twisted_chronicle")
    alliance["title"] = "Twisted Alliance"
    alliance["preview"] = ("Clear the bandit groups. Break each pact by defeating all Hernand "
                           "soldiers or all raiders. The survivors withdraw.")
    assert display == expected and display["shared"]["hud"]["clear"] == "Rift sealed"
    for row in display["objectives"] + display["alternates"]["routes"]:
        key = row["id"] if row["variant"] == "normal" else row["variant"]
        assert row["title"] == LABELS[key]


def check_legacy_contract(data, shared):
    base, setup = data["shared"], data["shared"]["setup"]
    gates = data["admission"]
    assert gates["tiers"] == ["I", "II", "III", "IV", "V"] and gates["minimum_scale"] == [50, 100]
    assert data["chapters"] == ["Opening", "Pressure", "Turn", "Final approach"]
    assert shared["objective_schema_version"] == data["schema_version"] == 2
    assert shared["preferred_faced"] == gates["preferred_faced"] == [100, 300]
    assert shared["minimum_active_s"] == gates["minimum_active_s"] == 300
    assert shared["field"] == data["example_field"] == "RoguelikeField"
    assert shared["active_encounters"] == setup["active_encounters"] == 1
    assert shared["primary_limit_per_encounter"] == setup["primary_limit_per_encounter"] == 12
    assert shared["layout"] == dict(type="player_relative_ring", radius_m=12, spread_m=2.5, interval_ms=150)
    assert setup["layout"] == shared["layout"]["type"] and setup["spawn_interval_ms"] == [150, 250]
    assert shared["all_actors"] == dict(hp_stat="Hp", max_hp_add=0, refill_current=False,
                                        multipliers=dict(hp=1, damage=1, defence=1, speed=1))
    assert base["contacts"]["actual_faced"] is None and base["contacts"]["actual_active_s"] is None
    assert base["contacts"]["count_once"] == "first_live_exchange_with_bound_primary"
    assert base["credit"]["identity"] == ["run", "attempt", "encounter", "pack", "slot", "spawn_instance"]
    assert not base["credit"]["killer_required"] and base["credit"]["player_kills"] == "confirmed_player_source_only"
    boss = base["boss"]
    assert shared["boss_count"] == boss["count"] == boss["reward_requests_per_cleared_run"] == 1
    assert boss["reward_requests_otherwise"] == 0 and boss["clear"] == "first_confirmed_death_of_active_boss"
    assert set(boss["requires"]) == {"all_encounters_settled", "no_outstanding_requests", "safe_capacity_and_placement"}
    assert base["stop_before_progress"] == ["abort", "player_death", "timeout", "boundary_failure"]
    rows = json.loads((ROOT / "data/2.06.1/poc2_keys.json").read_bytes())["resolved"]
    names = {row["name"] for row in rows if row["table"] == "characterinfo"
             and set(row["archives"]) == {"characterinfo", "characterinfo.dlc_01"}}
    actors = data["actors"]
    assert len(actors) == len(set(actors.values())) == 7 and set(actors.values()) <= names
    assert all(alias in name.lower() for alias, name in actors.items())


def rounded(value):
    return value.quantize(D(".01"), rounding=ROUND_HALF_UP)


def timing(data, total, minimum, mixed, chapters):
    """Reproduce historical v2 estimates with one boss and no credit for turnover."""
    t = data["timing"]
    control = t["control"]
    rates = [((row["pack_s"] - row["binding_s"]) / control["primaries"]).quantize(D(".01"), rounding=ROUND_DOWN)
             for row in (control["standard"], control["mixed"])]
    assert rates == [D("1.95"), D("2.10")]
    out = {}
    for pace in ("fast", "typical", "slow"):
        case = t[pace]
        deaths = minimum + (total - minimum) * case["optional_death_fraction"]
        pact = deaths - (total - mixed) if mixed else 0
        combat = (deaths - pact) * rates[0] + pact * (rates[0] if pace == "fast" else rates[1])
        move = (chapters - 1) * case["move_per_chapter_change_s"]
        out[pace] = combat * case["pack_time_factor"] + move + case["boss_s"]
    cases = {case["id"]: case for case in t["stress"]}
    for key, case in cases.items():
        out[key] = minimum * rates[0] * case["pack_time_factor"] + case["boss_s"]
    extreme = data["alternates"]["stress"]
    assert extreme["pre_contact_deaths"] == 2 and extreme["pack_time_case"] == "extreme"
    assert extreme["boss_s"] == extreme["move_per_chapter_change_s"] == 0
    engaged = minimum - extreme["pre_contact_deaths"]
    cost = rates[0] * cases[extreme["pack_time_case"]]["pack_time_factor"]
    out["early_fall"] = engaged * rates[0] * cases["burst_fall"]["pack_time_factor"]
    out["combined_stress"] = engaged * cost
    out["four_early"] = (engaged - 2) * cost
    floor = data["admission"]["minimum_active_s"]
    assert out["slow"] > out["typical"] > out["fast"] >= floor
    misses = {key for key, value in out.items() if value < floor}
    if minimum == 238:
        assert misses == {"early_fall", "extreme", "combined_stress", "four_early"}
    else:
        assert misses == ({"four_early"} if minimum == 260 else set())
    return {k: rounded(v) for k, v in out.items()}


def expand(data, shared, route, row, label):
    """Check the shared roster and v2 control times against the frozen tier rows."""
    recipes = data["encounters"]
    if "variant" in route:
        assert recipes.keys().isdisjoint(data["alternates"]["encounters"])
        recipes = recipes | data["alternates"]["encounters"]
    chapters = route["schedule"]
    plan, objective = route["plan"], route["id"]
    assert len(chapters) == len(data["chapters"]) == 4 and all(chapters)
    shapes, roles, kinds = Counter(), Counter(), Counter()
    packs = minimum = 0
    resolved = []
    for index, chapter in enumerate(chapters):
        for key in chapter:
            fight = recipes[key]
            groups, kind = fight["packs"], fight["rule"]
            rule = data["rules"][kind]
            n, sizes = len(groups), {len(g) for g in groups}
            size, = sizes
            assert n in (2, 3) and size in (3, 4) and n * size <= shared["primary_limit_per_encounter"]
            shapes[f"{n}x{size}"] += 1
            packs += n
            kinds[kind] += 1
            local = Counter()
            roster = []
            for group in groups:
                party = []
                for alias in group:
                    role, = [r for r, names in rule["roles"].items() if alias in names]
                    party.append((data["actors"][alias], role))
                    local[role] += 1
                if kind == "pursuit":
                    assert group.count("dagger") == 1 or set(group) == {"bola"}
                if kind == "pact":
                    assert sum(a in rule["roles"]["soldier"] for a in group) == 2
                roster.append(tuple(party))
            assert rule["hostility"] == ("twisted" if kind == "pact" else "standard")
            assert rule["withdraw"] == {"pact": "living_remainder_on_goal", "sweep": "none",
                                        "pursuit": "same_pack_escorts_on_leader_death"}[kind]
            assert rule["match"] == ("any" if kind == "pact" else "all")
            goals = [local[role] for role in rule["targets"] if local[role]]
            minimum += min(goals) if rule["match"] == "any" else sum(goals)
            roles.update(local)
            resolved.append((index, key, kind, tuple(roster)))
    assert set(kinds) == {"purge": {"sweep"}, "hunt": {"pursuit"}, "twisted_chronicle": {"sweep", "pact"}}[objective]
    total = roles.total()
    assert len(resolved) == plan["encounters"] == row["encounters"] and packs == row["pack_count"]
    assert shapes == Counter(row["encounters_by_shape"]) and kinds["pact"] == plan["pacts"]
    assert total == plan["planned_primaries"] and roles == plan["role_counts"]
    assert shared["elite_role"] == "leader" and row["elites"] == dict(count=roles["leader"], out_of=total)
    assert minimum == plan["minimum_target_deaths"] and total - minimum == plan["max_withdrawals"]
    assert plan["projected_faced"] == dict(fast=minimum, typical=(total + minimum) // 2)
    lo, hi = shared["preferred_faced"]
    assert lo <= minimum <= total <= hi
    times = timing(data, total, minimum, roles["soldier"] + roles["raider"], len(chapters))
    assert times["fast"] == plan["fast_active_s"] and times["typical"] == plan["typical_active_s"]
    if "variant" in route:
        assert times["combined_stress"] == plan["combined_stress_s"]
    keys = ("fast", "typical", "slow", "combined_stress")
    assert row["active_s"] == {k: times[k] for k in keys}
    counts = " / ".join(str(shapes[s]) for s in ("2x3", "2x4", "3x3", "3x4"))
    labels = ("bandit", "leader", "courier", "escort", "soldier", "raider")
    composition = ", ".join(f"{roles[r]} {r}s" for r in labels if roles[r])
    summary = (f'| {label} | {len(resolved)} | {counts} | {packs} | 24/{total} | {composition} | '
               f'{minimum} | {total - minimum} | {minimum} / {plan["projected_faced"]["typical"]} |')
    assert summary in DOC, label
    return tuple(resolved), times


def check_ordinary(base, current, route, legacy_times, label):
    """Compare the identical v2 roster with the v3 plan, excluding historical boss time."""
    assert current["schedule"] == route["schedule"] and current["id"] == route["id"]
    assert current["variant"] == route.get("variant", "normal")
    plan = current["plan"]
    for field in ("encounters", "planned_primaries", "role_counts", "projected_faced",
                  "minimum_target_deaths", "max_withdrawals", "pacts"):
        assert plan[field] == route["plan"][field]
    payload = {k: base[k] for k in ("schema_version", "example_field", "actors", "admission",
                                     "elite_draw", "shared", "rules", "chapters")}
    payload.update({k: current[k] for k in ("id", "variant", "schedule")})
    recipes = base["encounters"] | base["alternates"]["encounters"]
    rows = [name for chapter in current["schedule"] for name in chapter]
    payload["recipes"] = {name: recipes[name] for name in rows}
    digest = sha256(json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()).hexdigest()
    assert digest == plan["route_sha256"]
    assert plan["pack_count"] == sum(len(recipes[k]["packs"]) for k in rows)
    assert plan["marked_primaries"] == 24 and plan["marked_packs"] == len(plan["fixture_draw"]) == 6
    assert all(len(recipes[rows[fight - 1]]["packs"][pack - 1]) == 4 for fight, pack, _ in plan["fixture_draw"])

    paces = ("fast", "typical", "slow")
    old = [legacy_times[k] for k in paces]
    active = [plan[f"{k}_active_s"] for k in paces]
    assert [a - b for a, b in zip(old, active)] == [8, D("23.3"), D("39.7")]
    assert plan["stress_faced"] == plan["minimum_target_deaths"] - 2
    combined = plan["stress_faced"] * D("1.95") * base["timing"]["stress"]["extreme"]
    assert combined == plan["combined_stress_s"] == legacy_times["combined_stress"]
    growth = combined * base["timing"]["stress"]["further_growth_factor"]
    assert growth < base["admission"]["minimum_active_s"] and rounded(growth) == plan["growth_stress_s"]
    before, after = (" / ".join(f"{x:.2f}" for x in values) for values in (old, active))
    assert (f'| {label} | {before} | {after} | {combined:.2f} | {legacy_times["four_early"]} | '
            f'{rounded(growth)} |') in DOC
    print(f"{label}: v2 {before}, ordinary {after}, combined {combined:.2f}, growth {rounded(growth)}")
    return digest, tuple(map(tuple, plan["fixture_draw"]))


def compare_inputs(legacy, ordinary):
    for key in ("actors", "example_field", "encounters", "chapters", "rules"):
        assert ordinary[key] == legacy[key]
    assert ordinary["alternates"]["encounters"] == legacy["alternates"]["encounters"]
    for key in ("setup", "contacts"):
        assert ordinary["shared"][key] == legacy["shared"][key]
    draw = ordinary["elite_draw"]
    assert draw["revision"] == "ink.1" and draw["fixture_seed"] == 17
    assert draw["modes"]["effect"] == ["fleet_script", "chorus"]
    assert "**Rush**" in DOC and "**Chorus**" in DOC
    assert draw["status"] == "withheld" and draw["live_allowlist"] == []
    assert draw["elite_time_credit_s"] == draw["elite_reward_requests"] == 0
    assert draw["groups_per_chapter"] == [1, 1, 2, 2] and draw["members_per_group"] == 4
    assert ordinary["shared"]["stop_before_progress"] == legacy["shared"]["stop_before_progress"] + ["interruption"]
    assert ordinary["shared"]["terminal"] == dict(
        kind="ordinary", clear="last_objective_and_confirmed_departures", boss_count=0, boss_requests=0,
        settlements_per_clear=1, settlement_identity=["kind", "run"],
        reward_requests_per_cleared_run=1, reward_requests_otherwise=0,
        requires=["all_encounters_resolved", "no_outstanding_requests", "owned_dependents_accounted_for"])


class Layout(NamedTuple):
    radius: int | D
    spread: int | D
    prefix: str | None
    suffix: str | None
    risk: str


def layouts(tier, baseline, pool):
    limits, selection = pool["limits"], pool["selection"]
    assert selection == dict(scope="whole_schedule_before_entry", order=["prefix", "suffix"],
                             sort_by=["radius_m", "spread_m"], weight_per_legal_tuple=1,
                             excluded_pairs=[["unfurled", "tight_binding"]],
                             on_empty="withhold_chronicle", on_stale="withhold_chronicle")
    assert limits == dict(radius_m=[9, 16], spread_m=[1.5, 5],
                          min_radius_minus_spread_m=6, max_radius_plus_spread_m=20)
    t = tier["tier"]
    axes = []
    for slot, field, quota in (("prefix", "radius_m", tier["prefixes"]), ("suffix", "spread_m", tier["suffixes"])):
        axis = {}
        for mod in pool["modifiers"]:
            if mod["slot"] != slot:
                continue
            assert mod["set"] == field
            values = mod["values_by_tier"]
            assert len(values) == 5
            symbol = "R" if field == "radius_m" else "S"
            cells = [mod["name"], mod["preview"], symbol] + [" or ".join(map(str, v)) or "—" for v in values]
            assert "| " + " | ".join(cells) + " |" in DOC, mod["id"]
            for value in values[t - 1]:
                assert value != baseline[field] and value not in axis
                assert limits[field][0] <= value <= limits[field][1]
                assert (value < baseline[field]) == (mod["id"] in {"folded", "tight_binding"})
                axis[value] = mod["id"]
        assert int(bool(axis)) == quota
        axes.append(axis or {baseline[field]: None})
    legal = {}
    for r, s in product(*axes):
        p, q = axes[0][r], axes[1][s]
        if [p, q] in selection["excluded_pairs"]:
            continue
        if r - s < limits["min_radius_minus_spread_m"] or r + s > limits["max_radius_plus_spread_m"]:
            continue
        risk = "higher" if r == 9 or r - s == 6 or r + s == 20 else "standard"
        legal[r, s] = Layout(r, s, p, q, risk)
    for i, axis in enumerate(axes):
        assert set(axis) == {pair[i] for pair in legal}, (t, axis)
    expected = [
        [(12, 2.5)], [(10, 2.5), (14, 2.5)], [(12, 1.5), (12, 4)],
        [(10, 1.5), (10, 4), (14, 4)], [(9, 1.5), (15, 4), (15, 5), (16, 4)],
    ]
    assert sorted(legal) == expected[t - 1]
    assert len(axes[0]) * len(axes[1]) == [1, 2, 2, 4, 9][t - 1]
    return legal


class Trial(NamedTuple):
    """Synthetic full approvals for testing only. No live approvals are supplied."""
    source: str
    site: str
    build: str
    entry: str
    band: str
    objective: str
    variant: str
    schedule: tuple
    boss: str | None
    layout: Layout
    offer: str


def check_draws(trials, schedules):
    def draw(eligible, ticket):
        ordered = sorted(eligible, key=lambda x: x.layout[:2])
        return ordered[ticket] if 0 <= ticket < len(ordered) else None

    def revalidate(saved, eligible):
        if saved is None or not saved.offer:
            return None
        return next((current for current in eligible if current == saved), None)

    for flags in product((False, True), repeat=len(trials)):
        eligible = [x for x, flag in zip(trials, flags) if flag]
        shuffled = eligible[::-1]
        assert draw(shuffled, -1) is None and draw(shuffled, len(eligible)) is None
        for ticket, planned in enumerate(eligible):
            saved = draw(shuffled, ticket)
            # The same saved plan is checked at load and once more before travel.
            loaded = revalidate(saved, shuffled)
            assert loaded == planned and revalidate(loaded, eligible) == planned
            revoked = [x for x in eligible if x != planned]
            assert revalidate(loaded, revoked) is None
            assert draw(revoked, ticket) != saved
    for saved in trials:
        assert revalidate(None, trials) is None and revalidate(saved, []) is None
        alternate, = [key for key in schedules if key[0] == saved.objective and key[1] != saved.variant]
        stale = [
            saved._replace(build="updated"), saved._replace(site="different site"),
            saved._replace(entry="changed facing"), saved._replace(offer="changed reward"),
            saved._replace(source="base" if saved.source != "base" else "dlc_01"),
            saved._replace(boss="other boss"), saved._replace(layout=saved.layout._replace(risk="changed")),
            saved._replace(schedule=saved.schedule[::-1]),
            saved._replace(variant=alternate[1], schedule=schedules[alternate]),
        ]
        assert revalidate(saved, stale) is None
    return 2 ** len(trials)


def check_completion(schedule, rules):
    """Replay resolved encounters. The pinned stop control cannot verify a revival."""
    ordinary = "terminal" in rules
    terminal = rules["terminal"] if ordinary else rules["boss"]

    def requests(events):
        next_fight = 0
        for event in events:
            if event in rules["stop_before_progress"]:
                return 0
            if event == next_fight and next_fight < len(schedule):
                next_fight += 1
            if next_fight == len(schedule) and (ordinary or event == "boss_death"):
                return terminal["reward_requests_per_cleared_run"]
        return 0

    settled = list(range(len(schedule)))
    tail = ["boss_death", "boss_death", "receipt", "return", "reload"]
    assert requests(settled) == int(ordinary) and requests(settled + tail) == 1
    assert requests(settled[:-1] + ["departures_pending"] + tail) == 0
    for i in settled:
        assert requests(settled[:i] + ["outstanding"] + settled[i + 1:] + tail) == 0
        assert requests(settled[:i] + settled + tail) == 1
    for stop in rules["stop_before_progress"]:
        assert requests(settled[:-1] + [stop, settled[-1]] + tail) == 0
        assert requests(settled + [stop] + tail) == int(ordinary)


def check_matrix(tiers, pool, bosses, schedules, bands, ordinary):
    index = {b["name"]: b for b in bosses["candidates"]}
    assert len(index) == len(bosses["candidates"]) == 8
    assert {n for row in tiers["tiers"] for n in row["candidates"]} == index.keys()
    names = [(m["id"], m["name"]) for m in pool["modifiers"]]
    assert names == [("folded", "Converging"), ("unfurled", "Receding"),
                     ("tight_binding", "of Close Ranks"), ("loose_leaves", "of Open Ranks")]
    assert f"{names[0][1]} Starpath {names[3][1]} · IV · Hunt" in DOC
    assert f"{names[1][1]} Starpath {names[3][1]} · V · Purge" in DOC
    assert "Open Starpath" in DOC and "Hernand · IV · Twisted Alliance" in DOC
    counts, rejected, subsets = Counter(), 0, 0
    all_pairs = set(product((9, 10, 12, 14, 15, 16), (1.5, 2.5, 4, 5)))
    for t, (row, band) in enumerate(zip(tiers["tiers"], bands, strict=True), 1):
        assert row["tier"] == t and row["reward_band"] == band
        band_names = ("Opening duel", "Opening duel", "Reach and pursuit", "Sustained duel", "Air or charge")
        assert row["boss_band"] == "Historical v2 only · " + band_names[t - 1]
        assert "target_s" not in row
        candidates = row["candidates"]
        assert candidates and len(set(candidates)) == len(candidates)
        assert any("base" in index[n]["sources"] for n in candidates)
        for name in candidates:
            boss = index[name]
            low, high = boss["tier_band"]
            assert low <= t <= high and boss["_spawnActorType"] in (3, 5, 6) and not boss["_isBlocked"]
        legal = layouts(row, tiers["shared"]["layout"], pool)
        assert {k for k, v in legal.items() if v.risk == "higher"} == (
            set() if t < 4 else {(10, 4)} if t == 4 else {(9, 1.5), (15, 5), (16, 4)})
        for source, name, key in product(("base", "dlc_01"), [None] if ordinary else index, schedules):
            trials = []
            for pair in sorted(all_pairs):
                unavailable = name is not None and (name not in candidates or source not in index[name]["sources"])
                if pair not in legal or unavailable:
                    rejected += 1
                    continue
                assert source != "base" or name not in ("Boss_Satyros", "Boss_Void_Knight_1")
                trials.append(Trial(source, "test site", "build", "entry", band, *key,
                                    schedules[key], name, legal[pair], "test offer"))
                counts[source] += 1
            if trials:
                subsets += check_draws(trials, schedules)
    if ordinary:
        assert counts == {"base": 72, "dlc_01": 72} and rejected == 1296 and subsets == 408
    else:
        assert counts == {"base": 126, "dlc_01": 156} and rejected == 11238 and subsets == 792
    print("Ordinary v3" if ordinary else "Historical v2", dict(counts), rejected, "rejected,", subsets, "site filters")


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
    if not __debug__ or sys.argv[1:] not in ([], ["-"]):
        raise SystemExit("Run check_tiers.py [-] without -O. Stream v2, original v3 and display v3 in order.")
    tiers, pool, bosses = map(draft, ("tiers", "modifiers", "bosses"))
    data, ordinary, display = objectives()
    check_display(ordinary, display)
    assert all(d["schema_version"] == 2 and d["status"] == HOLD for d in (tiers, pool, data))
    assert bosses["schema_version"] == 1 and bosses["status"] == "pending_playtest"
    shared = tiers["shared"]
    check_legacy_contract(data, shared)
    compare_inputs(data, ordinary)
    normal = {(o["id"], "normal"): o for o in data["objectives"]}
    alts = {(o["id"], o["variant"]): o for o in data["alternates"]["routes"]}
    assert len(data["objectives"]) == len(normal) == len(data["alternates"]["routes"]) == len(alts) == 3
    assert normal.keys().isdisjoint(alts)
    routes = normal | alts
    current = {(o["id"], o["variant"]): o for o in ordinary["objectives"] + ordinary["alternates"]["routes"]}
    assert current.keys() == routes.keys()
    schedules, cards = {}, {}
    for row in tiers["routes"]:
        key = row["id"], row["variant"]
        assert key not in schedules
        label = LABELS[row["id"] if row["variant"] == "normal" else row["variant"]]
        schedules[key], times = expand(data, shared, routes[key], row, label)
        cards[key] = check_ordinary(ordinary, current[key], routes[key], times, label)
        check_completion(schedules[key], data["shared"])
        check_completion(schedules[key], ordinary["shared"])
    assert schedules.keys() == routes.keys() and len(set(schedules.values())) == len(set(cards.values())) == 6
    for key in alts:
        assert schedules[key][0] == schedules[key[0], "normal"][0]
        assert schedules[key][-1] == schedules[key[0], "normal"][-1]
        for rows in (routes, current):
            standard, alternate = rows[key[0], "normal"]["plan"], rows[key]["plan"]
            rate = rounded(100 * standard["typical_active_s"] / alternate["typical_active_s"])
            assert f"{rate}%" in DOC
    check_matrix(tiers, pool, bosses, schedules, data["admission"]["tiers"], ordinary=False)
    check_matrix(tiers, pool, bosses, cards, ordinary["admission"]["tiers"], ordinary=True)
    check_links()
    print("Offline only. All schedules held.")


if __name__ == "__main__":
    main()
