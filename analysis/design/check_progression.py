"""Starpath design trials. Standard library, checkout data and optional local observations only."""
import argparse
from collections import Counter, defaultdict
from copy import deepcopy
from dataclasses import dataclass, field
from itertools import chain, combinations, permutations, product
import json
from math import ceil, isclose, isfinite
from pathlib import Path
import sys
from tempfile import TemporaryDirectory


# The documented isolated (-I) invocation excludes the script directory.
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from progression_objectives import check, compare_tiers, objectives, predicates, tier_contract


def load(path):
    def unique(pairs):
        result = dict(pairs)
        check(len(result) == len(pairs), f"duplicate key in {path}")
        return result

    def invalid(value):
        raise ValueError(f"invalid number {value} in {path}")

    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique, parse_constant=invalid)


DESIGN = HERE.parents[1] / "design"
DATA = load(DESIGN / "data/progression.json")
C = DATA["combat"]
E = DATA["economy"]
J = DATA["journey"]
TABLES = []

# Only the comparison uses quarter-unit precision. A and B retain whole-unit ledgers.
AWARDS = {"A": {25: 1, 75: 1}, "B": {50: 1, 75: 1}, "C": {25: 1, 50: 1, 75: 2, 100: 4}}
SCALE = {"A": 1, "B": 1, "C": 4}


def table(header, rows):
    lines = [header, ["---"] * len(header), *rows]
    check(all(len(row) == len(header) for row in lines), header)
    TABLES.append("\n".join("| " + " | ".join(map(str, row)) + " |" for row in lines))


def points(seals):
    return sum(seals >= n for n in DATA["points_after_seals"])


def legal(picks, budget):
    paths = DATA["paths"].values()
    allowed = set(chain(*paths)) | DATA["links"].keys()
    selected = set()
    for pick in picks:
        node, _, choice = pick.partition(".")
        if node in selected or node not in allowed:
            return False
        if choice not in DATA["masteries"].get(node, [""]):
            return False
        selected.add(node)
    if len(selected) > budget or sum(path[-1] in selected for path in paths) > 1:
        return False
    for path in paths:
        if any(b in selected and a not in selected for a, b in zip(path, path[1:])):
            return False
    return all(link not in selected or set(needs) <= selected
               for link, needs in DATA["links"].items())


def contacts(events):
    # A direct action can report several contacts for one primary. Echoes never re-enter.
    return {(action, target) for action, target, kind in events if kind == "direct"}


def volley(build, targets, hits, *, guarded=False, evade=False, base=None, only=None):
    """Expected damage. One stationary primary, same distinct targets on each timed action."""
    rate = 1 + (C["cadence"] if "cadence" in build else 0)
    extra = C["precision"] if "precision" in build else 0
    chance = (C["crit_base"] if base is None else base) + extra
    stack = int(evade and "memory.evade" in build)
    total = 0
    for i in range(1, hits + 1):
        in_window = guarded and i * C["action_s"] / rate <= C["window_s"]
        first = i == 1 and in_window
        stack += 2 if first and "discipline" in build else 1
        fourth = stack >= 4 and "fourth" in build
        if fourth:
            stack = 0
        power = C["base_hit"]
        if "pair" in build and targets == 1:
            power *= 1 - C["isolated_loss"]
        if "vigil" in build:
            power *= 1 + (C["reply_bonus"] if in_window else -C["outside_loss"])
        elif first and "reply" in build:
            power *= 1 + C["reply_bonus"]
        echo = C["echo"] if targets >= (2 if "pair" in build else 3) and "echo" in build else 0
        linked = C["resonance"] if echo and "resonance" in build else echo
        for target in range(targets):
            if only is not None and target != only:
                continue
            primary_fourth = fourth and target == 0
            hit = power * (1 + C["fourth_bonus"] * primary_fourth)
            crit, multiplier = chance, C["crit_multiplier"]
            if "certainty" in build:
                crit = int(primary_fourth)
                multiplier += min(C["conversion_limit"], extra * C["conversion"])
            total += hit * ((1 - crit) * (1 + echo) + crit * multiplier * (1 + linked))
    return total


def hunt():
    """Synthetic Hunt group. Compare two inputs per build up to the same leader's fall."""
    rows = []
    for name, build in DATA["builds"].items():
        row = [name]
        for targets in (1, 4):
            for guard in (False, True):
                hits = next(n for n in range(1, 9) if
                            volley(build, targets, n, guarded=guard, only=0) >= 400)
                wing = volley(build, targets, hits, guarded=guard, only=1)
                check(wing < 700 and volley(build, targets, hits - 1, guarded=guard,
                                             only=1) < 430, "unchanged group to last action")
                seconds = hits * C["action_s"] / (1 + C["cadence"] * ("cadence" in build))
                row.append(f"{hits} / {seconds:.2f} / {'leaves' if wing < 430 else 'dies'}")
        rows.append(row)
    table(["Build", "Leader only", "After guard", "All four", "After guard on four"], rows)

    # Confirmed sources for the same group. A fall need not have made contact.
    def resolve(events):
        dead = dict(events)
        kills = sum(source == "player" for source in dead.values())
        left = int("leader" in dead and "escort" not in dead)
        required = len(set(dead) & {"leader", "first courier", "second courier"})
        return required, kills, left

    batch = [("leader", "fall"), ("first courier", "player"), ("second courier", "player")]
    for order in permutations(batch):
        check(resolve(order * 2) == (3, 2, 1), "fall and replay")
        check(resolve([*order, ("escort", "player")]) == (3, 3, 0), "same frame")
    check(resolve(batch[1:]) == (2, 2, 0), "missing leader")


