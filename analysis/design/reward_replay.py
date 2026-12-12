"""Synthetic reward evidence only. Slots describe a frozen roster, never live game actors."""

from copy import deepcopy

STOPS = ["abort", "aid_exhausted", "timeout", "boundary_failure", "interruption"]


def check_pacing(setup, stress):
    """Admission is independent of credit, exposure and settlement."""
    size = setup["wave_size"]
    needed = size*setup["tracks_per_primary"] + setup["track_reserve"]
    gap = setup["wave_gap_ms"]
    assert (size, setup["next_wave_at"], setup["track_max"], needed, gap) == (40, 20, 1024, 96, 2000)
    assert (setup["ring"], setup["radius_m"], setup["spread_m"], setup["min_fps"]) == (6, 16, 10, 15)
    assert (size-1)*setup["interval_ms"] == 5850 and setup["ordinary_test_boss"] == 0

    def admit(live, queued, free=96, since_last_ms=2000, fps=15):
        earlier = sum(live) + queued
        return (earlier <= setup["next_wave_at"] and free >= needed and since_last_ms >= gap
                and not (earlier and 0 < fps < setup["min_fps"]))

    assert admit([10, 9], 1) and not admit([10, 10], 1)
    assert not admit([20], 0, free=95) and not admit([20], 0, since_last_ms=1999)
    assert not admit([19], 1, fps=14) and not admit([], 1, fps=14)
    assert admit([20], 0, fps=0) and admit([], 0, fps=14)
    for count, total in ((8, 320), (stress, 400)):
        assert count*size == total
        for pack in range(2, count+1):
            assert admit([20], 0, free=setup["track_max"] - (pack-1)*2*size)
            assert size + setup["next_wave_at"] == 60


class Trial:
    """Replay already attributed events at the reward boundary, independent of spawn pacing."""

    def __init__(self, roles, goals, arm, mode=None):
        if mode not in (None, "ground", "inventory"):
            raise ValueError("one hypothetical mode only")
        self.roles, self.goals, self.arm = roles, goals, arm
        self.bound = set(roles)  # Default trace assumes successful binding for all supplied events.
        self.active = {slot: slot for slot in roles}  # Current generation -> original obligation.
        self.queued = set()
        self.replacements = 0
        self.dead, self.left, self.pending, self.personal = set(), set(), set(), set()
        self.credits = {}
        self.recovering = False
        self.aid_spent = 0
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

    def retire(self, actor):
        """Confirmed guard removal. Reserve the slot until a rebind or a valid release."""
        slot = self.active.get(actor)
        if self.result or slot not in self.bound or slot in self.dead | self.left | self.pending:
            return False
        del self.active[actor]
        self.queued.add(slot)
        return True

    def replace(self, slot):
        if self.result or slot not in self.queued or self.may_leave(slot) or self.replacements >= 48:
            return None
        self.replacements += 1
        actor = (*slot[:-1], 1 + self.replacements)
        self.active[actor] = slot
        self.queued.remove(slot)
        return actor

    def tick(self, deaths=(), leaves=(), *, stops=(), fall=False, recovered=False, pending=(),
             confirm=(), outstanding=False, dependents_clear=True, pickup=0, remaining_ms=None):
        if remaining_ms is not None and remaining_ms <= 0:
            stops = [*stops, "timeout"]
        if not self.result:
            self.result = next((s for s in STOPS if s in stops), None)
        # Reconcile only previously journalled, pre-stop evidence. No new proof after a stop.
        def originals(actors):
            return {self.active[a] for a in actors if a in self.active} & self.bound

        matched = self.pending.intersection(originals(confirm))
        self.pending -= matched
        self.dead |= matched - self.left
        if self.result:
            self.credit()
            return
        self.pickups += pickup
        self.pending |= originals(pending) - self.left - self.dead
        for actor, cause in deaths:
            slot = self.active.get(actor)
            if slot in self.bound and slot not in self.dead | self.left and cause in ("player", "fall", "other"):
                self.dead.add(slot)
                self.pending.discard(slot)
                if cause == "player":
                    self.personal.add(slot)
        # A spared queued slot already has old departure proof. Cancel its reservation.
        for slot in (originals(leaves) | self.queued) - self.dead - self.pending:
            if self.may_leave(slot) and all(s in self.bound for s in self.roles if s[2] == slot[2]):
                self.left.add(slot)
                self.queued.discard(slot)
        if fall:
            self.recovering = True
        elif recovered and self.recovering:
            self.recovering = False
            self.aid_spent += 1
        if (self.credit() and (self.dead | self.left) == self.roles.keys() and not self.recovering
                and not outstanding and dependents_clear and not self.pending and not self.queued):
            self.result = "seal"
            self.bonus = 24  # Separate issue 42 accounting example, scaled by four.
            if self.mode:
                self.intents.append(self.mode)


