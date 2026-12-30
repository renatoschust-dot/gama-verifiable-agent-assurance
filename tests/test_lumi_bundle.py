import json, sys, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import signing, validate_bundle as V

BASE = ROOT / "results/lumi_evidence"

class TestLumiBundle(unittest.TestCase):
    def test_lumi_bundle_valid(self):
        rep = V.validate_lumi_bundle(BASE)
        self.assertTrue(rep["ok"], rep["errors"])
        self.assertEqual(rep["n_runs"], 32)
        self.assertEqual(rep["sig_ok"], 32)

    def test_lumi_summary_counts(self):
        s = json.loads((BASE / "summary.json").read_text())
        self.assertEqual(s["n_runs"], 32)
        self.assertEqual(s["batches"]["dev24_base_calc"]["oracle_ok"], 24)
        self.assertEqual(s["batches"]["heldout8_base_calc"]["oracle_ok"], 8)
        self.assertTrue(s["validation"]["ok"])

    def test_lumi_tamper_fails(self):
        run = json.loads((BASE / "runs.jsonl").read_text().splitlines()[0])
        events = [json.loads(l) for l in (BASE / "events" / f"{run['run_id']}.jsonl").read_text().splitlines() if l.strip()]
        events[-1]["meta"]["payload"] = "tampered"
        self.assertTrue(V.validate_run(run, events))

    def test_lumi_mandate_signature(self):
        m = json.loads((BASE / "signed_mandate.json").read_text())
        pub = signing.load_public(ROOT / "keys/release_ed25519.pub.pem")
        self.assertTrue(signing.verify_obj(m, pub))
        self.assertEqual(V.validate_mandate(m), [])

if __name__ == "__main__":
    unittest.main()
