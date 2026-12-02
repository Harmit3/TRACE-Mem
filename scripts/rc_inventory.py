"""Inventory shipped implementations and their static import dependencies."""
import ast
import json
from pathlib import Path
import subprocess
import sys

def main():
    names=subprocess.check_output(["git","ls-files","-co","--exclude-standard","-z"]).decode().split("\0")
    inventory={}
    for name in sorted(set(filter(None,names))):
        path=Path(name)
        if path.suffix!=".py" or not path.is_file():continue
        tree=ast.parse(path.read_text(encoding="utf-8-sig"))
        modules=set()
        for node in ast.walk(tree):
            if isinstance(node,ast.Import):
                modules.update(a.name for a in node.names)
            elif isinstance(node,ast.ImportFrom):
                modules.add("."*node.level+(node.module or ""))
        inventory[name]=sorted(modules)
    dest=Path("research/universal_rc/imports.json")
    dest.write_text(json.dumps(inventory,ensure_ascii=True,sort_keys=True,separators=(",",":"))+"\n")
    print(len(inventory),"Python modules indexed")
if __name__=="__main__":main()
