"""Exercise the released desk on a temporary Windows profile across process lifetimes."""
import argparse
from contextlib import contextmanager
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from playwright.sync_api import expect,sync_playwright

@contextmanager
def launch(root,python=sys.executable,*,standalone=False):
    args = [str(python), "-m", "trace_mem.release", "--no-browser", "--profile", str(root)]
    if standalone:
        args.append("--standalone")
    proc=subprocess.Popen(args,
                          stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
    try:
        line=proc.stdout.readline()
        if "http://127.0.0.1:" not in line:raise RuntimeError("RC launcher failed: "+line[:160])
        yield line.split()[-1]
    finally:
        proc.terminate()
        proc.wait(timeout=10)

def run(screenshot=None):
    with TemporaryDirectory() as tmp,sync_playwright() as driver:
        root=Path(tmp)/"fiction"
        browser=driver.chromium.launch(channel="msedge")
        page=browser.new_page()
        def tab(name):page.locator("nav").get_by_role("button",name=name,exact=True).click()
        with launch(root, standalone=True) as url:
            page.goto(url)
            expect(page.locator("#connection")).to_contain_text("Protected fictional profile")
            tab("Memory")
            page.locator("#label").fill("orchard gate")
            page.locator("#passage").fill("The orchard gate is ochre.")
            page.locator("[data-op=propose]").click()
            page.get_by_role("button",name="approve",exact=True).click()
            expect(page.locator("#pending")).to_contain_text("No pending")
        with launch(root, standalone=True) as url:
            page.goto(url)
            expect(page.locator("#connection")).to_contain_text("Protected fictional profile")
            tab("Chat")
            page.locator("#question").fill("What is my orchard gate?")
            page.locator("#send").click()
            expect(page.locator("#reply")).to_contain_text("ochre")
            if screenshot:page.screenshot(path=str(screenshot))
            tab("Memory")
            page.locator("#label").fill("duration minutes")
            page.locator("#passage").fill("34")
            page.locator("[data-op=propose]").click()
            page.get_by_role("button",name="approve",exact=True).click()
            expect(page.locator("#pending")).to_contain_text("No pending")
            tab("Settings")
            page.locator("#model").select_option("qwen2.5:7b-instruct-q4_K_M")
            tab("Chat")
            page.locator("#question").fill("How many minutes is the duration?")
            page.locator("#useValues").check()
            page.locator("#send").click()
            expect(page.locator("#reply")).to_contain_text("supplied to the selected local model",timeout=100000)
            page.locator("#enabled").uncheck()
            page.locator("#question").fill("Give a fictional color.")
            page.locator("#send").click()
            expect(page.locator("#reply")).to_contain_text("Local generation with memory off",timeout=100000)
            tab("Connect")
            page.locator("#shareLabel").fill("orchard gate")
            page.locator("#loadShare").click()
            page.locator("#choices input").check()
            page.locator("#grant").click()
            expect(page.locator("#notice")).to_contain_text("Shared")
            page.locator("#choices input").uncheck()
            page.locator("#grant").click()
            expect(page.locator("#notice")).to_contain_text("revoked")
            tab("Settings");page.locator("#backup").click()
            expect(page.locator("#snapshot")).to_have_value(__import__("re").compile("snapshot-.+"))
            page.locator("#restore").click()
            expect(page.locator("#recovery")).to_contain_text("Recovered to")
            tab("Memory");page.locator("#label").fill("orchard gate")
            page.locator("[data-op=forget]").click()
            page.get_by_role("button",name="approve",exact=True).click()
            expect(page.locator("#pending")).to_contain_text("No pending")
            tab("Timeline");page.locator("#historyLabel").fill("orchard gate");page.locator("#history").click()
            expect(page.locator("#versions")).to_contain_text("No permitted versions")
        print("PASS released desk: protected persistence, search, grant, revocation, backup, restore and forgetting")
        browser.close()

if __name__=="__main__":
    parser=argparse.ArgumentParser();parser.add_argument("--screenshot",type=Path)
    run(parser.parse_args().screenshot)
