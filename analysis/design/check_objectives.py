"""Validate the ordinary objective draft and replay synthetic evidence, offline."""
import argparse
import json
import re
from collections import Counter, defaultdict
from copy import deepcopy
from dataclasses import dataclass, replace
from hashlib import sha256
from itertools import chain, product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DESIGN = ROOT / "design"
FIXTURE = Path(__file__).parent / "fixtures/pr28/progression.json"
BUILDS = ("Crowd", "Focus", "Guard", "Hybrid")
EXPECTED = {
    # Planned primaries, minimum designated deaths, maximum withdrawals, pacts.
    ("purge", "normal"): (238, 238, 0, 0),
    ("hunt", "normal"): (300, 238, 62, 0),
    ("twisted_chronicle", "normal"): (300, 238, 62, 12),
    ("purge", "crossroads"): (260, 260, 0, 0),
    ("hunt", "dispatch"): (300, 262, 38, 0),
    ("twisted_chronicle", "broken_ranks"): (300, 260, 40, 8),
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs), "duplicate JSON field")
    return result


def load(path):
    return json.loads(path.read_text("utf-8"), object_pairs_hook=unique,
                      parse_constant=lambda value: require(False, f"invalid number {value}"))


def digest(value):
    text = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return sha256(text.encode("utf-8")).hexdigest()


def growth(directory):
    """Compare allocations, page identity and measurement status only."""
    source = directory / "progression.json"
    actual = source.exists() or source.is_symlink()
    data = load(source if actual else FIXTURE)
    require(type(data["schema_version"]) is int and data["schema_version"] == 2
            and data["status"] == "offline_hypotheses_only" and data["live_allowlist"] == []
            and data["targets"] == {"active_s": 300, "engaged": [100, 300]}
            and data["measured_active_s"] is data["measured_engaged"] is None
            and data["skills_tabs"] == ["Kliff", "Damiane", "Oongka", "Constellation"],
            "incompatible progression draft")
    expected = {
        "Crowd": "cadence echo spread.stagger pair precision economy",
        "Focus": "precision fourth memory.evade certainty economy reply",
        "Guard": "economy reply poise.stamina vigil precision fourth",
        "Hybrid": "cadence echo spread.stamina precision fourth resonance",
    }
    require(data["builds"] == {k: v.split() for k, v in expected.items()}, "stale comparison builds")
    return "checkout progression.json" if actual else "FIXTURE pr28/progression.json"


def routes(data):
    return data["objectives"] + data["alternates"]["routes"]


def route_hash(data, route):
    # Hash the actual player text and rules. No substitutions or derived plan fields.
    payload = {k: v for k, v in data.items() if k not in ("objectives", "alternates")}
    names = set(chain.from_iterable(chain.from_iterable(route["schedule"])))
    payload["groups"] = {name: data["groups"][name] for name in names}
    payload.update({k: route[k] for k in ("id", "variant", "title", "preview", "schedule")})
    return digest(payload)


def resolve(data, route, marks=(), mode="effect"):
    """Preserve ordered pack, group and slot membership, including a partial last pack."""
    selected = {(p, g): mark for p, g, mark in marks}
    packs = []
    for chapter, rows in enumerate(route["schedule"], 1):
        for row in rows:
            p = len(packs) + 1
            groups = []
            for g, name in enumerate(row, 1):
                recipe = data["groups"][name]
                rule = recipe["rule"]
                aliases = recipe["members"].copy()
                mark = selected.get((p, g))
                if mark and mode == "formation":
                    a, b = data["elite_draw"][mode][mark]["swap"]
                    aliases[a-1], aliases[b-1] = aliases[b-1], aliases[a-1]
                roles = data["rules"][rule]["roles"]
                members = []
                for alias in aliases:
                    (role,) = [key for key, values in roles.items() if alias in values]
                    members.append({"actor": data["actors"][alias], "role": role})
                groups.append(dict(name=name, rule=rule, mark=mark, members=members))
            packs.append(dict(chapter=chapter, direction=(p-1) % data["shared"]["setup"]["ring"], groups=groups))
    return packs


