# Solitaire v1.4 — Family Patience and usability

- Replaced selectable Birthday with **Family Patience**, based on Australian Patience with bidirectional same-suit tableau runs, independent ascending/descending suit foundations and one stock redeal. Legacy Birthday class remains unregistered for older test compatibility.
- Arranged 24 games into similarity groups, ascending in difficulty in each group. One to four star ratings shown in the selection menu, not numerical win percentages.
- Added a separate, carefully qualified probability and player win-rate reference table in `GAME_GUIDE.md`.
- Expanded every in-game Rules entry from four to six beginner notes presented in two readable pages.
- Added reproducible integer seeds to all three existing game engines, with touch keypad and replay control.
- Added persistent per-game win/loss totals, with started-and-abandoned games recorded as losses.
- Added a one-step legal move hint button, without modifying game state.
- Added contextual classic move refusal messages and preserved existing FreeCell/special-game explanations.
- Added 13 new model/feature tests; 44 logic tests and five headless geometry smoke tests pass.

Full graphical rendering and touchscreen interaction should still be checked in Juno; Pygame could not be installed in this build container.
