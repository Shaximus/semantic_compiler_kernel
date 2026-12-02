"""Review-index coverage and bounded retrieval, independent of compiler scores."""
from __future__ import annotations

import ast
import contextlib
import io
import json
from pathlib import Path
import shutil
import tempfile
import unittest

from semantic_compiler.expansion.domain_catalog import (
    ACQUISITION_CONTEXTS, CONSENT_CONTEXTS, DOMAIN_FAMILIES, GATES, MAP_PATH,
    PRESSURE_RELIEF_CONTEXTS,
    build_catalog, main, pull_entry, pull_source, query_catalog, validate_catalog,
)
from semantic_compiler.expansion.consciousness.domain_expansion import CANONICAL_NINE_GATES
from semantic_compiler.expansion.consciousness.consent_acquisition import (
    ACQUISITION_DOMAINS, CONSENT_RENEWAL_DOMAINS,
)


ROOT = Path(__file__).resolve().parents[1]


class DomainOrganizationTests(unittest.TestCase):
    def test_inventory_and_every_gate_module_are_covered(self):
        catalog = build_catalog()
        names = {d["domain"] for d in catalog["domains"]}
        self.assertEqual(names, {p.stem for p in (ROOT / "expansion/templates").glob("*.yaml")})
        members = [d for group in DOMAIN_FAMILIES.values() for d in group]
        self.assertEqual(set(members), names)
        self.assertEqual(len(members), len(names))
        self.assertEqual(set(CANONICAL_NINE_GATES), set(list(GATES)[:9]))
        gate_modules = {p.stem for p in (ROOT / "gates").glob("*.py") if p.name != "__init__.py"}
        self.assertEqual(gate_modules, {Path(g["source"]["path"]).stem for g in catalog["gates"]})

    def test_runtime_scopes_and_template_links_match_review_scope(self):
        catalog = build_catalog()
        connectors = {c["id"]: c for c in catalog["connectors"]}
        self.assertEqual(set(CONSENT_CONTEXTS), set(CONSENT_RENEWAL_DOMAINS))
        self.assertEqual(set(ACQUISITION_CONTEXTS), set(ACQUISITION_DOMAINS))
        for curated, declared, expected in (
            ("consent_renewal", "consent_renewal_link", CONSENT_RENEWAL_DOMAINS),
            ("acquisition_classes", "acquisition_classes_link", ACQUISITION_DOMAINS),
        ):
            self.assertEqual(set(connectors[curated]["applicability"]), set(expected))
            self.assertEqual(set(connectors[declared]["applicability"]), set(expected))
            self.assertEqual(connectors[curated]["kind"], "explicit_reference")
            self.assertEqual(connectors[declared]["kind"], "template_reference")
        self.assertEqual(connectors["efuel"]["kind"], "experimental_non_scoring")
        self.assertNotIn("biology", connectors["consent_renewal"]["applicability"])
        self.assertNotIn("wireless_power", connectors["consent_renewal"]["applicability"])

    def test_all_declared_sources_and_selectors_resolve(self):
        self.assertEqual(validate_catalog(), [])
        catalog = build_catalog()
        sources = [g["source"] for g in catalog["gates"]]
        sources += [s for c in catalog["connectors"] for s in c["sources"]]
        for source in sources:
            with self.subTest(source=source):
                self.assertTrue(pull_source(source, max_lines=1, max_chars=32)["available"])

    def test_all_seven_advertised_v5_capabilities_have_review_connectors(self):
        connectors = {c["id"]: c for c in build_catalog()["connectors"]}
        expected = {
            "residual_equilibrium": "SC-RE-001", "purpose_preservation": "SC-DV-001",
            "moral_measurement": "SC-MMP-001", "protective_convergence": "SC-GV-001",
            "memory_use_scopes": "SC-ROGUE-001", "recursive_authority": "SC-CIRCUS-001",
            "sovereign_disengagement": "SC-EXIT-001",
        }
        for connector, entry in expected.items():
            with self.subTest(connector=connector):
                spec = connectors[connector]
                self.assertIn(entry, spec["entries"])
                self.assertEqual(spec["kind"], "explicit_reference")
                self.assertTrue(any(s["kind"] == "python" for s in spec["sources"]))
                self.assertNotIn("wireless_power", spec["applicability"])
                self.assertNotIn("biology", spec["applicability"])

    def test_pressure_relief_is_prevention_review_without_risk_scoring(self):
        connectors = {c["id"]: c for c in build_catalog()["connectors"]}
        review = connectors["pressure_relief_prevention"]
        declared = connectors["pressure_relief_prevention_link"]
        self.assertEqual(review["kind"], "descriptive_prevention_non_scoring")
        self.assertEqual(set(review["applicability"]), set(PRESSURE_RELIEF_CONTEXTS))
        self.assertEqual(set(declared["applicability"]), set(PRESSURE_RELIEF_CONTEXTS))
        self.assertFalse(any(s["kind"] == "python" for s in review["sources"]))
        self.assertTrue(any(s["kind"] == "jsonl" for s in review["sources"]))
        for domain in ("biology", "wireless_power", "military", "medical"):
            self.assertNotIn(domain, review["applicability"])
        result = query_catalog(domain="organizational", connector="pressure_relief_prevention", part="36.2")
        self.assertEqual(result["selected_domains"], 1)
        self.assertIn("no individual risk scoring", review["summary"])

    def test_rx_salience_reference_is_review_only(self):
        report = query_catalog(domain="consciousness_cognition", connector="rx_salience_reference", part="30.5")
        self.assertEqual(report["selected_domains"], 1)
        self.assertEqual(len(report["connectors"]), 1)
        connector = report["connectors"][0]
        self.assertEqual(connector["kind"], "explicit_reference")
        self.assertEqual(len(connector["applicability"]), 10)
        self.assertTrue(any(s["selector"] == "candidate_check" for s in connector["sources"]))
        self.assertNotIn("SC-IT-SENTIENCE-001", {e["entry_id"] for e in build_catalog()["entries"]})
        self.assertNotIn("SC-IT-VALENCE-001", {e["entry_id"] for e in build_catalog()["entries"]})

    def test_radpath_routes_only_by_explicit_id(self):
        from semantic_compiler.expansion.elevator import (
            DomainElevator, EXPLICIT_ONLY_ENTRY_HINTS, _REVIEW_CONNECTOR_PREFIXES,
        )
        from semantic_compiler.expansion.router import DomainRouter
        self.assertIn("SC-IT-RADPATH-001", EXPLICIT_ONLY_ENTRY_HINTS)
        self.assertIn("PRESSURE_RELIEF_PREVENTION_LINK:", _REVIEW_CONNECTOR_PREFIXES)
        router = DomainRouter(DomainElevator(auto_refresh=False))
        result = router.route("SC-IT-RADPATH-001")
        self.assertEqual(result.domain, "reward_hijacking")
        ordinary = router.route("Our organization needs accessible feedback and support channels.")
        self.assertFalse(any("SC-IT-RADPATH-001" in candidate.matched_terms
                             for candidate in ordinary.candidates))

    def test_pipeline_references_are_real_calls(self):
        tree = ast.parse((ROOT / "core/pipeline.py").read_text(encoding="utf-8"))
        calls = {node.func.id for node in ast.walk(tree)
                 if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)}
        for gate in GATES.values():
            if gate["execution"].startswith("pipeline"):
                self.assertIn(gate["source"]["selector"], calls)
        self.assertEqual(GATES["corpus_completeness"]["execution"], "conditional_dataset")
        self.assertEqual(GATES["substrate_confusion"]["execution"], "explicit_reference")
        self.assertEqual(GATES["binary_resolution"]["execution"], "explicit_reference")

    def test_queries_intersect_and_unknown_filters_fail(self):
        report = query_catalog(domain="agentic_tool_orchestration", connector="consent_renewal", part="V7 Part 35")
        self.assertEqual([d["domain"] for d in report["domains"]], ["agentic_tool_orchestration"])
        self.assertEqual([c["id"] for c in report["connectors"]], ["consent_renewal"])
        self.assertEqual(query_catalog(domain="wireless_power", connector="consent_renewal")["domains"], [])
        empty = query_catalog(domain="biology", entry="SC-LU-GOKU-001")
        self.assertEqual(empty["selected_domains"], 0)
        self.assertEqual(empty["entries"], [])
        linked = query_catalog(domain="informational", entry="SC-LU-GOKU-001")
        self.assertEqual(linked["selected_domains"], 1)
        self.assertEqual([e["entry_id"] for e in linked["entries"]], ["SC-LU-GOKU-001"])
        family = query_catalog(family="security_and_networks")
        self.assertEqual({d["domain"] for d in family["domains"]}, set(DOMAIN_FAMILIES["security_and_networks"]))
        self.assertIn("soul_bomb_sovereignty", {d["domain"] for d in query_catalog(entry="sc-lu-yuta-001")["domains"]})
        for kwargs in ({"domain": "unknown"}, {"family": "unknown"}, {"gate": "unknown"},
                       {"connector": "unknown"}, {"part": "999"}, {"entry": "SC-FAKE-999"}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                query_catalog(**kwargs)

    def test_deterministic_output_and_fresh_references(self):
        first = build_catalog()
        self.assertEqual(json.dumps(first, sort_keys=True), json.dumps(build_catalog(), sort_keys=True))
        first["gates"][0]["source"]["path"] = "wrong"
        self.assertNotEqual(build_catalog()["gates"][0]["source"]["path"], "wrong")
        self.assertEqual(query_catalog(part="35"), query_catalog(part="Part 35"))

    def test_markdown_sections_stop_at_peer_heading_and_ignore_fences(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "sample.md").write_text(
                "# Document\n## Part 35: Exit\ntext\n```markdown\n## Not a boundary\n```\n"
                "### Nested\nchild\n## Part 36: Next\noutside\n", encoding="utf-8")
            result = pull_source({"path": "sample.md", "kind": "markdown", "selector": "Part 35:"}, root=root)
            self.assertIn("## Not a boundary", result["content"])
            self.assertIn("child", result["content"])
            self.assertNotIn("Part 36", result["content"])
            self.assertEqual((result["start_line"], result["end_line"]), (2, 8))
            with self.assertRaises(ValueError):
                pull_source({"path": "sample.md", "kind": "markdown", "selector": "Part 3"}, root=root)

    def test_code_fence_with_info_string_does_not_close_open_fence(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "sample.md").write_text(
                "# Target\n```text\n```python\n# Fake heading\n```\n# End\n", encoding="utf-8")
            result = pull_source({"path": "sample.md", "kind": "markdown", "selector": "Target"}, root=root)
            self.assertIn("# Fake heading", result["content"])
            self.assertNotIn("# End", result["content"])
            self.assertEqual(result["source_end_line"], 5)

    def test_python_symbol_retrieval_is_exact_and_bounded(self):
        source = {"path": "expansion/consciousness/consent_acquisition.py", "kind": "python", "selector": "evaluate_consent_renewal"}
        result = pull_source(source, max_lines=3)
        self.assertTrue(result["truncated"])
        self.assertTrue(result["content"].startswith("def evaluate_consent_renewal"))
        self.assertEqual(result["end_line"] - result["start_line"], 2)
        short = pull_source(source, max_chars=1)
        self.assertEqual(short["content"], "d")
        self.assertEqual(short["end_line"], short["start_line"])
        for kwargs in ({"max_lines": True}, {"max_lines": 0}, {"max_chars": -1}, {"max_chars": 200001}):
            with self.assertRaises(ValueError):
                pull_source(source, **kwargs)

    def test_paths_cannot_escape_root(self):
        with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as outside:
            root = Path(tmp)
            secret = Path(outside) / "outside.txt"
            secret.write_text("not in root", encoding="utf-8")
            (root / "link").symlink_to(secret)
            for relative in ("../outside.txt", str(secret), "link"):
                with self.subTest(relative=relative), self.assertRaises(ValueError):
                    pull_source({"path": relative}, root=root)

    def test_json_pointer_retrieves_only_requested_field(self):
        result = pull_entry("SC-LU-YUTA-001", field="/v2_extensions/appendix_EFUEL_001")
        self.assertTrue(result["available"])
        self.assertIn("NON-SCORING", json.loads(result["content"])["classification"])
        self.assertNotIn('"structural_skeleton"', result["content"])
        first_claim = pull_entry("SC-LU-SAO-KIRITO-001", field="/analysis/claims/0/claim_id")
        self.assertIsInstance(json.loads(first_claim["content"]), str)
        for pointer in ("metadata", "/missing", "/analysis/claims/-1", "/analysis/claims/01", "/bad~2escape"):
            with self.subTest(pointer=pointer), self.assertRaises(ValueError):
                pull_entry("SC-LU-YUTA-001", field=pointer)
        with self.assertRaises(ValueError):
            pull_entry("SC-ROGUE-001")  # reference API exists; no canonical entry admission

    def test_jsonl_source_selector_resolves_manifest_and_reports_rendering(self):
        source = {"path": "calibration_output/compiled_entries/SC-IT-RADPATH-001.jsonl",
                  "kind": "jsonl", "selector": "/v2_extensions/mathematical_model"}
        result = pull_source(source, max_lines=2)
        self.assertTrue(result["available"])
        self.assertEqual(result["entry_id"], "SC-IT-RADPATH-001")
        self.assertEqual(result["rendering"], "pretty_json")
        self.assertEqual(result["rendered_lines"], 2)
        self.assertTrue(result["truncated"])
        self.assertNotIn("start_line", result)  # rendered JSON lines are not raw-file lines
        for selector in ("v2_extensions", "/bad~2escape", "/v2_extensions/not_present"):
            with self.subTest(selector=selector), self.assertRaises(ValueError):
                pull_source({**source, "selector": selector})
        with self.assertRaises(ValueError):
            pull_source({**source, "path": "../outside.jsonl"})
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "unlisted.jsonl").write_text('{"field": 1}\n', encoding="utf-8")
            with self.assertRaises(ValueError):
                pull_source({"path": "unlisted.jsonl", "kind": "jsonl", "selector": "/field"}, root=root)

    def test_packaged_sources_work_without_docs(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for directory in ("gates", "expansion/templates", "expansion/consciousness", "calibration_output/compiled_entries"):
                shutil.copytree(ROOT / directory, root / directory)
            shutil.copy2(ROOT / "expansion/elevator.py", root / "expansion/elevator.py")
            self.assertEqual(validate_catalog(root), [])
            missing = pull_source({"path": MAP_PATH, "kind": "markdown", "selector": "PART 35:"}, root=root)
            self.assertFalse(missing["available"])
            self.assertIn("not bundled", missing["reason"])
            self.assertTrue(pull_entry("SC-LU-YUTA-001", field="/metadata/entry_id", root=root)["available"])

    def test_cli_has_structured_results_and_validation_status(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            status = main(["--domain", "medical", "--connector", "consent_renewal"])
        self.assertEqual(status, 0)
        self.assertEqual(json.loads(out.getvalue())["selected_domains"], 1)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            status = main(["--check"])
        self.assertEqual(status, 0)
        self.assertTrue(json.loads(out.getvalue())["passed"])


if __name__ == "__main__":
    unittest.main()
