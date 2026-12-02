"""Package committed practice source and compare every archived file to its Git blob."""
import hashlib
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile


def main(version="v6"):
    folder=Path("results/universal-"+version)
    folder.mkdir(parents=True,exist_ok=True)
    dest=folder/f"TRACE-Mem-{version.upper()}-practice-source.zip"
    paths=["Start V6 Practice.cmd","trace_mem","research/universal_v6/guide.md","research/universal_v5/dashboard.json",
           "scripts/browser_v6.py",*[f"research/{s}/results.json" for s in ("workspace40","workspace40b","workspace41","workspace42")]]
    if version=="v7":
        paths.extend(["Start V7 Practice.cmd","research/universal_v7"])
    subprocess.run(["git","-c","core.autocrlf=false","archive","--format=zip","--output",str(dest),"HEAD",*paths],check=True)
    with ZipFile(dest) as archive:
        assert archive.testzip() is None
        for p in archive.namelist():
            if not p.endswith("/"):
                assert archive.read(p)==subprocess.check_output(["git","show",f"HEAD:{p}"])
        with TemporaryDirectory() as tmp:
            archive.extractall(tmp)
            subprocess.run([sys.executable,"-S","-m","trace_mem.memory_lab","--help"],cwd=tmp,check=True)
            subprocess.run([sys.executable,"-m","scripts.browser_v6",*(["screenshot.png"] if version=="v7" else [])],cwd=tmp,check=True)
    print(dest.resolve(),hashlib.sha256(dest.read_bytes()).hexdigest())


if __name__=="__main__":
    main(*sys.argv[1:])
