"""Capture the actual V4 preview using only an isolated fictional message."""
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread

from playwright.sync_api import expect, sync_playwright
from trace_mem.workspace import server


def main():
    with TemporaryDirectory() as folder, server(Path(folder)/"practice.json", 0) as app:
        app.universal_preview = True
        Thread(target=app.serve_forever, daemon=True).start()
        try:
            with sync_playwright() as driver:
                browser = driver.chromium.launch(channel="msedge")
                page = browser.new_page(viewport={"width": 1100, "height": 790})
                page.goto(f"http://127.0.0.1:{app.server_port}/v4")
                page.get_by_label("Your practice message").fill("I spent $14 on kite string. I might fly the kite on Sunday.")
                page.get_by_role("button").click()
                expect(page.locator("#claims li")).to_have_count(2)
                page.screenshot(path="research/universal_v4/inspector.png")
                page.get_by_role("link").click()
                expect(page.locator("#question")).to_be_visible()
                page.wait_for_load_state("networkidle")
                browser.close()
        finally:
            app.shutdown()


if __name__ == "__main__":
    main()
