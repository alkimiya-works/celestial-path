"""Offline design examples for Starpath progression. No game, network or profile access."""
import argparse
from collections import Counter, defaultdict
from copy import deepcopy
from dataclasses import dataclass, field
from itertools import chain, combinations, permutations, product
import json
from math import ceil, isclose
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[2]
DESIGN = ROOT / "design"
DATA = json.loads((DESIGN / "data/progression.json").read_text(encoding="utf-8"))
C = DATA["combat"]
E = DATA["economy"]
J = DATA["journey"]
TABLES = []


def check(condition, message):
    if not condition:
        raise ValueError(message)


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
    """Fight 5, pack 1 of Hunt. Compare two inputs per build up to the same leader's fall."""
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

    # Confirmed sources for the same pack. A fall need not have made contact.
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


def pace():
    rows = []
    for name, (_, _, need, optional) in DATA["routes"].items():
        faced = need - 2
        combined = faced * 1.95 * 0.60
        stress = combined * 0.95
        check(100 <= faced <= need + optional <= 300 and stress < 300, name)
        rows.append([name, need, optional, faced, f"{combined:.2f}", f"{stress:.2f}",
                     f"{stress / (1 + C['cadence']):.2f}", ceil((300 - stress) / 6 * 100) / 100])
    table(["Schedule", "Need", "May leave", "Faced", "Stress s", "Growth s",
           "With cadence s", "Gap per mark s"], rows)
    check(ceil(300 / (1.95 * 0.60 * 0.95)) + 2 == 272, "count trade-off")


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
    awards: dict = field(default_factory=lambda: {"group": E["combat_credit"]})
    credits: dict = field(default_factory=dict)
    pending: set = field(default_factory=set)
    revived: set = field(default_factory=set)
    bonus: int = 0
    requests: int = 0
    receipt: str = "none"

    @property
    def balance(self):
        return self.funds - self.paid + sum(self.credits.values()) + self.bonus

    def admit(self, preview, current, eligible=True):
        charge = int(self.tier > 1)
        if (self.state != "preview" or not eligible or preview != current or
                self.funds < self.cost or self.stock < charge):
            return False
        self.stock -= charge
        self.paid = self.cost
        self.state = "active"
        return True

    def earn(self, key, source, confirmed):
        if self.key != key or source not in self.awards or source in self.credits:
            return
        if self.state != "active" and source not in self.pending:
            return
        if confirmed:
            self.pending.discard(source)
            self.credits[source] = self.awards[source]
        else:
            self.pending.add(source)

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

    def finish(self, result, resolved=True):
        if self.state != "active" or (result == "seal" and not resolved):
            return
        self.state = result
        if result == "seal":
            self.bonus = self.seal_value
            self.requests += 1
            self.receipt = "pending"

    def reconcile(self, key, result):
        if key == self.key and self.receipt == "pending" and result in {"exact", "refused"}:
            self.receipt = result


