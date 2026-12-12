"""Historical counterfactuals only. Atlas supply study v1. Synthetic counterexamples only. No schema or live approvals."""

import json
import subprocess
from collections import Counter
from copy import deepcopy
from dataclasses import dataclass, field, replace
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
PINS = {
    "objectives": "4c5abd722d171acf8f209a5d62d51f08eee897b0",
    "tiers": "a249d5ce7d1e8aaf6b775e04354ae6a02f2a4228",
    "rewards": "13412a4b4cc27a1c23d850ae9b33a55dbe8f9623",
    "tilesets": "db193044f794e2545f852768b34a4a1ce6d94cf2",
}
DUEL = "MiddleBoss_Sizlek_DualDagger_50801"
CAP = 3


def read(name):
    path = f"design/data/{name}.json"
    if name in PINS:
        return json.loads(subprocess.check_output(["git", "show", f"{PINS[name]}:{path}"], cwd=ROOT))
    return json.loads((ROOT / path).read_bytes())


@dataclass(frozen=True)
class Card:
    content: str
    site: str
    tier: int
    parents: tuple
    family: str
    needs_leave: bool
    variant: str
    kind: str = "ordinary"
    eligible: bool = True
    revision: str = "hypothetical"


def inputs():
    atlas, sites, obj, tiers, rewards = map(read, ("atlas", "tilesets", "objectives", "tiers", "rewards"))
    assert not atlas["live_approvals"] and not sites["admission"]["live_allowlist"]
    assert rewards["schema_version"] == 4 and not rewards["live_allowlist"]
    assert rewards["trigger"] == "final_objective_and_required_departures_resolved"
    assert not rewards["elite_bonus"] and not rewards["withdrawal_penalty"] and not rewards["boss_requests"]
    assert atlas["route"]["final_boss_count"] == 0 and tiers["shared"]["boss_count"] == 1
    assert DUEL in {b["name"] for b in read("bosses")["candidates"]}
    terminal = obj["shared"]["terminal"]
    assert obj["schema_version"] == 3 and terminal["kind"] == "ordinary"
    assert terminal["boss_count"] == terminal["boss_requests"] == 0
    assert terminal["clear"] == "last_objective_and_confirmed_departures"
    assert terminal["settlements_per_clear"] == 1 and not obj["elite_draw"]["live_allowlist"]
    schedules = {r["id"] if r["variant"] == "normal" else r["variant"]: r
                 for r in obj["objectives"] + obj["alternates"]["routes"]}
    layouts = {s["id"]: s for s in sites["sites"]}
    offers = {o["site"]: o for o in rewards["ordinary_cards"]}
    cards = []
    for n in atlas["nodes"]:
        trial = layouts[n["site"]]["trial"]
        assert offers[n["site"]] == {k: n[k] for k in ("site", "tier", "objective")} | n["editions"]
        assert (trial["tier"], trial["objective"]) == (n["tier"], n["objective"])
        for route in trial["schedules"]:
            assert route["site_approval"] == "hold" and not any(route["reward_proof"].values())
            variant = route["variant"] if route["variant"] != "normal" else n["objective"]
            assert schedules[variant]["id"] == n["objective"]
            for family in (offers[n["site"]]["material"], offers[n["site"]]["socket"]):
                for content in ("base", "dlc_01"):
                    cards.append(Card(content, n["site"], n["tier"], tuple(n["after_any"]), family,
                                      bool(schedules[variant]["plan"]["max_withdrawals"]), variant))
    assert len(cards) == 56
    for row in tiers["routes"]:
        t = row["active_s"]
        key = row["id"] if row["variant"] == "normal" else row["variant"]
        plan = schedules[key]["plan"]
        count = plan["minimum_target_deaths"]
        assert round((count - 2) * 1.95 * .60, 2) == t["combined_stress"] == plan["combined_stress_s"]
        assert round(t["combined_stress"] * .95, 2) == plan["growth_stress_s"]
        for pace, boss in (("fast", 8), ("typical", 23.3), ("slow", 39.7)):
            assert round(t[pace] - boss, 2) == plan[pace + "_active_s"]
        assert encounters(schedules[key], obj, 17)[1] == plan["fixture_draw"]
        print(key, "boss-free fast/typical/stress/5% faster stress seconds",
              plan["fast_active_s"], plan["typical_active_s"],
              plan["combined_stress_s"], plan["growth_stress_s"])
    return cards, schedules, obj


