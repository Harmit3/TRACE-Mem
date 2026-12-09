"""Exercise delayed/failed discovery against Workspace in Edge using a temporary profile."""
import asyncio
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread

from playwright.async_api import async_playwright, expect

from trace_mem.workspace import server


async def run():
    with TemporaryDirectory() as tmp, server(Path(tmp) / "memory.json", 0, model="practice-model") as app:
        Thread(target=app.serve_forever, daemon=True).start()
        try:
            async with async_playwright() as pw:
                browser = await pw.chromium.launch(channel="msedge")
                page = await browser.new_page()
                started, release = asyncio.Event(), asyncio.Event()
                calls = []
                page.on("request", lambda req: calls.append(req.url.rsplit("/", 1)[-1]))

                async def delayed(route):
                    started.set()
                    await release.wait()
                    await route.fulfill(json={"models": ["other", "practice-model"]})

                await page.route("**/api/models", delayed)
                await page.goto(f"http://127.0.0.1:{app.server_port}")
                await asyncio.wait_for(started.wait(), timeout=10)
                await page.locator("#question").fill("Where is the fictional station?")
                await page.locator("#send").click()
                await expect(page.locator("#messages")).to_contain_text("No matching saved memory")
                release.set()
                await expect(page.locator("#mode option[value=ollama]")).to_have_js_property("disabled", False)
                await expect(page.locator("#mode")).to_have_value("memory")
                await expect(page.locator("#models")).to_have_value("practice-model")
                await expect(page.locator("#retry")).to_be_disabled()
                await expect(page.locator("#messages")).to_contain_text("No matching saved memory")
                await page.locator("#mode").select_option("ollama")
                await expect(page.locator("#retry")).to_be_enabled()
                await page.locator("#mode").select_option("memory")
                await expect(page.locator("#retry")).to_be_disabled()
                assert calls.count("ask") == 1 and "stream" not in calls
                await page.unroute("**/api/models", delayed)
                await page.route("**/api/models", lambda route: route.fulfill(status=503, body="unavailable"))
                await page.locator("#mode").select_option("ollama")
                await page.reload()
                await expect(page.locator("#notice")).to_contain_text("Check Ollama")
                await expect(page.locator("#mode")).to_have_value("memory")
                await expect(page.locator("#mode option[value=ollama]")).to_have_js_property("disabled", True)
                await page.locator("#question").fill("Where is the fictional station?")
                await page.locator("#send").click()
                await expect(page.locator("#messages")).to_contain_text("No matching saved memory")
                assert calls.count("ask") == 2 and "stream" not in calls
                await browser.close()
                print("Edge passed: delayed and failed discovery, explicit mode switching, two offline lookups, zero streams.")
        finally:
            app.shutdown()


if __name__ == "__main__":
    asyncio.run(run())