def compare_builds():
    check(DATA["skills_tabs"] == ["Kliff", "Damiane", "Oongka", "Constellation"], "native row")
    check(DATA["builds"] == {
        "Crowd": ["cadence", "echo", "spread.stagger", "pair", "precision", "economy"],
        "Focus": ["precision", "fourth", "memory.evade", "certainty", "economy", "reply"],
        "Guard": ["economy", "reply", "poise.stamina", "vigil", "precision", "fourth"],
        "Hybrid": ["cadence", "echo", "spread.stamina", "precision", "fourth", "resonance"],
    }, "v2 comparison builds")
    check(DATA["points_after_seals"] == [1, 2, 3, 5, 7, 10], "point schedule")
    nodes = list(chain(*DATA["paths"].values())) + list(DATA["links"])
    check(len(set(nodes)) == len(nodes) == 14 and points(0) == 0 and points(100) == 6, "board")
    check(not any(legal(p, 10) for p in [
        ["fourth"], ["resonance"], ["precision", "fourth", "memory"],
        ["precision", "fourth", "memory.carry", "memory.evade"],
        DATA["builds"]["Crowd"] + ["fourth", "memory.evade", "certainty"]]), "invalid build")
    rows = []
    for name, build in DATA["builds"].items():
        check(legal(build, 6) and not legal(build, 5), name)
        rate = 1 + C["cadence"] * ("cadence" in build)
        actions = int(C["opening_s"] * rate / C["action_s"])
        values = [volley(build, 3, 1), volley(build, 2, 1), volley(build, 1, 4),
                  volley(build, 1, 4, guarded=True), volley(build, 1, actions, evade=True)]
        rows.append([name, *[f"{v:.2f}" for v in values], actions])
    table(["Build", "Three", "Pair", "Leader", "Guarded", "Evade", "Hits"], rows)
    focus = DATA["builds"]["Focus"]
    flex = focus[:3]
    fixed = volley(focus, 1, 4)
    low, high = (volley(flex, 1, 4, base=p) for p in (0.25, 0.45))
    cross = (fixed / (4 * C["base_hit"] + C["base_hit"] * C["fourth_bonus"]) - 1)
    cross /= C["crit_multiplier"] - 1
    check((round(low), round(high), round(fixed), round(cross * 100, 2)) ==
          (506, 550, 524, 38.18), "crossover")
    check(all(isclose(volley(flex, 1, n) - volley(focus, 1, n), 15 * n)
              for n in (1, 2, 3)), "switch penalty")
    bridge = ["economy", "reply", "precision", "fourth", "memory.evade", "discipline"]
    check(legal(bridge, 6) and volley(bridge, 1, 3, guarded=True) >
          volley(bridge[:-1], 1, 3, guarded=True), "guard link")
    events = [(1, n, "direct") for n in (1, 1, 2, 3)] + [(1, 4, "echo")]
    check(len(contacts(events * 2)) == 3, "direct attribution")
    check(3 * C["action_s"] - C["counter_saving_s"] <= C["opening_s"] < 3 * C["action_s"],
          "counter opening")

    # Exhaust all full allocations, including mastery alternatives and both bridges.
    choices = []
    for subset in combinations(nodes, 6):
        options = [[node + "." + choice for choice in DATA["masteries"][node]]
                   if node in DATA["masteries"] else [node] for node in subset]
        choices.extend(picks for picks in product(*options) if legal(picks, 6))
    check(len(choices) == 53, "six-point combinations")
    for targets, hits, guard, maximum in [(3, 1, False, 468.75), (1, 4, True, 708.4)]:
        best = max(volley(picks, targets, hits, guarded=guard) for picks in choices)
        check(isclose(best, maximum), "six-point ceiling")
    check(isclose(volley(focus, 1, 3, evade=True), 424), "counter reaches fourth")
    check(isclose(100 * (1 - C["guard_saving"]), 92), "guard cost")


def useful_choices():
    # Fresh character, ten successful ordinary I trials, one preview at each return.
    stock = 0
    first = None
    switches = [
        ["cadence"], ["precision", "fourth"], ["economy", "reply", "poise.stamina"],
        ["cadence", "echo", "spread.stagger"], ["precision", "fourth", "memory.evade", "certainty"],
        ["economy", "reply", "poise.stagger", "vigil"],
        ["cadence", "echo", "precision", "fourth", "resonance"],
        ["economy", "reply", "precision", "fourth", "discipline"],
        ["cadence", "echo", "spread.stamina", "pair", "precision"], DATA["builds"]["Hybrid"]]
    check(len(set(map(tuple, switches))) == 10, "distinct loadouts")
    for seal, picks in enumerate(switches, 1):
        stock += E["combat_credit"] + E["seal_by_tier"][0]
        elapsed = seal * (E["seal_min"] + E["setup_min"])
        check(legal(picks, points(seal)), "return preview")
        if seal == 1 and stock >= E["option_cost"]:
            first = elapsed
            stock -= E["option_cost"]
    check((first, elapsed, points(10), stock) == (8.5, 85.0, 6, 56), "option and free respec")


def density():
    """Defaults of the density harness. Eligibility alone cannot predict encounter time."""
    def gate(earlier, wave, room, gap_ms, fps):
        alive = sum(earlier)
        if room < 2 * wave + 16:
            return "cut"
        if gap_ms < 2000:
            return "gap"
        if alive > 2:
            return "alive"
        return "fps" if alive and 0 < fps < 15 else "go"

    for volume, sizes in [(238, [24] * 9 + [22]), (260, [24] * 10 + [20]), (300, [24] * 12 + [12])]:
        packs = [(i % 6, min(24, volume - 24 * i)) for i in range(ceil(volume / 24))]
        check([n for _, n in packs] == sizes and packs[6] == packs[0], "rotation")
        check(max(n + 2 for _, n in packs) == 26, "peak primary bound")
        for _, n in packs:
            room = 2 * n + 16
            for earlier, capacity, gap, fps, want in [
                    ([2, 1], room - 1, 0, 1, "cut"), ([1, 1], room, 1999, 15, "gap"),
                    ([1, 2], room, 2000, 15, "alive"), ([1, 1], room, 2000, 1, "fps"),
                    ([1, 1], room, 2000, 0, "go"), ([2], room, 2000, 15, "go"),
                    ([0], room, 2000, 14, "go")]:
                check(gate(earlier, n, capacity, gap, fps) == want, want)
    check(DATA["targets"] == {"active_s": 300, "engaged": [100, 300]} and
          DATA["measured_active_s"] is DATA["measured_engaged"] is None, "unmeasured")


def measure(sample):
    """Footage-coded non-overlapping active intervals and distinct primary identities."""
    check(type(sample["schema_version"]) is int and sample["schema_version"] == 1
          and sample["source"] == "footage" and isinstance(sample["runs"], list), "footage only")
    runs = set()
    totals = defaultdict(Counter)
    for row in sample["runs"]:
        run = row["run"]
        check(isinstance(run, str) and run and run not in runs, "duplicate or invalid run")
        runs.add(run)
        result, arm = row["result"], row["arm"]
        check(result in ("seal", "fail", "abandon") and isinstance(arm, str) and arm, run)
        elapsed = row["elapsed_s"]
        check(type(elapsed) in (int, float) and isfinite(elapsed) and elapsed > 0, "elapsed")
        active = end = 0
        check(isinstance(row["active_intervals_s"], list), "interval list")
        for start, stop in row["active_intervals_s"]:
            check(all(type(v) in (int, float) for v in (start, stop))
                  and end <= start < stop <= elapsed, "overlap or bad time")
            active += stop - start
            end = stop
        ids = row["engaged_primary_ids"]
        check(isinstance(ids, list) and all(isinstance(i, str) and i for i in ids), "footage IDs")
        earned, bonus, fee, loot = (row[k] for k in ("earned", "seal_bonus", "fee", "pickups"))
        scale = row.get("marks_per_unit", 1)
        check(type(scale) is int and scale in (1, 4), "accounting scale")
        check(all(type(v) is int and v >= 0 for v in (earned, bonus, fee, loot))
              and (result == "seal" or bonus == 0), "receipt")
        totals[arm, result].update(runs=1, seconds=elapsed, active=active, engaged=len(set(ids)),
                                   net=(earned + bonus - fee) / scale, pickups=loot)
    check(runs, "empty footage sample")
    return totals


def observation_tests():
    row = dict(run="synthetic", arm="test", result="fail", elapsed_s=60, earned=1, seal_bonus=0,
               fee=0, pickups=2, engaged_primary_ids=["a", "a", "b"], active_intervals_s=[[0, 5], [6, 9]])
    example = dict(schema_version=1, source="footage", runs=[row])
    stats = measure(example)["test", "fail"]
    check((stats["engaged"], stats["active"], stats["net"], stats["pickups"]) == (2, 8, 1, 2),
          "import arithmetic")
    marked = row | dict(marks_per_unit=4, earned=2, fee=16)
    check(measure(example | dict(runs=[marked]))["test", "fail"]["net"] == -3.5, "trial C scale")
    for bad in [dict(source="hud"), dict(runs=[row, row]), dict(runs=[row | dict(seal_bonus=1)]),
                dict(runs=[row | dict(marks_per_unit=True)]),
                dict(runs=[row | dict(active_intervals_s=[[0, 5], [4, 6]])])]:
        rejects(measure, example | bad)


