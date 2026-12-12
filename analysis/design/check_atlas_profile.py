"""In-memory design examples. No real profile, game, inventory or disk writes."""

import json
import re
import sys
from copy import deepcopy
from pathlib import Path
from uuid import UUID

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_atlas import (DESIGN, canonical, fingerprint, fixture, index, integer, load,
                         outcome, parse, preview, reject, same, unique, unlocked, validate)

ATLAS, DATA, CARDS, ROSTERS = load()
NODES = index(ATLAS["nodes"], "site")
MILESTONES = DATA["progression"]["points_after_seals"]
COST = ATLAS["admission"]["new_run_cost_by_tier"]
KEYS = [(s, "normal", "material", 0) for s in
        ("stone_altar", "sunrise", "icemoor", "red_mountain", "abyss_0009")]
EPOCH = "c87562d7-c161-4164-9794-5e86faf111f6"
SOURCE = "pack-1/group-1/slot-1/spawn-1/test-credit"
FALL = "pack-1/group-1/slot-2/spawn-2/fall"


def new():
    return dict(schema_version=5, graph_revision="alpha-5", epoch=EPOCH, revision=0, last_id=0,
                cleared=[], unlocked=unlocked(NODES, set()), tickets=[0]*4, boss_stock=1,
                remnants=10, points=0, build_options=[], offers={}, accepted={}, plan=None, active=None,
                history=[], unresolved=[],
                stats=dict(sealed=0, failed=0, abandoned=0, interrupted=0, personal_kills=0))


def available(pool, tier, clears):
    return {key for key in pool if key in CARDS and NODES[key[0]]["tier"] == tier and
            key[0] in unlocked(NODES, set(clears))}


def source(p, pool, tier):
    """Trace the first currently playable source downward, testing every intermediate edge."""
    while tier >= 1:
        options = available(pool, tier, p["cleared"])
        if not options:
            return set()
        if tier == 1 or p["tickets"][tier - 2]:
            return options
        tier -= 1
    return set()


def check(p):
    assert p.keys() == new().keys() and UUID(p["epoch"])
    same(p["schema_version"], 5, "profile version")
    assert p["graph_revision"] == ATLAS["graph_revision"]
    assert len(p["tickets"]) == 4 and all(map(integer, p["tickets"]))
    assert all(integer(p[k]) for k in ("remnants", "boss_stock", "revision", "last_id"))
    assert p["cleared"] == [s for s in NODES if s in p["cleared"]]
    assert p["unlocked"] == unlocked(NODES, set(p["cleared"]))
    assert set(p["cleared"]) <= set(p["unlocked"])
    rows, stats = p["history"], p["stats"]
    assert stats.keys() == new()["stats"].keys() and all(map(integer, stats.values()))
    assert len(rows) == min(32, sum(stats.values()) - stats["personal_kills"])
    assert len(p["cleared"]) <= stats["sealed"]
    same(p["points"], sum(stats["sealed"] >= n for n in MILESTONES), "earned points")
    assert p["build_options"] == []  # No effects are approved.
    assert p["accepted"].keys() == p["offers"].keys()
    for site, offer in p["offers"].items():
        assert site == offer["site"] and site in p["unlocked"] and offer["comparison"]
        same(fingerprint(offer), p["accepted"][site], "frozen selection")
    seen = set()
    for row in rows + p["unresolved"]:
        assert row["result"] in ("sealed", "failed", "abandoned", "interrupted")
        assert row["tier"] == NODES[row["site"]]["tier"] and row["site"] in p["unlocked"]
        assert row["key"][:2] == ["ordinary", p["epoch"]]
        identifier = row["key"][2]
        assert integer(identifier, 1) and identifier <= p["last_id"] and identifier not in seen
        seen.add(identifier)
        same(row["debit"], COST[row["tier"] - 1], "debit")
        assert integer(row["layout_index"])
        assert all(re.fullmatch("[0-9a-f]{64}", row[k]) for k in ("accepted", "comparison"))
        assert all(integer(row[k]) for k in ("investment", "bonus", "earned", "personal_kills"))
        receipt = row["receipt"]
        if row["result"] == "sealed":
            assert row["site"] in p["cleared"] and receipt["closed"] is True
            assert receipt["status"] in ("unconfirmed", "confirmed", "refused", "not_sent")
            assert integer(receipt["quantity"], 1) and integer(receipt["confirmed"])
            assert receipt["confirmed"] <= receipt["quantity"] <= 3
            if receipt["status"] == "confirmed":
                assert receipt["confirmed"] == receipt["quantity"]
            if receipt["status"] in ("refused", "not_sent"):
                assert receipt["confirmed"] == 0
        else:
            assert receipt is None and not row["bonus"] and not row["awards"]
    plan, active = p["plan"], p["active"]
    if plan is not None:
        same(p["offers"][plan["site"]], plan, "selected offer")
        assert plan["site"] in p["unlocked"] and plan["comparison"] and p["last_id"] not in seen
    if active is not None:
        assert plan and active["key"] == ["ordinary", p["epoch"], p["last_id"]]
        assert active["status"] in ("transferring", "running", "technical_hold")
        assert integer(active["aid"]) and active["aid"] + len(active["revived"]) == plan["aid"]
        same(active["debit"], COST[plan["tier"] - 1], "opening cost")
        same(active["investment"], plan["investment"], "stake")
        assert active["credits"].keys().isdisjoint(active["pending"])
        assert all(map(integer, [*active["credits"].values(), *active["pending"].values()]))


