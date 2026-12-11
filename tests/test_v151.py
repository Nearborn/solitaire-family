"""v1.5.1: rendering semantics, touch anchor, live-rule hint audit, migrations."""
import copy
import json
import random
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
# Reuse the test suite's stand-in for Pygame when the Juno runtime is absent.
from test_ui_v141 import Rect

if not hasattr(Rect, 'copy'):
    Rect.copy = lambda self: Rect(self.x, self.y, self.width, self.height)
if not hasattr(Rect, 'clip'):
    def _clip(self, other):
        x0, y0 = max(self.left, other.left), max(self.top, other.top)
        x1, y1 = min(self.right, other.right), min(self.bottom, other.bottom)
        return Rect(x0, y0, max(0, x1-x0), max(0, y1-y0))
    Rect.clip = _clip

from game.cards import Card as ClassicCard
from game.catalog import ORDERED_NAMES, ordered_variants
from game.drag import Drag, dragged_card_position
from game.extra_games import ExtraGame, Card
from game.hints import classic_hints, special_hints
from game.layout import Layout
from game.more_games import MoreGame
from game.novel_games import NOVEL_GAMES, NovelGame
from game.paint import Painter
from game.rules import KLONDIKE, VARIANTS, SPECIAL_VARIANTS
from game.stats import StatsStore
from game.table import Table, move_to, deal_from_stock, recycle_waste

MORE_NAMES = {'Golf', 'TriPeaks', 'Relaxed Pyramid', 'Scorpion II'}
CLASSIC_NAMES = {v.name for v in VARIANTS}


def special_model(name, seed):
    kind = MoreGame if name in MORE_NAMES else NovelGame if name in NOVEL_GAMES else ExtraGame
    return kind(name, seed=seed)


