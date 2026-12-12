"""Join one reviewed generation of offline Starpath drafts. No runtime approval path."""
from collections import Counter
from copy import deepcopy
from itertools import combinations, product
import json
from math import pi, sin
from pathlib import Path
from tempfile import TemporaryDirectory

from progression_objectives import ROUTES, check, digest, validate


FIXTURES = Path(__file__).resolve().parent / "fixtures/pr46"
VERSIONS = {"objectives": 5, "tiers": 4, "modifiers": 4, "rewards": 4, "tilesets": 4, "atlas": 5}
# Canonical content after reconstructing only the two documented fixture excerpts.
# This also checks exact key sets and JSON types, including false vs 0 and unknown approvals.
REVIEWED = {
    "objectives": "b11d3f75b34230f5455a51f0c739f1f21b963a151fced726becfd21682e25800",
    "tiers": "1f2ecd36b84a8b1d58b8f24987e05fd4b0386506867eeb07a0171ff8b6408d0d",
    "modifiers": "d1cd02ecbb0aad8e5e413c37bcaa8464786ff9b3ad95c2ab948ee18901617311",
    "rewards": "cffc38c6f4bcf171d66eff7d39125d93c74a8d81c6f005d759eb15c26448dfb2",
    "tilesets": "6ac72562774ff54fa6f9239291462060da5d20fd5a579b61b7900dc822cb44a8",
    "atlas": "bf94cbf064918080a2539ad1ae3a43c4ae79d335f95a4215e144412052cb9db8",
    "progression": "d6d871511a089d3474776c6cd71ef5833df1b34dd48310f87dbbf67f7fcae609",
}


def load(path):
    def unique(pairs):
        result = dict(pairs)
        check(len(result) == len(pairs), f"duplicate key in {path}")
        return result

    def invalid(value):
        raise ValueError(f"invalid number {value} in {path}")

    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique, parse_constant=invalid)


def present(path):
    try:
        path.lstat()
    except FileNotFoundError:
        return False
    check(path.is_file(), f"invalid draft path {path}")
    return True


def read_set(root, strict=False, fixtures=FIXTURES):
    names = {name for name in VERSIONS if present(root / f"{name}.json")}
    check(names == VERSIONS.keys() or (not names and not strict),
          f"need complete upstream drafts, missing {sorted(VERSIONS.keys() - names)}")
    directory = root if names else fixtures
    data = {k: load(directory / f"{k}.json") for k in VERSIONS}
    for name, version in VERSIONS.items():
        doc = data[name]
        check(type(doc) is dict and type(doc.get("schema_version")) is int and doc["schema_version"] == version,
              f"expected {name} v{version}")
    return data, not names


def routes(data, fixture):
    obj, tiers = data["objectives"], data["tiers"]
    packs, plans = validate(obj, fixture)
    shared = tiers["shared"]
    for field in ("setup", "guard", "terminal", "contacts"):
        if fixture:
            check(field not in shared, "unexpected fixture shared field")
            shared[field] = obj["shared"][field]
        check(shared[field] == obj["shared"][field], field)
    for (kind, variant), plan, row in zip(ROUTES, plans, tiers["routes"], strict=True):
        projected = {k: v for k, v in plan.items() if k not in ("role_counts", "fixture_draw")}
        if fixture:
            check(set(row) == {"id", "variant", "route_sha256", "resolved_sha256"}, "tier excerpt")
            row.update({k: v for k, v in projected.items() if not k.endswith("_sha256")})
        check(digest(row) == digest(dict(id=kind, variant=variant, **projected)),
              f"tier plan or digest {kind}/{variant}")
    return packs, dict(zip(ROUTES, plans, strict=True))


