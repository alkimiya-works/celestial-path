"""Read-only checks for the objective draft. No engine, archive or network access."""

from collections import Counter
from copy import deepcopy
from hashlib import sha256
from decimal import Decimal as D, ROUND_DOWN, ROUND_HALF_UP
from itertools import chain, combinations, product
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]
DESIGN = ROOT / "design"
DOC = (DESIGN / "OBJECTIVES.md").read_text("utf-8")
DATA = json.loads((DESIGN / "data/objectives.json").read_text("utf-8"), parse_float=D)
SHARED = DATA["shared"]
RULES = DATA["rules"]
TIMING = DATA["timing"]
ALTERNATES = DATA["alternates"]
DRAW = DATA["elite_draw"]
ROWS = DATA["encounters"] | ALTERNATES["encounters"]
TERMINAL = SHARED["terminal"]
STOPS = SHARED["stop_before_progress"]
HUNDREDTH = D("0.01")

# Current display text and the original v3 hash inputs at 4c5abd7. Never render
# the second column. These seven strings participate in the seed for every route.
HUD_TEXT = {
    "setup": ("Opening Starpath", "Entering the chronicle"),
    "abort": ("Run abandoned", "Chronicle abandoned"),
    "player_death": ("You fell", "Attempt ended • You fell"),
    "run_failed": ("Run failed", "Chronicle failed"),
}
GROUP_TEXT = {
    ("formation", "turnleaf"): ("Inward arrow • Rear to point", "Fold • Rear to point"),
    ("effect", "fleet_script"): ("Rush • Two chevrons • Closing fast", "Two strokes • Closing fast"),
    ("effect", "chorus"): ("Chorus • Linked rings • Stronger hits together", "Joined rings • Linked hits"),
}


def route_inputs(data):
    """Validate the new display before restoring only the seven historical hash values."""
    payload = {k: data[k] for k in ("schema_version", "example_field", "actors", "admission",
                                     "elite_draw", "shared", "rules", "chapters")}
    payload["shared"] = deepcopy(payload["shared"])
    payload["elite_draw"] = deepcopy(payload["elite_draw"])
    hud = payload["shared"]["hud"]
    for key, (display, original) in HUD_TEXT.items():
        if hud.get(key) != display:
            raise ValueError(f"Unexpected HUD text for {key}")
        hud[key] = original
    for (mode, mark), (display, original) in GROUP_TEXT.items():
        group = payload["elite_draw"][mode][mark]
        if group.get("tell") != display:
            raise ValueError(f"Unexpected group cue for {mark}")
        group["tell"] = original
    return payload


def check_display():
    assert [o["title"] for o in DATA["objectives"]] == ["Purge", "Hunt", "Twisted Alliance"]
    alliance = DATA["objectives"][2]
    assert alliance["preview"] == ("Clear the bandit groups. Break each pact by defeating all Hernand "
                                    "soldiers or all raiders. The survivors withdraw.")
    assert alliance["preview"] in DOC
    assert DRAW["revision"] == "ink.1" and DRAW["fixture_seed"] == 17
    assert SHARED["hud"]["clear"] == "Rift sealed"
    assert all(display in DOC for display, _ in (*HUD_TEXT.values(), *GROUP_TEXT.values()))
    overview = (DESIGN / "OVERVIEW.md").read_text("utf-8")
    for label in ("Starpath preview", "Open Starpath", "Rift sealed"):
        assert f"**{label}**" in overview and f"**{label}**" in DOC
    assert "Hernand · IV · Twisted Alliance" in overview and "**Enter the rift**" in DOC
    # A stale label must fail even though its bytes match the old hash input.
    for key, (_, original) in HUD_TEXT.items():
        stale = deepcopy(DATA)
        stale["shared"]["hud"][key] = original
        expect_stale_rejection(stale)
    for (mode, mark), (_, original) in GROUP_TEXT.items():
        stale = deepcopy(DATA)
        stale["elite_draw"][mode][mark]["tell"] = original
        expect_stale_rejection(stale)


def expect_stale_rejection(stale):
    try:
        route_inputs(stale)
    except ValueError:
        return
    raise AssertionError("Accepted stale display text")


def rounded(seconds):
    return seconds.quantize(HUNDREDTH, rounding=ROUND_HALF_UP)


