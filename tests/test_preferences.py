import unittest
from fashionfinder.preferences import parse_constraints

class PreferencesTests(unittest.TestCase):
    def test_normalize(self):
        c = parse_constraints({"max_price_eur":100,"min_fibers":{"wool":80},"max_fibers":{"acrylic":0}})
        self.assertEqual(c.min_fibers,{"lana":80})
        self.assertEqual(c.max_fibers,{"acrilico":0})
    def test_conflict(self):
        with self.assertRaises(ValueError):
            parse_constraints({"min_fibers":{"lana":80,"cotone":30}})
    def test_unknown(self):
        with self.assertRaises(ValueError):
            parse_constraints({"min_fibers":{"mystery":80}})
