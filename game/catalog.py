"""Curated, stable menu groups and deliberately broad four-star difficulty estimates.

These are usability labels, not claims of measured player win probabilities.
"""

DIFFICULTY = {
    "Klondike": 2, "Gargantua": 2, "Klondike Draw Three": 3, "Yukon": 3,
    "Australian Patience (One Redeal)": 2, "Australian Patience Temptation": 2,
    "Australian Patience": 3,
    "Spider (One Suit)": 1, "Beetle": 2, "Spider (Two Suits)": 3,
    "Spider (Four Suits)": 4, "Scorpion II": 4,
    "Penguin": 1, "Eight Off": 1, "FreeCell": 2,
    "Old Patience / Sir Tommy": 2, "Beleaguered Castle": 3,
    "TriPeaks": 2, "Relaxed Pyramid": 2, "Black Hole": 3, "Golf": 4,
    "Maze Solitaire": 3, "Addiction Solitaire": 3, "Zodiac": 4,
}

# Two columns of themed groups. Within each group, games progress from
# easy to difficult (star ties are arranged by similarity).
MENU_COLUMNS = (
    (
        ("Klondike / Australian", (
            "Klondike", "Gargantua", "Australian Patience (One Redeal)",
            "Australian Patience Temptation", "Klondike Draw Three", "Yukon",
            "Australian Patience")),
        ("Spider / Scorpion", (
            "Spider (One Suit)", "Beetle", "Spider (Two Suits)",
            "Spider (Four Suits)", "Scorpion II")),
    ),
    (
        ("FreeCell / foundations", (
            "Penguin", "Eight Off", "FreeCell",
            "Old Patience / Sir Tommy", "Beleaguered Castle")),
        ("Card-clearing games", (
            "TriPeaks", "Relaxed Pyramid", "Black Hole", "Golf")),
        ("Rearrangement puzzles", ("Maze Solitaire", "Addiction Solitaire")),
        ("Special rules", ("Zodiac",)),
    ),
)

ORDERED_NAMES = tuple(name for column in MENU_COLUMNS for _, games in column for name in games)


def ordered_variants(variants):
    by_name = {variant.name: variant for variant in variants}
    if set(by_name) != set(ORDERED_NAMES) or len(ORDERED_NAMES) != len(by_name):
        raise ValueError("Menu catalogue and registered variants do not agree")
    if any(not 1 <= DIFFICULTY.get(name, 0) <= 4 for name in ORDERED_NAMES):
        raise ValueError("Every game must have one to four stars")
    return tuple(by_name[name] for name in ORDERED_NAMES)