def persist(p):
    check(p)
    return canonical(dict(profile=p, sha256=fingerprint(p)))


def restore(raw, live_key=None):
    # A checksum catches damage. Restoring an older intact envelope can roll back all local evidence.
    envelope = parse(raw)
    p = envelope["profile"]
    assert envelope.keys() == {"profile", "sha256"} and envelope["sha256"] == fingerprint(p)
    check(p)
    if p["active"] and p["active"]["key"] != live_key:
        p["active"]["status"] = "technical_hold"
    return p


def reload_copy(p):
    return restore(persist(p), p["active"]["key"] if p["active"] else None)


def review(p, current, pool):
    """Read-only load and confirmation gate, separate from envelope recovery."""
    plan = p["plan"]
    assert p["active"] is None and plan
    same(plan, p["offers"][plan["site"]], "selected offer")
    same(fingerprint(plan), p["accepted"][plan["site"]], "accepted selection")
    validate(plan, current)
    t = plan["tier"]
    selected = (plan["site"], plan["variant"], plan["quote"]["edition"], plan["layout_index"])
    same(current["card"], CARDS[selected], "current offer")
    assert selected in available(pool, t, p["cleared"]), "route on hold"
    assert plan["investment"] <= p["remnants"], "insufficient Star Remnants"
    assert t == 1 or p["tickets"][t-2] >= COST[t-1], "out of tickets"
    return selected


