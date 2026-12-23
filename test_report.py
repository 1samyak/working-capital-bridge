import unittest
import json
from copy import deepcopy
from decimal import Decimal
from pathlib import Path

from working_capital_bridge import analyze


class TestReport(unittest.TestCase):
    def fixture(self):
        return json.loads(Path(__file__).with_name("example.json").read_text())

    def test_bridge(self):
        r=analyze(self.fixture())
        self.assertEqual(r["cash_effect"],Decimal(5)); self.assertTrue(r["reconciled"])
    def test_non_cash(self):
        d=self.fixture();d["accounts"][0]["noncash_change"]=0
        self.assertEqual(analyze(d)["cash_effect"],Decimal(-5))
    def test_duplicate_account(self):
        d=self.fixture();d["accounts"].append(d["accounts"][0])
        with self.assertRaises(ValueError):analyze(d)
    def test_bad_kind(self):
        d=self.fixture();d["accounts"][0]["kind"]="finance"
        with self.assertRaises(ValueError):analyze(d)
    def test_tolerance(self):
        d=self.fixture();d["reported_cash_effect"]="5.011"
        self.assertFalse(analyze(d)["reconciled"])
    def test_negative_balance(self):
        d=self.fixture();d["accounts"][0]["opening"]=-1
        with self.assertRaises(ValueError):analyze(d)
    def test_unordered_period(self):
        d=self.fixture();d["end"]="2025-12-31"
        with self.assertRaises(ValueError):analyze(d)

if __name__ == "__main__":
    unittest.main()
