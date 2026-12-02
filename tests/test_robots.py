import unittest
from unittest.mock import Mock, patch
from fashionfinder.pages import robots_allowed

class RobotsTests(unittest.TestCase):
    def check(self,status,body=b""):
        session=Mock()
        response=session.get.return_value.__enter__.return_value
        response.status_code=status
        response.iter_content.return_value=[body]
        with patch("fashionfinder.pages.public_url"):
            return robots_allowed(session,"https://example.com/product")
    def test_denied(self):
        self.assertFalse(self.check(200,b"User-agent: *\nDisallow: /product"))
    def test_missing(self):
        self.assertTrue(self.check(404))
    def test_unavailable(self):
        self.assertFalse(self.check(503))
    def test_allowed(self):
        self.assertTrue(self.check(200,b"User-agent: *\nDisallow: /private"))