def apply(p, event, *, key=None, revision=None, current=None, pool=(), **args):
    """One synthetic compare-and-replace. No side effect occurs on a rejected copy."""
    assert revision == p["revision"]
    q = deepcopy(p)
    a, plan = q["active"], q["plan"]
    if event == "preview":
        assert a is None
        plan = preview(current)
        assert plan["site"] in q["unlocked"]
        if plan["site"] in q["offers"]:
            validate(q["offers"][plan["site"]], current)
            same(fingerprint(plan), q["accepted"][plan["site"]], "original selection")
        else:
            q["offers"][plan["site"]] = deepcopy(plan)
            q["accepted"][plan["site"]] = fingerprint(plan)
        q["last_id"] += 1
        q["plan"] = plan
    elif event == "cancel":
        assert a is None and plan
        q["plan"] = None
    elif event == "boss_loss":
        assert a is None and plan is None and q["boss_stock"] and key == ["boss", q["epoch"], q["last_id"] + 1]
        q["last_id"] += 1
        q["boss_stock"] -= 1
    elif event == "open":
        assert a is None and plan and key == ["ordinary", q["epoch"], q["last_id"]]
        review(q, current, pool)
        t = plan["tier"]
        assert integer(args["confirmed"]) and args["confirmed"] == plan["investment"]
        if COST[t - 1]:
            q["tickets"][t - 2] -= 1
        q["remnants"] -= plan["investment"]
        q["active"] = dict(key=key, status="transferring", aid=plan["aid"], revived=[],
                           debit=COST[t - 1], investment=plan["investment"], credits={}, pending={},
                           progress=dict(deaths=[], withdrawn=[], personal_kills=0))
    else:
        assert a and a["key"] == key
        if event not in ("interrupted", "entry_fault", "control"):
            assert a["status"] == "running"
        if event in ("entry_fault", "control"):
            assert a["status"] == "transferring"
            a["status"] = "technical_hold" if event == "entry_fault" else "running"
        elif event in ("pending", "confirm"):
            token, amount = args["token"], args["amount"]
            assert token == SOURCE and integer(amount, 1) and amount == 2 and token not in a["credits"]
            if event == "pending":
                assert token not in a["pending"]
                a["pending"][token] = amount
            else:
                assert a["pending"].pop(token) == amount
                a["credits"][token] = amount
                q["remnants"] += amount
        elif event == "target":
            # Two designated Purge slots in this test. A guard has already
            # replaced slot 2 without credit. Late evidence for generation 1 loses.
            assert plan["objective"] == "purge" and args["event_type"] == "death"
            pack, group, slot, generation = args["identity"]
            assert all(integer(n, 1) for n in args["identity"])
            assert (pack, group, slot, generation) in ((1, 1, 1, 1), (1, 1, 2, 2))
            assert args["source"] in ("player", "fall", "other")
            prefix = f"{pack}/{group}/{slot}/"
            assert not any(d.startswith(prefix) for d in a["progress"]["deaths"])
            a["progress"]["deaths"].append(prefix + str(generation) + "/" + args["source"])
            a["progress"]["personal_kills"] += int(args["source"] == "player")
        elif event == "fall":
            assert a["aid"] and args["token"] not in a["revived"]
            if args["safe"]:
                a["aid"] -= 1
                a["revived"].append(args["token"])
            else:
                a["status"] = "technical_hold"
        elif event in ("sealed", "failed", "abandoned", "interrupted"):
            settle(q, event, pool, **args)
        else:
            raise ValueError(event)
    q["revision"] += 1
    return reload_copy(q)


def settle(q, result, pool, *, evidence=None, replace=False, promote=False):
    a, plan = q["active"], q["plan"]
    site, t = plan["site"], plan["tier"]
    if result != "sealed":
        assert evidence is None
    if result == "failed":
        assert not a["aid"]  # This fixture tests exhaustion only.
    if result == "interrupted":
        assert a["status"] == "technical_hold"
    bonus, receipt, awards = 0, None, []
    if result == "sealed":
        validate_terminal(q, evidence)
        q["cleared"] = [s for s in NODES if s == site or s in q["cleared"]]
        q["unlocked"] = unlocked(NODES, set(q["cleared"]))
        bonus = 6  # Issue 42 offline fixture
        q["remnants"] += bonus
        # Boolean test draws only. Both may hit on the same success.
        for dest, hit in ((t, replace), (t + 1, promote)):
            if hit and 2 <= dest <= 5 and available(pool, dest, q["cleared"]):
                awards.append(dest)
                q["tickets"][dest - 2] += 1
        item, count = outcome(plan["quote"], 99)
        receipt = dict(item=item, quantity=count, draw=99, status="unconfirmed", confirmed=0, closed=True)
    kills = evidence["personal_kills"] if result == "sealed" else a["progress"]["personal_kills"]
    row = dict(key=a["key"], site=site, tier=t, objective=plan["objective"], variant=plan["variant"],
               comparison=plan["comparison"], accepted=q["accepted"][site], layout_index=plan["layout_index"],
               result=result, debit=a["debit"], awards=awards,
               investment=a["investment"], earned=sum(a["credits"].values()), pending=a["pending"],
               bonus=bonus, receipt=receipt, personal_kills=kills, observed=evidence or a["progress"])
    q["history"].append(row)
    if len(q["history"]) > 32:
        earlier = q["history"].pop(0)
        if earlier["pending"] or (earlier["receipt"] or {}).get("status") == "unconfirmed":
            q["unresolved"].append(earlier)
    q["stats"][result] += 1
    q["points"] = sum(q["stats"]["sealed"] >= n for n in MILESTONES)
    q["stats"]["personal_kills"] += kills
    del q["offers"][site]
    del q["accepted"][site]
    q["active"] = q["plan"] = None