def contract(data, progression, awards, scale):
    obj, tiers, mods, rewards, tiles, atlas = (data[k] for k in VERSIONS)
    route, entry = atlas["route"], atlas["admission"]
    shared, draw = tiers["shared"], obj["elite_draw"]
    terminal, survey = shared["terminal"], tiles["survey"]
    for section in (obj["admission"], shared, tiles["admission"], route):
        check(section["minimum_active_s"] == 300 and section["contact_ceiling"] is None, "active target")
    for section in (obj["admission"], draw, shared, tiles["admission"], rewards, progression):
        check(section["live_allowlist"] == [], "approval in withheld draft")
    check(atlas["live_approvals"] == [] and atlas["graph_revision"] == "alpha-5"
          and route["scope"] == "offline_trials_only" and atlas["status"] == tiles["status"] == "pending_playtest"
          and all(doc["status"] == "hold_for_live_verification" for doc in (obj, tiers, mods, rewards)),
          "offline holds")
    check(survey["live_entry_approved"] is False and survey["safe_return"] == survey["floor_clearance"] == "hold"
          and tiles["admission"]["actual_faced"] is tiles["admission"]["actual_active_s"] is None,
          "site survey")
    check(shared["storage"] == tiles["admission"]["storage"] == rewards["progression_storage"]
          == "external_profile_only" and atlas["field"] == obj["example_field"] == shared["field"]
          == rewards["field"] == tiles["field"] == "RoguelikeField", "storage or field")
    check(route["draw"] == shared["draw"] == dict(revision=draw["revision"], mode="effect", seed=draw["fixture_seed"])
          == dict(revision="ink.3", mode="effect", seed=17) and draw["status"] == "withheld", "draw")
    check(entry == dict(new_run_cost_by_tier=[0, 1, 1, 1, 1], stock="ordinary_by_tier",
          debit="valid_new_opening_once", last_ticket_loss="earn_from_below", investment="separate_optional",
          revival="same_run_near_encounter", boss_stock="independent", ticket_yield=None, aid_limit=None)
          and entry["new_run_cost_by_tier"] == [t["entry_tickets"] for t in tiers["tiers"]], "admission")
    check(terminal["clear"] == route["terminal"] == rewards["trigger"] == "last_objective_and_confirmed_departures"
          and route["kind"] == rewards["scope"] == terminal["kind"] == "ordinary"
          and route["settlement_identity"] == rewards["settlement_identity"] == terminal["settlement_identity"]
          == ["kind", "run"] and rewards["requests_per_run"] == terminal["max_delivery_intents_per_clear"] == 1
          and rewards["requests_per_encounter"] == rewards["boss_requests"] == route["final_boss_count"] == 0
          and rewards["invalid_offer"] == mods["selection"]["on_stale"] == mods["selection"]["on_empty"]
          == "withhold_chronicle", "ordinary settlement")
    check(rewards["revision"] == route["reward_revision"] == tiles["admission"]["reward_revision"] == "overlap.2"
          and rewards["delivery_mode"] is None and rewards["earning_trial"] == dict(
              status="unapproved", arm="C", predicate="sweep_group_or_hunt_group_or_pack_pact",
              credit_identity=["kind", "run", "threshold_pct"], thresholds_pct=list(awards["C"]),
              increments=list(awards["C"].values()), marks_per_unit=scale["C"], seal_bonus=None),
          "retained credits or delivery")
    for name, doc in (data | {"progression": progression}).items():
        check(digest(doc) == REVIEWED[name], f"unreviewed {name} content or mixed generation")


def tier_grid(tiers, mods):
    setup = tiers["shared"]["setup"]
    limits = mods["limits"]
    grid = {}
    for row in tiers["tiers"]:
        t = row["tier"]
        axes = []
        for slot, field in (("prefix", "radius_m"), ("suffix", "spread_m")):
            values = {}
            for mod in mods["modifiers"]:
                if mod["slot"] == slot:
                    for value in mod["values_by_tier"][t-1]:
                        check(mod["set"] == field and value not in values
                              and limits[field][0] <= value <= limits[field][1], "tier modifier axis")
                        values[value] = mod["id"]
            check(int(bool(values)) == row[slot+"es"], "affix count")
            axes.append(values or {setup[field]: None})
        for r, s in sorted(product(*axes)):
            affixes = [axes[0][r], axes[1][s]]
            if affixes in mods["selection"]["excluded_pairs"]:
                continue
            if (r-s >= limits["min_radius_minus_spread_m"] and r+s <= limits["max_radius_plus_spread_m"]
                    and 2*s*sin(pi/setup["wave_size"]) >= limits["min_member_chord_m"]):
                risk, = [label for label, cells in mods["risk"].items() if [t, r, s] in cells]
                grid[t, r, s] = (affixes, risk)
    for risk, rows in mods["risk"].items():
        check([list(k) for k, v in grid.items() if v[1] == risk] == rows, "risk partition")
    check(len(grid) == 12, "legal layouts")
    return grid


