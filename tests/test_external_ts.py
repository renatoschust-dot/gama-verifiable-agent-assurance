import json, shutil, sys, tempfile, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import validate_bundle as V

EXT = ROOT / "results/external_scitt"
SCITT = ROOT / "results/lumi_scitt"

class TestExternalTS(unittest.TestCase):
    def test_external_anchor_valid(self):
        rep = V.validate_external_scitt(EXT, SCITT)
        self.assertTrue(rep["ok"], rep["errors"])
        self.assertTrue(rep["inclusion_proof_ok"])
        self.assertTrue(rep["sth_signature_ok"])
        self.assertTrue(rep["cose_receipt_ok"])
        self.assertTrue(rep["external_ts_registered"])
        self.assertEqual(rep["leaf_index"], 95094)
        self.assertEqual(rep["tree_size"], 95095)
        self.assertTrue(rep["statements_ok"])
        self.assertEqual(rep["n_statements_verified"], 32)
        self.assertEqual(rep["statements_leaf_min"], 95095)
        self.assertEqual(rep["statements_leaf_max"], 95126)

    def test_tampered_sth_fails(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td) / "ext"; shutil.copytree(EXT, tmp)
            sth = json.loads((tmp / "sth.json").read_text()); sth["root_hash"] = "0" * 64
            (tmp / "sth.json").write_text(json.dumps(sth))
            self.assertFalse(V.validate_external_scitt(tmp, SCITT)["ok"])

    def test_tampered_inclusion_proof_fails(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td) / "ext"; shutil.copytree(EXT, tmp)
            inc = json.loads((tmp / "inclusion.json").read_text()); inc["audit_path"][0] = "0" * 64
            (tmp / "inclusion.json").write_text(json.dumps(inc))
            self.assertFalse(V.validate_external_scitt(tmp, SCITT)["ok"])

    def test_tampered_cose_receipt_fails(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td) / "ext"; shutil.copytree(EXT, tmp)
            reg = json.loads((tmp / "registration.json").read_text())
            b = bytearray(__import__("base64").b64decode(reg["receipt_b64"])); b[-1] ^= 1
            import base64
            reg["receipt_b64"] = base64.b64encode(bytes(b)).decode()
            (tmp / "registration.json").write_text(json.dumps(reg))
            self.assertFalse(V.validate_external_scitt(tmp, SCITT)["ok"])

if __name__ == "__main__":
    unittest.main()