def rejects(test, value):
    try:
        test(value)
    except ValueError:
        return
    raise ValueError(f"accepted invalid {test.__name__} input")


@dataclass
class Run:
    """One synthetic ordinary run. Use a new instance for each independent branch."""
    funds: int = 10
    stock: int = 1
    tier: int = 3
    cost: int = 4
    seal_value: int = 6
    key: tuple = ("ordinary", "sample", 1)
    build: str = "Counter"
    state: str = "preview"
    aid: int = E["aid"]
    paid: int = 0
    # Frozen equal-weight objective predicates. A token is (pack, group) within this run.
    units: tuple = tuple(product(range(2), range(4)))
    arm: str = "B"
    resolved: set = field(default_factory=set)
    pending: set = field(default_factory=set)
    credits: set = field(default_factory=set)
    revived: set = field(default_factory=set)
    bonus: int = 0
    requests: int = 0
    receipt: str = "none"

    @property
    def earned(self):
        return sum(AWARDS[self.arm][pct] for pct in self.credits)

    @property
    def balance(self):
        return self.funds - self.paid + self.earned + self.bonus

    @classmethod
    def experiment(cls, arm, units):
        scale = SCALE[arm]
        return cls(arm=arm, units=tuple(units), funds=10*scale, cost=4*scale, seal_value=6*scale)

    def admit(self, preview, current, eligible=True):
        charge = int(self.tier > 1)
        if (self.state != "preview" or not eligible or preview != current or
                self.funds < self.cost or self.stock < charge or
                not self.units or len(set(self.units)) != len(self.units) or
                self.arm not in AWARDS):
            return False
        self.stock -= charge
        self.paid = self.cost
        self.state = "active"
        return True

    def evidence(self, key, token, proof):
        if self.key != key or token not in self.units or token in self.resolved:
            return
        if self.state != "active" and token not in self.pending:
            return
        if proof == "pending":
            self.pending.add(token)
        elif proof == "confirmed":
            self.pending.discard(token)
            self.resolved.add(token)
            self.credits.update(pct for pct in AWARDS[self.arm]
                                if 100 * len(self.resolved) >= pct * len(self.units))

    def fall(self, identity, safe=True):
        if self.state != "active" or identity in self.revived:
            return
        if not self.aid:
            self.finish("fail")
        elif not safe:
            self.state = "technical_hold"
        else:
            self.aid -= 1
            self.revived.add(identity)

    def finish(self, result, departed=False):
        if self.state != "active":
            return
        if result == "seal" and (len(self.resolved) != len(self.units) or not departed):
            return
        self.state = result
        if result == "seal":
            self.bonus = self.seal_value
            self.requests += 1
            self.receipt = "pending"

    def simultaneous(self, events, policy, departed, safe=True):
        """Arbitrate one complete update before dispatch, independent of callback order."""
        check(policy in ("aid_first", "seal_first"), policy)
        if self.state != "active":
            return
        if departed is None:
            self.state = "technical_hold"
            return
        for kind, token in events:
            if kind == "proof":
                self.evidence(self.key, token, "confirmed")
        fall = next((token for kind, token in events if kind == "fall"), None)
        if fall is not None and self.aid and policy == "seal_first":
            self.finish("seal", departed)
        if fall is not None:
            self.fall(fall, safe)
        self.finish("seal", departed)

    def reconcile(self, key, result):
        if key == self.key and self.receipt == "pending" and result in {"exact", "refused"}:
            self.receipt = result


def replay():
    plan = ("revision", "cost", "build", "layout", "seed", "offer", "aid", "gear", "units", "arm")
    run = Run()
    for k in range(len(plan)):
        changed = plan[:k] + ("stale",) + plan[k + 1:]
        check(not run.admit(plan, changed) and run == Run(), plan[k])
    for blocked in [Run(stock=0), Run(funds=3), Run(units=()), Run(units=(1, 1)), Run(arm="unknown")]:
        check(not blocked.admit(plan, plan) and blocked.paid == 0, "invalid opening")
    check(not run.admit(plan, plan, False) and run == Run(), "held")
    check(run.admit(plan, plan) and not run.admit(plan, plan), "one opening")
    check((run.balance, run.stock, run.paid) == (6, 0, 4), "cost")
    for arm, increments in AWARDS.items():
        # Confirm only the frozen pre-stop evidence. No new work can earn after exit.
        for stop in ("fail", "abandon"):
            delayed = Run.experiment(arm, run.units)
            check(delayed.admit(plan, plan), "pending comparison")
            for token in delayed.units[:-1]:
                delayed.evidence(delayed.key, token, "confirmed")
            delayed.evidence(delayed.key, delayed.units[-1], "pending")
            delayed.finish(stop)
            for _ in range(2):
                delayed.evidence(delayed.key, delayed.units[-1], "confirmed")
            check(delayed.balance == 8*SCALE[arm] and not delayed.bonus and not delayed.requests,
                  "pre-stop confirmation only")
        for size in range(1, 9):
            for count in range(size + 1):
                trial = Run.experiment(arm, run.units[:size])
                trial.tier, trial.cost, trial.stock = 1, 0, 0
                check(trial.admit(plan, plan), "free I")
                # Complete later groups while an earlier pack still has an unresolved group.
                order = trial.units[1::2] + trial.units[::2]
                for token in order[:count]:
                    trial.evidence(trial.key, token, "withdrawal")
                    check(token not in trial.resolved, "withdrawal paid")
                    trial.evidence(trial.key, token, "confirmed")
                    trial.evidence(trial.key, token, "confirmed")
                trial.finish("abandon")
                snapshot = deepcopy(trial)
                for token in order:
                    trial.evidence(trial.key, token, "confirmed")
                expected = sum(n for pct, n in increments.items() if count >= ceil(pct * size / 100))
                check(trial == snapshot and trial.balance == 10*SCALE[arm] + expected and not trial.requests,
                      "boundary, rounding and replay")
    for proof in ("withdrawal", "missing", "cleanup", "companion", "body"):
        run.evidence(run.key, run.units[0], proof)
    run.evidence(("ordinary", "old", 1), run.units[0], "confirmed")
    run.evidence(run.key, (9, 9), "confirmed")
    check(not run.resolved, "foreign evidence")
    for token in run.units[:5]:
        run.evidence(run.key, token, "confirmed")
    pending = run.units[5]
    run.evidence(run.key, pending, "pending")
    check(run.balance == 7 and run.pending == {pending}, "one confirmed")
    for stop in ("fail", "abandon"):
        late = deepcopy(run)
        late.finish(stop)
        late.evidence(late.key, pending, "confirmed")
        late.evidence(late.key, pending, "confirmed")
        late.evidence(late.key, run.units[-1], "confirmed")
        check(late.balance == 8 and len(late.resolved) == 6 and not late.requests, "delayed proof")
    for token in run.units[5:-1]:
        run.evidence(run.key, token, "confirmed")
    check(run.balance == 8 and not run.pending, "two credits")

    for policy, departed, complete in product(("aid_first", "seal_first"), [False, True], [False, True]):
        final = run.units[-1] if complete else run.units[0]
        for order in permutations([("proof", final), ("fall", "a")]):
            trial = deepcopy(run)
            trial.simultaneous(order, policy, departed)
            snapshot = deepcopy(trial)
            trial.simultaneous(order, policy, departed)
            win = complete and departed
            check(trial == snapshot and trial.aid == int(win and policy == "seal_first")
                  and trial.requests == int(win) and trial.state == ("seal" if win else "active")
                  and trial.balance == (14 if win else 8), "same update")
            for earlier in ("fail", "abandon", "technical_hold"):
                stopped = deepcopy(run)
                stopped.finish(earlier)
                stopped.simultaneous(order, policy, departed)
                check(stopped.state == earlier and stopped.aid == 1 and not stopped.requests, "stop")
            unknown = deepcopy(run)
            unknown.simultaneous(order, policy, None)
            check(unknown.state == "technical_hold" and unknown.aid == 1 and unknown.balance == 8
                  and not unknown.requests, "unknown departure evidence")
            if not win:
                held = deepcopy(run)
                held.simultaneous(order, policy, departed, safe=False)
                check(held.state == "technical_hold" and held.aid == 1 and held.balance == 8, "unsafe")

    before = deepcopy(run)
    run.fall("a")
    run.fall("a")
    run.evidence(run.key, pending, "confirmed")
    before.aid -= 1
    before.revived.add("a")
    check(before == run and run.balance == 8, "same run")
    for result in ("fail", "abandon", "seal"):
        trial = deepcopy(run)
        if result == "fail":
            trial.fall("b")
        else:
            trial.evidence(trial.key, trial.units[-1], "confirmed")
            trial.finish(result, departed=True)
        restored = deepcopy(trial)
        restored.finish("seal", departed=True)
        restored.fall("c")
        restored.evidence(restored.key, pending, "confirmed")
        win = result == "seal"
        check(restored == trial and trial.state == result and trial.stock == 0 and
              trial.balance == (14 if win else 8) and trial.requests == int(win), result)
        if win:
            trial.reconcile(("boss", "sample", 1), "exact")
            trial.reconcile(trial.key, "partial")
            check(trial.receipt == "pending", "wrong proof")
            for receipt in ("refused", "exact"):
                copy = deepcopy(trial)
                copy.reconcile(copy.key, receipt)
                copy.reconcile(copy.key, "exact")
                check(copy.receipt == receipt and copy.balance == 14 and copy.requests == 1, receipt)


