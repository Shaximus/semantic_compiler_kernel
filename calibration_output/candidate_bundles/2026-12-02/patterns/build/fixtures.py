"""Deterministic public mathematical and synthetic-fixture checks.

Functions establish their returned values under the declared public inputs.
They do not validate symbolic causation or execute natural-language policies.
"""
from __future__ import annotations

import datetime
import itertools
import re
from fractions import Fraction

import sources as S

PERMISSIONS = ("GRANTED", "DENIED", "UNKNOWN", "NOT_REQUIRED")

def digital_root(n: int) -> int:
    return 0 if n == 0 else 1 + (n - 1) % 9


def reduce_keep_masters(n: int) -> int:
    while n > 9 and n not in (11, 22, 33):
        n = sum(int(c) for c in str(n))
    return n


def balance_puzzle() -> dict:
    a, b = S.PUZZLE["star+square"], S.PUZZLE["star+square+diamond"]
    diamond = b - a
    witnesses = [(s, a - s) for s in (1, 3, Fraction(5, 2))]
    assert all(s + q == a and s + q + diamond == b for s, q in witnesses)
    return {"diamond": diamond, "two_diamonds": 2 * diamond, "star_and_square_individually": "UNDETERMINED",
            "witnesses_same_totals_different_parts": [[str(s), str(q)] for s, q in witnesses]}


def birth_number_groups() -> dict:
    computed = {g: [d for d in range(1, 32) if digital_root(d) == g] for g in range(1, 10)}
    return {"rule_tested": "group = digital root of the day of month", "matches_card": computed == S.BIRTH_GROUPS,
            "days_covered": sum(len(v) for v in computed.values()), "group_sizes": [len(computed[g]) for g in range(1, 10)]}


def pythagorean_letter_map() -> dict:
    computed = {g: "".join(ch for i, ch in enumerate("ABCDEFGHIJKLMNOPQRSTUVWXYZ", start=1) if 1 + (i - 1) % 9 == g)
                for g in range(1, 10)}
    return {"rule_tested": "value = 1 + ((alphabet position - 1) mod 9)", "matches_card": computed == S.PYTHAGOREAN_ROWS}


def life_path_methods() -> dict:
    def grouped(y, m, d, red):
        return red(red(m) + red(d) + red(y))

    def straight(y, m, d, red):
        return red(sum(int(c) for c in f"{m}{d}{y}"))

    def calculator(y, m, d, red):
        return red(m + d + y)

    day, end = datetime.date(1900, 1, 1), datetime.date(2099, 12, 31)
    total = agree_full = differ_master = 0
    first_difference = None
    while day <= end:
        y, m, d = day.year, day.month, day.day
        total += 1
        agree_full += len({f(y, m, d, digital_root) for f in (grouped, straight, calculator)}) == 1
        if len({f(y, m, d, reduce_keep_masters) for f in (grouped, straight, calculator)}) > 1:
            differ_master += 1
            first_difference = first_difference or day.isoformat()
        day += datetime.timedelta(days=1)
    y, m, d = S.SYNTHETIC_DATE["date"]
    example = [f(y, m, d, digital_root) for f in (grouped, straight, calculator)]
    return {"dates_checked": total, "range": "1900-01-01..2099-12-31",
            "three_methods_agree_under_full_reduction": agree_full, "always_agree": agree_full == total,
            "master_number_convention": "11, 22 and 33 are not reduced at any step (declared comparison convention)",
            "dates_where_methods_differ_under_that_convention": differ_master, "first_such_date": first_difference,
            "synthetic_example": {"kind": S.SYNTHETIC_DATE["kind"], "date": [y, m, d], "results": example},
            "synthetic_example_methods_agree": len(set(example)) == 1}


def _is_single_cycle(edges) -> bool:
    nxt = dict(edges)
    if len(nxt) != len(edges) or set(nxt) != set(nxt.values()):
        return False
    start = node = next(iter(nxt)); seen = 0
    while True:
        node = nxt[node]; seen += 1
        if node == start:
            return seen == len(nxt)


