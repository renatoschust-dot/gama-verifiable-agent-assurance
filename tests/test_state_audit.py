import json, sys, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import state_audit as S

class TestStateAudit(unittest.TestCase):
    def test_state_audit_result(self):
        r = json.loads((ROOT / "results/state_audit.json").read_text())
        self.assertTrue(r["ok"])
        self.assertTrue(all(c["ok"] for c in r["controls"]))
        self.assertEqual(len(r["controls"]), 5)

if __name__ == "__main__":
    unittest.main()