class PatchTests(unittest.TestCase):
    def test_new_name_registered_once_and_legacy_name_absent(self):
        self.assertEqual(len(ORDERED_NAMES), 24)
        self.assertIn('Australian Patience Temptation', ORDERED_NAMES)
        self.assertNotIn('Australian Crosscurrent', ORDERED_NAMES)
        self.assertEqual(len(ordered_variants(VARIANTS + SPECIAL_VARIANTS)), 24)
        named = [v for v in SPECIAL_VARIANTS if v.name == 'Australian Patience Temptation']
        self.assertEqual(named[0].short_name, 'Temptation')

    def test_drag_by_upper_right_corner(self):
        layout = Layout(1280, 720, KLONDIKE)
        point = (800, 320)
        x, y = dragged_card_position(point, layout.card_width, layout.card_height)
        self.assertLess(x, point[0] - layout.card_width)
        self.assertGreater(y, point[1])
        d = Drag(layout)
        d.source = ('tableau', 0)
        d.press_point = (700, 300)
        d.move(point)
        self.assertEqual(d.position, (x, y))

    def test_special_drop_uses_visible_card_not_finger(self):
        from game.extra_board import SpecialBoard
        board = SpecialBoard('FreeCell', seed=1)
        board.layout_for_drag_size = (80, 110)
        # Pointer is far right of the destination card (upper-right grip).
        pointer = (330, 210)
        x, y = dragged_card_position(pointer, 80, 110)
        board.regions = [(Rect(x, y, 80, 110), ('t', 2, 3)),
                         (Rect(315, 195, 80, 110), ('t', 3, 1))]
        self.assertEqual(board.drag_target(pointer), ('t', 2, 3))
        self.assertEqual(board.hit(pointer), ('t', 3, 1))

    def test_special_quick_release_without_motion_event(self):
        from game.extra_board import SpecialBoard
        board = SpecialBoard('FreeCell', seed=1)
        board.layout_for_drag_size = (80, 110)
        src_idx = len(board.model.tableau[0]) - 1
        board.regions = [(Rect(400, 200, 80, 110), ('t', 0, src_idx)),
                         (Rect(100, 200, 80, 110), ('c', 0, 0))]
        board.press((430, 240))
        self.assertFalse(board.dragging)
        before = len(board.model.tableau[0])
        self.assertEqual(board.release((190, 193)), 'move')
        self.assertEqual(len(board.model.tableau[0]), before - 1)
        self.assertIsNotNone(board.model.cells[0])

    def test_golf_quick_release_without_motion_event(self):
        from game.more_board import MoreBoard
        board = MoreBoard('Golf', seed=1)
        board.layout_for_drag_size = (80, 110)
        board.model.tableau[0] = [Card(5, 1)]
        board.model.waste = [Card(6, 0)]
        board.regions = [(Rect(400, 200, 80, 110), ('t', 0, 0)),
                         (Rect(100, 200, 80, 110), ('w', 0, 0))]
        board.press((430, 240))
        self.assertEqual(board.release((190, 193)), 'move')
        self.assertEqual(board.model.tableau[0], [])
        self.assertEqual(board.model.waste[-1], Card(5, 1))

    def test_freecell_source_packet_and_destination_only_last_card(self):
        model = ExtraGame('FreeCell', seed=2)
        model.tableau[0] = [Card(9, 0), Card(8, 1), Card(7, 0)]
        model.tableau[1] = [Card(10, 1), Card(9, 0), Card(8, 1)]
        model.tableau[2] = []
        regions = []
        for pile, x in ((0, 20), (1, 120)):
            for idx in range(3):
                regions.append((Rect(x, 200 + 24 * idx, 80, 110), ('t', pile, idx)))
        regions.append((Rect(220, 200, 80, 110), ('t', 2, 0)))
        painter = Painter.__new__(Painter)
        g = SimpleNamespace(special=SimpleNamespace(model=model, regions=regions))
        packet = painter._hint_rect(g, ('t', 0, 1), count=2)
        target = painter._hint_rect(g, ('t', 1, 0), destination=True)
        empty_target = painter._hint_rect(g, ('t', 2, 0), destination=True)
        self.assertEqual((packet.y, packet.height), (224, 134))
        self.assertEqual((target.y, target.height), (248, 110))
        self.assertEqual((empty_target.y, empty_target.height), (200, 110))

    def test_every_suggested_hint_passes_actual_game_rules(self):
        for variant in ordered_variants(VARIANTS + SPECIAL_VARIANTS):
            for seed in (7, 17, 71):
                with self.subTest(variant=variant.name, seed=seed):
                    if variant.name in CLASSIC_NAMES:
                        table = Table(variant, random.Random(seed))
                        before = repr((table.columns, table.stock, table.waste,
                                       table.foundations, table.history))
                        hints = classic_hints(table, limit=128)
                        for src, dst, _, count in hints:
                            self.assertTrue(
                                (deal_from_stock(table) is not None or
                                 recycle_waste(table) is not None) if src == dst else
                                move_to(table, src, count, dst) is not None,
                                (variant.name, src, dst))
                        self.assertEqual(before, repr((table.columns, table.stock,
                            table.waste, table.foundations, table.history)))
                    else:
                        m = special_model(variant.name, seed)
                        before = repr((m.tableau, m.stock, m.waste,
                                       getattr(m, 'foundations', []), m.history))
                        hints = special_hints(m, limit=128)
                        for src, dst, _, count in hints:
                            simulated = copy.deepcopy(m)
                            if src[0] == 'stock':
                                self.assertTrue(simulated.draw(), (variant.name, src))
                            else:
                                self.assertEqual(count, len(m._source(src)))
                                self.assertTrue(simulated.move(src, dst),
                                                (variant.name, src, dst))
                        self.assertEqual(before, repr((m.tableau, m.stock, m.waste,
                            getattr(m, 'foundations', []), m.history)))

    def test_stock_hints_obey_variant_draw_rules(self):
        tommy = ExtraGame('Old Patience / Sir Tommy', seed=3)
        self.assertTrue(tommy.draw())  # leaves a pending, unplaced card
        self.assertFalse(any(src[0] == 'stock' for src, _, _, _ in
                             special_hints(tommy, limit=128)))
        zodiac = NovelGame('Zodiac', seed=3)
        zodiac.waste = list(zodiac.stock)
        zodiac.stock = []  # preserve all 104 cards for model invariants
        self.assertTrue(any(src[0] == 'stock' for src, _, _, _ in
                            special_hints(zodiac, limit=128)))

    def test_statistics_migrate_both_previous_names(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'stats.json'
            path.write_text(json.dumps({'schema': 3, 'games': {
                'Family Patience': {'wins': 1, 'losses': 2},
                'Australian Crosscurrent': {'wins': 3, 'losses': 4},
                'Australian Patience Temptation': {'wins': 5, 'losses': 6},
            }}))
            store = StatsStore(path)
            self.assertEqual((store.totals('Australian Patience Temptation')['wins'],
                              store.totals('Australian Patience Temptation')['losses']), (9, 12))
            self.assertNotIn('Family Patience', store.data)
            self.assertNotIn('Australian Crosscurrent', store.data)
            store.record('Australian Patience Temptation', True, moves=21,
                         elapsed_seconds=90, seed=42)
            reloaded = StatsStore(path)
            self.assertEqual(reloaded.totals('Australian Patience Temptation')['wins'], 10)


if __name__ == '__main__':
    unittest.main()