class OrdinaryTrial:
    """Replay bound v4 evidence for a fixed run. Admission timing is tested separately."""

    def __init__(self, packs, arm):
        self.goals, self.roles = predicates(packs)
        self.run = Run.experiment(arm, self.goals)
        check(self.run.admit(arm, arm), "trial opening")
        self.bound, self.dead, self.gone, self.leaving = set(), set(), set(), set()
        self.recovering = None
        self.children = self.requests = False
        self.used = set()

    def bind_pack(self, p):
        check(self.run.state == "active" and self.recovering is None and
              len(self.bound - self.dead - self.gone) <= 2, "overlap admission")
        self.bound.update(k for k in self.roles if k[0] == p)

    def trigger(self, key):
        if self.run.state != "active" or self.recovering or key not in self.bound - self.dead - self.gone - self.leaving:
            return False
        group = key[:2]
        if group in self.used:
            return False
        self.used.add(group)
        return True

    def frame(self, deaths=(), departed=(), stops=(), fall=False, children=None, requests=None):
        # Only true, attributable deaths and confirmations of earlier leaves enter here.
        run = self.run
        if run.state != "active":
            return
        signals = set(stops)
        if fall and not run.aid:
            signals.add("aid_exhausted")
        for stop in ("abort", "aid_exhausted", "timeout", "boundary_failure", "interruption"):
            if stop in signals:
                run.finish(stop)
                return
        if fall:
            self.recovering = "final"
        if children is not None:
            self.children = children
        if requests is not None:
            self.requests = requests
        self.dead.update(self.bound.intersection(deaths) - self.gone)
        self.gone.update(self.leaving.intersection(departed) - self.dead)
        for token, alternatives in self.goals.items():
            if any(required <= self.dead for required in alternatives):
                run.evidence(run.key, token, "confirmed")
        leaders = {k[:2] for k in self.dead if self.roles[k] == "leader"}
        live = self.bound - self.dead - self.gone
        self.leaving = {k for k in live if (self.roles[k] == "escort" and k[:2] in leaders)
                        or (self.roles[k] in ("soldier", "raider") and (k[0], "pact") in run.resolved)}
        if (len(self.bound) == len(self.roles) and not live and not self.recovering
                and not self.children and not self.requests):
            run.finish("seal", departed=True)

    def recover(self, safe):
        if not self.recovering or self.run.state != "active":
            return
        if not safe:
            self.frame(stops=["interruption"])
            return
        self.run.fall(self.recovering)
        self.recovering = None
        self.frame()


def overlap(layouts):
    # Keep a Rush leader live while its pack's escort and all but one other slot die.
    packs = layouts["hunt", "normal"]
    check(packs[5]["groups"][1]["mark"] == "fleet_script"
          and packs[5]["groups"][1]["members"][2]["role"] == "escort", "matched Hunt")
    trial = OrdinaryTrial(packs, "C")
    for p in range(1, 7):
        trial.bind_pack(p)
        carry = {k for k in trial.bound if k[:3] in ((6, 2, 1), (6, 2, 2))}
        trial.frame(trial.bound - carry)
    lead, courier = sorted(carry)
    check(trial.trigger(lead) and not trial.trigger(courier), "one trigger per original group")
    trial.bind_pack(7)
    check(len(trial.bound - trial.dead) == 26, "two earlier primaries")
    wrong = (*lead[:3], lead[3]+1)
    trial.frame((trial.bound - carry) | {wrong}, fall=True)
    trial.recover(True)
    check(not trial.trigger(lead) and (6, 2) not in trial.run.resolved
          and (7, 2) in trial.run.resolved and trial.run.aid == 0, "ownership across recovery")
    trial.frame([lead, lead, courier])
    check(len(trial.run.resolved) == 42 and trial.run.earned == 2, "out-of-order confirmation")

    packs = layouts["twisted_chronicle", "normal"]
    check(packs[2]["groups"][1]["mark"] == "chorus", "matched pact")
    trial = OrdinaryTrial(packs, "C")
    for p in range(1, 4):
        trial.bind_pack(p)
        if p < 3:
            trial.frame(trial.bound)
    trial.frame([k for k in trial.bound if k[:2] == (3, 2)])
    check((3, "pact") not in trial.run.resolved and not trial.leaving, "split sides")
    trial.frame([k for k in trial.bound if k[:2] == (3, 3)])
    check((3, "pact") in trial.run.resolved and not trial.leaving
          and len(trial.bound - trial.dead) == 16, "simultaneous sides")


