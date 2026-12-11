# Solitaire v1.5 — Game guide, reference win rates and recorded performance

The in-app selector deliberately uses **one to four stars only**, in similarity groups, without false numerical precision:

| Stars | Label | Meaning |
|---|---|---|
| ★ | Easy | Usually approachable with basic tactics. |
| ★★ | Moderate | Some forethought and reorganisation required. |
| ★★★ | Difficult | Frequent losses without careful planning. |
| ★★★★ | Very difficult | Challenging even for an experienced casual player. |

The following percentages are **reference values, not measurements from this app**. They are deliberately separate from our recorded wins/losses. There is currently **no exhaustive game solver**, and we have not calibrated the app's difficulties statistically. Numbers are retained as orientation, not as guarantees. A human win-rate estimate is not the proportion of mathematically winnable deals.

## The current 24 games, grouped by rules and ordered by difficulty

| Game | Difficulty | Theoretically winnable deals | Observed / estimated player wins |
|---|---|---|---|
| **Klondike / Australian** | | | |
| Klondike | ★★ | 90.48% [S] | 33–46% [P] |
| Gargantua | ★★ | Unknown | 55–85% [E] |
| Australian Patience (One Redeal) | ★★ | Unknown | 35–70% [E] |
| Australian Patience Temptation | ★★ | Unknown | Unknown |
| Klondike Draw Three | ★★★ | 81.95% [S] | 11–20% [P] |
| Yukon | ★★★ | Uncertain | 14–28% [P] |
| Australian Patience | ★★★ | Unknown | 15–25% [E] |
| **Spider / Scorpion** | | | |
| Spider (One Suit) | ★ | Very high; not established here | 52–80% [P] |
| Beetle | ★★ | Unknown | 60–90% [E] |
| Spider (Two Suits) | ★★★ | Very high; not established here | 17–37% [P] |
| Spider (Four Suits) | ★★★★ | Approx. 99%+ [S, variant caveat] | 6–18% [P] |
| Scorpion II | ★★★★ | Uncertain | 20–30% [E] |
| **FreeCell / foundations** | | | |
| Penguin | ★ | Approx. 99.9% [E] | 65–92% [E] |
| Eight Off | ★ | 99.88% [S] | 43–90% [E] |
| FreeCell | ★★ | 99.9989% [S] | 41–70% [P] |
| Old Patience / Sir Tommy | ★★ | Unknown | 25–60% [E] |
| Beleaguered Castle | ★★★ | 68.17% [S] | 20–35% [E] |
| **Card-clearing games** | | | |
| TriPeaks | ★★ | ≈98% [W, version caveat] | 34–59% [P] |
| Relaxed Pyramid | ★★ | Unknown | 15–30% [E] |
| Black Hole | ★★★ | 86.94% [S] | 10–20% [E] |
| Golf | ★★★★ | 45.11% [S, version caveat] | 6–15% [P] |
| **Rearrangement puzzles** | | | |
| Maze Solitaire | ★★★ | Unknown | Unknown |
| Addiction Solitaire | ★★★ | Unknown | 5–20% [E] |
| **Special rules** | | | |
| Zodiac | ★★★★ | Unknown | 15–35% [E] |

### Evidence legend and important caveats

- **[S]** Published, computer-solver estimates for a named standard variant. Where the rule implementation differs, even the published number may not apply exactly. Klondike's study uses **thoughtful play** (all hidden cards are known to the solver). See Blake & Gent, *The Winnability of Solitaire and Patience Games*, 2024 preprint / subsequent publication: https://sites.cs.st-andrews.ac.uk/people/ipg1/Klondike/WinnabilityArxivVersion5-August2024.pdf . Independent summary: https://solitairewinrates.com/Solvitaire.html .
- **[P]** Broad ranges observed across published *human player communities*. These are not controlled random samples of 'average skilled' players; they vary with undo availability, hint use, whether losses include abandonment, and whether the site offers winnable-only deals. For background and sample methodologies see https://solitaired.com/odds-of-winning-solitaire and https://www.solitaireland.com/blog/solitaire-win-rates/ .
- **[W]** Smaller external solver sample for the named game, e.g. https://simplysolitaire.com/en/win-rates . This is not calibrated to this codebase.
- **[E]** Informal provisional estimate from our previous design discussion, **not a measured rate**. Treat these ranges as placeholders. They should not be represented as 'actual' statistics.
- **Unknown / Uncertain** indicates no appropriately matched, defensible percentage. **Australian Patience Temptation has no measured rate**; it is a new custom variant.

**Rules-matching caveat:** The in-app versions of Australian Patience, Australian Patience Temptation, Relaxed Pyramid, Scorpion II, and the two-deck derivatives include specific rule choices. A similarly named game's published percentage must not be treated as our app's probability without a matched-rules comparison.