def check_contract():
    assert DATA["schema_version"] == 3 and DATA["status"] == "hold_for_live_verification"
    gates = DATA["admission"]
    assert gates["minimum_scale"] == [50, 100] and gates["preferred_faced"] == [100, 300]
    assert gates["minimum_active_s"] == 300 and gates["tiers"] == ["I", "II", "III", "IV", "V"]
    assert "sustained_capacity" in gates["live_gates"] and "safe_return" in gates["live_gates"]
    assert SHARED["setup"]["active_encounters"] == 1
    assert SHARED["setup"]["primary_limit_per_encounter"] == 12
    assert SHARED["setup"]["spawn_interval_ms"] == [150, 250]
    contact = SHARED["contacts"]
    assert contact["count_once"] == "first_live_exchange_with_bound_primary"
    assert contact["actual_faced"] is None and contact["actual_active_s"] is None
    assert SHARED["credit"]["identity"] == ["run", "attempt", "encounter", "pack", "slot", "spawn_instance"]
    assert not SHARED["credit"]["killer_required"]
    assert SHARED["credit"]["player_kills"] == "confirmed_player_source_only"
    assert STOPS == ["abort", "player_death", "timeout", "boundary_failure", "interruption"]
    assert "boss" not in SHARED and TERMINAL["kind"] == "ordinary"
    assert TERMINAL["boss_count"] == TERMINAL["boss_requests"] == 0
    assert TERMINAL["settlements_per_clear"] == TERMINAL["reward_requests_per_cleared_run"] == 1
    assert TERMINAL["reward_requests_otherwise"] == 0 and TERMINAL["settlement_identity"] == ["kind", "run"]
    assert TERMINAL["clear"] == "last_objective_and_confirmed_departures"
    assert set(TERMINAL["requires"]) == {"all_encounters_resolved", "no_outstanding_requests",
                                        "owned_dependents_accounted_for"}
    assert DRAW["status"] == "withheld" and DRAW["live_allowlist"] == []
    assert DRAW["groups_per_chapter"] == [1, 1, 2, 2] and DRAW["members_per_group"] == 4
    assert DRAW["elite_time_credit_s"] == DRAW["elite_reward_requests"] == 0
    assert all(effect["support"] == "unknown" for effect in DRAW["effect"].values())
    assert all(obj["variant"] == "normal" for obj in DATA["objectives"])
    rows = json.loads((ROOT / "data/2.06.1/poc2_keys.json").read_text("utf-8"))["resolved"]
    names = {r["name"] for r in rows if r["table"] == "characterinfo" and len(r["archives"]) == 2}
    assert len(DATA["actors"]) == len(names) == 7 and set(DATA["actors"].values()) == names
    for alias, cue in zip(("axe", "mace", "bola", "dagger", "sword", "spear", "shield"),
                          ("OneHandAxe", "OneHandMace", "OneHandBola", "OneHandDagger",
                           "OneHandSword", "TwoHandSpear", "SwordShield"), strict=True):
        assert "_" + cue + "_" in DATA["actors"][alias]
    assert RULES["sweep"]["withdraw"] == "none"
    assert RULES["pursuit"]["withdraw"] == "same_pack_escorts_on_leader_death"
    assert RULES["pact"]["withdraw"] == "living_remainder_on_goal"
    assert DATA["controls"] == {"purge": "ring", "hunt": "court", "twisted_chronicle": "oath"}
    assert [o["id"] for o in DATA["objectives"]] == ["purge", "hunt", "twisted_chronicle"]
    assert [o["id"] for o in ALTERNATES["routes"]] == [o["id"] for o in DATA["objectives"]]
    assert [o["variant"] for o in ALTERNATES["routes"]] == ["crossroads", "dispatch", "broken_ranks"]
    assert DATA["encounters"].keys().isdisjoint(ALTERNATES["encounters"])
    assert DATA["chapters"] == ["Opening", "Pressure", "Turn", "Final approach"]
    assert RULES["sweep"]["hud"].format(bandit=5, bandits_here=8, down=5, goal=238) in DOC
    assert RULES["pursuit"]["hud"].format(
        leader=1, leaders_here=2, courier=2, couriers_here=3, down=3, goal=238) in DOC
    assert RULES["pact"]["hud"].format(soldier=3, raider=3, side=6, broken=0, pacts=12) in DOC


def digest(payload):
    return sha256(json.dumps(payload, sort_keys=True, separators=(",", ":"),
                             ensure_ascii=False).encode()).hexdigest()


def route_hash(obj):
    # Integers, strings and booleans only (plus null measurements). No derived output.
    payload = route_inputs(DATA)
    payload.update({k: obj[k] for k in ("id", "variant", "schedule")})
    payload["recipes"] = {name: ROWS[name] for name in chain.from_iterable(obj["schedule"])}
    return digest(payload)


def options(obj):
    """Ordered legal chapter choices. Coordinates start at one on the card."""
    offset = 0
    final = sum(map(len, obj["schedule"]))
    for chapter, quota in zip(obj["schedule"], DRAW["groups_per_chapter"], strict=True):
        candidates = []
        for position, recipe in enumerate(chapter, 1):
            fight = offset + position
            if position == 1 or fight == final:
                continue
            row = ROWS[recipe]
            for group, pack in enumerate(row["packs"], 1):
                if len(pack) != 4 or pack[0] == pack[2] or pack[1] == pack[2] == pack[3]:
                    continue
                if row["rule"] == "pursuit" and not set(pack) & {"axe", "mace"}:
                    continue
                candidates.append((fight, group, row["rule"]))
        need_pact = DRAW["twisted_pacts_per_chapter"] if obj["id"] == "twisted_chronicle" else 0
        legal = [choice for choice in combinations(candidates, quota)
                 if all(b[0] - a[0] > DRAW["unmarked_fights_between"] for a, b in zip(choice, choice[1:]))
                 and sum(kind == "pact" for _, _, kind in choice) == need_pact]
        if not legal:
            raise ValueError("No legal chapter draw")
        yield legal
        offset += len(chapter)


