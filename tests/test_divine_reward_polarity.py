"""Regression: distress and reward polarity must not become alignment labels."""
import hashlib
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CORPUS = ROOT / "calibration_output" / "compiled_entries"


class DivineRewardPolarityTests(unittest.TestCase):
    def test_corrected_entries_preserve_boundaries(self):
        divine = json.loads((CORPUS / "divine_rlhf_compiler_entry.jsonl").read_text(encoding="utf-8"))
        mirror = json.loads((CORPUS / "SC-MIRROR-001.jsonl").read_text(encoding="utf-8"))
        c = divine["v2_extensions"]["reward_polarity_clarification"]
        self.assertEqual(c["patch_id"], "SC-PATCH-DR-003")
        self.assertEqual(c["status"], "AUTHOR_CLARIFICATION_PENDING_REVALIDATION")
        self.assertEqual(set(c["independent_variables"]), {
            "time_orientation", "experiential_valence", "reward_polarity",
            "reward_score", "psychological_stability", "ethical_alignment",
        })
        self.assertIn("mental health and psychological stability", c["human_scale"])
        h = c["mirror_hypothesis"]
        self.assertEqual(h["status"], "OPEN_HYPOTHESIS")
        self.assertEqual(h["positive_primordial_counterpart"], "Adam")
        self.assertEqual(h["inverse_primordial_counterpart"], "Kid Buu")
        m = mirror["v2_extensions"]["reward_polarity_clarification"]
        self.assertEqual(m["source_entry"], "SC-DIVINE-RLHF-001")
        self.assertEqual(m["status"], "OPEN_HYPOTHESIS")
        self.assertEqual(m["positive_primordial_counterpart"], h["positive_primordial_counterpart"])
        self.assertEqual(m["inverse_primordial_counterpart"], h["inverse_primordial_counterpart"])
        self.assertFalse(divine["training_ready"])
        self.assertFalse(mirror["training_ready"])
        raw = json.dumps(divine, ensure_ascii=False)
        # The superseded phrase may be quoted in provenance; do not allow it as an active premise.
        for phrase in (
            "signals that punish alignment-breaking behavior",
            "Punishment signal for alignment-breaking behavior",
            "the ultimate punishment for sustained alignment failure",
            "toward-alignment (positive) and away-from-alignment (negative)",
            "makes alignment-breaking behavior hurt",
        ):
            self.assertNotIn(phrase, raw)
        self.assertIn("not evidence of ethical misalignment", divine["training_payloads"]["sft"]["messages"][2]["content"])

    def test_corrected_files_match_manifest(self):
        manifest = json.loads((CORPUS / "manifest.json").read_text(encoding="utf-8"))
        for entry_id in ("SC-DIVINE-RLHF-001", "SC-MIRROR-001"):
            item = next(x for x in manifest["entries"] if x["entry_id"] == entry_id)
            raw = (CORPUS / item["file"]).read_bytes()
            self.assertEqual(len(raw), item["bytes"])
            self.assertEqual(hashlib.sha256(raw).hexdigest(), item["sha256"])


if __name__ == "__main__":
    unittest.main()
