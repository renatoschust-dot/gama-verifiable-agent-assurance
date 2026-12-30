import json, sys, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import validate_bundle as V

class TestBundle(unittest.TestCase):
    def test_valid_mandates(self):
        for m in json.loads((ROOT / "examples/mandates/valid.json").read_text()):
            self.assertEqual(V.validate_mandate(m), [], m["mandate_id"])

    def test_rejected_mandates(self):
        for item in json.loads((ROOT / "examples/mandates/rejected.json").read_text()):
            self.assertNotEqual(V.validate_mandate(item["mandate"]), [], item["reason"])

    def test_sample_run_chain(self):
        run = json.loads((ROOT / "examples/sample_run/run_record.json").read_text())
        events = [json.loads(l) for l in (ROOT / "examples/sample_run/events.jsonl").read_text().splitlines() if l.strip()]
        self.assertEqual(V.validate_run(run, events), [])

    def test_tampered_event_fails(self):
        events = [json.loads(l) for l in (ROOT / "examples/sample_run/events.jsonl").read_text().splitlines() if l.strip()]
        events[2]["meta"]["payload"] = "tampered payload"
        self.assertTrue(V.validate_events(events))

if __name__ == "__main__":
    unittest.main()
