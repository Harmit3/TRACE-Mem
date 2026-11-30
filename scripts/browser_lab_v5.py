from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread

from playwright.sync_api import expect,sync_playwright
from trace_mem.workspace import server


def main():
    out=Path("research/universal_v5")
    with TemporaryDirectory() as tmp, server(Path(tmp)/"fiction.json",0) as host:
        host.memory_lab=True
        Thread(target=host.serve_forever,daemon=True).start()
        try:
            with sync_playwright() as driver:
                browser=driver.chromium.launch(channel="msedge")
                page=browser.new_page(viewport={"width":1150,"height":900},accept_downloads=True)
                page.goto(f"http://127.0.0.1:{host.server_port}/lab")
                page.locator("#model").select_option("qwen2.5:7b-instruct-q4_K_M")
                page.locator("#approved").check()
                page.screenshot(path=out/"lab-setup.png")
                page.locator("#go").click()
                expect(page.locator("#status")).to_have_text("Complete",timeout=120000)
                page.locator("#results").screenshot(path=out/"lab-result.png")
                with page.expect_download():
                    page.locator("#export").click()
                page.get_by_text("External benchmarks",exact=True).click()
                expect(page.locator("#bench")).to_contain_text("Memora")
                browser.close()
        finally:
            host.shutdown()


if __name__=="__main__":
    main()
