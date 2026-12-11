"""Persistent per-game outcome, time and move counts (schema 3).

Every winning result stores the time/move pair. Prior schema 1/2 wins still
count in win/loss records, but cannot enter averages when the datum is absent.
"""
import json
import os
import sys
from pathlib import Path


STAT_COUNTERS = ('wins', 'losses', 'timed_wins', 'win_seconds_total',
                 'move_wins', 'win_moves_total')
STAT_OPTIONALS = ('best_seconds', 'best_seconds_moves',
                  'best_moves', 'best_moves_seconds',
                  'last_win_seconds', 'last_win_moves', 'last_win_seed')


def _empty():
    return {**{k: 0 for k in STAT_COUNTERS},
            **{k: None for k in STAT_OPTIONALS}}


def _clean(obj):
    record = _empty()
    for field in STAT_COUNTERS:
        try:
            record[field] = max(0, int(obj.get(field, 0)))
        except (ValueError, TypeError, OverflowError):
            pass
    record['timed_wins'] = min(record['wins'], record['timed_wins'])
    record['move_wins'] = min(record['wins'], record['move_wins'])
    for field in STAT_OPTIONALS:
        try:
            value = obj.get(field)
            record[field] = max(0, int(value)) if value is not None else None
        except (ValueError, TypeError, OverflowError):
            pass
    if not record['timed_wins']:
        record['win_seconds_total'] = 0
        record['best_seconds'] = None
        record['best_seconds_moves'] = None
        record['last_win_seconds'] = None
    if not record['move_wins']:
        record['win_moves_total'] = 0
        record['best_moves'] = None
        record['best_moves_seconds'] = None
        record['last_win_moves'] = None
    if not record['wins']:
        record['last_win_seed'] = None
    return record


def format_duration(seconds):
    if seconds is None:
        return '—'
    secs = max(0, int(round(seconds)))
    hours, remainder = divmod(secs, 3600)
    minutes, secs = divmod(remainder, 60)
    return f'{hours}:{minutes:02d}:{secs:02d}' if hours else f'{minutes}:{secs:02d}'


def info_lines(record, seed):
    """Compact strings for the four Info rows; only known data are averaged."""
    record = _clean(record)
    wins, losses = record['wins'], record['losses']
    total = wins + losses
    ratio = f'  ({wins / total:.0%})' if total else ''
    deal = f'Deal #{seed}    |    Won {wins} / Lost {losses}{ratio}'

    def moves_text(moves):
        return f'{moves} moves' if moves is not None else '— moves'

    fastest = (f'Fastest win: {format_duration(record["best_seconds"])}'
               f'  |  {moves_text(record["best_seconds_moves"])}')
    fewest = (f'Fewest moves: {moves_text(record["best_moves"])}'
              f'  |  {format_duration(record["best_moves_seconds"])}')
    avg_time = (record['win_seconds_total'] / record['timed_wins']
                if record['timed_wins'] else None)
    avg_moves = (record['win_moves_total'] / record['move_wins']
                 if record['move_wins'] else None)
    average = (f'Average win: {format_duration(avg_time)}'
               f'  |  {avg_moves:.1f} moves' if avg_moves is not None else
               f'Average win: {format_duration(avg_time)}  |  — moves')
    last = (f'Last win: {format_duration(record["last_win_seconds"])}'
            f'  |  {moves_text(record["last_win_moves"])}'
            + (f'  |  Seed #{record["last_win_seed"]}'
               if record['last_win_seed'] is not None else ''))
    return deal, fastest, fewest, average, last


class StatsStore:
    def __init__(self, path=None):
        configured = path or os.environ.get('SOLITAIRE_STATS_FILE')
        self.browser_storage = configured is None and sys.platform == 'emscripten'
        self.path = (None if self.browser_storage else Path(configured or
                         (Path.home() / '.solitaire_juno' / 'statistics.json')))
        self.data = {}
        try:
            if self.browser_storage:
                from platform import window
                raw = json.loads(str(window.solitaireLoadStats()) or '{}')
            else:
                raw = json.loads(self.path.read_text(encoding='utf-8'))
            if not isinstance(raw, dict) or not isinstance(raw.get('games', {}), dict):
                raw = {}
            self.data = {name: _clean(rec) for name, rec in raw.get('games', {}).items()
                         if isinstance(rec, dict)}
            for previous_name in ('Family Patience', 'Australian Crosscurrent'):
                old = self.data.pop(previous_name, None)
                if old is not None:
                    self._merge_into('Australian Patience Temptation', old)
        except (OSError, ValueError, TypeError, KeyError, AttributeError, RuntimeError):
            self.data = {}

    def _merge_into(self, name, old):
        current = self.data.setdefault(name, _empty())
        for key in STAT_COUNTERS:
            current[key] += old[key]
        for metric, associated in (('best_seconds', 'best_seconds_moves'),
                                   ('best_moves', 'best_moves_seconds')):
            val = old[metric]
            if val is not None and (current[metric] is None or val < current[metric]):
                current[metric] = val
                current[associated] = old[associated]
        if current['last_win_seconds'] is None and current['last_win_seed'] is None:
            for key in ('last_win_seconds', 'last_win_moves', 'last_win_seed'):
                current[key] = old[key]

    def totals(self, name):
        return self.data.get(name, _empty()).copy()

    def record(self, name, won, elapsed_seconds=None, seed=None, moves=None):
        rec = self.data.setdefault(name, _empty())
        rec['wins' if won else 'losses'] += 1
        if won:
            seconds = max(0, int(round(elapsed_seconds))) if elapsed_seconds is not None else None
            moves = max(0, int(moves)) if moves is not None else None
            if seconds is not None:
                rec['timed_wins'] += 1
                rec['win_seconds_total'] += seconds
                if (rec['best_seconds'] is None or seconds < rec['best_seconds'] or
                        (seconds == rec['best_seconds'] and moves is not None and
                         (rec['best_seconds_moves'] is None or moves < rec['best_seconds_moves']))):
                    rec['best_seconds'] = seconds
                    rec['best_seconds_moves'] = moves
                rec['last_win_seconds'] = seconds
            if moves is not None:
                rec['move_wins'] += 1
                rec['win_moves_total'] += moves
                if (rec['best_moves'] is None or moves < rec['best_moves'] or
                        (moves == rec['best_moves'] and seconds is not None and
                         (rec['best_moves_seconds'] is None or seconds < rec['best_moves_seconds']))):
                    rec['best_moves'] = moves
                    rec['best_moves_seconds'] = seconds
                rec['last_win_moves'] = moves
            rec['last_win_seed'] = int(seed) if seed is not None else None
        try:
            if self.browser_storage:
                from platform import window
                return bool(window.solitaireSaveStats(json.dumps({'schema': 3, 'games': self.data})))
            self.path.parent.mkdir(parents=True, exist_ok=True)
            temp = self.path.with_suffix('.tmp')
            temp.write_text(json.dumps({'schema': 3, 'games': self.data},
                                       indent=2, sort_keys=True), encoding='utf-8')
            os.replace(str(temp), str(self.path))
        except (OSError, AttributeError, RuntimeError, TypeError):
            return False
        return True
