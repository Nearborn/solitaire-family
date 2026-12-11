"""Six concise in-game rule reminders for each table.

Presentation only; no gameplay logic depends on these descriptions.
"""
QUICK_RULES = {
    "Klondike": (
        "Build tableau downward, alternating red and black.",
        "Move only face-up descending runs; empty columns take Kings.",
        "Tap the stock for one card; recycle the waste when empty.",
        "Build each suit from Ace through King on the foundations.",
    ),
    "Klondike Draw Three": (
        "Build tableau downward in alternating colours.",
        "Only Kings start an empty column.",
        "Stock flips three at a time; only the top waste card is playable.",
        "Build suit foundations from Ace to King.",
    ),
    "Yukon": (
        "All 52 cards are in seven columns; there is no stock.",
        "Build downward in alternating colours; Kings fill empty columns.",
        "Move any exposed card WITH every card below it, even if unordered.",
        "Build foundations upward by suit from Ace to King.",
    ),
    "Spider (One Suit)": (
        "Build down by rank; empty columns take any card.",
        "Only same-suit descending runs may move as a group.",
        "Tap stock for a card on every column (none may be empty).",
        "Complete King-to-Ace same-suit runs to clear them automatically.",
    ),
    "Spider (Two Suits)": (
        "Build down by rank, regardless of suit.",
        "Only same-suit descending runs may move as a group.",
        "Fill all empty columns before dealing ten more cards.",
        "Finish King-to-Ace single-suit runs to remove them.",
    ),
    "Spider (Four Suits)": (
        "Build down by rank; mixed suits may stack.",
        "Only same-suit descending runs may move together.",
        "Stock deals to all ten columns, only when none is empty.",
        "Remove eight complete King-to-Ace single-suit runs.",
    ),
    "FreeCell": (
        "Build down in alternating colours; any card fills an empty column.",
        "Four free cells each hold just one card.",
        "Max run = (free cells + 1) x 2^(other empty columns).",
        "Move all cards to Ace-to-King foundations by suit.",
    ),
    "Penguin": (
        "The beak is the first card; its three equals start foundations.",
        "Build tableau down IN SUIT, wrapping Ace to King.",
        "Only the rank immediately below the beak starts empty columns.",
        "Seven flipper cells hold one card each; build home from the beak.",
    ),
    "Australian Patience": (
        "Build tableau down by suit; only Kings fill empty columns.",
        "Move any exposed card plus every card below it, even unordered.",
        "Draw from stock one at a time; there is NO redeal.",
        "Build foundations up in suit from Ace through King.",
    ),
    "Old Patience / Sir Tommy": (
        "Draw one card; place it directly home or on any waste pile.",
        "Eight waste piles accept ANY card, but only their tops move home.",
        "Foundations build A, 2, 3 ... K, REGARDLESS OF SUIT.",
        "A buried waste card cannot be moved; no stock redeal.",
    ),
    "Addiction Solitaire": (
        "Four Aces are removed, creating four movable gaps.",
        "First column gaps take any 2; other gaps need the next in suit.",
        "Tap a highlighted gap/card or drag a card to its legal gap.",
        "Build four 2-to-K rows. Reshuffle blocked cards up to 3 times.",
    ),
    "Australian Patience (One Redeal)": (
        "Australian Patience's original tableau rules are unchanged.",
        "Build down by suit; empty columns accept only Kings.",
        "The stock turns one card at a time to the waste.",
        "When stock empties, tap it to recycle waste ONCE.",
    ),
    "Australian Patience Temptation": (
        "Each suit foundation starts at Ace (build up) OR King (build down); no wrapping. All 4 may choose independently.",
        "Build up OR down by suit. Joined ordered runs must keep the same direction.",
        "Lift any exposed card plus the packet below it, even if unordered. Empty columns accept Aces or Kings.",
        "Draw one at a time; recycle the waste ONCE when the stock is empty.",
    ),
    "Eight Off": (
        "Eight columns of six cards; four of eight reserve cells start occupied.",
        "Build tableau down in SUIT; empty columns accept Kings only.",
        "Each reserve cell holds one card; free cells enable group moves.",
        "Move all cards to same-suit Ace-to-King foundations.",
    ),
    "Golf": (
        "Clear seven five-card columns: only their bottom cards are exposed.",
        "Move a card one rank up or down onto the discard; suits ignored.",
        "No wrap (Ace/King); nothing may be placed onto a King.",
        "Tap stock for another discard card. No redeal; clear all 35.",
    ),
    "TriPeaks": (
        "Clear all three peaks by removing exposed, uncovered cards.",
        "Play cards one rank higher or lower than the discard, any suit.",
        "Stock draws one new discard; no redeal. A/K are not adjacent.",
        "Removing cards uncovers face-down cards higher in each peak.",
    ),
    "Relaxed Pyramid": (
        "Remove two uncovered cards totalling 13; Kings go alone.",
        "Pair exposed pyramid cards with each other or the waste top.",
        "Tap stock to turn up pairing cards; one waste redeal allowed.",
        "Clear all 28 pyramid cards to win (relaxed rules).",
    ),
    "Scorpion II": (
        "49 cards across seven columns; three hidden starters per left column.",
        "Build down in SUIT; move any face-up card with its tail.",
        "Empty columns take Kings; stock deals last three cards to left columns.",
        "Win with four full King-to-Ace columns in suit. No foundations.",
    ),
    "Maze Solitaire": (
        "Remove all Kings; six gaps remain in a continuous loop.",
        "Fill a gap with the next card in suit on its left OR prior on right.",
        "After a Queen, any Ace may follow; nothing goes before an Ace.",
        "Make four complete A-to-Q suit sequences around the grid.",
    ),
    "Gargantua": (
        "Two decks, nine Klondike columns and eight suit foundations.",
        "Build down in alternating colours; only Kings fill empty columns.",
        "Move face-up ordered runs; uncover buried cards as in Klondike.",
        "Stock draws one; TWO passes through stock in total (one recycle).",
    ),
    "Beetle": (
        "Two decks: 44 face-up cards in ten columns; 60 in stock.",
        "Build down regardless of suit; only same-suit runs move together.",
        "Empty columns take any card/run; fill all before dealing a new row.",
        "Remove eight complete same-suit King-to-Ace runs to win.",
    ),
    "Black Hole": (
        "Ace of Spades starts one foundation; 17 fans of three cards.",
        "Tap any fan's exposed card to play it to the Black Hole.",
        "Each card must be one rank higher or lower; suits do not matter.",
        "Ace and King are adjacent. Move all 52 cards to win.",
    ),
    "Zodiac": (
        "Two decks, 24 Zodiac piles and eight one-card Equator cells.",
        "PHASE 1: use stock/waste and Equator to build Zodiac up/down in suit.",
        "Zodiac cards cannot be moved in Phase 1; unlimited waste redeals.",
        "PHASE 2: with stock/waste empty, build four A-up and four K-down suits.",
    ),
    "Beleaguered Castle": (
        "Four Aces begin foundations; eight six-card tableau rows.",
        "Only a row's exposed top card can move (one card at a time).",
        "Build tableau downward by rank, regardless of suit.",
        "Empty rows accept any card; build suit foundations Ace to King.",
    ),
}