def quote(rewards, tier, trial, edition, family):
    group = rewards["families"][family]
    check(group["review"] == edition, "family")
    row, = [w for w in rewards["weights_pct"] if (w["tier"], w["band"], w["risk"]) ==
            (trial["tier"], tier["reward_band"], trial["risk"])]
    odds = row[trial["objective"]]
    names = group["items"] * (3 if edition == "material" else 1)
    outcomes = list(zip(names, group["counts"], odds, strict=True))
    check(len(outcomes) == 3 and sum(odds) == 100 and min(odds) > 0, "quote")
    return dict(edition=edition, family=family, band=row["band"], risk=row["risk"],
                mode=rewards["delivery_mode"], outcomes=outcomes)


def choices(data, packs, plans, progression):
    atlas, tiles, rewards = data["atlas"], data["tilesets"], data["rewards"]
    grid = tier_grid(data["tiers"], data["modifiers"])
    nodes = {n["site"]: n for n in atlas["nodes"]}
    sites = {s["id"]: s for s in tiles["sites"]}
    offers = {c["site"]: c for c in rewards["ordinary_cards"]}
    check(nodes.keys() == sites.keys() == offers.keys() and len(nodes) == 7
          and sum(len(n["after_any"]) for n in nodes.values()) == 8, "Atlas topology")
    cards, retreat = {}, {}
    survey = tiles["survey"]
    for site, node in nodes.items():
        record, offer = sites[site], offers[site]
        trial, landing = record["trial"], record["landing"]
        t, kind, risk = (trial[k] for k in ("tier", "objective", "risk"))
        tier = data["tiers"]["tiers"][t-1]
        check(all(nodes[p]["tier"] == t-1 for p in node["after_any"])
              and bool(node["after_any"]) == (t > 1), "unreachable node")
        check(node["region"] == record["region"] and landing["confirmed_transform"] is None
              and landing["first_arrival"] == "hold" and record["hold"].strip(), "landing")
        check(all(node[k] == offer[k] == trial[k] for k in ("tier", "objective", "risk")), "site mismatch")
        pairs = [[r, s] for (level, r, s), (_, label) in grid.items() if level == t and label == risk]
        check(pairs and pairs == trial["radius_spread_m"] == node["radius_spread_m"], "site layouts")
        for r, s in pairs:
            retreat[site, r, s] = trial["playable_radius_estimate_m"] - r - s - survey["opening_retreat_m"]
        reach = max(max(map(sum, pairs)), survey["replacement_max_m"] + survey["replacement_error_probe_m"])
        check(trial["survey_radius_m"] == trial["playable_radius_estimate_m"] + reach
              + survey["request_drift_m"] + survey["pursuit_m"], "survey radius")
        variants = [v for k, v in plans if k == kind]
        check(variants == node["variants"] == [s["variant"] for s in trial["schedules"]], "variants")
        for schedule in trial["schedules"]:
            variant = schedule["variant"]
            check(schedule["site_approval"] == "hold"
                  and schedule["reward_proof"] == {"material": None, "socket": None}, "schedule holds")
            plan = plans[kind, variant]
            for edition, family in node["editions"].items():
                check(family == offer[edition], "site reward")
                for i, (r, s) in enumerate(pairs):
                    key = site, variant, edition, i
                    affixes, label = grid[t, r, s]
                    price = quote(rewards, tier, trial, edition, family)
                    check(key not in cards and label == price["risk"] == risk, "layout risk")
                    cards[key] = dict(key=key, tier=t, objective=kind, cost=tier["entry_tickets"],
                                      layout=[r, s], affixes=affixes, quote=price, site_revision=digest(record),
                                      draw=atlas["route"]["draw"], plan=plan, roster=packs[kind, variant],
                                      builds=digest(progression["builds"]), graph=atlas["graph_revision"])
    check([len({key[:n] for key in cards}) for n in (2, 3, 4)] == [14, 28, 48], "selection count")
    check(Counter(c["quote"]["risk"] for c in cards.values()) == {"standard": 32, "higher": 16}, "risks")
    check(retreat["stone_altar", 16, 10] == -2 and retreat["stonemire", 16, 10] == -1
          and [sum(m >= d for m in retreat.values()) for d in range(5)] == [7, 4, 3, 1, 1], "retreat hold")
    return cards