def replay():
    plan = ("revision", "cost", "build", "layout", "seed", "offer", "aid", "gear")
    split = Run(awards={"opening": 1, "pressure": 1})
    check(split.admit(plan, plan), "split credit arm")
    split.earn(split.key, "opening", True)
    split.earn(split.key, "pressure", False)
    split.fall("a")
    split.earn(split.key, "opening", True)
    check(split.balance == 7 and split.pending == {"pressure"}, "one of two confirmed")
    split.earn(split.key, "pressure", True)
    check(split.balance == 8 and not split.pending, "two different sources")
    run = Run()
    for k in range(len(plan)):
        changed = plan[:k] + ("stale",) + plan[k + 1:]
        check(not run.admit(plan, changed) and run == Run(), plan[k])
    for blocked in [Run(stock=0), Run(funds=3)]:
        check(not blocked.admit(plan, plan) and blocked.paid == 0, "overdraw")
    check(not run.admit(plan, plan, False) and run == Run(), "held")
    check(run.admit(plan, plan) and not run.admit(plan, plan), "one opening")
    check((run.balance, run.stock, run.paid) == (6, 0, 4), "cost")
    for source in ("withdrawal", "missing", "cleanup"):
        run.earn(run.key, source, True)
    run.earn(("ordinary", "old", 1), "group", True)
    run.earn(run.key, "group", False)
    check(run.pending == {"group"} and run.balance == 6, "pending")
    late = deepcopy(run)
    late.finish("abandon")
    late.earn(late.key, "group", True)
    check(late.balance == 8 and not late.requests, "delayed evidence")
    run.earn(run.key, "group", True)
    run.finish("seal", resolved=False)
    check(run.balance == 8 and not run.pending and run.state == "active", "unresolved departure")
    blocked = deepcopy(run)
    blocked.fall("a", safe=False)
    check(blocked.state == "technical_hold" and blocked.aid == 1 and blocked.balance == 8, "unsafe")
    # Two policy candidates for the same update. Neither is selected.
    for order in permutations(["fall", "seal"]):
        trial = deepcopy(run)
        for event in order:
            if event == "fall":
                trial.fall("a")
            else:
                trial.finish(event)
        check(trial.aid == int(order[0] == "seal") and trial.requests == 1
              and trial.balance == 14, "same update")
    before = deepcopy(run)
    run.fall("a")
    run.fall("a")
    run.earn(run.key, "group", True)
    before.aid -= 1
    before.revived.add("a")
    check(before == run and run.balance == 8, "same run")
    for result in ("fail", "abandon", "seal"):
        trial = deepcopy(run)
        if result == "fail":
            trial.fall("b")
        else:
            trial.finish(result)
        restored = deepcopy(trial)
        restored.finish("seal")
        restored.fall("c")
        restored.earn(restored.key, "group", True)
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
        cost = E["investment"] if invested in ("both", option) else 0
        bonus = E["enhanced_bonus"] if cost else E["seal_by_tier"][tier - 1]
        run = Run(funds=funds, stock=tickets.get(tier, 0), tier=tier, cost=cost,
                  seal_value=bonus, key=("ordinary", option, n), build=option)
        plan = (site, family, option, points(seals), cost)
        check(run.admit(plan, plan), (n, "no stock"))
        if tier > 1:
            tickets[tier] = run.stock
        check(run.balance == funds - cost >= 0, "debit")
        pickups += J["pickup_units_per_start"]
        run.earn(run.key, "group", True)
        earned = sum(run.credits.values())
        if extra:
            run.fall("a")
            check(run.balance == funds - cost + earned and run.build == option, "revival")
        if result == "fail":
            run.fall("b")
        else:
            run.finish(result)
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
        active = {"seal": E["enhanced_min"] if cost else E["seal_min"],
                  "fail": E["loss_min"], "abandon": 0.5}[result]
        minutes += E["setup_min"] + active + extra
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


def recovery(promotion, start):
    """Last III lost. Propagate transient mass in half-minute ticks as in the Atlas comparison."""
    p = E["lower_success"]
    loss = E["setup_min"] + E["loss_min"]
    win = E["setup_min"] + E["seal_min"]
    check(0 < promotion <= 1 and 0 < p <= 1, "recovery needs an eligible path")
    check(all(2 * t == int(2 * t) for t in (loss, win)), "half-minute steps")
    pending = {(start, 0): 1.0}
    finished = defaultdict(float)
    minutes = currency = miss = 0
    attempt = 0
    while sum(pending.values()) > 1e-13:
        following = defaultdict(float)
        attempt += 1
        for (tier, tick), mass in pending.items():
            minutes += mass * ((1 - p) * loss + p * win)
            currency += mass * (E["combat_credit"] + p * E["seal_by_tier"][tier - 1])
            following[1, tick + int(2 * loss)] += mass * (1 - p)
            end = tick + int(2 * win)
            following[tier, end] += mass * p * (1 - promotion)
            if tier == 1:
                following[2, end] += mass * p * promotion
            else:
                finished[end] += mass * p * promotion
        pending = following
        if attempt == 10:
            miss = sum(pending.values())
    check(isclose(sum(finished.values()), 1) and
          isclose(sum(t / 2 * m for t, m in finished.items()), minutes), "recovery")
    cdf = 0
    for tick, mass in sorted(finished.items()):
        cdf += mass
        if cdf >= 0.9:
            return minutes, currency, tick / 2, miss
    raise ValueError("no replacement")


