import unittest
from fashionfinder.filters import Constraints, evaluate
from fashionfinder.vision import parse_analysis

class CoreTests(unittest.TestCase):
    def test_unknown(self):
        self.assertFalse(evaluate(Constraints(min_fibers={"lana": 80}))[0])
    def test_pass(self):
        self.assertTrue(evaluate(Constraints(100, {"lana": 80}, {"acrilico": 0}), 90, {"lana": 90, "cotone": 10}, True)[0])
    def test_over_budget(self):
        self.assertFalse(evaluate(Constraints(100), 101)[0])
    def test_unknown_max(self):
        self.assertFalse(evaluate(Constraints(max_fibers={"acrilico": 0}), fibers={"lana": 80})[0])
    def test_parse(self):
        self.assertEqual(parse_analysis('{"description":"cappotto","queries":["lana","lana"]}')["queries"], ["lana"])
    def test_invalid(self):
        with self.assertRaises(ValueError):
            parse_analysis('{"description":"x","queries":[]}')

if __name__ == "__main__":
    unittest.main()
