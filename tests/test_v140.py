"""v1.4 portable logic tests. No pygame/Juno installation required."""
import copy
import json
import random
import sys
import tempfile
import types
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
if 'game' not in sys.modules:
    pkg = types.ModuleType('game')
    pkg.__path__ = [str(ROOT / 'game')]
    sys.modules['game'] = pkg

from game.catalog import DIFFICULTY, MENU_COLUMNS, ORDERED_NAMES, ordered_variants
from game.extra_games import Card, ExtraGame
from game.hints import special_hints, classic_hints
from game.more_games import MoreGame
from game.novel_games import NOVEL_GAMES, NovelGame
from game.quick_rules import QUICK_RULES
from game.rules import VARIANTS, SPECIAL_VARIANTS
from game.stats import StatsStore
from game.table import Table


class V140Test(unittest.TestCase):
    def fresh_family(self):
        m = ExtraGame('Australian Patience Temptation', seed=123)
        m.tableau = [[] for _ in range(7)]
        m.foundations = [[] for _ in range(4)]
        m.stock, m.waste = [], []
        return m

    def test_registry_is_exactly_24_and_no_birthday(self):
        names = [v.name for v in VARIANTS + SPECIAL_VARIANTS]
        self.assertEqual(len(names), 24)
        self.assertEqual(set(names), set(ORDERED_NAMES))
        self.assertNotIn('Birthday', names)
        self.assertNotIn('Birthday', NOVEL_GAMES)
        self.assertEqual(len(ordered_variants(VARIANTS+SPECIAL_VARIANTS)), 24)
        for name in names:
            self.assertEqual(len(QUICK_RULES[name]), 6)
            self.assertIn(DIFFICULTY[name], (1, 2, 3, 4))
        for column in MENU_COLUMNS:
            for name, group in column:
                self.assertTrue(name)
                levels = [DIFFICULTY[g] for g in group]
                self.assertEqual(levels, sorted(levels))

    def test_family_ascending_join(self):
        m = self.fresh_family()
        m.tableau[0] = [Card(5, 0), Card(6, 0)]
        m.tableau[1] = [Card(7, 0), Card(8, 0)]
        self.assertTrue(m.move(('t', 1, 0), ('t', 0, 0)))
        self.assertEqual([c.rank for c in m.tableau[0]], [5, 6, 7, 8])
        self.assertTrue(m.undo())
        self.assertEqual([c.rank for c in m.tableau[1]], [7, 8])

    def test_family_descending_join(self):
        m = self.fresh_family()
        m.tableau[0] = [Card(8, 1), Card(7, 1)]
        m.tableau[1] = [Card(6, 1), Card(5, 1)]
        self.assertTrue(m.move(('t', 1, 0), ('t', 0, 0)))
        self.assertEqual([c.rank for c in m.tableau[0]], [8, 7, 6, 5])

    def test_family_join_direction_conflict(self):
        m = self.fresh_family()
        m.tableau[0] = [Card(5, 1), Card(6, 1)]
        m.tableau[1] = [Card(5, 1), Card(4, 1)]
        old = copy.deepcopy(m.tableau)
        self.assertFalse(m.move(('t', 1, 0), ('t', 0, 0)))
        self.assertEqual(m.tableau, old)
        self.assertIn('direction', m.message)

    def test_family_packet_head_direction_conflict(self):
        m = self.fresh_family()
        m.tableau[0] = [Card(5, 1), Card(6, 1)]
        m.tableau[1] = [Card(7, 1), Card(6, 1), Card(3, 2)]
        self.assertFalse(m.move(('t', 1, 0), ('t', 0, 0)))

    def test_family_yukon_style_unordered_tail(self):
        m = self.fresh_family()
        m.tableau[0] = [Card(8, 0), Card(7, 0)]
        m.tableau[1] = [Card(6, 0), Card(11, 2), Card(5, 1)]
        self.assertTrue(m.move(('t', 1, 0), ('t', 0, 0)))
        self.assertEqual([c.rank for c in m.tableau[0]], [8,7,6,11,5])

    def test_family_no_cross_suit_or_wrap(self):
        m = self.fresh_family()
        m.tableau[0] = [Card(8, 1)]
        m.tableau[1] = [Card(7, 0)]
        self.assertFalse(m.move(('t',1,0),('t',0,0)))
        m.tableau[0] = [Card(13,0)]
        m.tableau[1] = [Card(1,0)]
        self.assertFalse(m.move(('t',1,0),('t',0,0)))

    def test_family_aces_and_kings_empty(self):
        m = self.fresh_family()
        m.tableau[0] = [Card(1,0)]
        self.assertTrue(m.move(('t',0,0),('t',1,0)))
        m.tableau[0] = [Card(13,0)]
        self.assertTrue(m.move(('t',0,0),('t',2,0)))

    def test_family_foundation_two_directions_independent(self):
        m = self.fresh_family()
        m.tableau[0] = [Card(1,0)]
        m.tableau[1] = [Card(13,1)]
        self.assertTrue(m.move(('t',0,0),('f',0,0)))
        self.assertTrue(m.move(('t',1,0),('f',1,0)))
        m.tableau[0] = [Card(2,0)]
        m.tableau[1] = [Card(12,1)]
        self.assertTrue(m.move(('t',0,0),('f',0,0)))
        self.assertTrue(m.move(('t',1,0),('f',1,0)))
        m.tableau[0] = [Card(3,1)]
        self.assertFalse(m.move(('t',0,0),('f',1,0)))

    def test_family_stock_one_redeal_undo(self):
        m = ExtraGame('Australian Patience Temptation', seed=89)
        while m.stock:
            self.assertTrue(m.draw())
        self.assertEqual(m.redeals_remaining,1)
        self.assertTrue(m.draw())
        self.assertEqual(m.redeals_remaining,0)
        self.assertTrue(m.undo())
        self.assertEqual(m.redeals_remaining,1)
        self.assertFalse(m.stock)

    def test_deterministic_seed_all_engines(self):
        for name in ORDERED_NAMES:
            if name in [v.name for v in VARIANTS]:
                variant = next(v for v in VARIANTS if v.name == name)
                def build():
                    return Table(variant, random.Random(987654)).columns
            elif name in [v.name for v in SPECIAL_VARIANTS]:
                cls = (MoreGame if name in ('Golf','TriPeaks','Relaxed Pyramid','Scorpion II')
                       else NovelGame if name in NOVEL_GAMES else ExtraGame)
                def build():
                    m = cls(name,seed=987654)
                    return m.tableau, getattr(m, 'board', None), getattr(m, 'grid', None),m.stock
            with self.subTest(game=name):
                def serial(obj):
                    return repr(obj)
                self.assertEqual(serial(build()),serial(build()))

    def test_hint_keeps_state_and_history_unchanged(self):
        for name in ('FreeCell','Australian Patience Temptation','Eight Off','Addiction Solitaire',
                     'Golf','TriPeaks','Relaxed Pyramid','Scorpion II','Black Hole',
                     'Zodiac','Beleaguered Castle'):
            cls = MoreGame if name in ('Golf','TriPeaks','Relaxed Pyramid','Scorpion II') else NovelGame if name in NOVEL_GAMES else ExtraGame
            m=cls(name,seed=42)
            state = repr((m.__dict__))
            # compare actual pile snapshots, not repr random.Random object
            before = repr((getattr(m,'tableau',None),getattr(m,'board',None),
                           getattr(m,'grid',None),m.stock,m.waste,m.history))
            with self.subTest(game=name):
                examples = special_hints(m)
                self.assertLessEqual(len(examples),3)
                self.assertEqual(before,repr((getattr(m,'tableau',None),getattr(m,'board',None),
                           getattr(m,'grid',None),m.stock,m.waste,m.history)))
        table=Table(VARIANTS[0],random.Random(42))
        before=repr(table.columns)
        self.assertLessEqual(len(classic_hints(table)),3)
        self.assertEqual(before,repr(table.columns))

    def test_hint_smoke_all_24_variants(self):
        for v in ordered_variants(VARIANTS + SPECIAL_VARIANTS):
            with self.subTest(game=v.name):
                if v.name in [item.name for item in VARIANTS]:
                    game=Table(v,random.Random(57))
                    self.assertLessEqual(len(classic_hints(game)),3)
                else:
                    cls = (MoreGame if v.name in ('Golf','TriPeaks','Relaxed Pyramid','Scorpion II')
                           else NovelGame if v.name in NOVEL_GAMES else ExtraGame)
                    model=cls(v.name,seed=57)
                    self.assertLessEqual(len(special_hints(model)),3)

    def test_stats_persistence(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'stats.json'
            store=StatsStore(path)
            self.assertEqual(store.totals('Family Patience')['wins'],0)
            self.assertTrue(store.record('Family Patience',won=True))
            self.assertTrue(store.record('Family Patience',won=False))
            other=StatsStore(path)
            self.assertEqual(other.totals('Australian Patience Temptation')['wins'], 1)
            self.assertEqual(other.totals('Australian Patience Temptation')['losses'], 1)
            self.assertEqual(json.loads(path.read_text())['schema'],3)


if __name__=='__main__':
    unittest.main()
