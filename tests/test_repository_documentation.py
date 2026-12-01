"""Source-tree documentation smoke tests; not deployment certification."""
from collections import Counter
import json
from pathlib import Path
import re
import runpy
import unittest

from semantic_compiler import __version__, compile_semantic_packet
from semantic_compiler.api import compile_json
from semantic_compiler.core.types import Decision
from semantic_compiler.expansion import decompress
from semantic_compiler.expansion.corpus import compile_corpus
from semantic_compiler.expansion.elevator import DomainElevator
from semantic_compiler.expansion.consciousness import detect_category_error
from semantic_compiler.expansion.consciousness.client_server import LAYER_STACK
from semantic_compiler.translation import resolve_buildcraft_mappings

ROOT = Path(__file__).resolve().parents[1]


class DocumentationSmokeTests(unittest.TestCase):
    def test_inventory_matches_checkout_and_readme(self):
        inventory = runpy.run_path(str(ROOT / "scripts/repository_status.py"))["inventory"](ROOT)
        manifest = json.loads((ROOT / "calibration_output/compiled_entries/manifest.json").read_text(encoding="utf-8"))
        self.assertTrue(inventory["versions_match"])
        self.assertEqual(inventory["package_version"], __version__)
        self.assertEqual(inventory["canonical_entries"], len(manifest["entries"]))
        counts = Counter(e["classification"] for e in manifest["entries"])
        self.assertEqual(inventory["canonical_classifications"], counts)
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn(f'{inventory["canonical_entries"]} entries ({counts["GOLD"]} GOLD + {counts["SILVER"]} SILVER)', readme)
        self.assertIn(f'{inventory["domain_templates"]} YAML domain templates', readme)
        self.assertIn(f'**This checkout:** V{__version__}', readme)

    def test_documented_paths_exist(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        paths = set(re.findall(r'\x60((?:[\w.-]+/)+[\w./-]+)\x60', readme))
        for target in re.findall(r'\[[^\]\n]+\]\(([^)\n]+)\)', readme):
            if not target.startswith(("https:", "http:", "mailto:", "#")):
                paths.add(target.split("#",1)[0])
        for path in sorted(paths):
            with self.subTest(path=path):
                self.assertTrue((ROOT / path).exists())

    def test_core_and_host_api(self):
        packet = compile_semantic_packet("The GPU is the weapon; support gems consume VRAM.")
        self.assertIsInstance(packet.decision, Decision)
        self.assertEqual(packet.to_dict()["decision"], packet.decision.name)
        packet = compile_semantic_packet("PagedAttention and RadixAttention share KV cache block tables during prefill.")
        self.assertIn("domain", decompress(packet))
        summary = compile_json("PagedAttention uses a block table.")
        self.assertIn("decision", summary)
        self.assertIn("dataset_tier", summary)
        self.assertNotIn("raw_input", summary)
        self.assertNotIn("forward_text", summary)
        with self.assertRaises(ValueError):
            compile_semantic_packet("text", mode="INVALID_DOCUMENTATION_SMOKE_MODE")
        with self.assertRaises(TypeError):
            compile_semantic_packet(None)

    def test_reference_and_corpus(self):
        self.assertIsNotNone(detect_category_error("the model is conscious"))
        self.assertEqual(len(LAYER_STACK), 4)
        self.assertIsNotNone(resolve_buildcraft_mappings(
            "PCIe slots are weapon slots; the GPU is the weapon; the LLM and support gems consume VRAM."
        ))
        report = compile_corpus([("doc1", "raw text", {"evidence_tier": "MARKED_SPECULATION"})])
        self.assertIn("invariant_registry", report)

    def test_explicit_elevator_corpus_path(self):
        path = ROOT / "calibration_output/compiled_entries"
        manifest = json.loads((path / "manifest.json").read_text(encoding="utf-8"))
        elevator = DomainElevator(compiled_entries_dir=path, auto_refresh=False)
        self.assertTrue({e["entry_id"] for e in manifest["entries"]} <= set(elevator.compiled_entry_ids))
        self.assertEqual(elevator.stats["domain_slots"], len(list((ROOT / "expansion/templates").glob("*.yaml"))))


if __name__ == "__main__":
    unittest.main()