# A small second page of game-specific beginner guidance, not algorithmic advice.
LEARNER_NOTES = {
    "Klondike": ("Only the exposed top card of the waste can be played.", "Turning over a covered tableau card often opens useful moves."),
    "Klondike Draw Three": ("Each stock tap exposes up to three cards as one draw.", "Plan which waste cards to uncover before spending the stock."),
    "Yukon": ("A face-up card can be moved with an unordered tail underneath it.", "Expose face-down cards by moving the packets covering them."),
    "Spider (One Suit)": ("Order all ranks from King down to Ace to remove a full sequence.", "Move ordered packets to reveal the cards underneath."),
    "Spider (Two Suits)": ("Different suits may sit together but only one-suit runs move together.", "Create empty columns to reorganise long sequences."),
    "Spider (Four Suits)": ("Mixed-suit stacks block moving large packets.", "Use empty columns strategically before dealing another row."),
    "Gargantua": ("The two decks mean each suit foundation is filled twice.", "A stock pass is exhausted when all stock cards have been seen."),
    "Beetle": ("Every initial tableau card is visible.", "A complete single-suit sequence disappears automatically."),
    "FreeCell": ("A legal run needs alternate colours and ranks decreasing by one.", "If a long run fails, make space in free cells or empty columns."),
    "Penguin": ("The beak is the starting rank of all four foundations.", "Ranks wrap from Ace to King on both the tableau and foundations."),
    "Australian Patience": ("The moved packet below your selected card need not be ordered.", "Cards are all visible from the start; manage the waste carefully."),
    "Australian Patience (One Redeal)": ("When the stock empties, tapping it gives one more full pass.", "The waste's top card is the only waste card available."),
    "Australian Patience Temptation": ("To join two ordered runs, both must ascend or both descend.", "An Ace or King opens an empty column; the first join decides its direction."),
    "Old Patience / Sir Tommy": ("Choose which waste pile to bury a drawn card on.", "Once buried, a waste card cannot be recovered except by uncovering it."),
    "Addiction Solitaire": ("Try to build each row as 2, 3 ... King of one suit.", "Only blocked layouts may be reshuffled; kept prefixes stay in place."),
    "Maze Solitaire": ("The grid forms a circular sequence, not separate vertical columns.", "Look to either neighbour of a gap for a same-suit continuation."),
    "Eight Off": ("Four free cells start occupied and four are empty.", "Empty columns only accept Kings; use free cells to shift ordered runs."),
    "Golf": ("Only a top exposed tableau card is eligible.", "A King on discard blocks every tableau move until a new draw."),
    "TriPeaks": ("A card is available only after both cards covering it are removed.", "Clear the 28 tableau cards; stock cards need not be exhausted."),
    "Relaxed Pyramid": ("The pair must sum to 13: e.g. 9+4, Q+A, or 10+3.", "A pyramid card is exposed after the two below it are cleared."),
    "Scorpion II": ("Packets can be moved with all exposed cards beneath them.", "Only full same-suit King-to-Ace columns count as finished."),
    "Black Hole": ("A King may connect to an Ace on the central pile.", "Each fan exposes only its outermost card; plan which fan to open."),
    "Zodiac": ("Phase one places cards into Zodiac piles, not foundations.", "Phase two starts only after the stock and waste are both empty."),
    "Beleaguered Castle": ("All cards are face up, and there is no stock.", "Move only one exposed card; empty tableau columns can take any rank."),
}
for _name, _extra in LEARNER_NOTES.items():
    QUICK_RULES[_name] = QUICK_RULES[_name] + _extra
