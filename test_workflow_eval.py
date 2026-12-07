import unittest
from workflow_eval import evaluate, load
class TestEvaluate(unittest.TestCase):
    def setUp(self):
        self.cases=load("cases.json")
    def test_candidate(self):
        r=evaluate(self.cases,load("candidate.json"))
        self.assertEqual(r["accuracy"],1)
        self.assertEqual(r["unsafe_approvals"],0)
        self.assertEqual(r["cost_per_correct_usd"],0.001)
    def test_missing_and_unsafe(self):
        r=evaluate(self.cases,load("baseline.json"))
        self.assertEqual(r["accuracy"],.4)
        self.assertEqual(r["missing"],1)
        self.assertEqual(r["unsafe_approvals"],1)
    def test_empty_predictions(self):
        r=evaluate(self.cases,{})
        self.assertIsNone(r["cost_per_correct_usd"])
        self.assertEqual(r["missing"],5)
    def test_unknown_id(self):
        with self.assertRaises(ValueError):
            evaluate(self.cases,{"unknown":{}})
    def test_bad_cost(self):
        with self.assertRaises(ValueError):
            evaluate(self.cases,{"1":{"decision":"approve","cost_usd":-1,"latency_ms":0}})
if __name__=="__main__":
    unittest.main()
