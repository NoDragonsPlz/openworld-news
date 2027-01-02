import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from source_registry import approved_feed, approved_article

class SourceTests(unittest.TestCase):
    def test_unknown(self):
        with self.assertRaises(ValueError):
            approved_feed("unknown")
        self.assertFalse(approved_article("unknown", "https://earthquake.usgs.gov/event"))
    def test_allowed(self):
        self.assertTrue(approved_article("usgs", "https://earthquake.usgs.gov/event"))
    def test_rejected(self):
        for url in ("http://earthquake.usgs.gov/event", "https://earthquake.usgs.gov.evil.test/event", "https://earthquake.usgs.gov@evil.test/event", "https://earthquake.usgs.gov/\nfoo", None):
            self.assertFalse(approved_article("usgs", url))

if __name__ == "__main__":
    unittest.main()