def pentagram_relations() -> dict:
    created, controls = dict(S.PENTAGRAM_CREATED), dict(S.PENTAGRAM_CONTROLS)
    gen, over = dict(S.WUXING_GENERATES), dict(S.WUXING_OVERCOMES)
    src, dst = sorted(created), sorted(gen)
    isos = [dict(zip(src, perm)) for perm in itertools.permutations(dst)
            if all(dict(zip(src, perm))[created[a]] == gen[dict(zip(src, perm))[a]] and
                   dict(zip(src, perm))[controls[a]] == over[dict(zip(src, perm))[a]] for a in src)]
    return {"created_is_one_5_cycle": _is_single_cycle(S.PENTAGRAM_CREATED),
            "controls_is_one_5_cycle": _is_single_cycle(S.PENTAGRAM_CONTROLS),
            "controls_equals_created_applied_twice": {a: created[created[a]] for a in created} == controls,
            "created_equals_controls": created == controls,
            "second_edge_list": "sources.WUXING_GENERATES / WUXING_OVERCOMES (stated from general knowledge; historical citation outstanding)",
            "second_list_overcomes_equals_generates_applied_twice": {a: gen[gen[a]] for a in gen} == over,
            "relation_preserving_bijections_to_second_list": len(isos), "example_bijection": isos[0] if isos else None,
            "node_sets_equal": set(src) == set(dst)}


def zodiac_wheel() -> dict:
    """Two relations, kept apart: (a) members share a metal; (b) positions mirror across a line."""
    idx = {s: i for i, s in enumerate(S.SIGNS)}

    def classes(assignment):
        groups: dict[str, list[str]] = {}
        for sign in S.SIGNS:
            groups.setdefault(assignment[sign], []).append(sign)
        return groups

    wheel = classes(S.WHEEL_METAL)
    trad_metal = {s: S.PLANET_METAL[S.TRADITIONAL_RULER[s]] for s in S.SIGNS}
    trad = classes(trad_metal)
    wheel_pairs = {frozenset(v) for v in wheel.values() if len(v) == 2}
    trad_pairs = {frozenset(v) for v in trad.values() if len(v) == 2}
    singletons = sorted(v[0] for v in trad.values() if len(v) == 1)
    same_metal = {"mercury": "quicksilver"}
    norm = lambda m: same_metal.get(m.lower(), m.lower())
    return {
        "shared_metal_relation": {
            "wheel_class_sizes": sorted(len(v) for v in wheel.values()),
            "traditional_class_sizes": sorted(len(v) for v in trad.values()),
            "traditional_singletons": {s: [S.TRADITIONAL_RULER[s], trad_metal[s]] for s in singletons},
            "class_structures_equal": sorted(len(v) for v in wheel.values()) == sorted(len(v) for v in trad.values()),
            "pairs_shared_by_both": len(wheel_pairs & trad_pairs),
            "signs_given_the_same_metal_by_both": sum(norm(S.WHEEL_METAL[s]) == norm(trad_metal[s]) for s in S.SIGNS)},
        "geometric_reflection_relation": {
            "every_wheel_metal_pair_is_mirrored_as_i_and_11_minus_i": all(sum(idx[s] for s in p) == 11 for p in wheel_pairs),
            "every_traditional_metal_pair_is_mirrored_as_i_and_7_minus_i": all(sum(idx[s] for s in p) % 12 == 7 for p in trad_pairs),
            "the_two_traditional_singletons_are_mirror_images_under_that_reflection": sum(idx[s] for s in singletons) % 12 == 7,
            "and_they_share_a_metal": trad_metal[singletons[0]] == trad_metal[singletons[1]]},
        "wheel_pairs": sorted(sorted(p, key=idx.get) for p in wheel_pairs),
        "traditional_pairs": sorted(sorted(p, key=idx.get) for p in trad_pairs),
        "wheel_metals": sorted(wheel), "wheel_upper_half_order": [S.WHEEL_METAL[s] for s in ("Virgo", "Leo", "Cancer", "Gemini", "Taurus", "Aries")],
        "metals_only_on_wheel": sorted({norm(m) for m in wheel} - {norm(m) for m in trad}),
        "traditional_metals_absent_from_wheel": sorted({norm(m) for m in trad} - {norm(m) for m in wheel}),
        "conditional_on": ["declared sign assignments in sources.WHEEL_METAL", "sources.TRADITIONAL_RULER", "sources.PLANET_METAL"]}


