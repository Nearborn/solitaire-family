"""Exercise the compiled WebAssembly game, not just its JavaScript shell."""
import http.server
import json
import shutil
import threading
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path("build/web").resolve()

def main():
    class QuietHandler(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=str(ROOT), **kwargs)
        def log_message(self, *args):
            pass
    assert (ROOT / "index.html").is_file()
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), QuietHandler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{server.server_port}/?smoketest=1"
    try:
        with sync_playwright() as pw:
            chrome = shutil.which("google-chrome") or shutil.which("google-chrome-stable") or shutil.which("chromium")
            browser = pw.chromium.launch(executable_path=chrome, headless=True,
                args=["--no-sandbox", "--disable-dev-shm-usage",
                      "--autoplay-policy=no-user-gesture-required"])
            page = browser.new_page(viewport={"width":960, "height":540})
            page.on("pageerror", lambda error: print("Browser error:", error))
            page.on("console", lambda message: print("Game console:", message.text[:350]) if message.type == "error" else None)
            def wait(expression, timeout=45000):
                page.wait_for_function(
                    "(expr) => {try {const s = JSON.parse(window.solitaireTestState); return Boolean(new Function('s','return ('+expr+')')(s));} catch (_) {return false;}}",
                    arg=expression, timeout=timeout)
                return state()
            def state():
                return json.loads(page.evaluate("window.solitaireTestState"))
            def click(point):
                w, h = state()["size"]
                box = page.locator("#canvas").bounding_box()
                assert box and box["width"] > 900 and box["height"] > 500, box
                page.mouse.click(box["x"] + point[0] * box["width"] / w,
                                 box["y"] + point[1] * box["height"] / h)
            def ready():
                page.wait_for_function("window.solitairePointerReady === true", timeout=45000)
                page.mouse.click(480, 270)
                return wait("s.state === 'playing'")
            page.goto(url, wait_until="domcontentloaded", timeout=50000)
            first = ready()
            assert first["variant"] == "Klondike"
            assert first["stats"]["wins"] == first["stats"]["losses"] == 0
            click(first["buttons"]["hint"])
            hint = wait("s.hint_active === true")
            assert hint["hint_count"] > 0
            click(hint["buttons"]["hint"])
            wait("s.hint_index === 1 || s.hint_active === false")
            click(state()["buttons"]["info"])
            info = wait("s.info === true")
            assert "replay" in info["info_buttons"] and "seed" in info["info_buttons"]
            click(info["info_buttons"]["replay"])
            replay = wait("s.info === false && s.state === 'playing'")
            assert replay["seed"] == first["seed"], "Replay changed the deal"
            click(replay["stock"])
            wait("s.actions > 0")
            click(state()["buttons"]["new"])
            fresh = wait("s.state === 'playing' && s.stats.losses === 1 && s.actions === 0")
            assert fresh["seed"] != first["seed"]
            assert json.loads(page.evaluate("window.solitaireLoadStats()"))["games"]["Klondike"]["losses"] == 1
            print("Actual browser input, hint cycling, Info, replay, new deal and local records passed.")
            previous_seed = fresh["seed"]
            page.reload(wait_until="domcontentloaded", timeout=50000)
            reloaded = ready()
            assert reloaded["seed"] != previous_seed, "Reload repeated seed"
            assert reloaded["stats"]["losses"] == 1, "Record did not survive reload"
            click(reloaded["buttons"]["variant"])
            menu = wait("s.picker === true")
            assert len(menu["variants"]) == 24
            assert "Birthday" not in menu["variants"]
            click(menu["variants"]["Australian Patience Temptation"])
            temptation = wait("s.variant === 'Australian Patience Temptation' && s.picker === false")
            assert temptation["stats"]["losses"] == 0
            print("Reload entropy, persistent per-game records and Temptation menu selection passed.")
            browser.close()
    finally:
        server.shutdown()

if __name__ == "__main__":
    main()