def destinations(pool, tier, cleared):
    return {c for c in pool if c.kind == "ordinary" and c.eligible and c.tier == tier
            and (tier == 1 or cleared.intersection(c.parents))}


def reach(pool):
    cleared = set()
    for tier in range(1, 6):
        choices = destinations(pool, tier, cleared)
        if not choices:
            return tier - 1
        cleared.update(c.site for c in choices)
    return 5


def outages(cards):
    for content in ("base", "dlc_01"):
        all_cards = {c for c in cards if c.content == content}
        materials = {c for c in all_cards if c.family in ("component", "scale")}
        roots = {"stone_altar"}
        assert reach(set()) == 0 and reach(materials) == 5
        assert not destinations(materials, 2, set())
        assert not destinations(materials, 3, roots)
        assert {c.site for c in destinations(materials, 2, roots)} == {"sunrise", "abyss_0089"}
        names = sorted({c.site for c in materials})
        cases = 0
        for flags in product((False, True), repeat=len(names)):
            held = {s for s, flag in zip(names, flags, strict=True) if flag}
            for component, leave in product((False, True), repeat=2):
                pool = {c for c in materials if c.site not in held and (component or c.family != "component")
                        and (leave or not c.needs_leave)}
                expected = (component and leave and not {"sunrise", "abyss_0089"} <= held)
                assert bool(destinations(pool, 2, roots)) == expected
                if not expected:
                    assert reach(pool) <= 1
                cases += 1
        scales = {c for c in materials if c.family == "scale"}
        no_leave = {c for c in all_cards if not c.needs_leave}
        assert reach(no_leave) == reach(scales) == 1
        for c in destinations(all_cards - materials, 2, roots):
            assert reach(scales | {c}) == 3
            assert reach(scales | {c} | {s for s in all_cards if s.tier == 4 and s.family == "insight"}) == 5
        print(content, cases, "Tier II outage combinations checked. No automatic edition switch.")


def encounters(route, obj, seed):
    """Rebuild #28's six effect groups from the published ordering, independent of its code."""
    def digest(value):
        canonical = json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
        return sha256(canonical.encode()).hexdigest()

    recipes = obj["encounters"] | obj["alternates"]["encounters"]
    names = sum(route["schedule"], [])
    payload = {key: obj[key] for key in ("schema_version", "example_field", "actors", "admission",
                                         "elite_draw", "shared", "rules", "chapters")}
    payload.update({key: route[key] for key in ("id", "variant", "schedule")})
    payload["recipes"] = {name: recipes[name] for name in names}
    revision = digest(payload)
    assert revision == route["plan"]["route_sha256"]
    waves = [recipes[name] for name in names]
    selected = []
    offset = 0
    for chapter, rows in enumerate(route["schedule"], 1):
        legal = []
        for i, name in enumerate(rows, offset + 1):
            if i == offset + 1 or i == len(waves):
                continue
            wave = recipes[name]
            for j, pack in enumerate(wave["packs"], 1):
                if len(pack) != 4 or pack[0] == pack[2] or pack[1] == pack[2] == pack[3]:
                    continue
                if wave["rule"] == "pursuit" and ("dagger" not in pack or not {"axe", "mace"}.intersection(pack)):
                    continue
                legal.append((i, j))
        offset += len(rows)
        options = [group for group in combinations(legal, 1 if chapter <= 2 else 2)
                   if (len(group) == 1 or group[1][0] - group[0][0] >= 2)
                   and sum(waves[i - 1]["rule"] == "pact" for i, _ in group)
                   == int(route["id"] == "twisted_chronicle")]
        assert options
        selected.extend(options[int(digest([revision, seed, "groups", chapter]), 16) % len(options)])
    labels = []
    for pair in range(1, 4):
        first = int(digest([revision, seed, "bag", pair]), 16) % 2
        labels.extend(obj["elite_draw"]["modes"]["effect"][k] for k in (first, 1 - first))
    return waves, [[i, j, label] for (i, j), label in zip(selected, labels, strict=True)]