def archangel_catalogues() -> dict:
    a, b = set(S.ARCH13), set(S.ARCH9)
    proposed = sorted(n for n, st in S.ARCH9_IDENTITY.items() if st["status"] != "DECLARED_LABEL")
    visible9 = b - set(proposed)

    def holders(cat):
        return {tag: sorted(n for n, text in cat.items() if re.search(rx, text, re.I)) for tag, rx in S.FUNCTION_TAGS.items()}

    h13, h9 = holders(S.ARCH13), holders(S.ARCH9)
    rows = {}
    for tag in S.FUNCTION_TAGS:
        x, y = set(h13[tag]), set(h9[tag])
        rows[tag] = {"chart13": h13[tag], "chart9": h9[tag],
                     "status": "SAME_HOLDERS" if x == y and x else "OVERLAP" if x & y else
                               "DIFFERENT_HOLDERS" if x and y else "ONE_SOURCE_ONLY" if x or y else "ABSENT",
                     "depends_on_a_proposed_identity": bool((x | y) & set(proposed))}
    return {"names_in_both_with_declared_labels": sorted(a & visible9),
            "names_in_both_if_proposed_labels_are_accepted": sorted(a & b),
            "proposed_identities": {n: S.ARCH9_IDENTITY[n] for n in proposed},
            "only_in_13_chart_if_accepted": sorted(a - b), "only_in_9_chart": sorted(visible9 - a),
            "function_vocabulary": "sources.FUNCTION_TAGS (declared by the reviewer; matching is mechanical)",
            "function_holders": rows,
            "functions_with_more_than_one_holder_in_13_chart": sorted(t for t, v in h13.items() if len(v) > 1)}


def decide(changeable, justified, *, permission) -> str:
    """Reference procedure, revision 2. `permission` is required; there is no default.

    Branch precedence (first match wins):
      1. permission DENIED            -> STOP_NOT_PERMITTED     the current course may not go on
      2. changeable unknown           -> AIR_ASSESS             an internal act; needs nobody's grant
      3. changeable False             -> WATER_ACCEPT           an internal act
      4. justified unknown            -> AIR_ASSESS
      5. justified False              -> FIRE_SEEK_ALTERNATIVE  stop and look for another course; executes nothing
      6. justified True, permission UNKNOWN            -> HOLD_PERMISSION_UNKNOWN
         justified True, GRANTED or NOT_REQUIRED       -> EARTH_CONTINUE

    FIRE_SEEK_ALTERNATIVE never executes a replacement. A replacement action is a
    new decision with its own justification and scope. NOT_REQUIRED is for acts
    inside a person's own boundary, such as keeping a refusal.
    """
    if permission not in PERMISSIONS:
        raise ValueError(f"permission must be one of {PERMISSIONS}")
    if any(v is not None and type(v) is not bool for v in (changeable, justified)):
        raise ValueError("changeable and justified must be True, False or None")
    if permission == "DENIED":
        return "STOP_NOT_PERMITTED"
    if changeable is None:
        return "AIR_ASSESS"
    if changeable is False:
        return "WATER_ACCEPT"
    if justified is None:
        return "AIR_ASSESS"
    if justified is False:
        return "FIRE_SEEK_ALTERNATIVE"
    return "HOLD_PERMISSION_UNKNOWN" if permission == "UNKNOWN" else "EARTH_CONTINUE"


def decision_table() -> dict:
    rows = [{"changeable": c, "current_course_justified": j, "permission": p, "result": decide(c, j, permission=p)}
            for c in (True, False, None) for j in (True, False, None) for p in PERMISSIONS]
    try:
        decide(True, True)                       # permission omitted
        omitted = "RETURNED_A_RESULT"
    except TypeError:
        omitted = "REFUSED_TypeError"
    results = lambda pred: sorted({r["result"] for r in rows if pred(r)})
    return {"combinations": len(rows), "rows": rows, "permission_omitted": omitted,
            "results_when_permission_denied": results(lambda r: r["permission"] == "DENIED"),
            "results_when_permission_unknown": results(lambda r: r["permission"] == "UNKNOWN"),
            "results_when_changeability_unknown_and_not_denied": results(lambda r: r["changeable"] is None and r["permission"] != "DENIED"),
            "results_when_not_changeable_and_justification_unknown": results(lambda r: r["changeable"] is False and r["current_course_justified"] is None and r["permission"] != "DENIED"),
            "conditions_of_every_continue": sorted({(str(r["changeable"]), str(r["current_course_justified"]), r["permission"])
                                                    for r in rows if r["result"] == "EARTH_CONTINUE"}),
            "results_when_changeable_and_not_justified_and_not_denied": results(lambda r: r["changeable"] is True and r["current_course_justified"] is False and r["permission"] != "DENIED"),
            "justified_unchanged_course_inside_own_boundary": decide(True, True, permission="NOT_REQUIRED"),
            "distinct_results": results(lambda r: True)}


