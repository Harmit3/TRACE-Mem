"""Inspect empty visible signed-out composer candidates without typing or submitting."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright,TimeoutError,Error

def main():
    selectors={"chatgpt.com":"#prompt-textarea","claude.ai":"[data-testid=chat-input],div.ProseMirror[contenteditable=true]",
               "chat.deepseek.com":"textarea#chat-input","gemini.google.com":"rich-textarea [contenteditable=true]"}
    findings={}
    with sync_playwright() as p:
        browser=p.chromium.launch(channel="chromium",headless=True)
        for site,selector in selectors.items():
            context=browser.new_context()
            page=context.new_page()
            try:
                res=page.goto("https://"+site,wait_until="domcontentloaded",timeout=12000)
                if page.evaluate("location.origin")!="https://"+site:
                    findings[site]={"status":"redirected"}
                else:
                    try:page.locator(selector).first.wait_for(state="visible",timeout=3000)
                    except TimeoutError:pass
                    findings[site]={"http":res.status,"visible_candidates":sum(el.is_visible() and el.is_editable() for el in page.locator(selector).all())}
            except Error as e:
                findings[site]={"status":type(e).__name__}
            finally:context.close()
        browser.close()
    Path("docs/extension-v2/sites.json").write_text(json.dumps(findings,indent=2)+"\n")
    print(findings)
if __name__=="__main__":main()
