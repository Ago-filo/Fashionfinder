import unittest
import tempfile
from pathlib import Path
from fashionfinder.cache import ProductCache

class CacheTests(unittest.TestCase):
    def test_roundtrip(self):
        with tempfile.TemporaryDirectory() as d:
            c=ProductCache(Path(d)/"cache.db")
            self.assertIsNone(c.get("x"))
            c.put("x",{"price_eur":20})
            self.assertEqual(c.get("x"),{"price_eur":20})
            c.clear()
            self.assertIsNone(c.get("x"))
    def test_expired(self):
        with tempfile.TemporaryDirectory() as d:
            c=ProductCache(Path(d)/"cache.db",ttl=0)
            c.put("x",{"price_eur":20})
            self.assertIsNone(c.get("x"))
