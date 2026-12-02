"""Archive only reviewed tracked files and test the extracted application on Windows."""
from hashlib import sha256
from pathlib import Path
import argparse
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

def main(python):
    folder=Path("results/extension-v2")
    folder.mkdir(parents=True,exist_ok=True)
    dest=folder/"TRACE-Mem-Extension-V2-source.zip"
    paths=["Start Extension Bridge.cmd","requirements-mcp.txt","trace_mem","extension","docs/extension",
           "docs/extension-v2","scripts/site_browser.py","scripts/serve_mcp.py","scripts/extension_mcp_call.py","scripts/extension_roundtrip.py"]
    subprocess.run(["git","-c","core.autocrlf=false","archive","--format=zip","--output",str(dest),"HEAD",*paths],check=True)
    with ZipFile(dest) as z, TemporaryDirectory() as tmp:
        assert z.testzip() is None
        for name in z.namelist():
            if not name.endswith("/"):
                assert z.read(name)==subprocess.check_output(["git","show","HEAD:"+name])
        z.extractall(tmp)
        subprocess.run([sys.executable,"-m","scripts.site_browser","--channel","chromium",
                        "--python",str(python.resolve()),"--out",str(Path(tmp)/"smoke")],cwd=tmp,check=True)
    print(dest.resolve(),sha256(dest.read_bytes()).hexdigest())

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--python",type=Path,required=True,help="Python with pinned MCP SDK")
    main(p.parse_args().python)
