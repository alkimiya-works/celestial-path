"""Read-only checks for the objective draft. No engine, archive or network access."""

from collections import Counter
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
STOPS = SHARED["stop_before_progress"]
HUNDREDTH = D("0.01")


def rounded(seconds):
    return seconds.quantize(HUNDREDTH, rounding=ROUND_HALF_UP)


def check_contract():
    assert DATA["schema_version"] == 2 and DATA["status"] == "hold_for_live_verification"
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
    assert STOPS == ["abort", "player_death", "timeout", "boundary_failure"]
    boss = SHARED["boss"]
    assert boss["count"] == boss["reward_requests_per_cleared_run"] == 1
    assert boss["reward_requests_otherwise"] == 0 and boss["clear"] == "first_confirmed_death_of_active_boss"
    assert set(boss["requires"]) == {"all_encounters_settled", "no_outstanding_requests", "safe_capacity_and_placement"}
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
                role, = [r for r, aliases in roles.items() if alias in aliases]
                assert alias in DATA["actors"]
                self.roster[i, j] = role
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
    """Project disjoint pack combat, movement and one boss. No setup or stall credit."""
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
        out[case] = rounded(fight + move + model["boss_s"])
        if case == "fast":
            out["combat"] = rounded(fight)
    stress = {case["id"]: case for case in TIMING["stress"]}
    for key, case in stress.items():
        out[key] = rounded(minimum * min(rates) * case["pack_time_factor"] + case["boss_s"])
    floor = DATA["admission"]["minimum_active_s"]
    assert floor <= out["burst_fall"] <= out["burst"] <= out["shortcut_fall"] <= out["fast"] <= out["typical"]
    burst = stress["burst_fall"]
    cost = min(rates) * burst["pack_time_factor"]
    assert (minimum - 1) * cost >= floor and burst["boss_s"] == 0
    test = ALTERNATES["stress"]
    factor = stress[test["pack_time_case"]]["pack_time_factor"]
    assert factor == D("0.60") and test["pre_contact_deaths"] == 2
    assert test["boss_s"] == test["move_per_chapter_change_s"] == 0
    engaged = minimum - test["pre_contact_deaths"]
    out["early_fall"] = rounded(engaged * cost)
    # Only round after testing the floor. Two further missed exchanges probe the margin.
    per_exchange = min(rates) * factor
    assert 256 * per_exchange < floor <= 257 * per_exchange
    out["combined"] = engaged * per_exchange
    out["four_early"] = (engaged - 2) * per_exchange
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
    if "variant" not in obj:
        section = DOC.split("## " + obj["title"] + "\n")[1].split("\n## ")[0]
    for label, chapter in zip(DATA["chapters"], chapters, strict=True):
        fights = [recipes[key] for key in chapter]
        n = sum(len(r.roster) for r in fights)
        k = sum(min(r.finish_sizes) for r in fights)
        chapter_totals.append(f"{n} / {k}")
        if "variant" not in obj:
            assert f"| {label} | {n} / {k} |" in section
        elif pacts:
            assert sum(r.kind == "pact" for r in fights) == 2
    times = active_seconds(total, minimum, counts["soldier"] + counts["raider"], len(chapters))
    assert (times["fast"], times["typical"]) == (plan["fast_active_s"], plan["typical_active_s"])
    summary = f"| {len(route)} | {total} | {minimum} | {total - minimum} | {times['fast']} | {times['typical']} |"
    if "variant" in obj:
        name = obj["variant"]
        assert f"| {obj['title']} {summary}" in DOC
        assert "| " + " | ".join([obj["title"], *chapter_totals]) + " |" in DOC
        assert times["combined"] >= DATA["admission"]["minimum_active_s"]
        assert rounded(times["combined"]) == plan["combined_stress_s"]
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
            D("299.13"), D("286.46"), D("276.12"))
    if pacts:
        print(f"{2 ** len(pacts)} ways to choose a side across {len(pacts)} pacts")
    print(name, "fights/primaries/minimum/withdrawals", len(route), total, minimum, total - minimum,
          "active seconds", {k: str(rounded(v)) for k, v in times.items()})
    return route, times


class Replay:
    """Illustrative event accounting only. Safety and placement are explicit inputs."""

    def __init__(self, route):
        self.route = route
        self.index = self.boss_requests = self.clears = self.reward_requests = self.kills = 0
        self.faced = set()
        self.stop = None
        self.state = {}
        self.start()

    def start(self, safe=True):
        if self.stop or self.clears or not safe or self.boss_requests or self.state:
            return
        if self.index == len(self.route):
            self.boss_requests += 1
            self.state = {"boss": "pending"}
        else:
            self.state = dict.fromkeys(self.route[self.index].roster, "pending")

    def event(self, slot, signal):
        return (("run", "attempt", self.index, slot, "spawn"), signal)

    def batch(self, *events):
        if self.stop or self.clears:
            return
        self.stop = next((s for s in STOPS if s in events), None)
        if self.stop:
            return
        for e in events:
            if isinstance(e, str):
                continue
            key, signal = e
            slot = key[3]
            if key != self.event(slot, signal)[0] or slot not in self.state:
                continue
            state = self.state[slot]
            if state == "pending" and signal in ("bind", "refused"):
                self.state[slot] = "live" if signal == "bind" else "refused"
            elif state == "leaving" and signal == "confirmed_leave":
                self.state[slot] = "gone"
            elif state == "live":
                if signal == "contact" and slot != "boss":
                    self.faced.add(key)
                elif signal == "lost":
                    self.state[slot] = "lost"
                elif signal in ("player", "self", "unknown"):
                    self.kills += int(signal == "player")
                    self.state[slot] = "dead"
        if not self.state or set(self.state.values()) & {"refused", "pending", "lost"}:
            return
        if self.boss_requests:
            if self.state["boss"] == "dead":
                self.clears += 1
                self.reward_requests += 1
            return
        fight = self.route[self.index]
        dead = {x for x, state in self.state.items() if state == "dead"}
        for x in fight.withdrawals(dead):
            if self.state[x] == "live":
                self.state[x] = "leaving"
        if fight.met(dead) and set(self.state.values()) <= {"dead", "gone"}:
            self.index += 1
            self.state.clear()

    def send(self, slots, signal):
        self.batch(*(self.event(x, signal) for x in slots))