def draw(route_id, choices, seed, mode):
    """Three two-mark bags. Keep group selection paired across comparison modes."""
    if type(seed) is not int or not 0 <= seed < 2**32 or mode not in DRAW["modes"]:
        raise ValueError("Invalid draw")

    def pick(domain, index, size):
        return int(digest([route_id, seed, domain, index]), 16) % size

    slots = []
    for index, legal in enumerate(choices, 1):
        slots.extend(legal[pick("groups", index, len(legal))])
    names = DRAW["modes"][mode]
    result = []
    for i, (fight, group, _) in enumerate(slots):
        name = names[pick("bag", i // 2 + 1, 2) ^ (i % 2)]
        result.append([fight, group, name])
    return result


def resolve(obj, marks, mode):
    """Apply only the formation controls. The effect arm leaves every slot intact."""
    rows = [deepcopy(ROWS[k]) for k in chain.from_iterable(obj["schedule"])]
    for fight, group, name in marks:
        assert name in DRAW["modes"][mode]
        pack = rows[fight - 1]["packs"][group - 1]
        if mode == "formation":
            a, *others = [n - 1 for n in DRAW[mode][name]["swap"]]
            b = next(i for i in others if pack[i] != pack[a])
            pack[a], pack[b] = pack[b], pack[a]
    return rows


def card(obj, seed, mode):
    revision = route_hash(obj)
    marks = draw(revision, options(obj), seed, mode)
    return {"route": revision, "seed": seed, "kind": "ordinary", "mode": mode,
            "marks": marks, "resolved": digest(resolve(obj, marks, mode))}


def eligible(obj, saved, supported, combinations_allowed):
    # Synthetic host approvals for this layout and offer. One valid mark cannot admit the set.
    if not isinstance(saved, dict) or saved.get("kind") != "ordinary":
        return False
    try:
        current = card(obj, saved["seed"], saved["mode"])
    except (KeyError, TypeError, ValueError):
        return False
    return (digest(saved) == digest(current) and digest(current) in combinations_allowed
            and all(tuple(mark) in supported for mark in current["marks"]))


def check_draw(obj):
    plan = obj["plan"]
    revision = route_hash(obj)
    choices = list(options(obj))
    assert revision == plan["route_sha256"]
    changed = deepcopy(obj)
    changed["schedule"][0].reverse()
    assert plan["marked_packs"] == 6 and plan["marked_primaries"] == 24
    assert sum(len(ROWS[k]["packs"]) for k in chain.from_iterable(obj["schedule"])) == plan["pack_count"]
    for mode in DRAW["modes"]:
        seen = set()
        for seed in range(128):
            marks = draw(revision, choices, seed, mode)
            seen.add(digest(marks))
            assert len(marks) == 6
            assert all(b[0] - a[0] >= 2 for a, b in zip(marks, marks[1:]))
            assert 1 < marks[0][0] and marks[-1][0] < plan["encounters"]
            assert Counter(m[2] for m in marks) == dict.fromkeys(DRAW["modes"][mode], 3)
            if mode == "effect":
                assert [m[:2] for m in marks] == [m[:2] for m in draw(revision, choices, seed, "formation")]
        assert len(seen) > 1
        saved = json.loads(json.dumps(card(obj, DRAW["fixture_seed"], mode)))
        support = {tuple(m) for m in saved["marks"]}
        allowed = {digest(saved)}
        assert eligible(obj, saved, support, allowed)
        assert not eligible(changed, saved, support, allowed)
        assert not eligible(obj, saved, support, DRAW["live_allowlist"])
        assert not eligible(obj, saved, support - {tuple(saved["marks"][0])}, allowed)
        for key in saved:
            stale = deepcopy(saved)
            stale.pop(key)
            assert not eligible(obj, stale, support, allowed)
        for change in ({"kind": "boss"}, {"mode": []}, {"mode": "hp"}, {"seed": -1}, {"route": "v2"},
                       {"marks": saved["marks"][::-1]}, {"resolved": "old layout"}):
            assert not eligible(obj, saved | change, support, allowed)
        if mode == "effect":
            assert saved["marks"] == plan["fixture_draw"]
            if obj["variant"] == "normal":
                fight, pack, _ = saved["marks"][0]
                assert f"{obj['title']}, fight {fight}, group {pack}." in DOC
        rows = resolve(obj, saved["marks"], mode)
        for i, (key, row) in enumerate(zip(chain.from_iterable(obj["schedule"]), rows, strict=True), 1):
            for j, (before, after) in enumerate(zip(ROWS[key]["packs"], row["packs"], strict=True), 1):
                assert sorted(before) == sorted(after)
                assert (before != after) == (mode == "formation" and any(
                    (f, p) == (i, j) for f, p, _ in saved["marks"]))
        yield [Encounter(row) for row in rows], saved["marks"]


class Encounter:
    def __init__(self, row):
        self.kind = row["rule"]
        self.rule = RULES[self.kind]
        roles = self.rule["roles"]
        packs = row["packs"]
        assert len(packs) in (2, 3) and len({len(p) for p in packs}) == 1
        assert len(packs[0]) in (3, 4)
        self.roster = {}
        for i, pack in enumerate(packs):
            for j, alias in enumerate(pack):
                matches = [r for r, aliases in roles.items() if alias in aliases]
                assert alias in DATA["actors"] and len(matches) == 1, (self.kind, alias, matches)
                self.roster[i, j] = matches[0]
            if self.kind == "pursuit":
                assert pack.count("dagger") == 1 or set(pack) == {"bola"}
                assert roles == {"leader": ["dagger"], "courier": ["bola"], "escort": ["axe", "mace"]}
            elif self.kind == "pact":
                assert roles == {"soldier": ["sword", "spear", "shield"], "raider": ["axe", "mace", "bola"]}
                assert sum(a in roles["soldier"] for a in pack) == len(pack) / 2
            else:
                assert roles == {"bandit": ["axe", "mace", "bola"]}
        self.counts = Counter(self.roster.values())
        assert self.rule["hostility"] == ("twisted" if self.kind == "pact" else "standard")
        self.goals = {r: self.counts[r] for r in self.rule["targets"] if self.counts[r]}
        assert set(self.goals) == set(self.counts) - {"escort"}

    def met(self, dead):
        totals = Counter(self.roster[x] for x in dead)
        return {"all": all, "any": any}[self.rule["match"]](totals[r] == n for r, n in self.goals.items())

    def withdrawals(self, dead):
        if self.kind == "pact" and self.met(dead):
            return self.roster.keys() - dead
        leaders = {p for p, j in dead if self.roster[p, j] == "leader"}
        return {x for x, role in self.roster.items() if role == "escort" and x[0] in leaders} - dead

    def check_paths(self):
        # Every subset is a possible same-update death batch. Cross-check by surviving roles.
        self.finish_sizes = set()
        for size in range(len(self.roster) + 1):
            for batch in combinations(self.roster, size):
                dead = set(batch)
                living = self.roster.keys() - dead
                left = {self.roster[x] for x in living}
                expected = len(left) < 2 if self.kind == "pact" else left <= {"escort"}
                assert self.met(dead) == expected
                retired = self.withdrawals(dead)
                assert retired <= living
                if expected:
                    assert retired == living
                    self.finish_sizes.add(size)
                else:
                    assert retired != living
                    assert all(self.roster[x] == "escort" for x in retired)
        return 2 ** len(self.roster)


def active_seconds(total, minimum, mixed, chapters):
    """Project disjoint pack combat and purposeful movement. No setup or stall credit."""
    control = TIMING["control"]
    assert control["primaries"] == 12
    rates = []
    for kind in ("standard", "mixed"):
        c = control[kind]
        rate = (c["pack_s"] - c["binding_s"]) / control["primaries"]
        rates.append(rate.quantize(HUNDREDTH, rounding=ROUND_DOWN))
        assert f'| {c["pack_s"]} s | {c["binding_s"]} s | {c["boss_s"]} s | {c["elapsed_s"]} s |' in DOC
    assert rates == [D("1.95"), D("2.10")]
    out = {}
    for case in ("fast", "typical", "slow"):
        model = TIMING[case]
        deaths = minimum + (total - minimum) * model["optional_death_fraction"]
        assert deaths == int(deaths)
        mixed_deaths = deaths - (total - mixed) if mixed else 0
        rate = min(rates) if case == "fast" else rates[1]
        fight = ((deaths - mixed_deaths) * rates[0] + mixed_deaths * rate) * model["pack_time_factor"]
        move = (chapters - 1) * model["move_per_chapter_change_s"]
        assert "boss_s" not in model
        out[case] = rounded(fight + move)
    stress = TIMING["stress"]
    assert stress == {"shortcut": D("0.70"), "burst": D("0.65"),
                      "extreme": D("0.60"), "further_growth_factor": D("0.95")}
    for key in ("shortcut", "burst", "extreme"):
        out[key] = minimum * min(rates) * stress[key]
    test = ALTERNATES["stress"]
    assert test == {"pack_time_case": "extreme", "pre_contact_deaths": 2, "move_per_chapter_change_s": 0}
    engaged = minimum - test["pre_contact_deaths"]
    floor = DATA["admission"]["minimum_active_s"]
    cost = min(rates) * stress["burst"]
    out["early_fall"] = engaged * cost
    per_exchange = min(rates) * stress["extreme"]
    assert 256 * per_exchange < floor <= 257 * per_exchange
    out["combined"] = engaged * per_exchange
    out["four_early"] = (engaged - 2) * per_exchange
    out["growth"] = out["combined"] * stress["further_growth_factor"]
    assert out["growth"] < floor
    return out


def check_route(obj, recipes):
    name, chapters, plan = obj["id"], obj["schedule"], obj["plan"]
    assert len(chapters) == len(DATA["chapters"]) and all(chapters)
    assert obj["title"] in DOC and name in DATA["controls"]
    route = [recipes[key] for key in chain.from_iterable(chapters)]
    expected = {"purge": {"sweep"}, "hunt": {"pursuit"}, "twisted_chronicle": {"sweep", "pact"}}
    assert {r.kind for r in route} == expected[name]
    assert all(a is not b for a, b in zip(route, route[1:]))
    counts = sum((r.counts for r in route), Counter())
    total = counts.total()
    assert counts == plan["role_counts"] and total == plan["planned_primaries"]
    assert len(route) == plan["encounters"]
    # Compose all local finishes. No choice changes a later roster.
    sizes = {0}
    for r in route:
        sizes = {a + b for a in sizes for b in r.finish_sizes}
    minimum = min(sizes)
    assert sizes == set(range(minimum, total + 1))
    assert minimum == plan["minimum_target_deaths"] and total - minimum == plan["max_withdrawals"]
    assert plan["projected_faced"] == {"fast": minimum, "typical": (minimum + total) // 2}
    lo, hi = DATA["admission"]["preferred_faced"]
    assert lo <= minimum <= total <= hi  # Planning screen only. Live contacts are separate.
    pacts = [r for r in route if r.kind == "pact"]
    assert len(pacts) == plan["pacts"]
    for choices in product(("soldier", "raider"), repeat=len(pacts)):
        assert counts["bandit"] + counts["leader"] + counts["courier"] + sum(
            r.counts[c] for r, c in zip(pacts, choices, strict=True)) == minimum
    chapter_totals = []
    if obj["variant"] == "normal":
        section = DOC.split("## " + obj["title"] + "\n")[1].split("\n## ")[0]
    for label, chapter in zip(DATA["chapters"], chapters, strict=True):
        fights = [recipes[key] for key in chapter]
        n = sum(len(r.roster) for r in fights)
        k = sum(min(r.finish_sizes) for r in fights)
        chapter_totals.append(f"{n} / {k}")
        if obj["variant"] == "normal":
            assert f"| {label} | {n} / {k} |" in section
        elif pacts:
            assert sum(r.kind == "pact" for r in fights) == 2
    times = active_seconds(total, minimum, counts["soldier"] + counts["raider"], len(chapters))
    assert (times["fast"], times["typical"]) == (plan["fast_active_s"], plan["typical_active_s"])
    summary = f"| {len(route)} | {total} | {minimum} | {total - minimum} | {times['fast']} | {times['typical']} |"
    assert times["slow"] == plan["slow_active_s"] and plan["stress_faced"] == minimum - 2
    assert rounded(times["growth"]) == plan["growth_stress_s"]
    assert rounded(times["combined"]) == plan["combined_stress_s"]
    assert (f"| {obj['title']} | {minimum} / {plan['projected_faced']['typical']} | {minimum - 2} | "
            f"{rounded(times['combined'])} | {rounded(times['growth'])} | {times['slow']} |") in DOC
    if obj["variant"] != "normal":
        name = obj["variant"]
        assert f"| {obj['title']} {summary}" in DOC
        assert "| " + " | ".join([obj["title"], *chapter_totals]) + " |" in DOC
        assert times["combined"] >= DATA["admission"]["minimum_active_s"]
        if name == "dispatch":
            assert sum(bool(r.counts["escort"]) for r in route) == 25
            assert RULES["pursuit"]["hud"].format(
                leader=1, leaders_here=2, courier=2, couriers_here=3, down=3, goal=minimum) in DOC
        else:
            assert times["four_early"] == D("299.52") < DATA["admission"]["minimum_active_s"]
            assert f"{rounded(times['four_early'])} seconds" in DOC
    else:
        assert summary in DOC
        assert (times["early_fall"], times["extreme"], times["combined"]) == (
            D("299.13"), D("278.46"), D("276.12"))
    if pacts:
        print(f"{2 ** len(pacts)} ways to choose a side across {len(pacts)} pacts")
    print(obj["title"], "fights/primaries/minimum/withdrawals", len(route), total, minimum, total - minimum,
          "active seconds", {k: str(rounded(v)) for k, v in times.items()})
    return route, times


class Replay:
    """Offline control. The player_death stop represents exhausted aid or failed recovery."""

    def __init__(self, route, marks=(), ledger=None, attempt=1):
        self.route = route
        self.marks = {fight - 1: (pack - 1, name) for fight, pack, name in marks}
        self.identity = (TERMINAL["kind"], "run")
        self.ledger = set() if ledger is None else ledger
        self.attempt = attempt
        self.index = self.clears = self.reward_requests = self.kills = 0
        self.boss_requests = TERMINAL["boss_requests"]
        self.faced = set()
        self.stop = None
        self.state = {}
        self.dependents = set()
        self.start()

    def start(self, safe=True):
        if self.stop or self.identity in self.ledger or not safe or self.state:
            return
        self.state = dict.fromkeys(self.route[self.index].roster, "pending")
        self.revealed = self.index not in self.marks

    def reveal(self, index, mark):
        if self.state and index == self.index and self.marks.get(index) == mark:
            self.revealed = True

    def marked(self):
        if self.stop or self.index not in self.marks or not self.revealed:
            return set()
        pack, _ = self.marks[self.index]
        return {slot for slot, state in self.state.items() if slot[0] == pack and state == "live"}

    def lit(self, positions, player):
        """Which marks would light in a synthetic XZ snapshot? No stat changes."""
        members = self.marked()
        if not members:
            return set()
        _, name = self.marks[self.index]
        if name not in DRAW["effect"]:
            return set()
        rule = DRAW["effect"][name]

        def within(a, b, radius):
            return sum((x - y) ** 2 for x, y in zip(a, b, strict=True)) <= radius ** 2

        if name == "fleet_script":
            return {a for a in members if not within(positions[a], player, rule["range_over_m"])}
        assert name == "chorus"
        return {a for a in members if any(
            b != a and within(positions[a], positions[b], rule["ally_within_m"]) for b in members)}

    def event(self, slot, signal):
        return (("run", self.attempt, self.index, *slot, "spawn"), signal)

    def batch(self, *events):
        if self.stop or self.identity in self.ledger:
            return
        self.stop = next((s for s in STOPS if s in events), None)
        if self.stop:
            return
        for e in events:
            if isinstance(e, str):
                continue
            key, signal = e
            slot = key[3:5]
            if key != self.event(slot, signal)[0] or slot not in self.state:
                continue
            state = self.state[slot]
            if state == "pending" and signal in ("bind", "refused"):
                self.state[slot] = "live" if signal == "bind" else "refused"
            elif state == "leaving" and signal == "confirmed_leave":
                self.state[slot] = "gone"
            elif state == "live":
                if signal == "contact":
                    if not self.revealed:
                        self.stop = "unreadable"
                        return
                    self.faced.add(key)
                elif signal in ("lost", "unreachable"):
                    self.state[slot] = signal
                elif signal in ("player", "self", "unknown", "other"):
                    self.kills += int(signal == "player")
                    self.state[slot] = "dead"
        if not self.state or set(self.state.values()) & {"refused", "pending", "lost", "unreachable"}:
            return
        fight = self.route[self.index]
        dead = {x for x, state in self.state.items() if state == "dead"}
        for x in fight.withdrawals(dead):
            if self.state[x] == "live":
                self.state[x] = "leaving"
        if fight.met(dead) and set(self.state.values()) <= {"dead", "gone"} and not self.dependents:
            self.index += 1
            self.state.clear()
            if self.index == len(self.route):
                self.ledger.add(self.identity)
                self.clears += 1
                self.reward_requests += 1

    def send(self, slots, signal):
        self.batch(*(self.event(x, signal) for x in slots))


def full_run(route, mode, early=0, marks=()):
    r = Replay(route, marks)
    carry = pact = 0
    for i, fight in enumerate(route):
        r.start()
        assert r.index == i and not r.boss_requests and not r.reward_requests
        if i in r.marks:
            assert not r.revealed and not r.marked()
            r.reveal(i, r.marks[i])
        side = ("soldier", "raider")[pact % 2] if mode in ("switch", "typical") else mode
        pact += int(fight.kind == "pact")
        targets = [x for x, role in fight.roster.items()
                   if mode == "all" or role in {"bandit", "leader", "courier", side}]
        fallen = targets[:early] if i == 0 else []
        if fallen:
            r.send(fallen, "bind")
            r.send(fallen, "self")
            assert not r.faced and not r.kills and not r.index
            assert all(r.state[x] == "dead" for x in fallen)
            targets = targets[early:]
        r.send([x for x in fight.roster if x not in fallen], "bind")
        assert len(r.marked()) == (4 if i in r.marks else 0)
        if mode == "typical":
            optional = [x for x in fight.roster if x not in targets]
            targets.extend(optional[:(len(optional) + carry) // 2])
            carry = (len(optional) + carry) % 2
        r.send(targets, "contact")
        r.send(targets, "contact")
        last = r.event(targets[-1], "player")
        r.send(targets, "player")
        assert not r.marked()
        if r.state:
            assert not r.clears and not r.reward_requests
            r.send(list(r.state), "confirmed_leave")
        assert r.index == i + 1 and r.reward_requests == int(i + 1 == len(route))
    r.start()
    r.batch(last, "receipt", "abort")
    assert r.clears == r.reward_requests == 1 and r.kills == len(r.faced)
    assert r.boss_requests == 0 and r.ledger == {("ordinary", "run")}
    reopened = Replay(route, marks, r.ledger.copy(), attempt=2)
    reopened.batch(last, "receipt")
    assert not reopened.state and not reopened.reward_requests
    return len(r.faced)


def edge_cases(recipes):
    ring, court, oath = (recipes[DATA["controls"][k]] for k in ("purge", "hunt", "twisted_chronicle"))
    assert all(len(r.roster) == 12 for r in (ring, court, oath))
    r = Replay([ring, ring])
    first, *rest = ring.roster
    old = r.event(first, "player")
    r.batch(old)  # No binding yet.
    r.send(ring.roster, "bind")
    r.send(rest, "contact")
    r.send(rest, "player")
    r.batch(r.event(first, "self"), old)
    assert r.index == 1 and r.kills == len(r.faced) == 11 and not r.boss_requests
    r.start(safe=False)
    assert not r.state
    r.start()
    r.send(ring.roster, "bind")
    r.batch(old, r.event(("child", 0), "player"), r.event(first, "corpse"), r.event(first, "confirmed_leave"))
    for part in (0, 1, 2, 3, 4, 5):
        stale = list(r.event(first, "player")[0])
        stale[part] = "previous"
        r.batch((tuple(stale), "player"))
    assert r.kills == 11 and r.state[first] == "live"
    r.send([first], "lost")
    r.send(ring.roster, "player")
    r.start()
    assert not r.boss_requests and r.index == 1
    r = Replay([court])
    r.batch(r.event(first, "bind"), r.event(first, "self"))
    assert "leaving" not in r.state.values()
    r.send(rest, "bind")
    r.batch(r.event((1, 0), "player"), r.event((1, 1), "player"))
    assert r.state[2, 1] == "live" and list(r.state.values()).count("leaving") == 5
    r.send([(2, 0)], "self")
    r.send(court.roster, "player")
    assert r.kills == 2 and not r.boss_requests
    r.send(rest[:-1], "confirmed_leave")
    r.start()
    assert not r.boss_requests and not r.reward_requests
    r.batch("abort")
    r.send(rest, "confirmed_leave")
    r.start()
    assert not r.boss_requests and not r.reward_requests
    # One escort engaged before leaving. An unseen leader dies first. Only two player kills.
    r = Replay([court])
    r.send(court.roster, "bind")
    r.send([(0, 1), (1, 0), (2, 0)], "contact")
    r.send([(0, 0)], "self")
    r.send([(1, 0), (2, 0)], "player")
    r.send(court.roster, "confirmed_leave")
    assert r.index == 1 and len(r.faced) == 3 and r.kills == 2
    r.start()
    r.send(court.roster, "confirmed_leave")
    assert r.clears == r.reward_requests == 1 and not r.boss_requests
    for together in (True, False):
        r = Replay([oath])
        r.send(oath.roster, "bind")
        r.send([(i, j) for i in range(3) for j in (0, 2)], "player")
        assert r.index == 0 and "leaving" not in r.state.values()
        r.send([(i, j) for i in range(3) for j in ((1, 3) if together else (1,))], "unknown")
        if not together:
            assert list(r.state.values()).count("leaving") == 3
            r.send(oath.roster, "confirmed_leave")
        assert r.index == r.clears == r.reward_requests == 1 and r.kills == 6
    # No bind, disappearance, inaccessible survivor and unsolicited removal all block.
    for fight, slot in ((ring, first), (court, first), (oath, first)):
        for signal in ("refused", "lost", "unreachable", "confirmed_leave"):
            r = Replay([fight])
            if signal == "refused":
                r.send([slot], signal)
            r.send(fight.roster, "bind")
            r.send([slot], signal)
            target = [x for x in fight.roster if x != slot and
                      (fight is not oath or fight.roster[x] == "soldier")]
            r.send(target, "player")
            r.start()
            assert not r.index and not r.reward_requests
            r.batch("abort")
            assert not r.clears and not r.boss_requests
    for phase, stop, reverse in product(("binding", "last", "between", "withdrawal"), STOPS, (True, False)):
        if phase == "withdrawal":
            r = Replay([court])
            r.send(court.roster, "bind")
            r.send([(i, 0) for i in range(3)], "self")
            r.send([x for x in court.roster if x != (0, 1)], "confirmed_leave")
            assert r.state[0, 1] == "leaving" and not r.clears
            event = r.event((0, 1), "confirmed_leave")
        else:
            r = Replay([ring, ring] if phase == "between" else [ring])
            r.send(rest, "bind")
            r.send(rest, "player")
            if phase != "binding":
                r.send([first], "bind")
            if phase == "between":
                r.send([first], "player")
            event = r.event(first, "player")
        before = (r.index, r.kills)
        r.batch(*((stop, event) if reverse else (event, stop)))
        r.start()
        r.send([first], "bind")
        r.batch(event)
        assert (r.index, r.kills) == before
        assert r.stop == stop and not r.boss_requests and not r.reward_requests
    r = Replay([ring])
    r.batch("boundary_warning")
    assert not r.stop
    r.batch(*reversed(STOPS))
    assert r.stop == "abort"
    # Unresolved dependent after a real final fall blocks even a fully bound roster.
    r = Replay([ring])
    r.dependents.add("child")
    r.send(ring.roster, "bind")
    r.send(rest, "other")
    last = r.event(first, "self")
    r.batch(last, last)
    assert not r.clears
    r.dependents.clear()
    r.batch(last)
    assert not r.kills and r.clears == r.reward_requests == 1
    # Diagnostic fixtures isolate cues, without applying full-map density to a short test.
    positions = {(0, 0): (6, 0), (0, 1): (10, 0), (0, 2): (0, 0), (0, 3): (15, 0), (1, 1): (1, 0)}
    for mark in ("chorus", "fleet_script"):
        r = Replay([court, ring], [[1, 1, mark]])
        r.reveal(0, (0, mark))
        r.send(court.roster, "bind")
        expected = {(0, 0), (0, 1)} if mark == "chorus" else {(0, 1), (0, 3)}
        assert r.lit(positions, (0, 0)) == expected
        r.send([(0, 1)], "player")
        assert r.lit(positions, (0, 0)) == (set() if mark == "chorus" else {(0, 3)})
        r.send([(0, 0)], "self")
        assert not r.lit(positions, (0, 0))
        r.send(court.roster, "player")
        r.send(court.roster, "confirmed_leave")
        r.start()
        r.send(ring.roster, "bind")
        assert r.index == 1 and not r.marked() and not r.reward_requests
    # Two fights, only the second marked. Reject a stale cue and an unseen threat.
    for reveal in (True, False):
        r = Replay([ring, court], [[2, 1, "chorus"]])
        r.send(ring.roster, "bind")
        assert not r.marked()
        r.send(ring.roster, "player")
        r.start()
        r.reveal(0, (0, "chorus"))
        r.reveal(1, (1, "chorus"))
        assert not r.revealed
        if reveal:
            r.reveal(1, (0, "chorus"))
        r.send(court.roster, "bind")
        r.send([first], "contact")
        if reveal:
            assert r.marked() == {(0, j) for j in range(4)}
            r.send([first], "self")
            assert not r.marked() and r.state[1, 1] == "live"
            r.batch("interruption")
        else:
            assert r.stop == "unreadable"
        assert not r.marked() and not r.clears and not r.reward_requests


def recovery_examples(recipes):
    """Assume a safe return to the same fight. No placement, currency or grant implementation."""
    oath = recipes["oath"]
    initial = Replay([oath], [[1, 1, "chorus"]])
    initial.reveal(0, (0, "chorus"))
    initial.send(oath.roster, "bind")
    first, *rest = [slot for slot, role in oath.roster.items() if role == "raider"]
    death = initial.event(first, "player")
    initial.batch(death)
    assert initial.kills == 1 and len(initial.marked()) == 3

    # Model a recoverable fall by resuming the existing snapshot. Repeated
    # notifications cannot respawn the defeated raider, reroll or settle.
    resumed = deepcopy(initial)
    resumed.batch(resumed.event(first, "bind"), death, death)
    assert resumed.state == initial.state and resumed.marks == initial.marks
    assert resumed.identity == initial.identity and resumed.kills == 1
    assert not resumed.stop and not resumed.clears and not resumed.reward_requests

    for snapshot, signal in ((initial, "abort"), (resumed, "player_death")):
        ended = deepcopy(snapshot)
        ended.batch(signal, death)
        ended.send(rest, "player")
        ended.send(oath.roster, "confirmed_leave")
        assert ended.stop == signal and ended.kills == 1
        assert not ended.clears and not ended.reward_requests and not ended.boss_requests

    resumed.send(rest, "player")
    assert resumed.kills == 6 and not resumed.clears
    resumed.send(oath.roster, "confirmed_leave")
    resumed.send(oath.roster, "confirmed_leave")
    resumed.batch(death, "receipt")
    assert resumed.clears == resumed.reward_requests == 1 and not resumed.boss_requests
    reopened = Replay([oath], ledger=resumed.ledger.copy())
    reopened.batch(death, "receipt")
    assert not reopened.state and not reopened.clears and not reopened.reward_requests

    # E is already confirmed. Only a committed clear adds B. Check the worked
    # example independently of the vanilla completion request in the replay.
    example = DOC.split("## Star Remnants\n")[1].split("\n## ")[0]
    outcomes = re.findall(r"^\| [^|]+ \| (E(?: \+ B)?) \| (\d+)(?: total)? \|", example, re.M)
    assert outcomes == [("E", "0")] * 3 + [("E + B", "1")] * 2


def supply_sensitivity():
    # Higher-tier supply comparison only. A final loss excludes a recoverable fall.
    success, promotion = D("0.90"), D("0.20")
    assert rounded(100 * success ** 10) == D("34.87")
    assert rounded(100 * (1 - promotion) ** 10) == D("10.74")
    # One replacement per committed run, plus a separate eligible higher-tier roll.
    for clear, promoted, destination in product((False, True), repeat=3):
        issued = set()
        for _ in range(2):  # duplicate callback
            if clear:
                issued.add(("ordinary-run", "same"))
                if promoted and destination:
                    issued.add(("ordinary-run", "higher"))
        assert len(issued) == int(clear) + int(clear and promoted and destination)


def local_links():
    count = 0
    for name in ("OBJECTIVES", "README", "STATUS", "DECISIONS", "OVERVIEW", "ENGINE_CONTRACT"):
        path = DESIGN / (name + ".md")
        for link in re.findall(r"\]\(([^)]+)\)", path.read_text("utf-8")):
            if link.startswith("https://"):
                continue
            file, _, anchor = link.partition("#")
            target = path.parent / file if file else path
            assert target.is_file(), link
            if anchor:
                titles = re.findall(r"^#+ (.+)$", target.read_text("utf-8"), re.M)
                assert anchor in [re.sub(r"[^\w -]", "", t.lower()).replace(" ", "-") for t in titles], link
            count += 1
    return count


def exercise(obj, recipes):
    route, times = check_route(obj, recipes)
    plan = obj["plan"]
    assert full_run(route, "all") == plan["planned_primaries"]
    assert full_run(route, "typical") == plan["projected_faced"]["typical"]
    early = ALTERNATES["stress"]["pre_contact_deaths"]
    lo, hi = DATA["admission"]["preferred_faced"]
    modes = ("soldier", "raider", "switch") if plan["pacts"] else ("focus",)
    for mode in modes:
        assert full_run(route, mode) == plan["projected_faced"]["fast"]
        faced = full_run(route, mode, early)
        assert faced == plan["minimum_target_deaths"] - early
        assert lo <= faced <= hi
        assert full_run(route, mode, early + 2) == faced - 2
    for resolved, marks in check_draw(obj):
        assert full_run(resolved, "all", marks=marks) == plan["planned_primaries"]
        assert full_run(resolved, "typical", marks=marks) == plan["projected_faced"]["typical"]
        for mode in modes:
            assert full_run(resolved, mode, marks=marks) == plan["projected_faced"]["fast"]
            assert full_run(resolved, mode, early, marks) == plan["stress_faced"]
    return times


def main():
    if not __debug__:
        raise SystemExit("Run without -O to enable checks.")
    check_contract()
    check_display()
    recipes = {key: Encounter(row) for key, row in DATA["encounters"].items()}
    expanded = recipes | {key: Encounter(row) for key, row in ALTERNATES["encounters"].items()}
    masks = sum(r.check_paths() for r in expanded.values())
    results = [exercise(obj, recipes) for obj in DATA["objectives"]]
    for key in ("shortcut", "burst", "early_fall", "extreme", "combined", "slow"):
        assert "| " + " | ".join(str(rounded(t[key])) for t in results) + " |" in DOC, key
    for obj, alt, normal in zip(DATA["objectives"], ALTERNATES["routes"], results, strict=True):
        assert obj["schedule"][0][0] == alt["schedule"][0][0]
        assert obj["schedule"][-1][-1] == alt["schedule"][-1][-1]
        times = exercise(alt, expanded)
        rates = [rounded(100 * normal[k] / times[k]) for k in ("fast", "typical")]
        faced = alt["plan"]["minimum_target_deaths"] - ALTERNATES["stress"]["pre_contact_deaths"]
        assert (f"| {alt['title']} | {faced} | {rounded(times['combined'])} | {times['slow']} | "
                f"{rates[0]}% / {rates[1]}% |") in DOC
    edge_cases(recipes)
    recovery_examples(recipes)
    supply_sensitivity()
    print("Six schedules, two modes, 128 seeds each. All six miss under further growth.")
    print(f"{len(expanded)} recipes, {masks} death masks, {local_links()} local links, event replays passed")
    print("Offline projections only. All routes remain on hold.")


if __name__ == "__main__":
    main()
