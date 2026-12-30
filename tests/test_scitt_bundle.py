import json, shutil, sys, tempfile, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import signing, transparency_log as TL
import validate_bundle as V

SCITT = ROOT / "results/lumi_scitt"
ONLINE = ROOT / "results/lumi_online_evidence"

class TestScittBundle(unittest.TestCase):
    def test_scitt_bundle_valid(self):
        rep = V.validate_scitt_bundle(SCITT, ONLINE)
        self.assertTrue(rep["ok"], rep["errors"])
        self.assertEqual(rep["n_statements"], 32)
        self.assertEqual(rep["n_receipts"], 32)
        self.assertEqual(rep["tree_size"], 32)
        self.assertTrue(rep["checkpoint_sig_ok"])
        self.assertFalse(rep["external_ts_registered"])

    def test_checkpoint_signature(self):
        ck = json.loads((SCITT / "checkpoint.json").read_text())
        pub = signing.load_public(ROOT / "keys/transparency_ed25519.pub.pem")
        self.assertTrue(signing.verify_obj(ck, pub))
        ck["root_hash"] = "0" * 64
        self.assertFalse(signing.verify_obj(ck, pub))

    def test_tampered_statement_fails(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            shutil.copytree(SCITT, tmp / "scitt")
            shutil.copytree(ONLINE, tmp / "online")
            p = tmp / "scitt/statements.jsonl"
            lines = p.read_text().splitlines()
            st = json.loads(lines[0]); st["outcome"] = "tampered"; lines[0] = json.dumps(st)
            p.write_text("\n".join(lines) + "\n")
            rep = V.validate_scitt_bundle(tmp / "scitt", tmp / "online")
            self.assertFalse(rep["ok"])

    def test_tampered_receipt_fails(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            shutil.copytree(SCITT, tmp / "scitt")
            shutil.copytree(ONLINE, tmp / "online")
            p = tmp / "scitt/receipts.jsonl"
            lines = p.read_text().splitlines()
            r = json.loads(lines[0]); r["inclusion_proof"][0]["hash"] = "0" * 64; lines[0] = json.dumps(r)
            p.write_text("\n".join(lines) + "\n")
            rep = V.validate_scitt_bundle(tmp / "scitt", tmp / "online")
            self.assertFalse(rep["ok"])

if __name__ == "__main__":
    unittest.main()
