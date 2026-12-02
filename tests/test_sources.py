import unittest
from fashionfinder.sources import targeted
class SourcesTests(unittest.TestCase):
    def test_targeted(self):
        self.assertEqual(targeted(["coat"],["COS","unknown"]),["coat","coat site:cos.com"])
    def test_empty(self):
        self.assertEqual(targeted([],["COS"]),[])