def replay(roles, goals, arm, thresholds, survivors):
    """Check boundaries in a full plan. Earlier pack obligations can outlive a later one."""
    path = [options[0] for options in goals.values()]
    assert len(path) == thresholds[-1]
    targets = set.union(*path)
    departed = roles.keys() - targets
    final = max(s[2] for s in roles)
    tail = {s for s in departed if s[2] == final}
    assert len(tail) == survivors

    def kills(slots):
        return [(slot, "player") for slot in slots]

    # Prefixes are sets of confirmed evidence, independent of the order of a callback batch.
    for q, count in zip((25, 50, 75, 100), thresholds, strict=True):
        loss = Trial(roles, goals, arm)
        prior = set.union(*path[:count-1])
        group = path[count-1]
        last = min(group)
        loss.tick(kills(prior | (group - {last})), departed)
        before = sum(value for stage, value in arm.items() if stage < q)
        after = before + arm.get(q, 0)
        assert loss.earned == before and not loss.result
        stopped = deepcopy(loss)
        stopped.tick([(last, "player")], stops=["abort"])
        assert stopped.earned == before and stopped.result == "abort" and not stopped.bonus
        loss.tick([(last, "fall")], fall=True)
        assert loss.earned == after and not loss.result and last not in loss.personal
        loss.tick(kills(group), departed, stops=["aid_exhausted"])
        assert loss.result == "aid_exhausted" and loss.earned == after and not loss.bonus and not loss.intents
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
    resumed.tick(recovered=True)
    resumed.tick(stops=["abort"])
    assert resumed.credits == before.credits and not resumed.bonus and not resumed.recovering
    assert resumed.aid_spent == 1

    # A guard can retire an early actor before the next pack. A fresh death
    # satisfies its original goal once. Even late pending evidence needs that generation.
    guard = Trial(roles, goals, arm)
    guard.tick(kills(prior | (group - {key})), departed)
    assert guard.retire(key) and not guard.retire(key)
    guard.tick([(key, "fall")], leaves=[key])
    assert guard.earned == 0 and key not in guard.dead | guard.left | guard.personal
    fresh = guard.replace(key)
    assert fresh and not guard.replace(key)
    guard.tick([(key, "player")], pending=[fresh])
    restored = deepcopy(guard)
    restored.tick(stops=["abort"], confirm=[key])
    assert restored.earned == 0
    restored.tick(confirm=[fresh])
    restored.tick(confirm=[fresh])
    assert restored.earned == arm[min(arm)] and not restored.bonus
    guard.tick([(fresh, "fall"), (fresh, "player")], fall=True)
    assert guard.earned == arm[min(arm)] and key not in guard.personal
    guard.tick(kills(targets | {fresh}), departed, recovered=True)
    assert guard.result == "seal" and guard.earned == 8 and guard.bonus == 24
    assert len(guard.dead) == len(targets) and not guard.retire(fresh)
    # Leave the final proof one death short. Even 48 replacements cannot buy the last goal.
    blocked = Trial(roles, goals, arm)
    missing = min(path[-1])
    blocked.tick(kills(targets - {missing}), departed)
    actor = missing
    for _ in range(48):
        assert blocked.retire(actor)
        actor = blocked.replace(missing)
        assert actor
    assert blocked.retire(actor) and blocked.replace(missing) is None
    blocked.tick([(actor, "player")], leaves=[actor])
    assert blocked.replacements == 48 and not blocked.result and blocked.queued == {missing}
    blocked.tick(stops=["interruption"])
    assert blocked.earned == 8-arm.get(100, 0) and not blocked.bonus
    if departed:
        spare = min(departed)
        cancelled = Trial(roles, goals, arm)
        assert cancelled.retire(spare)
        cancelled.tick(kills(targets), departed - {spare})
        assert cancelled.result == "seal" and spare in cancelled.left and spare not in cancelled.dead
        assert not cancelled.queued and not cancelled.replace(spare)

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
        # Keep exactly 20 pending across earlier packs. Pack eight can enter with
        # those obligations still open and its own survivors can join them.
        earlier = set(sorted(departed-tail)[:20])
        carried = Trial(roles, goals, arm, "inventory")
        for pack in range(1, final+1):
            prior_slots = {s for s in roles if s[2] < pack}
            live = prior_slots - carried.dead - carried.left
            assert len(live) <= 20 and (pack != 8 or live == earlier)
            carried.tick(kills(s for s in targets if s[2] == pack),
                         {s for s in departed-earlier-tail if s[2] == pack})
        assert roles.keys() - carried.dead - carried.left == earlier | tail
        assert carried.earned == 8 and not carried.result and not carried.bonus
        carried.tick(leaves=tail)
        assert not carried.result and not carried.intents
        cancelled = deepcopy(carried)
        cancelled.tick(leaves=earlier, stops=["abort"])
        assert cancelled.earned == 8 and not cancelled.bonus and not cancelled.intents
        carried.tick(leaves=earlier)
        assert carried.result == "seal" and carried.bonus == 24 and carried.intents == ["inventory"]

        waiting = Trial(roles, goals, arm, "inventory")
        waiting.tick(kills(targets), departed-tail)
        assert not waiting.result and waiting.earned == 8 and not waiting.intents
        for stop in STOPS:
            aborted = deepcopy(waiting)
            aborted.tick(leaves=tail, stops=[stop])
            aborted.tick(leaves=tail, recovered=True)
            assert aborted.result == stop and aborted.earned == 8 and not aborted.bonus and not aborted.intents
        withdrawn = deepcopy(waiting)
        withdrawn.tick(leaves=tail)
        withdrawn.tick(kills(tail), tail)
        assert withdrawn.left == departed and withdrawn.personal == targets and withdrawn.dead == targets
        assert withdrawn.earned == 8 and withdrawn.bonus == 24 and withdrawn.intents == ["inventory"]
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