def accepted(saved, current, receipts):
    """A comparison receipt stays separate from the two visible copies of a site offer."""
    return (digest(saved) == digest(current) == receipts.get(current["key"][0])
            and digest(current["roster"]) == current["plan"]["resolved_sha256"])


def acceptance_tests(cards, nodes):
    # Isolate one change at a time. Even a fresh quote with the same odds cannot replace a saved selection.
    charges = Counter()
    swaps = 0
    receipts = {}
    for key, card in cards.items():
        site, variant, edition, i = key
        receipts[site] = digest(card)
        saved = json.loads(json.dumps(card))
        check(accepted(saved, card, receipts), "selection round trip")
        charges[i, card["cost"]] += 1
        for other, alternative in cards.items():
            if key[:3] == other[:3] and key != other:
                check(card["quote"] == alternative["quote"] and not accepted(saved, alternative, receipts)
                      and not accepted(alternative, alternative, receipts), "ordered layout swap")
                swaps += 1
        for change in ({"quote": card["quote"] | {"mode": "ground"}}, {"roster": card["roster"][::-1]},
                       {"draw": card["draw"] | {"seed": 18}}, {"cost": 2},
                       {"key": (site, variant, edition, False)},
                       *({"plan": card["plan"] | {field: None}} for field in
                         ("route_sha256", "resolved_sha256", "fixture_draw"))):
            altered = card | change
            check(not accepted(altered, altered, receipts), "stale selection")
    check(len(receipts) == 7 and swaps == 48 and charges == {(0, 0): 8, (0, 1): 20, (1, 1): 16, (2, 1): 4},
          "choice and debit matrix")

    def source(cleared, target, stock, pool):
        for tier in range(target, 0, -1):
            options = {k for k in pool if cards[k]["tier"] == tier and
                       (tier == 1 or cleared.intersection(nodes[k[0]]["after_any"]))}
            if not options or tier == 1 or stock.get(tier):
                return options

    roots = {"stone_altar", "stonemire"}
    for cleared, target in ((set(), 1), (set(nodes), 5)):
        for held in (set(), {"stone_altar"}, {"stonemire"}, roots):
            pool = {key for key in cards if key[0] not in held}
            found = source(cleared, target, {}, pool)
            check({k[0] for k in found} == roots-held and len(found) == 4*(2-len(held)), "free source")
        check(not source(cleared, target, {}, set()), "empty approvals")
    print("7 sites, 8 edges, 48 held choices, 48 ordered swaps rejected. Debits", dict(charges))
    print("Fresh I and depleted V tested with each free source held, both held and neither held.")


def rejects(test, label):
    try:
        test()
    except ValueError:
        return
    raise ValueError(f"accepted invalid {label}")


def excerpts(data):
    """Make isolated test inputs without reading upstream fixtures when the checkout is complete."""
    result = deepcopy(data)
    obj, tiers = result["objectives"], result["tiers"]
    for row in obj["objectives"] + obj["alternates"]["routes"]:
        del row["plan"]
    for field in ("setup", "guard", "terminal", "contacts"):
        del tiers["shared"][field]
    tiers["routes"] = [{k: row[k] for k in ("id", "variant", "route_sha256", "resolved_sha256")}
                       for row in tiers["routes"]]
    return result


