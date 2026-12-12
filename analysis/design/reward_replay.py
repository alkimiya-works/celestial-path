"""Synthetic reward evidence only. Slots describe a frozen roster, never live game actors."""

from copy import deepcopy

STOPS = ["abort", "aid_exhausted", "timeout", "boundary_failure", "interruption"]


class Trial:
    """Replay already attributed events at the reward boundary, independent of spawn pacing."""

    def __init__(self, roles, goals, arm, mode=None):
        if mode not in (None, "ground", "inventory"):
            raise ValueError("one hypothetical mode only")
        self.roles, self.goals, self.arm = roles, goals, arm
        self.bound = set(roles)  # Default trace assumes successful binding for all supplied events.
        self.dead, self.left, self.pending, self.personal = set(), set(), set(), set()
        self.credits = {}
        self.recovering = False
        self.result = None
        self.mode = mode
        self.intents = []
        self.bonus = 0
        self.pickups = 0

    @property
    def earned(self):
        return sum(self.credits.values())  # Integer quarters, including scaled A and B.

    def credit(self):
        count = sum(any(group <= self.dead for group in alternatives)
                    for alternatives in self.goals.values())
        for q, marks in self.arm.items():
            if count*100 >= q*len(self.goals):
                self.credits.setdefault(("ordinary", "run-1", q), marks)
        return count == len(self.goals)

    def may_leave(self, slot):
        role = self.roles[slot]
        p, g = slot[2:4]
        if role == "escort":
            return any(self.roles[s] == "leader" and s[2:4] == (p, g) for s in self.dead)
        if role in ("soldier", "raider"):
            return any(side <= self.dead for side in self.goals[p, "pact"])
        return False

    def tick(self, deaths=(), leaves=(), *, stops=(), fall=False, recovered=False, pending=(),
             confirm=(), outstanding=False, dependents_clear=True, pickup=0, remaining_ms=None):
        if remaining_ms is not None and remaining_ms <= 0:
            stops = [*stops, "timeout"]
        if not self.result:
            self.result = next((s for s in STOPS if s in stops), None)
        # Reconcile only previously journalled, pre-stop evidence. No new proof after a stop.
        matched = self.pending.intersection(confirm) & self.bound
        self.pending -= matched
        self.dead |= matched - self.left
        if self.result:
            self.credit()
            return
        self.pickups += pickup
        self.pending |= (set(pending) & self.bound) - self.left - self.dead
        for slot, cause in deaths:
            if slot in self.bound and slot not in self.dead | self.left and cause in ("player", "fall", "other"):
                self.dead.add(slot)
                self.pending.discard(slot)
                if cause == "player":
                    self.personal.add(slot)
        for slot in (set(leaves) & self.bound) - self.dead - self.pending:
            if self.may_leave(slot) and all(s in self.bound for s in self.roles if s[2] == slot[2]):
                self.left.add(slot)
        if fall:
            self.recovering = True
        elif recovered:
            self.recovering = False
        if (self.credit() and (self.dead | self.left) == self.roles.keys() and not self.recovering
                and not outstanding and dependents_clear and not self.pending):
            self.result = "seal"
            self.bonus = 24  # Separate issue 42 accounting example, scaled by four.
            if self.mode:
                self.intents.append(self.mode)