def proof(p):
    # Synthetic engine evidence for the route replayed in check_atlas. Speed is not a win gate.
    plan = p["plan"]
    route = plan["route"]["plan"]
    deaths = route["minimum_target_deaths"]
    return dict(key=p["active"]["key"], accepted=p["accepted"][plan["site"]], route_sha256=route["route_sha256"],
                resolved_sha256=route["resolved_sha256"], resolved=route["pack_count"],
                goals_met=True, outstanding=0, replacements=0, dependents=0, departures=0,
                recovering=False, cleanup_complete=True, deaths=deaths,
                withdrawn=route["max_withdrawals"], contacts=None, personal_kills=deaths - 1,
                active_ms=None, elapsed_ms=None, boss_requests=0)


def validate_terminal(p, evidence):
    """Require the full route accounting. Optional measurements never gate a legitimate win."""
    expected = proof(p)
    plan = p["plan"]["route"]["plan"]
    for k in ("deaths", "withdrawn", "personal_kills"):
        assert integer(evidence[k])
    assert evidence["deaths"] >= plan["minimum_target_deaths"]
    assert evidence["withdrawn"] <= plan["max_withdrawals"]
    assert evidence["deaths"] + evidence["withdrawn"] == plan["planned_primaries"]
    progress = p["active"]["progress"]
    non_player = len(progress["deaths"]) - progress["personal_kills"]
    assert progress["personal_kills"] <= evidence["personal_kills"] <= evidence["deaths"] - non_player
    # Footage annotations are imported separately. Never infer contacts from the event ledger.
    for k in ("active_ms", "elapsed_ms"):
        assert evidence[k] is None or integer(evidence[k])
    if evidence["active_ms"] is not None:
        assert evidence["elapsed_ms"] is not None and evidence["active_ms"] <= evidence["elapsed_ms"]
    if evidence["elapsed_ms"] is not None:
        assert evidence["elapsed_ms"] < p["plan"]["test_limit_s"] * 1000
    for k in ("deaths", "withdrawn", "personal_kills", "active_ms", "elapsed_ms"):
        expected[k] = evidence[k]
    same(evidence, expected, "synthetic terminal evidence")


def perform(p, event, **args):
    if "key" not in args:
        args["key"] = ["ordinary", p["epoch"], p["last_id"]]
    return apply(p, event, revision=p["revision"], **args)


def blocked(p, event, **args):
    original = deepcopy(p)
    try:
        perform(p, event, **args)
    except (KeyError, ValueError, AssertionError):
        assert p == original
        return
    raise AssertionError(f"unexpected {event}")


def start(p, key, pool, stake=0):
    current = dict(fixture(CARDS[key], "base"), investment=stake)
    saved = perform(p, "preview", current=current)
    assert review(saved, current, pool) == key
    return perform(perform(saved, "open", pool=pool, current=current, confirmed=stake), "control")


def win(p, pool, **draws):
    return perform(p, "sealed", pool=pool, evidence=proof(p), **draws)


def recovery(p, pool):
    one, two, three, four, five = KEYS
    assert p["tickets"] == [0, 0, 0, 0]
    assert source(p, pool, 3) == {one}
    for missing in KEYS[:3]:
        assert not source(p, pool - {missing}, 3)
    # Free I has no stock check. A held II cannot be awarded even on a hit.
    first = start(p, one, pool)
    denied = win(first, pool - {two}, replace=True, promote=True)
    assert not any(denied["tickets"]) and "sunrise" in denied["unlocked"]
    p = win(first, pool, promote=True)
    assert source(p, pool, 3) == {two}
    p = win(start(p, two, pool), pool, replace=True, promote=True)
    assert p["tickets"] == [1, 1, 0, 0] and source(p, pool, 3) == {three}
    for key in (three, four, five):
        p = win(start(p, key, pool), pool, replace=True, promote=True)
    assert p["tickets"] == [1]*4 and p["history"][-1]["awards"] == [5]
    again = win(start(p, five, pool), pool, replace=True, promote=True)
    assert again["tickets"] == p["tickets"] and again["cleared"] == p["cleared"]
    assert again["stats"]["sealed"] == p["stats"]["sealed"] + 1
    p = again
    for _ in range(33):
        p = perform(start(p, one, pool), "abandoned")
    assert len(p["history"]) == 32 and p["cleared"] == again["cleared"] and p["stats"]["abandoned"] >= 33
    assert again["history"][-1] in p["unresolved"]


