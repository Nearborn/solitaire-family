# Solitaire v1.4.1 — two Juno screen-formatting fixes

This is a presentation-only patch to v1.4. The games, seed generation, win/loss tracking, hints, undo and rules of play are unchanged.

1. **Game picker:** The two-column grouped catalogue starts below the top toolbar/Juno overlay buttons instead of behind them. Row heights, labels, difficulty stars and selection marks now scale with screen resolution instead of being capped at 34 px. The selected-game tick is on the left of its label, avoiding the overlap with the right-aligned stars. Painting and touch hit-testing share the same geometry.
2. **Rules panel:** The oversized, largely empty white dialog is now sized to its actual heading, statistics, wrapped bullet points and actions. Fonts and spacing scale with the canvas. Compact landscape screens show three rules per page; larger screens show four. Back/Next/Replay/Enter seed controls stay inside the panel, with disabled page buttons visibly greyed out.

All 48 automated headless tests pass, including the 45 existing logic tests and three UI-specific regression tests. The layout checks cover 2868×1320 and smaller landscape viewports. Actual Pygame/Juno rendering and touch testing are still required; the packaging environment cannot install Pygame.
