# Solitaire v1.5.1 — Touch, hints and Australian Patience Temptation

- Renamed **Australian Crosscurrent** to **Australian Patience Temptation** throughout the menu, game rules, Info/help and project guide. No gameplay rules changed. Statistics from both **Family Patience** and **Australian Crosscurrent** automatically migrate into the new record, preserving prior wins, losses and performance history.
- Every draggable card/run now appears with its **upper-right corner** adjacent to the fingertip, leaving the card indices visible. All four board renderers share the same anchor. On special boards, drops follow the visible card's overlap with a target rather than the finger position, including quick releases without a final motion event.
- Fixed the FreeCell/Eight Off/Penguin/special-tableau destination hint bounding bug: green selects the complete source packet; yellow frames only the destination's currently exposed bottom card (or empty slot), never the entire destination column.
- Golf and TriPeaks discard piles now expose a rectangular destination for visual hints. A stock hint is offered only when the model's `draw()` actually succeeds (e.g. not if Sir Tommy has an unplaced pending card, but including Zodiac waste recycling). Grid hints also avoid immediately reversing the prior move.
- New headless tests check all 24 variants across sampled deterministic deals, drag/drop and packet/destination hint geometry, plus backward-compatible statistics migration. Game rules and the modular Juno/Pygame architecture remain unchanged.

**Note:** Headless tests are not a substitute for graphical/touch verification in Juno.