def economics():
    rows = []
    for promotion in E["promotion"]:
        for start in (1, 2):
            delay, income, tail, miss = recovery(promotion, start)
            rates, times = [], []
            for enhanced in (False, True):
                q = E["enhanced_success" if enhanced else "success"]
                duration = E["enhanced_min" if enhanced else "seal_min"]
                bonus = E["enhanced_bonus"] if enhanced else E["seal_by_tier"][2]
                fee = E["investment"] if enhanced else 0
                cost = E["setup_min"] + q * duration + (1 - q) * (E["loss_min"] + delay)
                net = E["combat_credit"] - fee + q * bonus + (1 - q) * income
                rates.append(net / cost)
                times.append(cost / q)
            quit_rate = (E["combat_credit"] + income) / (0.5 + E["setup_min"] + delay)
            threshold = E["enhanced_bonus"] + (rates[0] - rates[1]) * cost / E["enhanced_success"]
            rows.append([f"{promotion:.0%}", "I" * start, f"{delay:.2f}", tail, f"{miss:.2%}",
                         f"{income:.2f}", *[f"{x:.3f}" for x in (*rates, quit_rate)],
                         f"{threshold:.2f}"])
            check(rates[1] < rates[0] and threshold > bonus, "bad investment")
            if start == 2:
                # On a promotion the successful II replacement persists for the next failure.
                check(times[1] > times[0], "slower success")
                print(f"{promotion:.0%} first/tenth III success from II reserve (minutes)",
                      [(round(t, 2), round(10 * t, 2)) for t in times])
    table(["Promote", "From", "Mean min", "P90", "Miss 10", "Earned", "Basic", "Enhanced",
           "Quit", "Tie bonus"], rows)
    check([r[2:4] for r in rows] == [["115.00", 230.5], ["70.00", 171.0],
                                      ["51.25", 94.0], ["28.75", 64.0]], "Atlas baseline")
    q = E["lower_success"]
    basic = (E["combat_credit"] + q * E["seal_by_tier"][0]) / (
        E["setup_min"] + q * E["seal_min"] + (1 - q) * E["loss_min"])
    check(2 / (0.5 + E["setup_min"]) > basic > 1 / (1.5 + E["setup_min"]), "early exit")
    print(f"Free I per minute {basic:.3f}, first pack 2.000, later first credit 0.500")
    # Historical opportunity cost and an intentionally favourable two-use comparison.
    units = 0.57 + 2 * 0.35 + 4 * 0.08
    check(isclose(3 * units, 4.77) and isclose(3 * 476.10 / 60, 23.805), "three rewards")
    gain = 2 * (0.95 - 0.85) * units
    check(isclose(gain, 0.318) and gain < 3 * units, "two boosted starts")
    check(isclose(10 * units - 4, 11.9), "inactive surplus")


def git_text(pin, path):
    obj = DATA["pins"][pin] + ":design/" + path
    return subprocess.check_output(["git", "show", obj], cwd=ROOT).decode("utf-8")