def synthetic_percentage_chart() -> dict:
    total = sum(S.SYNTHETIC_PERCENTAGES.values())
    return {"input_kind": "SYNTHETIC", "category_count": len(S.SYNTHETIC_PERCENTAGES),
            "sum": total, "sum_equals_100": total == 100,
            "consistent_with_exhaustive_disjoint_shares": total == 100}


def synthetic_capture_inventory() -> dict:
    """Join a new synthetic capture set while retaining evidence and uncertainty."""
    kind_of = {j["identity"]: j["kind"] for j in S.CAPTURE_JOINS}

    def identities(apply_kinds):
        groups = {}
        for name, capture, status, reason in S.CAPTURE_SIGHTINGS:
            identity = S.CAPTURE_FRAGMENTS.get(name, name)
            joined = kind_of.get(identity) in apply_kinds
            key = identity if joined else f"{name} @ {capture}" if identity in kind_of else name
            groups.setdefault(key, []).append({"sighting": name, "capture": capture,
                                              "label_status_in_capture": status, "basis": reason})
        return groups

    merged = identities({"SAME_ARTWORK", "CONTINUATION"})

    def classify(identity, sightings):
        own = [s for s in sightings if s["sighting"] not in S.CAPTURE_FRAGMENTS
               or kind_of.get(identity) != "CONTINUATION"]
        if any(s["label_status_in_capture"] == "LABEL_VISIBLE" for s in own):
            return "LABEL_VISIBLE"
        if any(s["label_status_in_capture"] in ("LABEL_VISIBLE", "INFERRED") for s in sightings):
            return "INFERRED"
        return "NO_LABEL_VISIBLE"

    statuses = {name: classify(name, sightings) for name, sightings in merged.items()}
    return {"input_kind": S.SYNTHETIC_PROVENANCE["kind"],
            "dataset_id": S.SYNTHETIC_PROVENANCE["dataset_id"],
            "captures": len(S.CAPTURE_IDS), "sightings": len(S.CAPTURE_SIGHTINGS),
            "identities_without_joins": len(identities(set())),
            "identities_with_artwork_joins": len(identities({"SAME_ARTWORK"})),
            "identities_with_all_joins": len(merged), "joins": S.CAPTURE_JOINS,
            "counts": {"label_visible": sum(s == "LABEL_VISIBLE" for s in statuses.values()),
                       "inferred": sum(s == "INFERRED" for s in statuses.values()),
                       "label_status_unknown": sum(s == "NO_LABEL_VISIBLE" for s in statuses.values())},
            "merged_records": {name: {"label_classification": statuses[name], "sightings": sightings}
                               for name, sightings in sorted(merged.items())}}


def duplicate_coverage() -> dict:
    """A synthetic repeated certificate covers one of three required items."""
    required = set(S.SYNTHETIC_COVERAGE["required"])
    records = S.SYNTHETIC_COVERAGE["records"]
    covered = set(records) & required
    missing = required - covered
    return {"input_kind": "SYNTHETIC", "records": len(records), "required": len(required),
            "distinct_covered": len(covered), "complete": covered == required,
            "missing": sorted(missing), "after_adding_missing": (covered | missing) == required}


def typed_counts() -> dict:
    collections = {"prayer elements": S.PRAYER, "symbolic blood-type categories": S.BLOOD_TYPES,
                   "pentagram vertices": S.PENTAGRAM_CREATED, "wheel metal categories": set(S.WHEEL_METAL.values()),
                   "day-number groups": S.BIRTH_GROUPS, "catalogue-9 names": S.ARCH9,
                   "zodiac positions": S.SIGNS, "karma headings": S.KARMA, "catalogue-13 names": S.ARCH13}
    groups = {}
    for name, values in collections.items():
        groups.setdefault(str(len(values)), []).append(name)
    return {"collections": len(collections),
            "by_count": {k: sorted(v) for k, v in sorted(groups.items(), key=lambda p: int(p[0]))}}


ALL = {fn.__name__: fn for fn in (
    balance_puzzle, birth_number_groups, pythagorean_letter_map, life_path_methods,
    pentagram_relations, zodiac_wheel, archangel_catalogues, synthetic_percentage_chart,
    synthetic_capture_inventory, duplicate_coverage, decision_table, typed_counts,
)}