def writes(before, after):
    old, current = persist(before), persist(after)
    assert before["revision"] + 1 == after["revision"]
    assert restore(old, before["active"] and before["active"]["key"]) == before
    assert restore(current, after["active"] and after["active"]["key"]) == after
    reject(restore, current[:-1])
    reject(restore, canonical(dict(profile=after, sha256=fingerprint(before))))
    # Negative control: even an intact stale copy passes on its own. No trusted witness.
    assert restore(old)["revision"] < restore(current)["revision"]


def migrate_empty(p):
    """No shipped legacy version. Recognise only a validated, empty v2 test profile."""
    if p["schema_version"] == 5:
        check(p)
        return p
    assert p == dict(schema_version=2, graph_revision="alpha-2", epoch=p["epoch"],
                     revision=0, last_id=0, cleared=[], unlocked=new()["unlocked"],
                     plans=[], active=None, history=[],
                     stats=dict(clears=0, failed=0, abandoned=0, interrupted=0, personal_kills=0))
    assert UUID(p["epoch"]) and p["epoch"] != EPOCH
    return dict(new(), revision=1, remnants=0, boss_stock=0)


def test():
    pool = set(KEYS)
    one, two, three = KEYS[:3]
    fresh = new()
    assert not source(fresh, set(), 1) and source(fresh, pool, 1) == {one}
    blocked(fresh, "preview", current=fixture(CARDS[two], "base"))
    p = win(start(fresh, one, pool), pool, promote=True)
    p = win(start(p, two, pool), pool, promote=True)
    assert p["tickets"] == [0, 1, 0, 0]
    # Match the supply walkthrough with one remaining II. No new permission after either loss.
    spare = dict(p, tickets=[1, 1, 0, 0])
    paid = start(spare, three, pool)
    resumed = perform(paid, "fall", token=FALL, safe=True)
    lost = perform(resumed, "failed")
    assert lost["tickets"] == [1, 0, 0, 0] and source(lost, pool, 3) == {two}
    lost = perform(start(lost, two, pool), "abandoned")
    assert lost["tickets"] == [0]*4 and source(lost, pool, 3) == {one}
    root = perform(start(lost, one, pool), "fall", token=FALL, safe=True)
    lost = perform(root, "failed")
    missed = win(start(lost, one, pool), pool)
    assert missed["tickets"] == [0]*4 and source(missed, pool, 3) == {one}
    restored = win(start(missed, one, pool), pool, promote=True)
    assert restored["tickets"] == [1, 0, 0, 0]
    restored = win(start(restored, two, pool), pool, replace=True, promote=True)
    assert restored["tickets"] == [1, 1, 0, 0] and source(restored, pool, 3) == {three}
    # Start issue 42's identical 10-unit tests in a synthetic, already unlocked profile.
    p = dict(p, remnants=10)
    boss_key = ["boss", p["epoch"], p["last_id"] + 1]
    boss = perform(p, "boss_loss", key=boss_key)
    assert boss["boss_stock"] == 0 and boss["tickets"] == p["tickets"] and boss["history"] == p["history"]
    blocked(boss, "boss_loss", key=boss_key)
    current = dict(fixture(CARDS[three], "base"), investment=4)
    saved = perform(p, "preview", current=current)
    assert saved["tickets"] == p["tickets"] and saved["remnants"] == 10
    cancelled = perform(restore(persist(saved)), "cancel")
    assert cancelled["tickets"] == p["tickets"] and cancelled["remnants"] == 10
    other = perform(cancelled, "preview", current=fixture(CARDS[one], "base"))
    assert other["offers"][three[0]] == saved["plan"]
    blocked(other, "preview", current=dict(current, investment=0))
    back = perform(other, "preview", current=current)
    assert back["plan"] == saved["plan"] and back["last_id"] > saved["last_id"]
    for key, val in (("safe_point", None), ("story", False), ("story", None), ("sources", "new"),
                     ("reward_proof", None), ("investment", 0), ("effect_support", None)):
        changed = dict(current, **{key: val})
        reject(validate, saved["plan"], changed)
        blocked(saved, "open", current=changed, pool=pool, confirmed=4)
    blocked(saved, "open", current=current, pool=pool - {three}, confirmed=4)
    blocked(saved, "open", current=current, pool=pool, confirmed=0)
    blocked(dict(saved, remnants=3), "open", current=current, pool=pool, confirmed=4)
    blocked(dict(saved, tickets=[0]*4), "open", current=current, pool=pool, confirmed=4)
    blocked(saved, "open", current=current, pool=pool, confirmed=4, key=boss_key)
    opened = perform(saved, "open", current=current, pool=pool, confirmed=4)
    assert opened["remnants"] == 6 and opened["tickets"] == [0]*4
    writes(saved, opened)
    blocked(opened, "open", current=current, pool=pool, confirmed=4)
    direct = dict(identity=(1, 1, 1, 1), source="player", event_type="death")
    fall = dict(identity=(1, 1, 2, 2), source="fall", event_type="death")
    blocked(opened, "target", **direct)
    blocked(opened, "fall", token=FALL, safe=True)
    fault = perform(opened, "entry_fault")
    blocked(fault, "control")
    assert fault["active"]["aid"] == 1 and fault["tickets"] == [0]*4
    assert perform(fault, "interrupted")["remnants"] == 6
    opened = perform(opened, "control")
    try:
        apply(opened, "pending", revision=saved["revision"], key=opened["active"]["key"],
              token=SOURCE, amount=2)
    except AssertionError:
        assert not opened["active"]["pending"]
    else:
        raise AssertionError("stale writer accepted")
    # A duplicate fall must not consume a second aid even when one remains.
    two_aids = dict(current, aid=2)
    alt = perform(p, "preview", current=two_aids)
    alt = perform(alt, "open", current=two_aids, pool=pool, confirmed=4)
    alt = perform(alt, "control")
    alt = perform(alt, "fall", token=FALL, safe=True)
    assert alt["active"]["aid"] == 1
    blocked(alt, "fall", token=FALL, safe=True)
    blocked(alt, "confirm", key=["ordinary", p["epoch"], 1], token=SOURCE, amount=2)
    orphan = restore(persist(opened))
    assert orphan["active"]["status"] == "technical_hold"
    assert perform(orphan, "interrupted")["tickets"] == [0]*4
    blocked(opened, "pending", token=SOURCE, amount=999)
    pending = perform(opened, "pending", token=SOURCE, amount=2)
    assert pending["remnants"] == 6
    blocked(pending, "pending", token=SOURCE, amount=2)
    blocked(pending, "confirm", key=["ordinary", p["epoch"], 1], token=SOURCE, amount=2)
    for token in ("withdrawn", "missing", "other-run"):
        blocked(pending, "confirm", token=token, amount=2)
    earned = perform(pending, "confirm", token=SOURCE, amount=2)
    writes(pending, earned)
    crash = perform(restore(persist(earned)), "interrupted")
    assert crash["remnants"] == 8 and crash["tickets"] == [0]*4 and crash["points"] == p["points"]
    assert crash["history"][-1]["receipt"] is None
    pending_crash = perform(restore(persist(pending)), "interrupted")
    assert pending_crash["remnants"] == 6 and pending_crash["history"][-1]["pending"] == {SOURCE: 2}
    for cause in ("disappearance", "withdrawn", "replacement", "cleanup"):
        blocked(earned, "target", **dict(direct, event_type=cause))
    blocked(earned, "target", **dict(fall, identity=(1, 1, 2, 1)))
    active = perform(perform(earned, "target", **direct), "target", **fall)
    assert active["remnants"] == 8
    assert len(active["active"]["progress"]["deaths"]) == 2
    assert active["active"]["progress"]["personal_kills"] == 1
    blocked(active, "target", **direct)
    blocked(active, "target", **dict(fall, source="player"))
    blocked(active, "failed")
    blocked(active, "confirm", token=SOURCE, amount=2)
    held = perform(active, "fall", token=FALL, safe=False)
    assert held["active"]["status"] == "technical_hold" and held["active"]["aid"] == 1
    blocked(held, "failed")
    blocked(held, "sealed", evidence=proof(held))
    interrupted = perform(held, "interrupted")
    assert interrupted["remnants"] == 8 and interrupted["history"][-1]["result"] == "interrupted"
    revived = perform(active, "fall", token=FALL, safe=True)
    assert revived["active"] == dict(active["active"], aid=0, revived=[FALL])
    assert revived["plan"] == active["plan"] and revived["remnants"] == 8
    assert revived["plan"]["build_options"] == current["build_options"]
    blocked(revived, "fall", token=FALL, safe=True)
    blocked(revived, "confirm", token=SOURCE, amount=2)
    deadline = revived["plan"]["test_limit_s"] * 1000
    assert perform(revived, "sealed", pool=pool, evidence=dict(proof(revived), elapsed_ms=deadline-1))
    for bad in (dict(outstanding=1), dict(replacements=1), dict(goals_met=False), dict(dependents=1),
                dict(departures=1), dict(recovering=True), dict(cleanup_complete=False), dict(elapsed_ms=deadline),
                dict(resolved=7), dict(boss_requests=1), dict(contacts=320), dict(personal_kills=320),
                dict(withdrawn=1), dict(key=boss_key), dict(route_sha256="changed"),
                dict(resolved_sha256="changed"), dict(accepted="stale")):
        blocked(revived, "sealed", evidence=dict(proof(revived), **bad))
    for result in ("failed", "abandoned"):
        loss = perform(revived, result)
        assert loss["remnants"] == 8 and loss["tickets"] == [0]*4 and loss["boss_stock"] == 1
        assert loss["history"][-1]["earned"] == 2 and loss["history"][-1]["receipt"] is None
        blocked(loss, "sealed", evidence=proof(revived))
        blocked(loss, result)
        assert source(loss, pool, 3) == {one}
    again = win(start(loss, one, pool), pool, promote=True)
    second_loss = perform(start(again, two, pool), "abandoned")
    assert second_loss["tickets"] == [0]*4
    recovery(second_loss, pool)
    sealed = win(revived, pool, replace=True, promote=True)
    fast = dict(proof(revived), active_ms=1, elapsed_ms=1)  # Boundary test only.
    assert perform(revived, "sealed", pool=pool, evidence=fast)["remnants"] == 14
    writes(revived, sealed)
    assert sealed["remnants"] == 14 and sealed["tickets"] == [0, 1, 1, 0]
    assert sealed["history"][-1]["bonus"] == 6 and sealed["boss_stock"] == 1
    blocked(sealed, "sealed", evidence=proof(revived))
    blocked(sealed, "failed")
    blocked(sealed, "open", current=current, pool=pool, confirmed=4)
    for status, count in (("refused", 0), ("unconfirmed", 1), ("confirmed", 3), ("not_sent", 0)):
        receipt = deepcopy(sealed)
        receipt["history"][-1]["receipt"].update(status=status, confirmed=count)
        receipt["revision"] += 1
        receipt = reload_copy(receipt)
        assert receipt["remnants"] == 14 and receipt["tickets"] == sealed["tickets"]
        blocked(receipt, "sealed", evidence=proof(revived))
        receipt["history"][-1]["receipt"]["closed"] = False
        reject(check, receipt)
    for bad in (dict(schema_version=4), dict(schema_version=6), dict(graph_revision="alpha-4"),
                dict(points=99), dict(tickets=[0, -1, 0, 0]),
                dict(remnants=True), dict(unlocked=list(NODES)), dict(cleared=["icemoor"]),
                dict(history=sealed["history"] * 2)):
        reject(check, dict(sealed, **bad))
    reject(restore, b'{"schema_version":3,"schema_version":4}')
    legacy = dict(schema_version=2, graph_revision="alpha-2", epoch="155a125d-03cf-4897-8430-e5f061d8b036",
                  revision=0, last_id=0, cleared=[], unlocked=fresh["unlocked"], plans=[], active=None,
                  history=[], stats=dict(clears=0, failed=0, abandoned=0, interrupted=0, personal_kills=0))
    migrated = migrate_empty(legacy)
    assert migrate_empty(migrated) == migrated and not migrated["remnants"]
    reject(migrate_empty, dict(legacy, plans=[saved["plan"]]))
    reject(migrate_empty, dict(legacy, cleared=["unknown"]))
    doc = (DESIGN / "profile-schema.md").read_text(encoding="utf-8")
    examples = re.findall(r"```json\n(.*?)\n```", doc, re.S)
    assert [json.loads(s, object_pairs_hook=unique) for s in examples] == [
        fresh, revived["active"], sealed["history"][-1]["receipt"]]
    print("Last III spent, II lost again, I to V recovered. Failure/abandon 8, seal 14.")
    print("Blocked starts, revival, stale events, receipts, migration and recovery simulations passed.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    test()