def objective(route, obj, run, attempt, seed, problem=None):
    """Shortest legal route. Only one pact side dies. Hold the final missing event."""
    waves, marks = encounters(route, obj, seed)
    assert marks == encounters(route, obj, seed)[1] and len({i for i, _, _ in marks}) == 6
    deaths, left, contacts, personal = set(), set(), set(), set()
    for i, wave in enumerate(waves):
        rule = obj["rules"][wave["rule"]]
        roles = {alias: name for name, aliases in rule["roles"].items() for alias in aliases}
        targets, survivors = [], []
        for pack, members in enumerate(wave["packs"]):
            for slot, actor in enumerate(members):
                identity = (run, attempt, i, pack, slot, "bound-primary")
                role = roles[actor]
                required = role == "raider" if rule["match"] == "any" else role in rule["targets"]
                (targets if required else survivors).append(identity)

        def event(actor, reason):
            if actor not in targets or actor in deaths or reason not in ("player", "fall"):
                return
            deaths.add(actor)
            if reason == "player":
                personal.add(actor)

        final = i == len(waves) - 1
        for target in targets:
            if final and target == targets[-1]:
                if problem == "stop_same_update":
                    return None
                event(target, problem if problem in ("disappearance", "withdrawn_target") else "fall")
            else:
                contacts.add(target)
                event(target, "player")
        if not deaths.issuperset(targets):
            return None
        event(targets[-1], "player")  # Late duplicate cannot change attribution.
        if final and problem == "leave_pending" and survivors:
            return None
        left.update(survivors)
        assert deaths.isdisjoint(left)
    plan = route["plan"]
    assert len(deaths) == plan["minimum_target_deaths"]
    assert len(left) == plan["max_withdrawals"]
    assert len(deaths | left) == plan["planned_primaries"]
    return len(deaths), len(left), len(contacts), len(personal)


@dataclass
class Book:
    """Single in-memory timeline. The cap, spare, floor and sixth clear are test switches."""
    safe: bool = True
    six: bool = True
    free: bool = False
    spare: bool = True
    held: Counter = field(default_factory=lambda: Counter({1: 1}))
    recovery: dict = field(default_factory=dict)
    misses: Counter = field(default_factory=Counter)
    seals: set = field(default_factory=set)
    confirmed: Counter = field(default_factory=Counter)
    visits: Counter = field(default_factory=Counter)
    receipts: dict = field(default_factory=dict)
    closed: set = field(default_factory=set)
    active: tuple | None = None
    stopped: bool = False
    costs: int = 0
    excess: int = 0

    def start(self, run, saved, loaded, current, pool, invested=False):
        if self.active or run in self.closed or not (saved == loaded == current) or current not in pool:
            return False
        if not current.eligible:
            return False
        t = current.tier
        if current.kind == "ordinary":
            if current not in destinations(pool, t, self.seals):
                return False
            if not self.free:
                if self.held[t]:
                    self.held[t] -= 1
                elif not self.safe or t not in self.recovery or invested:
                    return False
        elif current.kind != "practice" or invested:
            return False
        self.costs += invested
        self.active = run, 1, current
        return True

    def stop(self, run, attempt):
        if not self.active or self.active[:2] != (run, attempt) or self.stopped:
            return False
        self.stopped = True
        return True

    def retry(self, run, attempt, pool, authorized):
        if not self.stopped or self.active[:2] != (run, attempt) or not authorized:
            return False
        card = self.active[2]
        if card not in pool:
            return False
        self.active = run, attempt + 1, card
        self.stopped = False
        return True

    def finish(self, run, attempt, kind, result, pool, *, draw=99, extra=False, units=1,
               receipt=False, resolved=None):
        if not self.active or self.active[:2] != (run, attempt):
            return False
        card = self.active[2]
        if kind != card.kind or result not in ("clear", "loss", "abort"):
            return False
        if result == "clear" and (self.stopped or resolved != self.active):
            return False
        self.active = None
        self.stopped = False
        self.closed.add(run)
        if kind == "practice":
            return True
        t = card.tier
        if result != "clear":
            if self.safe and not self.free and not self.held[t]:
                self.recovery[t] = card
            return True
        self.seals.add(card.site)
        self.visits[card.site] += 1
        self.receipts[run] = (card.family, units, receipt)
        if receipt:
            self.confirmed[card.family] += units
        if self.free:
            return True
        self.recovery.pop(t, None)
        amount = self.held[t] + 1 + (self.spare and extra)
        self.held[t] = min(amount, CAP)
        self.excess += max(0, amount - CAP)
        if self.held[t + 1] == CAP or not destinations(pool, t + 1, self.seals):
            return True
        if draw < 20 or (self.six and self.misses[t] == 5):
            self.held[t + 1] += 1
            self.misses[t] = 0
        else:
            self.misses[t] += 1
        return True