def choices(data, packs):
    """Choose distinct full interior packs per chapter, then one legible group per pack."""
    by_chapter = defaultdict(list)
    for p, pack in enumerate(packs, 1):
        if p in (1, len(packs)):
            continue
        eligible = []
        pact = any(group["rule"] == "pact" for group in pack["groups"])
        for g, group in enumerate(pack["groups"], 1):
            if pact and group["rule"] != "pact":
                continue
            members = group["members"]
            if group["rule"] == "pursuit" and not any(m["role"] == "escort" for m in members):
                continue
            if len(members) == 4 and all(members[a-1] != members[b-1]
                                         for a, b in (f["swap"] for f in data["elite_draw"]["formation"].values())):
                eligible.append(g)
        if eligible:
            by_chapter[pack["chapter"]].append((p, eligible))
    return by_chapter


def draw(data, revision, options, seed, mode):
    spec = data["elite_draw"]
    require(type(seed) is int and 0 <= seed < 2**32 and mode in spec["modes"], "bad draw input")

    def index(label, n, count):
        return int(digest([revision, seed, label, n]), 16) % count

    picked = []
    for chapter, quota in enumerate(spec["groups_per_chapter"], 1):
        pool = options[chapter].copy()
        require(len(pool) >= quota, "no eligible draw")
        for _ in range(quota):
            p, groups = pool.pop(index("pack", len(picked)+1, len(pool)))
            picked.append((p, groups[index("group", p, len(groups))]))
    marks = []
    for i, (p, g) in enumerate(sorted(picked)):
        effect = index("bag", i//2+1, 2) ^ (i % 2)
        marks.append([p, g, spec["modes"][mode][effect]])
    return marks


def derive(data, route):
    packs = resolve(data, route)
    spec = data["shared"]["setup"]
    sizes, counts, pacts, spared = [], Counter(), 0, 0
    allowed = {"purge": {"sweep"}, "hunt": {"pursuit"}, "twisted_chronicle": {"sweep", "pact"}}
    for pack in packs:
        local = Counter()
        for group in pack["groups"]:
            require(group["rule"] in allowed[route["id"]], "foreign group")
            roles = Counter(m["role"] for m in group["members"])
            if roles["escort"]:
                require(roles["leader"] == 1, "unowned escort")
            if route["id"] == "twisted_chronicle" and roles["bandit"]:
                require(all(m["actor"] != data["actors"]["bola"] for m in group["members"]),
                        "ambiguous raider cue")
            local.update(roles)
        if local["soldier"] or local["raider"]:
            require(local["soldier"] == local["raider"] in (4, 6), "unbalanced pact")
            pacts += 1
        sizes.append(local.total())
        spared += local["escort"] + local["soldier"]
        counts.update(local)
    total = sum(sizes)
    key = route["id"], route["variant"]
    require((total, total-spared, spared, pacts) == EXPECTED[key], f"bad role totals {key}")
    require(sizes == [min(spec["wave_size"], total-i) for i in range(0, total, spec["wave_size"])],
            "bad pack partition")
    revision = route_hash(data, route)
    marks = draw(data, revision, choices(data, packs), data["elite_draw"]["fixture_seed"], "effect")
    return dict(pack_count=len(packs), pack_sizes=sizes, group_count=sum(len(p["groups"]) for p in packs),
                planned_primaries=total, minimum_target_deaths=total-spared, max_withdrawals=spared,
                role_counts=dict(sorted(counts.items())), pacts=pacts, marked_groups=len(marks),
                marked_primaries=len(marks)*4, route_sha256=revision, fixture_draw=marks,
                resolved_sha256=digest(resolve(data, route, marks)))


def gate(spec, size, alive, room, gap_ms, fps):
    if room < spec["tracks_per_primary"] * size + spec["track_reserve"]:
        return "no_room"
    if gap_ms < spec["wave_gap_ms"]:
        return "gap"
    if alive > spec["next_wave_at"]:
        return "alive"
    if alive and 0 < fps < spec["min_fps"]:
        return "fps"
    return "go"


@dataclass(frozen=True)
class Key:
    run: str
    pack: int
    group: int
    slot: int
    generation: int


class Replay:
    """One synthetic run. Event batches carry proven identities, never inferred contacts."""

    def __init__(self, data, packs, run="test", aid=1):
        self.shared = data["shared"]
        self.spec = self.shared["setup"]
        self.packs, self.role, self.designated = [], {}, set()
        for p, pack in enumerate(packs, 1):
            keys = []
            for g, group in enumerate(pack["groups"], 1):
                for s, member in enumerate(group["members"], 1):
                    key = Key(run, p, g, s, len(self.role)+1)
                    self.role[key] = member["role"]
                    if member["role"] in data["rules"][group["rule"]]["targets"]:
                        self.designated.add(key)
                    keys.append(key)
            self.packs.append(keys)
        self.state, self.buffer = {}, {}
        self.kills, self.broken, self.children = set(), set(), set()
        self.aid, self.recovery, self.falls = aid, None, set()
        self.result, self.fault = None, None
        self.opened = self.peak = 0
        self.seals = set()
        self.settlement = (self.shared["terminal"]["kind"], run)

    def count(self, state):
        return list(self.state.values()).count(state)

    def progress(self):
        # Pact counters remain local to each pack even when two pacts overlap.
        return Counter((k.pack, self.role[k]) for k in self.designated if self.state.get(k) == "dead")

    def start(self, gap_ms=2000, fps=0, room=None):
        if self.result or self.fault or self.recovery or self.opened == len(self.packs) or self.count("requested"):
            return []
        keys = self.packs[self.opened]
        alive = self.count("live") + self.count("pending")
        if room is None:
            room = self.spec["track_max"] - self.spec["tracks_per_primary"] * len(self.state)
        reason = gate(self.spec, len(keys), alive, room, gap_ms if self.opened else self.spec["wave_gap_ms"], fps)
        if reason == "no_room":
            self.fault = reason
        if reason != "go":
            return []
        # Reserve a sequence of requests. Bind separately, possibly out of order.
        self.opened += 1
        self.state.update(dict.fromkeys(keys, "requested"))
        return keys

    def bind(self, keys):
        ready = []
        for key in keys:
            if self.state.get(key) == "requested" and not self.result and not self.fault:
                self.state[key] = "live"
                if key in self.buffer:
                    ready.append((key, self.buffer.pop(key)))
        self.peak = max(self.peak, self.count("live") + self.count("pending"))
        self.frame(ready)

    def retire(self, keys):
        if any(self.state[k] == "requested" for k in keys):
            return
        leaders = {k.group for k in keys if self.role[k] == "leader" and self.state[k] == "dead"}
        sides = [[k for k in keys if self.role[k] == role] for role in ("soldier", "raider")]
        broken = any(side and all(self.state[k] == "dead" for k in side) for side in sides)
        if broken:
            self.broken.add(keys[0].pack)
        for k in keys:
            if self.state[k] != "live":
                continue
            escort = self.role[k] == "escort" and k.group in leaders
            if escort or (broken and self.role[k] in ("soldier", "raider")):
                self.state[k] = "pending"

    def frame(self, deaths=(), departures=(), stops=(), fall=None):
        if self.result:
            return
        signals = set(stops)
        new_fall = fall is not None and fall not in self.falls and self.recovery is None
        if new_fall and not self.aid:
            signals.add("aid_exhausted")
        for stop in self.shared["stops"]:
            if stop in signals:
                self.result = stop
                return
        if self.fault:
            return
        if new_fall:
            self.falls.add(fall)
            self.recovery = fall
        # Only causal proof of a real death before removal belongs in this set.
        for key, source in deaths:
            if source not in ("player", "fall", "other"):
                continue
            state = self.state.get(key)
            if state == "requested":
                self.buffer.setdefault(key, source)
            elif state in ("live", "pending"):
                self.state[key] = "dead"
                if source == "player":
                    self.kills.add(key)
        # Input is confirmation for a previously issued request, never a leave call.
        for key in departures:
            if self.state.get(key) == "pending":
                self.state[key] = "gone"
        for keys in self.packs[:self.opened]:
            self.retire(keys)
        if (self.opened == len(self.packs) and not self.children and self.recovery is None
                and not self.buffer and all(v in ("dead", "gone") for v in self.state.values())):
            self.result = "sealed"
            self.seals.add(self.settlement)

    def recover(self, fall, safe_near_fight):
        if self.result or self.recovery is None or self.recovery != fall:
            return
        if not safe_near_fight:
            self.frame(stops=["interruption"])
            return
        self.recovery = None
        self.aid -= 1
        self.frame()

    def pending(self):
        return [k for k, state in self.state.items() if state == "pending"]


def player(keys):
    return [(k, "player") for k in keys]


def check_full(data, route, packs):
    plan = route["plan"]
    for mode in ("spare", "reverse", "all"):
        sim = Replay(data, packs)
        for index, size in enumerate(plan["pack_sizes"], 1):
            keys = sim.start()
            require(len(keys) == size, "pack blocked")
            sim.bind(reversed(keys))
            spared = ("escort", "soldier" if mode == "spare" else "raider")
            targets = [k for k in keys if mode == "all" or sim.role[k] not in spared]
            sim.frame(player(targets))
            pending = sim.pending()
            if pending:
                require(not sim.result, "premature clear")
                sim.frame(departures=pending)
            require(bool(sim.result) == (index == len(packs)), "wrong resolution boundary")
        expected = plan["planned_primaries"] if mode == "all" else plan["minimum_target_deaths"]
        require(sim.count("dead") == len(sim.kills) == expected and len(sim.broken) == plan["pacts"]
                and sim.result == "sealed" and len(sim.seals) == 1, "route outcome")
        sim.frame(player(keys), keys, ["abort"])
        require(sim.result == "sealed" and len(sim.seals) == 1 and len(sim.kills) == expected, "late replay")


def check_overlap(data, purge, hunt):
    run = Replay(data, purge)
    a = run.start()
    old = a[0]
    run.bind(a[:-1])
    run.frame(player(a[1:]))
    require(not run.start() and run.state[old] == "live" and a[-1] in run.buffer, "unbound advance")
    run.bind([a[-1]])
    require(not run.start(gap_ms=1999) and not run.start(fps=14), "premature admission")
    b = run.start(fps=15)
    run.bind(b)
    require(len(b) == 24 and b[0] != old and run.state[old] == "live", "old primary overwritten")
    run.frame(player(b[2:]))
    require(not run.start(), "must count three across both earlier packs")
    run.frame(player([b[1]]))
    c = run.start()
    run.bind(c)
    require(run.peak == 26 and run.state[b[0]] == run.state[old] == "live", "two older survivors")
    stale = [replace(old, generation=999), replace(old, run="other"), replace(old, group=2),
             replace(old, pack=2), replace(c[0], generation=old.generation)]
    run.frame(player(stale) + [(old, "cleanup")], [old])
    require(run.state[old] == run.state[c[0]] == "live", "replayed identity")
    run.frame(player(c + [b[0]]))
    require(not run.result and run.state[old] == "live", "earlier objective lost")
    run.frame([(old, "fall"), (old, "fall")])
    require(not run.result and run.count("dead") == 72 and len(run.kills) == 71, "late fall")
    # Keep one healthy target from the fourth pack all the way through the partial tail.
    fourth = run.start()
    run.bind(fourth)
    run.frame(player(fourth[1:]))
    for _ in purge[4:]:
        later = run.start()
        run.bind(later)
        run.frame(player(later))
    require(len(later) == 22 and not run.result and run.count("dead") == 237, "survivor at the tail")
    run.frame([(fourth[0], "fall")])
    require(run.result == "sealed" and len(run.kills) == 236, "final prior target")
    # The leader dies during setup. An escort from another group remains alive.
    r = Replay(data, hunt[:2])
    keys = r.start()
    leader, axe, courier, mace, next_leader, other = keys[:6]
    r.frame([(leader, "fall"), (leader, "fall")])
    r.bind(keys[:-1])
    require(not r.pending() and r.state[leader] == "dead", "early leave")
    r.bind(keys[-1:])
    require(r.pending() == [axe, mace] and r.state[other] == r.state[courier] == "live", "escort scope")
    r.frame([(axe, "player")], [axe, mace])
    require(r.state[axe] == "dead" and r.state[mace] == "gone" and r.kills == {axe}, "death vs leave")
    require(r.progress() == {(1, "leader"): 1}, "escort credited as objective")
    r.frame(player([mace] + keys[6:]))
    require(r.state[mace] == "gone" and mace not in r.kills and not r.start(), "stale death or early pack")
    r.frame(player([courier]))
    newer = r.start()
    r.bind(newer)
    r.frame(player([newer[0]]))
    require(r.state[next_leader] == r.state[other] == "live" and r.state[newer[1]] == "pending",
            "same group ordinal crossed pack boundary")
    r.frame(player([next_leader]))
    require(set(r.pending()) == {other, newer[1]}, "prior escort reassigned")
    r.frame(player(newer[2:]), [newer[1]])
    require(not r.result and r.pending() == [other], "earlier departure lost")
    r.frame(departures=[other])
    require(r.result == "sealed", "lost confirmation")


def check_pacts(data, twisted):
    # All 2^12 and 2^8 death subsets on the pact members of two real pack recipes.
    for pack, n in zip(twisted[1:3], (6, 4), strict=True):
        for bits in range(1 << (2*n)):
            r = Replay(data, [pack])
            keys = r.start()
            r.bind(keys)
            sides = [[k for k in keys if r.role[k] == role] for role in ("soldier", "raider")]
            require([len(side) for side in sides] == [n, n], "pact shape")
            dead = [k for i, k in enumerate(sides[0]+sides[1]) if bits & (1 << i)]
            r.frame(player(dead))
            mask = (1 << n)-1
            broken = bits & mask == mask or bits >> n == mask
            require(len(r.broken) == int(broken) and not r.result, "premature pact resolution")
            expected = set(sides[0]+sides[1])-set(dead) if broken else set()
            require(set(r.pending()) == expected, "wrong withdrawal subset")
    r = Replay(data, twisted[1:3])
    a = r.start()
    r.bind(a)
    keep = {next(k for k in a if r.role[k] == role) for role in ("soldier", "raider")}
    r.frame(player(set(a)-keep))
    b = r.start()
    r.bind(b)
    r.frame(player(k for k in b if r.role[k] != "soldier"))
    require(r.broken == {2} and all(r.state[k] == "live" for k in keep), "cross-pack pact")
    r.frame(departures=r.pending())
    r.frame(player(k for k in keep if r.role[k] == "raider"))
    require(r.broken == {1, 2} and not r.result and len(r.pending()) == 1, "late pact proof")
    r.frame(departures=r.pending())
    require(r.result == "sealed", "late pact settlement")


def check_endings(data, hunt, twisted):
    r = Replay(data, hunt)
    require(not r.start(room=63) and r.fault == "no_room" and not r.result, "truncated run")
    r = Replay(data, hunt[:1])
    roster = r.start()
    r.bind(roster[:-1])
    r.frame(player(roster), fall="binding")
    require(not r.result and not r.start() and r.buffer, "recovery during binding")
    r.bind(roster[-1:])
    require(not r.result and r.count("dead") == 24, "premature seal during recovery")
    r.recover("binding", True)
    require(r.result == "sealed" and r.aid == 0, "missing recovery proof")
    r = Replay(data, hunt[:1], aid=0)
    roster = r.start()
    r.bind(roster)
    r.frame(player(roster), fall="exhausted")
    require(r.result == "aid_exhausted" and not r.kills and not r.seals, "final death tie")
    # Final court has three independent leaders. A technical loss must stay stoppable.
    base = Replay(data, hunt[-1:])
    keys = base.start()
    base.bind(keys)
    leaders = [k for k in keys if base.role[k] == "leader"]
    base.frame(player(leaders))
    pending = base.pending()
    require(len(pending) == 9 and not base.result, "court")
    base.frame(departures=pending[:-1])
    for stop in data["shared"]["stops"]:
        r = deepcopy(base)
        r.frame(departures=pending, stops=[stop])
        r.frame(departures=pending)
        require(r.result == stop and not r.seals, "concurrent stop")
    for fault in ("refused", "unsafe", "missing", "unreachable", "leave_unconfirmed"):
        r = deepcopy(base)
        r.fault = fault
        r.frame(departures=pending)
        require(not r.result and not r.seals, "fault cleared")
        r.frame(stops=["abort"])
        require(r.result == "abort", "blocked abort")
    r = deepcopy(base)
    r.frame(departures=pending, fall="last")
    require(not r.result and r.recovery == "last", "fall plus final departure")
    r.recover("last", True)
    require(r.result == "sealed" and r.aid == 0 and len(r.seals) == 1, "last recovery")
    r = deepcopy(base)
    r.frame(fall="a")
    r.recover("a", False)
    require(r.result == "interruption" and not r.seals, "unsafe recovery")
    r = deepcopy(base)
    r.frame(fall="a")
    r.recover("a", True)
    r.frame(fall="a")
    r.recover("a", True)
    require(r.aid == 0 and r.state == base.state and r.kills == base.kills and not r.result, "recovery replay")
    r.frame(departures=pending, fall="b")
    require(r.result == "aid_exhausted" and not r.seals, "exhausted aid")
    r = Replay(data, twisted[-1:])
    keys = r.start()
    r.bind(keys)
    soldiers = [k for k in keys if r.role[k] == "soldier"]
    raiders = [k for k in keys if r.role[k] == "raider"]
    r.frame(player(soldiers[:3] + raiders[:3]))
    require(not r.pending() and not r.broken, "split pact")
    both = deepcopy(r)
    both.frame(player(soldiers[3:] + raiders[3:]))
    require(both.result == "sealed" and not both.pending() and both.broken == {1}, "double pact")
    r.children.add("owned")
    r.frame(player(raiders[3:]))
    require(r.pending() == soldiers[3:] and r.broken == {1}, "wrong survivors")
    r.frame(departures=soldiers)
    require(not r.result, "orphaned child")
    r.children.clear()
    r.frame()
    require(r.result == "sealed" and len(r.kills) == 9, "late child accounting")


def matched(data, hunt, twisted):
    """Script target choices on the same seed. These are not damage simulations."""
    trace = []
    # Hunt P6 G2 (Rush) and Twisted P3 G2+G3 (Chorus on G2).
    for build in BUILDS:
        h = Replay(data, hunt[:6])
        t = Replay(data, twisted[:3])
        for sim in (h, t):
            for i in range(len(sim.packs)):
                keys = sim.start()
                sim.bind(keys)
                if i+1 < len(sim.packs):
                    sim.frame(player(keys))
        group = h.packs[-1][4:8]
        lead, courier, escort, second = group
        require([h.role[k] for k in group] == ["leader", "courier", "escort", "courier"]
                and hunt[5]["groups"][1]["mark"] == "fleet_script"
                and twisted[2]["groups"][1]["mark"] == "chorus", "stale matched examples")
        allies = [k for k in t.packs[-1] if t.role[k] == "soldier"]
        raiders = [k for k in t.packs[-1] if t.role[k] == "raider"]
        require(len(allies) == len(raiders) == 4, "matched pact")
        actions = {
            "Crowd": ([group], [raiders[:2]+allies[:2], raiders[2:]]),
            "Focus": ([[lead], [courier], [second]], [[k] for k in raiders]),
            "Guard": ([[courier], [lead], [second]], [[k] for k in allies]),
            "Hybrid": ([[courier, second, lead]], [raiders[:3], raiders[3:]]),
        }
        hunt_steps, pact_steps = actions[build]
        for step in hunt_steps:
            h.frame(player(step))
        for i, step in enumerate(pact_steps):
            t.frame(player(step))
            if i+1 < len(pact_steps):
                require(not t.pending(), "pact broke early")
        require(h.pending() == ([] if build == "Crowd" else [escort]), "matched Hunt")
        expected = {"Crowd": allies[2:], "Focus": allies, "Guard": raiders, "Hybrid": allies}
        require(t.pending() == expected[build] and t.count("live") == 16, "matched Twisted")
        for sim, steps in ((h, hunt_steps), (t, pact_steps)):
            pending = sim.pending()
            sim.frame(departures=pending)
            require(not sim.result, "local victory settled the map")
            trace.append(dict(build=build, objective="hunt" if sim is h else "twisted_chronicle",
                              pack=sim.opened, death_batches=[coords(step) for step in steps],
                              confirmed_departures=coords(pending), still_live=sim.count("live")))
    return trace


def coords(keys):
    return [[k.group, k.slot] for k in keys]


def observations(data, item):
    """Accept a reviewed seed-17 effect trial only. Never infer active time from a summary."""
    fields = {"run", "route_sha256", "resolved_sha256", "build", "footage", "elapsed_ms", "active_ms", "exchanges"}
    require(set(item) == fields and item["build"] in BUILDS
            and all(isinstance(item[k], str) and item[k].strip() for k in ("run", "footage")), "bad trial")
    (route,) = [r for r in routes(data) if r["plan"]["route_sha256"] == item["route_sha256"]]
    require(route["plan"]["resolved_sha256"] == item["resolved_sha256"], "wrong trial draw")
    elapsed = item["elapsed_ms"]
    require(type(elapsed) is int and elapsed > 0 and isinstance(item["active_ms"], list)
            and isinstance(item["exchanges"], list), "bad evidence format")
    end = active = 0
    for a, b in item["active_ms"]:
        require(type(a) is type(b) is int and end <= a < b <= elapsed, "bad or overlapping active windows")
        active += b-a
        end = b
    packs = resolve(data, route, route["plan"]["fixture_draw"])
    seen = set()
    for ts, p, g, s, generation in item["exchanges"]:
        require(all(type(x) is int and x > 0 for x in (p, g, s, generation))
                and type(ts) is int and any(a <= ts < b for a, b in item["active_ms"]), "bad exchange")
        require(p <= len(packs) and g <= len(packs[p-1]["groups"])
                and s <= len(packs[p-1]["groups"][g-1]["members"]) and (p, g, s) not in seen,
                "foreign or duplicate primary")
        seen.add((p, g, s))
    return dict(active_ms=active, distinct_exchanges=len(seen), status="requires_footage_review")


def validate(data):
    require(data["schema_version"] == 4 and data["status"] == "hold_for_live_verification"
            and data["example_field"] == "RoguelikeField" and set(data["alternates"]) == {"routes"}, "wrong draft")
    admission, shared, marks = data["admission"], data["shared"], data["elite_draw"]
    require(admission["minimum_active_s"] == 300 and admission["preferred_faced"] == [100, 300]
            and admission["tiers"] == ["I", "II", "III", "IV", "V"]
            and admission["live_allowlist"] == marks["live_allowlist"] == [], "unapproved offer")
    require(shared["contacts"]["actual_faced"] is shared["contacts"]["actual_active_s"] is None
            and shared["contacts"]["source"] == "timecoded_footage_only", "unmeasured evidence")
    spec = shared["setup"]
    require(spec == dict(layout="player_relative_ring", wave_size=24, next_wave_at=2, ring=6, radius_m=14,
                         spread_m=6, interval_ms=150, wave_gap_ms=2000, min_fps=15, track_max=1024,
                         track_reserve=16, tracks_per_primary=2, ordinary_test_boss=0, run_limit_s=None),
            "review density settings")
    terminal = shared["terminal"]
    require(terminal["kind"] == "ordinary" and terminal["boss_requests"] == terminal["boss_count"] == 0
            and terminal["settlements_per_clear"] == terminal["max_delivery_intents_per_clear"] == 1
            and terminal["settlement_identity"] == ["kind", "run"]
            and shared["credit"]["killer_required"] is False, "bad terminal or credit")
    require(marks["groups_per_chapter"] == [1, 1, 2, 2] and marks["fixture_seed"] == 17
            and marks["members_per_group"] == 4 and marks["status"] == "withheld"
            and all(e["support"] == "unknown" for e in marks["effect"].values()), "bad marks")
    require(shared["hud"]["open"] == "Open Starpath" and json.dumps(data, ensure_ascii=False).isascii(),
            "HUD vocabulary")
    rows = load(ROOT / "data/2.06.1/poc2_keys.json")["resolved"]
    names = {r["name"] for r in rows if r["table"] == "characterinfo" and r["spawn_actor_type"] == 3
             and set(r["archives"]) == {"characterinfo", "characterinfo.dlc_01"}}
    require(len(set(data["actors"].values())) == len(data["actors"]) == 7
            and names.issuperset(data["actors"].values()), "actor name evidence")
    require([(r["id"], r["variant"]) for r in routes(data)] == list(EXPECTED)
            and len(data["objectives"]) == 3, "wrong route set")
    layouts = []
    used = set()
    for r in routes(data):
        require(set(r) == {"id", "variant", "title", "preview", "schedule", "plan"}
                and len(r["schedule"]) == len(data["chapters"]) == 4, "bad route shape")
        plan = derive(data, r)
        require(digest(plan) == digest(r["plan"]), f"stale plan, hash, or draw for {r['title']}")
        packs = resolve(data, r, plan["fixture_draw"])
        used.update(g["name"] for p in packs for g in p["groups"])
        layouts.append(packs)
    require(used == set(data["groups"]), "unused group")
    return layouts


def reject(fn, *args):
    try:
        fn(*args)
    except (ValueError, KeyError, TypeError, IndexError):
        return
    raise ValueError("invalid input accepted")


def negatives(data):
    for path, value in [
        ("schema_version", 3), ("shared.setup.wave_size", 12), ("shared.terminal.boss_requests", 1),
        ("shared.contacts.actual_active_s", 300), ("actors.bola", "unresolved"), ("shared.hud.open", "Enter"),
        ("elite_draw.effect.chorus.counter", "old"), ("groups.file.members.0", "bola"),
        ("objectives.1.schedule.0.0.0", "court"), ("objectives.2.schedule.0.1.0", "ring"),
        ("objectives.0.plan.fixture_draw.0.0", 1), ("alternates.routes.0.plan.route_sha256", "old"),
        ("objectives.0.plan.pack_sizes.9", 24), ("objectives.0.plan.fast_active_s", 1),
    ]:
        changed = deepcopy(data)
        node = changed
        *parts, last = [int(x) if x.isdigit() else x for x in path.split(".")]
        for part in parts:
            node = node[part]
        node[last] = value
        reject(validate, changed)
    # Arbitrary unit-test ticks exercise the importer. No live sample is bundled.
    plan = data["objectives"][0]["plan"]
    trial = dict(run="synthetic", route_sha256=plan["route_sha256"], resolved_sha256=plan["resolved_sha256"],
                 build="Guard", footage="synthetic", elapsed_ms=10, active_ms=[[0, 2], [4, 6]],
                 exchanges=[[0, 1, 1, 1, 1], [5, 10, 6, 2, 238]])
    require(observations(data, trial)["active_ms"] == 4, "trial import")
    for bad in [dict(exchanges=trial["exchanges"]*2), dict(active_ms=[[0, 4], [3, 5]]),
                dict(exchanges=[[5, 10, 6, 3, 239]]), dict(exchanges=[[2, 1, 1, 1, 1]]),
                dict(footage=""), dict(resolved_sha256="old"), dict(elapsed_ms=True)]:
        reject(observations, data, trial | bad)


def links(data):
    count = 0
    for name in ("OBJECTIVES", "README", "STATUS", "DECISIONS", "OVERVIEW", "ENGINE_CONTRACT"):
        path = DESIGN / (name + ".md")
        for link in re.findall(r"\]\(([^)]+)\)", path.read_text("utf-8")):
            if link.startswith("https://"):
                continue
            file, _, anchor = link.partition("#")
            target = path.parent / file if file else path
            require(target.is_file(), link)
            if anchor:
                titles = re.findall(r"^#+ (.+)$", target.read_text("utf-8"), re.M)
                require(anchor in [re.sub(r"[^\w -]", "", t.lower()).replace(" ", "-") for t in titles], link)
            count += 1
    doc = (DESIGN / "OBJECTIVES.md").read_text("utf-8")
    hud = data["shared"]["hud"]
    rules = data["rules"]
    for text in [hud["open"], hud["clear"], rules["sweep"]["hud"].format(down=22, goal=238),
                 rules["pursuit"]["hud"].format(leader=1, leaders=67, courier=2, couriers=171),
                 rules["pact"]["hud"].format(pack=2, soldier=3, raider=3, side=6, broken=0, pacts=12)]:
        require(text in doc, text)
    for effect in data["elite_draw"]["effect"].values():
        require(effect["tell"] + " | " + effect["counter"] in doc, "stale counter")
    return count


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trace", action="store_true", help="print the matched synthetic trial")
    parser.add_argument("--observations", type=Path, help="check a seed-17 effect trial annotated from footage")
    args = parser.parse_args()
    directory = DESIGN / "data"
    print("Build comparison input:", growth(directory))
    data = load(directory / "objectives.json")
    layouts = validate(data)
    spec = data["shared"]["setup"]
    for size in (12, 20, 22, 24):
        room = 2*size + 16
        for alive, gap, fps, free in product(range(4), (1999, 2000), (0, 14, 15), (room-1, room)):
            expected = ("no_room" if free < room else "gap" if gap < 2000 else "alive" if alive > 2
                        else "fps" if alive and fps == 14 else "go")
            require(gate(spec, size, alive, free, gap, fps) == expected, "gate mismatch")
    for route, packs in zip(routes(data), layouts, strict=True):
        plan = route["plan"]
        options = choices(data, packs)
        for seed in range(128):
            a, b = [draw(data, plan["route_sha256"], options, seed, mode) for mode in ("formation", "effect")]
            require([m[:2] for m in a] == [m[:2] for m in b] and len({m[0] for m in a}) == 6, "draw drift")
            for selection in (a, b):
                require(sorted(Counter(m[2] for m in selection).values()) == [3, 3], "unbalanced pair")
        formation = draw(data, plan["route_sha256"], options, 17, "formation")
        check_full(data, route, resolve(data, route, formation, "formation"))
        check_full(data, route, packs)
        print(route["title"], plan["pack_sizes"], plan["route_sha256"])
    purge, hunt, twisted = layouts[:3]
    check_overlap(data, purge, hunt)
    check_pacts(data, twisted)
    check_endings(data, hunt, twisted)
    trace = matched(data, hunt, twisted)
    negatives(data)
    if args.trace:
        print(json.dumps(trace, indent=2))
    if args.observations:
        print(json.dumps(observations(data, load(args.observations))))
    print(f"PASS: 6 held routes, 128 seeds per mode, 36 full replays, 4352 pact subsets, "
          f"8 matched cases, {links(data)} local links.")
    print("Offline only. Active time and contacts unknown. No live approvals.")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, TypeError, KeyError, IndexError, AttributeError, OSError) as exc:
        raise SystemExit(f"Invalid input or failed check: {exc}") from exc
