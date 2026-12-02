"""Test the installed extension and independent MCP client against the protected RC."""
import argparse
from contextlib import contextmanager
import json
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import Request,build_opener,ProxyHandler
from scripts.extension_roundtrip import run
from scripts.rc_browser import launch

@contextmanager
def service(python,root):
    with launch(root,python) as url:
        parts=urlsplit(url);origin="http://"+parts.netloc
        req=Request(origin+"/desk",b'{"op":"pair"}',{"Authorization":"Bearer "+parts.fragment,"Origin":origin,"Content-Type":"application/json"})
        with build_opener(ProxyHandler({})).open(req) as resp:
            code=json.load(resp)["code"]
        yield code

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--python",type=Path,required=True);p.add_argument("--out",type=Path,required=True)
    a=p.parse_args();a.out.mkdir(exist_ok=True,parents=True)
    run(a.python.resolve(),"chromium",a.out,service=service)
