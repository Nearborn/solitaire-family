"""One-ply hints only: never search future cards or choose a winning strategy.

A hint is a pair of *currently legal* source/destination refs. The same move
predicates as real play validate the proposals, without committing an action.
"""
import copy

from .table import (STOCK, WASTE, column, foundation, move_to,
                    deal_from_stock, recycle_waste)


def _label(card):
    return str(card) if hasattr(card, '__str__') and type(card).__str__ is not object.__str__ else repr(card)


def _destination_label(kind, n):
    if kind in ('foundation', 'f'):
        return 'home'
    if kind in ('c',):
        return 'free cell'
    if kind == 'g':
        return 'gap'
    if kind == 'w':
        return 'discard'
    if kind == 'discard':
        return 'remove'
    return 'column ' + str(n + 1)


def classic_hints(table, limit=3, reverse=None):
    """Verified one-step options ranked for usefulness, never a solver.

    Four fields: (source, destination, label, number_of_cards). Entire runs
    can be highlighted on the felt. Equivalent empty slots are de-duplicated.
    """
    sources = []
    for i, pile in enumerate(table.columns):
        for start in range(len(pile)):
            if pile[start].face_up:
                sources.append((column(i), len(pile) - start, pile[start]))
    if table.waste:
        sources.append((WASTE, 1, table.waste[-1]))
    targets = [foundation(i) for i in range(len(table.foundations))]
    targets += [column(i) for i in range(len(table.columns))]
    ranked, seen = [], set()
    for source, count, card in sources:
        pile = table.pile(source)
        for dest in targets:
            if dest == source or reverse == (source, dest):
                continue
            target_pile = table.pile(dest)
            # Shifting an entire column to a different empty column is
            # an exact relabelling, not a useful tactical suggestion.
            if (source[0] == 'tableau' and dest[0] == 'tableau'
                    and not target_pile and count == len(pile)):
                continue
            signature = ((source, count, 'empty_home') if dest[0] == 'foundation'
                         and not target_pile else
                         (source, count, 'empty_column') if dest[0] == 'tableau'
                         and not target_pile else (source, count, dest))
            if signature in seen:
                continue
            if move_to(table, source, count, dest) is None:
                continue
            seen.add(signature)
            score = (1000 if dest[0] == 'foundation' else 0)
            if source[0] == 'tableau' and count < len(pile):
                if not pile[-count - 1].face_up:
                    score += 800
                else:
                    score += 70
            if dest[0] == 'tableau' and target_pile:
                score += 100
            score += count * 2
            ranked.append((score, (source, dest,
                           '%s%s to %s' % (_label(card),
                               ' (%d cards)' % count if count > 1 else '',
                               _destination_label(*dest)), count)))
    ranked.sort(key=lambda item: item[0], reverse=True)
    results = [hint for _, hint in ranked[:limit]]
    if len(results) < limit and (deal_from_stock(table) is not None or
                                 recycle_waste(table) is not None):
        results.append((STOCK, STOCK, 'Draw from stock', 1))
    return results


def _candidate_sources(m):
    if getattr(m, 'is_grid', False):
        return [('g', i, 0) for i, c in enumerate(m.grid) if c is not None]
    sources = []
    for i, pile in enumerate(getattr(m, 'tableau', ())):
        sources += [('t', i, k) for k in range(len(pile))]
    sources += [('b', i, 0) for i, card in enumerate(getattr(m, 'board', ()))
                if card is not None]
    sources += [('c', i, 0) for i, card in enumerate(getattr(m, 'cells', ()))
                if card is not None]
    if getattr(m, 'waste', ()):
        sources.append(('w', 0, 0))
    if getattr(m, 'pending', None) is not None:
        sources.append(('p', 0, 0))
    return [src for src in sources if m._source(src)]


def _candidate_destinations(m):
    if getattr(m, 'is_grid', False):
        return [('g', i, 0) for i, card in enumerate(m.grid) if card is None]
    out = [('f', i, 0) for i in range(len(getattr(m, 'foundations', ())))]
    out += [('t', i, 0) for i in range(len(getattr(m, 'tableau', ())))]
    out += [('c', i, 0) for i, card in enumerate(getattr(m, 'cells', ()))
            if card is None]
    if getattr(m, 'is_golf', False) or getattr(m, 'is_tripeaks', False):
        out.insert(0, ('w', 0, 0))
    if getattr(m, 'is_pyramid', False):
        out.insert(0, ('discard', 0, 0))
        out += [('b', i, 0) for i, card in enumerate(m.board) if card is not None]
        if m.waste:
            out.append(('w', 0, 0))
    return out


