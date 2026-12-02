import unittest
from fashionfinder.materials import parse_main

class MaterialsTests(unittest.TestCase):
    def test_shell_lining(self):
        self.assertEqual(parse_main("Shell: 80% wool, 20% cotton; Lining: 100% polyester"), ({"lana":80,"cotone":20}, True))
    def test_unknown_scope(self):
        self.assertEqual(parse_main("100% wool"), ({}, False))
    def test_unknown_fiber(self):
        self.assertEqual(parse_main("Shell: 80% wool, 20% unknown"), ({}, False))
    def test_incomplete(self):
        self.assertEqual(parse_main("Shell: 80% wool"), ({}, False))
    def test_decimal(self):
        self.assertEqual(parse_main("Esterno: 99,5% lana, 0,5% elastan"), ({"lana":99.5,"elastan":0.5}, True))
    def test_multiple_shells(self):
        self.assertEqual(parse_main("Shell: 100% wool; Shell: 100% cotton"), ({}, False))
