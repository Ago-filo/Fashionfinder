import unittest
from fashionfinder.images import image_url

class ImageTests(unittest.TestCase):
    def test_relative(self):
        self.assertEqual(image_url({"source_url":"https://example.com/p","image":["/a.jpg"]}),"https://example.com/a.jpg")
    def test_missing(self):
        self.assertIsNone(image_url({"source_url":"https://example.com/p"}))
