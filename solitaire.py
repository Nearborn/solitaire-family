# Solitaire — 24 games of patience on one table; cards cascade when you win
#
# Run THIS file. README.md has the rules and how to play.

import os
import sys

# Make the `game` folder beside this file importable.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import pygame

from game import SolitaireGame

FPS = 60
# Wake the otherwise event-driven loop only once per second so Info can show
# an updated play clock without burning battery on constant idle redraws.
INFO_CLOCK_EVENT = pygame.USEREVENT + 3


def main():
    pygame.init()

    try:
        from juno import game as _juno_game
    except ImportError:  # not running inside Juno
        _juno_game = None
    if _juno_game is not None:
        _juno_game.controls("none")
        # The table wants width, and asking before the window opens is what opens it the wide way round.
        _juno_game.orientation("landscape")

    screen = pygame.display.set_mode((0, 0))
    pygame.display.set_caption("Solitaire")
    clock = pygame.time.Clock()
    game = SolitaireGame(screen)
    pygame.time.set_timer(INFO_CLOCK_EVENT, 1000)

    game.draw()
    pygame.display.flip()

    # Sixty a second while a card is moving, blocked in `event.wait()` while nothing is.
    running = True
    while running:
        if game.is_animating():
            elapsed_ms = clock.tick(FPS)
            events = pygame.event.get()
        else:
            events = [pygame.event.wait()] + pygame.event.get()
            clock.tick()  # discard the pause
            elapsed_ms = 0

        for event in events:
            if event.type == pygame.QUIT:
                running = False
                break
            game.handle_event(event)
        if not running:
            break

        game.update(elapsed_ms)
        game.draw()
        pygame.display.flip()

    game.close()
    pygame.time.set_timer(INFO_CLOCK_EVENT, 0)
    pygame.quit()


if __name__ == "__main__":
    main()