def trace(book, pool, schedules, obj):
    # Run order, independent item outcome, attributable receipt, spare draw hit.
    cases = [
        ("stonemire", "clear", 1, False, False),
        (DUEL, "loss", 0, False, False),
        ("stonemire", "loss", 0, False, False),
        ("stonemire", "clear", 1, True, False),
        ("stone_altar", "clear", 1, True, False),
        ("stonemire", "clear", 2, True, True),
        (DUEL, "clear", 0, False, False),
        ("stonemire", "clear", 1, True, True),
        ("stonemire", "clear", 1, True, True),
        ("sunrise", "clear", 1, False, False),
    ]
    elapsed = 0
    for n, (site, outcome, units, receipt, extra) in enumerate(cases, 1):
        card, = [c for c in pool if c.site == site]
        prior = deepcopy(book)
        if not book.start(n, card, card, card, pool, invested=n == 3):
            assert book == prior
            return n
        resolved = None
        if card.kind == "ordinary":
            seed = 73 + book.visits[site]  # Stable until a committed clear of the same site.
            route = schedules[card.variant]
            if n == 3:
                lost_marks = encounters(route, obj, seed)[1]
            if n == 4:
                assert encounters(route, obj, seed)[1] == lost_marks
        if card.kind == "ordinary" and outcome == "clear":
            observations = objective(route, obj, n, 1, seed)
            assert observations and 100 <= observations[2] <= 300
            resolved = (n, 1, card)
        elif outcome == "clear":
            assert n == 7 and site == DUEL  # Synthetic bound boss death.
            resolved = (n, 1, card)
        assert book.finish(n, 1, card.kind, outcome, pool, extra=extra, units=units,
                           receipt=receipt, resolved=resolved)
        active_seconds = 90 if site == DUEL else 240 if outcome == "loss" else 295 if n == 5 else 480
        elapsed += active_seconds + 30
        if card.kind == "ordinary" and outcome == "clear" and active_seconds < 300:
            assert card.site in book.seals and n in book.receipts
            pool = pool - {card}  # A quick clear stands. Hold only future starts of this pairing.
        after = deepcopy(book)
        assert not book.finish(n, 1, card.kind, "clear", pool, draw=0, extra=True,
                               receipt=True, resolved=(n, 1, card))
        assert not book.start(n, card, card, card, pool)
        assert book == after
        if site == DUEL:
            prior.closed.add(n)
            assert prior == book
        if n == 4:
            assert book.confirmed["component"] == 1 and book.costs == 1
        if n == 6:
            assert book.confirmed["component"] == 3  # Other recipe inputs assumed.
            assert elapsed == 37 * 60 + 25
        if n == 10:
            assert len(book.receipts) == 7 and book.confirmed == {"component": 5, "scale": 1}
            assert book.seals == {"stone_altar", "stonemire", "sunrise"}
            assert elapsed == 64 * 60 + 55
    return None


