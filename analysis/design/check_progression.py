"""Starpath design trials. Standard library, checkout data and optional local observations only."""
import argparse
from collections import Counter, defaultdict
from copy import deepcopy
from dataclasses import dataclass, field
from decimal import Decimal, ROUND_HALF_UP
from itertools import chain, combinations, permutations, product
import json
from math import ceil, isclose, isfinite
from pathlib import Path
import sys


# The documented isolated (-I) invocation excludes the script directory.
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from progression_drafts import accepted, compare_drafts, load
from progression_objectives import check, digest, predicates


DESIGN = HERE.parents[1] / "design"
try:
    DATA = load(DESIGN / "data/progression.json")
    C, E, J = DATA["combat"], DATA["economy"], DATA["journey"]
except (KeyError, OSError, TypeError, ValueError) as exc:
    raise SystemExit(f"Progression check failed: {exc}") from exc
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


def density(data):
    """Compare configurable offline defaults. An issuance span cannot measure combat."""
    target = data["atlas"]["pacing_target"]
    shared = data["tiers"]["shared"]
    spec = data["objectives"]["shared"]["setup"]
    check(all(target[k] == spec[k] for k in target.keys() & spec.keys()), "pacing mismatch")
    wave = spec["wave_size"]
    reserve = spec["tracks_per_primary"] * wave + spec["track_reserve"]
    check(reserve == 96 and (wave-1)*spec["interval_ms"] == 5850, "capacity and spacing")

    def gate(earlier, queued, room=96, since_last_ms=2000, fps=15):
        occupied = sum(earlier) + queued
        return (room >= reserve and since_last_ms >= spec["wave_gap_ms"]
                and occupied <= spec["next_wave_at"] and not (occupied and 0 < fps < spec["min_fps"]))

    check(gate([10, 9], 1) and not gate([10, 10], 1) and gate([20], 0)
          and not gate([21], 0) and not gate([19], 1, room=95)
          and not gate([19], 1, since_last_ms=1999), "aggregate gate")
    check(not gate([19], 1, fps=14) and not gate([], 1, fps=14) and gate([], 0, fps=14)
          and gate([20], 0, fps=0), "fps")
    for total, n in ((target["total"], 8), (target["stress_total"], shared["stress_packs"])):
        check(n * wave == total and total in (320, 400), "separate volumes")
        for p in range(1, n):
            check(gate([20], 0, room=spec["track_max"] - 2*wave*p)
                  and wave + spec["next_wave_at"] == 60, "full pack including final")
    check(DATA["targets"] == {"active_s": 300, "engaged": [100, 300]} and
          DATA["measured_active_s"] is DATA["measured_engaged"] is None, "inert v2 reference")
    print("Active design target", data["objectives"]["admission"]["minimum_active_s"],
          "s. Contact ceiling", data["atlas"]["route"]["contact_ceiling"])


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
    many = row | dict(result="seal", engaged_primary_ids=[str(n) for n in range(320)])
    fast = measure(example | dict(runs=[many]))["test", "seal"]
    check(fast["engaged"] == 320 and fast["active"] == 8, "fast win above historical contact range")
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
    aid: int = field(default_factory=lambda: E["aid"])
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


