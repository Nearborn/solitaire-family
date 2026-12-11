# Solitaire v1.5 — Info, Australian Crosscurrent and performance records

- Replaced the provisional **Family Patience** menu label with **Australian Crosscurrent** (original Australian Patience connection retained). Previously saved win/loss statistics migrate automatically.
- Australian Crosscurrent now accepts **Aces as well as Kings** into empty tableau columns. Foundations independently choose their direction, and same-suit connected ordered sections must agree in direction.
- Hints cycle through distinct useful immediate candidates on successive taps, then turn off; meaningless empty-column transfers and immediate reversals are suppressed. Source hints outline the entire movable packet.
- The Info button replaces Rules. A unified landscape Info sheet shows per-game deal seed, W/L and win percentage, fastest win with its moves, fewest-move win with its time, average winning time and moves, last win with its seed, and readable rules. Small displays paginate the overview and rules.
- A manual seed keypad and replay are available from Info. The New button continues to deal random seeds.
- Every successful, undoable action counts as one move, with undone actions excluded from the final solution count. Hints and invalid moves never count. Statistics schema 3 keeps old statistics without fabricating missing times or moves.
- Dragged cards on classic and special boards appear with their upper-left corner offset beyond the finger; the action point remains the touch coordinate.
- Toolbar splits into **Undo + Hint** and **New + Game + Info** with a half-button gap.
- Time measurement uses a monotonic clock and continues correctly while the low-power event loop sleeps; visiting Info or seed entry pauses it.
- Added performance and migration tests. The codebase is still the same Juno/Pygame architecture.

**Testing note:** Logic and geometry tests are headless. Actual Pygame rendering and iOS touch feedback should be checked in Juno.