## Australian Patience Temptation — custom rules

Australian Patience Temptation follows the app's Australian Patience, with only these intentional changes:

1. **Tableau:** Build on the last exposed card of a column in the **same suit**, by exactly one rank, either upwards or downwards (no Ace–King wrapping).
2. **Direction consistency:** When joining ordered same-suit segments, both must continue in the same direction. A lone card has no fixed direction. If a lifted packet contains unrelated lower cards, those cards travel with it (Australian/Yukon packet rule) but do not change the direction of the segment being joined.
3. **Empty columns:** Either **Aces or Kings** may start an empty column. Other ranks are not permitted.
4. **Foundations:** Each suit independently starts with **Ace (A→K)** or **King (K→A)**, then must continue one rank at a time in that suit and direction, with no wrapping. All 52 cards on the four foundations wins.
5. **Stock and waste:** Draw one card at a time. **One** stock recycle/redeal is available after it empties, then none.

The foundations are not direction-synchronised: hearts could build down K→A while spades build up A→K. Undo reverses all card and stock actions, including use of the one redeal.

## Controls and tracking (v1.5.1)

- **Undo + Hint** form a toolbar group, separated slightly from **New + game selector + Info**. **New** generates a fresh random 32-bit numeric seed; seeds are deterministic for the same game and shuffle algorithm.
- **Info** shows the seed for the current deal, wins and losses, current win rate, performance records and beginner rules. On wide landscape screens the results and rules share the same sheet; compact screens paginate them so text stays legible.
- **Info → Replay** redeals the same seed. **Info → Enter seed** opens a touch keypad for a manual seed between 0 and 4,294,967,295. Using the New button returns to random dealing.
- **Hint** shows an immediate legal action without changing the table. Press it again to cycle through distinct useful candidate moves; after the last candidate the overlay turns off. For movable packets, a green border covers the whole selected run; the yellow border shows its proposed destination. Redundant transfers between empty columns and immediate reversals are filtered where the current model can detect them. Hints do not explore future game states and do not reveal hidden cards.
- **Touch dragging** holds the card/run by its **upper-right corner**, keeping it just to the left and below the fingertip so the rank/suit markings remain visible. Drop targets follow the visible card, not the fingertip. Tap-to-select also remains available where supported.
- **Undo** reverses one successful action. A **move** in statistics is one successful, undoable player action, regardless of how many cards travel: a tableau packet transfer, stock deal, waste recycle or other valid action counts as one. A move later undone is excluded from the winning move count. Invalid drags, hints and viewing Info do not count.
- **Win/loss records:** Each game has separate totals at `~/.solitaire_juno/statistics.json` (or a custom `SOLITAIRE_STATS_FILE`). A win is recorded once on completion. An abandoned unfinished deal is a loss only if at least one action was made before a new deal or a normal app exit. Force-closing Juno without normal shutdown may not record the last loss.
- **Times:** The clock is based on monotonic elapsed time, so it advances correctly even while the render loop waits for input. The clock pauses in Info and manual seed entry. Results store completed winning times only.
- **Info performance:** **Fastest win** shows its completion time and associated move count; **Fewest moves** shows the minimum number of net moves and its associated completion time. **Average win** gives time and moves averaged over the wins for which each datum was measured; **Last win** shows both measures and the winning seed. Historical v1.4 wins that lack timing/move data continue to count toward W/L, but are not silently included in numerical averages.
- **Compatibility:** Prior *Family Patience* and *Australian Crosscurrent* statistics are automatically merged into *Australian Patience Temptation*. Existing JSON schema 1 and 2 files remain readable; any subsequent result saves schema 3.
- **Keyboard shortcuts** (with keyboard): `N` new, `U` undo, `H` next hint, `R` replay current seed, `D` enter seed, `Esc` close seed entry.

### FreeCell supermove reminder

A correctly ordered descending alternate-colour packet can move using temporary storage of at most **(free cells + 1) × 2^(other empty columns)** cards when dropping onto an *occupied* column. The empty destination itself does not count as extra storage. Invalid moves now report capacity instead of only 'not allowed'.

## Project / version scope

The `game/` module layout remains intact. New, small supporting modules are `catalog.py` (menu and stars), `hints.py` (immediate move suggestions), and `stats.py` (persistence). `extra_games.py` owns Australian Patience Temptation rules; `extra_board.py` owns its board rendering; `quick_rules.py` owns novice explanations. The original `Table` and `Transfer` models remain in place.

No solver, recommendation engine, prediction model, or extensive simulations were added. The 1–4 star designations are intentionally practical, provisional human-facing categories.