def replay(roles, goals, arm, expected, survivors):
    """Check boundaries in a full plan. Earlier pack obligations can outlive a later one."""
    path = [options[0] for options in goals.values()]
    assert len(path) == expected
    targets = set.union(*path)
    departed = roles.keys() - targets
    final = max(s[2] for s in roles)
    tail = {s for s in departed if s[2] == final}
    assert len(tail) == survivors

    def kills(slots):
        return [(slot, "player") for slot in slots]

    # Prefixes are sets of confirmed evidence, independent of the order of a callback batch.
    for q in (25, 50, 75, 100):
        count = (q*expected+99)//100
        loss = Trial(roles, goals, arm)
        prefix = set.union(*path[:count])
        loss.tick(kills(prefix), departed, fall=True)
        loss.tick(kills(prefix), departed, stops=["aid_exhausted"])
        assert loss.earned == sum(value for stage, value in arm.items() if stage <= q)
        assert not loss.bonus and not loss.intents
    pacts = [options for options in goals.values() if len(options) == 2]
    if pacts:
        partial = Trial(roles, goals, arm)
        for a, b in pacts:
            partial.tick(kills((a - {min(a)}) | (b - {min(b)})), a | b)
        assert not partial.left and not partial.earned

    # A first group, or even the entire opening pack, is below every first threshold.
    opening = Trial(roles, goals, arm)
    opening.tick(kills({s for s in targets if s[2] == 1}), departed, pickup=1)
    opening.tick(stops=["abort"])
    assert opening.earned == opening.bonus == 0 and opening.pickups == 1

    first = (min(arm)*len(path)+99)//100
    before = Trial(roles, goals, arm)
    prior = set.union(*path[:first-1])
    group = path[first-1]
    key = min(group)
    before.tick(kills(prior | (group-{key})), departed)
    stale = key[:-1] + (2,)
    foreign = ("ordinary", "run-2", *key[2:])
    before.tick([(key, "missing"), (key, "cleanup"), (stale, "player"), (foreign, "fall")])
    assert before.earned == 0
    for stops in (["abort"], ["timeout"], STOPS):
        aborted = deepcopy(before)
        aborted.tick([(key, "fall")], stops=stops)
        aborted.tick(kills(targets), departed)
        assert aborted.result == stops[0] and not aborted.earned and not aborted.intents
    held = deepcopy(before)
    held.bound.remove(key)
    held.tick([(key, "fall")], departed)
    assert held.earned == 0
    held.bound.add(key)
    held.tick(pending=[key])
    held.tick(stops=["abort"])
    held.tick(confirm=targets)
    held.tick(confirm=targets)
    assert held.earned == arm[min(arm)] and held.result == "abort" and not held.bonus
    before.tick([(key, "fall"), (key, "player")], fall=True)
    assert before.earned == arm[min(arm)] and key not in before.personal and before.recovering
    resumed = deepcopy(before)
    resumed.tick([(key, "player")], recovered=True)
    resumed.tick(stops=["abort"])
    assert resumed.credits == before.credits and not resumed.bonus and not resumed.recovering

    # Carry a single target from pack one across the second pack. It keeps its original identity.
    late = min(s for s in targets if s[2] == 1)
    overlap = Trial(roles, goals, arm)
    for pack in (1, 2):
        overlap.tick(kills({s for s in targets if s[2] == pack} - {late}), {s for s in departed if s[2] == pack})
    assert late not in overlap.dead
    overlap.tick([(late, "fall"), (late, "fall")], {s for s in departed if s[2] == 1})
    assert late in overlap.dead and late not in overlap.personal
    for pack in range(3, final+1):
        overlap.tick(kills({s for s in targets if s[2] == pack}), {s for s in departed if s[2] == pack})
    assert overlap.result == "seal" and overlap.earned == 8 and overlap.bonus == 24 and not overlap.intents

    if tail:
        waiting = Trial(roles, goals, arm, "inventory")
        waiting.tick(kills(targets), departed-tail)
        assert not waiting.result and waiting.earned == 8 and not waiting.intents
        aborted = deepcopy(waiting)
        aborted.tick(leaves=tail, stops=["abort"])
        assert aborted.earned == 8 and not aborted.bonus and not aborted.intents
        waiting.tick(kills(tail), tail)
        assert waiting.result == "seal" and tail <= waiting.dead and not waiting.left & tail
    for gate in (dict(fall=True), dict(outstanding=True), dict(dependents_clear=False)):
        held = Trial(roles, goals, arm, "inventory")
        held.tick(kills(targets), departed, **gate)
        assert held.earned == 8 and not held.result and not held.intents
        for stop in STOPS:
            stopped = deepcopy(held)
            stopped.tick(stops=[stop], recovered=True)
            assert stopped.earned == 8 and not stopped.bonus and not stopped.intents
        held.tick(recovered=True)
        assert held.result == "seal" and held.intents == ["inventory"]
        held.tick(stops=["timeout"])
        assert held.bonus == 24 and held.intents == ["inventory"]
    for mode in (None, "inventory", "ground"):
        for remaining in (1, 0, -1):
            finish = Trial(roles, goals, arm, mode)
            finish.tick(kills(targets), departed, remaining_ms=remaining)
            assert finish.result == ("seal" if remaining > 0 else "timeout")
            assert finish.earned+finish.bonus == (32 if remaining > 0 else 0)
            assert finish.intents == ([mode] if remaining > 0 and mode else [])
            if tail:
                last_leave = Trial(roles, goals, arm, mode)
                last_leave.tick(kills(targets), departed-tail)
                last_leave.tick(leaves=tail, remaining_ms=remaining)
                assert last_leave.earned == 8 and last_leave.result == finish.result
                assert last_leave.intents == finish.intents
        win = Trial(roles, goals, arm, mode)
        win.tick(kills(roles), departed)  # Both pact sides in one update still resolve once.
        win = deepcopy(win)
        win.tick(kills(roles), departed, stops=["abort"])
        assert win.result == "seal" and win.earned == 8 and win.bonus == 24
        assert win.intents == ([mode] if mode else [])
        assert (40-16+win.earned+win.bonus) == 56