def negative_tests(complete, progression, awards, scale):
    """Exercise both file selection paths even in an isolated checkout."""
    mutations = {
        "objectives": {"schema_version": 4, "admission.live_allowlist": ["live"], "elite_draw.live_allowlist": [1],
                       "shared.setup.wave_size": 24, "shared.setup.next_wave_at": 2, "shared.setup.track_reserve": 15,
                       "shared.contacts.actual_active_s": 300, "shared.guard.max_replacements": 47,
                       "shared.terminal.boss_count": 1, "shared.stops.0": "timeout", "elite_draw.fixture_seed": 18,
                       "objectives.1.schedule.0.0.1": "fork", "groups.squad.members.2": "bola"},
        "tiers": {"schema_version": 3, "shared.live_allowlist": [1], "shared.contact_ceiling": 300,
                  "tiers.0.entry_tickets": 1, "routes.1.route_sha256": "old", "routes.3.resolved_sha256": "old"},
        "modifiers": {"schema_version": 3, "risk.higher.3.2": 12, "selection.requires_dynamic_occupancy": False,
                      "selection.on_empty": "reroll", "live_approvals": [1]},
        "tilesets": {"schema_version": 2, "admission.reward_revision": "overlap.1", "admission.live_allowlist": [1],
                     "survey.live_entry_approved": True, "survey.floor_clearance": "open", "survey.safe_return": "ok",
                     "sites.0.landing.confirmed_transform": {}, "sites.1.landing.first_arrival": "open",
                     "sites.4.trial.schedules.1.site_approval": "pass", "sites.3.trial.risk": "higher",
                     "sites.5.trial.schedules.0.reward_proof.socket": True, "sites.6.trial.radius_spread_m.2.1": 12},
        "rewards": {"revision": "overlap.1", "live_allowlist": [1], "delivery_mode": "inventory",
                    "earning_trial.seal_bonus": 6, "earning_trial.increments.3": 3, "boss_requests": False,
                    "ordinary_cards.2.risk": "higher", "weights_pct.6.purge.2": 9},
        "atlas": {"schema_version": 3, "graph_revision": "alpha-4", "route.scope": "live",
                  "route.draw.revision": "ink.2", "route.contact_ceiling": 300, "route.draw.mode": "formation",
                  "pacing_target.wave_gap_ms": 1999, "admission.last_ticket_loss": "refund",
                  "admission.ticket_yield": 1, "admission.aid_limit": 1, "live_approvals": [1],
                  "nodes.6.radius_spread_m.2.1": 9, "nodes.2.editions.material": "scale"},
    }
    with TemporaryDirectory() as folder:
        root = Path(folder)
        fixtures = root / "fixtures"
        fixtures.mkdir()
        for name, doc in excerpts(complete).items():
            (fixtures / f"{name}.json").write_text(json.dumps(doc), encoding="utf-8")
        rejects(lambda: read_set(root, strict=True), "absent checkout")
        partial = 0
        for size in range(1, len(VERSIONS)):
            for subset in combinations(VERSIONS, size):
                for name in subset:
                    (root / f"{name}.json").write_text(json.dumps(complete[name]), encoding="utf-8")
                rejects(lambda: read_set(root), subset)
                partial += 1
                for name in subset:
                    (root / f"{name}.json").unlink()

        def verify():
            drafts, fixture = read_set(root, fixtures=fixtures)
            routes(drafts, fixture)
            contract(drafts, progression, awards, scale)

        count = 0
        for directory in (fixtures, root):
            if directory == root:
                for name, doc in complete.items():
                    (root / f"{name}.json").write_text(json.dumps(doc), encoding="utf-8")
                mutations["objectives"].update({"objectives.0.plan.fixture_draw.1.1": 1,
                                               "objectives.1.plan": None, "objectives.2.plan.pacts": 13,
                                               "alternates.routes.0.plan.route_sha256": "old",
                                               "alternates.routes.1.plan.resolved_sha256": "old"})
            verify()
            for name, cases in mutations.items():
                file = directory / f"{name}.json"
                original = load(file)
                for path, value in cases.items():
                    altered = deepcopy(original)
                    obj = altered
                    *parts, last = [int(k) if k.isdigit() else k for k in path.split(".")]
                    for part in parts:
                        obj = obj[part]
                    obj[last] = value
                    file.write_text(json.dumps(altered), encoding="utf-8")
                    rejects(verify, f"{directory.name} {name}.{path}")
                    count += 1
                file.write_text(json.dumps(original), encoding="utf-8")
            file = directory / "atlas.json"
            before = file.read_bytes()
            for text in ("{", '{"schema_version":3,"schema_version":5}', '{"schema_version":NaN}'):
                file.write_text(text, encoding="utf-8")
                rejects(verify, "malformed file")
            file.write_bytes(before)
    print(f"Rejected {partial} partial sets, {count} fixture/checkout mutations and six malformed inputs.")


def compare_drafts(root, progression, awards, scale, strict=False):
    data, fixture = read_set(root, strict)
    print("Upstream:", "FIXTURES pr46" if fixture else "complete checkout")
    packs, plans = routes(data, fixture)
    contract(data, progression, awards, scale)
    for key, plan in plans.items():
        print(*key, "proof units", ROUTES[key][1], "route", plan["route_sha256"], "resolved", plan["resolved_sha256"])
    cards = choices(data, packs, plans, progression)
    acceptance_tests(cards, {n["site"]: n for n in data["atlas"]["nodes"]})
    negative_tests(data, progression, awards, scale)
    return data, packs, cards
