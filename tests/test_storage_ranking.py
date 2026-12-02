import unittest
import tempfile
from pathlib import Path
from fashionfinder.storage import Storage
from fashionfinder.ranking import score

class StorageRankingTests(unittest.TestCase):
    def test_storage(self):
        with tempfile.TemporaryDirectory() as d:
            s=Storage(Path(d)/"test.db")
            s.favorite("https://example.com/p","Coat")
            self.assertEqual(len(s.favorites()),1)
            s.remove("https://example.com/p")
            self.assertEqual(s.favorites(),[])
            s.record("lana",["coat"])
            self.assertEqual(len(s.history()),1)
    def test_score(self):
        self.assertEqual(score(100,80,60),89)
    def test_missing(self):
        self.assertIsNone(score(None,80,60))
