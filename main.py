"""Pygbag browser entry with reliable mouse/touch input and viewport resize."""
import asyncio
import json
import sys
import pygame

from game import SolitaireGame
from game.table import STOCK

FPS = 60
WEB = sys.platform == "emscripten"
if WEB:
    from platform import window


def viewport_size():
    if not WEB:
        return (0, 0)
    try:
        width = int(float(window.innerWidth))
        height = int(float(window.innerHeight))
        if width < 200 or height < 200:
            raise ValueError("Browser viewport not initialized")
        return max(width, height), min(width, height)
    except (AttributeError, TypeError, ValueError):
        return (960, 540)


def browser_pointer_events(screen):
    """Translate normalized DOM pointer events into genuine pygame coordinates.

    This path does not depend on SDL's CSS-to-framebuffer mapping, which varies
    with Safari's browser chrome, pinch scale and devicePixelRatio.
    """
    if not WEB:
        return None
    try:
        if not bool(window.solitairePointerReady):
            return None  # Pygame native mouse event fallback
        raw = window.solitaireDrainInput()
        commands = json.loads(str(raw))
        width, height = screen.get_size()
        result = []
        mapping = {
            "down": pygame.MOUSEBUTTONDOWN,
            "move": pygame.MOUSEMOTION,
            "up": pygame.MOUSEBUTTONUP,
        }
        for command in commands:
            kind = command.get("type")
            if kind not in mapping:
                continue
            x = round(float(command["x"]) * width)
            y = round(float(command["y"]) * height)
            result.append(pygame.event.Event(mapping[kind], {
                "pos": (x, y),
                "button": 1,
                "buttons": (kind != "up", False, False),
                "rel": (0, 0),
            }))
        return result
    except (AttributeError, ValueError, TypeError, KeyError) as error:
        # Do not break game frames if JS interop is temporarily unavailable.
        print("Browser pointer bridge error:", error)
        return None


def publish_smoke_state(game):
    """Expose actual model and geometry only during the CI browser smoke test."""
    if not WEB or "smoketest=1" not in str(window.location.search):
        return
    layout = game.layout
    buttons = {name: list(getattr(layout, attr).center) for name, attr in
               (("info", "rules_button"), ("hint", "hint_button"),
                ("new", "new_button"), ("variant", "variant_button"))}
    payload = {
        "size": list(game.screen.get_size()), "state": game.state,
        "variant": game.current_variant.name, "seed": game.seed,
        "hint_active": game.hint_active, "hint_index": game.hint_index,
        "hint_count": len(game.hint_examples), "info": game.rules_open,
        "seed_prompt": game.seed_prompt, "actions": game.deal_actions,
        "stats": game.stats.totals(game.current_variant.name),
        "buttons": buttons, "picker": game.picker_open,
    }
    if game.special is None and game.current_variant.has_stock:
        payload["stock"] = list(layout.pile_rect(STOCK).center)
    if game.picker_open:
        payload["variants"] = {v.name: list(rect.center) for v, rect in
                               zip(game.variants, layout.picker_rows(len(game.variants)))}
    if game.rules_open:
        payload["info_buttons"] = {k: list(r.center) for k, r in
                                   game.painter.rule_actions.items()}
    window.solitaireTestState = json.dumps(payload)


async def main():
    pygame.init()
    screen = pygame.display.set_mode(viewport_size())
    pygame.display.set_caption("Solitaire - 24 Games")
    clock = pygame.time.Clock()
    game = SolitaireGame(screen)
    game.draw()
    pygame.display.flip()
    publish_smoke_state(game)

    running = True
    frames = 0
    while running:
        elapsed_ms = clock.tick(FPS)
        native_events = pygame.event.get()
        bridged = browser_pointer_events(screen)
        # If JS captures pointers, ignore the duplicate/unreliable SDL mouse
        # events. Keep keyboard and window events working in all cases.
        if bridged is not None:
            native_events = [
                e for e in native_events
                if e.type not in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEMOTION,
                                  pygame.MOUSEBUTTONUP, pygame.FINGERDOWN,
                                  pygame.FINGERMOTION, pygame.FINGERUP)
            ]
            events = native_events + bridged
        else:
            events = native_events

        for event in events:
            if event.type == pygame.QUIT:
                running = False
                break
            game.handle_event(event)
        if not running:
            break

        frames += 1
        resized = False
        if WEB and frames % 12 == 0:
            target = viewport_size()
            actual = screen.get_size()
            if abs(target[0] - actual[0]) >= 3 or abs(target[1] - actual[1]) >= 3:
                screen = pygame.display.set_mode(target)
                game.resize_display(screen)
                resized = True
                clock.tick()
        was_animating = game.is_animating()
        game.update(0 if resized else elapsed_ms)
        if resized or events or was_animating or game.is_animating():
            game.draw()
            pygame.display.flip()
            publish_smoke_state(game)
        await asyncio.sleep(0)
    game.close()
    pygame.quit()


if __name__ == "__main__":
    asyncio.run(main())
