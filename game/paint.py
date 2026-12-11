"""Drawing the table. Every rectangle drawn in comes from `layout.py`, so what a card looks like and what a finger finds when it touches it cannot come apart."""
import pygame

from .cards import DIAMONDS, HEARTS, SUITS
from .quick_rules import QUICK_RULES
from .catalog import DIFFICULTY
from .stats import info_lines
from .layout import CHROME_BAND

COLOR_TABLE = (30, 92, 68)
COLOR_BUTTON = (238, 242, 246)
COLOR_BUTTON_PRESSED = (196, 208, 218)
COLOR_BUTTON_SPENT = (86, 128, 106)  # nothing left to undo
COLOR_BUTTON_TEXT = (44, 54, 66)
COLOR_BUTTON_TEXT_SPENT = (140, 168, 152)
COLOR_TEXT = (246, 249, 250)
COLOR_TEXT_DIM = (176, 206, 190)
COLOR_PANEL = (12, 42, 30, 216)  # the winning screen, and the notice over the row
COLOR_BUTTON_ARROW = (128, 142, 156)  # the chevron that says a plate opens something

COLOR_PICKER_SHEET = (250, 251, 252)
COLOR_PICKER_HAIRLINE = (214, 222, 230)
COLOR_PICKER_CHOSEN = (223, 240, 231)  # the row in play
COLOR_PICKER_TICK = (24, 118, 84)
COLOR_PICKER_SHADOW = (6, 30, 20)

COLOR_DOT_BLACK = (28, 32, 38)
COLOR_DOT_RED = (176, 32, 44)

TITLE_FONT_FRACTION = 0.085  # of the canvas's short side
HINT_FONT_FRACTION = 0.038
MIN_FONT_PIXELS = 14
PANEL_PADDING_FRACTION = 0.05

PICKER_TICK_FRACTION = 0.42  # of a row's height
PICKER_TICK_WEIGHT_FRACTION = 11
PICKER_SHADOW_STEPS = 5
ARROW_FRACTION = 9  # of a plate's height: half the chevron's width
PLATE_DOT_FRACTION = 5  # of a plate's height: one colour dot

NOTICE_TEXT = "Fill every empty column before dealing another row"


