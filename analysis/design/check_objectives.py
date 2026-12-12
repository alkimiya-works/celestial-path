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
from runpy import run_path

ROOT = Path(__file__).resolve().parents[2]
DESIGN = ROOT / "design"
FIXTURE = Path(__file__).parent / "fixtures/pr28/progression.json"
REFERENCE = run_path(str(Path(__file__).with_name("check_density_reference.py")))
BUILDS = ("Crowd", "Focus", "Guard", "Hybrid")
EXPECTED = {
    # Minimum deaths, maximum withdrawals, and units of progress for reward trials.
    ("purge", "normal"): (320, 0, 80),
    ("hunt", "normal"): (256, 64, 80),
    ("twisted_chronicle", "normal"): (256, 64, 55),
    ("purge", "crossroads"): (320, 0, 80),
    ("hunt", "dispatch"): (280, 40, 80),
    ("twisted_chronicle", "broken_ranks"): (280, 40, 65),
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
    fields = {"schema_version", "status", "live_allowlist", "targets", "measured_active_s",
              "measured_engaged", "skills_tabs", "builds"}
    if actual:
        tables = {"paths", "masteries", "links", "combat", "economy", "journey"}
        fields.update(tables | {"points_after_seals"})
        require(all(isinstance(data[k], dict) and data[k] for k in tables)
                and isinstance(data["points_after_seals"], list) and data["points_after_seals"],
                "incomplete progression.json in checkout")
    require(set(data) == fields, "unknown progression revision")
    # v2's historic comparison interval is not a limit on a v5 trial.
    require(type(data["schema_version"]) is int and data["schema_version"] == 2
            and data["status"] == "offline_hypotheses_only" and data["live_allowlist"] == []
            and digest(data["targets"]) == digest({"active_s": 300, "engaged": [100, 300]})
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
    """Preserve ordered pack, group and slot membership, including the final full pack."""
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
    """Keep the opening pack plain. The last chapter needs both packs."""
    by_chapter = defaultdict(list)
    for p, pack in enumerate(packs, 1):
        if p in data["elite_draw"]["excluded_packs"]:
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
    units = 0
    for pack in packs:
        require(len(pack["groups"]) == 10, "pack must contain ten groups")
        local = Counter()
        for group in pack["groups"]:
            require(group["rule"] in allowed[route["id"]], "foreign group")
            roles = Counter(m["role"] for m in group["members"])
            require(roles.total() == 4, "group must contain four members")
            if group["rule"] == "pact":
                require(roles == {"soldier": 2, "raider": 2}, "wrong pact group")
            else:
                units += 1
            if roles["escort"]:
                require(roles["leader"] == 1, "unowned escort")
            if route["id"] == "twisted_chronicle" and roles["bandit"]:
                require(all(m["actor"] != data["actors"]["bola"] for m in group["members"]),
                        "ambiguous raider cue")
            local.update(roles)
        if local["soldier"] or local["raider"]:
            require(local["soldier"] == local["raider"] > 0, "unbalanced pact")
            pacts += 1
        sizes.append(local.total())
        spared += local["escort"] + local["soldier"]
        counts.update(local)
    total = sum(sizes)
    key = route["id"], route["variant"]
    require((total-spared, spared, units+pacts) == EXPECTED[key], f"bad role totals {key}")
    require(total == 320 and sizes == [spec["wave_size"]]*8, "bad pack partition")
    revision = route_hash(data, route)
    marks = draw(data, revision, choices(data, packs), data["elite_draw"]["fixture_seed"], "effect")
    return dict(pack_count=len(packs), pack_sizes=sizes, group_count=sum(len(p["groups"]) for p in packs),
                planned_primaries=total, minimum_target_deaths=total-spared, max_withdrawals=spared,
                role_counts=dict(sorted(counts.items())), pacts=pacts, marked_groups=len(marks),
                marked_primaries=len(marks)*4, route_sha256=revision, fixture_draw=marks,
                resolved_sha256=digest(resolve(data, route, marks)))


def gate(spec, size, live, queued, room, gap_ms, fps):
    occupied = live + queued
    if room < spec["tracks_per_primary"] * size + spec["track_reserve"]:
        return "no_room"
    if gap_ms < spec["wave_gap_ms"]:
        return "gap"
    if occupied > spec["next_wave_at"]:
        return "alive"
    if occupied and 0 < fps < spec["min_fps"]:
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
        self.guard_limit = self.shared["guard"]["max_replacements"]
        self.replacements = 0
        self.last_request_ms = None
        self.deadline_ms = None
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

    def proofs(self):
        """Original objective units for consumer tests, without awarding currency."""
        proven = {(p, "pact") for p in self.broken}
        for p, keys in enumerate(self.packs[:self.opened], 1):
            groups = defaultdict(list)
            for k in keys:
                if k in self.designated and self.role[k] not in ("soldier", "raider"):
                    groups[k.group].append(k)
            for group, targets in groups.items():
                if all(self.state[k] == "dead" for k in targets):
                    proven.add((p, group))
        return proven

    def start(self, now_ms=None, fps=0, room=None, safe=True):
        if self.result or self.fault or self.recovery or self.opened == len(self.packs) or self.count("requested"):
            return []
        keys = self.packs[self.opened]
        if not safe:
            self.fault = "unsafe"
            return []
        live = self.count("live") + self.count("pending")
        queued = self.count("queued") + self.count("replacing")
        if room is None:
            room = self.spec["track_max"] - self.spec["tracks_per_primary"] * (len(self.state) + self.replacements)
        # Earliest nominal request times unless supplied by the test.
        gap = self.spec["wave_gap_ms"]
        if now_ms is None:
            now_ms = self.last_request_ms + gap if self.opened else 0
        if self.opened:
            gap = now_ms - self.last_request_ms
        reason = gate(self.spec, len(keys), live, queued, room, gap, fps)
        if reason == "no_room":
            self.fault = reason
        if reason != "go":
            return []
        # Reserve a sequence of requests. Bind separately, possibly out of order.
        self.last_request_ms = now_ms + (len(keys)-1) * self.spec["interval_ms"]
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

    def strand(self, key):
        """Reserve one replacement. The old actor still needs departure proof."""
        if not self.result and not self.fault and self.state.get(key) == "live":
            outstanding = self.count("replacing") + self.count("queued")
            if self.replacements + outstanding >= self.guard_limit:
                self.fault = "guard_exhausted"
            else:
                self.state[key] = "replacing"

    def respawn(self, key):
        if self.result or self.fault or self.recovery or self.state.get(key) != "queued":
            return None
        # Wait for this roster's binds before deciding if a spare is still due.
        keys = self.packs[key.pack-1]
        if any(self.state[k] == "requested" for k in keys):
            return None
        self.replacements += 1
        fresh = replace(key, generation=len(self.role)+1)
        self.role[fresh] = self.role[key]
        if key in self.designated:
            self.designated.add(fresh)
        keys[keys.index(key)] = fresh
        del self.state[key]
        self.state[fresh] = "requested"
        return fresh

    def retire(self, keys):
        if any(self.state[k] == "requested" for k in keys):
            return
        leaders = {k.group for k in keys if self.role[k] == "leader" and self.state[k] == "dead"}
        sides = [[k for k in keys if self.role[k] == role] for role in ("soldier", "raider")]
        broken = any(side and all(self.state[k] == "dead" for k in side) for side in sides)
        if broken:
            self.broken.add(keys[0].pack)
        for k in keys:
            if self.state[k] not in ("live", "replacing", "queued"):
                continue
            escort = self.role[k] == "escort" and k.group in leaders
            if escort or (broken and self.role[k] in ("soldier", "raider")):
                # A queued slot already has proof that its old actor left.
                self.state[k] = "gone" if self.state[k] == "queued" else "pending"

    def goals_met(self):
        for keys in self.packs:
            for key in keys:
                if self.state.get(key) not in ("gone", "dead"):
                    return False
                if key not in self.designated:
                    continue
                if self.role[key] in ("soldier", "raider"):
                    if key.pack not in self.broken:
                        return False
                elif self.state[key] != "dead":
                    return False
        return True

    def frame(self, deaths=(), departures=(), stops=(), fall=None, elapsed_ms=0):
        if self.result:
            return
        signals = set(stops)
        if self.deadline_ms is not None and elapsed_ms >= self.deadline_ms:
            signals.add("timeout")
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
            elif state in ("live", "pending", "replacing"):
                self.state[key] = "dead"
                if source == "player":
                    self.kills.add(key)
        # Input is confirmation for a previously issued request, never a leave call.
        for key in departures:
            if self.state.get(key) == "pending":
                self.state[key] = "gone"
            elif self.state.get(key) == "replacing":
                self.state[key] = "queued"
        for keys in self.packs[:self.opened]:
            self.retire(keys)
        if (self.opened == len(self.packs) and not self.children and self.recovery is None
                and not self.buffer and self.goals_met()):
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
        require(len(sim.proofs()) == EXPECTED[route["id"], route["variant"]][2], "lost resolution unit")
        require(sim.count("dead") == len(sim.kills) == expected and len(sim.broken) == plan["pacts"]
                and sim.count("gone") == plan["planned_primaries"] - expected
                and sim.result == "sealed" and len(sim.seals) == 1, "route outcome")
        sim.frame(player(keys), keys, ["abort"])
        require(sim.result == "sealed" and len(sim.seals) == 1 and len(sim.kills) == expected, "late replay")

    # Keep a required first-pack target until the final pack, with the minimum
    # deaths. Alternate sides per pact. Every admission still has a live debt.
    sim = Replay(data, packs)
    for p in range(1, 9):
        keys = sim.start()
        require(len(keys) == 40, "minimum path blocked")
        sim.bind(keys)
        if p == 1:
            first = next(k for k in keys if sim.role[k] in ("bandit", "courier"))
        spare = "soldier" if p % 2 else "raider"
        sim.frame(player(k for k in keys if k != first and sim.role[k] not in ("escort", spare)))
        sim.frame(departures=sim.pending())
        require(not sim.result and sim.count("live") == 1 and sim.state[first] == "live", "lost old debt")
    sim.frame(player([first]))
    require(sim.result == "sealed" and len(sim.kills) == plan["minimum_target_deaths"]
            and sim.count("gone") == plan["max_withdrawals"], "minimum overlap proof")

    # Carry a required slot through sector reuse. Rotate nineteen others at each gate.
    sim = Replay(data, packs)
    carry = []
    for index in range(8):
        keys = sim.start()
        require(len(keys) == 40, "threshold path blocked")
        sim.bind(keys)
        if carry:
            require(len(carry) == 20 and sim.count("live") + sim.count("pending") == 60, "wrong peak")
            sim.frame(player(carry[1:]))
        carry = carry[:1] + keys[:19 if index else 20]
        sim.frame(player(k for k in keys if k not in carry))
    old = carry[0]
    sim.frame(player(carry[1:]))
    require(not sim.result and sim.state[old] == "live" and sim.peak == 60, "lost pack one target")
    sim.frame([(old, "fall"), (old, "fall")])
    require(sim.result == "sealed" and len(sim.kills) == 319 and len(sim.seals) == 1, "old fall proof")


def check_overlap(data, purge, hunt):
    run = Replay(data, purge)
    a = run.start()
    old = a[0]
    run.bind(a[:-1])
    run.frame(player(a[1:]))
    require(not run.start() and run.state[old] == "live" and a[-1] in run.buffer, "unbound advance")
    run.bind([a[-1]])
    require(run.last_request_ms == 5850 and not run.start(now_ms=7849) and not run.start(fps=14),
            "premature admission")
    b = run.start(now_ms=7850, fps=15)
    run.bind(b)
    run.frame(player(b[20:]))
    require(not run.start(), "one old plus twenty new")
    run.frame(player([b[19]]))
    c = run.start()
    run.bind(c)
    require(run.peak == 60 and run.state[b[0]] == run.state[old] == "live", "older survivors")
    stale = [replace(old, generation=999), replace(old, run="other"), replace(old, group=2),
             replace(old, pack=2), replace(c[0], generation=old.generation)]
    run.frame(player(stale) + [(old, "cleanup")], [old])
    require(run.state[old] == run.state[c[0]] == "live", "replayed identity")
    run.frame(player(c + b[:19]))
    require(not run.result and run.count("dead") == 119 and run.state[old] == "live", "lost objective")
    run.frame([(old, "fall"), (old, "fall")])
    require(not run.result and run.count("dead") == 120 and len(run.kills) == 119, "late fall")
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
    require(r.state[mace] == "gone" and mace not in r.kills, "stale death")
    require(r.state[courier] == "live", "unreleased courier")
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
    require(not r.result and r.state[courier] == "live", "courier waived")
    r.frame(player([courier]))
    require(r.result == "sealed", "lost confirmation")


def check_pacts(data, layouts):
    # Within a pack, only the two side counts decide the pact. Check each count
    # pair for every actual pact, comparing exact survivor sets in both orders.
    cases = 0
    for packs in layouts:
        for pack in packs:
            base = Replay(data, [pack])
            keys = base.start()
            base.bind(keys)
            a, b = [[k for k in keys if base.role[k] == role] for role in ("soldier", "raider")]
            if not a:
                continue
            n = len(a)
            require(n == len(b), "unequal pact")
            for x, y in product(range(n+1), repeat=2):
                for left, right in ((a, b), (a[::-1], b[::-1])):
                    r = Replay(data, [pack])
                    r.bind(r.start())
                    r.frame(player(left[:x]+right[:y]))
                    broken = n in (x, y)
                    expected = set(left[x:]+right[y:]) if broken else set()
                    require(len(r.broken) == int(broken) and set(r.pending()) == expected
                            and not r.result, "wrong pact or lost sweep")
                    cases += 1
    twisted = layouts[0]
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
    return cases


def stalled(spec, windows):
    """Synthetic, unpaused samples: ms, height, range, gain, movement, player kill, paused."""
    elapsed = idle = 0
    for ms, height, distance, gain, move, kill, paused in windows:
        if paused:
            continue
        elapsed += ms
        idle += min(ms, max(0, elapsed - spec["settle_ms"]))
        if distance <= spec["engage_m"] or gain >= spec["approach_m"] or move >= spec["move_m"] or kill:
            idle = 0
        limit = spec["height_stall_ms"] if abs(height) > spec["height_gap_over_m"] else spec["stall_ms"]
        if idle >= limit:
            return True
    return False


def check_guard(data, hunt, twisted):
    spec = data["shared"]["guard"]
    for height, ms in ((4, 25000), (4.1, 13000), (-5, 13000)):
        waiting = (ms-1, height, 9, 0, 0, False, False)
        pause = (30000, height, 9, 0, 0, False, True)
        last = (1, height, 9, 0, 0, False, False)
        require(not stalled(spec, [waiting, pause]) and stalled(spec, [waiting, pause, last]), "guard clock")
        for progress in ((6, 0, 0, False), (9, 2, 0, False), (9, 0, 6, False), (9, 0, 0, True)):
            require(not stalled(spec, [waiting, (1, height, *progress, False), last]), "false replacement")

    # Replace an old leader without dismissing either group's escorts. A genuine
    # death before removal cancels the replacement, even on a simultaneous leave.
    sim = Replay(data, hunt[:2])
    keys = sim.start()
    sim.bind(keys)
    lead, axe, courier, mace, other, guard = keys[:6]
    sim.strand(lead)
    tie = deepcopy(sim)
    tie.frame([(lead, "fall")], [lead])
    require(tie.respawn(lead) is None and tie.pending() == [axe, mace] and not tie.kills, "guard tie")
    sim.frame(departures=[lead, lead])
    require(not sim.pending() and not sim.progress() and not sim.kills, "guard withdrawal")
    sim.frame(player(keys[21:]))
    require(sim.count("queued") == 1 and not sim.start(), "20 plus 1 admitted")
    sim.frame(player([keys[20]]))
    require(not sim.start(fps=14), "fps hold lost")
    second = sim.start(fps=15)
    require(len(second) == 40, "19 plus 1 refused")
    sim.bind(second)
    sim.frame(player(second))
    fresh = sim.respawn(lead)
    sim.frame(player([lead, replace(fresh, run="foreign")]), [lead], fall="revive")
    require(sim.state[fresh] == "requested" and not sim.pending(), "stale generation")
    sim.recover("revive", True)
    sim.bind([fresh])
    sim.frame(player([fresh, fresh]))
    require(sim.pending() == [axe, mace] and fresh in sim.kills and lead not in sim.kills
            and all(sim.state[k] == "live" for k in (courier, other, guard)), "replacement ownership")
    sim.children.add(axe)
    sim.frame(player(k for k in keys if k not in (lead, axe, mace)), sim.pending())
    require(not sim.result and sim.count("gone") == 2, "lost child")
    sim.children.remove(axe)
    sim.frame()
    require(sim.result == "sealed" and len(sim.kills) == 78, "stale slot after replacement")

    # Resolving the earlier pact must cancel an unissued replacement for its
    # spared side. A request already in flight needs a bind and a fresh leave.
    r = Replay(data, twisted[1:3])
    a = r.start()
    r.bind(a)
    soldiers = [k for k in a if r.role[k] == "soldier"]
    target = next(k for k in a if r.role[k] == "raider")
    r.frame(player(set(a)-set(soldiers)-{target}))
    slot = soldiers[0]
    r.strand(slot)
    r.frame(departures=[slot])
    b = r.start()
    r.bind(b)
    inflight = deepcopy(r)
    inflight.strand(soldiers[1])
    inflight.frame(departures=[soldiers[1]])
    new = inflight.respawn(slot)
    inflight.frame(player([target]))
    require(inflight.respawn(soldiers[1]) is None, "issued before spare decision")
    require(not inflight.result, "unbound replacement settled")
    inflight.bind([new])
    require(new in inflight.pending() and slot not in inflight.pending()
            and inflight.state[soldiers[1]] == "gone", "rebound spared slot")
    inflight.frame(player(b), inflight.pending())
    require(inflight.result == "sealed" and inflight.count("gone") == 6, "in-flight spare")
    r.frame(player([target]))
    require(r.respawn(slot) is None and r.state[slot] == "gone" and r.pending() == soldiers[1:]
            and r.broken == {1} and r.count("live") == 40, "retired opponent returned")
    r.frame(player(b+[slot]), soldiers)
    require(r.result == "sealed" and r.count("gone") == 6 and len(r.kills) == 74, "retired proof")

    # The final required courier can stall the run even at zero live occupancy.
    r = Replay(data, hunt)
    for _ in hunt:
        keys = r.start()
        r.bind(keys)
        if r.opened < len(hunt):
            r.frame(player(keys))
    key = next(k for k in keys if r.role[k] == "courier")
    r.frame(player(set(keys)-{key}))
    for _ in range(48):
        r.strand(key)
        r.frame(departures=[key])
        require(not r.result and key not in r.kills, "queued slot counted")
        new = r.respawn(key)
        require(new and new.generation != key.generation, "guard budget or identity")
        r.bind([new])
        r.frame(player([key]))
        key = new
    good = deepcopy(r)
    good.frame([(key, "fall")])
    require(good.result == "sealed" and len(good.kills) == 319, "last recovery failed")
    r.strand(key)
    r.frame([(key, "vanished")])
    require(r.fault == "guard_exhausted" and not r.seals and r.count("dead") == 319, "false clear at cap")
    r.frame(stops=["abort"])
    require(r.result == "abort", "exit unavailable")


def check_boundaries(data, hunt):
    sim = Replay(data, hunt)
    keys = sim.start()
    sim.bind(keys)
    sim.frame(player(keys))
    unsafe = deepcopy(sim)
    require(not unsafe.start(safe=False) and unsafe.fault == "unsafe", "out of bounds admitted")
    sim.frame(stops=["abort"])
    require(not sim.start() and not sim.seals, "abort between packs")
    # Equality with the configured deadline beats final proof, including recovery.
    sim = Replay(data, hunt[:1])
    sim.deadline_ms = 1800000
    keys = sim.start()
    sim.bind(keys)
    sim.frame(player(keys[:10]), elapsed_ms=1799998)
    early = deepcopy(sim)
    early.frame(player(keys), elapsed_ms=1799999)
    require(early.result == "sealed", "valid clear blocked")
    sim.frame(player(keys), elapsed_ms=1800000, fall="same")
    sim.recover("same", True)
    require(sim.result == "timeout" and len(sim.kills) == 10 and not sim.seals, "timeout tie")
    sim = Replay(data, hunt[:1])
    keys = sim.start()
    sim.bind(keys)
    sim.strand(keys[0])
    sim.frame(departures=keys[:1])
    sim.frame(stops=["abort", "timeout"])
    require(sim.result == "abort" and sim.respawn(keys[0]) is None, "queued work after abort")


def check_endings(data, hunt, twisted):
    r = Replay(data, hunt)
    require(not r.start(room=95) and r.fault == "no_room" and not r.result, "truncated run")
    r = Replay(data, hunt[:1])
    roster = r.start()
    r.bind(roster[:-1])
    r.frame(player(roster), fall="binding")
    require(not r.result and not r.start() and r.buffer, "recovery during binding")
    r.bind(roster[-1:])
    require(not r.result and r.count("dead") == 40, "premature seal during recovery")
    r.recover("binding", True)
    require(r.result == "sealed" and r.aid == 0, "missing recovery proof")
    r = Replay(data, hunt[:1], aid=0)
    roster = r.start()
    r.bind(roster)
    r.frame(player(roster), fall="exhausted")
    require(r.result == "aid_exhausted" and not r.kills and not r.seals, "final death tie")
    # Three courts share a pack with required couriers.
    base = Replay(data, hunt[-1:])
    keys = base.start()
    base.bind(keys)
    base.frame(player(k for k in keys if k in base.designated))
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
    r.frame(player([k for k in keys if r.role[k] == "bandit"] + soldiers[:3] + raiders[:3]))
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
    require(r.result == "sealed" and len(r.kills) == 37, "late child accounting")


def check_marked_overlap(data, hunt, twisted):
    """Test proposed cue conditions and #46 ownership. No stat or payout simulation."""
    effects = data["elite_draw"]["effect"]

    def eligible(run, packs, k, distance, ally=None, linked=False):
        if run.result or run.fault or run.state.get(k) != "live":
            return False
        mark = packs[k.pack-1]["groups"][k.group-1]["mark"]
        if mark == "fleet_script":
            return distance > effects[mark]["range_over_m"]
        return (mark == "chorus" and linked and ally != k and run.state.get(ally) == "live"
                and (k.pack, k.group) == (ally.pack, ally.group)
                and distance <= effects[mark]["ally_within_m"])

    r = Replay(data, hunt)
    for p in range(1, 7):
        keys = r.start()
        r.bind(keys)
        if p < 6:
            r.frame(player(keys))
    lead, courier = keys[4:6]
    r.frame(player(set(keys)-{lead, courier}))
    require(eligible(r, hunt, lead, 6.1) and not eligible(r, hunt, lead, 6), "Rush distance")
    r.strand(lead)
    r.frame(departures=[lead])
    fresh = r.respawn(lead)
    r.bind([fresh])
    require(not eligible(r, hunt, lead, 8) and eligible(r, hunt, fresh, 8), "Rush generation")
    p7 = r.start()
    r.bind(p7)
    require(r.count("live") == 42, "matched overlap")
    r.frame(player(p7+[lead]), fall="same")
    prior = r.proofs()
    r.recover("same", True)
    require(prior == r.proofs() and (6, 2) not in prior and (7, 2) in prior and len(prior) == 69,
            "group proof changed during recovery")
    r.frame(player([fresh, courier, fresh]))
    require(len(r.proofs()) == 70 and not r.result, "duplicate group proof")
    for reason in ("abort", "aid_exhausted"):
        stopped = deepcopy(r)
        stopped.frame(stops=[reason])
        stopped.frame(player(p7))
        require(stopped.proofs() == r.proofs() and not stopped.seals, "lost prior proof or false bonus")

    r = Replay(data, twisted)
    for p in range(1, 4):
        keys = r.start()
        r.bind(keys)
        if p < 3:
            r.frame(player(keys))
    x, y = keys[4:6]
    require(eligible(r, twisted, x, 4, y, True)
            and not eligible(r, twisted, x, 4.1, y, True)
            and not eligible(r, twisted, x, 4, y, False)
            and not eligible(r, twisted, x, 4, keys[8], True), "Chorus group or range")
    r.frame(player(k for k in keys if r.role[k] == "raider"))
    require(x in r.pending() and not eligible(r, twisted, x, 4, y, True), "Chorus after release")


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
        require(t.pending() == expected[build] and h.count("live") == 36 and t.count("live") == 32, "matched Twisted")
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
    require(type(data["schema_version"]) is int and data["schema_version"] == 5 and data["status"] == "hold_for_live_verification"
            and data["example_field"] == "RoguelikeField" and set(data["alternates"]) == {"routes"}, "wrong draft")
    admission, shared, marks = data["admission"], data["shared"], data["elite_draw"]
    require(admission["minimum_active_s"] == 300 and admission["contact_ceiling"] is None
            and "preferred_faced" not in admission
            and admission["tiers"] == ["I", "II", "III", "IV", "V"]
            and admission["live_allowlist"] == marks["live_allowlist"] == [], "unapproved offer")
    require(shared["contacts"]["actual_faced"] is shared["contacts"]["actual_active_s"] is None
            and shared["contacts"]["source"] == "timecoded_footage_only", "unmeasured evidence")
    spec = shared["setup"]
    ref = REFERENCE
    expected = dict(layout="player_relative_ring", wave_size=ref["PACK"], next_wave_at=ref["THRESHOLD"],
                    ring=ref["SECTORS"], radius_m=ref["RADIUS"], spread_m=ref["SPREAD"],
                    interval_ms=ref["INTERVAL_MS"], wave_gap_ms=ref["GAP_MS"], min_fps=15, track_max=1024,
                    track_reserve=16, tracks_per_primary=2, ordinary_test_boss=0, run_limit_s=None)
    require(digest(spec) == digest(expected), "density reference mismatch")
    require(shared["guard"] == dict(settle_ms=5000, stall_ms=20000, height_stall_ms=8000,
                                    height_gap_over_m=4, engage_m=6, approach_m=2, move_m=6,
                                    breadcrumb_m=[6, 20], fallback_radius_m=5, max_replacements=48),
            "guard settings")
    terminal = shared["terminal"]
    require(terminal["kind"] == "ordinary" and terminal["boss_requests"] == terminal["boss_count"] == 0
            and terminal["settlements_per_clear"] == terminal["max_delivery_intents_per_clear"] == 1
            and terminal["settlement_identity"] == ["kind", "run"]
            and shared["credit"]["killer_required"] is False, "bad terminal or credit")
    require(marks["revision"] == "ink.3" and marks["excluded_packs"] == [1]
            and marks["groups_per_chapter"] == [1, 1, 2, 2] and marks["fixture_seed"] == 17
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
                and len(r["schedule"]) == len(data["chapters"]) == 4
                and all(len(rows) == 2 for rows in r["schedule"]), "bad route shape")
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
        ("schema_version", 4), ("shared.setup.wave_size", 24), ("shared.terminal.boss_requests", 1),
        ("shared.contacts.actual_active_s", 300), ("actors.bola", "unresolved"), ("shared.hud.open", "Enter"),
        ("elite_draw.effect.chorus.counter", "old"), ("groups.file.members.0", "bola"),
        ("objectives.1.schedule.0.0.0", "court"), ("objectives.2.schedule.0.1.0", "ring"),
        ("objectives.0.plan.fixture_draw.0.0", 1), ("alternates.routes.0.plan.route_sha256", "old"),
        ("objectives.0.plan.pack_sizes.7", 24), ("objectives.0.plan.fast_active_s", 1),
        ("shared.guard.max_replacements", 49), ("shared.setup.next_wave_at", 2),
        ("elite_draw.excluded_packs", [1, 8]), ("admission.preferred_faced", [100, 300]),
        ("admission.live_allowlist", ["normal"]), ("elite_draw.live_allowlist", ["chorus"]),
        ("shared.setup.ordinary_test_boss", False), ("objectives.0.plan.planned_primaries", 400),
        ("objectives.0.schedule.3", data["objectives"][0]["schedule"][3]*2),
        ("objectives.0.plan.resolved_sha256", "mixed"), ("alternates.routes.2.variant", "stress"),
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
                 exchanges=[[0, 1, 1, 1, 1], [5, 8, 10, 4, 320]])
    require(observations(data, trial)["active_ms"] == 4, "trial import")
    full = [[0, p, g, s, 1] for p, g, s in product(range(1, 9), range(1, 11), range(1, 5))]
    require(observations(data, trial | dict(exchanges=full))["distinct_exchanges"] == 320, "contact cap")
    for bad in [dict(exchanges=trial["exchanges"]*2), dict(exchanges=full+[[0, 1, 1, 1, 2]]),
                dict(active_ms=[[0, 4], [3, 5]]),
                dict(exchanges=[[5, 8, 10, 5, 321]]), dict(exchanges=[[2, 1, 1, 1, 1]]),
                dict(footage=""), dict(resolved_sha256="old"), dict(elapsed_ms=True)]:
        reject(observations, data, trial | bad)


def links(data):
    count = 0
    for name in ("DENSITY", "OBJECTIVES", "README", "STATUS", "DECISIONS", "OVERVIEW", "ENGINE_CONTRACT"):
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
    for r in routes(data):
        plan = r["plan"]
        minimum, spared, units = EXPECTED[r["id"], r["variant"]]
        require(any(line.startswith(f'| {r["title"]} | ') and line.endswith(f"| {minimum} | {spared} | {units} |")
                    for line in doc.splitlines()), "stale route summary")
        role = {"purge": "bola", "hunt": "escort", "twisted_chronicle": "soldier"}[r["id"]]
        counts = [sum(m["role"] == role or m["actor"] == data["actors"].get(role)
                      for g in pack["groups"] for m in g["members"]) for pack in resolve(data, r)]
        pairs = " | ".join(f"{a} / {b}" for a, b in zip(counts[::2], counts[1::2], strict=True))
        require(any(line.startswith(f'| {r["title"]} · ') and line.endswith(f"| {pairs} |")
                    for line in doc.splitlines()), "stale chapter comparison")
        require(f'| {r["title"]} | `{plan["route_sha256"]}` | `{plan["resolved_sha256"]}` |' in doc,
                f'unreviewed revision for {r["title"]}')
    for text in [hud["open"], hud["clear"], hud["notice"], hud["pack"].format(pack=8, total=8, chapter="Final approach"),
                 hud["prior"].format(pack=1, group=1, role="Courier"), hud["queued"].format(queued=1),
                 hud["guard"].format(count=1, replaced=0), rules["sweep"]["hud"].format(down=20, goal=320),
                 rules["pursuit"]["hud"].format(leader=1, leaders=72, courier=2, couriers=184),
                 rules["pact"]["hud"].format(pack=2, soldier=3, raider=3, side=6, broken=0, pacts=7)]:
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
    can_issue = REFERENCE["can_issue"]
    for live, queued, gap, fps, free in product(range(22), (0, 1, 20, 21), (1999, 2000), (0, 14, 15), (95, 96)):
        expected = can_issue(live, queued, free=free, gap_ms=gap, fps=fps)
        require((gate(spec, 40, live, queued, free, gap, fps) == "go") == expected, "gate mismatch")
    for route, packs in zip(routes(data), layouts, strict=True):
        plan = route["plan"]
        options = choices(data, packs)
        for seed, mode in ((-1, "effect"), (2**32, "effect"), (True, "effect"), (17, "unknown")):
            reject(draw, data, plan["route_sha256"], options, seed, mode)
        for seed in range(128):
            a, b = [draw(data, plan["route_sha256"], options, seed, mode) for mode in ("formation", "effect")]
            require([m[:2] for m in a] == [m[:2] for m in b] and len({m[0] for m in a}) == 6, "draw drift")
            require(Counter((p+1)//2 for p, _, _ in a) == {1: 1, 2: 1, 3: 2, 4: 2}
                    and a[0][0] == 2 and a[-1][0] == 8, "wrong chapter allocation")
            for selection in (a, b):
                require(sorted(Counter(m[2] for m in selection).values()) == [3, 3], "unbalanced pair")
        formation = draw(data, plan["route_sha256"], options, 17, "formation")
        check_full(data, route, resolve(data, route, formation, "formation"))
        check_full(data, route, packs)
        print(route["title"], "minimum deaths", plan["minimum_target_deaths"],
              "max withdrawals", plan["max_withdrawals"], plan["route_sha256"], plan["resolved_sha256"])
    purge, hunt, twisted = layouts[:3]
    check_overlap(data, purge, hunt)
    cases = check_pacts(data, (twisted, layouts[-1]))
    check_guard(data, hunt, twisted)
    check_boundaries(data, hunt)
    check_endings(data, hunt, twisted)
    check_marked_overlap(data, hunt, twisted)
    trace = matched(data, hunt, twisted)
    negatives(data)
    if args.trace:
        print(json.dumps(trace, indent=2))
    if args.observations:
        print(json.dumps(observations(data, load(args.observations))))
    print(f"PASS: 6 held routes, 128 seeds per mode, 60 full replays, {cases} pact cases, "
          f"8 matched cases, {links(data)} local links.")
    print("Offline only. Active time and contacts unknown. No live approvals.")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, TypeError, KeyError, IndexError, AttributeError, OSError) as exc:
        raise SystemExit(f"Invalid input or failed check: {exc}") from exc