def reward_trace(cards, schedules, obj, duel):
    """Replay the ten starts from #32 and branch only the final destination."""
    weights = {r["tier"]: r for r in read("rewards")["weights_pct"] if r["risk"] == "higher"}
    pool = {c for c in cards if c.content == "base" and c.variant in ("hunt", "purge")} | {duel}
    choices = {c.family: c for c in pool if c.tier in (4, 5)}
    book = Book(safe=False, six=False, spare=False, held=Counter({4: 1, 5: 2}),
                seals={"stone_altar", "sunrise", "icemoor", "red_mountain"})
    stock = Counter()
    elapsed = 0
    for n, (family, item, promotion) in enumerate((
        ("destruction", 41, None), ("destruction", None, None), ("destruction", 50, None),
        ("destruction", 74, None), ("component", 59, 65), ("practice", None, None),
        ("component", 8, 12), ("insight", 70, 55), ("insight", 88, 80), ("destruction", 22, None)
    ), 1):
        card = duel if family == "practice" else choices[family]
        if n == 10:
            branch = deepcopy(book)
            assert branch.start(n, duel, duel, duel, pool)
            assert branch.finish(n, 1, "practice", "clear", pool, resolved=branch.active)
            assert branch.held == book.held and branch.receipts == book.receipts
        assert book.start(n, card, card, card, pool, invested=n == 2)
        elapsed += 30
        if item is None:
            elapsed += 180 if family == "practice" else 240
            assert book.finish(n, 1, card.kind, "loss", pool)
        else:
            route = schedules[card.variant]
            assert objective(route, obj, n, 1, 17)
            elapsed += route["plan"]["typical_active_s"]
            a, b, _ = weights[card.tier][card.variant]
            rank = 1 + (item >= a) + (item >= a + b)
            assert book.finish(n, 1, "ordinary", "clear", pool, draw=promotion,
                               resolved=book.active, units=rank if family == "component" else 1, receipt=True)
            if family != "component":
                stock[family, rank] += 1
                for level in (1, 2):
                    if stock[family, level] == 2:
                        stock[family, level] = 0
                        stock[family, level + 1] += 1
        assert book.held == {4: 1, 5: 1 if 2 <= n <= 6 else 2}
        if n == 4:
            assert stock["destruction", 3] == 1
        if n == 7:
            assert book.confirmed["component"] == 3
        if n == 9:
            assert stock["insight", 3] == 1
    assert round(elapsed / 60, 2) == 79.51 and len(book.receipts) == 8
    assert stock["destruction", 1] == 1 and book.costs == 1
    print("Reward comparison: 79.51 min, IV x1, V x2, practice lost at 6, optional re-entry at 10.")


