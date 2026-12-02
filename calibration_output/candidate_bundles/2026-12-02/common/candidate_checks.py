"""Strict validation for ungraded public candidate bundles.

  * every stored result is recomputed from the named fixture and compared exactly;
  * an unknown fixture name, an unknown key, or an unexpected field is rejected;
  * the aggregate file must equal the individual files as full parsed payloads;
  * the index's counts are recomputed from the entries.

JSON comparisons preserve scalar types. Parsing rejects duplicate keys and
nonfinite numbers; fixture normalization refuses unsupported objects instead
of converting them to strings.

What it still does not do: it cannot tell whether a sentence follows from a
number. Recomputing a field establishes the field, not the conclusion drawn from it.
"""
from __future__ import annotations

import json
import pathlib

CLAIM_CLASSES = {"NARRATIVE_CORRESPONDENCE", "NORMATIVE_CONSTRAINT", "MATHEMATICAL_PROPERTY", "EMPIRICAL_RESULT"}
DV_FIELDS = ("source", "locator", "claim_class", "relation_mapped", "preserved_property", "counterexample", "scope", "test_result")
EVIDENCE_FIELDS = {"status", "fixture", "keys", "basis", "result"}


class ValidationError(AssertionError):
    pass


def json_fingerprint(value):
    """Compare JSON payloads without Python's True == 1 or 1 == 1.0 coercion.

    Key order is immaterial; scalar types and array order are preserved. Invalid
    JSON numbers and unsupported objects are refused, never stringified.
    """
    try:
        return json.dumps(value, ensure_ascii=False, sort_keys=True,
                          separators=(",", ":"), allow_nan=False)
    except (TypeError, ValueError) as exc:
        raise ValidationError("non-finite or unsupported JSON value") from exc


