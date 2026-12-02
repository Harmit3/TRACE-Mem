"""Exercise a loaded extension and a separately launched MCP SDK client on one fictional profile."""
import argparse
import asyncio
from contextlib import contextmanager
from datetime import date
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from playwright.sync_api import sync_playwright, expect

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from trace_mem.shared_bridge import ORIGIN

@contextmanager
def bridge(python,profile):
    proc=subprocess.Popen([str(python),"-u","-m","trace_mem.shared_bridge","--profile",str(profile)],
                          cwd=ROOT,stdout=subprocess.PIPE,text=True)
    try:
        assert "session code" in proc.stdout.readline()
        yield proc.stdout.readline().strip()
    finally:
        proc.terminate()
        proc.wait(timeout=12)


def mcp(python,profile,name,label,day=None):
    args=json.dumps({"label":label}|({"as_of":day} if day else {}))
    result=subprocess.check_output([str(python),str(ROOT/"scripts/extension_mcp_call.py"),
                                    str(profile/"codex.json"),name,args],cwd=ROOT,text=True)
    return json.loads(result)["evidence"]


def check_sites(ctx,preview,out):
    results={}
    for site in ("chatgpt.com","chat.deepseek.com","claude.ai","gemini.google.com"):
        tab=ctx.new_page()
        try:
            response=tab.goto("https://"+site,wait_until="domcontentloaded",timeout=15000)
            editor=tab.locator("textarea:visible,[contenteditable=true][role=textbox]:visible,div.ProseMirror[contenteditable=true]:visible")
            editor.first.wait_for(timeout=5000)
            if editor.count()!=1 or not editor.first.is_editable():
                raise ValueError("No unambiguous public composer")
            editor.first.focus()
            tab.keyboard.press("Control+v")
            value=editor.first.evaluate("el => el.value ?? el.innerText")
            results[site]={"http":response.status,"paste_matched":value.strip()==preview.strip()}
            tab.keyboard.press("Control+a")
            tab.keyboard.press("Backspace")
        except Exception as exc:
            results[site]={"error":type(exc).__name__,"paste_matched":False}
        finally:
            tab.close()
    (out/"sites.json").write_text(json.dumps(results,indent=2)+"\n")


def run(python,channel,out,sites=False,owner_fixture=None,service=bridge):
    with TemporaryDirectory() as temp,sync_playwright() as driver:
        base=Path(temp)
        profile=base/"fiction"
        extension=str(ROOT/"extension")
        ctx=driver.chromium.launch_persistent_context(str(base/"browser"),channel=channel,headless=channel=="chromium",
            ignore_default_args=["--disable-extensions"],args=["--disable-extensions-except="+extension,"--load-extension="+extension])
        try:
            page=ctx.new_page()
            page.goto(ORIGIN+"/practice.html",timeout=15000)
            def click(id): page.locator("#"+id).click()
            def op(name): page.locator('[data-op="'+name+'"]').click()
            def status(value): expect(page.locator("#status")).to_have_text(value)
            def pair(code):
                page.locator("#code").fill(code);click("connect")
                expect(page.locator("#connection")).to_have_text("Connected")
            def propose(name,value,day):
                page.locator("#date").fill(day);page.locator("#text").fill(value)
                page.locator("#agree").check();op(name)
                page.get_by_role("button",name="approve",exact=True).click();status("approved")
            def grant():
                op("history")
                page.locator("#versions input").first.wait_for()
                for box in page.locator("#versions input").all(): box.check()
                click("share");status("Shared selected versions")
            with service(python,profile) as code:
                pair(code);page.locator("#label").fill("workshop budget")
                propose("propose","The workshop allowance is 36 crowns.","2024-01-01")
                assert not mcp(python,profile,"recall","workshop budget")
                grant()
                assert "36 crowns" in mcp(python,profile,"recall","workshop budget")[0]["value"]
                propose("correct","The workshop allowance increased to 58 crowns.","2025-01-01")
                assert not mcp(python,profile,"recall","workshop budget")
                grant()
                page.locator("#question").fill("What is the workshop allowance?")
                click("enhance");expect(page.locator("#preview")).to_contain_text("58 crowns")
                page.locator("#code").fill("")
                out.mkdir(parents=True,exist_ok=True)
                page.screenshot(path=out/(channel+"-practice.png"),full_page=True)
                click("copy");status("Copied for manual paste")
                paste=ctx.new_page()
                paste.set_content("<textarea aria-label='Fictional draft'></textarea>")
                paste.bring_to_front()
                paste.locator("textarea").focus()
                paste.keyboard.press("Control+v")
                expect(paste.locator("textarea")).to_have_value(page.locator("#preview").inner_text())
                paste.close()
                if sites:
                    check_sites(ctx,page.locator("#preview").inner_text(),out)
                page.bring_to_front()
                page.locator("#date").fill(date.today().isoformat())
                click("ask")
                expect(page.locator("#answer")).to_contain_text("58 crowns",timeout=120000)
            with service(python,profile) as code:
                pair(code)
                assert "58 crowns" in mcp(python,profile,"recall","workshop budget")[0]["value"]
                assert "36 crowns" in mcp(python,profile,"recall","workshop budget","2024-02-01")[0]["value"]
                click("revoke");status("Access revoked")
                assert not mcp(python,profile,"history","workshop budget")
                grant();op("forget");page.get_by_role("button",name="approve",exact=True).click();status("approved")
                assert not mcp(python,profile,"history","workshop budget")
                op("recall");expect(page.locator("#evidence")).to_have_text("No eligible memory.")
                if owner_fixture:
                    fixture=json.loads(owner_fixture.read_bytes())
                    label,day,value=fixture["entries"][0]
                    page.locator("#label").fill(label)
                    propose("propose",value,day)
                    grant()
                    assert mcp(python,profile,"recall",label)[0]["value"]==value
                    page.locator("#question").fill(fixture["questions"][0])
                    click("enhance");expect(page.locator("#preview")).to_contain_text(value)
            print("PASS",channel,"browser approval, independent MCP, correction, historical lookup, restart, revocation, forgetting")
        finally:
            ctx.close()


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--python",type=Path,required=True)
    parser.add_argument("--channel",default="msedge")
    parser.add_argument("--sites",action="store_true")
    parser.add_argument("--owner-fixture",type=Path)
    parser.add_argument("--out",type=Path,default=Path("docs/extension"))
    a=parser.parse_args()
    run(a.python.resolve(),a.channel,a.out,a.sites,a.owner_fixture)
