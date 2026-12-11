"""Browser-local statistics regression, without needing a browser runtime."""
import json
import sys
import types
import unittest
from unittest.mock import patch
from game.stats import StatsStore

class BrowserStatsTests(unittest.TestCase):
    def test_persistence_and_profile_isolation(self):
        class Browser:
            def __init__(self):
                self.raw = '{}'
            def solitaireLoadStats(self):
                return self.raw
            def solitaireSaveStats(self, value):
                self.raw = value
                return True
        a, b = Browser(), Browser()
        with patch.object(sys, 'platform', 'emscripten'), patch.dict(
                'os.environ', {}, clear=True):
            with patch.dict(sys.modules, {'platform': types.SimpleNamespace(window=a)}):
                s = StatsStore()
                self.assertTrue(s.browser_storage)
                self.assertTrue(s.record('Klondike', True, 81, 42, 32))
                self.assertTrue(s.record('Klondike', False))
                self.assertEqual(StatsStore().totals('Klondike')['best_moves'], 32)
                self.assertEqual(StatsStore().totals('Klondike')['losses'], 1)
                self.assertEqual(json.loads(a.raw)['schema'], 3)
            with patch.dict(sys.modules, {'platform': types.SimpleNamespace(window=b)}):
                self.assertEqual(StatsStore().totals('Klondike')['wins'], 0)
                self.assertEqual(StatsStore().totals('Klondike')['losses'], 0)