def full_run(route, mode, early=0):
    r = Replay(route)
    carry = pact = 0
    for i, fight in enumerate(route):
        r.start()
        assert r.index == i and not r.boss_requests and not r.reward_requests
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
        if mode == "typical":
            optional = [x for x in fight.roster if x not in targets]
            targets.extend(optional[:(len(optional) + carry) // 2])
            carry = (len(optional) + carry) % 2
        r.send(targets, "contact")
        r.send(targets, "contact")
        r.send(targets, "player")
        r.send(list(r.state), "confirmed_leave")
        assert r.index == i + 1 and not r.reward_requests
    r.start()
    r.start()
    assert r.boss_requests == 1 and r.reward_requests == 0 and r.kills == len(r.faced)
    r.batch(r.event("boss", "bind"), r.event("boss", "self"), r.event("boss", "player"))
    r.batch(r.event("boss", "self"), "receipt", "abort")
    assert r.clears == r.reward_requests == 1 and r.kills == len(r.faced)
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
    r.batch(old, r.event("child", "player"), r.event(first, "corpse"), r.event(first, "confirmed_leave"))
    for part in (0, 1, 4):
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
    assert not r.boss_requests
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
    r.send(["boss"], "bind")
    r.send(["boss"], "player")
    r.send(["boss"], "player")
    assert r.clears == r.reward_requests == 1 and r.kills == 3 and len(r.faced) == 3
    for together in (True, False):
        r = Replay([oath])
        r.send(oath.roster, "bind")
        r.send([(i, j) for i in range(3) for j in (0, 2)], "player")
        assert r.index == 0 and "leaving" not in r.state.values()
        r.send([(i, j) for i in range(3) for j in ((1, 3) if together else (1,))], "unknown")
        if not together:
            assert list(r.state.values()).count("leaving") == 3
            r.send(oath.roster, "confirmed_leave")
        assert r.index == 1 and r.kills == 6
    r = Replay([ring])
    r.send([first], "refused")
    r.send(rest, "bind")
    r.send(ring.roster, "player")
    r.start()
    assert not r.boss_requests
    for signal in ("refused", "lost", "confirmed_leave"):
        r = Replay([ring])
        r.send(ring.roster, "bind")
        r.send(ring.roster, "player")
        r.start()
        if signal != "refused":
            r.send(["boss"], "bind")
        r.send(["boss"], signal)
        r.start()
        assert r.boss_requests == 1 and r.reward_requests == 0
    for phase, stop, reverse in product(("binding", "last", "between", "boss"), STOPS, (True, False)):
        r = Replay([ring, ring] if phase == "between" else [ring])
        r.send(rest, "bind")
        r.send(rest, "player")
        if phase != "binding":
            r.send([first], "bind")
        if phase in ("between", "boss"):
            r.send([first], "player")
        if phase == "boss":
            r.start()
            r.send(["boss"], "bind")
        event = r.event("boss" if phase == "boss" else first, "player")
        before = (r.index, r.kills)
        r.batch(*((stop, event) if reverse else (event, stop)))
        r.start()
        r.send([first], "bind")
        r.batch(event)
        assert (r.index, r.kills) == before
        assert r.stop == stop and r.boss_requests == int(phase == "boss") and not r.reward_requests
    r = Replay([ring])
    r.batch("boundary_warning")
    assert not r.stop
    r.batch(*reversed(STOPS))
    assert r.stop == "abort"


def local_links():
    count = 0
    for name in ("OBJECTIVES", "README", "STATUS", "DECISIONS"):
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
    return times


def main():
    if not __debug__:
        raise SystemExit("Run without -O to enable checks.")
    check_contract()
    recipes = {key: Encounter(row) for key, row in DATA["encounters"].items()}
    expanded = recipes | {key: Encounter(row) for key, row in ALTERNATES["encounters"].items()}
    masks = sum(r.check_paths() for r in expanded.values())
    results = [exercise(obj, recipes) for obj in DATA["objectives"]]
    for key in ("combat", "shortcut_fall", "burst", "burst_fall", "early_fall", "extreme", "combined", "slow"):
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
    print("Normal stress misses reproduced. Three alternates pass the combined model.")
    print(f"{len(expanded)} recipes, {masks} death masks, {local_links()} local links, event replays passed")
    print("Offline projections only. All routes remain on hold.")


if __name__ == "__main__":
    main()
