import unittest
from fashionfinder.search import canonical
from fashionfinder.extractors import extract_product

class SearchExtractTests(unittest.TestCase):
    def test_tracking(self):
        self.assertEqual(canonical("https://SHOP.example/p?id=2&utm_source=x#top"), "https://shop.example/p?id=2")
    def test_bad_scheme(self):
        self.assertIsNone(canonical("javascript:alert(1)"))
    def test_product(self):
        html = '<script type="application/ld+json">{"@type":"Product","name":"Coat","offers":{"price":"99.90","priceCurrency":"EUR"},"material":"80% wool"}</script>'
        product = extract_product(html)
        self.assertEqual(product["price_eur"], 99.9)
        self.assertIsNone(product["fibers"])
    def test_currency(self):
        html = '<script type="application/ld+json">{"@type":"Product","offers":{"price":99,"priceCurrency":"USD"}}</script>'
        self.assertIsNone(extract_product(html)["price_eur"])
    def test_no_product(self):
        self.assertIsNone(extract_product("<html></html>"))