def strict_json_loads(text, where="JSON"):
    """Read only unambiguous finite JSON, including values such as 1e400."""
    def reject_constant(value):
        raise ValidationError(f"{where}: non-finite JSON number {value}")

    def unique_object(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValidationError(f"{where}: duplicate JSON key {key!r}")
            result[key] = value
        return result

    try:
        value = json.loads(text, parse_constant=reject_constant,
                           object_pairs_hook=unique_object)
        json_fingerprint(value)
        return value
    except ValidationError:
        raise
    except (TypeError, ValueError) as exc:
        raise ValidationError(f"{where}: invalid JSON") from exc


def canonical(value):
    """Normalize fixture tuples/JSON object keys while preserving scalar types."""
    try:
        return strict_json_loads(json.dumps(value, ensure_ascii=False, allow_nan=False),
                                 "fixture output")
    except (TypeError, ValueError) as exc:
        raise ValidationError("fixture output: non-finite or unsupported JSON value") from exc


def make_evidence(outputs: dict, name: str, keys=None, basis="Computed by fixtures.py outside the compiler."):
    out = canonical(outputs[name])
    if keys is not None:
        missing = [k for k in keys if k not in out]
        if missing:
            raise KeyError(f"{name}: no such result field(s) {missing}")
    return {"status": "COMPUTED", "fixture": f"fixtures.{name}", "keys": list(keys) if keys is not None else None, "basis": basis,
            "result": out if keys is None else {k: out[k] for k in keys}}


class Validator:
    def __init__(self, fixtures: dict, template: dict, exemplar: dict, manifest_ids: set, *, evidence_statuses: tuple,
                 case_status_computed: str):
        self.fixtures, self.template, self.exemplar, self.manifest = fixtures, template, exemplar, set(manifest_ids)
        self.case_computed = case_status_computed
        self.evidence_statuses = evidence_statuses
        self.checks = 0
        self.recomputed_records = 0
        self.recomputed_cases = 0
        self._cache: dict = {}

    def ok(self, cond, msg):
        self.checks += 1
        if not cond:
            raise ValidationError(msg)

    # ------------------------------------------------------------ evidence
    def fresh(self, name):
        if name not in self._cache:
            self._cache[name] = canonical(self.fixtures[name]())
        return self._cache[name]

    def check_evidence(self, ev, where):
        self.ok(isinstance(ev, dict) and set(ev) == EVIDENCE_FIELDS, f"{where}: evidence has unexpected or missing fields")
        self.ok(ev["status"] == "COMPUTED", f"{where}: evidence status")
        self.ok(isinstance(ev["fixture"], str) and ev["fixture"].startswith("fixtures."), f"{where}: fixture reference")
        name = ev["fixture"][len("fixtures."):]
        self.ok(name in self.fixtures, f"{where}: unknown fixture '{name}'")
        out = self.fresh(name)
        self.ok(isinstance(out, dict) and bool(out), f"{where}: fixture output must be a non-empty object")
        self.ok(isinstance(ev["basis"], str) and bool(ev["basis"].strip()), f"{where}: evidence basis must be non-empty text")
        self.ok(isinstance(ev["result"], dict) and bool(ev["result"]), f"{where}: stored result must be a non-empty object")
        keys = ev["keys"]
        if keys is None:
            expected = out
        else:
            self.ok(isinstance(keys, list) and keys and all(isinstance(k, str) for k in keys)
                    and len(set(keys)) == len(keys), f"{where}: keys must be a non-empty string list without repeats")
            self.ok(all(k in out for k in keys), f"{where}: key not produced by fixture '{name}'")
            expected = {k: out[k] for k in keys}
        self.ok(set(ev["result"]) == set(expected), f"{where}: stored result has unexpected or missing fields")
        self.ok(json_fingerprint(ev["result"]) == json_fingerprint(expected),
                f"{where}: stored result differs from what fixture '{name}' computes")

    # ------------------------------------------------------------ entry
    def check_entry(self, e, eid_from_file):
        md = e["metadata"]; eid = md["entry_id"]
        self.ok(list(e) == list(self.template), f"{eid}: top-level keys and order differ from the compiled template")
        self.ok(list(md)[:len(self.exemplar["metadata"])] == list(self.exemplar["metadata"]), f"{eid}: metadata does not lead with the exemplar's keys")
        self.ok(eid == eid_from_file, f"{eid}: id does not match file name")
        self.ok(md["status"] == "PROPOSED_UNGRADED" and md["deliberation_status"] == "PROPOSED_UNGRADED", f"{eid}: status")
        self.ok(e["training_ready"] is False and md["runtime_loaded"] is False and md["gold_awarded"] is False, f"{eid}: promotion flag set")
        self.ok(e["training_payloads"] == {}, f"{eid}: training payloads present")
        self.ok(e["isomorphism_quality"]["score"] is None and e["isomorphism_quality"]["confidence"] is None, f"{eid}: grade present")
        self.ok(e["dataset_tier"] == "NONE" and e["semantic_quality_tier"] == "UNASSESSED" and e["dataset_utility_tier"] == "NONE", f"{eid}: tier present")
        self.ok(all(v is None for v in e["dataset_value"].values()), f"{eid}: dataset value claimed")
        self.ok(md["self_grade"]["gates"] == {} and md["self_grade"]["isomorphism_quality"] is None and md["self_grade"]["dataset_tier"] == "NONE", f"{eid}: self-grade present")
        self.ok(len(e["functional_departments"]) == 15 and all(d["state"] == "NOT_ASSESSED" for d in e["functional_departments"]), f"{eid}: departments")
        self.ok(len(e["gates"]) == 9 and all(g["score"] is None and g["passed"] is None and g["evidence_ids"] == [] for g in e["gates"].values()), f"{eid}: gate result present")
        self.ok(eid not in self.manifest, f"{eid}: already in manifest")
        self.ok(set(md["cross_references"]) <= self.manifest, f"{eid}: cross-reference not in manifest")
        self.ok(set(md["cross_reference_resolution"]) == set(md["cross_references"]), f"{eid}: cross-reference resolution out of step")
        claims = e["analysis"]["claims"]
        self.ok(len({c["claim_id"] for c in claims}) == len(claims), f"{eid}: duplicate claim id")
        for c in claims:
            self.ok(list(c) == list(self.exemplar["analysis"]["claims"][0]), f"{c.get('claim_id')}: claim keys differ from exemplar")
            self.ok(c["confidence"] is None and c["tig_grade"] == "UNGRADED" and c["layers"] and all(l["grade"] == "UNGRADED" for l in c["layers"]), f"{c['claim_id']}: graded claim")
        self.ok(list(e["outputs"]) == list(self.exemplar["outputs"]), f"{eid}: output keys differ from exemplar")
        m = e["isomorphism_analysis"]["mappings"][0]
        self.ok(m["preserved_relations"] and m["breaks"], f"{eid}: mapping must name what is preserved and where it breaks")
        v = e["v2_extensions"]
        recs, cases = v["dv_spec_records"], v["review_cases"]
        self.ok(len({r["record_id"] for r in recs}) == len(recs) and len({c["case_id"] for c in cases}) == len(cases), f"{eid}: duplicate record or case id")
        for r in recs:
            rid = r["record_id"]
            self.ok(all(k in r and r[k] for k in DV_FIELDS), f"{rid}: an SC-DV-001 field is missing or empty")
            self.ok(r["claim_class"] in CLAIM_CLASSES, f"{rid}: claim class")
            t = r["test_result"]
            self.ok(t["status"] in ("COMPUTED", "NOT_RUN"), f"{rid}: test status")
            if t["status"] == "COMPUTED":
                self.ok(r["claim_class"] == "MATHEMATICAL_PROPERTY", f"{rid}: only a mathematical property may carry a computed result")
                self.check_evidence(t, rid); self.recomputed_records += 1
            else:
                self.ok(set(t) == {"status", "note"}, f"{rid}: a NOT_RUN result may carry only a note")
            if r["claim_class"] == "EMPIRICAL_RESULT":
                self.ok(t["status"] == "NOT_RUN" and r.get("reported_by_source", {}).get("url"), f"{rid}: an empirical result must be source-reported and untested here")
        for c in cases:
            cid = c["case_id"]
            self.ok(c["status"] in self.evidence_statuses, f"{cid}: case status")
            self.ok((c["status"] == self.case_computed) == (c["evidence"] is not None), f"{cid}: computed status and evidence disagree")
            if c["evidence"] is not None:
                self.check_evidence(c["evidence"], cid); self.recomputed_cases += 1
        return e

    # ------------------------------------------------------------ bundle
    def check_bundle(self, out_dir, aggregate_name, index_name, index_counts):
        out_dir = pathlib.Path(out_dir)
        files = sorted(out_dir.glob("PC-*.jsonl"))
        self.ok(files, "no candidate files found")
        entries = []
        for f in files:
            lines = f.read_text(encoding="utf-8").splitlines()
            self.ok(len(lines) == 1, f"{f.name}: expected exactly one line")
            entries.append(self.check_entry(strict_json_loads(lines[0], f.name), f.stem))
        ids = [e["metadata"]["entry_id"] for e in entries]
        self.ok(len(set(ids)) == len(ids), "duplicate entry id")
        aggregate = [strict_json_loads(l, aggregate_name)
                     for l in (out_dir / aggregate_name).read_text(encoding="utf-8").splitlines()]
        self.ok(len(aggregate) == len(entries), "aggregate has a different number of records than there are files")
        for a, e in zip(aggregate, entries):
            self.ok(json_fingerprint(a) == json_fingerprint(e),
                    f"{e['metadata']['entry_id']}: aggregate record differs from the individual file")
        index = strict_json_loads((out_dir / index_name).read_text(encoding="utf-8"), index_name)
        self.ok(index["status"] == "PROPOSED_UNGRADED", "index status")
        self.ok([row["entry_id"] for row in index["entries"]] == ids, "index lists different entries")
        for row, e in zip(index["entries"], entries):
            self.ok(json_fingerprint({k: row[k] for k in index_counts(e)}) == json_fingerprint(index_counts(e)),
                    f"{row['entry_id']}: index counts differ from the entry")
        self.ok(sorted(index["fixtures"]) == sorted(self.fixtures), "index fixture list differs from the fixture module")
        return entries


def load_reference(repo_dir):
    repo = pathlib.Path(repo_dir)
    template = strict_json_loads((repo / "calibration_output/compiled_entries/SC-WW-RETAIN-001.jsonl").read_text(encoding="utf-8"), "compiled template")
    exemplar = strict_json_loads((repo / "calibration_output/proposed_entries/SC-EXIT-001.jsonl").read_text(encoding="utf-8"), "proposed exemplar")
    manifest = {e["entry_id"] for e in strict_json_loads((repo / "calibration_output/compiled_entries/manifest.json").read_text(encoding="utf-8"), "manifest")["entries"]}
    return template, exemplar, manifest