def check_admission(card):
    """Synthetic eligibility for the accounting example. No actual card has approval."""
    def commit(book, offer, eligible):
        if not eligible or offer != card:
            return False
        book.setdefault(("ordinary", "run-1"), (1, 16))
        return True

    book = {}
    assert not commit(book, card, False)
    for key, mismatch in (("risk", "standard"), ("revision", "old"), ("fee", 8),
                          ("edition", "socket"), ("arm", "A"), ("mode", "ground")):
        assert not commit(book, card | {key: mismatch}, True)
    assert not book
    assert commit(book, card, True)
    restored = deepcopy(book)
    assert commit(restored, card, True)
    assert sum(cost[0] for cost in restored.values()) == 1
    assert 40 - sum(cost[1] for cost in restored.values()) == 24


def check_delivery(cases):
    """Compare test receipts. The saved count is known only in these controlled examples."""
    def receipt(expected, delta, *, attributed=False, refused=False):
        if delta == expected and attributed and not refused:
            return "received_this_session"
        if delta == 0 and refused:
            return "refused"
        return "unknown"

    def dispatch(record, mode):
        # Hypothetical write-ahead receipt survives a game save rollback in this trace.
        if record.get("seal") and not record.get("intent"):
            record["intent"] = mode
            return True
        return False

    assert len(cases) == 2
    for n, case in enumerate(cases, 1):
        assert case == dict(item="Spider_Poison", ticket=46-n, bonus_pct=45, count=n, before=7, after=7+n)
        assert all(type(v) is int for k, v in case.items() if k != "item")
        assert n == 1 + (case["ticket"] < case["bonus_pct"])
        change = case["after"]-case["before"]
        assert receipt(n, change, attributed=True) == "received_this_session"
        assert receipt(n, change) == receipt(n, None) == receipt(n, 0) == "unknown"
        assert receipt(n, 0, refused=True) == "refused"
        for mode in ("inventory", "ground"):
            record = {}
            assert not dispatch(record, mode)
            record["seal"] = True
            assert dispatch(record, mode)
            for outcome in ("refused", "uncertain", "exit_before_save", "saved", "uncollected"):
                if mode != "ground" and outcome == "uncollected":
                    continue
                persisted = case["before"]
                if outcome in ("exit_before_save", "saved"):
                    session = persisted+n
                    if outcome == "saved":
                        persisted = session
                    assert session-persisted == (0 if outcome == "saved" else n)
                if outcome == "uncollected":
                    assert receipt(n, 0) == "unknown"  # Even a visible object is no proof.
                restored = deepcopy(record)
                assert not dispatch(restored, "inventory") and not dispatch(restored, "ground")
                assert restored == {"seal": True, "intent": mode}
    assert receipt(2, 99-98, attributed=True) == receipt(2, 1, refused=True) == "unknown"