def _clone_model(m):
    cloned = copy.copy(m)
    cloned.history = list(m.history)
    for name in ('tableau', 'cells', 'foundations', 'stock', 'waste',
                 'pending', 'grid', 'board', 'removed', 'down'):
        if hasattr(m, name):
            setattr(cloned, name, copy.deepcopy(getattr(m, name)))
    return cloned


def _position(m):
    """Game layout state, ignoring messages and move-history metadata."""
    return tuple(repr(getattr(m, name, None)) for name in
                 ('tableau', 'cells', 'foundations', 'stock', 'waste',
                  'pending', 'grid', 'board', 'removed', 'down'))


def special_hints(m, limit=3):
    trial = _clone_model(m)
    prior_state = None
    if m.history:
        previous = _clone_model(m)
        if previous.undo():
            prior_state = _position(previous)
    if getattr(m, 'is_grid', False):
        # Gap games also admit reversible, non-progressing moves. As with
        # tableau games, never recommend undoing the immediately prior state.
        results = []
        for a, b in m.grid_legal_moves():
            src, dst = ('g', a, 0), ('g', b, 0)
            if not trial.move(src, dst):
                continue
            reversing = prior_state is not None and _position(trial) == prior_state
            trial.undo()
            if not reversing:
                results.append((src, dst, 'Move card into gap', 1))
                if len(results) >= limit:
                    break
        return results
    sources, destinations = _candidate_sources(m), _candidate_destinations(m)
    ranked = []
    seen = set()
    for src in sources:
        cards = m._source(src)
        if not cards:
            continue
        count = len(cards)
        for dst in destinations:
            if src == dst or (src[0] == 't' and dst[0] == 't' and src[1] == dst[1]):
                continue
            # Transferring a single card between two one-card holding cells
            # changes neither access nor capacity; omit it from hints.
            if src[0] == 'c' and dst[0] == 'c':
                continue
            empty_col = dst[0] == 't' and not m.tableau[dst[1]]
            if empty_col and src[0] == 't' and count == len(m.tableau[src[1]]):
                continue
            signature = ((src, 'empty_tableau') if empty_col else
                         (src, 'empty_cell') if dst[0] == 'c'
                         and m.cells[dst[1]] is None else (src, dst))
            if signature in seen:
                continue
            trial.message = ''
            if not trial.move(src, dst):
                continue
            # A legal return to the position just vacated is not a hint.
            reversing = prior_state is not None and _position(trial) == prior_state
            trial.undo()
            if reversing:
                continue
            seen.add(signature)
            score = 1000 if dst[0] == 'f' else 0
            if src[0] == 't' and count < len(m.tableau[src[1]]):
                score += 100
            if dst[0] == 't' and m.tableau[dst[1]]:
                score += 80
            score += count * 2
            ranked.append((score, (src, dst,
                           '%s%s to %s' % (_label(cards[0]),
                           ' (%d cards)' % count if count > 1 else '',
                           _destination_label(dst[0], dst[1])), count)))
    ranked.sort(key=lambda item: item[0], reverse=True)
    results = [hint for _, hint in ranked[:limit]]
    # Validate stock/redeal with the same draw predicate used by the game.
    # A visible stock may still be blocked (e.g. Sir Tommy's pending card),
    # while Zodiac may permit recycling a spent stock.
    if len(results) < limit:
        stock_trial = _clone_model(m)
        if callable(getattr(stock_trial, 'draw', None)) and stock_trial.draw():
            results.append((('stock', 0, 0), ('stock', 0, 0),
                            'Draw / recycle stock', 1))
    return results


def immediate_hints(game, limit=128):
    return (special_hints(game.special.model, limit) if game.special is not None
            else classic_hints(game.table, limit, reverse=game.last_hint_exclusion))


def explain_classic_refusal(table, source, count, target):
    """Small, rule-specific explanation for a rejected classic drag/drop."""
    if target is None:
        return 'Drop on a tableau column or foundation'
    if source == target:
        return 'The cards are already in that column'
    cards = table.pile(source)
    if not cards or not 1 <= count <= len(cards):
        return 'That card is not available to move'
    moving = cards[-count:]
    if not all(c.face_up for c in moving):
        return 'Face-down cards cannot move'
    if source[0] == 'tableau' and not table.variant.is_liftable(moving):
        return ('Only same-suit descending runs move together' if 'Spider' in table.variant.name
                or table.variant.name == 'Beetle' else
                'The selected packet is not a movable ordered sequence')
    if target[0] == 'tableau':
        top = table.top(target)
        if top is None:
            return 'This empty column accepts Kings only' if moving[0].rank != 13 else 'Invalid move'
        if top.rank != moving[0].rank + 1:
            return 'Place a card one rank below the destination top'
        return 'The colour/suit does not match the tableau rule'
    if target[0] == 'foundation':
        return 'Foundation needs a valid same-suit sequence (usually Ace to King)'
    return 'That pile cannot receive a card'
