import tempfile
import unittest
from pathlib import Path
from src.patent_model.ledger import SmartAdaptLedger
from src.patent_model.sal import SALNode
from src.patent_model.traffic import make_training_data, make_demo_stream
from src.patent_model.dyadt import DyADT
from src.patent_model.remediation import execute_remediation

class PatentPrototypeTests(unittest.TestCase):
    def test_ledger_append_and_verify(self):
        with tempfile.TemporaryDirectory() as tmp:
            ledger = SmartAdaptLedger(Path(tmp) / "ledger.jsonl")
            ledger.append("TEST", {"value": 123})
            ledger.append("TEST", {"value": 456})
            valid, message = ledger.verify()
            self.assertTrue(valid, message)
            self.assertEqual(ledger.count(), 2)

    def test_sal_mode_and_recovery(self):
        node = SALNode("SAL-test")
        self.assertEqual(node.collect({"packets_per_sec": 100, "request_rate": 50})["sal_mode"], "energy_saving")
        self.assertEqual(node.collect({"packets_per_sec": 2000, "request_rate": 1500})["sal_mode"], "high_performance")
        self.assertTrue(node.diagnose_and_heal("NetworkAttack")["healthy_after_recovery"])

    def test_detector_trains_and_predicts(self):
        detector = DyADT(seed=10)
        metrics = detector.fit(make_training_data(600, seed=10))
        self.assertGreaterEqual(metrics["accuracy"], 0.70)
        result = detector.detect_one(make_demo_stream(11).iloc[30])
        self.assertIn(result["severity"], ["NORMAL", "LOW", "MEDIUM", "HIGH"])

    def test_remediation_is_simulated(self):
        result = execute_remediation({"severity": "HIGH"}, {"source_ip": "198.51.100.4"})
        self.assertIn("SIMULATED", result["action"])
        self.assertTrue(result["simulated_only"])

if __name__ == "__main__":
    unittest.main()