def pinned_inputs():
    def read(pin, name):
        return json.loads(git_text(pin, "data/" + name + ".json"))

    objectives = read("28", "objectives")
    tiers, mods = read("31", "tiers"), read("31", "modifiers")
    rewards, sites, atlas = read("32", "rewards"), read("34", "tilesets"), read("45", "atlas")
    check([d["schema_version"] for d in (objectives, tiers, mods, rewards, sites, atlas)]
          == [3, 2, 2, 4, 2, 3], "input version")
    check(not any([objectives["elite_draw"]["live_allowlist"], rewards["live_allowlist"],
                   sites["admission"]["live_allowlist"], atlas["live_approvals"]]), "hold")
    terminal = objectives["shared"]["terminal"]
    check(atlas["route"]["terminal"] == rewards["trigger"] == terminal["clear"]
          == "last_objective_and_confirmed_departures" and terminal["boss_count"] ==
          atlas["route"]["final_boss_count"] == rewards["boss_requests"] == 0 and
          terminal["settlements_per_clear"] == rewards["requests_per_run"] == 1, "terminal")
    check(tiers["shared"]["boss_count"] == 1 and
          read("old_grant", "rewards")["trigger"] == "committed_boss_clear" and
          "three V items" in git_text("old_loop", "REWARD_LOOP.md"), "historical controls")
    check(atlas["admission"]["new_run_cost_by_tier"] == [0, 1, 1, 1, 1] and
          atlas["admission"]["last_ticket_loss"] == "earn_from_below" and
          atlas["admission"]["ticket_yield"] is atlas["admission"]["aid_limit"] is None, "access")
    routes = objectives["objectives"] + objectives["alternates"]["routes"]
    encounters = objectives["encounters"] | objectives["alternates"]["encounters"]
    hunt_route = next(r for r in routes if r["title"] == "Hunt")
    check(hunt_route["schedule"][0][4] == "file" and
          hunt_route["plan"]["fixture_draw"][0] == [5, 1, "fleet_script"] and
          encounters["file"]["packs"][0] == ["dagger", "bola", "bola", "axe"], "Hunt slice")
    check(len(routes) == len(DATA["routes"]) == 6, "schedules")
    for route in routes:
        name = route["title"]
        req = spare = 0
        for fight in chain(*route["schedule"]):
            encounter = encounters[fight]
            rule = objectives["rules"][encounter["rule"]]
            roles = Counter(role for actor in chain(*encounter["packs"])
                            for role, actors in rule["roles"].items() if actor in actors)
            targets = [roles[r] for r in rule["targets"]]
            need = min(targets) if rule["match"] == "any" else sum(targets)
            req += need
            spare += sum(roles.values()) - need
        check(DATA["routes"][name] == [route["id"], route["variant"], req, spare], name)
        old = next(row for row in tiers["routes"] if row["id"] == route["id"]
                   and row["variant"] == route["variant"])
        plan = route["plan"]
        check(isclose(old["active_s"]["fast"] - plan["fast_active_s"], 8, abs_tol=0.011)
              and len(plan["fixture_draw"]) == 6 and
              abs(plan["growth_stress_s"] - (req - 2) * 1.95 * 0.60 * 0.95) < 0.006, name)
    check(mods["selection"]["on_stale"] == "withhold_chronicle", "stale")
    check(len(sites["sites"]) == len(atlas["nodes"]) == len(rewards["ordinary_cards"]) == 7, "sites")
    for node in atlas["nodes"]:
        site = node["site"]
        card = next(row for row in rewards["ordinary_cards"] if row["site"] == site)
        trial = next(row["trial"] for row in sites["sites"] if row["id"] == site)
        check(all(node[k] == trial[k] == card[k] for k in ("tier", "objective")) and
              all(card[k] == v for k, v in node["editions"].items()), site)
        check(node["variants"] == [s["variant"] for s in trial["schedules"]]
              and all(s["site_approval"] == "hold" for s in trial["schedules"]), site)
        radius, spread = trial["radius_m"], trial["spread_m"]
        higher = radius == 9 or radius - spread == 6 or radius + spread == 20
        check(higher == (trial["risk"] == "higher"), site)
        for axis, value, default in [("radius_m", radius, 12), ("spread_m", spread, 2.5)]:
            check(value == default or any(value in m["values_by_tier"][node["tier"] - 1]
                  for m in mods["modifiers"] if m["set"] == axis), site)
        if site in J["sites"]:
            check(J["sites"][site] == [node["tier"], card["socket"]], site)
    print("Staged schedules, layouts, sites, offers, access and historical controls checked")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pins", action="store_true", help="also read staged objects from local Git")
    parser.add_argument("--tables", action="store_true", help="print tables instead of checking the report")
    args = parser.parse_args()
    check(DATA["schema_version"] == 1 and DATA["live_allowlist"] == []
          and DATA["status"] == "offline_hypotheses_only", "disabled")
    compare_builds()
    useful_choices()
    hunt()
    pace()
    replay()
    restoration()
    journey(0)
    journey(1)
    economics()
    if args.pins:
        pinned_inputs()
    if args.tables:
        print("\n\n".join(TABLES))
    else:
        report = (DESIGN / "PROGRESSION_TESTS.md").read_text(encoding="utf-8")
        for block in TABLES:
            check(block in report, "outdated table " + block.splitlines()[0])
    print("Offline examples passed. No live approvals.")


if __name__ == "__main__":
    main()
