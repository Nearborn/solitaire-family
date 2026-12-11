"""v1.5 historical and game-performance data regression tests."""
import json
import random
import sys
import tempfile
import types
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if 'game' not in sys.modules:
    pkg = types.ModuleType('game')
    pkg.__path__ = [str(ROOT / 'game')]
    sys.modules['game'] = pkg

from game.stats import StatsStore, format_duration, info_lines
from game.extra_games import ExtraGame, Card
from game.table import Table, column, move_to
from game.rules import KLONDIKE
from game.hints import special_hints


class PerformanceTests(unittest.TestCase):
    def test_best_time_best_moves_average_last_are_distinct(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'stats.json'
            stats = StatsStore(path)
            stats.record('FreeCell', True, elapsed_seconds=120, seed=101, moves=80)
            stats.record('FreeCell', True, elapsed_seconds=150, seed=102, moves=50)
            stats.record('FreeCell', True, elapsed_seconds=180, seed=103, moves=95)
            stats.record('FreeCell', False)
            result = StatsStore(path).totals('FreeCell')
            self.assertEqual(result['wins'], 3)
            self.assertEqual(result['losses'], 1)
            self.assertEqual(result['best_seconds'], 120)
            self.assertEqual(result['best_seconds_moves'], 80)
            self.assertEqual(result['best_moves'], 50)
            self.assertEqual(result['best_moves_seconds'], 150)
            self.assertEqual(result['last_win_seconds'], 180)
            self.assertEqual(result['last_win_moves'], 95)
            self.assertEqual(result['last_win_seed'], 103)
            self.assertEqual(result['timed_wins'], 3)
            self.assertEqual(result['move_wins'], 3)
            self.assertEqual(result['win_moves_total'], 225)
            self.assertEqual(result['win_seconds_total'], 450)
            info = '\n'.join(info_lines(result, 999))
            self.assertIn('Deal #999', info)
            self.assertIn('Won 3 / Lost 1', info)
            self.assertIn('Fastest win: 2:00  |  80 moves', info)
            self.assertIn('Fewest moves: 50 moves  |  2:30', info)
            self.assertIn('Average win: 2:30  |  75.0 moves', info)
            self.assertIn('Last win: 3:00  |  95 moves  |  Seed #103', info)
            self.assertEqual(json.loads(path.read_text())['schema'], 3)

    def test_tie_breakers_preserve_corresponding_pair(self):
        with tempfile.TemporaryDirectory() as folder:
            s = StatsStore(Path(folder) / 'stats.json')
            for t, moves in [(100, 49), (100, 42), (150, 42), (90, 70)]:
                s.record('Australian Patience Temptation', True, elapsed_seconds=t,
                         seed=1, moves=moves)
            r = s.totals('Australian Patience Temptation')
            self.assertEqual((r['best_seconds'], r['best_seconds_moves']), (90, 70))
            self.assertEqual((r['best_moves'], r['best_moves_seconds']), (42, 100))

    def test_schema_two_preserves_time_and_win_rate_without_inventing_moves(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'stats.json'
            path.write_text(json.dumps({'schema': 2, 'games': {'FreeCell': {
                'wins': 4, 'losses': 3, 'timed_wins': 2,
                'win_seconds_total': 80, 'best_seconds': 35,
                'last_win_seconds': 45, 'last_win_seed': 1709}}}))
            stats = StatsStore(path)
            rec = stats.totals('FreeCell')
            self.assertEqual(rec['best_seconds'], 35)
            self.assertEqual(rec['win_moves_total'], 0)
            self.assertIsNone(rec['best_moves'])
            stats.record('FreeCell', True, elapsed_seconds=55, moves=23, seed=1710)
            new = StatsStore(path).totals('FreeCell')
            self.assertEqual((new['wins'], new['losses']), (5, 3))
            self.assertEqual((new['timed_wins'], new['move_wins']), (3, 1))
            self.assertEqual((new['best_seconds'], new['best_seconds_moves']), (35, None))
            self.assertEqual((new['last_win_seed'], new['last_win_moves']), (1710, 23))
            self.assertIn('23.0 moves', info_lines(new, 1710)[3])

    def test_family_patience_renamed_and_merged(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'stats.json'
            path.write_text(json.dumps({'schema': 2, 'games': {
                'Family Patience': {'wins': 2, 'losses': 1, 'timed_wins': 1,
                                    'win_seconds_total': 70, 'best_seconds': 70,
                                    'last_win_seconds': 70, 'last_win_seed': 88},
                'Australian Crosscurrent': {'wins': 1, 'losses': 2, 'timed_wins': 1,
                                            'win_seconds_total': 50,
                                            'best_seconds': 50, 'last_win_seconds': 50,
                                            'last_win_seed': 99}}}))
            stats = StatsStore(path)
            self.assertNotIn('Family Patience', stats.data)
            result = stats.totals('Australian Patience Temptation')
            self.assertEqual((result['wins'], result['losses']), (3, 3))
            self.assertEqual((result['best_seconds'], result['timed_wins']), (50, 2))

    def test_history_defines_net_moves_after_undo(self):
        m = ExtraGame('Australian Patience Temptation', seed=1)
        m.tableau = [[Card(1, 0)], [Card(13, 1)], [], [], [], [], []]
        m.foundations = [[] for _ in range(4)]
        m.stock, m.waste = [], []
        self.assertTrue(m.move(('t', 0, 0), ('t', 2, 0)))
        self.assertTrue(m.move(('t', 1, 0), ('t', 3, 0)))
        self.assertEqual(len(m.history), 2)
        self.assertTrue(m.undo())
        self.assertEqual(len(m.history), 1)
        self.assertEqual(len(special_hints(m)), len(special_hints(m)))
        self.assertEqual(len(m.history), 1)

    def test_timing_and_move_format_initial_empty(self):
        r = StatsStore(Path('/does-not-exist/stats-test.json')).totals('FreeCell')
        shown = info_lines(r, 3)
        self.assertIn('Won 0 / Lost 0', shown[0])
        self.assertIn('— moves', shown[1])
        self.assertEqual(format_duration(3700), '1:01:40')


if __name__ == '__main__':
    unittest.main()