def endings(layouts):
    """Probe every actual last pack. No assumed frame duration or player input latency."""
    rows = defaultdict(list)
    titles = {"purge": "Purge", "hunt": "Hunt", "twisted_chronicle": "Twisted Alliance"}
    for (kind, variant), packs in layouts.items():
        for arm, scale in SCALE.items():
            base = OrdinaryTrial(packs, arm)
            for p in range(1, len(packs)+1):
                base.bind_pack(p)
                if p < len(packs):
                    base.frame(base.bound)
            last = base.bound - base.dead
            designated = {k for k in last if base.roles[k] not in ("soldier", "escort")}
            survivors = last - designated
            check(len(survivors) == {"purge": 0, "hunt": 9, "twisted_chronicle": 6}[kind],
                  "final pending cohort")
            clean = deepcopy(base)
            clean.frame(last)
            clean.frame(stops=["abort"])
            check(clean.run.state == "seal" and clean.run.balance == 14*scale
                  and clean.run.requests == 1, "all dead seals in same update")

            # Recovery and unaccounted dependents can separate proof from commitment on any route.
            for gate in ("fall", "children", "requests"):
                held = deepcopy(base)
                held.frame(last, **{gate: True})
                check(held.run.state == "active" and held.run.earned == 2*scale, "pending final gate")
                abort = deepcopy(held)
                abort.frame(stops=["abort"])
                abort.recover(True)
                abort.frame(last)
                check(abort.run.state == "abort" and abort.run.balance == 8*scale
                      and not abort.run.requests and not abort.run.bonus, "retained on exit")
                if gate == "fall":
                    unsafe = deepcopy(held)
                    unsafe.recover(False)
                    check(unsafe.run.state == "interruption" and unsafe.run.balance == 8*scale
                          and unsafe.run.aid == 1, "no safe point")
                    held.recover(True)
                    held.recover(True)
                else:
                    held.frame(fall=True)
                    held.recover(True)
                    check(not held.run.requests and held.run.aid == 0, "recovery cannot clear a pending gate")
                    held.frame(**{gate: False})
                check(held.run.state == "seal" and held.run.aid == 0
                      and held.run.requests == 1 and held.run.balance == 14*scale, "resolved gate")

            for stop in ("abort", "aid_exhausted", "timeout", "boundary_failure", "interruption"):
                stopped = deepcopy(base)
                stopped.frame(last, stops=[stop])
                check(stopped.run.state == stop and stopped.run.balance == base.run.balance
                      and stopped.dead == base.dead and not stopped.run.requests, "stop before progress")
            spent = deepcopy(base)
            spent.run.aid = 0
            spent.frame(last, fall=True, stops=["timeout"])
            check(spent.run.state == "aid_exhausted" and spent.dead == base.dead, "exhausted tie")
            spent = deepcopy(base)
            spent.frame(last, fall=True, stops=["timeout", "abort"])
            check(spent.run.state == "abort" and spent.run.aid == 1, "abort priority")

            waiting = deepcopy(base)
            waiting.frame(designated)
            check(waiting.leaving == survivors and waiting.run.earned == 2*scale
                  and (waiting.run.state == "active") == bool(survivors), "departure gap")
            if survivors:
                one = {min(survivors)}
                waiting.frame(departed=survivors-one)
                check(waiting.leaving == one and not waiting.run.bonus, "partial leave")
                for stop in ("abort", "timeout"):
                    stopped = deepcopy(waiting)
                    stopped.frame(departed=one, stops=[stop])
                    stopped.frame(departed=one)
                    check(stopped.run.state == stop and stopped.run.balance == 8*scale
                          and not stopped.run.requests, "stop before last departure")
                recovering = deepcopy(waiting)
                recovering.frame(departed=one, fall=True)
                check(not recovering.leaving and recovering.run.state == "active", "fall plus final departure")
                recovering.frame(stops=["abort"])
                recovering.recover(True)
                check(recovering.run.balance == 8*scale and not recovering.run.requests, "abort during recovery")
                waiting.frame(one, departed=one, fall=True)
                check(one <= waiting.dead and waiting.run.state == "active", "true death before leave")
                waiting.recover(True)
                check(waiting.run.state == "seal" and waiting.run.balance == 14*scale, "single seal")
        print(kind, variant, "final survivors pending in selective trial:", len(survivors))
        n = len(base.goals)
        title = titles[kind] if variant == "normal" else variant.replace("_", " ").title()
        groups = sum(len(pack["groups"]) for pack in packs)
        thresholds = " / ".join(str((n*pct + 99)//100) for pct in AWARDS["C"])
        rows[kind].append([title, f"{len(packs)-1} × 24 + {len(last)}", groups, n, thresholds, len(survivors)])
    table(["v4 route", "Pack sizes", "Role groups", "N", "Confirmations for C",
           "Survivors pending in final selective trial"], list(chain.from_iterable(rows.values())))



def effect(profile, gear, run_key):
    # Derive from the latest unmodified state. Re-evaluation replaces the contribution.
    current, witness, installed, eligible, key, picks = profile
    if not installed or current != witness or key != run_key or not eligible:
        return gear
    return gear * (1 + C["cadence"] * ("cadence" in picks))


def restoration():
    profile = (7, 7, True, True, "run7", DATA["builds"]["Crowd"])
    check(effect(profile, 100, "run7") == 104, "entry")
    swapped = effect(profile, 120, "run7")
    check(swapped == effect(profile, 120, "run7") and isclose(swapped, 124.8), "revive and swap")
    check(effect(profile, 120, "MainField") == 120, "exit")
    for i, value in enumerate([6, None, False, False, "another-run"]):
        disabled = profile[:i] + (value,) + profile[i + 1:]
        check(effect(disabled, 120, "run7") == 120, "stale, removed, unsupported or wrong run")
    check(effect(profile, 120, "run8") == 120, "no reactivation on reinstall")


def journey(index):
    option = J["options"][index]
    start = J["initial"]
    funds = start["funds"] - E["option_cost"]
    tickets = dict(zip([2, 3], start["tickets_II_III"]))
    seals, boss = start["prior_seals"], start["boss_access"]
    minutes = 0
    loot = Counter()
    pickups = 0
    rows = []
    for n, (a, b, result, promote, invested, extra) in enumerate(J["starts"], 1):
        site = (a, b)[index]
        tier, family = J["sites"][site]
        cost, enhanced = E["enhanced_fee_bonus"][0]
        if invested not in ("both", option):
            cost = 0
        bonus = enhanced if cost else E["seal_by_tier"][tier - 1]
        run = Run(funds=funds, stock=tickets.get(tier, 0), tier=tier, cost=cost,
                  seal_value=bonus, key=("ordinary", option, n), build=option)
        plan = (site, family, option, points(seals), cost)
        check(run.admit(plan, plan), (n, "no stock"))
        if tier > 1:
            tickets[tier] = run.stock
        check(run.balance == funds - cost >= 0, "debit")
        pickups += J["pickup_units_per_start"]
        confirmed = run.units if result == "seal" else run.units[:len(run.units) // 2]
        for token in confirmed:
            run.evidence(run.key, token, "confirmed")
        earned = run.earned
        if extra:
            run.fall("a")
            check(run.balance == funds - cost + earned and run.build == option, "revival")
        if result == "fail":
            run.fall("b")
        else:
            run.finish(result, departed=True)
        check(run.state == result and result in ("seal", "fail", "abandon"), n)
        award = "-"
        if result == "seal":
            seals += 1
            run.reconcile(run.key, "exact")
            loot[family] += 1
            award = family[0].upper() + str(loot[family])
            if tier > 1:
                tickets[tier] += 1
            if promote:
                tickets[tier + 1] += 1
        check(not promote or (tier < 3 and result == "seal"), "promotion")
        check(run.balance == funds - cost + earned + (bonus if result == "seal" else 0)
              and run.requests == int(result == "seal"), n)
        duration = {"seal": E["enhanced_min"] if cost else E["seal_min"],
                  "fail": E["loss_min"], "abandon": E["abandon_min"]}[result]
        minutes += E["setup_min"] + duration + extra
        funds = run.balance
        rows.append([n, site, result + ("*" if extra else ""), cost, earned, run.bonus,
                     funds, f"{tickets[2]}/{tickets[3]}", pickups, award, points(seals), minutes])
        if n == J["detour_after"]:
            boss -= 1
            minutes += E["setup_min"] + J["boss_min"]
            rows.append(["B", "practice", ("clear", "loss")[index], 0, 0, 0, funds,
                         f"{tickets[2]}/{tickets[3]}", pickups, "-", points(seals), minutes])
    check(len(rows) == 11 and boss == 0 and seals == 11 and max(loot.values()) >= 2, option)
    check(tickets == {2: 1, 3: 1} and pickups == 10 and sum(loot.values()) == 8, option)
    table(["Start", "Site", "Result", "Invest", "Earn", "Seal", "Funds", "II/III",
           "Loot", "Stack", "Points", "Min"], rows)


def promotion_steps(tier, misses, chance, fourth):
    """One eligible lower start. A failed II spends its last ticket, both counters survive."""
    p = E["lower_success"]
    win = E["setup_min"] + E["seal_min"]
    loss = E["setup_min"] + E["loss_min"]
    yield 1 - p, 1, misses, loss, E["failure_credit"]
    index = tier - 1
    payout = E["combat_credit"] + E["seal_by_tier"][index]
    up = 1 if fourth and misses[index] == 3 else chance
    for promoted, prob in ((True, up), (False, 1 - up)):
        if prob:
            after = list(misses)
            after[index] = 0 if promoted or not fourth else misses[index] + 1
            yield p * prob, tier + int(promoted), tuple(after), win, payout


def recovery(chance, start, fourth=False):
    """One replacement cycle. Track elapsed half-minutes, source-tier counters and probability."""
    pending = {(start, (0, 0), 0): 1.0}
    finished = defaultdict(float)
    minutes = income = 0
    for attempt in range(1, 2001):
        following = defaultdict(float)
        for (tier, misses, tick), mass in pending.items():
            for p, dest, after, cost, gain in promotion_steps(tier, misses, chance, fourth):
                check(2 * cost == int(2 * cost), "half-minute steps")
                prob = mass * p
                end = tick + int(2 * cost)
                minutes += prob * cost
                income += prob * gain
                if dest == 3:
                    finished[end] += prob
                else:
                    following[dest, after, end] += prob
        pending = following
        residual = sum(pending.values())
        if attempt == 10:
            miss = residual
        if attempt >= 10 and residual < 1e-13:
            break
    check(residual < 1e-13 and isclose(sum(finished.values()), 1)
          and isclose(sum(t / 2 * m for t, m in finished.items()), minutes), "recovery")
    cdf = 0
    for tick, mass in sorted(finished.items()):
        cdf += mass
        if cdf >= 0.9:
            return minutes, income, tick / 2, miss
    raise ValueError("no replacement")


def cycle(delay, income, fee=0, bonus=6, q=None, win=None):
    enhanced = fee > 0
    if q is None:
        q = E["enhanced_success" if enhanced else "success"]
    if win is None:
        win = E["enhanced_min" if enhanced else "seal_min"]
    minutes = E["setup_min"] + q * win + (1 - q) * (E["loss_min"] + delay)
    net = q * (E["combat_credit"] + bonus) + (1 - q) * (E["failure_credit"] + income) - fee
    return net / minutes, minutes, net


def economics():
    check(E["enhanced_fee_bonus"] == [[4, 12], [4, 15], [2, 12]] and
          E["guarantee_trial"] == {"promotion": 0.4, "eligible_success": 4}, "economy arms")
    check(E["promotion"] == [0.2, 0.4] and E["failure_credit"] == 1 and
          E["combat_credit"] == 2 and E["seal_by_tier"] == [4, 5, 6], "payout controls")
    check(isclose(cycle(0, 0, 4, 15, 2 / 3)[0], cycle(0, 0, 2, 12, 2 / 3)[0]),
          "fee versus upside crossover")
    # A loss, a non-promoting I win and a promoting I win all preserve the three II misses.
    for source in (1, 2):
        loss, win = promotion_steps(source, (3, 3), 0.4, True)
        check(loss[1:3] == (1, (3, 3)) and win[1] == source + 1 and
              win[2] == ((0, 3) if source == 1 else (3, 0)), "fourth success")
    check(list(promotion_steps(1, (1, 3), 0.4, True))[-1][2] == (2, 3), "separate misses")

    rows, quits = [], []
    arms = [(p, False) for p in E["promotion"]] + [(E["guarantee_trial"]["promotion"], True)]
    for chance, fourth in arms:
        for start in (1, 2):
            delay, income, tail, miss = recovery(chance, start, fourth)
            basic = cycle(delay, income)
            exit_rates = [(income + units) / (delay + E["setup_min"] + elapsed)
                          for elapsed, units in ((2, 1), (4, 1), (6, 2))]
            check(max(exit_rates) < basic[0], "deliberate III exits")
            quits.append([f"{chance:.0%}" + (" fourth" if fourth else ""), "I" * start,
                          *[f"{v:.3f}" for v in exit_rates]])
            offers = [cycle(delay, income, *pair) for pair in E["enhanced_fee_bonus"]]
            rates = [r for r, _, _ in [basic, *offers]]
            _, cost, net = offers[1]
            # Equivalent foregone value per attempt and extra minutes per successful attempt.
            margin = net - rates[0] * cost
            limit = E["enhanced_min"] + margin / (rates[0] * E["enhanced_success"])
            check(isclose(cycle(delay, income, 4, 15, win=limit)[0], rates[0]), "break-even")
            check(rates[1] < rates[0] < rates[3] < rates[2], "offer ranking")
            rows.append([f"{chance:.0%}" + (" fourth" if fourth else ""), "I" * start,
                         f"{delay:.2f}", tail, f"{miss:.2%}", f"{income:.2f}",
                         *[f"{r:.3f}" for r in rates], f"{margin:.2f}", f"{limit:.2f}"])
            if chance == 0.4 and not fourth and start == 1:
                check(rows[-1][6:10] == ["0.876", "0.830", "0.985", "0.952"], "III rates")
                for q, win in [(0.70, 9), (0.85, 12)]:
                    rate = cycle(delay, income, 4, 15, q, win)[0]
                    check(rate < rates[0], "adverse III")
                    print(f"4/15 from I, {q:.0%} wins at {win} minutes: {rate:.3f}/min")
            if start == 2 and not fourth:
                print(f"{chance:.0%} first and tenth III success from II reserve (minutes)",
                      [(round(t / q, 2), round(10 * t / q, 2)) for (_, t, _), q in
                       zip([basic, offers[0]], (E["success"], E["enhanced_success"]))])
    table(["Promote", "From", "Mean min", "P90", "Miss 10", "Earned", "Basic", "4/12",
           "4/15", "2/12", "Margin", "Win limit"], rows)
    check([r[2:4] for r in rows[:5]] == [["115.00", 230.5], ["70.00", 171.0], ["51.25", 94.0],
                                        ["28.75", 64.0], ["43.90", 72.5]], "recovery comparison")

    table(["III basic exit", "From", "25%", "50%", "75%"], quits)
    attempts = []
    for fee, bonus in [[0, E["seal_by_tier"][2]], *E["enhanced_fee_bonus"]]:
        win = E["setup_min"] + (E["enhanced_min"] if fee else E["seal_min"])
        loss = E["setup_min"] + E["loss_min"]
        values = [(E["combat_credit"] + bonus - fee) / win, (E["failure_credit"] - fee) / loss,
                  1 / win, 1 / loss]
        attempts.append([f"{fee}/{bonus}", *[f"{v:.3f}" for v in values]])
    table(["III fee/bonus", "Win net/min", "Loss net/min", "Win pickups/min", "Loss pickups/min"],
          attempts)


def offer_costs(arm, setup, win, loss, failed):
    """Independent mean check for the raw 40% replacement from I. Payouts are integer marks."""
    scale = SCALE[arm]
    q = E["lower_success"]
    n2 = 1 / (q * 0.4)
    n1 = (1 + (1-q)*n2) * n2
    duration = (n1 + n2) * (setup + q*win + (1-q)*loss)
    income = sum(n * (q * scale * (2 + bonus) + (1-q) * failed)
                 for n, bonus in zip((n1, n2), E["seal_by_tier"][:2], strict=True))
    if arm == "A" and setup == E["setup_min"] and win == E["seal_min"]:
        delay, gain, _, _ = recovery(0.4, 1)
        check(isclose(duration, delay) and isclose(income, gain), "replacement cross-check")
    rows = []
    for fee, bonus in [[0, E["seal_by_tier"][2]], *E["enhanced_fee_bonus"]]:
        success = E["enhanced_success" if fee else "success"]
        price, award = fee * scale, bonus * scale
        on_loss = failed - price
        on_win = 2*scale + award - price
        win_time = win * E["enhanced_min"] / E["seal_min"] if fee else win
        minutes = setup + success*win_time + (1-success)*(loss + duration)
        net = (success*on_win + (1-success)*(on_loss + income)) / scale
        rows.append((net/minutes, net, minutes))
    basic = rows[0][0]
    margin = rows[2][1] - rows[2][2]*basic
    return [income / scale, *(r[0] for r in rows), margin]


def early_exits():
    check(E["credit_thresholds_pct"] == [list(AWARDS["A"]), list(AWARDS["B"])], "control arms")
    rows, offers = [], []
    # Independent wall budgets. Never infer action speed from resolution percent.
    for name, setup, win, loss, t25, t50, t75 in [
            ("Control", 0.5, 8, 4, 2, 4, 6), ("Fast", 0.5, 4, 2, 1, 2, 3),
            ("Cheap reset", 0.1, 8, 4, 0.4, 1, 2.5), ("Slow return", 2, 8, 4, 2, 4, 6)]:
        q = E["lower_success"]
        total = setup + q*win + (1-q)*loss
        loot = [1/(t + setup) for t in (t25, t50, t75)]
        for arm, scale in SCALE.items():
            trial = Run.experiment(arm, range(4))
            check(trial.admit(arm, arm), "comparison")
            earned = []
            for token in trial.units:
                trial.evidence(trial.key, token, "confirmed")
                earned.append(trial.earned)
            check(earned[-1] == E["combat_credit"]*scale and all(type(n) is int for n in earned),
                  "integer credit ceiling")
            failed = earned[1]
            full = earned[-1] + scale * E["seal_by_tier"][0]
            rate = (q*full + (1-q)*failed) / (scale*total)
            exits = [n * per_min / scale for n, per_min in zip(earned[:3], loot, strict=True)]
            limit = earned[-1] / (scale*rate) - setup
            check((max(exits) > rate) == (name == "Cheap reset" and arm != "C"), "reset incentive")
            if arm == "C" and name == "Cheap reset":
                # Nine seals and a half-unit failure in 77 total minutes.
                check(earned == [1, 2, 4, 8] and isclose(rate, 54.5/77)
                      and isclose(limit, 154/54.5 - 0.1) and 2/2.825 > rate > 2/2.827,
                      "C crossover")
            rates = [full/(scale*(win+setup)), failed/(scale*(loss+setup)), rate, *exits, limit, 1/total]
            rows.append([name, arm, *[f"{v:.3f}" for v in rates], " / ".join(f"{v:.3f}" for v in loot)])
            costs = offer_costs(arm, setup, win, loss, failed)
            if arm == "A":
                control = costs
            if arm == "B":
                check(costs == control, "equal half-way payment")
            else:
                offers.append([name, "A/B" if arm == "A" else arm, *[f"{v:.3f}" for v in costs]])
    table(["Free I", "Trial", "Seal", "Fail", "Play", "25%", "50%", "75%", "100% tie min",
           "Play loot", "Exit loot"], rows)
    table(["III from I", "Trial", "Recovered", "Basic", "4/12", "4/15", "2/12", "4/15 margin"], offers)


def present(path):
    try:
        path.lstat()
    except FileNotFoundError:
        return False
    return True


def tier_trials(doc, plans, root):
    evidence = load(HERE / "fixtures/pr46/tiers_v3.json")
    expected = tier_contract(doc, plans, evidence)
    tier_path, mod_path = root / "tiers.json", root / "modifiers.json"
    actual = present(tier_path)
    check(actual == present(mod_path), "incomplete tier v3 pair")
    if actual:
        tiers, pool = load(tier_path), load(mod_path)
        print("Tiers: checkout tiers.json and modifiers.json")
    else:
        tiers, pool = expected, evidence["modifiers"]
        print("Tiers: FIXTURE pr46/tiers_v3.json with v4 route projections")
    cards = compare_tiers(tiers, pool, expected, evidence)
    check(all(t > 3 or risk == "standard" for t, _, risk, _, _ in cards), "synthetic fees must stay separate")
    print("42 held tier, band, risk and route combinations. No higher layout at I-III.")
    for path, bad in [
            ("0.schema_version", 2), ("1.schema_version", 2), ("0.shared.objective_schema_version", 3),
            ("0.shared.setup.next_wave_at", 3), ("0.shared.terminal.boss_requests", 1),
            ("0.shared.contacts.actual_active_s", 300), ("0.shared.live_allowlist", ["go"]),
            ("0.routes.0.variant", "crossroads"), ("0.routes.1.resolved_sha256", "old"),
            ("0.routes.3.route_sha256", "old"), ("0.routes.2.pack_sizes.12", 24),
            ("0.tiers.0.entry_tickets", 1), ("1.risk.higher_if_any.radius_at_most_m", 14),
            ("1.selection.on_stale", "go"), ("1.modifiers.0.values_by_tier.1.0", 13)]:
        pair = deepcopy([tiers, pool])
        node = pair
        *parts, last = [int(k) if k.isdigit() else k for k in path.split(".")]
        for part in parts:
            node = node[part]
        node[last] = bad
        rejects(lambda value: compare_tiers(*value, expected, evidence), pair)


def compare_drafts(old, root):
    """Read only owned comparison fields. No historical schedule can drive the proposal."""
    req = "hold_for_live_verification"
    versions = {"rewards": (4, req), "tilesets": (2, "pending_playtest"), "atlas": (3, "pending_playtest")}
    files = {key: root / (key + ".json") for key in versions}
    actual = {key: load(path) for key, path in files.items() if present(path)}
    for key, doc in actual.items():
        check(type(doc["schema_version"]) is int and (doc["schema_version"], doc["status"]) == versions[key],
              f"unsupported {key} draft, review its contract")
        check(doc.get("live_approvals", []) == doc.get("live_allowlist", []) == [], f"live {key} input")
    terminal = old["ordinary_terminal"]
    routes = {(k, variant) for k, variant, _, _ in old["objective_totals"]}
    if "rewards" in actual:
        doc = actual["rewards"]
        check(doc["live_allowlist"] == [] and doc["trigger"] == terminal and doc["scope"] == "ordinary"
              and doc["settlement_identity"] == ["kind", "run"] and doc["elite_bonus"] is False
              and doc["withdrawal_penalty"] is False and doc["invalid_offer"] == old["stale_modifier"]
              and all(type(doc[k]) is int for k in ("boss_requests", "requests_per_run", "requests_per_encounter"))
              and doc["boss_requests"] == doc["requests_per_encounter"] == 0
              and doc["requests_per_run"] == 1, "ordinary reward")
        cards = doc["ordinary_cards"]
        check(len(cards) == len(old["sites"]) and {c["site"]: [c["tier"], c["objective"],
              c["material"], c["socket"]] for c in cards} == old["sites"], "cards")
    if "tilesets" in actual:
        doc = actual["tilesets"]
        check(doc["admission"]["live_allowlist"] == [] and
              sorted(s["id"] for s in doc["sites"]) == sorted(old["sites"]), "site list")
        for site in doc["sites"]:
            trial = site["trial"]
            check([trial["tier"], trial["objective"]] == old["sites"][site["id"]][:2]
                  and sorted(s["variant"] for s in trial["schedules"]) ==
                  sorted(v for k, v in routes if k == trial["objective"])
                  and all(s["site_approval"] == "hold" and s["reward_proof"] == {"material": None, "socket": None}
                          for s in trial["schedules"]), "site holds")
    if "atlas" in actual:
        doc = actual["atlas"]
        gate, route = doc["admission"], doc["route"]
        check(doc["live_approvals"] == [] and route["terminal"] == terminal
              and type(route["final_boss_count"]) is int and route["final_boss_count"] == 0
              and route["kind"] == "ordinary" and route["settlement_identity"] == ["kind", "run"]
              and route["objective_schema_version"] == 3 and route["reward_schema_version"] == 4
              and gate["debit"] == "valid_new_opening_once" and gate["revival"] == "same_run_near_encounter"
              and gate["investment"] == "separate_optional" and gate["boss_stock"] == "independent"
              and gate["new_run_cost_by_tier"] == old["access_cost"] and gate["last_ticket_loss"] ==
              "earn_from_below" and gate["ticket_yield"] is gate["aid_limit"] is None, "admission")
        nodes = doc["nodes"]
        check(len(nodes) == len(old["sites"]) and {n["site"]: [n["tier"], n["objective"],
              n["editions"]["material"], n["editions"]["socket"]] for n in nodes} == old["sites"], "nodes")
        check(all(sorted(n["variants"]) == sorted(v for k, v in routes if k == n["objective"])
                  for n in nodes), "variants")
    for mode, names in (("checkout", actual), ("fixture", versions.keys() - actual.keys())):
        if names:
            print(f"Historical comparison only, {mode} mode: {', '.join(sorted(names))}")
    print("No cross-version card, timing or launch approval.")


def historical():
    old = load(HERE / "fixtures/pr46/historical.json")
    check(old["schema_version"] == 1 and old["scope"] == "historical_comparison_only"
          and old["tier_boss_count"] == 1 and old["boss_grant"] == "committed_boss_clear"
          and old["ordinary_terminal"] == "last_objective_and_confirmed_departures"
          and old["access_cost"] == [0, 1, 1, 1, 1] and old["stale_modifier"] == "withhold_chronicle",
          "legacy controls")
    totals = old["objective_totals"]
    check(len(totals) == len({(k, v) for k, v, _, _ in totals}) == 6 and
          sum(r for _, _, r, _ in totals) == 1496 and sum(s for _, _, _, s in totals) == 202,
          "comparison totals")
    check(len(old["sites"]) == 7 and all([old["sites"][site][i] for i in (0, 3)] == pair
          for site, pair in J["sites"].items()), "journey examples")
    free = old["old_free_i"]
    q = free["success"]
    basic = (free["early_credit"] + q * free["bonus"]) / (q * free["win_min"] + (1-q) * free["loss_min"])
    check(f"{basic:.3f}" == "0.691" and free["early_credit"] / free["exit_min"] == 2, "old free I")
    units = sum(a * b for a, b in zip(old["fusion"]["weights_pct"], (1, 2, 4), strict=True)) / 100
    check(isclose(3 * units, 4.77) and isclose(3 * old["fusion"]["seconds"] / 60, 23.805), "three rewards")
    check(isclose(2 * (0.95 - 0.85) * units, 0.318) and isclose(10 * units - 4, 11.9), "duplicates")
    compare_drafts(old, DESIGN / "data")
    # Malformed or incompatible files must never silently switch back to fixture mode.
    with TemporaryDirectory() as folder:
        path = Path(folder)
        for name, contents in [
                ("atlas", "{"), ("rewards", '{"schema_version":3,"status":"hold_for_live_verification"}'),
                ("tilesets", '{"schema_version":1,"schema_version":2}'), ("rewards", '{"rate":NaN}')]:
            file = path / (name + ".json")
            file.write_text(contents, encoding="utf-8")
            rejects(lambda root: compare_drafts(old, root), path)
            file.unlink()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pins", action="store_true", help="compatibility alias, always check comparison data")
    parser.add_argument("--tables", action="store_true", help="print tables instead of checking the report")
    parser.add_argument("--observations", type=Path, help="local JSON with footage-coded runs")
    args = parser.parse_args()
    check(type(DATA["schema_version"]) is int and DATA["schema_version"] == 2 and DATA["live_allowlist"] == [] and
          not ({"pins", "routes", "active_s"} & DATA.keys())
          and DATA["status"] == "offline_hypotheses_only", "disabled")
    path = DESIGN / "data/objectives.json"
    fixture = not present(path)
    if fixture:
        path = HERE / "fixtures/pr46/objectives_v4.json"
    print("Objectives:", "FIXTURE pr46/objectives_v4.json" if fixture else "checkout objectives.json")
    doc = load(path)
    layouts, plans = objectives(doc, fixture)
    tier_trials(doc, plans, DESIGN / "data")
    historical()
    compare_builds()
    useful_choices()
    hunt()
    density()
    observation_tests()
    replay()
    overlap(layouts)
    endings(layouts)
    restoration()
    journey(0)
    journey(1)
    early_exits()
    economics()
    if args.tables:
        print("\n\n".join(TABLES))
    else:
        report = (DESIGN / "PROGRESSION_TESTS.md").read_text(encoding="utf-8")
        for block in TABLES:
            check(block in report, "outdated table " + block.splitlines()[0])
    if args.observations:
        for label, s in measure(load(args.observations)).items():
            print(label, "n", s["runs"], "mean active seconds", s["active"] / s["runs"],
                  "mean engaged", s["engaged"] / s["runs"], "net/min", s["net"] * 60 / s["seconds"],
                  "pickups/min", s["pickups"] * 60 / s["seconds"],
                  "net/active hour", s["net"] * 3600 / s["active"] if s["active"] else "unknown")
    else:
        print("Measured active time, contacts and rates unknown.")
    print("Offline examples passed. No live approvals.")


if __name__ == "__main__":
    try:
        main()
    except (KeyError, TypeError, OSError, ValueError, IndexError, OverflowError) as exc:
        raise SystemExit(f"Progression check failed: {exc}") from exc
