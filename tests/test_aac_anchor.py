import json, shutil, sys, tempfile, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import validate_bundle as V

BASE = ROOT / "results/external_scitt/capsule_anchor"

class TestAACAnchor(unittest.TestCase):
    def test_aac_anchor_valid_anchored(self):
        rep = V.validate_aac_anchor(BASE)
        self.assertTrue(rep["ok"], rep["errors"])
        self.assertEqual(rep["attestation_tier"], "anchored")
        self.assertTrue(rep["statement_signature_ok"])
        self.assertTrue(rep["receipt_ok"])
        self.assertEqual(rep["capsule_id"], "bc13cabed36ed85a066352328950602fb66431cd2db469834120a097d292bcfd")
        self.assertEqual(rep["leaf_index"], 95165)

    def test_aac_tampered_capsule_fails(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td) / "aac"; shutil.copytree(BASE, tmp)
            c = json.loads((tmp / "capsule.json").read_text()); c["gama_evidence"]["runs"] = 31
            (tmp / "capsule.json").write_text(json.dumps(c))
            self.assertFalse(V.validate_aac_anchor(tmp)["ok"])

    def test_aac_tampered_receipt_fails(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td) / "aac"; shutil.copytree(BASE, tmp)
            r = json.loads((tmp / "registration.json").read_text())
            import base64
            b = bytearray(base64.b64decode(r["receipt_b64"])); b[-1] ^= 1
            r["receipt_b64"] = base64.b64encode(bytes(b)).decode()
            (tmp / "registration.json").write_text(json.dumps(r))
            self.assertFalse(V.validate_aac_anchor(tmp)["ok"])

if __name__ == "__main__":
    unittest.main()
