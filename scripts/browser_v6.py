"""Exercise isolated browser practice across two server lifetimes."""
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread

from playwright.sync_api import expect, sync_playwright
from trace_mem.practice_v6 import open_practice
from trace_mem.workspace import server


@contextmanager
def running(root):
    with server(root/"fiction.json",0) as host:
        host.memory_lab=True
        host.v6_practice=open_practice(root/"practice")
        worker=Thread(target=host.serve_forever,daemon=True)
        worker.start()
        try:
            yield f"http://127.0.0.1:{host.server_port}"
        finally:
            host.shutdown()
            worker.join()


def main(screenshot=None):
    with TemporaryDirectory() as tmp, sync_playwright() as driver:
        browser=driver.chromium.launch(channel="msedge")
        page=browser.new_page()
        root=Path(tmp)
        with running(root) as url:
            page.goto(url+"/lab")
            page.locator("#mode").select_option("v6")
            page.locator("#model").select_option("qwen2.5:7b-instruct-q4_K_M")
            page.locator("#approved").check()
            page.locator("#go").click()
            expect(page.locator("#status")).to_have_text("Complete",timeout=120000)
            expect(page.locator("#out")).to_contain_text("answer assembled from cited source spans")
            if screenshot:
                page.locator("#mode").select_option("v7")
                page.locator("#go").click()
                expect(page.locator("#out")).to_contain_text("packed with dated source IDs",timeout=120000)
                page.locator("#results").screenshot(path=str(screenshot))
            page.get_by_text("Persistent practice",exact=True).click()
            page.locator("#text").fill("The workshop label is amber.")
            page.locator("#authorized").check()
            page.locator("[data-op=propose]").click()
            page.get_by_role("button",name="approve",exact=True).click()
            expect(page.locator("#status")).to_have_text("approved")
        with running(root) as url:
            page.goto(url+"/practice-v6")
            page.locator("[data-op=history]").click()
            expect(page.locator("#history")).to_contain_text("amber")
            page.locator("#question").fill("What is the workshop label?")
            page.locator("#model").select_option("qwen2.5:7b-instruct-q4_K_M")
            page.locator("[data-op=ask]").click()
            expect(page.locator("#retrieved")).to_contain_text("amber",timeout=120000)
            expect(page.locator("#answer")).to_contain_text("amber")
            page.locator("#authorized").check()
            page.locator("[data-op=forget]").click()
            page.get_by_role("button",name="approve",exact=True).click()
            expect(page.locator("#status")).to_have_text("approved")
            page.locator("[data-op=history]").click()
            expect(page.locator("#history")).to_have_text("No permitted history.")
            page.locator("[data-op=ask]").click()
            expect(page.locator("#retrieved")).to_have_text("No eligible passage.")
        browser.close()
        print("PASS: opt-in navigation, proposal review, restart, cited local answer, confirmed forgetting.")


if __name__=="__main__":
    import sys
    main(*sys.argv[1:])