def opening_trials(cards):
    """Exercise the proposed debit on synthetic copies. The actual pool is empty."""
    for key, card in cards.items():
        receipt = {key[0]: digest(card)}
        goals, _ = predicates(card["roster"])
        run = Run(stock=card["cost"], tier=card["tier"], cost=0, units=tuple(goals))
        saved = json.loads(json.dumps(card))
        check(accepted(saved, card, receipt), "load")
        check(not run.admit(saved, saved, eligible=False) and run.stock == card["cost"], "held preview")
        check(accepted(saved, card, receipt) and run.admit(digest(saved), digest(card))
              and run.stock == 0 and not run.admit(saved, saved), "valid test opening")
        run.fall("first")
        run.fall("second")
        check(run.state == "fail" and not run.stock and not run.bonus and not run.requests, "no refund")

    # The Icemoor preview in PROGRESSION.md tests the distinction between pending and spendable.
    offer = cards["icemoor", "normal", "socket", 0]
    check(offer["layout"] == [16, 9] and offer["quote"]["family"] == "destruction"
          and [pct for _, _, pct in offer["quote"]["outcomes"]] == [79, 18, 3], "Icemoor quote")
    goals, _ = predicates(offer["roster"])
    trial = Run(units=tuple(goals))
    check(trial.admit(offer, offer) and trial.balance == 6, "investment")
    for n, unit in enumerate(trial.units, 1):
        if n == 60:
            trial.evidence(trial.key, unit, "pending")
            check(trial.balance == 7 and trial.pending == {unit}, "unconfirmed threshold")
        trial.evidence(trial.key, unit, "confirmed")
        check(trial.balance == 6 + (n >= 40) + (n >= 60), "B receipt")
        if n == 60:
            trial.fall("first")
            check(trial.aid == 0 and trial.balance == 8, "same opening")
    trial.finish("seal", departed=True)
    check(trial.balance == 14 and trial.requests == 1, "Icemoor seal")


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
    for proof in ("withdrawal", "missing", "replacement", "cleanup", "companion", "body"):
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
    """Replay bound v5 evidence for a fixed run. Admission timing is tested separately."""

    def __init__(self, packs, arm):
        self.goals, self.roles = predicates(packs)
        self.run = Run.experiment(arm, self.goals)
        check(self.run.admit(arm, arm), "trial opening")
        self.bound, self.dead, self.gone, self.leaving = set(), set(), set(), set()
        self.recovering = None
        self.queued = set()
        self.children = self.requests = False
        self.used = set()

    def bind_pack(self, p):
        check(self.run.state == "active" and self.recovering is None and
              not self.requests and p == len(self.bound)//40 + 1
              and len(self.bound - self.dead - self.gone) <= 20, "overlap admission")
        self.bound.update(k for k in self.roles if k[0] == p)

    def replace(self, key):
        """After verified removal bind a new generation to the same unresolved obligation."""
        check(key in self.queued and key not in self.dead | self.gone | self.leaving, "replacement")
        fresh = (*key[:3], key[3]+1)
        self.queued.remove(key)
        self.bound.remove(key)
        self.bound.add(fresh)
        self.roles[fresh] = self.roles.pop(key)
        for token, choices in self.goals.items():
            self.goals[token] = tuple(frozenset(fresh if k == key else k for k in goal) for goal in choices)
        return fresh

    def trigger(self, key):
        if (self.run.state != "active" or self.recovering
                or key not in self.bound - self.dead - self.gone - self.leaving - self.queued):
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
        self.dead.update(self.bound.intersection(deaths) - self.gone - self.queued)
        self.gone.update(self.leaving.intersection(departed) - self.dead)
        for token, alternatives in self.goals.items():
            if any(required <= self.dead for required in alternatives):
                run.evidence(run.key, token, "confirmed")
        leaders = {k[:2] for k in self.dead if self.roles[k] == "leader"}
        live = self.bound - self.dead - self.gone
        self.leaving = {k for k in live if (self.roles[k] == "escort" and k[:2] in leaders)
                        or (self.roles[k] in ("soldier", "raider") and (k[0], "pact") in run.resolved)}
        if (len(self.bound) == len(self.roles) and not live and not self.recovering
                and not self.children and not self.requests and not self.queued):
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


