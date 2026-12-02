import unittest
from fashionfinder.extractors import extract_product

BASE = '<script type="application/ld+json">{"@type":"Product","name":"Coat"}</script>'
class HtmlMaterialsTests(unittest.TestCase):
    def test_visible(self):
        p=extract_product(BASE+"<p>Shell: 80% wool, 20% cotton</p><p>Lining: 100% polyester</p>")
        self.assertEqual(p["fibers"],{"lana":80,"cotone":20})
    def test_ambiguous(self):
        p=extract_product(BASE+"<p>Shell: 100% wool</p><p>Shell: 100% cotton</p>")
        self.assertFalse(p["composition_complete"])
    def test_script(self):
        p=extract_product(BASE+"<script>Shell: 100% wool</script>")
        self.assertFalse(p["composition_complete"])