class Painter:
    def __init__(self, screen, layout, art):
        self.screen = screen
        self.layout = layout
        self.art = art
        short_side = min(screen.get_size())
        self.title_font = _font(int(short_side * TITLE_FONT_FRACTION))
        self.hint_font = _font(int(short_side * HINT_FONT_FRACTION))
        self.button_font = _font(layout.button_font_height)
        self.rule_actions = {}
        self.seed_buttons = {}
        # Drawn once rather than per frame: the plate is redrawn on every tick of an animation.
        dot = max(4, layout.variant_button.height // PLATE_DOT_FRACTION)
        self.dots = tuple(_dot(dot, COLOR_DOT_RED if suit in (HEARTS, DIAMONDS)
                               else COLOR_DOT_BLACK)
                          for suit in SUITS)

    # -- the table --

    def draw_table(self, game):
        self.screen.fill(COLOR_TABLE)
        if game.special is not None:
            game.special.draw(self.screen, self.art, self.layout)
            self._draw_buttons(game)
            self._draw_hint_and_seed(game)
            self._draw_picker(game)
            self._draw_rules(game)
            self._draw_seed_prompt(game)
            return
        self._draw_row(game)
        self._draw_columns(game)
        self._draw_buttons(game)
        self._draw_moving_cards(game)
        self._draw_notice(game)
        self._draw_hint_and_seed(game)
        self._draw_picker(game)
        self._draw_rules(game)
        self._draw_seed_prompt(game)

    def _draw_row(self, game):
        table = game.table
        for identifier in self.layout.row_piles:
            rect = self.layout.pile_rect(identifier)
            cards = table.pile(identifier)
            cards = cards[:_on_the_pile(game, identifier, len(cards))]
            self.screen.blit(self.art.of(cards[-1]) if cards else self.art.slot, rect)

    def _draw_columns(self, game):
        table = game.table
        turning = game.turning
        # Cards still in the air, and ones still waiting in the stock, are not on their columns yet.
        deal = game.deal
        for index in range(len(table.columns)):
            identifier = ("tableau", index)
            cards = table.columns[index]
            count = len(cards)
            if deal is not None:
                count = max(0, count - deal.waiting(identifier))
            count = _on_the_pile(game, identifier, count)
            if not count:
                self.screen.blit(self.art.slot, self.layout.pile_rect(identifier))
                continue
            mid_turn = turning.index if turning is not None and turning.pile == identifier else None
            offsets = self.layout.fan_offsets(cards)
            rect = self.layout.pile_rect(identifier)
            for card_index in range(count):
                rect.top = offsets[card_index]
                if card_index == mid_turn:
                    self._draw_turning(turning, cards[card_index], rect)
                else:
                    self.screen.blit(self.art.of(cards[card_index]), rect)

    def _draw_turning(self, turning, card, rect):
        art = self.art.of(card) if turning.shows_face else self.art.back
        width = max(1, round(rect.width * turning.width_fraction))
        squeezed = pygame.transform.scale(art, (width, rect.height))
        self.screen.blit(squeezed, (rect.centerx - width // 2, rect.top))

    def _draw_moving_cards(self, game):
        """Cards being dealt, going home, held, or put back."""
        for flight in (game.deal, game.homing):
            if flight is not None:
                for card, x, y in flight.in_flight:
                    self.screen.blit(self.art.of(card), (x, y))
        if game.snap_back is not None:
            self._draw_run(game.snap_back.cards, game.snap_back.position)
        if game.drag.holding:
            self._draw_run(game.drag.cards(game.table), game.drag.position)

    def _draw_run(self, cards, position):
        step = self.layout.fan_offsets(cards)
        rect = pygame.Rect(position, (self.layout.card_width, self.layout.card_height))
        for index, card in enumerate(cards):
            rect.top = position[1] + step[index] - step[0]
            self.screen.blit(self.art.of(card), rect)

    def _draw_buttons(self, game):
        if not game.shows_buttons:
            return
        can_undo = (bool(game.special.model.history) if game.special is not None
                    else game.table.can_undo())
        self._draw_button(self.layout.undo_button, "Undo",
                          enabled=can_undo, pressed=game.pressed == "undo")
        self._draw_button(self.layout.new_button, "New",
                          enabled=True, pressed=game.pressed == "new")
        self._draw_button(self.layout.hint_button, "Hint",
                          enabled=True, pressed=game.pressed == "hint" or game.hint_active)
        variant = game.current_variant
        self._draw_button(self.layout.variant_button, variant.short_name,
                          enabled=True,
                          pressed=game.pressed == "variant" or game.picker_open,
                          suits=variant.suits if variant.shows_suits else (),
                          arrow=True)
        self._draw_button(self.layout.rules_button, "Info", enabled=True,
                          pressed=game.pressed == "rules" or game.rules_open)
        if game.special is not None and game.special.model.is_addiction:
            m = game.special.model
            self._draw_button(self.layout.reshuffle_button,
                              "Shuffle " + str(m.reshuffles),
                              enabled=bool(m.reshuffles) and not m.has_grid_move(),
                              pressed=game.pressed == "reshuffle")

    def _draw_button(self, rect, label, enabled, pressed, suits=(), arrow=False):
        """Label, then a dot per suit, then `arrow`, laid out as one line and centred together."""
        if not enabled:
            plate, ink = COLOR_BUTTON_SPENT, COLOR_BUTTON_TEXT_SPENT
        elif pressed:
            plate, ink = COLOR_BUTTON_PRESSED, COLOR_BUTTON_TEXT
        else:
            plate, ink = COLOR_BUTTON, COLOR_BUTTON_TEXT
        pygame.draw.rect(self.screen, plate, rect, border_radius=rect.height // 3)

        font = (self.button_font if rect.height >= self.layout.undo_button.height
                else _font(max(13, rect.height // 2)))
        text = font.render(label, True, ink)
        # This also makes any unusually long translated label fit its plate.
        size = max(12, min(self.layout.button_font_height, rect.height // 2))
        while text.get_width() > rect.width - rect.height // 3 and size > 12:
            size -= 1
            text = _font(size).render(label, True, ink)
        gap = rect.height // 6
        dot_width = self.dots[0].get_width() if suits else 0
        dot_gap = max(1, dot_width // 6)
        dots_span = (len(suits) * dot_width + max(0, len(suits) - 1) * dot_gap) if suits else 0
        arrow_half = rect.height // ARROW_FRACTION if arrow else 0
        span = (text.get_width() + (gap + dots_span if suits else 0)
                + (gap + 2 * arrow_half if arrow else 0))

        left = rect.left + (rect.width - span) // 2
        self.screen.blit(text, text.get_rect(midleft=(left, rect.centery)))
        left += text.get_width()
        if suits:
            left += gap
            for suit in suits:
                dot = self.dots[suit]
                self.screen.blit(dot, dot.get_rect(center=(left + dot_width // 2,
                                                           rect.centery)))
                left += dot_width + dot_gap
            left -= dot_gap
        if arrow:
            left += gap + arrow_half
            self._draw_chevron((left, rect.centery), arrow_half, COLOR_BUTTON_ARROW)

    def _draw_chevron(self, centre, half, colour):
        x, y = centre
        drop = half * 2 // 5
        pygame.draw.lines(self.screen, colour, False,
                          [(x - half, y - drop), (x, y + drop), (x + half, y - drop)],
                          max(2, half // 3))

    def _draw_notice(self, game):
        """Laid over the row of piles: a message must not cover the columns it is asking the player to look at."""
        if game.notice is None:
            return
        fade = game.notice.fade
        text = self.hint_font.render(NOTICE_TEXT, True, COLOR_TEXT)
        text.set_alpha(round(255 * fade))
        line = text.get_height()
        panel = text.get_rect().inflate(2 * line, line)
        panel.center = (self.screen.get_rect().centerx,
                        self.layout.row_top + self.layout.card_height // 2)
        shade = pygame.Surface(panel.size, pygame.SRCALPHA)
        pygame.draw.rect(shade, COLOR_PANEL[:3] + (round(COLOR_PANEL[3] * fade),),
                         shade.get_rect(), border_radius=panel.height // 3)
        self.screen.blit(shade, panel)
        self.screen.blit(text, text.get_rect(center=panel.center))

    def _draw_picker(self, game):
        if not game.picker_open:
            return
        count = len(game.variants)
        panel = self.layout.picker_panel(count)
        corner = self.layout.picker_corner
        inset = max(7, min(self.layout.picker_inset, panel.width // 70))
        self._draw_sheet_shadow(panel, corner)
        pygame.draw.rect(self.screen, COLOR_PICKER_SHEET, panel, border_radius=corner)

        rows = self.layout.picker_rows(count)
        for title, header_rect in self.layout.picker_headers(count):
            font = _font(max(14, int(header_rect.height * .70)))
            label = font.render(title, True, COLOR_PICKER_TICK)
            self.screen.blit(label, label.get_rect(midleft=(header_rect.left + inset,
                                                           header_rect.centery)))
        chosen = next((index for index, variant in enumerate(game.variants)
                       if variant is game.current_variant), None)
        for index, rect in enumerate(rows):
            marked = index == chosen
            if marked or game.pressed_row == index:
                pygame.draw.rect(self.screen,
                                 COLOR_PICKER_CHOSEN if marked else COLOR_BUTTON_PRESSED,
                                 rect, border_radius=corner)
            elif index and index - 1 != chosen:
                pygame.draw.line(self.screen, COLOR_PICKER_HAIRLINE,
                                 (rect.left + inset, rect.top),
                                 (rect.right - inset, rect.top))

            label = game.variants[index].name
            tick_size = max(6, int(rect.height * PICKER_TICK_FRACTION))
            # Place the selected tick BEFORE its name, not over the stars.
            text_left = (rect.left + inset + tick_size + max(4, rect.height // 8)
                         if marked else rect.left + inset)
            radius, step, right_margin = self._star_metrics(rect)
            stars_width = 2 * radius + 3 * step + right_margin
            available = max(20, rect.right - text_left - stars_width - inset)
            font_size = max(13, min(self.layout.button_font_height,
                                    int(rect.height * .70)))
            font = _font(font_size)
            text = font.render(label, True, COLOR_BUTTON_TEXT)
            while (text.get_width() > available or text.get_height() > rect.height * .90) and font_size > 12:
                font_size -= 1
                font = _font(font_size)
                text = font.render(label, True, COLOR_BUTTON_TEXT)
            self.screen.blit(text, text.get_rect(midleft=(text_left, rect.centery)))
            self._draw_stars(rect, DIFFICULTY.get(label, 2))
            if marked:
                self._draw_tick(rect, inset)

    @staticmethod
    def _star_metrics(rect):
        radius = max(4, min(24, int(rect.height * .22)))
        return radius, 2 * radius + max(3, rect.height // 14), max(10, rect.height // 5)

    def _draw_stars(self, rect, count):
        """Four-level difficulty, with stars that scale with Retina screens."""
        import math
        radius, step, right_margin = self._star_metrics(rect)
        right = rect.right - right_margin - radius
        cy = rect.centery
        for i in range(count):
            cx = right - (count - 1 - i) * step
            pts = []
            for j in range(10):
                angle = -math.pi / 2 + math.pi * j / 5
                r = radius if j % 2 == 0 else radius * .44
                pts.append((int(cx + r * math.cos(angle)),
                            int(cy + r * math.sin(angle))))
            pygame.draw.polygon(self.screen, (206, 147, 38), pts)

    def _hint_rect(self, game, ref, count=1, destination=False):
        """Outline a whole SOURCE packet, but only the DESTINATION top card.

        Special tableau destinations are specified as ('t', column, 0)
        regardless of height. Treating that zero as a card start wrongly
        highlights the whole column (notably FreeCell and Eight Off).
        """
        if game.special is not None:
            if ref[0] != 't':
                for rect, candidate in reversed(game.special.regions):
                    if candidate == ref:
                        return rect.copy()
                return None
            pile = game.special.model.tableau[ref[1]]
            available = [(idx, rect) for rect, candidate in game.special.regions
                         if candidate is not None and candidate[0] == 't'
                         and candidate[1] == ref[1]
                         for idx in [candidate[2]]]
            if not available:
                return None
            # Empty tableau shows its one placeholder; occupied piles use
            # the most exposed card as the receiver, never the whole fan.
            last_idx, last = max(available, key=lambda item: item[0])
            if destination or not pile:
                return last.copy()
            start = ref[2]
            first = next((rect for idx, rect in available if idx == start), None)
            if first is None or start > last_idx:
                return None
            result = first.copy()
            result.height = last.bottom - first.top
            return result
        if ref[0] == 'tableau':
            pile = game.table.pile(ref)
            if not pile:
                return self.layout.pile_rect(ref)
            n = 1 if destination else count
            first = self.layout.card_rect(ref, len(pile) - n, pile)
            last = self.layout.card_rect(ref, len(pile) - 1, pile)
            result = first.copy()
            result.height = last.bottom - first.top
            return result
        return self.layout.pile_rect(ref)

    def _draw_hint_and_seed(self, game):
        """Only show hints on the board: statistics and seed belong in Info."""
        if game.picker_open or game.rules_open or game.seed_prompt:
            return
        width, _ = self.screen.get_size()
        caption_y = (self.layout.hint_button.bottom + CHROME_BAND) // 2
        if game.move_error and not game.hint_active:
            warn = _font(max(15, min(23, self.layout.hint_button.height // 2))).render(
                game.move_error, True, (255, 230, 172))
            if warn.get_width() > width - 22:
                warn = pygame.transform.smoothscale(warn, (width-22,warn.get_height()))
            self.screen.blit(warn, warn.get_rect(center=(width//2, caption_y)))
        if not game.hint_active:
            return
        if not game.hint_examples:
            caption = 'Hint: no useful immediate moves'
        else:
            src, dst, caption, count = game.hint_examples[game.hint_index]
            caption = 'Hint %d/%d: %s' % (
                game.hint_index + 1, len(game.hint_examples), caption)
        note = _font(max(15, min(23, self.layout.hint_button.height // 2))).render(
            caption, True, (255, 238, 165))
        if note.get_width() > width - 22:
            note = pygame.transform.smoothscale(note, (width - 22, note.get_height()))
        self.screen.blit(note, note.get_rect(center=(width // 2, caption_y)))
        if not game.hint_examples:
            return
        src, dst, _, count = game.hint_examples[game.hint_index]
        highlights = ((src, (113, 228, 170), count, False),)
        if dst != src:  # stock draw has just one actionable location
            highlights += ((dst, (255, 207, 64), 1, True),)
        for ref, ink, n, is_destination in highlights:
            rect = self._hint_rect(game, ref, n, destination=is_destination)
            if rect is not None:
                pygame.draw.rect(self.screen, ink, rect,
                                 max(2, min(rect.width // 18, 8)), border_radius=5)

    def rule_action(self, point):
        for label, rect in self.rule_actions.items():
            if rect.collidepoint(point):
                return label
        return None

    @staticmethod
    def _wrap_rule(text, font, max_width):
        """Measure wrapped words using the actual Pygame font metrics."""
        lines = []
        current = ''
        for word in text.split():
            trial = (current + ' ' + word).strip()
            if current and font.size(trial)[0] > max_width:
                lines.append(current)
                current = word
            else:
                current = trial
        if current:
            lines.append(current)
        return lines or ['']

    def _draw_rules(self, game):
        """Readable Info screen containing deal, outcome, performance and rules.

        Large landscape displays include statistics and rules together. On
        shorter viewports, an overview page precedes paginated rule pages;
        this avoids shrinking everything to illegible text.
        """
        self.rule_actions = {}
        if not game.rules_open:
            return
        width, height = self.screen.get_size()
        veil = pygame.Surface((width, height), pygame.SRCALPHA)
        veil.fill((5, 27, 22, 203))
        self.screen.blit(veil, (0, 0))

        name = game.current_variant.name
        bullets = QUICK_RULES.get(name, ())
        compact = height < 650
        per_page = 2 if compact else 3 if height < 850 else 4
        if compact:
            page_count = 1 + (len(bullets) + per_page - 1) // per_page
        else:
            page_count = max(1, (len(bullets) + per_page - 1) // per_page)
        game.rules_page = max(0, min(game.rules_page, page_count - 1))
        show_stats = not compact or game.rules_page == 0
        rules_page = game.rules_page - (1 if compact else 0)
        page_bullets = (bullets[rules_page * per_page:(rules_page + 1) * per_page]
                        if rules_page >= 0 else ())
        label = 'Overview' if compact and show_stats else 'Rules'
        title = name + '  -  Info / ' + label
        stats_rows = info_lines(game.stats.totals(name), game.seed) if show_stats else ()
        if not stats_rows:
            # Show the deal and results on any Rules page as well, even in a
            # narrow window (without the entire five-line performance panel).
            stats_rows = info_lines(game.stats.totals(name), game.seed)[:1]

        side_guard = max(12, width // 35)
        panel_width = min(width - 2 * side_guard, int(width * .82))
        margin = max(12, min(43, int(height * .028)))
        top_guard = max(self.layout.rules_button.bottom + max(10, height // 80),
                        height // 10)
        bottom_guard = max(8, height // 40)
        max_height = max(90, height - top_guard - bottom_guard)
        controls_h = max(29, min(66, int(height * .057)))
        max_text_width = max(24, panel_width - 2 * margin - max(15, height // 65))

        for font_size in range(max(15, min(58, int(height * .047))), 11, -1):
            body_font = _font(font_size)
            meta_font = _font(max(12, int(font_size * .77)))
            header_font = _font(max(17, int(font_size * 1.22)))
            section_font = _font(max(12, int(font_size * .83)))
            line_height = max(body_font.get_linesize(), int(font_size * 1.18))
            meta_line_height = max(meta_font.get_linesize(), int(font_size * .96))
            bullet_gap = max(6, font_size // 3)
            meta_gap = max(2, font_size // 7)
            heading_gap = max(7, font_size // 4)
            footer_gap = max(10, font_size // 3)
            content_gap = max(9, font_size // 3)
            wrapped_stats = [self._wrap_rule(line, meta_font, panel_width - 2 * margin)
                             for line in stats_rows]
            wrapped_rules = [self._wrap_rule(line, body_font, max_text_width)
                             for line in page_bullets]
            stats_height = (sum(len(lines) * meta_line_height for lines in wrapped_stats)
                            + max(0, len(wrapped_stats) - 1) * meta_gap)
            rules_height = (sum(len(lines) * line_height for lines in wrapped_rules)
                            + max(0, len(wrapped_rules) - 1) * bullet_gap)
            section_height = (section_font.get_height() + heading_gap
                              if page_bullets else 0)
            total_height = (2 * margin + header_font.get_height() + heading_gap
                            + stats_height + content_gap + section_height + rules_height
                            + footer_gap + controls_h)
            if total_height <= max_height:
                break
        panel_height = min(max_height, total_height)
        panel = pygame.Rect(0, 0, panel_width, panel_height)
        panel.center = (width // 2, top_guard + max_height // 2)
        corner = max(10, margin // 2)
        self._draw_sheet_shadow(panel, corner)
        pygame.draw.rect(self.screen, COLOR_PICKER_SHEET, panel,
                         border_radius=corner)

        x = panel.left + margin
        y = panel.top + margin
        header = header_font.render(title, True, COLOR_BUTTON_TEXT)
        if header.get_width() > panel.width - 2 * margin:
            header = pygame.transform.smoothscale(
                header, (panel.width - 2 * margin, header.get_height()))
        self.screen.blit(header, (x, y))
        y += header_font.get_height() + heading_gap

        controls_top = panel.bottom - margin - controls_h
        content_limit = controls_top - footer_gap
        self.screen.set_clip(pygame.Rect(x, y, panel.width - 2 * margin,
                                         max(1, content_limit - y)))
        for row in wrapped_stats:
            for line in row:
                self.screen.blit(meta_font.render(line, True, COLOR_BUTTON_TEXT), (x, y))
                y += meta_line_height
            y += meta_gap
        y += content_gap
        if page_bullets:
            heading = section_font.render('HOW TO PLAY', True, COLOR_PICKER_TICK)
            self.screen.blit(heading, (x, y))
            y += section_font.get_height() + heading_gap
            for row in wrapped_rules:
                pygame.draw.circle(self.screen, COLOR_PICKER_TICK,
                                   (x + 6, y + line_height // 2),
                                   max(2, font_size // 8))
                for line in row:
                    self.screen.blit(body_font.render(line, True, COLOR_BUTTON_TEXT),
                                     (x + max(16, height // 65), y))
                    y += line_height
                y += bullet_gap
        self.screen.set_clip(None)

        names = (('back', 'Prev'), ('next', 'Next'),
                 ('replay', 'Replay'), ('seed', 'Enter seed'))
        spacing = max(5, panel.width // 105)
        button_w = (panel.width - 2 * margin - 3 * spacing) // 4
        for index, (action, caption) in enumerate(names):
            disabled = ((action == 'back' and game.rules_page == 0)
                        or (action == 'next' and game.rules_page == page_count - 1))
            rect = pygame.Rect(x + index * (button_w + spacing), controls_top,
                               button_w, controls_h)
            if not disabled:
                self.rule_actions[action] = rect
            pygame.draw.rect(self.screen,
                             COLOR_BUTTON if not disabled else (233, 237, 240),
                             rect, border_radius=max(6, controls_h // 6))
            button_font = _font(max(12, min(font_size, int(controls_h * .62))))
            text_surface = button_font.render(caption, True,
                      COLOR_BUTTON_TEXT if not disabled else COLOR_BUTTON_ARROW)
            if text_surface.get_width() > rect.width - 8:
                text_surface = pygame.transform.smoothscale(
                    text_surface, (rect.width - 8, text_surface.get_height()))
            self.screen.blit(text_surface, text_surface.get_rect(center=rect.center))

    def seed_button_at(self, point):
        for token, rect in self.seed_buttons.items():
            if rect.collidepoint(point):
                return token
        return None

    def _draw_seed_prompt(self, game):
        self.seed_buttons = {}
        if not game.seed_prompt:
            return
        width, height = self.screen.get_size()
        veil = pygame.Surface((width, height), pygame.SRCALPHA)
        veil.fill((4, 25, 18, 225))
        self.screen.blit(veil, (0, 0))
        panel = pygame.Rect(0, 0, min(470, width-30), min(height-18, 440))
        panel.center = (width//2, height//2)
        pygame.draw.rect(self.screen, COLOR_PICKER_SHEET, panel, border_radius=14)
        size = max(17, min(26, height//20))
        title = _font(size).render('Enter deal seed (0 to 4294967295)', True, COLOR_BUTTON_TEXT)
        if title.get_width() > panel.width-22:
            title = pygame.transform.smoothscale(title,(panel.width-22,title.get_height()))
        self.screen.blit(title, title.get_rect(centerx=panel.centerx, top=panel.top+10))
        value = _font(size+4).render(game.seed_input or '_', True, COLOR_PICKER_TICK)
        self.screen.blit(value, value.get_rect(centerx=panel.centerx, top=panel.top+37))
        items = ('1','2','3','4','5','6','7','8','9','back','0','play')
        gutter = max(5, panel.width//35)
        left = panel.left+gutter
        top = panel.top+73
        cell_w = (panel.width-4*gutter)//3
        cell_h = max(14, (panel.bottom-top-12-4*gutter)//4)
        for i, token in enumerate(items):
            row, col = divmod(i,3)
            rect = pygame.Rect(left+col*(cell_w+gutter),
                               top+row*(cell_h+gutter), cell_w,cell_h)
            self.seed_buttons[token] = rect
            pygame.draw.rect(self.screen, (224,238,232),rect,border_radius=8)
            label = {'back':'Delete','play':'Deal'}.get(token,token)
            txt = _font(max(15,min(26,cell_h//2))).render(label, True,COLOR_BUTTON_TEXT)
            self.screen.blit(txt,txt.get_rect(center=rect.center))
        close = pygame.Rect(panel.right - 74, panel.top + 8, 67, 23)
        self.seed_buttons['cancel'] = close
        pygame.draw.rect(self.screen,(200,210,214),close,border_radius=7)
        cancel=_font(17).render('Cancel',True,COLOR_BUTTON_TEXT)
        self.screen.blit(cancel,cancel.get_rect(center=close.center))

    def _draw_sheet_shadow(self, panel, corner):
        for step in range(PICKER_SHADOW_STEPS):
            spread = PICKER_SHADOW_STEPS - step
            shade = pygame.Surface((panel.width + 2 * spread, panel.height + 2 * spread),
                                   pygame.SRCALPHA)
            pygame.draw.rect(shade, COLOR_PICKER_SHADOW + (12,), shade.get_rect(),
                             border_radius=corner + spread)
            self.screen.blit(shade, (panel.left - spread, panel.top - spread + spread // 2))

    def _draw_tick(self, rect, inset):
        """Selected-game tick belongs LEFT of the name, clear of stars."""
        size = max(6, int(rect.height * PICKER_TICK_FRACTION))
        left = rect.left + inset
        top = rect.centery - size // 2
        pygame.draw.lines(self.screen, COLOR_PICKER_TICK, False,
                          [(left + size * 12 // 100, top + size * 55 // 100),
                           (left + size * 38 // 100, top + size * 81 // 100),
                           (left + size * 90 // 100, top + size * 19 // 100)],
                          max(2, rect.height // PICKER_TICK_WEIGHT_FRACTION))

    # -- the two screens that are not the table --

    def draw_cascade(self, cascade):
        """Where the falling cards have been since the last frame, and nothing else: what is already on the screen stays there."""
        for card, x, y in cascade.prints:
            self.screen.blit(self.art.of(card), (x, y))

    def draw_won(self, background, title="Every card home"):
        self.screen.blit(background, (0, 0))
        centre_x, centre_y = self.screen.get_rect().center
        headline = self.title_font.render(title, True, COLOR_TEXT)
        hint = self.hint_font.render("Tap anywhere to deal again", True, COLOR_TEXT_DIM)

        padding = int(min(self.screen.get_size()) * PANEL_PADDING_FRACTION)
        line = self.title_font.get_height()
        panel = pygame.Rect(0, 0,
                            max(headline.get_width(), hint.get_width()) + padding * 2,
                            line * 2 + padding * 2)
        panel.center = (centre_x, centre_y)
        shade = pygame.Surface(panel.size, pygame.SRCALPHA)
        pygame.draw.rect(shade, COLOR_PANEL, shade.get_rect(), border_radius=padding)
        self.screen.blit(shade, panel)

        self.screen.blit(headline, headline.get_rect(
            center=(centre_x, panel.centery - line // 2)))
        self.screen.blit(hint, hint.get_rect(
            center=(centre_x, panel.centery + line // 2)))


def _on_the_pile(game, identifier, count):
    """How many of a pile's cards are actually sitting on it right now.

    A run under a finger, or in the air after a refusal, is still IN its pile and drawn elsewhere, so it is left off here. A run flying home is the other way round: the table has already put it on its foundation, so the foundation is drawn short until it arrives.
    """
    if game.drag.holding and game.drag.source == identifier:
        return min(count, game.drag.index)
    if game.snap_back is not None and game.snap_back.source == identifier:
        return min(count, game.snap_back.index)
    if game.homing is not None:
        count -= game.homing.waiting(identifier)
    return max(0, count)


def _font(size):
    return pygame.font.Font(None, max(MIN_FONT_PIXELS, size))


def _dot(size, colour):
    """A coloured disc, not a suit pip — at this size a spade and a club look the same. Drawn big and scaled down for a smooth edge."""
    scale = 4
    large = pygame.Surface((size * scale, size * scale), pygame.SRCALPHA)
    pygame.draw.circle(large, colour, (size * scale // 2, size * scale // 2), size * scale // 2)
    return pygame.transform.smoothscale(large, (size, size))