def overlap(layouts, effects):
    packs = layouts["hunt", "normal"]
    group = packs[5]["groups"][1]
    check(group["mark"] == "fleet_script" and
          [m["role"] for m in group["members"]] == ["leader", "courier", "escort", "courier"], "matched Hunt")
    trial = OrdinaryTrial(packs, "C")
    for p in range(1, 7):
        trial.bind_pack(p)
        carry = {k for k in trial.bound if k[:3] in ((6, 2, 1), (6, 2, 2))}
        trial.frame(trial.bound - carry)
    lead, courier = sorted(carry)
    limit = effects[group["mark"]]["range_over_m"]
    check(6 <= limit < 6.1 and trial.trigger(lead) and not trial.trigger(courier), "Rush and one-use effect")
    trial.queued.add(lead)
    trial.frame([lead])  # A late callback cannot turn an unreachable subject into an earning.
    fresh = trial.replace(lead)
    check(not trial.trigger(fresh) and not trial.trigger(lead), "replacement does not refresh technique")
    trial.bind_pack(7)
    check(len(trial.bound - trial.dead) == 42, "two earlier primaries")
    trial.frame({k for k in trial.bound if k[0] == 7} | {lead}, fall=True)
    prior = trial.run.resolved.copy()
    trial.recover(True)
    check(len(prior) == 69 and trial.run.resolved == prior and (6, 2) not in prior and (7, 2) in prior
          and trial.run.aid == 0 and trial.run.earned == 4, "ownership across recovery")
    trial.frame([fresh, fresh, courier])
    check(len(trial.run.resolved) == 70 and trial.run.earned == 4 and not trial.run.bonus,
          "out-of-order confirmation")
    for stop in ("abort", "aid_exhausted"):
        stopped = deepcopy(trial)
        stopped.frame(stops=[stop])
        check(stopped.run.earned == 4 and not stopped.run.bonus and not stopped.run.requests, "retention")

    pact = layouts["twisted_chronicle", "normal"]
    check(pact[2]["groups"][1]["mark"] == "chorus"
          and 4 <= effects["chorus"]["ally_within_m"] < 4.1, "matched Chorus")
    for name in DATA["builds"]:
        hunt = OrdinaryTrial(packs, "C")
        twisted = OrdinaryTrial(pact, "C")
        for sim, last in ((hunt, 6), (twisted, 3)):
            for p in range(1, last+1):
                sim.bind_pack(p)
                if p != last:
                    sim.frame(sim.bound)
        lead, first, escort, second = sorted(k for k in hunt.bound if k[:2] == (6, 2))
        def side(role):
            return sorted(k for k in twisted.bound if k[0] == 3 and twisted.roles[k] == role)

        a, b = side("soldier"), side("raider")
        check(len(a) == len(b) == 4, "matched sides")
        together = deepcopy(twisted)
        before = len(together.run.resolved)
        together.frame(a+b)
        check(len(together.run.resolved) == before+1 and not together.leaving, "one pact across both sides")
        actions, breaks, pending = {
            "Crowd": ([[lead, first, escort, second]], [a[:2]+b[:2], b[2:]], a[2:]),
            "Focus": ([[lead], [first], [second]], [[k] for k in b], a),
            "Guard": ([[first], [lead], [second]], [[k] for k in a], b),
            "Hybrid": ([[first, second, lead]], [b[:3], b[3:]], a),
        }[name]
        for batch in actions:
            hunt.frame(batch)
        for batch in breaks:
            check(not twisted.leaving, "partial pact")
            twisted.frame(batch)
        check(hunt.leaving == (set() if name == "Crowd" else {escort}) and twisted.leaving == set(pending),
              f"matched withdrawals {name}")
        for sim, remaining in ((hunt, 36), (twisted, 32)):
            sim.frame(departed=sim.leaving)
            check(len(sim.bound - sim.dead - sim.gone) == remaining and not sim.run.requests, "local win")


def carried_exits(packs, arm, tail):
    """Admit the last pack with twenty previous departure confirmations still due."""
    sim = OrdinaryTrial(packs, arm)
    selected = sorted(k for k, role in sim.roles.items() if role in ("escort", "soldier") and k[0] < 8)
    earlier = set(selected[:20])
    check(len(earlier) == 20, "earlier withdrawals")
    for p in range(1, 9):
        if p == 8:
            check(sim.leaving == earlier, "final gate")
        sim.bind_pack(p)
        sim.frame([k for k in sim.bound if k[0] == p and sim.roles[k] not in ("escort", "soldier")])
        if p < 8:
            sim.frame(departed=sim.leaving-earlier)
    scale = SCALE[arm]
    check(sim.leaving == earlier | tail and len(sim.leaving) in (29, 26) and sim.run.earned == 2*scale,
          "overlap full proof")
    sim.frame(departed=tail)
    check(sim.leaving == earlier and not sim.run.bonus and not sim.run.requests, "earlier holds")
    stopped = deepcopy(sim)
    stopped.frame(departed=earlier, stops=["abort"])
    check(stopped.run.balance == 8*scale and not stopped.run.bonus and not stopped.run.requests, "late abort")
    sim.frame(departed=earlier)
    sim.frame(departed=earlier)
    check(sim.run.balance == 14*scale and sim.run.requests == 1, "one settlement")