def check_admission(offers, digest):
    """Synthetic eligibility only. A layout is part of the quote, never a new accounting key."""
    run = ("ordinary", "run-1")

    def commit(book, frozen, offered, eligible):
        if not eligible or digest(offered) != digest(frozen):
            return False
        if run in book:
            return book[run]["quote"] == digest(offered)
        book[run] = dict(quote=digest(offered), ticket=offered["tickets"], fee=offered["fee"],
                         credits={}, seals=0)
        return True

    swaps = 0
    for variants in offers.values():
        for card in variants:
            book = {}
            assert not commit(book, card, card, False)
            for field, change in (("revision", "overlap.1"), ("fee", 8), ("arm", "A"),
                                  ("risk", "invalid"), ("mode", "ground"), ("edition", "both"),
                                  ("route_sha256", "0"*64), ("resolved_sha256", "0"*64)):
                assert not commit(book, card, card | {field: change}, True)
            assert not book and commit(book, card, card, True)
            record = book[run]
            record["credits"] = {(*run, q): n for q, n in zip((25, 50, 75, 100), (1, 1, 2, 4))}
            record["seals"] = 1
            restored = deepcopy(book)
            for other in variants:
                if other == card:
                    continue
                assert card["risk"] == other["risk"] and card["outcomes"] == other["outcomes"]
                changed = {k for k in card if card[k] != other[k]}
                assert changed <= {"radius_m", "spread_m", "layout_index"}
                assert changed & {"radius_m", "spread_m"}
                # Neither a forged index nor a valid alternate preview can replace a saved run.
                unopened = {}
                assert not commit(unopened, card, other, True) and not unopened
                assert not commit(restored, card, other | {"layout_index": card["layout_index"]}, True)
                assert not commit(restored, other, other, True)
                swaps += 1
            assert commit(restored, card, card, True) and restored == book
            assert record["ticket"] == int(card["tier"] > 1) and sum(record["credits"].values()) == 8
    assert swaps == 48

    invested = offers["red_mountain", "normal", "material"][0] | dict(fee=16, mode="inventory")
    book = {}
    assert commit(book, invested, invested, True)
    restored = deepcopy(book)
    assert commit(restored, invested, invested, True)
    assert not commit(restored, invested, invested | dict(risk="standard"), True)
    assert restored == book and restored[run]["ticket"] == 1 and 40-restored[run]["fee"] == 24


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