def edges(pool, schedules, obj):
    first, = [c for c in pool if c.site == "stone_altar"]
    second, = [c for c in pool if c.site == "sunrise"]
    for k in ("crossroads", "dispatch", "broken_ranks"):
        route = schedules[k]
        for issue in ("disappearance", "withdrawn_target", "stop_same_update", "leave_pending"):
            if issue == "leave_pending" and k == "crossroads":
                continue
            assert objective(route, obj, 1, 1, 73, issue) is None
        print(k, "deaths, departures, contacts, personal", objective(route, obj, 1, 1, 73))
    for stale in (replace(second, revision="new effect or layout"), replace(second, family="insight"),
                  replace(second, content="dlc_01"), replace(second, eligible=False)):
        for load, enter in ((stale, second), (second, stale)):
            b = Book(held=Counter({2: 1}), seals={first.site})
            original = deepcopy(b)
            assert not b.start(1, second, load, enter, pool | {stale}, invested=True) and b == original
    for held in ({"component"}, {"leave"}, {"component", "leave"}):
        available = {c for c in pool if c.family not in held and not (c.needs_leave and "leave" in held)}
        b = Book(misses=Counter({1: 5}))
        assert b.start(1, first, first, first, pool)
        assert b.finish(1, 1, "ordinary", "clear", available, draw=0, resolved=b.active)
        assert b.misses[1] == 5 and not b.held[2] and b.held[1] == 1
        assert b.start(2, first, first, first, pool)
        assert b.finish(2, 1, "ordinary", "clear", pool, resolved=b.active)
        assert b.held[2] == 1 and b.misses[1] == 0
        before = deepcopy(b)
        assert not b.start(3, second, second, second, available)
        assert b == before and b.held[2] == 1
    b = Book(held=Counter({1: 3, 2: 3}), misses=Counter({1: 5}))
    assert b.start(1, first, first, first, pool)
    assert b.finish(1, 1, "ordinary", "clear", pool, draw=0, extra=True, resolved=b.active)
    assert b.held == {1: 3, 2: 3} and b.excess == 1 and b.misses[1] == 5
    last, = [c for c in pool if c.tier == 5]
    b = Book(held=Counter({5: 3}), seals={c.site for c in pool if 0 < c.tier < 5})
    assert b.start(1, last, last, last, pool)
    assert b.finish(1, 1, "ordinary", "clear", pool, draw=0, extra=True, resolved=b.active)
    assert b.held == {5: 3} and b.excess == 1 and not b.misses
    b = Book()
    assert b.start(1, first, first, first, pool, invested=True)
    b = deepcopy(b)  # Compare an unchanged in-memory snapshot. No crash recovery implied.
    assert not b.start(1, first, first, first, pool)
    assert not b.retry(1, 1, pool, True) and b.stop(1, 1)
    assert not b.finish(1, 1, "ordinary", "clear", pool, resolved=b.active)
    assert not b.retry(1, 1, pool, False) and not b.retry(1, 1, pool - {first}, True)
    assert b.retry(1, 1, pool, True) and b.costs == 1 and b.held[1] == 0 and not b.recovery
    assert not b.finish(1, 1, "ordinary", "clear", pool, resolved=(1, 1, first))
    assert not b.finish(1, 2, "practice", "clear", pool, resolved=b.active)
    assert not b.finish(1, 2, "ordinary", "clear", pool)
    assert not b.finish(1, 2, "ordinary", "clear", pool, resolved=(1, 1, first))
    assert b.finish(1, 2, "ordinary", "abort", pool, draw=0, extra=True, receipt=True)
    for n in range(2, 12):
        assert not b.start(n, first, first, first, pool, invested=True)
        assert b.start(n, first, first, first, pool)
        assert b.finish(n, 1, "ordinary", "loss", pool, extra=True, draw=0)
    assert not any(b.held.values()) and not b.seals and not b.receipts and not b.misses and b.costs == 1
    assert b.start(12, first, first, first, pool)
    assert b.stop(12, 1) and b.retry(12, 1, pool, True)
    assert b.finish(12, 2, "ordinary", "clear", pool, draw=20, resolved=b.active)
    assert b.held[1] == 1 and not b.held[2] and b.misses[1] == 1
    assert not b.start(13, second, second, second, pool)  # Unlocked but never funded.
    assert b.start(13, first, first, first, pool)
    assert b.finish(13, 1, "ordinary", "clear", pool, draw=19, resolved=b.active)
    assert b.held == {1: 1, 2: 1} and not b.misses[1] and len(b.receipts) == 2
    assert b.start(14, second, second, second, pool)
    assert b.finish(14, 1, "ordinary", "loss", pool)
    assert not b.start(15, second, second, second, {first})
    assert b.start(15, second, second, second, pool) and b.held[2] == 0


def check():
    print("Historical counterfactuals only. No free paid-tier entry or protected recovery today.")
    cards, schedules, obj = inputs()
    outages(cards)
    # Held material hypotheses only. Practice has its own admission and no map payment.
    pool = {c for c in cards if c.content == "base" and c.family in ("component", "scale")
            and c.variant in ("dispatch", "crossroads", "broken_ranks")}
    duel = Card("base", DUEL, 0, (), "", False, "", "practice")
    pool.add(duel)
    reward_trace(cards, schedules, obj, duel)
    edges(pool, schedules, obj)
    main = Book()
    assert trace(main, pool, schedules, obj) is None
    assert main.held == {1: 3, 2: 1} and main.misses == {1: 0, 2: 1} and main.excess == 1
    assert trace(Book(free=True, held=Counter()), pool, schedules, obj) is None
    assert trace(Book(safe=False, spare=False), pool, schedules, obj) == 4
    assert trace(Book(safe=False), pool, schedules, obj) == 4
    assert trace(Book(safe=False, spare=False, held=Counter({1: 3})), pool, schedules, obj) is None
    assert trace(Book(six=False), pool, schedules, obj) == 10
    print("Shared ten starts, retries, invalidation, receipts, holds and caps passed. No live routes.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O to enable verification")
    check()