def thresholds(packs, arm):
    """Follow schedule order. Resolve each pack's single pact at its first pact group."""
    goals, _ = predicates(packs)
    run = Run.experiment(arm, goals)
    check(run.admit(arm, arm), "threshold trial")
    deaths, totals = 0, []
    for p, pack in enumerate(packs, 1):
        for g, group in enumerate(pack["groups"], 1):
            token = (p, "pact" if group["rule"] == "pact" else g)
            if token in run.resolved:
                continue
            deaths += len(goals[token][0])
            run.evidence(run.key, token, "confirmed")
            if len(run.resolved) in [ceil(len(goals)*q/100) for q in AWARDS["C"]]:
                totals.append(deaths)
                expected = sum(n for q, n in AWARDS[arm].items() if q <= 25*len(totals))
                check(run.earned == expected and not run.bonus, "earned before seal")
        if p == 1:
            check(len(run.resolved) == 10 and not run.earned, "no first pack income")
    check(run.earned == 2*SCALE[arm] and len(totals) == 4, "equal ceiling")
    return " / ".join(map(str, totals))


def endings(layouts):
    """Probe every actual last pack. No assumed frame duration or player input latency."""
    rows = defaultdict(list)
    titles = {"purge": "Purge", "hunt": "Hunt", "twisted_chronicle": "Twisted Alliance"}
    for (kind, variant), packs in layouts.items():
        for arm, scale in SCALE.items():
            deaths = thresholds(packs, arm)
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
                carried_exits(packs, arm, survivors)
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
        counts = " / ".join(str((n*pct + 99)//100) for pct in AWARDS["C"])
        rows[kind].append([title, f"{len(packs)} × {len(last)}", groups, n, counts, deaths,
                           len(survivors), len(survivors)+20 if survivors else 0])
    table(["v5 route", "Pack sizes", "Role groups", "N", "Confirmations for C", "Selective deaths",
           "Final only", "With carry"], list(chain.from_iterable(rows.values())))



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


def journey(index, cards):
    option = J["options"][index]
    start = J["initial"]
    funds = start["funds"] - E["option_cost"]
    tickets = dict(zip([2, 3], start["tickets_II_III"]))
    seals, boss = start["prior_seals"], start["boss_access"]
    minutes = 0
    loot = Counter()
    pickups = 0
    rows = []
    marks = funds * SCALE["C"]
    for n, (a, b, result, promote, invested, extra) in enumerate(J["starts"], 1):
        site = (a, b)[index]
        tier, family = J["sites"][site]
        card = cards[site, "normal", "socket", 0]
        check((card["tier"], card["quote"]["family"]) == (tier, family)
              and card["quote"]["risk"] == "standard", "journey selection")
        goals, _ = predicates(card["roster"])
        cost, enhanced = E["enhanced_fee_bonus"][0]
        if invested not in ("both", option):
            cost = 0
        bonus = enhanced if cost else E["seal_by_tier"][tier - 1]
        run = Run(funds=funds, stock=tickets.get(tier, 0), tier=tier, cost=cost,
                  seal_value=bonus, key=("ordinary", option, n), build=option, units=tuple(goals))
        plan = (digest(card), option, points(seals), cost)
        check(run.admit(plan, plan), (n, "no stock"))
        if tier > 1:
            tickets[tier] = run.stock
        check(run.balance == funds - cost >= 0, "debit")
        pickups += J["pickup_units_per_start"]
        confirmed = run.units if result == "seal" else run.units[:ceil(len(run.units) / 2)]
        comparison = Run(arm="C", funds=marks, tier=tier, stock=run.stock + card["cost"],
                         cost=cost*4, seal_value=bonus*4, units=run.units, key=run.key, build=option)
        check(comparison.admit(plan, plan), "C opening")
        for token in confirmed:
            run.evidence(run.key, token, "confirmed")
            comparison.evidence(comparison.key, token, "confirmed")
        earned = run.earned
        if extra:
            run.fall("a")
            comparison.fall("a")
            check(run.balance == funds - cost + earned and run.build == option, "revival")
        if result == "fail":
            run.fall("b")
            comparison.fall("b")
        else:
            run.finish(result, departed=True)
            comparison.finish(result, departed=True)
        check(run.state == result and result in ("seal", "fail", "abandon"), n)
        marks = comparison.balance
        check(comparison.state == result and comparison.bonus == 4*run.bonus
              and comparison.stock == run.stock and comparison.earned == (8 if result == "seal" else 2),
              "C retained income")
        award = "-"
        if result == "seal":
            seals += 1
            run.reconcile(run.key, "exact")
            _, quantity, chance = card["quote"]["outcomes"][0]
            check(quantity == 1 and chance > 0, "illustrative regular socket draw")
            loot[family] += quantity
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
        rows.append([n, site, result + ("*" if extra else ""), f"{len(confirmed)}/{len(goals)}",
                     cost, earned, run.bonus, funds, f"{marks/4:g}", f"{tickets[2]}/{tickets[3]}",
                     pickups, award, points(seals), minutes])
        if n == J["detour_after"]:
            boss -= 1
            minutes += E["setup_min"] + J["boss_min"]
            rows.append(["B", "practice", ("clear", "loss")[index], "-", 0, 0, 0, funds, f"{marks/4:g}",
                         f"{tickets[2]}/{tickets[3]}", pickups, "-", points(seals), minutes])
    check(len(rows) == 11 and boss == 0 and seals == 11 and max(loot.values()) >= 2, option)
    check(tickets == {2: 1, 3: 1} and pickups == 10 and sum(loot.values()) == 8, option)
    check(funds == 54+index and marks == 4*(funds-1), "ten starts under B and C")
    table(["Start", "Site", "Result", "Proof", "Invest", "Earn", "Seal", "Funds", "C funds", "II/III",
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
            if name == "Cheap reset":
                check((2/2.81 > rate) == (arm == "C"), "2.71 minutes plus overhead")
            rates = [full/(scale*(win+setup)), failed/(scale*(loss+setup)), rate, *exits, limit, 1/total]
            shown = [str(Decimal(str(v)).quantize(Decimal("0.001"), rounding=ROUND_HALF_UP)) for v in rates]
            rows.append([name, arm, *shown, " / ".join(f"{v:.3f}" for v in loot)])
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


def historical():
    history = load(HERE / "fixtures/pr46/historical.json")
    check(history["schema_version"] == 1 and history["scope"] == "historical_comparison_only", "history")
    free = history["old_free_i"]
    q = free["success"]
    basic = (free["early_credit"] + q * free["bonus"]) / (q * free["win_min"] + (1-q) * free["loss_min"])
    check(f"{basic:.3f}" == "0.691" and free["early_credit"] / free["exit_min"] == 2, "old free I")


def duplicates(cards):
    quote = cards["abyss_0009", "normal", "socket", 0]["quote"]
    units = sum(n*weight for n, (_, _, weight) in zip((1, 2, 4), quote["outcomes"], strict=True))/100
    check(quote["risk"] == "higher" and isclose(3*units, 4.77)
          and isclose(3*(E["setup_min"] + E["enhanced_min"]), 28.5), "three V receipts")
    check(isclose(2*(E["success"]-E["enhanced_success"])*units, 0.318)
          and isclose(10*units-4, 11.9), "unused stock")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pins", action="store_true", help="compatibility alias, always check comparison data")
    parser.add_argument("--tables", action="store_true", help="print tables instead of checking the report")
    parser.add_argument("--observations", type=Path, help="local JSON with footage-coded runs")
    parser.add_argument("--require-checkout", action="store_true", help="require all six upstream drafts")
    args = parser.parse_args()
    check(type(DATA["schema_version"]) is int and DATA["schema_version"] == 2 and DATA["live_allowlist"] == [] and
          not ({"pins", "routes", "active_s"} & DATA.keys())
          and DATA["status"] == "offline_hypotheses_only", "disabled")
    drafts, layouts, cards = compare_drafts(DESIGN / "data", DATA, AWARDS, SCALE, args.require_checkout)
    historical()
    duplicates(cards)
    opening_trials(cards)
    compare_builds()
    useful_choices()
    hunt()
    density(drafts)
    observation_tests()
    replay()
    overlap(layouts, drafts["objectives"]["elite_draw"]["effect"])
    endings(layouts)
    restoration()
    journey(0, cards)
    journey(1, cards)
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
    except (KeyError, TypeError, OSError, ValueError, IndexError, ArithmeticError, AttributeError) as exc:
        raise SystemExit(f"Progression check failed: {exc}") from exc
