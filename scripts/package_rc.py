"""Build an allowlisted source snapshot and exercise the extracted desk and cross-client path."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from scripts.check_staged import forbidden

PATHS=["Start TRACE-Mem.cmd","requirements-mcp.txt","trace_mem","extension","CITATION.cff","AGENTS.md","research/universal_rc",
       "scripts/rc_browser.py","scripts/rc_cross.py","scripts/extension_roundtrip.py","scripts/extension_mcp_call.py","scripts/serve_mcp.py",
       "research/universal_v5/dashboard.json","docs/extension/README.md","docs/extension-v2/README.md","docs/license_decision.md","docs/data_audit.md","docs/step30_controller_reevaluation.md","reproducibility","research/universal_v4/report.md","research/universal_v5/findings.md","research/universal_v6/measurements.md","research/universal_v7/report.md","research/universal_v8/report.md","research/universal_v8/codex.json",
       *[f"research/{s}/results.json" for s in ("workspace40","workspace40b","workspace41","workspace42")]]

def main(sdk):
    head=subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()
    folder=Path("results/universal-rc");folder.mkdir(exist_ok=True,parents=True)
    dest=folder/"TRACE-Mem-Universal-RC-source.zip"
    subprocess.run(["git","-c","core.autocrlf=false","archive","--format=zip","--output",str(dest),head,*PATHS],check=True)
    with ZipFile(dest) as z,TemporaryDirectory() as tmp:
        assert z.testzip() is None
        files={}
        for item in z.infolist():
            if item.is_dir():continue
            name=item.filename;data=z.read(name)
            if forbidden(name,data) or Path(name).suffix in {".exe",".dll",".bin",".pt",".safetensors",".dpapi"}:
                raise ValueError("Unexpected archive member")
            assert data==subprocess.check_output(["git","show",head+":"+name])
            files[name]=sha256(data).hexdigest()
        z.extractall(tmp)
        for command in (["cmd","/d","/c","Start TRACE-Mem.cmd","--help"],
                        [sys.executable,"-S","-m","trace_mem.release","--help"],
                        [sys.executable,"-m","scripts.rc_browser"],
                        [sys.executable,"-m","scripts.rc_cross","--python",str(sdk.resolve()),"--out",str(Path(tmp)/"smoke")]):
            subprocess.run(command,cwd=tmp,check=True)
    digest=sha256(dest.read_bytes()).hexdigest()
    dest.with_suffix(".manifest.json").write_text(json.dumps(dict(commit=head,sha256=digest,files=files),indent=2)+"\n")
    dest.with_suffix(".sha256").write_text(digest+"  "+dest.name+"\n")
    print(head,len(files),digest,flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--python",type=Path,required=True);main(p.parse_args().python)
