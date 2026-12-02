"""Check coverage_map.json against the two templates and the fixtures that actually exist.

Usage: python check_coverage.py <repository checkout>

Fails if a component is missing from the map, the map names a component or fixture that does
not exist, a pattern is unaccounted for, or a fixture is neither used nor explained.
Each bundle's fixture list is read in its own interpreter: both bundles name their modules
"fixtures" and "sources", so they cannot be imported into one process.
"""
import json
import pathlib
import subprocess
import sys

import yaml

repo = pathlib.Path(sys.argv[1]).resolve()
root = repo / "calibration_output/candidate_bundles/2026-12-02"
here = pathlib.Path(__file__).resolve().parent
cov = json.loads((here / "coverage_map.json").read_text(encoding="utf-8"))
checks = 0


def ok(cond, msg):
    global checks
    if not cond:
        raise SystemExit("COVERAGE CHECK FAILED: " + msg)
    checks += 1


def fixture_names(bundle):
    code = ("import sys, json; sys.path.insert(0, sys.argv[1]); import fixtures as f; "
            "print(json.dumps(sorted(f.ALL) if isinstance(f.ALL, dict) else sorted(x.__name__ for x in f.ALL)))")
    out = subprocess.run([sys.executable, "-I", "-c", code, str(root / bundle / "build")], check=True, capture_output=True, text=True)
    return set(json.loads(out.stdout))


def entry_ids(bundle):
    ids = set()
    for p in sorted((root / bundle / "proposed_entries").glob("PC-*.jsonl")):
        ids.add(json.loads(p.read_text(encoding="utf-8").splitlines()[0])["metadata"]["entry_id"])
    return ids


summary = {}
for domain in ("symbolic_correspondence", "coordination_coherence"):
    m = cov[domain]
    tmpl = yaml.safe_load((repo / "expansion/templates" / f"{domain}.yaml").read_text(encoding="utf-8"))
    comps = [c["name"] for c in tmpl["components"]]
    fixtures = fixture_names(m["bundle"])
    ids = entry_ids(m["bundle"])
    ok(tmpl["domain"] == domain, f"{domain}: template domain field")
    ok(set(m["component_fixtures"]) == set(comps), f"{domain}: component_fixtures keys differ from template components: {sorted(set(m['component_fixtures']) ^ set(comps))}")
    used = set()
    for comp, fx in m["component_fixtures"].items():
        if fx == "DESCRIPTIVE_ONLY":
            checks += 1
            continue
        ok(isinstance(fx, list) and fx, f"{domain}.{comp}: fixture list empty")
        for name in fx:
            ok(name in fixtures, f"{domain}.{comp}: fixture {name!r} does not exist in the {m['bundle']} bundle")
            used.add(name)
    unexplained = fixtures - used - set(m["fixtures_not_used_by_the_template"])
    ok(not unexplained, f"{domain}: fixtures neither used nor explained: {sorted(unexplained)}")
    ok(set(m["fixtures_not_used_by_the_template"]) <= fixtures, f"{domain}: explained fixture does not exist")
    suffixes = {i.replace("PC-20261202-", "") for i in ids}
    ok(set(m["patterns"]) == suffixes, f"{domain}: patterns in map {sorted(m['patterns'])} differ from entries {sorted(suffixes)}")
    mapped = set()
    for pid, row in m["patterns"].items():
        ok(row["status"] in cov["status_values"], f"{domain}.{pid}: status")
        if row["status"] == "NOT_IN_DOMAIN":
            ok(not row["components"] and row.get("reason"), f"{domain}.{pid}: NOT_IN_DOMAIN needs a reason and no components")
        else:
            ok(row["components"], f"{domain}.{pid}: no components")
        for comp in row["components"]:
            ok(comp in comps, f"{domain}.{pid}: component {comp!r} is not in the template")
            mapped.add(comp)
    ok(mapped == set(comps), f"{domain}: components traced to no pattern: {sorted(set(comps) - mapped)}")
    descriptive = sorted(c for c, fx in m["component_fixtures"].items() if fx == "DESCRIPTIVE_ONLY")
    summary[domain] = {"components": len(comps), "with_a_fixture": len(comps) - len(descriptive), "descriptive_only": descriptive,
                       "patterns": len(m["patterns"]), "patterns_not_in_domain": sorted(p for p, r in m["patterns"].items() if r["status"] == "NOT_IN_DOMAIN")}
print(json.dumps(summary, indent=2))
print(f"coverage map consistent: {checks} checks passed")
