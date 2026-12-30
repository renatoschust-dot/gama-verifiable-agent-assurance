import hashlib, json, sys, tempfile, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import adapters

class TestAdapters(unittest.TestCase):
    def test_trace_adapter_isolated_path(self):
        old = adapters.TRACE_PATH
        try:
            with tempfile.TemporaryDirectory() as td:
                adapters.TRACE_PATH = Path(td) / "trace.jsonl"
                rec = adapters.trace_event("test prompt", "route-x", {"ok": True}, 0.12)
                self.assertTrue(rec["ok"])
                self.assertTrue(adapters.TRACE_PATH.exists())
                self.assertEqual(adapters.TRACE_PATH.parent, Path(td))
        finally:
            adapters.TRACE_PATH = old

    def test_exact_number_gate(self):
        r = adapters.exact_number_check("Rezultat je 34 KM.", ["17% od 200 je 34 KM."])
        self.assertTrue(r["ok"]); self.assertEqual(r["missing_numbers"], [])
        r2 = adapters.exact_number_check("Rezultat je 35 KM.", ["17% od 200 je 34 KM."])
        self.assertFalse(r2["ok"]); self.assertEqual(r2["missing_numbers"], ["35"])

    def test_heldout_manifest(self):
        man = json.loads((ROOT / "pilot/heldout_manifest.json").read_text())
        h = hashlib.sha256((ROOT / man["heldout_file"]).read_bytes()).hexdigest()
        self.assertEqual(h, man["sha256"])
        self.assertEqual(man["n"], 8)

    def test_replay_audit_result(self):
        r = json.loads((ROOT / "results/replay_audit.json").read_text())
        self.assertTrue(r["ok"])
        self.assertTrue(r["deterministic_replay"])
        self.assertTrue(all(c["ok"] for c in r["controls"]))

if __name__ == "__main__":
    unittest.main()
