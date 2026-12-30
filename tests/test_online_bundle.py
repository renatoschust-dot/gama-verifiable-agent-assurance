import hashlib, json, sys, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import signing, validate_bundle as V

BASE = ROOT / "results/lumi_online_evidence"

class TestOnlineBundle(unittest.TestCase):
    def test_online_bundle_valid(self):
        rep = V.validate_online_bundle(BASE)
        self.assertTrue(rep["ok"], rep["errors"])
        self.assertEqual(rep["n_runs"], 32)
        self.assertEqual(rep["n_events"], 142)
        self.assertEqual(rep["sig_ok"], 32)
        self.assertTrue(rep["attestation_ok"])

    def test_online_attestation_release_signature(self):
        att = json.loads((BASE / "attestation.json").read_text())
        pub = signing.load_public(ROOT / "keys/release_ed25519.pub.pem")
        self.assertTrue(signing.verify_obj(att, pub))
        self.assertEqual(att["job_id"], "24774042")
        self.assertEqual(att["job_key_sha256"], hashlib.sha256((BASE / "job_pubkey.pem").read_bytes()).hexdigest())

    def test_online_event_tamper_fails(self):
        run = json.loads((BASE / "runs.jsonl").read_text().splitlines()[0])
        events = [json.loads(l) for l in (BASE / "events" / f"{run['run_id']}.jsonl").read_text().splitlines() if l.strip()]
        events[-1]["meta"]["payload"] = "tampered"
        self.assertTrue(V.validate_run(run, events))

    def test_online_summary_counts(self):
        s = json.loads((BASE / "summary.json").read_text())
        self.assertTrue(s["online_signing"])
        self.assertEqual(s["splits"]["dev"]["oracle_v02_ok"], 24)
        self.assertEqual(s["splits"]["heldout"]["oracle_v02_ok"], 8)
        self.assertEqual(s["n_events"], 142)

if __name__ == "__main__":
    unittest.main()
